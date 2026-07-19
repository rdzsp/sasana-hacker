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
    session,
    url_for,
)
from fpdf import FPDF

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is path traversal on the certificate download endpoint, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-sertifikatin-lab")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CERT_DIR = os.path.join(BASE_DIR, "data", "certificates")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/path-traversal/sertifikatin/) instead of
    at the domain root. Standard, documented Flask/Werkzeug pattern for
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


@app.route("/testimonials")
def testimonials():
    # Public marketing page: shows a recent graduate's name and the course
    # they finished, nothing else — no email, no participant number, and
    # certainly no download link. It's meant to be harmless social proof,
    # but a name is all that's needed to guess a certificate filename
    # below (full_name.lower().replace(" ", "-") + ".pdf"), since the
    # download endpoint enforces no relationship between who's logged in
    # and whose certificate they ask for.
    return render_template("testimonials.html", graduates=db.list_public_graduates())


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
    # This lab has no user-mutable state — graduates and certificates are a
    # fixed, read-only seed dataset — so resetting only means clearing
    # whatever session the trainee is currently holding.
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/certificate/download")
@login_required
def download_certificate():
    # Intentionally vulnerable: the dashboard only ever links here with the
    # logged-in user's own slug (e.g. rina-wijaya.pdf), but the "cert"
    # query parameter itself is never restricted to that one file, and
    # nothing checks it belongs to the current session. This is a *plain*
    # os.path.join() + send_file() — not send_from_directory()/safe_join(),
    # which would refuse a path that escapes CERT_DIR — so it doubles as
    # two different findings through the exact same unsanitized parameter:
    #   - swap in another graduate's slug (guessed from the public
    #     testimonials page, e.g. "budi-santoso.pdf") to read someone
    #     else's certificate without ever logging in as them — no ".."
    #     needed at all, just a broken-access-control read within the
    #     intended directory;
    #   - or actually escape CERT_DIR with "../" segments to read
    #     arbitrary files the container process can — this file's own
    #     source, .env, or the raw SQLite DB with every graduate's full
    #     record (email + participant number), unmasked and in one shot,
    #     instead of one testimonial name at a time.
    filename = request.args.get("cert", "")
    if not filename:
        abort(400)

    path = os.path.join(CERT_DIR, filename)
    if not os.path.isfile(path):
        abort(404)

    return send_file(path, as_attachment=True)


def _generate_certificate_pdf(path: str, user: dict) -> None:
    pdf = FPDF(orientation="L")
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 26)
    pdf.cell(0, 18, "Sertifikatin", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 13)
    pdf.cell(0, 9, "Sertifikat Penyelesaian Kursus", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(14)

    pdf.set_font("Helvetica", "B", 20)
    pdf.cell(0, 12, user["full_name"], new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_font("Helvetica", "", 13)
    pdf.cell(0, 9, f"telah menyelesaikan kursus \"{user['course_name']}\"", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(12)

    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 7, f"Nomor Peserta: {user['participant_number']}", new_x="LMARGIN", new_y="NEXT", align="C")

    pdf.set_font("Helvetica", "", 9)
    pdf.ln(20)
    pdf.multi_cell(
        0, 5,
        "Dokumen simulasi untuk keperluan pelatihan keamanan siber - bukan sertifikat sungguhan.",
        align="C",
    )

    pdf.output(path)


if __name__ == "__main__":
    db.init_db()
    os.makedirs(CERT_DIR, exist_ok=True)
    for _user in db.USERS:
        _path = os.path.join(CERT_DIR, f"{_user['slug']}.pdf")
        if not os.path.isfile(_path):
            _generate_certificate_pdf(_path, _user)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
