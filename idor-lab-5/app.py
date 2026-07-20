import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the campaign detail endpoint's missing ownership check,
# not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-iklanin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/idor/iklanin/) instead of at the domain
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

# Victim registered first (id 1), attacker second (id 2) — same
# incrementing-ID convention as the other IDOR labs. Each user owns
# exactly one ad account, but ad_account_id is its own sequence, separate
# from user id — the same way a real ads platform separates a login
# account from the business/ad-account entity it manages.
USERS = {
    "dinda": {"id": 1, "password": "dinda123", "full_name": "Dinda Permata", "ad_account_id": 1},
    "yoga": {"id": 2, "password": "yoga123", "full_name": "Yoga Pratama", "ad_account_id": 2},
}

AD_ACCOUNTS = {
    1: {"id": 1, "owner_user_id": 1, "business_name": "Dinda Beauty Store"},
    2: {"id": 2, "owner_user_id": 2, "business_name": "Yoga Gadget Store"},
}

# campaign_id is a single incrementing sequence shared by every ad
# account on the platform, not scoped per ad account — exactly the kind
# of predictable identifier that makes the IDOR below trivial once it
# exists.
CAMPAIGNS = [
    {
        "id": 1,
        "ad_account_id": 1,
        "name": "Promo Skincare Lebaran",
        "objective": "Conversions",
        "daily_budget": "Rp 1.500.000",
        "total_spend": "Rp 18.750.000",
        "status": "Active",
        "target_audience": "Wanita, 18-35 tahun, Jabodetabek, minat: Kecantikan & Skincare",
        "start_date": "2026-06-01",
        "end_date": "2026-07-31",
    },
    {
        "id": 2,
        "ad_account_id": 1,
        "name": "Flash Sale Bulanan",
        "objective": "Traffic",
        "daily_budget": "Rp 800.000",
        "total_spend": "Rp 9.600.000",
        "status": "Paused",
        "target_audience": "Wanita, 20-45 tahun, Seluruh Indonesia, minat: Belanja Online",
        "start_date": "2026-05-15",
        "end_date": "2026-06-15",
    },
    {
        "id": 3,
        "ad_account_id": 2,
        "name": "Diskon Aksesoris HP",
        "objective": "Conversions",
        "daily_budget": "Rp 500.000",
        "total_spend": "Rp 4.200.000",
        "status": "Active",
        "target_audience": "Pria & Wanita, 18-30 tahun, Jawa Barat, minat: Gadget & Teknologi",
        "start_date": "2026-06-10",
        "end_date": "2026-07-10",
    },
]


def get_ad_account(ad_account_id: int) -> dict | None:
    return AD_ACCOUNTS.get(ad_account_id)


def get_campaign(campaign_id: int) -> dict | None:
    return next((c for c in CAMPAIGNS if c["id"] == campaign_id), None)


def list_campaigns_for_ad_account(ad_account_id: int) -> list[dict]:
    return [c for c in CAMPAIGNS if c["ad_account_id"] == ad_account_id]


def current_user() -> dict | None:
    user_id = session.get("user_id")
    if user_id is None:
        return None
    return next((u for u in USERS.values() if u["id"] == user_id), None)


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
        account = USERS.get(username)
        if account is not None and account["password"] == password:
            session["user_id"] = account["id"]
            return redirect(url_for("list_campaigns", ad_account_id=account["ad_account_id"]))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no user-mutable state — ad accounts and campaigns are
    # a fixed, read-only seed dataset — so resetting only means clearing
    # whatever session the trainee is currently holding.
    session.clear()
    return {"status": "reset"}


@app.route("/advertisers/<int:ad_account_id>/campaigns")
@login_required
def list_campaigns(ad_account_id):
    user = current_user()
    ad_account = get_ad_account(ad_account_id)
    if ad_account is None:
        abort(404)
    # Correctly guarded: an attacker requesting someone else's
    # ad_account_id here — even just for the list — gets bounced with a
    # 403 before any campaign data is touched.
    if ad_account["owner_user_id"] != user["id"]:
        abort(403)
    campaigns = list_campaigns_for_ad_account(ad_account_id)
    return render_template("campaigns.html", ad_account=ad_account, campaigns=campaigns)


@app.route("/advertisers/<int:ad_account_id>/campaigns/<int:campaign_id>")
@login_required
def campaign_detail(ad_account_id, campaign_id):
    user = current_user()
    ad_account = get_ad_account(ad_account_id)
    if ad_account is None:
        abort(404)
    # Same ownership check as the list endpoint above — an attacker
    # supplying someone else's ad_account_id in the URL still gets 403
    # here, no matter which campaign_id they pair it with.
    if ad_account["owner_user_id"] != user["id"]:
        abort(403)

    # Intentionally vulnerable: campaign_id is looked up globally by its
    # own id alone, never cross-checked against the ad_account_id that
    # was just verified above. The ad_account ownership check only
    # proves the attacker owns *an* ad account — not that the campaign
    # they asked for belongs to it. So an attacker who owns ANY ad
    # account (their own, perfectly legitimately) can pair it with
    # someone else's campaign_id here and read that campaign in full,
    # even though the exact same campaign_id under the victim's own
    # ad_account_id correctly returns 403 above.
    campaign = get_campaign(campaign_id)
    if campaign is None:
        abort(404)
    return render_template("campaign_detail.html", ad_account=ad_account, campaign=campaign)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
