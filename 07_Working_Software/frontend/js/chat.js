let currentSessionId = null;

document.addEventListener("DOMContentLoaded", async () => {
  await requireAuth();

  const sessionList = document.getElementById("session-list");
  const messagesEl = document.getElementById("chat-messages");
  const questionInput = document.getElementById("question-input");
  const sendBtn = document.getElementById("send-btn");
  const newSessionBtn = document.getElementById("new-session-btn");

  document.getElementById("logout-btn").addEventListener("click", async () => {
    await API.post("/api/auth/logout", {});
    window.location.href = "/";
  });

  async function loadSessions() {
    const sessions = await API.get("/api/chat/sessions");
    if (!sessions.length) {
      const session = await API.post("/api/chat/sessions", {});
      currentSessionId = session.id;
      renderSessions([session]);
      return;
    }
    if (!currentSessionId) currentSessionId = sessions[0].id;
    renderSessions(sessions);
    loadMessages();
  }

  function renderSessions(sessions) {
    sessionList.innerHTML = sessions.map((s) => `
      <div class="session-item ${s.id === currentSessionId ? "active" : ""}" data-id="${s.id}">
        ${s.title}
      </div>
    `).join("");

    sessionList.querySelectorAll(".session-item").forEach((el) => {
      el.addEventListener("click", () => {
        currentSessionId = parseInt(el.dataset.id);
        renderSessions(sessions);
        loadMessages();
      });
    });
  }

  async function loadMessages() {
    if (!currentSessionId) return;
    const messages = await API.get(`/api/chat/sessions/${currentSessionId}/messages`);
    if (!messages.length) {
      messagesEl.innerHTML = `<div class="empty-state">Ask a question about your uploaded documents.</div>`;
      return;
    }
    messagesEl.innerHTML = messages.map(renderMessage).join("");
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  function renderMessage(msg) {
    if (msg.role === "user") {
      return `<div class="message user"><div class="bubble">${escapeHtml(msg.content)}</div></div>`;
    }

    let meta = {};
    let sources = [];
    try { meta = JSON.parse(msg.metadata_json || "{}"); } catch {}
    try { sources = JSON.parse(msg.sources_json || "[]"); } catch {}

    let sourcesHtml = "";
    if (sources.length) {
      sourcesHtml = `<details class="sources-panel" open>
        <summary>Sources (${sources.length})</summary>
        ${sources.map((s) => `
          <div class="source-item">
            <div class="doc-name">${escapeHtml(s.document_name)}${s.page ? ` — Page ${s.page}` : ""}</div>
            <div style="color:var(--text-muted); font-size:0.78rem;">Relevance: ${(s.relevance_score * 100).toFixed(0)}%</div>
            <div style="margin-top:0.3rem;">${escapeHtml(s.excerpt)}</div>
            <a href="/api/documents/${s.document_id}/download" target="_blank" style="font-size:0.8rem;">View original</a>
          </div>
        `).join("")}
      </details>`;
    }

    let recsHtml = "";
    if (meta.recommendations && meta.recommendations.length) {
      recsHtml = `<div class="recommendations"><strong>Recommendations:</strong><ul>${meta.recommendations.map((r) => `<li>${escapeHtml(r)}</li>`).join("")}</ul></div>`;
    }

    const conf = meta.confidence ? confidenceBadge(meta.confidence) : "";

    return `<div class="message assistant">
      <div class="bubble">${escapeHtml(msg.content)}</div>
      <div class="message-meta">${conf}</div>
      ${sourcesHtml}
      ${recsHtml}
    </div>`;
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  async function sendQuestion() {
    const question = questionInput.value.trim();
    if (!question || !currentSessionId) return;

    sendBtn.disabled = true;
    questionInput.disabled = true;

    messagesEl.innerHTML += `<div class="message user"><div class="bubble">${escapeHtml(question)}</div></div>`;
    messagesEl.innerHTML += `<div class="message assistant" id="loading-msg"><div class="bubble"><span class="spinner"></span> Analyzing documents...</div></div>`;
    messagesEl.scrollTop = messagesEl.scrollHeight;
    questionInput.value = "";

    try {
      await API.post(`/api/chat/sessions/${currentSessionId}/query`, { question });
      document.getElementById("loading-msg")?.remove();
      await loadSessions();
    } catch (err) {
      document.getElementById("loading-msg")?.remove();
      messagesEl.innerHTML += `<div class="message assistant"><div class="bubble" style="color:var(--danger)">Error: ${escapeHtml(err.message)}</div></div>`;
    } finally {
      sendBtn.disabled = false;
      questionInput.disabled = false;
      questionInput.focus();
    }
  }

  sendBtn.addEventListener("click", sendQuestion);
  questionInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendQuestion();
    }
  });

  newSessionBtn.addEventListener("click", async () => {
    const session = await API.post("/api/chat/sessions", {});
    currentSessionId = session.id;
    await loadSessions();
    messagesEl.innerHTML = `<div class="empty-state">New session started. Ask a question.</div>`;
  });

  loadSessions();
});
