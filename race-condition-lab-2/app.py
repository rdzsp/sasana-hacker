import os
import time
from datetime import datetime, timedelta
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is /trial/claim's missing locking, not session-cookie
# forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-cobain-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/race-condition/cobain/) instead of at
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

# Cobain has no public registration — there's exactly one demo account,
# shown right on the login page.
DEMO_USERNAME = "dimas"
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "dimas123")
DEMO_FULL_NAME = "Dimas Anggara"

PREMIUM_FEATURES = [
    "Streaming kualitas 4K Ultra HD",
    "Download buat ditonton offline",
    "Tanpa iklan sama sekali",
    "Akses semua konten eksklusif",
    "Nonton di 4 perangkat sekaligus",
]

# Per-account mutable state, held as plain in-memory values on purpose —
# what makes this lab vulnerable isn't the storage backend, it's that
# /trial/claim below reads trial_claimed, then (after a deliberate gap)
# writes it, as two separate, unguarded steps instead of one atomic
# "claim only if not already claimed" operation. reset() restores all
# three to their starting values.
trial_claimed = False
trial_months = 0
claims = []


def current_user():
    return {"username": DEMO_USERNAME, "full_name": DEMO_FULL_NAME} if session.get("logged_in") else None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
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
            session["logged_in"] = True
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Restores the trial to its never-claimed state and clears every
    # claim recorded during the lab (including any that only
    # "succeeded" because of the race), then clears whatever session
    # the trainee is currently holding.
    global trial_claimed, trial_months, claims
    trial_claimed = False
    trial_months = 0
    claims = []
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    premium_until = None
    if trial_months > 0:
        premium_until = (datetime.now() + timedelta(days=30 * trial_months)).strftime("%d %B %Y")
    return render_template(
        "dashboard.html",
        trial_months=trial_months,
        premium_until=premium_until,
        is_premium=trial_months > 0,
        premium_features=PREMIUM_FEATURES,
        claims=list(reversed(claims)),
    )


@app.route("/trial/claim", methods=["POST"])
@login_required
def claim_trial():
    global trial_claimed, trial_months

    # Intentionally vulnerable: reads the claimed flag into a local
    # variable here...
    already_claimed = trial_claimed

    # ...then simulates a call this app would realistically make to
    # provision the trial on a media-licensing/entitlements backend
    # before finalizing the claim — exactly the kind of network I/O
    # that widens a race window in real production systems. Nothing
    # holds a lock across this gap, so while one request is "waiting"
    # here, another request for the same account can run this exact
    # same sequence in parallel (the dev server below is started with
    # threaded=True specifically so concurrent requests are actually
    # handled in parallel threads, not queued one at a time) and read
    # the SAME already_claimed=False before either of them has written
    # anything back.
    time.sleep(1)

    # ...and only now checks the flag that was read a full second ago,
    # and writes the result back — as two separate steps with no lock
    # guarding "check, then act" together, and no atomic "claim only if
    # still unclaimed" operation. If several claim requests for this
    # account all land within that one-second window, every one of
    # them reads the same already_claimed=False, every one of them
    # passes this check, and every one of them grants its own extra
    # month — a benefit that was only ever supposed to be handed out
    # once per account.
    if already_claimed:
        return jsonify({"error": "trial already claimed"}), 400

    trial_claimed = True
    trial_months += 1
    claims.append({"timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3], "trial_months_after": trial_months})
    return jsonify({"status": "claimed", "trial_months": trial_months})


if __name__ == "__main__":
    # threaded=True is what actually makes this exploitable over real
    # HTTP: Werkzeug's dev server otherwise handles one request at a
    # time, which would serialize every "concurrent" request and hide
    # the race entirely regardless of how the handler above is written.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), threaded=True)
