const tabsEl = document.getElementById("personaTabs");
const chatEl = document.getElementById("chat");
const suggestionsEl = document.getElementById("suggestions");
const formEl = document.getElementById("composer");
const inputEl = document.getElementById("input");
const sendBtn = document.getElementById("sendBtn");
const activePill = document.getElementById("activePill");

let personas = {};
let activeKey = null;
let history = {};
let isSending = false;

async function boot() {
  try {
    const res = await fetch("/api/personas");
    personas = await res.json();
    Object.keys(personas).forEach((k) => (history[k] = []));
    renderTabs();
    setActive(Object.keys(personas)[0]);
  } catch (e) {
    chatEl.innerHTML =
      '<div class="msg error">Could not load personas. Is the server running?</div>';
  }
}

function renderTabs() {
  tabsEl.innerHTML = "";
  Object.entries(personas).forEach(([key, p]) => {
    const btn = document.createElement("button");
    btn.className = "persona-tab";
    btn.dataset.key = key;
    btn.innerHTML = `<div class="pname">${p.name}</div><div class="ptitle">${p.title}</div>`;
    btn.addEventListener("click", () => setActive(key));
    tabsEl.appendChild(btn);
  });
}

function setActive(key) {
  if (key === activeKey) return;
  activeKey = key;

  history[key] = [];

  [...tabsEl.children].forEach((el) => {
    el.classList.toggle("active", el.dataset.key === key);
  });

  activePill.textContent = `Talking to ${personas[key].name}`;

  chatEl.innerHTML = "";
  appendBot(
    `Hi, I'm ${personas[key].name}. ${personas[key].title}. What's on your mind?`,
    false
  );

  renderSuggestions();
  inputEl.focus();
}

function renderSuggestions() {
  suggestionsEl.innerHTML = "";
  personas[activeKey].suggestions.forEach((s) => {
    const chip = document.createElement("button");
    chip.type = "button";
    chip.className = "chip";
    chip.textContent = s;
    chip.addEventListener("click", () => {
      inputEl.value = s;
      formEl.requestSubmit();
    });
    suggestionsEl.appendChild(chip);
  });
}

function appendUser(text) {
  const div = document.createElement("div");
  div.className = "msg user";
  div.innerHTML = `<span class="who">You</span>${escapeHtml(text)}`;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
}

function appendBot(text, persist = true) {
  const div = document.createElement("div");
  div.className = "msg bot";
  const who = personas[activeKey]?.name || "Assistant";
  div.innerHTML = `<span class="who">${escapeHtml(who)}</span>${escapeHtml(
    text
  )}`;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
  if (persist) history[activeKey].push({ role: "assistant", content: text });
}

function appendError(text) {
  const div = document.createElement("div");
  div.className = "msg error";
  div.textContent = text;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
}

function showTyping() {
  const div = document.createElement("div");
  div.className = "msg bot";
  div.id = "typingBubble";
  const who = personas[activeKey]?.name || "Assistant";
  div.innerHTML =
    `<span class="who">${escapeHtml(who)}</span>` +
    `<span class="typing"><span></span><span></span><span></span></span>`;
  chatEl.appendChild(div);
  chatEl.scrollTop = chatEl.scrollHeight;
}

function hideTyping() {
  const t = document.getElementById("typingBubble");
  if (t) t.remove();
}

function escapeHtml(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

formEl.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = inputEl.value.trim();
  if (!text || isSending) return;

  isSending = true;
  sendBtn.disabled = true;
  inputEl.value = "";

  appendUser(text);
  history[activeKey].push({ role: "user", content: text });
  showTyping();

  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        persona: activeKey,
        messages: history[activeKey],
      }),
    });
    const data = await res.json();
    hideTyping();

    if (!res.ok) {
      appendError(data.error || "Something went wrong. Please try again.");

      history[activeKey].pop();
    } else {
      appendBot(data.reply);
    }
  } catch (err) {
    hideTyping();
    appendError("Network error. Check your connection and try again.");
    history[activeKey].pop();
  } finally {
    isSending = false;
    sendBtn.disabled = false;
    inputEl.focus();
  }
});

boot();
