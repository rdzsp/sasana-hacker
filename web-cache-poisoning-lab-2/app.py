import os
from datetime import datetime

from flask import Flask, jsonify, render_template, request
from markupsafe import Markup

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)

# Every regional CDN mirror this app has ever been deployed behind,
# accumulated over the years and never pruned — a completely mundane
# piece of legacy cruft that just happens to turn into an amplifier
# once combined with the missing length check below.
REGION_MIRROR_COUNT = 500

# Added after an earlier incident where an oversized X-Forwarded-Host
# got cached and bloated the homepage for every visitor — this looked
# like the fix at the time. It does stop a request from generating a
# multi-megabyte response... but it "fixes" that by returning 400
# instead, and nobody thought to check whether a REJECTION is any less
# cacheable than a bloated success. See kabarin-lab-cache/nginx.conf:
# 400 was added right alongside 200 to proxy_cache_valid, so this
# response is exactly as poisonable as the one it was meant to replace
# — just with a different, arguably worse, payoff (the page doesn't
# just get heavy, it goes down entirely for everyone).
MAX_HOST_LENGTH = 6000

ARTICLES = [
    {"title": "Harga BBM naik mulai bulan depan, ini rincian lengkapnya", "category": "Ekonomi", "views": "182rb"},
    {"title": "Tim nasional menang telak di laga persahabatan tadi malam", "category": "Olahraga", "views": "94rb"},
    {"title": "5 destinasi wisata domestik yang lagi hits akhir tahun ini", "category": "Gaya Hidup", "views": "61rb"},
    {"title": "Update cuaca: hujan lebat diprediksi merata pekan ini", "category": "Nasional", "views": "37rb"},
]


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/web-cache-poisoning/kabarin/) instead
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

    return {"current_year": datetime.now().year, "lang": lang, "t": t}


@app.route("/")
def home():
    host = request.headers.get("X-Forwarded-Host", request.host)

    if len(host) > MAX_HOST_LENGTH:
        return (
            "<html><head><title>400 Bad Request</title></head>"
            "<body><h1>400 Bad Request</h1><p>Invalid Host header.</p></body></html>"
        ), 400

    # Intentionally vulnerable: reflects X-Forwarded-Host into a block
    # of <link rel="dns-prefetch"> hints, one per entry in
    # REGION_MIRROR_COUNT — nothing here caps the LENGTH of the header
    # value itself, and nothing checks that the resulting page hasn't
    # ballooned to some unreasonable size. An ordinary visitor's
    # browser never sends this header at all, so every normal visit
    # renders a small, unremarkable homepage.
    #
    # But because the CDN sitting in front of this app (see
    # kabarin-lab-cache) keys its cache purely on the request URL, a
    # SINGLE request that sets X-Forwarded-Host to a large block of
    # padding text gets that padding multiplied by REGION_MIRROR_COUNT
    # in the response — and it's THAT bloated response, at that exact
    # bloated size, that gets cached and served to every subsequent
    # visitor of this completely ordinary-looking homepage URL. A
    # request carrying a ~5 KB header can turn a normally ~5 KB page
    # into a multi-megabyte one for everyone else, for as long as the
    # cache entry stays alive — a denial of service that costs the
    # attacker one request and costs every other visitor their own
    # bandwidth and rendering time.
    hints = "".join(f'<link rel="dns-prefetch" href="//{host}">' for _ in range(REGION_MIRROR_COUNT))

    return render_template(
        "home.html",
        resource_hints=Markup(hints),
        resource_hints_size=len(hints),
        articles=ARTICLES,
    )


@app.route("/reset", methods=["POST"])
def reset():
    # This lab has no session and no app-level state at all — the
    # articles are a fixed read-only seed list — so there's nothing
    # here for a reset to actually undo. The CDN's poisoned cache entry
    # isn't touched by this endpoint either; it's configured with a
    # short 90-second lifetime specifically so nobody has to wait long
    # for it to clear on its own between attempts. This endpoint exists
    # purely so "Reset Labs" has something to call.
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
