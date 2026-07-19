import os
from datetime import datetime
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the add-address endpoint trusting a client-supplied
# user_id, not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-alamatin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/idor/alamatin/) instead of at the domain
    root. Standard, documented Flask/Werkzeug pattern for reverse-proxied
    sub-path deployments."""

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


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        account = db.get_user_by_username(username)
        if account is not None and account["password"] == password:
            session["user_id"] = account["id"]
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Restores the addresses table to its seed state (see db.py) and
    # clears whatever session the trainee is currently holding — wipes
    # any address added during the lab, including one an attacker
    # planted into the victim's account.
    db.reset_db()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    addresses = db.list_addresses_for_user(user["id"])
    return render_template("dashboard.html", addresses=addresses)


@app.route("/address/add", methods=["GET", "POST"])
@login_required
def add_address():
    user = current_user()

    if request.method == "POST":
        # Intentionally vulnerable: the form below pre-fills a hidden
        # `user_id` field with the current session's own id — a
        # convenience shortcut so this handler doesn't have to look the
        # session up itself for the owner — but the value is trusted
        # exactly as submitted, with no check that it actually matches
        # session['user_id']. It's an ordinary form field like any other,
        # so an attacker can simply change it: submitting user_id=1 (the
        # victim's id) while logged in as the attacker (id 2, their own
        # perfectly valid session) inserts the new address into the
        # VICTIM's account instead of the attacker's own. This is an
        # IDOR on a write path rather than a read — sometimes called
        # "IDOR via mass assignment" — and it's just as much a broken
        # object-level authorization bug as reading someone else's data
        # would be, just in the opposite direction: planting data into
        # an account instead of exfiltrating it.
        target_user_id = request.form.get("user_id", type=int) or user["id"]
        db.add_address(
            user_id=target_user_id,
            label=request.form.get("label", ""),
            full_address=request.form.get("full_address", ""),
            city=request.form.get("city", ""),
            postal_code=request.form.get("postal_code", ""),
        )
        return redirect(url_for("dashboard"))

    return render_template("add_address.html", user=user)


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
