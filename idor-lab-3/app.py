import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the edit/delete endpoints missing an ownership check,
# not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-ubahin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/idor/ubahin/) instead of at the domain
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
    # clears whatever session the trainee is currently holding — undoes
    # any edit or delete made during the lab, including one made to an
    # address that isn't the trainee's own.
    db.reset_db()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    addresses = db.list_addresses_for_user(user["id"])
    return render_template("dashboard.html", addresses=addresses)


@app.route("/address/<int:address_id>/edit", methods=["GET", "POST"])
@login_required
def edit_address(address_id):
    address = db.get_address(address_id)
    if address is None:
        abort(404)

    if request.method == "POST":
        # Intentionally vulnerable, finding #1: the dashboard only ever
        # links here with one of the current user's OWN address ids, but
        # this route accepts any address_id and never checks it against
        # current_user()["id"] before updating it — it just looks the
        # address up by id and overwrites whatever fields were submitted,
        # regardless of who actually owns it. Since address ids are a
        # single sequential counter shared by every account (1, 2, 3,
        # 4, ...), a logged-in attacker can silently rewrite any other
        # account's saved address just by walking that counter, using
        # nothing but their own perfectly valid session.
        db.update_address(
            address_id=address_id,
            label=request.form.get("label", ""),
            full_address=request.form.get("full_address", ""),
            city=request.form.get("city", ""),
            postal_code=request.form.get("postal_code", ""),
        )
        return redirect(url_for("dashboard"))

    return render_template("edit_address.html", address=address)


@app.route("/address/<int:address_id>/delete", methods=["POST"])
@login_required
def delete_address(address_id):
    # Intentionally vulnerable, finding #2, same missing check as
    # edit_address() above but for deletion instead of modification: no
    # comparison between this address's owner_id and the logged-in
    # user's id before deleting it. An attacker doesn't even need to see
    # the victim's dashboard to pull this off blind — every address id
    # not covered by their own account is fair game.
    db.delete_address(address_id)
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
