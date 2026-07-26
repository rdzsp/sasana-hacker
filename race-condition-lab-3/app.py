import os
import time
from datetime import datetime
from functools import wraps

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the follow/unfollow endpoints' missing locking, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-ikutin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/race-condition/ikutin/) instead of at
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
    # Deletes every follow relationship created during the lab and
    # restores every account's followers_count to 0 (including any
    # over- or under-count left over from the race), then clears
    # whatever session the trainee is currently holding.
    db.reset_db()
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/dashboard")
@login_required
def dashboard():
    user = current_user()
    others = db.list_other_users(user["id"])
    return render_template("dashboard.html", user=user, others=others)


@app.route("/profile/<username>")
@login_required
def profile(username):
    target = db.get_user_by_username(username)
    if target is None:
        abort(404)
    user = current_user()
    is_own_profile = target["id"] == user["id"]
    following = None if is_own_profile else db.is_following(user["id"], target["id"])
    return render_template("profile.html", target=target, is_own_profile=is_own_profile, following=following)


@app.route("/profile/<username>/follow", methods=["POST"])
@login_required
def follow(username):
    target = db.get_user_by_username(username)
    if target is None:
        abort(404)
    follower = current_user()
    if target["id"] == follower["id"]:
        return jsonify({"error": "cannot follow yourself"}), 400

    # Intentionally vulnerable: checks whether this (follower, target)
    # pair already exists...
    already_following = db.is_following(follower["id"], target["id"])

    # ...then simulates a call this app would realistically make to a
    # notification/spam-check service before finalizing a new follow —
    # exactly the kind of network I/O that widens a race window in real
    # production systems. Nothing holds a lock across this gap, so
    # while one request is "waiting" here, another request from the
    # same follower toward the same target can run this exact same
    # sequence in parallel (the dev server below is started with
    # threaded=True specifically so concurrent requests are actually
    # handled in parallel threads, not queued one at a time) and read
    # the SAME already_following=False before either of them has
    # written anything back.
    time.sleep(1)

    # ...and only now checks the value that was read a full second ago,
    # then inserts a brand-new follow row and bumps followers_count —
    # both unconditionally, with no unique constraint on
    # (follower_id, following_id) to fall back on if several requests
    # all get this far. If five follow requests from the same follower
    # toward the same target all land within that one-second window,
    # every one of them inserts its own row and increments the same
    # counter, even though only one follow relationship between this
    # exact pair should ever have been able to exist.
    if already_following:
        return jsonify({"error": "already following"}), 400

    db.insert_follow(follower["id"], target["id"])
    return jsonify({"status": "followed"})


@app.route("/profile/<username>/unfollow", methods=["POST"])
@login_required
def unfollow(username):
    target = db.get_user_by_username(username)
    if target is None:
        abort(404)
    follower = current_user()

    # Same TOCTOU shape as follow() above, mirrored for the opposite
    # action.
    currently_following = db.is_following(follower["id"], target["id"])

    time.sleep(1)

    if not currently_following:
        return jsonify({"error": "not following"}), 400

    # Deletes at most one matching follow row and decrements
    # followers_count — unconditionally, even if THIS request's delete
    # doesn't actually remove a row anymore because an earlier
    # concurrent request already did. If five unfollow requests all
    # land within the one-second window while there was only ever a
    # single follow relationship to remove, the counter gets
    # decremented five times regardless — driving it well below zero.
    db.delete_one_follow(follower["id"], target["id"])
    return jsonify({"status": "unfollowed"})


if __name__ == "__main__":
    db.init_db()
    # threaded=True is what actually makes this exploitable over real
    # HTTP: Werkzeug's dev server otherwise handles one request at a
    # time, which would serialize every "concurrent" request and hide
    # the race entirely regardless of how the handlers above are
    # written.
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), threaded=True)
