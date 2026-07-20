const STORAGE_KEY = "aksesin_jwt";

function base64UrlDecode(segment) {
  const padded = segment.replace(/-/g, "+").replace(/_/g, "/").padEnd(segment.length + ((4 - (segment.length % 4)) % 4), "=");
  return decodeURIComponent(
    atob(padded)
      .split("")
      .map((c) => "%" + c.charCodeAt(0).toString(16).padStart(2, "0"))
      .join("")
  );
}

function decodeJwtPart(token, index) {
  const parts = token.split(".");
  if (parts.length < 2 || !parts[index]) return null;
  try {
    return JSON.parse(base64UrlDecode(parts[index]));
  } catch (e) {
    return null;
  }
}

function showDashboard(token) {
  document.getElementById("login-section").hidden = true;
  document.getElementById("dashboard-section").hidden = false;
  document.getElementById("logout-button").hidden = false;

  const header = decodeJwtPart(token, 0);
  const payload = decodeJwtPart(token, 1);

  document.getElementById("raw-token").textContent = token;
  document.getElementById("decoded-header").textContent = JSON.stringify(header, null, 2);
  document.getElementById("decoded-payload").textContent = JSON.stringify(payload, null, 2);

  const username = payload && payload.sub ? payload.sub : "?";
  const role = payload && payload.role ? payload.role : "?";
  document.getElementById("dashboard-welcome").textContent = window.I18N.welcomeTemplate
    .replace("{username}", username)
    .replace("{role}", role);
}

function renderAdminSuccess(data) {
  const rows = data.accounts
    .map(
      (acc) => `<tr><td>${acc.username}</td><td>${acc.full_name}</td><td>${acc.role}</td></tr>`
    )
    .join("");
  document.getElementById("admin-result").innerHTML = `
    <h2 class="section-heading">${window.I18N.adminSuccessHeading}</h2>
    <table class="admin-table">
      <thead>
        <tr><th>${window.I18N.colUsername}</th><th>${window.I18N.colFullName}</th><th>${window.I18N.colRole}</th></tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  `;
}

function renderAdminError(message) {
  document.getElementById("admin-result").innerHTML = `<p class="form-error">${message}</p>`;
}

document.addEventListener("DOMContentLoaded", () => {
  const existingToken = localStorage.getItem(STORAGE_KEY);
  if (existingToken) {
    showDashboard(existingToken);
  }

  const loginForm = document.getElementById("login-form");
  loginForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const errorEl = document.getElementById("login-error");
    errorEl.hidden = true;

    fetch(window.API.login, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        username: loginForm.username.value,
        password: loginForm.password.value,
      }),
    })
      .then(async (res) => {
        const data = await res.json().catch(() => ({}));
        if (!res.ok) {
          errorEl.textContent = data.error || window.I18N.loginError;
          errorEl.hidden = false;
          return;
        }
        localStorage.setItem(STORAGE_KEY, data.token);
        showDashboard(data.token);
      });
  });

  document.getElementById("admin-button").addEventListener("click", () => {
    const token = localStorage.getItem(STORAGE_KEY);
    fetch(window.API.admin, {
      headers: { Authorization: `Bearer ${token}` },
    }).then(async (res) => {
      const data = await res.json().catch(() => ({}));
      if (res.ok) {
        renderAdminSuccess(data);
      } else if (res.status === 403) {
        renderAdminError(window.I18N.adminForbidden);
      } else {
        renderAdminError(data.error || window.I18N.adminError);
      }
    });
  });

  document.getElementById("logout-button").addEventListener("click", () => {
    localStorage.removeItem(STORAGE_KEY);
    window.location.reload();
  });
});
