document.addEventListener("DOMContentLoaded", async () => {
  const alertBox = document.getElementById("alert");
  const loginForm = document.getElementById("login-form");
  const registerForm = document.getElementById("register-form");
  const tabs = document.querySelectorAll(".tab");

  try {
    await API.get("/api/auth/me");
    window.location.href = "/dashboard";
    return;
  } catch {
    // not logged in
  }

  tabs.forEach((tab) => {
    tab.addEventListener("click", () => {
      tabs.forEach((t) => t.classList.remove("active"));
      tab.classList.add("active");
      const target = tab.dataset.tab;
      loginForm.classList.toggle("hidden", target !== "login");
      registerForm.classList.toggle("hidden", target !== "register");
    });
  });

  loginForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = document.getElementById("login-username").value.trim();
    const password = document.getElementById("login-password").value;
    try {
      await API.post("/api/auth/login", { username, password });
      window.location.href = "/dashboard";
    } catch (err) {
      showAlert(alertBox, err.message);
    }
  });

  registerForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const username = document.getElementById("reg-username").value.trim();
    const password = document.getElementById("reg-password").value;
    try {
      await API.post("/api/auth/register", { username, password });
      await API.post("/api/auth/login", { username, password });
      window.location.href = "/dashboard";
    } catch (err) {
      showAlert(alertBox, err.message);
    }
  });
});
