import os
from datetime import datetime
from functools import wraps

from flask import Flask, redirect, render_template, request, session, url_for
from markupsafe import Markup

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the unescaped X-Forwarded-Host reflection on the cached
# homepage, not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-ngobrolin-lab")
app.config["SESSION_COOKIE_NAME"] = "ngobrolin_session"
# Intentionally NOT httponly: this is the second half of the lab. A
# stored/cache-poisoned XSS is only as dangerous as what client-side
# script can actually reach — with the session cookie readable from
# document.cookie, the injected payload can exfiltrate it directly, and
# whoever receives it can immediately hijack the victim's session by
# just pasting the value into their own cookie.
app.config["SESSION_COOKIE_HTTPONLY"] = False
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/web-cache-poisoning/ngobrolin/) instead
    of at the domain root. Standard, documented Flask/Werkzeug pattern
    for reverse-proxied sub-path deployments. Two proxy hops sit in
    front of this app for this lab specifically (the shared frontend
    nginx, then the CDN cache nginx in front of this origin) — neither
    one touches this header, so it arrives here unmodified either way."""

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

# Ngobrolin has no public registration — there are exactly two demo
# accounts, both shown right on the login page. Yudha is the attacker
# persona; Clara is the victim, whose inbox is the actual payoff once
# her session cookie is stolen.
USERS = {
    "yudha": {"id": 1, "password": "yudha123", "full_name": "Yudha Pratama"},
    "clara": {"id": 2, "password": "clara123", "full_name": "Clara Novita"},
}

THREADS = [
    {"title": "Rekomendasi laptop buat kerja WFH di bawah 10 juta?", "author": "budi_wfh", "replies": 24},
    {"title": "Ada yang udah coba resto baru di daerah Kemang?", "author": "kulinerjkt", "replies": 11},
    {"title": "Tips ngatur waktu buat yang kerja sambil kuliah", "author": "mahasiswa_sibuk", "replies": 37},
]

INBOX_MESSAGES = {
    "clara": [
        {"from": "Bank ABC", "subject": "Info Rekening", "body": "Halo Clara, ini nomor rekening kamu buat terima transfer: 8873-2201-4456 a.n. Clara Novita."},
        {"from": "Ngobrolin Security", "subject": "Kode OTP", "body": "Kode OTP verifikasi akun kamu: 482913. Jangan kasih tau siapa-siapa."},
    ],
    "yudha": [
        {"from": "Ngobrolin", "subject": "Selamat datang!", "body": "Makasih udah gabung di Ngobrolin."},
    ],
}


def current_user():
    username = session.get("username")
    if username is None:
        return None
    account = USERS.get(username)
    if account is None:
        return None
    return {"username": username, **account}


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
    # Intentionally vulnerable: reflects X-Forwarded-Host straight into
    # a <script src="..."> tag with no escaping at all — a realistic
    # stand-in for a site-analytics snippet that needed to load from
    # "whatever domain this request actually came in on" to support
    # multiple front-facing domains. request.host is used as the
    # fallback when the header is absent, which is exactly what makes
    # this look completely harmless in normal use — every ordinary
    # visitor gets a perfectly normal script tag pointing at this same
    # site.
    #
    # The real danger only shows up because of the CDN cache sitting in
    # front of this app (see web-cache-poisoning-lab-cache): its cache
    # key is the request URL alone, and NEVER includes
    # X-Forwarded-Host. So a single request that sets this header to a
    # crafted value — closing the script tag early and injecting new
    # ones — gets that exact HTML cached under this page's ordinary,
    # completely normal-looking URL. Every visitor who requests this
    # same URL afterward, with no special headers of their own at all,
    # gets served that cached, poisoned response and runs the injected
    # script in their own browser.
    host = request.headers.get("X-Forwarded-Host", request.host)
    analytics_tag = Markup(f'<script src="//{host}/static/js/analytics.js"></script>')
    return render_template("home.html", analytics_tag=analytics_tag, threads=THREADS)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        account = USERS.get(username)
        if account is not None and account["password"] == password:
            session["username"] = username
            return redirect(url_for("home"))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no app-level mutable state — the discussion threads
    # and inbox messages are a fixed read-only seed dataset — so
    # resetting just clears whatever session the trainee is currently
    # holding. The CDN's poisoned cache entry isn't touched by this
    # endpoint; it's configured with a short 90-second lifetime
    # specifically so a trainee never has to wait long for it to clear
    # on its own between attempts.
    session.clear()
    return {"status": "reset"}


@app.route("/inbox")
@login_required
def inbox():
    user = current_user()
    messages = INBOX_MESSAGES.get(user["username"], [])
    return render_template("inbox.html", messages=messages)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
