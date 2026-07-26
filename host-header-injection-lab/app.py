import os
import smtplib
import time
import uuid
from datetime import datetime
from email.mime.text import MIMEText
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the reset-link host, not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-pulihin-lab")

RESET_TOKEN_LIFETIME_SECONDS = 3600


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/host-header-injection/pulihin/) instead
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


def send_email(settings, to_email: str, subject: str, body: str) -> None:
    # Sends through whatever SMTP relay is configured on the Settings
    # page — point this at a Mailtrap sandbox inbox (or any other SMTP
    # testing service) so the reset email is actually inspectable, link
    # and all, instead of just trusting a log line.
    msg = MIMEText(body)
    msg["Subject"] = subject
    from_name = settings["from_name"] or "Pulihin"
    msg["From"] = f"{from_name} <{settings['from_email']}>"
    msg["To"] = to_email
    with smtplib.SMTP(settings["host"], int(settings["port"]), timeout=10) as server:
        if settings["use_tls"]:
            server.starttls()
        if settings["username"]:
            server.login(settings["username"], settings["password"])
        server.send_message(msg)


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
        account = db.get_user_by_username(username)
        if account is not None and account["password"] == password:
            session["user_id"] = account["id"]
            return redirect(url_for("dashboard"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html", user=current_user())


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    sent = False
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        user = db.get_user_by_email(email)

        if user is not None:
            token = uuid.uuid4().hex
            db.create_reset_token(user["id"], token)

            # Intentionally vulnerable: the absolute link mailed to the
            # user is built from the incoming Host header — and
            # X-Forwarded-Host, if present, is trusted over it, on the
            # (flawed) assumption that only a reverse proxy this
            # deployment controls would ever set that header. Both are
            # ordinary request headers the CLIENT sends; nothing here
            # checks the value against an allowlist of hostnames this
            # application is actually meant to be reached at. A request
            # crafted with either header pointing at an attacker-owned
            # domain gets that domain baked straight into the email
            # that's actually sent.
            host = request.headers.get("X-Forwarded-Host", request.host)
            reset_link = f"http://{host}{url_for('reset_password')}?token={token}"

            settings = db.get_smtp_settings()
            if not settings["host"]:
                error = "smtp_not_configured"
            else:
                try:
                    send_email(
                        settings,
                        to_email=user["email"],
                        subject="Reset password Pulihin kamu",
                        body=(
                            "Kami menerima permintaan reset password buat akun Pulihin kamu.\n\n"
                            f"Klik link berikut buat atur password baru:\n{reset_link}\n\n"
                            "Kalau kamu gak pernah minta ini, abaikan email ini."
                        ),
                    )
                    sent = True
                except Exception as exc:
                    error = str(exc)
        else:
            # Always show the same "sent" state whether or not the
            # email exists in the system, so this route doesn't double
            # as a user-enumeration oracle — that's a different
            # vulnerability, not the one this lab is built to teach.
            sent = True

    return render_template("forgot_password.html", sent=sent, error=error)


@app.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    token = request.values.get("token", "")
    reset_row = db.get_reset_token(token)
    invalid = reset_row is None or (time.time() - reset_row["created_at"] > RESET_TOKEN_LIFETIME_SECONDS)
    error = None

    if request.method == "POST" and not invalid:
        new_password = request.form.get("password", "")
        if len(new_password) < 6:
            error = "too_short"
        else:
            db.update_password(reset_row["user_id"], new_password)
            db.delete_reset_token(token)
            return redirect(url_for("login"))

    return render_template("reset_password.html", token=token, invalid=invalid, error=error)


@app.route("/settings", methods=["GET", "POST"])
def settings():
    saved = False
    test_result = None

    if request.method == "POST":
        action = request.form.get("action", "save")
        if action == "save":
            # An empty password field means "keep the current one" —
            # the field is never pre-filled with the real value (see
            # settings.html), so leaving it blank must not silently
            # wipe out an already-saved password.
            submitted_password = request.form.get("password", "")
            if not submitted_password:
                existing = db.get_smtp_settings()
                submitted_password = existing["password"]
            db.save_smtp_settings(
                host=request.form.get("host", "").strip(),
                port=request.form.get("port", "").strip() or "587",
                username=request.form.get("username", "").strip(),
                password=submitted_password,
                from_email=request.form.get("from_email", "").strip(),
                from_name=request.form.get("from_name", "").strip(),
                use_tls="use_tls" in request.form,
            )
            saved = True
        elif action == "test":
            settings_row = db.get_smtp_settings()
            try:
                send_email(
                    settings_row,
                    to_email=settings_row["from_email"],
                    subject="Tes SMTP Pulihin",
                    body="Kalau kamu terima email ini, konfigurasi SMTP kamu berhasil.",
                )
                test_result = "success"
            except Exception as exc:
                test_result = str(exc)

    return render_template("settings.html", settings=db.get_smtp_settings(), saved=saved, test_result=test_result)


@app.route("/reset", methods=["POST"])
def reset():
    # Clears every pending password-reset token created during the lab
    # and whatever session the trainee is currently holding. SMTP
    # settings are instructor configuration (your own Mailtrap
    # credentials), not trainee-caused exploit state, so this
    # deliberately leaves them untouched — you shouldn't have to
    # re-enter them every time someone clicks "Reset Labs".
    db.clear_reset_tokens()
    session.clear()
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
