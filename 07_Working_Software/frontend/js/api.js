const API = {
  async request(path, options = {}) {
    const res = await fetch(path, {
      credentials: "include",
      headers: { "Content-Type": "application/json", ...options.headers },
      ...options,
    });
    if (res.status === 401 && !path.includes("/auth/")) {
      window.location.href = "/";
      throw new Error("Not authenticated");
    }
    const contentType = res.headers.get("content-type") || "";
    const data = contentType.includes("application/json") ? await res.json() : await res.text();
    if (!res.ok) {
      const msg = typeof data === "object" ? data.detail || JSON.stringify(data) : data;
      throw new Error(msg);
    }
    return data;
  },

  get(path) {
    return this.request(path);
  },

  post(path, body) {
    return this.request(path, { method: "POST", body: JSON.stringify(body) });
  },

  delete(path) {
    return this.request(path, { method: "DELETE" });
  },

  async upload(path, formData) {
    const res = await fetch(path, { method: "POST", credentials: "include", body: formData });
    if (res.status === 401) {
      window.location.href = "/";
      throw new Error("Not authenticated");
    }
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Upload failed");
    return data;
  },
};

async function requireAuth() {
  try {
    const user = await API.get("/api/auth/me");
    const el = document.getElementById("user-display");
    if (el) el.textContent = user.username;
    return user;
  } catch {
    window.location.href = "/";
    return null;
  }
}

function formatDate(iso) {
  return new Date(iso).toLocaleString();
}

function showAlert(container, message, type = "error") {
  container.innerHTML = `<div class="alert alert-${type}">${message}</div>`;
  setTimeout(() => { container.innerHTML = ""; }, 5000);
}

function statusBadge(status) {
  const cls = { indexed: "badge-indexed", processing: "badge-processing", failed: "badge-failed" };
  return `<span class="badge ${cls[status] || ""}">${status}</span>`;
}

function confidenceBadge(level) {
  return `<span class="badge badge-${level}">${level} confidence</span>`;
}
