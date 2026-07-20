document.addEventListener("DOMContentLoaded", () => {
  const topupButton = document.getElementById("topup-button");
  if (topupButton) {
    topupButton.addEventListener("click", () => {
      fetch(topupButton.dataset.apiUrl, {
        method: "POST",
        credentials: "same-origin",
      }).then((res) => {
        if (res.ok) {
          window.location.reload();
        }
      });
    });
  }

  // The donation form enforces a minimum here in the browser (the
  // amount input's min attribute, plus this same check re-run before
  // the request ever fires) — but that's a UX nicety, not a security
  // boundary. Nothing about this file's own request is special; a
  // request built outside it entirely (Burp Repeater, curl, a replayed
  // devtools Network entry) can send whatever amount it wants straight
  // to /donate/<username>, including a negative one. See app.py's
  // donate() handler for what happens then.
  const donateForm = document.getElementById("donate-form");
  if (donateForm) {
    donateForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const errorEl = document.getElementById("donate-error");
      const amount = Number(donateForm.amount.value);
      const minimum = Number(donateForm.amount.min);
      if (!Number.isFinite(amount) || amount < minimum) {
        errorEl.textContent = donateForm.dataset.belowMinimumMessage;
        errorEl.hidden = false;
        return;
      }

      fetch(donateForm.dataset.apiUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ amount, message: donateForm.message.value }),
      }).then(async (res) => {
        if (res.ok) {
          window.alert(donateForm.dataset.successMessage);
          window.location.href = donateForm.dataset.dashboardUrl;
          return;
        }
        const data = await res.json().catch(() => ({}));
        errorEl.textContent = data.error || donateForm.dataset.failMessage;
        errorEl.hidden = false;
      });
    });
  }
});
