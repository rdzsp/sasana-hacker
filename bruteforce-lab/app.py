import os
from datetime import datetime

from flask import Flask, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the login endpoint's lack of rate limiting, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-kelolain-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/bruteforce/kelolain/) instead of at the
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

# Kelolain has no public registration at all — it exists purely for
# Belanjain (the storefront) staff, so there's exactly one account, and
# its username is public knowledge by design: it's printed right on the
# login page (see login.html). The only thing standing between an
# attacker and the dashboard below is this one password.
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# Dummy stats shown on the dashboard purely for atmosphere — none of this
# is real or derived from the "registered users" list below.
DASHBOARD_STATS = {
    "customers": "18,204",
    "orders_today": "1,392",
    "open_tickets": "27",
    "revenue_month": "Rp 842.500.000",
}

# The actual payoff for cracking the password: customer records that
# registered on Belanjain (a separate public site this lab doesn't model)
# but are visible here because Kelolain is the staff tool used to manage
# them.
REGISTERED_USERS = [
    {
        "full_name": "Siti Rahayu",
        "email": "siti.rahayu@mailinator.com",
        "phone": "0812-3456-7890",
        "address": "Jl. Kenanga No. 12, Bandung",
    },
    {
        "full_name": "Bayu Firmansyah",
        "email": "bayu.firmansyah@mailinator.com",
        "phone": "0813-2345-6781",
        "address": "Jl. Merdeka No. 45, Surabaya",
    },
    {
        "full_name": "Dewi Anggraini",
        "email": "dewi.anggraini@mailinator.com",
        "phone": "0821-9876-5432",
        "address": "Jl. Sudirman No. 8, Jakarta Selatan",
    },
    {
        "full_name": "Fajar Ramadhan",
        "email": "fajar.ramadhan@mailinator.com",
        "phone": "0857-1122-3344",
        "address": "Jl. Diponegoro No. 21, Semarang",
    },
    {
        "full_name": "Nadia Kusuma",
        "email": "nadia.kusuma@mailinator.com",
        "phone": "0878-6655-4433",
        "address": "Jl. Gajah Mada No. 3, Medan",
    },
    {
        "full_name": "Rio Pratama",
        "email": "rio.pratama@mailinator.com",
        "phone": "0895-4433-2211",
        "address": "Jl. Ahmad Yani No. 67, Makassar",
    },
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
        "admin_username": ADMIN_USERNAME,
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

        # Intentionally vulnerable: no rate limiting, no attempt counter,
        # no account lockout, no CAPTCHA, and no artificial delay on a
        # failed attempt — just a plain string comparison against a
        # single known username. A brute-force tool (Hydra, Burp
        # Intruder, or a simple script) can send hundreds of login
        # requests per second against this endpoint with zero friction,
        # and nothing here will slow it down, flag it, or lock the
        # account out, no matter how many wrong passwords precede the
        # right one.
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["logged_in"] = True
            return redirect(url_for("dashboard"))
        error = True

    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    return render_template(
        "dashboard.html", stats=DASHBOARD_STATS, users=REGISTERED_USERS
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
