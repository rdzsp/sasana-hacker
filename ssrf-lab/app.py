import ipaddress
import os
import socket
from datetime import datetime
from functools import wraps
from urllib.parse import urlparse

import requests
from flask import (
    Flask,
    abort,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is SSRF, not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-imelin-lab")
# Explicit so the login session is shared across both the /labs/... and
# /labs-safe/... prefixes this same process serves (see
# ScriptNameMiddleware below) — otherwise Werkzeug would scope the cookie
# to whichever SCRIPT_NAME was active when it was first set.
app.config["SESSION_COOKIE_PATH"] = "/"


def is_safe_url(url: str) -> bool:
    """Resolves the URL's hostname and rejects it if any resolved address
    is loopback/private/link-local/reserved/multicast — this is what
    actually blocks both attack surfaces this lab's vulnerable webhook
    tester demonstrates (localhost:80/8000/8080, and the metadata-service
    container's Docker-internal IP), including DNS-rebinding-style tricks
    that a plain string check against "localhost" would miss, since the
    check runs against the resolved IP, not the hostname text."""
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        hostname = parsed.hostname
        if not hostname:
            return False
        for info in socket.getaddrinfo(hostname, None):
            ip = ipaddress.ip_address(info[4][0])
            if (
                ip.is_loopback
                or ip.is_private
                or ip.is_link_local
                or ip.is_reserved
                or ip.is_multicast
            ):
                return False
        return True
    except (ValueError, OSError):
        return False


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/ssrf/alurin/) instead of at the domain
    root. Standard, documented Flask/Werkzeug pattern for reverse-proxied
    sub-path deployments."""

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
    # Mirrors the main SasanaHacker React app's active language, same
    # mechanism as the other Flask monolith labs.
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
    # location rather than /labs/... — lets shared templates link/submit to
    # the patched route instead of the vulnerable one.
    is_safe = request.script_root.startswith("/labs-safe")

    return {
        "current_year": datetime.now().year,
        "lang": lang,
        "t": t,
        "is_safe": is_safe,
        "user": current_user(),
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
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        user = db.get_user_by_email(email)
        if user is not None and user["password"] == password:
            session["user_id"] = user["id"]
            return redirect(url_for("inbox"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    db.reset_db()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/inbox")
@login_required
def inbox():
    # Gimmick only: a static, decorative inbox. No real mail is sent or
    # received by this lab — the point of this page is to make "a webhook
    # fires when a new email arrives" (see /settings/webhook) feel like a
    # real product feature, not to actually simulate incoming mail.
    return render_template("inbox.html")


@app.route("/settings/webhook", methods=["GET", "POST"])
@login_required
def webhook_settings():
    user = current_user()
    saved = False
    if request.method == "POST":
        webhook_url = request.form.get("webhook_url", "").strip()
        db.update_webhook_url(user["id"], webhook_url)
        user = current_user()
        saved = True
    return render_template("webhook_settings.html", user=user, saved=saved)


@app.route("/webhook-test")
@login_required
def webhook_test():
    # Guard: keeps the two URL trees genuinely separated — see the matching
    # comment in sqli-lab/app.py.
    if request.script_root.startswith("/labs-safe"):
        abort(404)

    url = request.args.get("url", "").strip()
    result = None
    error = None

    if url:
        try:
            # Intentionally vulnerable: the webhook URL comes straight from
            # user input. There's no allowlist of permitted hosts/schemes,
            # no block on loopback/private/link-local addresses, and
            # redirects are followed by default (requests' normal
            # behavior) — a classic Server-Side Request Forgery sink. It's
            # the *server* making this request, not the visitor's browser,
            # which is exactly what lets it reach hosts an attacker could
            # never reach directly:
            #   - this container's own loopback-only services on ports
            #     80/8000/8080 (internal_services.py), none of which are
            #     exposed to the host or proxied by nginx — e.g.
            #     url=http://localhost:8080
            #   - the separate internal-only "metadata-service" container,
            #     reachable only by Docker network hostname — e.g.
            #     url=http://metadata-service/latest/meta-data/iam/security-credentials/alurin-app-role
            resp = requests.get(url, timeout=5)
            result = {
                "status_code": resp.status_code,
                "headers": dict(resp.headers),
                "body": resp.text[:4000],
            }
        except requests.RequestException as exc:
            error = str(exc)

    return render_template("webhook_test.html", url=url, result=result, error=error)


@app.route("/webhook-test-safe")
@login_required
def webhook_test_safe():
    if not request.script_root.startswith("/labs-safe"):
        abort(404)

    url = request.args.get("url", "").strip()
    result = None
    error = None
    blocked = False

    if url:
        if not is_safe_url(url):
            # Fixed: the resolved IP is checked against loopback/private/
            # link-local/reserved ranges before any request is made, so
            # neither this container's own localhost-only ports nor the
            # internal metadata-service container are reachable anymore.
            blocked = True
        else:
            try:
                # Fixed: redirects are not followed automatically — a
                # response that redirects to an internal address can't be
                # used to bypass the is_safe_url() check above.
                resp = requests.get(url, timeout=5, allow_redirects=False)
                result = {
                    "status_code": resp.status_code,
                    "headers": dict(resp.headers),
                    "body": resp.text[:4000],
                }
            except requests.RequestException as exc:
                error = str(exc)

    return render_template(
        "webhook_test.html", url=url, result=result, error=error, blocked=blocked
    )


if __name__ == "__main__":
    from internal_services import start_internal_services

    db.init_db()
    start_internal_services()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
