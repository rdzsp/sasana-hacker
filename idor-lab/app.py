import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the invoice endpoint's missing ownership check, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-tagihin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/idor/tagihin/) instead of at the domain
    root. Standard, documented Flask/Werkzeug pattern for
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

# Two fixed demo accounts — "victim" registered first, so her invoices got
# the first two numbers ever issued by this (fictional) system; "attacker"
# registered second. Invoice numbers are a single incrementing sequence
# shared by every account on the platform, not scoped per-user — exactly
# the kind of predictable identifier that makes an IDOR trivial to
# exploit once it exists, since a valid ID for ANY invoice, including
# your own, tells you almost everything about the ID format for every
# other invoice in the system too.
USERS = {
    "sari": {"id": 1, "password": "sari123", "full_name": "Sari Puspita"},
    "andi": {"id": 2, "password": "andi123", "full_name": "Andi Saputra"},
}

INVOICES = [
    {
        "id": "INV-00001",
        "owner_id": 1,
        "client_name": "Toko Makmur Jaya",
        "description": "Jasa desain logo & branding",
        "amount": 4_500_000,
        "issued_date": "2026-05-03",
    },
    {
        "id": "INV-00002",
        "owner_id": 1,
        "client_name": "CV Sinar Abadi",
        "description": "Jasa konsultasi UI/UX",
        "amount": 2_750_000,
        "issued_date": "2026-05-18",
    },
    {
        "id": "INV-00003",
        "owner_id": 2,
        "client_name": "PT Kreasi Digital",
        "description": "Pengembangan website company profile",
        "amount": 6_200_000,
        "issued_date": "2026-06-02",
    },
    {
        "id": "INV-00004",
        "owner_id": 2,
        "client_name": "Warung Kopi Nusantara",
        "description": "Jasa fotografi produk",
        "amount": 1_350_000,
        "issued_date": "2026-06-10",
    },
]


def get_invoice(invoice_id: str) -> dict | None:
    return next((inv for inv in INVOICES if inv["id"] == invoice_id), None)


def current_user() -> dict | None:
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return next((u for u in USERS.values() if u["id"] == user_id), None)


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


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        account = USERS.get(username)
        if account is not None and account["password"] == password:
            session["user_id"] = account["id"]
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no user-mutable state — accounts and invoices are a
    # fixed, read-only seed dataset — so resetting only means clearing
    # whatever session the trainee is currently holding.
    session.clear()
    return {"status": "reset"}


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    my_invoices = [inv for inv in INVOICES if inv["owner_id"] == user["id"]]
    return render_template("dashboard.html", invoices=my_invoices)


@app.route("/invoice/<invoice_id>")
@login_required
def view_invoice(invoice_id):
    # Intentionally vulnerable: the dashboard only ever links here with
    # one of the current user's OWN invoice IDs, but this route accepts
    # any invoice_id and never checks it against current_user()["id"] —
    # it just looks the invoice up by ID and renders it for whoever is
    # logged in, regardless of who actually owns it. Since invoice IDs are
    # a single sequential counter shared by every account
    # (INV-00001, INV-00002, ...), a logged-in attacker can read every
    # other invoice on the platform just by walking that counter, using
    # nothing but their own perfectly valid session.
    invoice = get_invoice(invoice_id)
    if invoice is None:
        abort(404)
    return render_template("invoice.html", invoice=invoice)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
