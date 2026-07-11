import os
from datetime import datetime

import pymysql
from flask import Flask, abort, render_template, request

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/sql-injection/risetama/) instead of at the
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
    # Mirrors the main SasanaHacker React app's active language: it writes
    # this cookie (see frontend/src/i18n/index.ts) whenever the language
    # changes, so a full-page navigation into this separate Flask app still
    # renders pre-translated HTML server-side, the same way every other
    # (React) lab reacts to the shared i18next instance automatically.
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
    # location (see docker-compose/nginx.conf) rather than /labs/... — lets
    # shared templates link to the patched route instead of the vulnerable
    # one, the same way the React labs pick their route tree via
    # resolveLabBase().
    is_safe = request.script_root.startswith("/labs-safe")

    return {"current_year": datetime.now().year, "lang": lang, "t": t, "is_safe": is_safe}


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/publications")
def publications():
    conn = db.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, author, category, published_date, summary "
                "FROM publications ORDER BY published_date DESC"
            )
            rows = cursor.fetchall()
    finally:
        conn.close()
    return render_template("publications.html", rows=rows)


@app.route("/publications/<pub_id>")
def publication_detail(pub_id):
    # Guard: the /labs-safe/... nginx location strips its own prefix the
    # same way /labs/... does, so without this check the vulnerable route
    # below would still be directly reachable at
    # /labs-safe/sql-injection/risetama/publications/<anything> — same
    # Flask process, same URL shape once the prefix is stripped. This keeps
    # the two URL trees genuinely separated, not just "linked differently".
    if request.script_root.startswith("/labs-safe"):
        abort(404)

    rows = []
    error = None
    conn = db.get_connection()
    try:
        with conn.cursor() as cursor:
            # Intentionally vulnerable: `pub_id` comes straight from the URL
            # path and is concatenated directly into the query instead of
            # using a parameterized placeholder ("WHERE id = %s"). The route
            # also uses Flask's default string converter (not <int:pub_id>),
            # so non-numeric payloads pass through untouched. Using
            # fetchall() + looping over every row in the template means an
            # injected `OR 1=1` or UNION SELECT is fully reflected back onto
            # the page instead of being silently limited to one row.
            query = (
                "SELECT id, title, author, category, published_date, summary, body "
                f"FROM publications WHERE id = {pub_id}"
            )
            cursor.execute(query)
            rows = cursor.fetchall()
    except pymysql.MySQLError as exc:
        # Intentionally vulnerable: the raw database error is shown to the
        # client (Flask's debug=True / the Werkzeug debugger is deliberately
        # NOT enabled, to avoid an unrelated RCE footgun). Leaking DB errors
        # like this is a common real-world misconfiguration and is what
        # makes error-based injection techniques observable in this lab.
        error = str(exc)
    finally:
        conn.close()

    return render_template(
        "publication_detail.html", pub_id=pub_id, rows=rows, error=error
    )


@app.route("/publications-safe/<int:pub_id>")
def publication_detail_safe(pub_id):
    # Fixed: pub_id is passed as a bound parameter instead of being
    # concatenated into the query string, so the database always treats it
    # as data, never as part of the SQL structure — the same OR/UNION-based
    # payloads that work against the vulnerable /publications/<pub_id>
    # above have no effect here. The route's <int:pub_id> converter also
    # means anything non-numeric never reaches this handler at all (Flask
    # returns 404 automatically, before any query runs).
    if not request.script_root.startswith("/labs-safe"):
        abort(404)

    rows = []
    conn = db.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, author, category, published_date, summary, body "
                "FROM publications WHERE id = %s",
                (pub_id,),
            )
            rows = cursor.fetchall()
    except pymysql.MySQLError:
        rows = []
    finally:
        conn.close()

    return render_template(
        "publication_detail.html", pub_id=pub_id, rows=rows, error=None
    )


@app.route("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
