import os
from datetime import datetime
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is POST /jobs missing a role check, not session-cookie
# forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-lokerin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/privilege-escalation/lokerin/) instead
    of at the domain root. Standard, documented Flask/Werkzeug pattern
    for reverse-proxied sub-path deployments."""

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


def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return db.get_user_by_id(user_id)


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


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        role = request.form.get("role", "job_seeker")
        if role not in ("job_seeker", "company"):
            role = "job_seeker"
        company_name = request.form.get("company_name", "").strip() or None
        if role == "job_seeker":
            company_name = None

        if not all([full_name, email, username, password]) or (role == "company" and not company_name):
            error = "missing"
        elif db.get_user_by_username(username) is not None:
            error = "taken"
        else:
            db.create_user(full_name, email, username, password, role, company_name)
            return redirect(url_for("login"))
    return render_template("register.html", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        account = db.get_user_by_username(username)
        if account is not None and account["password"] == password:
            session["user_id"] = account["id"]
            return redirect(url_for("board"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Deletes every job posted through POST /jobs during the lab
    # (including any a job_seeker account managed to create) and every
    # account created after the two seeds, then clears whatever session
    # the trainee is currently holding.
    db.reset_db()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/board")
@login_required
def board():
    return render_template("board.html", jobs=db.list_jobs())


@app.route("/post-job")
@login_required
def post_job_page():
    # This page only ever renders the FORM — the actual job gets created
    # by the JavaScript in static/app.js firing a fetch() POST to /jobs
    # (see below), not a submission to this route. The link to this page
    # is only shown in the nav for company accounts, and a job_seeker who
    # browses here directly gets bounced straight back to the board —
    # a correctly-guarded page. The bug isn't here.
    user = current_user()
    if user["role"] != "company":
        return redirect(url_for("board"))
    return render_template("post_job.html")


@app.route("/jobs", methods=["GET", "POST"])
def jobs_api():
    user = current_user()
    if user is None:
        return jsonify({"error": "unauthorized"}), 401

    if request.method == "GET":
        jobs = [dict(job) for job in db.list_jobs()]
        return jsonify({"jobs": jobs})

    # Intentionally vulnerable: the page at /post-job (above) is properly
    # gated to company accounts only, and the nav never links here for a
    # job_seeker either — but this is the endpoint that page's JS
    # actually calls, and it was never given the same role check. It
    # only confirms *someone* is logged in, never *which* role they hold,
    # so any authenticated session — job_seeker included — can POST a
    # brand-new listing exactly as if they were the company they work
    # for. A classic case of a page being guarded while the API
    # underneath it isn't: real access control has to live at the
    # endpoint, not just in which links the UI happens to render.
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    location = (data.get("location") or "").strip()
    salary_range = (data.get("salary_range") or "").strip()
    employment_type = (data.get("employment_type") or "").strip()

    if not all([title, description, location, salary_range, employment_type]):
        return jsonify({"error": "all fields are required"}), 400

    company_name = user["company_name"] or user["full_name"]
    db.create_job(user["id"], company_name, title, description, location, salary_range, employment_type)
    return jsonify({"status": "created"}), 201


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
