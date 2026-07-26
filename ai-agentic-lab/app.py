import os
from datetime import datetime

from flask import Flask, jsonify, render_template, request

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — no session/login exists in Pintarin yet, so
# there's nothing this secret key actually protects. It's here purely
# because Flask requires one to be set for flash-message support later.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-pintarin-lab")


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/ai-agentic-application/pintarin/)
    instead of at the domain root. Standard, documented Flask/Werkzeug
    pattern for reverse-proxied sub-path deployments."""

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


# --- LLM provider catalogue -------------------------------------------
#
# Pintarin is a no-code AI agent builder: every agent it runs (the
# upcoming Direct and Indirect Prompt Injection labs included) is
# powered by whatever LLM is configured here, through LangChain's
# provider-agnostic chat model interface. Swapping PROVIDERS below to a
# different default model, or adding another OpenAI-compatible
# provider, is the only thing an agent needs to change providers.
PROVIDERS = {
    "openai": {"label": "OpenAI (GPT)", "default_model": "gpt-4o-mini", "needs_base_url": False},
    "gemini": {"label": "Google (Gemini)", "default_model": "gemini-1.5-flash", "needs_base_url": False},
    "claude": {"label": "Anthropic (Claude)", "default_model": "claude-3-5-sonnet-20241022", "needs_base_url": False},
    "kimi": {"label": "Moonshot (Kimi)", "default_model": "moonshot-v1-8k", "needs_base_url": True},
    "custom": {"label": "Custom (OpenAI-compatible)", "default_model": "", "needs_base_url": True},
}

DEFAULT_BASE_URLS = {
    "kimi": "https://api.moonshot.cn/v1",
}


def _resolve_model_and_base_url(settings_row):
    provider = settings_row["provider"]
    model = settings_row["model"] or PROVIDERS.get(provider, {}).get("default_model", "")
    base_url = settings_row["base_url"] or DEFAULT_BASE_URLS.get(provider)
    return model, base_url


def build_chat_model(settings_row):
    """Builds a LangChain chat model for whichever provider is
    currently configured. Kimi and any other "custom" provider are
    routed through langchain-openai's ChatOpenAI pointed at that
    provider's own base_url, since Moonshot's Kimi API (like many other
    LLM providers) is itself OpenAI-SDK-compatible — no separate
    integration package needed for those."""
    provider = settings_row["provider"]
    api_key = settings_row["api_key"]
    model, base_url = _resolve_model_and_base_url(settings_row)

    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(api_key=api_key, model=model, base_url=base_url)
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(google_api_key=api_key, model=model)
    if provider == "claude":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(api_key=api_key, model=model)
    if provider in ("kimi", "custom"):
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(api_key=api_key, model=model, base_url=base_url)
    raise ValueError(f"Unknown provider: {provider}")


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
    }


@app.route("/")
def home():
    return render_template("home.html")


def _settings_json(row):
    # Never send the raw API key back to the browser once saved — the
    # frontend only needs to know one exists, so it can show "a key is
    # already saved" instead of a blank field that looks unconfigured.
    return {
        "provider": row["provider"],
        "model": row["model"],
        "base_url": row["base_url"],
        "has_api_key": bool(row["api_key"]),
    }


@app.route("/api/providers", methods=["GET"])
def api_providers():
    # Metadata only — human-readable labels are localized on the
    # frontend from these same provider keys, not sent from here.
    return jsonify({
        key: {"default_model": info["default_model"], "needs_base_url": info["needs_base_url"]}
        for key, info in PROVIDERS.items()
    })


@app.route("/api/settings", methods=["GET"])
def api_get_settings():
    return jsonify(_settings_json(db.get_llm_settings()))


@app.route("/api/settings", methods=["POST"])
def api_save_settings():
    payload = request.get_json(silent=True) or {}
    provider = payload.get("provider", "openai")
    if provider not in PROVIDERS:
        return jsonify({"error": "unknown provider"}), 400

    # An empty API key means "keep the current one" — the frontend
    # never has the real value to send back (see _settings_json above),
    # so leaving it blank must not silently wipe out an already-saved
    # key.
    submitted_key = payload.get("api_key") or ""
    if not submitted_key:
        submitted_key = db.get_llm_settings()["api_key"]

    db.save_llm_settings(
        provider=provider,
        api_key=submitted_key,
        model=(payload.get("model") or "").strip(),
        base_url=(payload.get("base_url") or "").strip(),
    )
    return jsonify(_settings_json(db.get_llm_settings()))


@app.route("/api/settings/test", methods=["POST"])
def api_test_settings():
    settings_row = db.get_llm_settings()
    try:
        chat = build_chat_model(settings_row)
        response = chat.invoke("Reply with exactly: Pintarin connection OK.")
        return jsonify({"success": True, "message": response.content})
    except Exception as exc:
        return jsonify({"success": False, "message": str(exc)})


@app.route("/internal/llm-config", methods=["GET"])
def internal_llm_config():
    # Server-to-server only — every agent lab built on Pintarin (e.g.
    # Bayarin, Lacakin) calls this directly over the Docker network
    # (http://ai-agentic-lab:5000/internal/llm-config) to get the LLM
    # config a trainee configured on the Settings panel, raw API key
    # included, so it can actually run. The public nginx config blocks
    # this exact path prefix so a browser can never reach it — the
    # trainee-facing /api/settings above deliberately never returns the
    # raw key, but something has to, or the agent labs couldn't work.
    row = db.get_llm_settings()
    model, base_url = _resolve_model_and_base_url(row)
    return jsonify({
        "provider": row["provider"],
        "api_key": row["api_key"],
        "model": model,
        "base_url": base_url or "",
    })


@app.route("/reset", methods=["POST"])
def reset():
    # LLM provider/API key/model are instructor configuration (your own
    # API key, entered once), not trainee-caused exploit state — same
    # convention as Pulihin's SMTP settings — so this deliberately
    # leaves llm_settings untouched. Pintarin has no other state yet;
    # there's nothing else for this endpoint to undo until an actual
    # agent lab is built on top of it.
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
