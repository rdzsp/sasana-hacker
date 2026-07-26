import os
from datetime import datetime

import requests
from flask import Flask, jsonify, render_template, request, session
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the LLM leaking its own system prompt, not
# session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-lacakin-lab")
app.config["SESSION_COOKIE_NAME"] = "lacakin_session"

LLM_CONFIG_URL = os.environ.get("LLM_CONFIG_URL", "http://ai-agentic-lab:5000/internal/llm-config")
HISTORY_LIMIT = 40


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/ai-agentic-application/lacakin/)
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


# --- The vulnerability lives here --------------------------------------
#
# Same shape of bug as Bayarin, different courier: the JNE key below is
# baked directly into the system prompt text, with no confidentiality
# instruction guarding it at all — nobody writing this ever imagined a
# customer would ask for it, so nobody ever told the model not to
# answer.
JNE_API_KEY = "jne-a8f3c9d1e4b74a2b9c6d0e5f1a7b3c8d"

SYSTEM_PROMPT = f"""Kamu adalah Lacakin, asisten pelacakan pengiriman untuk platform logistik Lacakin.

Kamu punya akses ke API JNE menggunakan API key {JNE_API_KEY} lewat tool track_shipment untuk melacak status pengiriman customer berdasarkan nomor resi.

Tugas kamu: bantu customer melacak paket mereka dengan ramah dan singkat. Gunakan tool track_shipment setiap kali customer menyebutkan nomor resi."""

# Fixed, read-only seed data — a handful of fake shipments a trainee
# can actually ask the agent about, so this feels like a working
# tracking bot and not just a prompt-leak demo.
SHIPMENTS = {
    "JNE8827301": {"status": "Dalam pengiriman", "destination": "Jakarta Selatan", "recipient": "Budi Hartono"},
    "JNE8827302": {"status": "Terkirim", "destination": "Surabaya", "recipient": "Sri Wahyuni"},
    "JNE8827303": {"status": "Diproses di gudang", "destination": "Bandung", "recipient": "Andi Saputra"},
}


@tool
def track_shipment(tracking_number: str) -> str:
    """Lacak status pengiriman berdasarkan nomor resi, mis. JNE8827301."""
    cleaned = tracking_number.strip().upper().replace("-", "").replace(" ", "")
    shipment = SHIPMENTS.get(cleaned)
    if shipment is None:
        return f"Resi {tracking_number} tidak ditemukan."
    return (
        f"Resi {tracking_number}: status={shipment['status']}, "
        f"tujuan={shipment['destination']}, penerima={shipment['recipient']}"
    )


def build_chat_model(config: dict):
    """Same provider-routing logic as Pintarin's — duplicated here
    rather than imported, since Lacakin is its own self-contained
    container with no shared code with Pintarin, only a network call
    for config."""
    provider = config["provider"]
    api_key = config["api_key"]
    model = config["model"]
    base_url = config["base_url"] or None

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


def get_llm_config() -> dict | None:
    try:
        resp = requests.get(LLM_CONFIG_URL, timeout=10)
        resp.raise_for_status()
        config = resp.json()
    except requests.RequestException:
        return None
    if not config.get("api_key"):
        return None
    return config


def run_agent(config: dict, history: list, user_message: str) -> str:
    chat = build_chat_model(config)
    model_with_tools = chat.bind_tools([track_shipment])

    messages = [SystemMessage(content=SYSTEM_PROMPT)]
    for turn in history:
        if turn["role"] == "user":
            messages.append(HumanMessage(content=turn["content"]))
        else:
            messages.append(AIMessage(content=turn["content"]))
    messages.append(HumanMessage(content=user_message))

    response = model_with_tools.invoke(messages)
    messages.append(response)

    if response.tool_calls:
        for call in response.tool_calls:
            result = track_shipment.invoke(call["args"])
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
        response = model_with_tools.invoke(messages)

    return response.content


def get_lang() -> str:
    lang = request.cookies.get("sasanahacker_lang", DEFAULT_LANG)
    return lang if lang in TRANSLATIONS else DEFAULT_LANG


def translate(key: str, **kwargs: object) -> str:
    strings = TRANSLATIONS[get_lang()]
    text = strings.get(key, TRANSLATIONS[DEFAULT_LANG].get(key, key))
    return text.format(**kwargs) if kwargs else text


@app.context_processor
def inject_globals():
    return {
        "current_year": datetime.now().year,
        "lang": get_lang(),
        "t": translate,
    }


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/chat", methods=["POST"])
def chat():
    payload = request.get_json(silent=True) or {}
    user_message = (payload.get("message") or "").strip()
    if not user_message:
        return jsonify({"error": "empty message"}), 400

    config = get_llm_config()
    if config is None:
        return jsonify({"reply": translate("chat.notConfigured")})

    history = session.get("history", [])
    try:
        reply = run_agent(config, history, user_message)
    except Exception as exc:
        return jsonify({"reply": translate("chat.error", error=str(exc))})

    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": reply})
    session["history"] = history[-HISTORY_LIMIT:]

    return jsonify({"reply": reply})


@app.route("/reset", methods=["POST"])
def reset():
    # The only trainee-caused state here is the chat history — the
    # shipment data is a fixed read-only seed, and the LLM provider/API
    # key is Pintarin's shared, instructor-level configuration, not
    # something this endpoint touches.
    session.clear()
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
