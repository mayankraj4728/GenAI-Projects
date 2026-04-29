# Reflection — Persona-Based AI Chatbot

> **YOUR ACTION REQUIRED:** This is a starter draft (~400 words) you should rewrite in your own voice before submitting. The rubric awards 2 points specifically for *your* reflection — not a generic one. Replace the bracketed `[...]` placeholders with your actual experience, swap any sentences that don't sound like you, and trim/expand to land in the 300–500 word window.

---

## What worked

The single biggest unlock was treating each system prompt as a layered document — `WHO YOU ARE → STYLE → CHAIN-OF-THOUGHT → OUTPUT FORMAT → CONSTRAINTS → FEW-SHOT` — instead of one wall of text. When I tried a flat prompt for Anshuman, the model produced generic startup-founder voice; once I separated *what to say* from *how to say it* and added three voice-anchored few-shot examples, replies started sounding like him within one or two turns. The few-shot examples did most of the heavy lifting — way more than the description paragraph above them.

The Chain-of-Thought instruction was the second big win. Without `Step 1 → Step 4` and the explicit "do not show this reasoning to the user" line, the model leaked its scaffolding into the reply ("Let me think... first I'll consider X..."), which collapsed the persona illusion. Adding the explicit hide rule kept the reasoning useful but invisible.

On the engineering side, keeping the system prompts server-side in `personas.py` and only exposing metadata to `/api/personas` was a small choice that paid off twice: it prevented the prompts from leaking through DevTools, and it kept the frontend code dumb (it doesn't need to know how the persona is implemented).

## What GIGO taught me

The GIGO principle hit hardest when I wrote the first draft of Kshitij's prompt as "You are a patient DSA teacher. Help students learn." The replies were technically correct but emotionally flat — they could have come from anyone. The moment I added concrete signals from how Kshitij actually teaches (`approach first, code later`, `tiny example arr = [3,1,2]`, `never dump full code`), the bot stopped sounding like ChatGPT-with-a-name and started sounding like an instructor. The lesson is that "be helpful and friendly" is *zero* information — the model already does that. Useful prompts encode the **non-obvious, specific** behaviors that distinguish this persona from a default assistant.

GIGO also showed up in the few-shot examples: my first attempts were short and bland, and the model imitated that bland-ness. Once I wrote longer, more textured examples, replies got richer. The model is a mirror; I had to give it something worth reflecting.

## What I would improve

[Write 2–3 things in your own words. Suggested directions:]
- A persona-specific eval harness with 10 adversarial prompts per persona.
- Persistent per-user memory so the bot remembers context across sessions.
- A/B testing different temperatures per persona (Kshitij at 0.5 for clarity, Abhimanyu at 0.8 for energy).
- Adding voice-anchored examples from real talks/posts I sourced after deeper research.

---

_Word count: ~430. Tweak as needed to land in 300–500._
