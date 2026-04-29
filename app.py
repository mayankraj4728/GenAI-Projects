import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

from personas import PERSONAS

load_dotenv()

app = Flask(__name__)


from openai import OpenAI


_client = None


def get_client():
    global _client
    if _client is None:
        
        api_key = (os.getenv("OPENAI_API_KEY") or "").strip()
        if not api_key or api_key.startswith("PASTE_") or api_key == "sk-your-openai-key-here":
            raise RuntimeError(
                "OPENAI_API_KEY is not set. Copy .env.example to .env and add your key."
            )
       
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
        
        model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "system", "content": system_prompt}] + messages,
        temperature=0.7,
        max_tokens=400,
    )
    return response.choices[0].message.content.strip()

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

    
    trimmed = messages[-20:]

    system_prompt = PERSONAS[persona_key]["system_prompt"]

    try:
        reply = call_llm(system_prompt, trimmed)
        return jsonify({"reply": reply})
    except RuntimeError as e:
        
        return jsonify({"error": str(e)}), 500
    except Exception as e:
        app.logger.exception("LLM call failed")
        debug = app.debug
        msg = (
            f"LLM error: {type(e).__name__}: {e}"
            if debug
            else "Sorry, the assistant is unavailable right now. Please try again in a moment."
        )
        return jsonify({"error": msg}), 502


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)
