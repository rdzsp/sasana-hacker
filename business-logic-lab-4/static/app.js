// The registration FORM only ever collects username/email/password —
// there's no plan selector and no role selector anywhere in the page.
// But every submission this file sends still carries a "plan" field in
// its JSON body, hardcoded to "basic" right here, client-side.
// Upgrading to Premium is supposed to require a separate checkout flow
// this lab doesn't even model. Nothing stops a request crafted outside
// this file (Burp Repeater, curl, a replayed devtools Network entry)
// from sending plan: "premium" instead, or adding a role_id field this
// form never exposes at all — see app.py's /api/register handler for
// what happens then.

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("register-form");
  if (!form) return;

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const body = {
      username: form.username.value,
      email: form.email.value,
      password: form.password.value,
      plan: "basic",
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
