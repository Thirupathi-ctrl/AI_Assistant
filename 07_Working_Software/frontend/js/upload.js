document.addEventListener("DOMContentLoaded", async () => {
  await requireAuth();
  const alertBox = document.getElementById("alert");
  const tableBody = document.getElementById("doc-table-body");
  const uploadZone = document.getElementById("upload-zone");
  const fileInput = document.getElementById("file-input");
  const uploadBtn = document.getElementById("upload-btn");

  document.getElementById("logout-btn").addEventListener("click", async () => {
    await API.post("/api/auth/logout", {});
    window.location.href = "/";
  });

  async function loadDocuments() {
    const docs = await API.get("/api/documents");
    if (!docs.length) {
      tableBody.innerHTML = `<tr><td colspan="7" class="empty-state">No documents uploaded yet.</td></tr>`;
      return;
    }
    tableBody.innerHTML = docs.map((d) => `
      <tr>
        <td>${escapeHtml(d.filename)}</td>
        <td>${d.file_type}</td>
        <td>${statusBadge(d.status)}</td>
        <td>${d.page_count || "—"}</td>
        <td>${formatDate(d.created_at)}</td>
        <td class="error-cell" title="${escapeHtml(d.error_message || "")}">${d.error_message ? escapeHtml(d.error_message) : "—"}</td>
        <td>
          ${d.status === "failed" ? `<a href="#" class="reindex-doc" data-id="${d.id}">Re-index</a> &nbsp;|&nbsp; ` : ""}
          <a href="/api/documents/${d.id}/download" target="_blank">Download</a>
          &nbsp;|&nbsp;
          <a href="#" class="delete-doc" data-id="${d.id}" style="color:var(--danger)">Delete</a>
        </td>
      </tr>
    `).join("");

    document.querySelectorAll(".delete-doc").forEach((el) => {
      el.addEventListener("click", async (e) => {
        e.preventDefault();
        if (!confirm("Delete this document and all indexed content?")) return;
        await API.delete(`/api/documents/${el.dataset.id}`);
        loadDocuments();
      });
    });

    document.querySelectorAll(".reindex-doc").forEach((el) => {
      el.addEventListener("click", async (e) => {
        e.preventDefault();
        el.textContent = "Indexing...";
        try {
          const doc = await API.post(`/api/documents/${el.dataset.id}/reindex`, {});
          if (doc.status === "indexed") {
            showAlert(alertBox, `"${doc.filename}" indexed successfully.`, "success");
          } else {
            showAlert(alertBox, `Re-index failed: ${doc.error_message || "Unknown error"}`);
          }
          loadDocuments();
        } catch (err) {
          showAlert(alertBox, err.message);
          loadDocuments();
        }
      });
    });
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  async function checkHealth() {
    try {
      const health = await API.get("/api/health");
      if (!health.openai_configured) {
        showAlert(
          alertBox,
          "OpenAI API key is not configured. Add OPENAI_API_KEY to your .env file and restart the server before uploading documents.",
          "error"
        );
      }
    } catch {
      // ignore
    }
  }

  uploadZone.addEventListener("click", () => fileInput.click());
  uploadZone.addEventListener("dragover", (e) => { e.preventDefault(); uploadZone.classList.add("dragover"); });
  uploadZone.addEventListener("dragleave", () => uploadZone.classList.remove("dragover"));
  uploadZone.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadZone.classList.remove("dragover");
    fileInput.files = e.dataTransfer.files;
    updateFileLabel();
  });

  fileInput.addEventListener("change", updateFileLabel);

  function updateFileLabel() {
    const count = fileInput.files.length;
    document.getElementById("file-label").textContent = count
      ? `${count} file(s) selected`
      : "Drag & drop files here or click to browse";
  }

  uploadBtn.addEventListener("click", async () => {
    if (!fileInput.files.length) {
      showAlert(alertBox, "Please select at least one file.");
      return;
    }
    const formData = new FormData();
    for (const file of fileInput.files) {
      formData.append("files", file);
    }
    uploadBtn.disabled = true;
    uploadBtn.innerHTML = '<span class="spinner"></span> Uploading...';
    try {
      const result = await API.upload("/api/documents/upload", formData);
      let msg = `Uploaded ${result.uploaded.length} document(s) successfully.`;
      if (result.errors.length) {
        msg += ` ${result.errors.length} error(s): ${result.errors.map((e) => e.filename).join(", ")}`;
      }
      showAlert(alertBox, msg, result.errors.length ? "error" : "success");
      fileInput.value = "";
      updateFileLabel();
      loadDocuments();
    } catch (err) {
      showAlert(alertBox, err.message);
    } finally {
      uploadBtn.disabled = false;
      uploadBtn.textContent = "Upload & Index";
    }
  });

  loadDocuments();
  checkHealth();
});
