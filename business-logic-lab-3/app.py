import os
import random
from datetime import datetime

from flask import Flask, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is /dashboard never checking whether 2FA was completed,
# not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-masukin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/business-logic-flaws/masukin/) instead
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

# Masukin has no public registration — there's exactly one demo
# account, and it already has 2FA turned on (no enrollment flow to
# walk through). Its password is shown right on the login page, same as
# the other business-logic labs — guessing it was never the point.
DEMO_USERNAME = "nadia"
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "nadia123")
DEMO_FULL_NAME = "Nadia Kirana"
DEMO_EMAIL = "nadia.kirana@mailinator.com"

DOCUMENTS = [
    {"name": "KTP_Nadia_Kirana.pdf", "uploaded_at": "2026-02-14"},
    {"name": "Kontrak_Kerja_2026.pdf", "uploaded_at": "2026-01-05"},
    {"name": "Slip_Gaji_Juni_2026.pdf", "uploaded_at": "2026-07-01"},
    {"name": "Rekening_Koran_Mei_2026.pdf", "uploaded_at": "2026-06-03"},
]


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
        "user": session.get("logged_in", False),
        "demo_username": DEMO_USERNAME,
        "demo_password": DEMO_PASSWORD,
    }


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        if username == DEMO_USERNAME and password == DEMO_PASSWORD:
            # Password check passed — this is genuinely a "partial"
            # login: the account really does have 2FA turned on, and
            # otp_verified starts False on purpose, meant to gate
            # /dashboard until the code below is confirmed. See
            # /dashboard for why that gate never actually fires.
            session["logged_in"] = True
            session["otp_verified"] = False
            session["otp"] = f"{random.randint(0, 999999):06d}"
            return redirect(url_for("verify_2fa"))
        error = True
    return render_template("login.html", error=error)


@app.route("/verify-2fa", methods=["GET", "POST"])
def verify_2fa():
    if not session.get("logged_in"):
        return redirect(url_for("login"))

    error = None
    if request.method == "POST":
        submitted = request.form.get("otp", "")
        if submitted == session.get("otp"):
            session["otp_verified"] = True
            return redirect(url_for("dashboard"))
        error = True

    return render_template("verify_2fa.html", error=error, otp=session.get("otp"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no user-mutable state beyond the session itself (the
    # account and its documents are a fixed read-only seed dataset) —
    # resetting just clears whatever login/2FA state the trainee is
    # currently holding.
    session.clear()
    return {"status": "reset"}


@app.route("/dashboard")
def dashboard():
    # Intentionally vulnerable: this only checks that the password step
    # passed. The 2FA code page (/verify-2fa above) sets
    # session['otp_verified'] = True on success specifically so a
    # protected route could require it — but this route never actually
    # reads that flag. Nothing enforces that the trainee's browser ever
    # visits /verify-2fa at all; the redirect there after login is just
    # where the app *expects* the next click to go, not a real access
    # control boundary. A user (or an attacker holding a stolen
    # password-only session cookie) can request /dashboard directly —
    # via the URL bar, curl, or Burp Repeater — immediately after
    # /login succeeds, and land on the full account straight away.
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    return render_template("dashboard.html", full_name=DEMO_FULL_NAME, email=DEMO_EMAIL, documents=DOCUMENTS)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
