document.addEventListener("DOMContentLoaded", async () => {
  await requireAuth();

  const conflictsEl = document.getElementById("conflicts-content");
  const summaryEl = document.getElementById("summary-content");
  const entitiesEl = document.getElementById("entities-content");
  const conflictBtn = document.getElementById("run-conflicts-btn");
  const summaryBtn = document.getElementById("run-summary-btn");

  document.getElementById("logout-btn").addEventListener("click", async () => {
    await API.post("/api/auth/logout", {});
    window.location.href = "/";
  });

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  async function loadEntities() {
    try {
      const data = await API.get("/api/analysis/entities");
      entitiesEl.innerHTML = `
        <div style="margin-bottom:1rem;">
          <strong>Topics</strong>
          <div class="tag-list">${data.topics.length ? data.topics.map((t) => `<span class="tag">${escapeHtml(t)}</span>`).join("") : "<span style='color:var(--text-muted)'>None extracted yet</span>"}</div>
        </div>
        <div style="margin-bottom:1rem;">
          <strong>Entities</strong>
          <div class="tag-list">${data.entities.length ? data.entities.map((t) => `<span class="tag">${escapeHtml(t)}</span>`).join("") : "<span style='color:var(--text-muted)'>None extracted yet</span>"}</div>
        </div>
        <div>
          <strong>Stakeholders</strong>
          <div class="tag-list">${data.stakeholders.length ? data.stakeholders.map((t) => `<span class="tag">${escapeHtml(t)}</span>`).join("") : "<span style='color:var(--text-muted)'>None extracted yet</span>"}</div>
        </div>
      `;
    } catch (err) {
      entitiesEl.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
    }
  }

  conflictBtn.addEventListener("click", async () => {
    conflictBtn.disabled = true;
    conflictsEl.innerHTML = `<div class="empty-state"><span class="spinner"></span> Analyzing conflicts...</div>`;
    try {
      const result = await API.post("/api/analysis/conflicts", {});
      if (!result.conflicts.length) {
        conflictsEl.innerHTML = `
          <div class="alert alert-success">No conflicts detected.</div>
          <p>${escapeHtml(result.summary)}</p>
          <p style="color:var(--text-muted); font-size:0.85rem; margin-top:0.5rem;">${escapeHtml(result.confidence_assessment)}</p>
        `;
        return;
      }
      conflictsEl.innerHTML = `
        <p style="margin-bottom:0.75rem;">${escapeHtml(result.summary)}</p>
        <p style="color:var(--text-muted); font-size:0.85rem; margin-bottom:1rem;">${escapeHtml(result.confidence_assessment)}</p>
        ${result.conflicts.map((c) => `
          <div class="conflict-item ${c.severity}">
            <div><strong>Statement A</strong> (${escapeHtml(c.source_a)}): ${escapeHtml(c.statement_a)}</div>
            <div style="margin-top:0.4rem;"><strong>Statement B</strong> (${escapeHtml(c.source_b)}): ${escapeHtml(c.statement_b)}</div>
            <div style="margin-top:0.4rem; color:var(--text-muted);">${escapeHtml(c.explanation)}</div>
            <div style="margin-top:0.3rem;"><span class="badge badge-${c.severity === "high" ? "low" : c.severity}">${c.severity} severity</span></div>
          </div>
        `).join("")}
      `;
    } catch (err) {
      conflictsEl.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
    } finally {
      conflictBtn.disabled = false;
    }
  });

  summaryBtn.addEventListener("click", async () => {
    summaryBtn.disabled = true;
    summaryEl.innerHTML = `<div class="empty-state"><span class="spinner"></span> Generating executive summary...</div>`;
    try {
      const result = await API.post("/api/analysis/executive-summary", {});
      summaryEl.innerHTML = `
        <div style="white-space:pre-wrap; margin-bottom:1rem;">${escapeHtml(result.executive_summary)}</div>
        <div style="margin-bottom:0.75rem;"><strong>Key Findings</strong><ul>${result.key_findings.map((f) => `<li>${escapeHtml(f)}</li>`).join("") || "<li>None identified</li>"}</ul></div>
        <div style="margin-bottom:0.75rem;"><strong>Strategic Recommendations</strong><ul>${result.strategic_recommendations.map((r) => `<li>${escapeHtml(r)}</li>`).join("") || "<li>None identified</li>"}</ul></div>
        <div style="margin-bottom:0.75rem;"><strong>Risks</strong><ul>${result.risks.map((r) => `<li>${escapeHtml(r)}</li>`).join("") || "<li>None identified</li>"}</ul></div>
        <div><strong>Source Documents</strong><div class="tag-list" style="margin-top:0.4rem;">${result.source_documents.map((d) => `<span class="tag">${escapeHtml(d)}</span>`).join("") || "<span style='color:var(--text-muted)'>—</span>"}</div></div>
      `;
    } catch (err) {
      summaryEl.innerHTML = `<div class="alert alert-error">${escapeHtml(err.message)}</div>`;
    } finally {
      summaryBtn.disabled = false;
    }
  });

  loadEntities();
});
