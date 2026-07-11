import os
import subprocess
from datetime import datetime

from flask import Flask, abort, render_template, request

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/command-injection/konekta/) instead of at
    the domain root. Standard, documented Flask/Werkzeug pattern for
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
    # Mirrors the main SasanaHacker React app's active language, same
    # mechanism as the SQL Injection labs.
    lang = request.cookies.get("sasanahacker_lang", DEFAULT_LANG)
    return lang if lang in TRANSLATIONS else DEFAULT_LANG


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

    return {"current_year": datetime.now().year, "lang": lang, "t": t, "is_safe": is_safe}


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/diagnostics")
def diagnostics():
    # Guard: keeps the two URL trees genuinely separated — see the matching
    # comment in sqli-lab/app.py.
    if request.script_root.startswith("/labs-safe"):
        abort(404)

    host = request.args.get("host", "").strip()
    output = None
    timed_out = False

    if host:
        # Intentionally vulnerable: `host` is concatenated directly into a
        # shell command string with shell=True — no allowlist validation,
        # and no use of a list-based subprocess API (e.g.
        # subprocess.run(["ping", "-c", "1", host], shell=False)) that would
        # bypass shell interpretation entirely. A payload like
        # "example.com; id" or "example.com && cat /etc/passwd" rides along
        # on the shell's own command separators, exactly like the
        # catalog's exampleVulnerableCode.
        command = f"ping -c 1 -W 2 {host}"
        try:
            result = subprocess.run(
                command, shell=True, capture_output=True, text=True, timeout=10
            )
            output = (result.stdout + result.stderr).strip()
        except subprocess.TimeoutExpired:
            timed_out = True

    return render_template(
        "diagnostics.html", host=host, output=output, timed_out=timed_out
    )


@app.route("/diagnostics-safe")
def diagnostics_safe():
    if not request.script_root.startswith("/labs-safe"):
        abort(404)

    host = request.args.get("host", "").strip()
    output = None
    timed_out = False

    if host:
        # Fixed: the host is passed as a separate argument in a list, with
        # shell=False (the default) — there is no shell involved at all, so
        # separators like ; && | or backticks in `host` are never
        # interpreted as anything other than literal characters in a single
        # argument. `ping` itself will just fail to resolve a "hostname"
        # containing them, instead of running them as a second command.
        try:
            result = subprocess.run(
                ["ping", "-c", "1", "-W", "2", host],
                shell=False,
                capture_output=True,
                text=True,
                timeout=10,
            )
            output = (result.stdout + result.stderr).strip()
        except subprocess.TimeoutExpired:
            timed_out = True
        except (OSError, ValueError):
            output = None

    return render_template(
        "diagnostics.html", host=host, output=output, timed_out=timed_out
    )


@app.route("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
