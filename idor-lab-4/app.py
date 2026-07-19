import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is a forgotten legacy API version, not session-cookie
# forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-aturin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/idor/aturin/) instead of at the domain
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
    # any edit or delete made during the lab through either API version.
    db.reset_db()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    addresses = db.list_addresses_for_user(user["id"])
    return render_template("dashboard.html", addresses=addresses)


@app.route("/address/<int:address_id>/edit")
@login_required
def edit_address_page(address_id):
    # This page only ever renders the edit FORM — the actual save happens
    # via the JavaScript in static/app.js firing a PUT to /api/v2/...
    # (see below), not a form POST to this Flask route. Ownership IS
    # checked here, on purpose: this route is part of the current,
    # correctly-guarded UI, so simply visiting another account's edit
    # page must not leak that address's details by pre-filling the form
    # with them — that would be a read-IDOR baked into the "fixed" side
    # of the app, a different bug from (and a spoiler for) the one this
    # lab is actually built to teach, which is specifically about the
    # abandoned /api/v1/ endpoints below.
    user = current_user()
    address = db.get_address(address_id)
    if address is None or address["user_id"] != user["id"]:
        abort(404)
    return render_template("edit_address.html", address=address)


@app.route("/api/v2/addresses/<int:address_id>", methods=["PUT", "DELETE"])
def api_v2_address(address_id):
    # This is the endpoint the UI actually calls today — the dashboard's
    # Delete button and the edit page's Save button both fire XHR
    # (fetch()) requests here, never a normal form submission. Fixed:
    # ownership is checked before allowing either PUT or DELETE to
    # proceed, exactly the check the very first IDOR lab (Tagihin) and
    # Ubahin were both missing.
    user = current_user()
    if user is None:
        return jsonify({"error": "unauthorized"}), 401

    address = db.get_address(address_id)
    if address is None:
        return jsonify({"error": "not found"}), 404
    if address["user_id"] != user["id"]:
        return jsonify({"error": "forbidden"}), 403

    if request.method == "DELETE":
        db.delete_address(address_id)
        return jsonify({"status": "deleted"})

    data = request.get_json(silent=True) or {}
    db.update_address(
        address_id=address_id,
        label=data.get("label", address["label"]),
        full_address=data.get("full_address", address["full_address"]),
        city=data.get("city", address["city"]),
        postal_code=data.get("postal_code", address["postal_code"]),
    )
    return jsonify({"status": "updated"})


@app.route("/api/v1/addresses/<int:address_id>", methods=["PUT", "DELETE"])
def api_v1_address(address_id):
    # Intentionally vulnerable: this is the OLD API version, from before
    # the ownership check in api_v2_address() above was added. Once v2
    # shipped, static/app.js was updated to call it instead — but nobody
    # ever deleted this route, disabled it, or even added a deprecation
    # warning. It's still fully wired up, still accepts requests from
    # anyone holding a valid session, and still resolves the address
    # purely by its id with NO check that it belongs to the logged-in
    # user before mutating it. The UI itself never links here anymore —
    # there's no button, no fetch() call, nothing in the rendered HTML
    # that references /api/v1/ at all — so this is only reachable by
    # someone who already knows (or guesses, or found in old
    # documentation/a mobile app that was never updated/a proxy history)
    # that the v1 path still exists. A direct request to it (curl,
    # Postman, Burp Repeater) bypasses the fixed v2 endpoint entirely.
    user = current_user()
    if user is None:
        return jsonify({"error": "unauthorized"}), 401

    address = db.get_address(address_id)
    if address is None:
        return jsonify({"error": "not found"}), 404

    if request.method == "DELETE":
        db.delete_address(address_id)
        return jsonify({"status": "deleted"})

    data = request.get_json(silent=True) or {}
    db.update_address(
        address_id=address_id,
        label=data.get("label", address["label"]),
        full_address=data.get("full_address", address["full_address"]),
        city=data.get("city", address["city"]),
        postal_code=data.get("postal_code", address["postal_code"]),
    )
    return jsonify({"status": "updated"})


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
