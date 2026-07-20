import os
import random
from datetime import datetime

from flask import Flask, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the OTP step's lack of rate limiting, not session-cookie
# forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-transferin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/bruteforce/transferin/) instead of at
    the domain root. Standard, documented Flask/Werkzeug pattern for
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

# Transferin has no public registration — there's exactly one demo
# account, and unlike the password-bruteforce labs (Kelolain, Amanin),
# both its username AND password are shown right on the login page.
# Guessing the password was never the point of this lab; what happens
# after a correct password is.
DEMO_USERNAME = "dewi"
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "dewi123")

ACCOUNT = {
    "full_name": "Dewi Anggraini",
    "account_number": "1080-2274-6631",
    "balance": "Rp 84.250.000",
}

TRANSACTIONS = [
    {"date": "2026-07-18", "description": "Transfer masuk - Gaji Juli", "amount": "+ Rp 12.500.000"},
    {"date": "2026-07-15", "description": "Transfer keluar - PLN Prabayar", "amount": "- Rp 350.000"},
    {"date": "2026-07-12", "description": "Transfer keluar - Sewa Apartemen", "amount": "- Rp 4.200.000"},
    {"date": "2026-07-05", "description": "Transfer masuk - Refund Tiket", "amount": "+ Rp 1.150.000"},
    {"date": "2026-07-01", "description": "Transfer keluar - Cicilan Mobil", "amount": "- Rp 3.800.000"},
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
            # First factor passed. Generate a fresh 6-digit OTP and stash
            # it in the session — in a real deployment this would also
            # be sent by SMS; there's no SMS gateway here, so the OTP
            # simply lives server-side until it's verified or the login
            # flow is restarted.
            session["otp"] = f"{random.randint(0, 999999):06d}"
            session["otp_pending"] = True
            session.pop("logged_in", None)
            return redirect(url_for("verify_otp"))
        error = True
    return render_template("login.html", error=error)


@app.route("/verify-otp", methods=["GET", "POST"])
def verify_otp():
    if not session.get("otp_pending"):
        return redirect(url_for("login"))

    error = None
    if request.method == "POST":
        submitted = request.form.get("otp", "")
        # Intentionally vulnerable: this comparison runs against
        # whatever OTP is sitting in the session with absolutely no
        # attempt counter, no lockout, no CAPTCHA, and no delay between
        # tries — not even the flat per-IP rate limiter Amanin added
        # after Kelolain's incident. The OTP itself also never expires
        # or regenerates on a failed attempt, so it stays a fixed,
        # six-digit (1,000,000-combination) target for as long as the
        # trainee keeps this login flow open. A brute-force tool (Burp
        # Intruder, ffuf, a simple script looping 000000-999999) can
        # fire attempts against this endpoint as fast as the server will
        # accept them until one lands.
        if submitted == session.get("otp"):
            session["logged_in"] = True
            session.pop("otp", None)
            session.pop("otp_pending", None)
            return redirect(url_for("dashboard"))
        error = True

    return render_template("verify_otp.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no user-mutable state beyond the session itself (the
    # account balance and transaction history are a fixed read-only seed
    # dataset) — resetting just clears whatever login/OTP state the
    # trainee is currently holding.
    session.clear()
    return {"status": "reset"}


@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    return render_template("dashboard.html", account=ACCOUNT, transactions=TRANSACTIONS)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
