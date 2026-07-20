import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is /donate trusting a client-supplied (and unsigned) amount,
# not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-bagiin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/business-logic-flaws/bagiin/) instead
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

# Victim registered first (id 1), attacker second (id 2) — same
# incrementing-ID convention as the other labs. Melati is a creator
# persona who receives support from her audience; Andra is an ordinary
# supporter account, seeded with 30,000 koin as if he'd already topped
# up once before this lab handed him the account.
MINIMUM_DONATION = 10_000
TOPUP_AMOUNT = 50_000

USERS = {
    "melati": {
        "id": 1,
        "username": "melati",
        "password": "melati123",
        "full_name": "Melati Ayu",
        "bio": "Content creator & streamer. Makasih udah mampir!",
        "balance": 50_000,
        "is_creator": True,
    },
    "andra": {
        "id": 2,
        "username": "andra",
        "password": "andra123",
        "full_name": "Andra Wibowo",
        "bio": None,
        "balance": 30_000,
        "is_creator": False,
    },
}

STARTING_BALANCE = {username: user["balance"] for username, user in USERS.items()}

# Every donation ever sent, newest first — reset() below clears this.
donations = []


def get_user_by_username(username: str) -> dict | None:
    return USERS.get(username)


def current_user() -> dict | None:
    username = session.get("username")
    if username is None:
        return None
    return get_user_by_username(username)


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
        "minimum_donation": MINIMUM_DONATION,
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
        account = get_user_by_username(username)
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
    # Restores every account's balance to its seed value and clears
    # every donation sent during the lab (whether a real one or a
    # sign-flipped one), then clears whatever session the trainee is
    # currently holding.
    for username, starting_balance in STARTING_BALANCE.items():
        USERS[username]["balance"] = starting_balance
    donations.clear()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    creators = [u for u in USERS.values() if u["is_creator"] and u["username"] != user["username"]]
    sent = [d for d in donations if d["from_username"] == user["username"]]
    return render_template("dashboard.html", creators=creators, sent=sent)


@app.route("/topup", methods=["POST"])
@login_required
def topup():
    # Purely a convenience feature — adds a fixed amount to the current
    # account's OWN balance, simulating a top-up purchase with no real
    # payment gateway behind it. Never touches anyone else's balance, so
    # there's nothing to exploit here; it's only what explains where
    # 30,000/50,000 came from in the first place.
    user = current_user()
    USERS[user["username"]]["balance"] += TOPUP_AMOUNT
    return jsonify({"status": "topped_up", "balance": USERS[user["username"]]["balance"]})


@app.route("/creator/<username>")
@login_required
def creator_profile(username):
    creator = get_user_by_username(username)
    if creator is None or not creator["is_creator"]:
        abort(404)
    return render_template("creator.html", creator=creator)


@app.route("/donate/<username>", methods=["POST"])
@login_required
def donate(username):
    donor = current_user()
    creator = get_user_by_username(username)
    if creator is None or not creator["is_creator"]:
        abort(404)
    if creator["username"] == donor["username"]:
        return jsonify({"error": "cannot donate to yourself"}), 400

    data = request.get_json(silent=True) or {}
    try:
        amount = int(data.get("amount"))
    except (TypeError, ValueError):
        return jsonify({"error": "invalid amount"}), 400
    message = (data.get("message") or "").strip()

    # This LOOKS like it protects the donor from overdrawing their own
    # balance ("you can't send more than you have") — but it only
    # catches amount being too LARGE, never amount being negative. A
    # negative amount is always less than donor['balance'], so it sails
    # straight through this check.
    if amount > donor["balance"]:
        return jsonify({"error": "insufficient balance"}), 400

    # Intentionally vulnerable: the donation FORM on the creator's
    # profile page enforces a minimum of Rp 10.000 client-side (the
    # amount input's min attribute, and static/app.js re-checks it
    # before ever firing the request) — but this handler never
    # re-validates that amount is positive, let alone >= the minimum,
    # server-side. A request crafted or edited outside the UI (Burp
    # Repeater, curl, a replayed devtools Network entry) can submit a
    # NEGATIVE amount instead, and the arithmetic below runs in
    # reverse: subtracting a negative amount from the donor's balance
    # ADDS to it, and adding a negative amount to the creator's balance
    # SUBTRACTS from it — the donor walks away richer and the creator
    # they "donated" to is the one who actually lost money.
    donor["balance"] -= amount
    creator["balance"] += amount

    donations.insert(
        0,
        {
            "from_username": donor["username"],
            "to_username": creator["username"],
            "amount": amount,
            "message": message,
        },
    )
    return jsonify({"status": "donated", "donor_balance": donor["balance"]})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
