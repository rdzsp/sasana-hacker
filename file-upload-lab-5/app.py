import io
import os
import uuid
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
    url_for,
)
from PIL import Image

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is broken access control on stored files, not session-cookie
# forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-verifin-lab")
app.config["SESSION_COOKIE_PATH"] = "/"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads", "ktp")
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}

# Safe twin (/labs-safe/file-upload/verifin/): a *separate* directory and a
# stricter format allowlist, kept apart from UPLOAD_DIR/ALLOWED_IMAGE_FORMATS
# above so the vulnerable lab's own behavior never changes.
SAFE_UPLOAD_DIR = os.path.join(BASE_DIR, "uploads", "ktp-safe")
SAFE_ALLOWED_IMAGE_FORMATS = {"JPEG": "jpg", "PNG": "png"}


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/file-upload/verifin/) instead of at the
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
    return db.get_user_by_id(user_id)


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

    # True when this request came in through the /labs-safe/... nginx
    # location rather than /labs/... — lets shared templates/routes branch
    # to the patched storage behavior instead of the vulnerable one.
    is_safe = request.script_root.startswith("/labs-safe")

    return {
        "current_year": datetime.now().year,
        "lang": lang,
        "t": t,
        "user": current_user(),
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
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Only ever clears whatever the demo account (id 6) uploaded during the
    # session — accounts 1-5 are this lab's fixed "already verified"
    # baseline, and wiping them on every reset would defeat the point of the
    # lab (there'd be nothing left to discover via the guessable/UUID
    # filenames). Clears both the vulnerable and safe sides, since the demo
    # account's session/db row is shared across both prefixes.
    demo_path = os.path.join(UPLOAD_DIR, "ktp-userid-6.jpg")
    if os.path.isfile(demo_path):
        os.remove(demo_path)

    demo_user = db.get_user_by_id(db.DEMO_USER_ID)
    if demo_user and demo_user["ktp_filename_safe"]:
        safe_path = os.path.join(SAFE_UPLOAD_DIR, demo_user["ktp_filename_safe"])
        if os.path.isfile(safe_path):
            os.remove(safe_path)

    db.reset_demo_user()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    is_safe = request.script_root.startswith("/labs-safe")
    ktp_filename = user["ktp_filename_safe"] if is_safe else user["ktp_filename"]
    ktp_url = None
    if ktp_filename:
        endpoint = "serve_ktp_safe" if is_safe else "serve_ktp"
        ktp_url = url_for(endpoint, filename=ktp_filename)

    return render_template(
        "dashboard.html",
        upload_error=session.pop("upload_error", False),
        ktp_filename=ktp_filename,
        ktp_url=ktp_url,
    )


@app.route("/upload", methods=["POST"])
@login_required
def upload():
    user = current_user()
    file = request.files.get("ktp_photo")
    is_safe = request.script_root.startswith("/labs-safe")

    if file and file.filename:
        data = file.read()
        try:
            # Genuinely secure: this decodes the bytes as an actual image
            # and re-encodes them, rather than trusting the client-supplied
            # filename/Content-Type — a polyglot or a renamed script can't
            # survive this round-trip the way it could against the other
            # File Upload labs in this catalog. This is what makes the
            # upload step itself *not* the vulnerability here, on either
            # the vulnerable or safe side.
            probe = Image.open(io.BytesIO(data))
            probe.verify()
            image = Image.open(io.BytesIO(data))
            if is_safe:
                # Fixed here too: the vulnerable side accepts JPEG/PNG/WEBP,
                # but this stricter twin only allows the two formats the
                # lab was asked to support — jpeg/jpg and png.
                if image.format not in SAFE_ALLOWED_IMAGE_FORMATS:
                    raise ValueError("unsupported image format")
            elif image.format not in ALLOWED_IMAGE_FORMATS:
                raise ValueError("unsupported image format")
            # .convert() below returns a new Image with .format cleared, so
            # the original decoded format has to be captured before that.
            image_format = image.format
            image = image.convert("RGB")
        except Exception:
            session["upload_error"] = True
            return redirect(url_for("dashboard"))

        if is_safe:
            # Fixed: the destination name is a random UUID with no
            # relationship to the user id at all, instead of a sequential,
            # guessable one — there's nothing here for an attacker to
            # enumerate. It's still derived from the *logged-in user's own*
            # session, so this route still only ever writes that user's own
            # document.
            os.makedirs(SAFE_UPLOAD_DIR, exist_ok=True)
            ext = SAFE_ALLOWED_IMAGE_FORMATS[image_format]
            filename = f"{uuid.uuid4().hex}.{ext}"
            image.save(os.path.join(SAFE_UPLOAD_DIR, filename), image_format, quality=85)
            db.set_ktp_filename_safe(user["id"], filename)
        else:
            # The destination name is derived entirely from the *logged-in
            # user's own* session id — never from client input — so this
            # route can only ever write a user's own document. That's
            # deliberate: this lab isn't about tricking the upload into
            # overwriting someone else's file, it's about what happens once
            # the file is stored.
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            filename = f"ktp-userid-{user['id']}.jpg"
            image.save(os.path.join(UPLOAD_DIR, filename), "JPEG", quality=85)
            db.set_ktp_filename(user["id"], filename)

    return redirect(url_for("dashboard"))


@app.route("/uploads/ktp/<filename>")
def serve_ktp(filename):
    # Guard: keeps the two URL trees genuinely separated — see the matching
    # comment in sqli-lab/app.py. Without this, the safe twin's own prefix
    # would still be able to reach this unguarded route directly, since
    # nginx strips the /labs-safe/... prefix before either app ever sees
    # it — the path alone can't tell the two apart.
    if request.script_root.startswith("/labs-safe"):
        abort(404)
    # Intentionally vulnerable: KTP photos are sensitive identity documents
    # (full name + Indonesian national ID number), but nothing here checks
    # who's asking — not even that they're logged in at all. The upload
    # step above genuinely validates file content, so this isn't an RCE- or
    # webshell-style file upload lab; the flaw is entirely in how the
    # result is stored and served afterwards: every file is named
    # completely predictably from a sequential user id
    # (ktp-userid-<id>.jpg) with no random token, and this route hands back
    # whatever filename is requested with zero access control. A visitor
    # who only ever logged in as user 6 can walk ktp-userid-1.jpg through
    # ktp-userid-5.jpg and read other real users' identity documents
    # without ever authenticating as them — a textbook Insecure Direct
    # Object Reference / broken access control finding, distinct from
    # "arbitrary file upload."
    return send_from_directory(UPLOAD_DIR, filename)


@app.route("/uploads/ktp-safe/<filename>")
def serve_ktp_safe(filename):
    # Guard: keeps the two URL trees genuinely separated — see the matching
    # comment in sqli-lab/app.py.
    if not request.script_root.startswith("/labs-safe"):
        abort(404)
    # Fixed: still no login check on this route, but that no longer
    # matters — the filename is a random UUID with no link to any user id,
    # so there's nothing for a visitor to guess or enumerate. The fix here
    # is entirely about making the filename unguessable, matching exactly
    # what the vulnerable side got wrong.
    return send_from_directory(SAFE_UPLOAD_DIR, filename)


if __name__ == "__main__":
    db.init_db()
    # ktp-userid-1/3/5.jpg are checked into uploads/ktp/ as real seed
    # assets (baked into the image via COPY . . in the Dockerfile) —
    # nothing needs to generate them at startup.
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
