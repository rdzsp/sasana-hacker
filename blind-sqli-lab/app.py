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
    under a sub-path (e.g. /labs/blind-sql-injection/advokatama/) instead of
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
    # Mirrors the main SasanaHacker React app's active language, same
    # mechanism as the (non-blind) SQL Injection lab.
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
    # location rather than /labs/... — lets shared templates link to the
    # patched route instead of the vulnerable one.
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
    # Guard: keeps the two URL trees genuinely separated — see the
    # matching comment in sqli-lab/app.py.
    if request.script_root.startswith("/labs-safe"):
        abort(404)

    row = None
    conn = db.get_connection()
    try:
        with conn.cursor() as cursor:
            # Intentionally vulnerable: same string-concatenated sink and
            # default string route converter as the (non-blind) SQL
            # Injection lab. Two things make this one genuinely *blind*:
            #  1. fetchone() (not fetchall()) — even a trivial `OR 1=1`
            #     only ever surfaces the single first-matching row, never a
            #     full dump, so there's no direct in-band way to read data.
            #  2. Every exception below is swallowed and treated exactly
            #     like "no row found" — no DB error, message, or stack
            #     trace is ever shown, so a syntax mistake and a false
            #     condition look identical to the client.
            # The only thing an attacker can observe is whether the page
            # renders a publication or the generic "not found" message —
            # or how long the response took, since the query still fully
            # executes (including any injected SLEEP()). That's exactly
            # what forces boolean-based and time-based blind technique
            # instead of the UNION/error-based extraction the other lab
            # allows.
            query = (
                "SELECT id, title, author, category, published_date, summary, body "
                f"FROM publications WHERE id = {pub_id}"
            )
            cursor.execute(query)
            row = cursor.fetchone()
    except pymysql.MySQLError:
        row = None
    finally:
        conn.close()

    return render_template("publication_detail.html", pub_id=pub_id, row=row)


@app.route("/publications-safe/<int:pub_id>")
def publication_detail_safe(pub_id):
    # Fixed: pub_id is passed as a bound parameter instead of being
    # concatenated into the query string. Boolean-based and time-based
    # blind technique both rely on the attacker's SQL actually being
    # parsed as part of the query — parameterization removes that
    # possibility entirely, regardless of how carefully the response is
    # otherwise kept "blind" (fetchone(), no error message). The
    # <int:pub_id> converter also means non-numeric payloads never reach
    # this handler at all.
    if not request.script_root.startswith("/labs-safe"):
        abort(404)

    row = None
    conn = db.get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT id, title, author, category, published_date, summary, body "
                "FROM publications WHERE id = %s",
                (pub_id,),
            )
            row = cursor.fetchone()
    except pymysql.MySQLError:
        row = None
    finally:
        conn.close()

    return render_template("publication_detail.html", pub_id=pub_id, row=row)


@app.route("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
