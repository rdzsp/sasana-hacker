import os
import time
from datetime import datetime
from functools import wraps

import jwt
from flask import Flask, jsonify, render_template, request

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/jwt/aksesin/) instead of at the domain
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

# Training lab only — this secret is never actually the weak point being
# taught here (see the algorithm allowlist below instead). Aksesin is a
# stateless, JWT-authenticated app: there is no Flask session at all,
# the token lives in the browser's localStorage and is sent back as a
# Bearer header on every request, same as a real SPA + API backend.
SECRET_KEY = os.environ.get("JWT_SECRET", "insecure-dev-jwt-secret-aksesin-lab")

TOKEN_LIFETIME_SECONDS = 3600

# Aksesin has no public registration — there's exactly one demo account,
# shown right on the page, and it only ever gets issued a 'user' token.
# There is no admin account with a known password anywhere in this
# app — the only way into /api/admin is forging a token, not knowing a
# password nobody has.
DEMO_USERNAME = "citra"
DEMO_PASSWORD = os.environ.get("DEMO_PASSWORD", "citra123")

INTERNAL_ACCOUNTS = [
    {"username": "citra", "full_name": "Citra Wulandari", "role": "user"},
    {"username": "raka.admin", "full_name": "Raka Setiawan", "role": "admin"},
    {"username": "dewi.admin", "full_name": "Dewi Anjani", "role": "admin"},
]


def issue_token(username: str, role: str) -> str:
    now = int(time.time())
    payload = {"sub": username, "role": role, "iat": now, "exp": now + TOKEN_LIFETIME_SECONDS}
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def get_bearer_token() -> str | None:
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return None
    return header[len("Bearer "):].strip()


def decode_untrusted_token(token: str) -> dict:
    # Intentionally vulnerable: which algorithm to verify with is read
    # from the TOKEN'S OWN header instead of being pinned to one fixed
    # value server-side. A legitimately-issued token really is signed
    # with HS256 and verifies normally through the else branch below —
    # but nothing stops an attacker from presenting a token that simply
    # claims "alg": "none" in its own header instead. This app trusts
    # that claim and skips signature verification entirely for it, so
    # any payload — including a hand-edited role: admin claim — is
    # accepted with no cryptographic check of any kind, empty signature
    # segment included.
    unverified_header = jwt.get_unverified_header(token)
    alg = unverified_header.get("alg", "HS256")
    if alg == "none":
        return jwt.decode(token, options={"verify_signature": False})
    return jwt.decode(token, SECRET_KEY, algorithms=[alg])


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        token = get_bearer_token()
        if token is None:
            return jsonify({"error": "missing bearer token"}), 401
        try:
            claims = decode_untrusted_token(token)
        except jwt.PyJWTError:
            return jsonify({"error": "invalid token"}), 401
        if claims.get("role") != "admin":
            return jsonify({"error": "forbidden"}), 403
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
        "demo_username": DEMO_USERNAME,
        "demo_password": DEMO_PASSWORD,
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    username = data.get("username", "")
    password = data.get("password", "")
    if username == DEMO_USERNAME and password == DEMO_PASSWORD:
        token = issue_token(DEMO_USERNAME, "user")
        return jsonify({"token": token})
    return jsonify({"error": "invalid credentials"}), 401


@app.route("/api/admin")
@admin_required
def api_admin():
    return jsonify({"accounts": INTERNAL_ACCOUNTS})


@app.route("/reset", methods=["POST"])
def reset():
    # Aksesin has no server-side session and no mutable state at all —
    # auth is a stateless JWT the browser holds in localStorage, and the
    # account/internal-accounts data is a fixed read-only seed. There is
    # nothing here for a reset to actually undo; this endpoint exists
    # purely so "Reset Labs" has something to call.
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
