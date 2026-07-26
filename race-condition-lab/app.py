import os
import time
from datetime import datetime
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is /wallet/withdraw's missing locking, not session-cookie
# forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-tarikin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/race-condition/tarikin/) instead of at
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

# Tarikin has no public registration — there's exactly one demo account,
# shown right on the login page.
DEMO_USERNAME = "sari"
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "sari123")
DEMO_FULL_NAME = "Sari Kusuma"
STARTING_BALANCE = 100_000

# Per-account mutable state, held as plain in-memory values on purpose —
# what makes this lab vulnerable isn't the storage backend, it's that
# /wallet/withdraw below reads wallet_balance, then (after a deliberate
# gap) writes it back, as two separate, unguarded steps instead of one
# atomic "decrement if sufficient" operation. reset() restores both to
# their starting values.
wallet_balance = STARTING_BALANCE
transactions = []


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
    # Restores the wallet balance and clears every transaction recorded
    # during the lab (including any that only "succeeded" because of
    # the race below), then clears whatever session the trainee is
    # currently holding.
    global wallet_balance, transactions
    wallet_balance = STARTING_BALANCE
    transactions = []
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", balance=wallet_balance, transactions=list(reversed(transactions)))


@app.route("/wallet/withdraw", methods=["POST"])
@login_required
def withdraw():
    global wallet_balance

    data = request.get_json(silent=True) or request.form
    try:
        amount = int(data.get("amount"))
    except (TypeError, ValueError):
        return jsonify({"error": "invalid amount"}), 400
    if amount <= 0:
        return jsonify({"error": "invalid amount"}), 400

    # Intentionally vulnerable: reads the current balance into a local
    # variable here...
    current_balance = wallet_balance

    # ...then simulates a call this app would realistically make to an
    # external fraud-detection or payment-gateway service before
    # finalizing a withdrawal — exactly the kind of network I/O that
    # widens a race window in real production systems. Nothing holds a
    # lock across this gap, so while one request is "waiting" here,
    # another request for the same account can run this exact same
    # sequence in parallel (the dev server below is started with
    # threaded=True specifically so concurrent requests are actually
    # handled in parallel threads, not queued one at a time) and read
    # the SAME current_balance before either of them has written
    # anything back.
    time.sleep(1)

    # ...and only now checks sufficiency against the balance that was
    # read a full second ago, and writes the result back — as two
    # separate steps with no lock guarding "check, then act" together,
    # and no atomic "decrement only if the row's current value is still
    # sufficient" query. If five withdrawal requests for this account
    # all land within that one-second window, every one of them reads
    # the same starting balance, every one of them passes this check,
    # and every one of them writes its own deduction — the account can
    # end up far more overdrawn than its real starting balance ever
    # allowed.
    if amount > current_balance:
        return jsonify({"error": "insufficient balance", "balance": current_balance}), 400

    wallet_balance = current_balance - amount
    transactions.append(
        {
            "amount": amount,
            "balance_after": wallet_balance,
            "timestamp": datetime.now().strftime("%H:%M:%S.%f")[:-3],
        }
    )
    return jsonify({"status": "withdrawn", "amount": amount, "balance": wallet_balance})


if __name__ == "__main__":
    # threaded=True is what actually makes this exploitable over real
    # HTTP: Werkzeug's dev server otherwise handles one request at a
    # time, which would serialize every "concurrent" request and hide
    # the race entirely regardless of how the handler above is written.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), threaded=True)
