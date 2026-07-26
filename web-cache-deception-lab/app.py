import os
from datetime import datetime
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the cache/origin path-parsing mismatch, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-datain-lab")
app.config["SESSION_COOKIE_NAME"] = "datain_session"


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/web-cache-deception/datain/) instead of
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


class NewlineTruncationMiddleware:
    """Intentionally vulnerable, and the actual root cause this lab is
    built around: PATH_INFO is truncated at the first embedded newline
    before anything else gets to see it — a leftover from an old
    request-logging shim that wrote one line per request to a
    line-oriented log file and needed to guarantee the path it wrote
    could never itself contain a line break. That shim is long gone,
    but this specific behavior was copied forward into the routing
    layer and nobody has ever noticed it doing anything, because a
    literal newline byte essentially never shows up in an ordinary
    URL.

    It matters here specifically because the CDN cache in front of
    this app (see datain-lab-cache) decides whether a request "looks
    like a static file" by matching a file-extension pattern against
    its own DECODED view of the URL — and a URL ending in
    `%0Ax.js` decodes to a path that genuinely ends in `.js`, which is
    all that pattern is checking. This app, meanwhile, receives that
    same decoded path, silently discards everything from the embedded
    newline onward, and ends up serving the exact same handler it
    always would have for the path with no suffix at all —
    /api/profile, cookie and all. The cache has no idea that's what
    happened; all it sees is a URL matching its "this is a static
    file" rule, worth caching under that exact key.
    """

    def __init__(self, wsgi_app):
        self.wsgi_app = wsgi_app

    def __call__(self, environ, start_response):
        path_info = environ.get("PATH_INFO", "")
        newline_index = path_info.find("\n")
        if newline_index != -1:
            environ["PATH_INFO"] = path_info[:newline_index]
        return self.wsgi_app(environ, start_response)


app.wsgi_app = ScriptNameMiddleware(NewlineTruncationMiddleware(app.wsgi_app))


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


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no app-level mutable state — the account data is a
    # fixed read-only seed dataset — so resetting just clears whatever
    # session the trainee is currently holding. The CDN's deceptively
    # cached entry isn't touched by this endpoint; it's configured with
    # a short 90-second lifetime specifically so nobody has to wait
    # long for it to clear on its own between attempts.
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/notifications")
@login_required
def notifications():
    return render_template("notifications.html")


@app.route("/settings")
@login_required
def settings():
    return render_template("settings.html")


@app.route("/api/profile")
def api_profile():
    # The one real feature in this whole app. Everything else in the
    # UI (Notifikasi, Pengaturan) is static filler with nothing behind
    # it — this is the only endpoint that actually reads
    # session-specific data, which is exactly why it's the one worth
    # aiming a cache-deception payload at.
    user = current_user()
    if user is None:
        return jsonify({"error": "unauthorized"}), 401
    return jsonify(
        {
            "username": user["username"],
            "full_name": user["full_name"],
            "email": user["email"],
            "phone": user["phone"],
            "address": user["address"],
        }
    )


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
