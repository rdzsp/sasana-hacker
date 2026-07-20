import os
from datetime import datetime
from functools import wraps

from flask import Flask, abort, jsonify, redirect, render_template, request, session, url_for

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the delete-campaign endpoint's missing cross-check, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-pasangin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/privilege-escalation/pasangin/) instead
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

# Victim registered first (id 1), attacker second (id 2) — same
# incrementing-ID convention as the other IDOR/privilege-escalation
# labs. Each user owns exactly one ad account of their own.
USERS = {
    "sari": {"id": 1, "password": "sari123", "full_name": "Sari Puspita"},
    "budi": {"id": 2, "password": "budi123", "full_name": "Budi Hartono"},
}

AD_ACCOUNTS = {
    1: {"id": 1, "owner_user_id": 1, "business_name": "Sari Kosmetik"},
    2: {"id": 2, "owner_user_id": 2, "business_name": "Budi Elektronik"},
}

# Explicit org invites, layered on top of ownership — Budi (the attacker
# persona) was invited into Sari's ad account as a read-only teammate,
# same as a real ads platform's "add a partner" flow (Facebook Business
# Manager, Google Ads MCC, etc). This membership is legitimate and
# intentional: Budi is genuinely supposed to be able to VIEW Sari's
# campaigns. He was never supposed to be able to delete them.
AD_ACCOUNT_MEMBERS = [
    {"ad_account_id": 1, "user_id": 2, "role": "viewer"},
]

# campaign_id is a single incrementing sequence shared by every ad
# account on the platform, not scoped per ad account.
SEED_CAMPAIGNS = [
    {
        "id": 1,
        "ad_account_id": 1,
        "name": "Diskon Skincare Ramadan",
        "objective": "Conversions",
        "daily_budget": "Rp 1.200.000",
        "total_spend": "Rp 14.400.000",
        "status": "Active",
        "target_audience": "Wanita, 20-40 tahun, Jabodetabek, minat: Kecantikan",
        "start_date": "2026-03-01",
        "end_date": "2026-04-10",
    },
    {
        "id": 2,
        "ad_account_id": 1,
        "name": "Promo Lipstik Baru",
        "objective": "Awareness",
        "daily_budget": "Rp 600.000",
        "total_spend": "Rp 5.400.000",
        "status": "Active",
        "target_audience": "Wanita, 18-30 tahun, Seluruh Indonesia, minat: Kosmetik",
        "start_date": "2026-04-01",
        "end_date": "2026-05-01",
    },
    {
        "id": 3,
        "ad_account_id": 2,
        "name": "Flash Sale Gadget",
        "objective": "Conversions",
        "daily_budget": "Rp 900.000",
        "total_spend": "Rp 7.200.000",
        "status": "Active",
        "target_audience": "Pria, 20-35 tahun, Jawa Barat, minat: Elektronik",
        "start_date": "2026-05-01",
        "end_date": "2026-06-01",
    },
]

# Working copy — DELETE below mutates this list. reset() below restores
# it from SEED_CAMPAIGNS.
CAMPAIGNS = [dict(c) for c in SEED_CAMPAIGNS]


def get_ad_account(ad_account_id: int) -> dict | None:
    return AD_ACCOUNTS.get(ad_account_id)


def get_role(user_id: int, ad_account_id: int) -> str | None:
    ad_account = get_ad_account(ad_account_id)
    if ad_account is None:
        return None
    if ad_account["owner_user_id"] == user_id:
        return "owner"
    membership = next(
        (m for m in AD_ACCOUNT_MEMBERS if m["ad_account_id"] == ad_account_id and m["user_id"] == user_id),
        None,
    )
    return membership["role"] if membership else None


def accessible_ad_accounts(user_id: int) -> list[dict]:
    accounts = []
    for ad_account in AD_ACCOUNTS.values():
        role = get_role(user_id, ad_account["id"])
        if role is not None:
            accounts.append({**ad_account, "role": role})
    return sorted(accounts, key=lambda a: a["id"])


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
            own_ad_account = next(a for a in AD_ACCOUNTS.values() if a["owner_user_id"] == account["id"])
            return redirect(url_for("list_campaigns", ad_account_id=own_ad_account["id"]))
        error = True
    return render_template("login.html", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.route("/reset", methods=["POST"])
def reset():
    # Restores CAMPAIGNS to its seed state (undoing any campaign deleted
    # through the vulnerable endpoint below) and clears whatever session
    # the trainee is currently holding. Org membership is fixed seed data
    # too, but it's never mutated by anything in this app, so there's
    # nothing to restore there.
    global CAMPAIGNS
    CAMPAIGNS = [dict(c) for c in SEED_CAMPAIGNS]
    session.clear()
    return jsonify({"status": "reset"})


@app.route("/advertisers/<int:ad_account_id>/campaigns")
@login_required
def list_campaigns(ad_account_id):
    user = current_user()
    ad_account = get_ad_account(ad_account_id)
    if ad_account is None:
        abort(404)
    # Correctly guarded: viewing the list requires SOME role on this ad
    # account (owner or viewer both qualify) — Budi's viewer invite into
    # Sari's account is exactly what makes this legitimately return 200
    # for him, by design.
    role = get_role(user["id"], ad_account_id)
    if role is None:
        abort(403)
    campaigns = list_campaigns_for_ad_account(ad_account_id)
    accounts = accessible_ad_accounts(user["id"])
    return render_template(
        "campaigns.html",
        ad_account=ad_account,
        campaigns=campaigns,
        role=role,
        accounts=accounts,
    )


@app.route("/advertisers/<int:ad_account_id>/campaigns/<int:campaign_id>", methods=["DELETE"])
@login_required
def delete_campaign(ad_account_id, campaign_id):
    user = current_user()
    ad_account = get_ad_account(ad_account_id)
    if ad_account is None:
        return jsonify({"error": "not found"}), 404

    # Correctly guarded on its own terms: deleting requires the 'owner'
    # role on ad_account_id specifically — Budi's viewer role on Sari's
    # account (id 1) fails this exact check, so
    # DELETE /advertisers/1/campaigns/1 correctly 403s no matter what.
    role = get_role(user["id"], ad_account_id)
    if role != "owner":
        return jsonify({"error": "forbidden"}), 403

    # Intentionally vulnerable: this role check only proves the caller
    # is 'owner' of ad_account_id — the ad_account_id taken from the
    # URL, which for Budi's own account (id 2) is trivially true. It
    # never confirms that campaign_id actually belongs to THAT ad
    # account. campaign_id is looked up globally by its own id alone, so
    # Budi can keep his own (legitimately owned) ad_account_id in the
    # URL and simply swap in Sari's campaign_id instead — passing the
    # role check with his real 'owner' role, then deleting a campaign
    # that in fact belongs to an ad account he only has 'viewer' access
    # to.
    campaign = get_campaign(campaign_id)
    if campaign is None:
        return jsonify({"error": "not found"}), 404
    CAMPAIGNS.remove(campaign)
    return jsonify({"status": "deleted"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
