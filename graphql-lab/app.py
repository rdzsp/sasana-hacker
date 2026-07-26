import os
from datetime import datetime
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from graphql import build_schema, graphql_sync

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is missing object-level authorization in a GraphQL
# resolver, not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-slipin-lab")
app.config["SESSION_COOKIE_NAME"] = "slipin_session"


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/graphql/slipin/) instead of at the
    domain root. Standard, documented Flask/Werkzeug pattern for
    reverse-proxied sub-path deployments."""

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        script_name = environ.get("HTTP_X_SCRIPT_NAME", "")
        if script_name:
            environ["SCRIPT_NAME"] = script_name
            path_info = environ.get("PATH_INFO", "")
            if path_info.startswith(script_name):
                environ["PATH_INFO"] = path_info[len(script_name):]
        return self.wsgi_app(environ, start_response)


app.wsgi_app = ScriptNameMiddleware(app.wsgi_app)


# --- GraphQL schema -------------------------------------------------
#
# Slipin's dashboard UI only ever calls `myPayslip`, which is correctly
# scoped to whoever is logged in. But this schema was built by copying
# the query type used for an internal reporting dashboard the HR team
# used during rollout, and `employeePayslip(employeeId: ID!)` — the
# query that dashboard actually used to pull *any* employee's slip for
# a report — was never removed. It's still right here in the schema,
# still fully wired to a resolver, just never linked from the UI. It
# doesn't show up anywhere by clicking around the app; the only way to
# find out it exists at all is to ask the API directly what it can do
# — a standard GraphQL introspection query (`{ __schema { ... } }`),
# which this server has no reason to refuse since introspection was
# never disabled for production.
type_defs = """
    type Query {
        me: Employee
        myPayslip: Payslip
        employeePayslip(employeeId: ID!): Payslip
    }

    type Employee {
        id: ID!
        username: String!
        fullName: String!
        department: String!
        position: String!
    }

    type Payslip {
        employeeId: ID!
        fullName: String!
        department: String!
        position: String!
        period: String!
        baseSalary: Int!
        allowance: Int!
        totalTakeHome: Int!
        bankAccount: String!
    }
"""

schema = build_schema(type_defs)


def _employee_to_dict(row):
    return {
        "id": row["id"],
        "username": row["username"],
        "fullName": row["full_name"],
        "department": row["department"],
        "position": row["position"],
    }


def _payslip_for(row):
    return {
        "employeeId": row["id"],
        "fullName": row["full_name"],
        "department": row["department"],
        "position": row["position"],
        "period": datetime.now().strftime("%B %Y"),
        "baseSalary": row["base_salary"],
        "allowance": row["allowance"],
        "totalTakeHome": row["base_salary"] + row["allowance"],
        "bankAccount": row["bank_account"],
    }


def resolve_me(root, info):
    user = info.context.get("user")
    return _employee_to_dict(user) if user else None


def resolve_my_payslip(root, info):
    user = info.context.get("user")
    return _payslip_for(user) if user else None


def resolve_employee_payslip(root, info, employeeId):
    # The actual bug: this resolver never checks that `employeeId`
    # belongs to the logged-in session, and never checks whether the
    # caller has any HR/admin permission at all. Being logged in as
    # ANY employee is enough to pull ANY other employee's payslip —
    # base salary, tunjangan, and bank account included — just by
    # supplying their numeric employee ID.
    emp = db.get_employee_by_id(employeeId)
    return _payslip_for(emp) if emp is not None else None


schema.query_type.fields["me"].resolve = resolve_me
schema.query_type.fields["myPayslip"].resolve = resolve_my_payslip
schema.query_type.fields["employeePayslip"].resolve = resolve_employee_payslip


# --- Auth / app plumbing --------------------------------------------

def current_user():
    employee_id = session.get("employee_id")
    if employee_id is None:
        return None
    return db.get_employee_by_id(employee_id)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def get_lang() -> str:
    lang = request.cookies.get("sasanahacker_lang", DEFAULT_LANG)
    return lang if lang in TRANSLATIONS else DEFAULT_LANG


@app.context_processor
def inject_globals():
    lang = get_lang()
    strings = TRANSLATIONS[lang]

    def t(key: str, **kwargs: object) -> str:
        text = strings.get(key, TRANSLATIONS[DEFAULT_LANG].get(key, key))
        return text.format(**kwargs) if kwargs else text

    return {
        "current_year": datetime.now().year,
        "lang": lang,
        "t": t,
        "user": current_user(),
    }


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        account = db.get_employee_by_username(username)
        if account is not None and account["password"] == password:
            session["employee_id"] = account["id"]
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no mutable state — the employee roster is a fixed
    # read-only seed dataset — so resetting just clears whatever
    # session the trainee is currently holding.
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/announcements")
@login_required
def announcements():
    return render_template("announcements.html")


@app.route("/graphql", methods=["GET"])
def graphql_info():
    return jsonify({
        "error": "GraphQL endpoint. Send a POST request with a JSON body containing a 'query' field.",
    }), 405


@app.route("/graphql", methods=["POST"])
def graphql_endpoint():
    # The whole internal HR API sits behind an employee login — this
    # isn't an open public endpoint — but that's the *only* access
    # control it has. Once inside with valid employee credentials,
    # nothing stops a query for someone else's data.
    user = current_user()
    if user is None:
        return jsonify({"errors": [{"message": "unauthorized"}]}), 401

    payload = request.get_json(silent=True) or {}
    query = payload.get("query", "")
    variables = payload.get("variables")
    operation_name = payload.get("operationName")

    result = graphql_sync(
        schema,
        query,
        variable_values=variables,
        operation_name=operation_name,
        context_value={"user": user},
    )

    response = {"data": result.data}
    if result.errors:
        response["errors"] = [str(err) for err in result.errors]
    return jsonify(response)


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
