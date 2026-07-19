import os
from collections import defaultdict
from datetime import datetime, timedelta

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the rate limiter trusting a spoofable header, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-amanin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/bruteforce/amanin/) instead of at the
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

# Amanin has no public registration at all — it exists purely for Titipin
# (the drop-off service) staff, so there's exactly one account, and its
# username is public knowledge by design: it's printed right on the login
# page (see login.html).
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# After a prior incident (see Kelolain, bruteforce-lab), Amanin's team
# added a rate limiter: too many failed attempts from one IP locks that
# IP out for a cooldown window.
RATE_LIMIT_MAX_ATTEMPTS = 5
RATE_LIMIT_LOCKOUT_SECONDS = 60
# ip -> {"count": int, "locked_until": datetime | None}
rate_limit_state = defaultdict(lambda: {"count": 0, "locked_until": None})

# Dummy stats shown on the dashboard purely for atmosphere — none of this
# is real or derived from the "registered users" list below.
DASHBOARD_STATS = {
    "customers": "9,417",
    "packages_in_transit": "612",
    "open_tickets": "14",
    "revenue_month": "Rp 356.200.000",
}

# The actual payoff for cracking the password: customer records that
# registered on Titipin (a separate public site this lab doesn't model)
# but are visible here because Amanin is the staff tool used to manage
# them.
REGISTERED_USERS = [
    {
        "full_name": "Wulan Kartika",
        "email": "wulan.kartika@mailinator.com",
        "phone": "0817-2233-4455",
        "address": "Jl. Cendrawasih No. 5, Yogyakarta",
    },
    {
        "full_name": "Hendra Gunawan",
        "email": "hendra.gunawan@mailinator.com",
        "phone": "0822-8899-0011",
        "address": "Jl. Pahlawan No. 33, Malang",
    },
    {
        "full_name": "Intan Permatasari",
        "email": "intan.permatasari@mailinator.com",
        "phone": "0838-4455-6677",
        "address": "Jl. Veteran No. 19, Denpasar",
    },
    {
        "full_name": "Yusuf Maulana",
        "email": "yusuf.maulana@mailinator.com",
        "phone": "0856-1029-3847",
        "address": "Jl. Imam Bonjol No. 7, Palembang",
    },
    {
        "full_name": "Ratna Sari Dewi",
        "email": "ratna.saridewi@mailinator.com",
        "phone": "0877-5566-7788",
        "address": "Jl. Ahmad Dahlan No. 41, Pekanbaru",
    },
    {
        "full_name": "Doni Kurniawan",
        "email": "doni.kurniawan@mailinator.com",
        "phone": "0896-3344-5566",
        "address": "Jl. Sultan Hasanuddin No. 2, Balikpapan",
    },
]


def get_client_ip() -> str:
    # Intentionally vulnerable: trusts the client-supplied X-Forwarded-For
    # header directly as "the" IP to rate-limit on, with no concept of a
    # trusted proxy allowlist and no picking the correct hop. In a real
    # deployment behind a reverse proxy, X-Forwarded-For is a
    # comma-separated chain that each proxy APPENDS to — only the proxy's
    # own hop can be trusted, and even then only the right-most entries
    # added by proxies you actually control, never the left-most one,
    # which is whatever the original client claimed about itself. This
    # code takes that leftmost, fully attacker-controlled value at face
    # value. Since the header itself is just an ordinary request header,
    # an attacker can send a brand-new made-up value on every single
    # request (e.g. `-H "X-Forwarded-For: 203.0.113.7"`, incrementing an
    # octet each time) and the rate limiter below will treat every
    # attempt as coming from a fresh IP with zero history — the lockout
    # counter never has a chance to accumulate against any one "identity".
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.remote_addr or "unknown"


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
    locked = False

    if request.method == "POST":
        ip = get_client_ip()
        state = rate_limit_state[ip]
        now = datetime.now()

        if state["locked_until"] and now < state["locked_until"]:
            locked = True
        else:
            if state["locked_until"] and now >= state["locked_until"]:
                # Cooldown window passed — this "IP" gets a clean slate.
                state["count"] = 0
                state["locked_until"] = None

            username = request.form.get("username", "")
            password = request.form.get("password", "")
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                state["count"] = 0
                state["locked_until"] = None
                session["logged_in"] = True
                return redirect(url_for("dashboard"))

            state["count"] += 1
            if state["count"] >= RATE_LIMIT_MAX_ATTEMPTS:
                state["locked_until"] = now + timedelta(seconds=RATE_LIMIT_LOCKOUT_SECONDS)
                locked = True
            error = True

    return render_template("login.html", error=error, locked=locked)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Wipes every IP's attempt counter/lockout (and any logged-in
    # session) — lets a trainee re-run the bypass demo from scratch
    # without waiting out a real cooldown window or restarting the
    # container.
    rate_limit_state.clear()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
def dashboard():
    if not session.get("logged_in"):
        return redirect(url_for("login"))
    return render_template(
        "dashboard.html", stats=DASHBOARD_STATS, users=REGISTERED_USERS
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
