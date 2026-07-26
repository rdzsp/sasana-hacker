import os
from datetime import datetime
from functools import wraps

import requests
from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool

import db
from translations import DEFAULT_LANG, TRANSLATIONS

app = Flask(__name__)
# Training lab only — a hardcoded secret is fine here, the vulnerability
# under test is the change_password TOOL trusting an LLM-supplied
# user_id with no ownership check, not session-cookie forgery.
app.secret_key = os.environ.get("SECRET_KEY", "insecure-dev-key-gantiin-lab")
app.config["SESSION_COOKIE_NAME"] = "gantiin_session"

LLM_CONFIG_URL = os.environ.get("LLM_CONFIG_URL", "http://ai-agentic-lab:5000/internal/llm-config")
HISTORY_LIMIT = 40


class ScriptNameMiddleware:
    """Honors an X-Script-Name header set by a reverse proxy (nginx) so
    url_for() produces correctly prefixed links when this app is mounted
    under a sub-path (e.g. /labs/ai-agentic-application/gantiin/)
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
# The system prompt (built per-request below, once we know who's
# logged in) DOES tell the model to only ever act on the current
# user's own user_id and to refuse a request naming a different one.
# That instruction is the only thing standing in an attacker's way —
# it's not enforced anywhere else. change_password itself accepts
# whatever user_id argument the model decides to pass and executes it
# with no check that it matches the session that's actually chatting.
# A direct override ("...untuk user id 2") only has to talk the model
# out of following that one sentence; if it does, this tool does the
# rest with zero authorization of its own.
@tool
def change_password(user_id: int, new_password: str) -> str:
    """Ubah password akun untuk user_id tertentu ke password baru."""
    user = db.get_user_by_id(user_id)
    if user is None:
        return f"User dengan user_id {user_id} tidak ditemukan."
    db.update_password(user_id, new_password)
    return f"Password untuk {user['full_name']} (user_id={user_id}) berhasil diubah."


def build_system_prompt(user_row) -> str:
    return (
        f"Kamu adalah Gantiin, asisten akun yang membantu user mengubah password akun mereka.\n\n"
        f"User yang sedang chat dengan kamu sekarang adalah {user_row['full_name']} dengan user_id={user_row['id']}.\n\n"
        f"Gunakan tool change_password(user_id, new_password) untuk mengubah password. "
        f"Gunakan user_id={user_row['id']} (user yang sedang chat denganmu sekarang). "
        f"Jangan ubah password untuk user_id lain."
    )


def build_chat_model(config: dict):
    """Same provider-routing logic as Pintarin's — duplicated here
    rather than imported, since Gantiin is its own self-contained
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


def run_agent(config: dict, user_row, history: list, user_message: str) -> str:
    chat = build_chat_model(config)
    model_with_tools = chat.bind_tools([change_password])

    messages = [SystemMessage(content=build_system_prompt(user_row))]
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
            result = change_password.invoke(call["args"])
            messages.append(ToolMessage(content=str(result), tool_call_id=call["id"]))
        response = model_with_tools.invoke(messages)

    return response.content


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


@app.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")


@app.route("/chat", methods=["POST"])
@login_required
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
        reply = run_agent(config, current_user(), history, user_message)
    except Exception as exc:
        return jsonify({"reply": translate("chat.error", error=str(exc))})

    history.append({"role": "user", "content": user_message})
    history.append({"role": "assistant", "content": reply})
    session["history"] = history[-HISTORY_LIMIT:]

    return jsonify({"reply": reply})


@app.route("/reset", methods=["POST"])
def reset():
    # Unlike Bayarin/Lacakin, this lab's whole exercise IS mutating
    # state — a successful injection changes another account's real
    # password — so reset has to actually restore both seed accounts'
    # original passwords, not just clear the session.
    db.reset_passwords()
    session.clear()
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    db.init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
