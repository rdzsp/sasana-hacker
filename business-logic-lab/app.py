import os
from datetime import datetime
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is /checkout trusting a client-supplied price, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-belanjain-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/business-logic-flaws/belanjain/) instead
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

# Belanjain has no public registration — there's exactly one demo
# account, shown right on the login page. Its starting wallet balance is
# deliberately smaller than any single product's real price, so a
# successful purchase of anything at its real, listed price is
# impossible from this balance alone — proof that any purchase which DID
# go through only did so because the price actually charged wasn't the
# real one.
DEMO_USERNAME = "citra"
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "citra123")
STARTING_BALANCE = 500_000

PRODUCTS = {
    1: {"id": 1, "name": "Sepatu Lari ProRun X1", "price": 850_000},
    2: {"id": 2, "name": "Smartwatch Vital X", "price": 1_200_000},
    3: {"id": 3, "name": "Headphone BassMax Wireless", "price": 650_000},
    4: {"id": 4, "name": "Tas Ransel Traveler 40L", "price": 480_000},
}

# Per-account mutable state — reset() below restores both to their
# starting values.
wallet_balance = STARTING_BALANCE
orders = []


def get_product(product_id):
    return PRODUCTS.get(product_id)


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


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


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
            return redirect(url_for("shop"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Restores the wallet balance and clears every order placed during
    # the lab (whether at the real price or a tampered one), then clears
    # whatever session the trainee is currently holding.
    global wallet_balance, orders
    wallet_balance = STARTING_BALANCE
    orders = []
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/shop")
@login_required
def shop():
    return render_template("shop.html", products=PRODUCTS.values(), balance=wallet_balance)


@app.route("/checkout", methods=["POST"])
@login_required
def checkout():
    global wallet_balance

    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    quantity = data.get("quantity", 1)
    price = data.get("price")

    product = get_product(product_id)
    if product is None:
        return jsonify({"error": "product not found"}), 404

    try:
        quantity = int(quantity)
        price = float(price)
    except (TypeError, ValueError):
        return jsonify({"error": "invalid input"}), 400
    if quantity < 1:
        return jsonify({"error": "invalid quantity"}), 400

    # Intentionally vulnerable: the shop page's own "Buy" button always
    # sends the product's real, catalog price alongside product_id and
    # quantity — nothing in the UI ever lets a shopper type in their own
    # price. But this handler trusts whatever `price` value actually
    # shows up in the request body instead of recomputing the total from
    # PRODUCTS[product_id]['price'] (the real, trusted, server-side
    # source of truth) itself. A request crafted or edited outside the
    # UI (Burp Repeater, curl, the browser devtools Network tab
    # replayed with an edited body) can submit any price at all — 1,
    # 0, even negative — and this code will charge exactly that, no
    # matter what the product's real listed price is.
    total = price * quantity

    if total > wallet_balance:
        return jsonify({"error": "insufficient balance"}), 400

    wallet_balance -= total
    orders.append(
        {
            "product_name": product["name"],
            "quantity": quantity,
            "price_paid": price,
            "real_price": product["price"],
            "total": total,
        }
    )
    return jsonify({"status": "ordered", "total": total, "balance": wallet_balance})


@app.route("/orders")
@login_required
def order_history():
    return render_template("orders.html", orders=orders, balance=wallet_balance)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
