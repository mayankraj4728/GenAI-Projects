"""
Flask backend for the Persona-Based AI Chatbot.

Routes:
  GET  /              -> serves the chat UI
  GET  /api/personas  -> returns persona metadata (name, title, suggestions)
  POST /api/chat      -> accepts {persona, messages} and returns the assistant reply

============================================================
YOUR ACTION REQUIRED:
  1. Copy .env.example to .env and put your real OPENAI_API_KEY in it.
     (Or swap the LLM client below for Anthropic / Gemini / Groq —
      see the comment block in `call_llm` for how.)
  2. Run:    pip install -r requirements.txt
  3. Run:    python app.py
  4. Open:   http://localhost:5000
============================================================
"""

import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from personas import PERSONAS

load_dotenv()

app = Flask(__name__)

# ---------------------------------------------------------------------------
# LLM client
# ---------------------------------------------------------------------------
# Default: OpenAI. The OpenAI Python SDK (>=1.0) is used.
#
# Want to use a different provider? Replace the body of `call_llm` below.
# Examples:
#   Anthropic:  pip install anthropic; client = anthropic.Anthropic()
#               client.messages.create(model="claude-sonnet-4-6", system=..., messages=...)
#   Groq:       Same OpenAI SDK with base_url="https://api.groq.com/openai/v1"
#   Gemini:     pip install google-generativeai
# ---------------------------------------------------------------------------
from openai import OpenAI

# Lazy-init so the app can still boot (and show a friendly error) if the key is missing.
_client = None


def get_client():
    global _client
    if _client is None:
        # .strip() defends against accidental leading/trailing spaces or newlines
        # in the .env file — a common cause of silent 401s from the OpenAI API.
        api_key = (os.getenv("OPENAI_API_KEY") or "").strip()
        if not api_key or api_key.startswith("PASTE_") or api_key == "sk-your-openai-key-here":
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
            )
        # OPENAI_BASE_URL lets you point at any OpenAI-compatible endpoint
        # (Groq, Together, Ollama, OpenRouter, etc.) without changing code.
        base_url = (os.getenv("OPENAI_BASE_URL") or "").strip() or None
        _client = OpenAI(api_key=api_key, base_url=base_url)
    return _client


def call_llm(system_prompt: str, messages: list[dict]) -> str:
    """Call the LLM and return the assistant reply text.

    `messages` is a list of {"role": "user"|"assistant", "content": str}.
    The system prompt is injected separately and is NEVER sent from the client.
    """
    client = get_client()
    response = client.chat.completions.create(
        # Pick any model you have access to. gpt-4o-mini is cheap and good for this assignment.
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "system", "content": system_prompt}] + messages,
        temperature=0.7,
        max_tokens=400,
    )
    return response.choices[0].message.content.strip()


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/personas")
def list_personas():
    """Return metadata only — never expose system prompts to the client."""
    return jsonify(
        {
            key: {
                "name": p["name"],
                "title": p["title"],
                "suggestions": p["suggestions"],
            }
            for key, p in PERSONAS.items()
        }
    )


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    persona_key = data.get("persona")
    messages = data.get("messages", [])

    if persona_key not in PERSONAS:
        return jsonify({"error": "Unknown persona."}), 400
    if not isinstance(messages, list) or not messages:
        return jsonify({"error": "messages must be a non-empty list."}), 400

    # Trim very long histories to keep token usage in check (last 20 turns).
    trimmed = messages[-20:]

    system_prompt = PERSONAS[persona_key]["system_prompt"]

    try:
        reply = call_llm(system_prompt, trimmed)
        return jsonify({"reply": reply})
    except RuntimeError as e:
        # Missing API key etc. — surface a clean message to the UI.
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        # Network / provider errors — log server-side.
        app.logger.exception("LLM call failed")
        # In debug mode, surface the actual error so you can diagnose quickly.
        # For production you should swap this back to a generic message.
        debug = app.debug
        msg = (
            f"LLM error: {type(e).__name__}: {e}"
            if debug
            else "Sorry, the assistant is unavailable right now. Please try again in a moment."
        )
        return jsonify({"error": msg}), 502


if __name__ == "__main__":
    # debug=True is fine locally. For production deployment, use gunicorn (see README).
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
