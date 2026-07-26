document.addEventListener("DOMContentLoaded", () => {
  const button = document.getElementById("follow-button");
  if (!button) return;

  const errorEl = document.getElementById("follow-error");

  button.addEventListener("click", () => {
    errorEl.hidden = true;
    const isFollowing = button.dataset.following === "true";
    const url = isFollowing ? button.dataset.unfollowUrl : button.dataset.followUrl;

    button.disabled = true;
    button.textContent = button.dataset.pendingLabel;

    fetch(url, { method: "POST", credentials: "same-origin" })
      .then(async (res) => {
        const data = await res.json().catch(() => ({}));
        if (res.ok) {
          window.location.reload();
          return;
        }
        errorEl.textContent = data.error || button.dataset.failMessage;
        errorEl.hidden = false;
        button.disabled = false;
        button.textContent = isFollowing ? button.dataset.unfollowLabel : button.dataset.followLabel;
      })
      .catch(() => {
        button.disabled = false;
        button.textContent = isFollowing ? button.dataset.unfollowLabel : button.dataset.followLabel;
      });
  });
});
