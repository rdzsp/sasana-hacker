import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is /api/register trusting whatever fields show up in the
# request body, not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-langganin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/business-logic-flaws/langganin/)
    instead of at the domain root. Standard, documented Flask/Werkzeug
    pattern for reverse-proxied sub-path deployments."""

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

PLANS = {
    "basic": {"name": "Basic", "price": "Gratis"},
    "premium": {"name": "Premium", "price": "Rp 149.000/bulan"},
}
DEFAULT_ROLE_ID = 2  # regular user; 1 = admin

PREMIUM_FEATURES = [
    "Export laporan ke Excel & PDF",
    "Analitik lanjutan & prediksi tren",
    "Dukungan prioritas 24/7",
    "Hapus watermark dari semua laporan",
    "Integrasi API tanpa batas",
]

# Registered first, before this lab was even a lab — a normal Basic
# account that went through registration exactly as the UI intends
# (plan defaults to "basic", role_id defaults to 2), kept around purely
# so there's something to compare a tampered registration against.
SEED_USERS = {
    "wati": {"username": "wati", "email": "wati.handayani@mailinator.com", "password": "wati123", "plan": "basic", "role_id": 2},
}

MONTHLY_REVENUE = "Rp 42.500.000"

USERS = {k: dict(v) for k, v in SEED_USERS.items()}


def get_user(username: str) -> dict | None:
    return USERS.get(username)


def current_user() -> dict | None:
    username = session.get("username")
    if username is None:
        return None
    return get_user(username)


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
    # account creation happens via the JavaScript in static/app.js
    # firing a fetch() POST to /api/register (see below), not a form
    # submission to this route. There is no plan selector and no role
    # selector anywhere on this page.
    return render_template("register.html")


@app.route("/api/register", methods=["POST"])
def api_register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip()
    password = data.get("password") or ""

    if not all([username, email, password]):
        return jsonify({"error": "semua field wajib diisi"}), 400
    if username in USERS:
        return jsonify({"error": "username sudah dipakai"}), 409

    # Intentionally vulnerable: classic mass assignment / autobinding.
    # The registration FORM only ever collects username/email/password,
    # and static/app.js always sends a JSON body with plan: "basic"
    # hardcoded right alongside them — there's no plan selector and no
    # role selector anywhere in the UI, and signing up for Premium is
    # supposed to require a separate checkout/payment flow this lab
    # doesn't even model. But this handler copies EVERY key present in
    # the request body straight into the new user record, including
    # keys the UI never sends at all. A request crafted or edited
    # outside the UI (Burp Repeater, curl, a replayed devtools Network
    # entry) can override plan to "premium" and unlock every paid
    # feature with no payment ever made, or add a role_id the form
    # never exposed to begin with (1 = admin) and walk straight into
    # the admin panel too — same root cause, same missing check, two
    # different escalations.
    new_user = {
        "username": username,
        "email": email,
        "password": password,
        "plan": data.get("plan", "basic"),
        "role_id": data.get("role_id", DEFAULT_ROLE_ID),
    }
    USERS[username] = new_user
    return jsonify({"status": "registered"}), 201


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        account = get_user(username)
        if account is not None and account["password"] == password:
            session["username"] = account["username"]
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Deletes every account created through /api/register during the
    # lab (including any self-upgraded Premium or self-promoted admin
    # account) and clears whatever session the trainee is currently
    # holding — restores exactly the one seed account in SEED_USERS.
    global USERS
    USERS = {k: dict(v) for k, v in SEED_USERS.items()}
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    plan = PLANS.get(user["plan"], PLANS["basic"])
    return render_template(
        "dashboard.html",
        user=user,
        plan=plan,
        is_premium=user["plan"] == "premium",
        is_admin=user["role_id"] == 1,
        premium_features=PREMIUM_FEATURES,
    )


@app.route("/admin")
@login_required
def admin():
    user = current_user()
    if user["role_id"] != 1:
        abort(403)
    return render_template("admin.html", accounts=USERS.values(), plans=PLANS, revenue=MONTHLY_REVENUE)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
