"""Simple FastAPI web UI for SupportDeskEnv."""

from __future__ import annotations

import sys
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
_PARENT_DIR = _THIS_DIR.parent

for _p in (_THIS_DIR, _PARENT_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from env.environment import SupportDeskEnv
from env.models import Action

app = FastAPI(title="SupportDeskEnv Demo")

_env = SupportDeskEnv(max_steps=5)
_initialized = False
_history: list[dict[str, str]] = []


class StepRequest(BaseModel):
    """Incoming user message payload."""

    message: str


def _ensure_initialized() -> None:
    """Initialize environment on first request."""
    global _initialized, _history
    if not _initialized:
        observation = _env.reset()
        _history = [{"role": "agent", "content": f"Ticket: {observation.ticket}"}]
        _initialized = True


@app.get("/", response_class=HTMLResponse)
def index() -> HTMLResponse:
    """Serve a polished chat-like HTML page."""
    return HTMLResponse(
        """
<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>SupportDesk AI Simulator</title>
  <style>
    :root {
      --bg: #f5f7fb;
      --card: #ffffff;
      --text: #111827;
      --muted: #6b7280;
      --primary: #2563eb;
      --primary-hover: #1d4ed8;
      --secondary: #e5e7eb;
      --secondary-hover: #d1d5db;
      --agent: #eef2f7;
      --user: #2563eb;
      --green: #16a34a;
      --orange: #ea580c;
      --red: #dc2626;
      --ring: rgba(37, 99, 235, 0.18);
      --shadow: 0 18px 45px rgba(15, 23, 42, 0.14);
      --shadow-soft: 0 10px 22px rgba(15, 23, 42, 0.10);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px;
      font-family: Arial, system-ui, -apple-system, sans-serif;
      background:
        radial-gradient(1000px 500px at 20% 10%, rgba(37, 99, 235, 0.10), transparent 55%),
        radial-gradient(900px 520px at 90% 30%, rgba(16, 185, 129, 0.10), transparent 50%),
        var(--bg);
      color: var(--text);
    }
    .container {
      width: 100%;
      max-width: 700px;
      background: var(--card);
      border-radius: 16px;
      box-shadow: var(--shadow);
      padding: 18px;
      position: relative;
      overflow: hidden;
    }
    .container:before {
      content: "";
      position: absolute;
      inset: -2px;
      background: linear-gradient(120deg, rgba(37,99,235,0.10), rgba(16,185,129,0.10), rgba(245,158,11,0.08));
      filter: blur(16px);
      z-index: 0;
    }
    .container-inner {
      position: relative;
      z-index: 1;
      background: rgba(255,255,255,0.88);
      border: 1px solid rgba(229,231,235,0.9);
      border-radius: 16px;
      padding: 18px;
      backdrop-filter: blur(6px);
    }
    .header-title {
      margin: 0;
      font-size: 24px;
      font-weight: 700;
    }
    .header-subtitle {
      margin: 6px 0 14px;
      font-size: 14px;
      color: var(--muted);
    }
    .header-row {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 12px;
      margin-bottom: 12px;
    }
    .status-pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      border: 1px solid rgba(229,231,235,0.95);
      background: rgba(255,255,255,0.8);
      padding: 8px 10px;
      border-radius: 999px;
      box-shadow: var(--shadow-soft);
      font-size: 12px;
      color: #374151;
      white-space: nowrap;
    }
    .dot {
      width: 8px;
      height: 8px;
      border-radius: 999px;
      background: #9ca3af;
    }
    .dot.live { background: #22c55e; box-shadow: 0 0 0 4px rgba(34,197,94,0.15); }
    #chat {
      height: 420px;
      overflow-y: auto;
      border: 1px solid #e5e7eb;
      border-radius: 14px;
      padding: 14px;
      background: linear-gradient(180deg, #fbfdff, #f7f9ff);
      box-shadow: inset 0 1px 0 rgba(255,255,255,0.8);
      scroll-behavior: smooth;
    }
    .msg {
      max-width: 82%;
      margin: 8px 0;
      padding: 10px 12px;
      border-radius: 14px;
      line-height: 1.4;
      word-wrap: break-word;
      display: flex;
      gap: 10px;
      align-items: flex-start;
      animation: popIn 180ms ease-out;
    }
    .user {
      margin-left: auto;
      background: transparent;
      color: #ffffff;
      border-bottom-right-radius: 10px;
      flex-direction: row-reverse;
    }
    .agent {
      margin-right: auto;
      background: transparent;
      color: var(--text);
      border-bottom-left-radius: 10px;
    }
    .bubble {
      padding: 10px 12px;
      border-radius: 14px;
      max-width: 100%;
      box-shadow: var(--shadow-soft);
      border: 1px solid rgba(229,231,235,0.9);
      position: relative;
    }
    .bubble.user {
      background: linear-gradient(135deg, rgba(37,99,235,0.95), rgba(59,130,246,0.92));
      color: #ffffff;
      border-color: rgba(37,99,235,0.35);
    }
    .bubble.agent {
      background: rgba(238,242,247,0.9);
      color: var(--text);
    }
    .avatar {
      width: 30px;
      height: 30px;
      border-radius: 999px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      font-size: 12px;
      border: 1px solid rgba(229,231,235,0.9);
      background: #ffffff;
      color: #111827;
      box-shadow: var(--shadow-soft);
      flex: 0 0 auto;
      user-select: none;
    }
    .avatar.user {
      background: rgba(37,99,235,0.12);
      border-color: rgba(37,99,235,0.25);
      color: #1d4ed8;
    }
    .avatar.agent {
      background: rgba(107,114,128,0.10);
      border-color: rgba(107,114,128,0.25);
      color: #374151;
    }
    .msg-meta {
      margin-top: 6px;
      font-size: 11px;
      color: rgba(107,114,128,0.85);
    }
    @keyframes popIn {
      from { transform: translateY(4px); opacity: 0.0; }
      to { transform: translateY(0); opacity: 1.0; }
    }
    .meta {
      margin-top: 14px;
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
      font-size: 14px;
    }
    #agentResponse {
      flex: 1 1 100%;
      color: #374151;
    }
    .badge {
      display: inline-flex;
      align-items: center;
      padding: 6px 10px;
      border-radius: 999px;
      color: #ffffff;
      font-weight: 600;
      box-shadow: var(--shadow-soft);
    }
    .badge.green { background: var(--green); }
    .badge.orange { background: var(--orange); }
    .badge.red { background: var(--red); }
    #doneStatus {
      color: #374151;
      font-weight: 600;
    }
    .row {
      margin-top: 14px;
      display: flex;
      gap: 10px;
    }
    input {
      flex: 1;
      border: 1px solid #d1d5db;
      border-radius: 14px;
      padding: 12px 14px;
      font-size: 14px;
      outline: none;
    }
    input:focus {
      border-color: #93c5fd;
      box-shadow: 0 0 0 4px var(--ring);
    }
    button {
      border: none;
      border-radius: 14px;
      padding: 0 16px;
      cursor: pointer;
      font-weight: 600;
      transition: background-color 0.2s ease, transform 0.15s ease;
    }
    button:hover { transform: translateY(-1px); }
    #sendBtn { background: var(--primary); color: #fff; }
    #sendBtn:hover { background: var(--primary-hover); }
    #sendBtn:disabled {
      background: #9ca3af;
      cursor: not-allowed;
      transform: none;
    }
    #resetBtn { background: var(--secondary); color: #111827; }
    #resetBtn:hover { background: var(--secondary-hover); }
    #typing {
      display: none;
      margin-top: 10px;
      color: var(--muted);
      font-size: 13px;
      align-items: center;
      gap: 8px;
    }
    .typing-dots {
      display: inline-flex;
      gap: 4px;
    }
    .typing-dots span {
      width: 6px;
      height: 6px;
      border-radius: 999px;
      background: #9ca3af;
      opacity: 0.8;
      animation: bounce 1.2s infinite;
    }
    .typing-dots span:nth-child(2) { animation-delay: 0.15s; }
    .typing-dots span:nth-child(3) { animation-delay: 0.3s; }
    @keyframes bounce {
      0%, 80%, 100% { transform: translateY(0); opacity: 0.6; }
      40% { transform: translateY(-4px); opacity: 1.0; }
    }
  </style>
</head>
<body>
  <div class="container">
    <div class="container-inner">
      <div class="header-row">
        <div>
          <h1 class="header-title">SupportDesk AI Simulator</h1>
          <p class="header-subtitle">Train and evaluate AI customer support agents</p>
        </div>
        <div class="status-pill">
          <span id="liveDot" class="dot"></span>
          <span id="sessionStatus">Session ready</span>
        </div>
      </div>
      <div id="chat"></div>
      <div id="typing">
        <div class="typing-dots"><span></span><span></span><span></span></div>
        <div>Agent is responding...</div>
      </div>
      <div class="meta">
        <div id="agentResponse">Agent response: -</div>
        <div id="rewardScore" class="badge orange">Reward score: -</div>
        <div id="doneStatus">Done: -</div>
      </div>
      <div class="row">
        <input id="messageInput" placeholder="Type your response..." />
        <button id="sendBtn" disabled>Send</button>
        <button id="resetBtn">Reset</button>
      </div>
    </div>
  </div>

  <script>
    const chatEl = document.getElementById("chat");
    const inputEl = document.getElementById("messageInput");
    const agentResponseEl = document.getElementById("agentResponse");
    const rewardScoreEl = document.getElementById("rewardScore");
    const doneStatusEl = document.getElementById("doneStatus");
    const typingEl = document.getElementById("typing");
    const sessionStatusEl = document.getElementById("sessionStatus");
    const liveDotEl = document.getElementById("liveDot");

    function rewardBadgeClass(score) {
      if (score > 0.7) return "badge green";
      if (score >= 0.4) return "badge orange";
      return "badge red";
    }

    function nowTime() {
      const d = new Date();
      return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
    }

    function renderMessages(messages) {
      chatEl.innerHTML = "";
      for (const m of messages) {
        const div = document.createElement("div");
        const isUser = m.role === "user";
        div.className = "msg " + (isUser ? "user" : "agent");

        const avatar = document.createElement("div");
        avatar.className = "avatar " + (isUser ? "user" : "agent");
        avatar.textContent = isUser ? "U" : "A";

        const bubbleWrap = document.createElement("div");
        const bubble = document.createElement("div");
        bubble.className = "bubble " + (isUser ? "user" : "agent");
        bubble.textContent = m.content;

        const meta = document.createElement("div");
        meta.className = "msg-meta";
        meta.textContent = m.time || "";

        bubbleWrap.appendChild(bubble);
        bubbleWrap.appendChild(meta);

        div.appendChild(avatar);
        div.appendChild(bubbleWrap);
        chatEl.appendChild(div);
      }
      chatEl.scrollTop = chatEl.scrollHeight;
    }

    function setBusy(isBusy) {
      typingEl.style.display = isBusy ? "flex" : "none";
      liveDotEl.className = isBusy ? "dot live" : "dot";
      sessionStatusEl.textContent = isBusy ? "Thinking" : "Session ready";
    }

    async function resetEnv() {
      setBusy(true);
      const res = await fetch("/reset", { method: "POST" });
      const data = await res.json();
      const messages = (data.history || []).map(m => ({...m, time: nowTime()}));
      renderMessages(messages);
      agentResponseEl.textContent = "Agent response: " + data.response;
      rewardScoreEl.className = rewardBadgeClass(data.reward);
      rewardScoreEl.textContent = "Reward score: " + data.reward;
      doneStatusEl.textContent = "Done: " + data.done;
      inputEl.value = "";
      sendBtn.disabled = true;
      setBusy(false);
    }

    async function sendStep() {
      const message = inputEl.value.trim();
      if (!message) return;
      setBusy(true);
      const res = await fetch("/step", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message })
      });
      const data = await res.json();
      const messages = (data.history || []).map(m => ({...m, time: nowTime()}));
      renderMessages(messages);
      agentResponseEl.textContent = "Agent response: " + data.response;
      rewardScoreEl.className = rewardBadgeClass(data.reward);
      rewardScoreEl.textContent = "Reward score: " + data.reward;
      doneStatusEl.textContent = "Done: " + data.done;
      inputEl.value = "";
      sendBtn.disabled = true;
      setBusy(false);
    }

    const sendBtn = document.getElementById("sendBtn");
    document.getElementById("sendBtn").addEventListener("click", sendStep);
    document.getElementById("resetBtn").addEventListener("click", resetEnv);
    inputEl.addEventListener("input", () => {
      sendBtn.disabled = inputEl.value.trim().length === 0;
    });
    inputEl.addEventListener("keydown", (e) => {
      if (e.key === "Enter" && !sendBtn.disabled) sendStep();
    });

    resetEnv();
  </script>
</body>
</html>
        """
    )


@app.get("/start")
def start() -> dict:
    """Start session by resetting environment."""
    return reset_env()


@app.post("/reset")
def reset_env() -> dict:
    """Reset environment state and conversation."""
    global _initialized, _history
    observation = _env.reset()
    _initialized = True
    _history = [{"role": "agent", "content": f"Ticket: {observation.ticket}"}]
    return {
        "response": f"Ticket: {observation.ticket}",
        "reward": 0.0,
        "done": False,
        "history": _history,
    }


@app.post("/step")
def step(req: StepRequest) -> dict:
    """Process one message through environment step."""
    _ensure_initialized()
    user_message = req.message.strip()
    _history.append({"role": "user", "content": user_message})

    _observation, reward, done, _info = _env.step(Action(response=user_message))
    agent_response = reward.feedback or "Processed."
    _history.append({"role": "agent", "content": agent_response})

    return {
        "response": agent_response,
        "reward": reward.score,
        "done": done,
        "history": _history,
    }
