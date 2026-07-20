import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the attachment endpoint's missing cross-check, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-bantuin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/idor/bantuin/) instead of at the domain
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

# Victim registered first (id 1), attacker second (id 2) — same
# incrementing-ID convention as the other IDOR labs.
USERS = {
    "wulan": {"id": 1, "password": "wulan123", "full_name": "Wulan Kartika"},
    "eko": {"id": 2, "password": "eko123", "full_name": "Eko Prasetyo"},
}

TICKETS = {
    1: {"id": 1, "user_id": 1, "subject": "Pembayaran tidak masuk ke akun saya", "status": "Open"},
    2: {"id": 2, "user_id": 2, "subject": "Akun saya tidak bisa login", "status": "Open"},
}

# attachment_id is a single incrementing sequence shared by every ticket
# on the platform, not scoped per ticket — exactly the kind of
# predictable identifier that makes the IDOR below trivial once it
# exists. Support tickets routinely carry ID scans and payment proofs,
# so the blast radius here is a different, often more sensitive, flavor
# of data than an ad campaign or an invoice.
ATTACHMENTS = [
    {
        "id": 1,
        "ticket_id": 1,
        "filename": "ktp_wulan.jpg",
        "description": "Scan KTP a.n. Wulan Kartika",
        "content_type": "image/jpeg",
        "uploaded_at": "2026-07-10 09:14",
    },
    {
        "id": 2,
        "ticket_id": 1,
        "filename": "bukti_transfer.jpg",
        "description": "Bukti transfer pembayaran Rp 2.500.000 dari BCA",
        "content_type": "image/jpeg",
        "uploaded_at": "2026-07-10 09:16",
    },
    {
        "id": 3,
        "ticket_id": 2,
        "filename": "screenshot_error.png",
        "description": "Screenshot pesan error saat login",
        "content_type": "image/png",
        "uploaded_at": "2026-07-12 14:02",
    },
]


def get_ticket(ticket_id: int) -> dict | None:
    return TICKETS.get(ticket_id)


def get_attachment(attachment_id: int) -> dict | None:
    return next((a for a in ATTACHMENTS if a["id"] == attachment_id), None)


def list_tickets_for_user(user_id: int) -> list[dict]:
    return [t for t in TICKETS.values() if t["user_id"] == user_id]


def list_attachments_for_ticket(ticket_id: int) -> list[dict]:
    return [a for a in ATTACHMENTS if a["ticket_id"] == ticket_id]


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
            return redirect(url_for("list_tickets"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no user-mutable state — tickets and attachments are a
    # fixed, read-only seed dataset — so resetting only means clearing
    # whatever session the trainee is currently holding.
    session.clear()
    return {"status": "reset"}


@app.route("/tickets")
@login_required
def list_tickets():
    user = current_user()
    tickets = list_tickets_for_user(user["id"])
    return render_template("tickets.html", tickets=tickets)


@app.route("/tickets/<int:ticket_id>")
@login_required
def ticket_detail(ticket_id):
    user = current_user()
    ticket = get_ticket(ticket_id)
    if ticket is None:
        abort(404)
    # Correctly guarded: an attacker requesting someone else's
    # ticket_id here gets bounced with a 403 before any attachment data
    # is touched.
    if ticket["user_id"] != user["id"]:
        abort(403)
    attachments = list_attachments_for_ticket(ticket_id)
    return render_template("ticket_detail.html", ticket=ticket, attachments=attachments)


@app.route("/tickets/<int:ticket_id>/attachments/<int:attachment_id>")
@login_required
def view_attachment(ticket_id, attachment_id):
    user = current_user()
    ticket = get_ticket(ticket_id)
    if ticket is None:
        abort(404)
    # Same ownership check as the ticket detail route above — an
    # attacker supplying someone else's ticket_id in the URL still gets
    # 403 here, no matter which attachment_id they pair it with.
    if ticket["user_id"] != user["id"]:
        abort(403)

    # Intentionally vulnerable: attachment_id is looked up globally by
    # its own id alone, never cross-checked against the ticket_id that
    # was just verified above. The ticket ownership check only proves
    # the attacker owns *a* ticket — not that the attachment they asked
    # for belongs to it. So an attacker who owns ANY ticket (their own,
    # perfectly legitimately) can pair it with someone else's
    # attachment_id here and view that attachment in full — an ID scan,
    # a payment proof, a complaint screenshot — even though the exact
    # same attachment_id under the victim's own ticket_id correctly
    # returns 403 above.
    attachment = get_attachment(attachment_id)
    if attachment is None:
        abort(404)
    return render_template("attachment.html", ticket=ticket, attachment=attachment)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
