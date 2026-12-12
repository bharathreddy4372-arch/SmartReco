document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("login-form");
  if (loginForm) {
    loginForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const payload = {
        email: event.target.email.value,
        password: event.target.password.value,
      };
      const response = await fetch("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (response.ok) {
        document.cookie = `access_token=${data.access_token}; path=/`;
        window.location.href = "/dashboard";
      } else {
        alert(data.detail || "Login failed");
      }
    });
  }

  const registerForm = document.getElementById("register-form");
  if (registerForm) {
    registerForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const payload = {
        full_name: event.target.full_name.value,
        email: event.target.email.value,
        password: event.target.password.value,
      };
      const response = await fetch("/auth/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (response.ok) {
        document.cookie = `access_token=${data.access_token}; path=/`;
        window.location.href = "/dashboard";
      } else {
        alert(data.detail || "Registration failed");
      }
    });
  }
});
