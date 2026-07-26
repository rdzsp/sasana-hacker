document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("claim-form");
  if (!form) return;

  const button = form.querySelector("button[type='submit']");
  const errorEl = document.getElementById("claim-error");

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    errorEl.hidden = true;
    button.disabled = true;
    button.textContent = form.dataset.pendingLabel;

    fetch(form.dataset.apiUrl, {
      method: "POST",
      credentials: "same-origin",
    })
      .then(async (res) => {
        const data = await res.json().catch(() => ({}));
        if (res.ok) {
          window.location.reload();
          return;
        }
        errorEl.textContent = data.error || form.dataset.failMessage;
        errorEl.hidden = false;
        button.disabled = false;
        button.textContent = form.dataset.submitLabel;
      })
      .catch(() => {
        button.disabled = false;
        button.textContent = form.dataset.submitLabel;
      });
  });
});
