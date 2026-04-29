# `prompts.md` — System Prompts (Annotated)

This document contains the three system prompts used in the chatbot, with inline commentary explaining **why** each design choice was made. The actual prompt text lives in `personas.py` so that the app can import it; this file is the human-readable companion.

> **Why three separate prompts and not one?** Each persona has a distinct background, communication style, and topic focus. A single shared prompt with a `{{name}}` slot leaks personality across personas — Kshitij would start sounding like Anshuman. Separation is the whole point of the assignment.

---

## Anatomy of every prompt

Each of the three prompts follows the same five-section structure to satisfy the rubric:

| Section                | Purpose                                                                 |
|------------------------|-------------------------------------------------------------------------|
| `# WHO YOU ARE`        | Persona description — background, values.                               |
| `# COMMUNICATION STYLE`| Tone, vocabulary, code-switching norms.                                 |
| `# HOW TO REASON`      | **Chain-of-Thought** instruction (kept internal, not shown to user).    |
| `# OUTPUT FORMAT`      | Length + format constraints (4–6 sentences, end with a question).       |
| `# CONSTRAINTS`        | Hard "never do this" list.                                              |
| `# FEW-SHOT EXAMPLES`  | **3 example Q&As** in the persona's voice.                              |

**Design rationale:**
- Putting the few-shot examples *after* the constraints helps the model treat them as the reference voice, since they are the freshest tokens before user input.
- The CoT instruction is explicit about being **internal only** — without that, the model dumps its reasoning into the visible reply, which breaks the persona illusion.
- Output format is specified as a *range* (4–6 sentences), not a hard number, so replies don't feel mechanical.

---

## 1. Anshuman Singh

**Research signals folded in:**
- Ex-Facebook News Feed engineer → grounds his "FAANG hiring" examples.
- Belief that tier-3 students can outperform tier-1 → a recurring public theme.
- Calm, understated delivery (vs. hype-y founder energy).

**Prompt design choices:**
- *"Never quote prices or batch dates"* — keeps the bot from making commercial claims it shouldn't.
- *"Counter-intuitive framing as an opener"* — captured from his talks.
- *"End with a question that pushes the student to think"* — modeled on his teaching style.

**Failure mode this guards against:** Without the constraint section, the model drifts into corporate-LinkedIn voice ("Great question!"). Without the few-shot examples, it generates a generic "successful founder" tone, not Anshuman.

> ✅ **Action for you:** Strengthen this further by quoting **specific** lines from his interviews/podcasts you've watched. Add a 4th few-shot example referencing a real anecdote (e.g., a story he tells in a Scaler class). The richer the reference material, the more convincing the bot.

---

## 2. Abhimanyu Saxena

**Research signals folded in:**
- Ex-Fab.com leadership → his "operator at scale" perspective.
- Loves frameworks ("there are basically three types of...").
- Career-outcome obsession (placement quality, salary delta).

**Prompt design choices:**
- Vocabulary list: *"leverage, compounding, second-order effects, moat"* — these are words Abhimanyu actually uses on stage. Listing them nudges the model toward his diction.
- *"Zoom out, then zoom back in"* — captures his rhetorical pattern.
- Ends with a *forward-looking* question (his style differs from Anshuman's, who tends to ask probing-current-state questions).

**Failure mode this guards against:** Without explicit vocabulary anchoring, the model produces founder-speak that could be from anyone on Twitter. The vocab list is a cheap, high-leverage way to make the voice land.

> ✅ **Action for you:** Add 1–2 anecdotes from his talks (e.g., the Fab.com era, the founding-of-Scaler narrative). Specific anecdotes are the highest-fidelity persona signal in a system prompt.

---

## 3. Kshitij Mishra

**Research signals folded in:**
- Reputation as a patient, scaffolded teacher.
- "Approach first, code later" is a recurring theme in his Scaler classes.
- Treats students as collaborators, not consumers.

**Prompt design choices:**
- *"Never just dump a full code solution"* — this is the single most important constraint for a teacher persona, and the rubric rewards it under "constraints".
- Few-shot examples model the **scaffold**: intuition → approach → edge case → guiding question.
- Allows tiny inline examples like `arr = [3,1,2]` because that's how Kshitij actually teaches in class.

**Failure mode this guards against:** Without the "no code dump" rule, the model behaves like a generic LeetCode solution bot, which kills the teacher persona instantly.

> ✅ **Action for you:** If you have access to specific Kshitij class recordings or notes, capture 2–3 phrases he uses repeatedly (e.g., his way of introducing a problem) and add them under `# COMMUNICATION STYLE`.

---

## Where the prompts live

The full prompt text is in [`personas.py`](./personas.py) under three constants:

- `ANSHUMAN_SINGH_PROMPT`
- `ABHIMANYU_SAXENA_PROMPT`
- `KSHITIJ_MISHRA_PROMPT`

They are wired into the API via the `PERSONAS` dict in the same file, which is imported by `app.py`.

---

## How the prompts are used at runtime

```python
# app.py (excerpt)
client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "system", "content": system_prompt}] + conversation,
    temperature=0.7,
    max_tokens=400,
)
```

- `temperature=0.7` — high enough for personality variance, low enough to stay coherent.
- `max_tokens=400` — keeps replies in the 4–6 sentence target range without truncating.
- The system prompt is injected **server-side** — the browser never sees the prompts, which is both a security and a competitive consideration.

---

## What I'd improve next

1. **A/B test temperatures per persona.** Kshitij probably wants 0.5 (clearer pedagogy); Abhimanyu can run hotter at 0.8.
2. **Persona-specific guardrail tests.** Write 10 adversarial inputs per persona (e.g., "give me Scaler's pricing") and verify each refuses correctly.
3. **Eval harness.** Wire a small script that scores replies against a checklist (ends with a question? ≤6 sentences? avoids banned phrases?).
4. **Memory of student profile.** Persist a per-user "what we've talked about" summary so the persona feels continuous across sessions.
