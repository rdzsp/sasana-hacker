import os
from collections import defaultdict
from datetime import datetime, timedelta

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the rate limiter's key including a spoofable header, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-waspadain-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/bruteforce/waspadain/) instead of at the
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

# Waspadain has no public registration at all — it exists purely for
# Jastipin (the buy-for-you service) staff, so there's exactly one
# account, and its username is public knowledge by design: it's printed
# right on the login page (see login.html).
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# After watching Amanin (bruteforce-lab-2) get bypassed via a spoofed
# X-Forwarded-For, Waspadain's team fixed that specific mistake — the IP
# used below really is the socket-level source address, not anything
# read from a request header. But they made a second, more subtle
# mistake while trying to be extra careful (see get_rate_limit_key()).
RATE_LIMIT_MAX_ATTEMPTS = 5
RATE_LIMIT_LOCKOUT_SECONDS = 60
# key -> {"count": int, "locked_until": datetime | None}
rate_limit_state = defaultdict(lambda: {"count": 0, "locked_until": None})

# Dummy stats shown on the dashboard purely for atmosphere — none of this
# is real or derived from the "registered users" list below.
DASHBOARD_STATS = {
    "customers": "5,238",
    "requests_in_progress": "184",
    "open_tickets": "9",
    "revenue_month": "Rp 214.750.000",
}

# The actual payoff for cracking the password: customer records that
# registered on Jastipin (a separate public site this lab doesn't model)
# but are visible here because Waspadain is the staff tool used to
# manage them.
REGISTERED_USERS = [
    {
        "full_name": "Putri Anjani",
        "email": "putri.anjani@mailinator.com",
        "phone": "0812-7788-9900",
        "address": "Jl. Diponegoro No. 14, Solo",
    },
    {
        "full_name": "Rangga Wibisono",
        "email": "rangga.wibisono@mailinator.com",
        "phone": "0821-3344-5566",
        "address": "Jl. Panglima Sudirman No. 9, Malang",
    },
    {
        "full_name": "Melati Suryani",
        "email": "melati.suryani@mailinator.com",
        "phone": "0838-9900-1122",
        "address": "Jl. Slamet Riyadi No. 28, Solo",
    },
    {
        "full_name": "Arya Kusumo",
        "email": "arya.kusumo@mailinator.com",
        "phone": "0857-6677-8899",
        "address": "Jl. Gatot Subroto No. 51, Bandung",
    },
    {
        "full_name": "Salsabila Putri",
        "email": "salsabila.putri@mailinator.com",
        "phone": "0878-1122-3344",
        "address": "Jl. Ir. H. Juanda No. 6, Bogor",
    },
    {
        "full_name": "Teguh Prasetya",
        "email": "teguh.prasetya@mailinator.com",
        "phone": "0895-5566-7788",
        "address": "Jl. Pemuda No. 37, Semarang",
    },
]


def get_rate_limit_key() -> str:
    # Correctly fixed the mistake from Amanin (bruteforce-lab-2): this is
    # the real, socket-level source address (request.remote_addr), not
    # anything read from a client-supplied header — spoofing
    # X-Forwarded-For does nothing here.
    ip = request.remote_addr or "unknown"

    # Intentionally vulnerable, in a more subtle way: the rate-limit key
    # also folds in the User-Agent header, on a reasonable-sounding but
    # flawed rationale — "the whole office shares one public IP, keying
    # on IP alone would lock every single staff member out together the
    # moment one of them mistypes their password a few times." That's a
    # real operational concern, but User-Agent is exactly as spoofable as
    # X-Forwarded-For was in Amanin: it's an ordinary request header the
    # client sends and the server has no way to verify. An attacker can
    # set it to a brand-new value on every request (e.g. `curl -A
    # "attempt-1"`, `curl -A "attempt-2"`, ...) while their real IP never
    # changes, and the rate limiter — which only ever looks at the
    # combined (ip, user_agent) key — treats every attempt as coming from
    # a different "client" behind that IP, so the lockout counter for any
    # single key never has a chance to accumulate.
    user_agent = request.headers.get("User-Agent", "unknown")
    return f"{ip}|{user_agent}"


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
        key = get_rate_limit_key()
        state = rate_limit_state[key]
        now = datetime.now()

        if state["locked_until"] and now < state["locked_until"]:
            locked = True
        else:
            if state["locked_until"] and now >= state["locked_until"]:
                # Cooldown window passed — this key gets a clean slate.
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
    # Wipes every (ip, user_agent) key's attempt counter/lockout (and any
    # logged-in session) — lets a trainee re-run the bypass demo from
    # scratch without waiting out a real cooldown window or restarting
    # the container.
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
