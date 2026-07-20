import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is /api/register trusting a client-supplied role, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-naikin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/privilege-escalation/naikin/) instead of
    at the domain root. Standard, documented Flask/Werkzeug pattern for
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


@app.route("/register")
def register():
    # Registration itself only ever renders this FORM — the actual
    # account creation happens via the JavaScript in static/app.js firing
    # a fetch() POST to /api/register (see below), not a form submission
    # to this route.
    return render_template("register.html")


@app.route("/api/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip()
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    # Intentionally vulnerable: the registration FORM never exposes a
    # role field anywhere — there's no dropdown, no hidden input, nothing
    # in the rendered HTML that mentions "role" or "admin" at all. The
    # only place "role" appears is inside the JSON body that
    # static/app.js builds client-side, where it's hardcoded to 2
    # (regular employee) right alongside the fields the form actually
    # collects. But this handler trusts whatever value shows up in that
    # JSON body instead of hardcoding role=2 itself server-side — so a
    # request crafted or edited outside the UI (Burp Repeater, curl, the
    # browser devtools Network tab replayed with an edited body) can set
    # role to 1 and walk straight into an admin account nobody
    # provisioned, no matter what the form on screen ever offered.
    role = data.get("role", 2)
    try:
        role = int(role)
    except (TypeError, ValueError):
        role = 2
    if role not in (1, 2):
        role = 2

    if not all([full_name, email, username, password]):
        return jsonify({"error": "all fields are required"}), 400
    if db.get_user_by_username(username) is not None:
        return jsonify({"error": "username already taken"}), 409

    db.create_user(full_name, email, username, password, role)
    return jsonify({"status": "registered"}), 201


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        account = db.get_user_by_username(username)
        if account is not None and account["password"] == password:
            session["user_id"] = account["id"]
            # The only place role is ever consulted again after
            # registration — a regular account lands on the ordinary
            # self-service dashboard, an admin account (role 1) lands on
            # the HR admin panel instead.
            if account["role"] == 1:
                return redirect(url_for("admin"))
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Deletes every account created through /api/register during the lab
    # (including any self-promoted admin account) and clears whatever
    # session the trainee is currently holding — restores exactly the two
    # seed accounts in db.py.
    db.reset_db()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    return render_template("dashboard.html", user=user)


@app.route("/admin")
@login_required
def admin():
    user = current_user()
    if user["role"] != 1:
        abort(403)
    return render_template("admin.html", employees=db.EMPLOYEES, accounts=db.list_users())


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
