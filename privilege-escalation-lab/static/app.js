// The registration FORM never renders a role field — there's no
// dropdown, no hidden input, nothing in the page that says "role" or
// "admin". But every submission this file sends still carries a role
// field in its JSON body, hardcoded to 2 (regular employee) right here,
// client-side. Nothing stops a request crafted outside this file (Burp
// Repeater, curl, a replayed devtools Network entry) from sending role: 1
// instead — see app.py's /api/register handler for what happens then.

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("register-form");
  if (!form) return;

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const body = {
      full_name: form.full_name.value,
      email: form.email.value,
      username: form.username.value,
      password: form.password.value,
      role: 2,
    };
    fetch(form.dataset.apiUrl, {
      method: "POST",
      credentials: "same-origin",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }).then(async (res) => {
      if (res.ok) {
        window.location.href = form.dataset.redirectUrl;
        return;
      }
      const data = await res.json().catch(() => ({}));
      const errorEl = document.getElementById("register-error");
      errorEl.textContent = data.error || form.dataset.failMessage;
      errorEl.hidden = false;
    });
  });
});
