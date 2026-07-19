import os
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    send_file,
    send_from_directory,
    session,
    url_for,
)
from fpdf import FPDF

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is path traversal on the invoice download endpoint, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-notain-lab")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INVOICE_DIR = os.path.join(BASE_DIR, "data", "invoices")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/path-traversal/notain/) instead of at the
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


def get_lang() -> str:
    lang = request.cookies.get("sasanahacker_lang", DEFAULT_LANG)
    return lang if lang in TRANSLATIONS else DEFAULT_LANG


def current_user():
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return db.get_user_by_username(session.get("username", ""))


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def mask_npwp(npwp: str) -> str:
    # The invoice list only ever shows this masked form — the full number
    # is meant to only ever appear inside a specific invoice's own PDF.
    parts = npwp.split("-")
    return f"{parts[0]}-***.***" if len(parts) == 2 else npwp


@app.context_processor
def inject_globals():
    lang = get_lang()
    strings = TRANSLATIONS[lang]

    def t(key: str, **kwargs: object) -> str:
        text = strings.get(key, TRANSLATIONS[DEFAULT_LANG].get(key, key))
        return text.format(**kwargs) if kwargs else text

    # True when this request came in through the /labs-safe/... nginx
    # location rather than /labs/... — lets shared templates link to the
    # patched download route instead of the vulnerable one.
    is_safe = request.script_root.startswith("/labs-safe")

    return {
        "current_year": datetime.now().year,
        "lang": lang,
        "t": t,
        "user": current_user(),
        "mask_npwp": mask_npwp,
        "is_safe": is_safe,
    }


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db.get_user_by_username(username)
        if user is not None and user["password"] == password:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no user-mutable state — invoices are a fixed, read-only
    # seed dataset and there's no upload/edit feature — so resetting only
    # means clearing whatever session the trainee is currently holding.
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", invoices=db.list_invoices())


@app.route("/invoice/download")
@login_required
def download_invoice():
    # Guard: keeps the two URL trees genuinely separated — see the
    # matching comment in sqli-lab/app.py.
    if request.script_root.startswith("/labs-safe"):
        abort(404)

    # Intentionally vulnerable: the invoice list only ever links here with
    # a filename straight out of the invoices table (e.g.
    # invoice-2024-0091.pdf), but the query parameter itself is never
    # restricted to that list, and nothing strips ".." segments or
    # resolves/validates the final path stays inside INVOICE_DIR. Flask's
    # own send_from_directory()/safe_join() would refuse a path that
    # escapes the base directory — this reaches for the lower-level
    # send_file() directly instead (a very ordinary-looking choice for a
    # developer building "download this specific file" functionality),
    # which performs no such check at all. A relative path like
    # "../../.env" or "../../../etc/passwd" is honored exactly as given,
    # letting a logged-in user read any file the container process can,
    # not just files under data/invoices/.
    filename = request.args.get("file", "")
    if not filename:
        abort(400)

    path = os.path.join(INVOICE_DIR, filename)
    if not os.path.isfile(path):
        abort(404)

    return send_file(path, as_attachment=True)


@app.route("/invoice/download-safe")
@login_required
def download_invoice_safe():
    if not request.script_root.startswith("/labs-safe"):
        abort(404)

    # Fixed: send_from_directory() resolves the requested filename against
    # INVOICE_DIR through Werkzeug's safe_join(), which rejects any path
    # that would resolve outside that directory (".." segments, absolute
    # paths, backslash tricks) with a 404 instead of ever touching the
    # filesystem outside it. There's no manual os.path.join()+send_file()
    # combination here for a traversal payload to slip through.
    filename = request.args.get("file", "")
    if not filename:
        abort(400)

    return send_from_directory(INVOICE_DIR, filename, as_attachment=True)


def _generate_invoice_pdf(path: str, invoice: dict) -> None:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 14, "Notain", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, "Pratama Studio", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)

    pdf.set_font("Helvetica", "B", 14)
    pdf.cell(0, 9, f"Invoice {invoice['invoice_number']}", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"Tanggal terbit: {invoice['issued_date']}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    pdf.cell(0, 7, f"Ditagihkan kepada: {invoice['client_name']}", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, f"NPWP: {invoice['client_npwp']}", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(6)

    amount_str = f"Rp {invoice['amount']:,}".replace(",", ".")
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, f"Total tagihan: {amount_str}", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9)
    pdf.ln(20)
    pdf.multi_cell(0, 5, "Dokumen simulasi untuk keperluan pelatihan keamanan siber - bukan invoice sungguhan.")

    pdf.output(path)


if __name__ == "__main__":
    db.init_db()
    os.makedirs(INVOICE_DIR, exist_ok=True)
    for _invoice in db.INVOICES:
        _path = os.path.join(INVOICE_DIR, _invoice["filename"])
        if not os.path.isfile(_path):
            _generate_invoice_pdf(_path, _invoice)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
