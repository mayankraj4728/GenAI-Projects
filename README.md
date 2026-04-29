# Scaler Personas — Persona-Based AI Chatbot

> Assignment 01 — Prompt Engineering | Scaler Academy

A working chatbot that lets users talk to three Scaler/InterviewBit personalities — **Anshuman Singh**, **Abhimanyu Saxena**, and **Kshitij Mishra** — each driven by a distinct, hand-crafted system prompt.

---

## ✨ Features

- **3 distinct personas** with separate system prompts (see `prompts.md`).
- **Persona switcher** — switching personas resets the conversation.
- **Suggestion chips** with persona-specific quick-start questions.
- **Typing indicator** while the LLM call is in flight.
- **Mobile-responsive** chat UI (single-column layout, tested at 360px width).
- **Graceful error handling** — friendly UI message instead of a crash on API failure.
- **Secrets via `.env`** — no API keys in source.

---

## 🧱 Tech Stack

| Layer    | Choice                              |
|----------|-------------------------------------|
| Backend  | Python 3.11 + Flask                 |
| LLM      | OpenAI Chat Completions (`gpt-4o-mini`) — easily swappable |
| Frontend | Vanilla HTML / CSS / JS (no build step) |
| Deploy   | Gunicorn-ready via `Procfile`       |

---

## 🚀 Local Setup

```bash
# 1. Clone and enter the folder
git clone <your-repo-url>
cd project1

# 2. Create a virtualenv (recommended)
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure your API key
cp .env.example .env
# Open .env and put your real OPENAI_API_KEY in it

# 5. Run the dev server
python app.py
# → http://localhost:5000
```

---

## 🌍 Deploy

This project is configured to deploy out-of-the-box on any platform that respects a `Procfile` (Render, Railway, Fly.io, Heroku-style hosts).

### Render (recommended — free tier works)
1. Push this repo to GitHub.
2. On [render.com](https://render.com) → **New + → Web Service** → connect the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `gunicorn app:app`
5. Add environment variable: `OPENAI_API_KEY = sk-...`
6. Deploy. You'll get a public URL like `https://your-app.onrender.com`.

### Railway
1. New Project → Deploy from GitHub.
2. Add env var `OPENAI_API_KEY`.
3. Railway auto-detects the `Procfile`.

> **TODO (you):** Once deployed, paste the live URL here:
>
> 🔗 **Live demo:** _<add your deployed URL>_

---

## 📸 Screenshots

> **TODO (you):** Add screenshots of the deployed app here. Suggested:
> - `docs/screenshot-desktop.png` — full chat view on desktop
> - `docs/screenshot-mobile.png` — chat on a 375px-wide viewport
> - `docs/screenshot-switch.png` — persona switching in action
>
> ```markdown
> ![Desktop view](docs/screenshot-desktop.png)
> ![Mobile view](docs/screenshot-mobile.png)
> ```

---

## 📁 Project Structure

```
project1/
├── app.py                 # Flask backend & API routes
├── personas.py            # 3 system prompts + metadata
├── requirements.txt
├── Procfile               # Deployment entrypoint (gunicorn)
├── runtime.txt            # Pins Python 3.11 for Render/Heroku
├── .env.example           # Template — copy to .env locally
├── .gitignore
├── README.md              # ← you're here
├── prompts.md             # Annotated system prompts (rubric criterion #5)
├── reflection.md          # 300–500 word reflection
├── templates/
│   └── index.html         # Chat UI shell
└── static/
    ├── style.css          # Mobile-first styles
    └── script.js          # Chat logic, persona switching, typing indicator
```

---

## 🔌 API Reference

| Method | Path             | Purpose                                                      |
|--------|------------------|--------------------------------------------------------------|
| GET    | `/`              | Serves the chat UI.                                          |
| GET    | `/api/personas`  | Returns persona metadata (name, title, suggestions). System prompts are **never** sent to the client. |
| POST   | `/api/chat`      | Body: `{ persona: "anshuman" \| "abhimanyu" \| "kshitij", messages: [...] }`. Returns `{ reply: string }`. |

---

## 🔐 Secrets Policy

- `.env` is **gitignored**. Only `.env.example` ships in the repo.
- The OpenAI key is read server-side via `os.getenv("OPENAI_API_KEY")` and never sent to the browser.
- System prompts are kept server-side too — only persona metadata leaves the backend.

---

## 🔄 Swapping the LLM Provider

The LLM call is isolated in `call_llm()` inside `app.py`. To switch providers (Anthropic, Gemini, Groq), replace the body of that function — the rest of the app needs no changes. Inline comments in `app.py` show example bindings.

---

## ✅ Submission Checklist

- [x] `.env.example` present, no real keys committed
- [x] Three distinct persona prompts in `prompts.md`
- [x] Persona switcher resets conversation
- [x] Typing indicator + suggestion chips
- [x] Mobile responsive
- [x] Error handling on API failure
- [ ] **TODO:** Public GitHub repo link
- [ ] **TODO:** Live deployed URL (above)
- [ ] **TODO:** Screenshots in `docs/`
- [ ] **TODO:** Reflection in `reflection.md`

---

## 📜 License

Built for educational purposes as part of the Scaler Prompt Engineering course.
