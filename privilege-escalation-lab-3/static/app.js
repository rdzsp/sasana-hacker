document.addEventListener("DOMContentLoaded", () => {
  const switcher = document.getElementById("account-switcher");
  if (switcher) {
    switcher.addEventListener("change", () => {
      const base = switcher.dataset.baseUrl.replace(/\/0\/campaigns$/, "");
      window.location.href = `${base}/${switcher.value}/campaigns`;
    });
  }

  document.querySelectorAll(".delete-link").forEach((button) => {
    button.addEventListener("click", () => {
      if (!window.confirm(button.dataset.confirm)) {
        return;
      }
      fetch(button.dataset.apiUrl, {
        method: "DELETE",
        credentials: "same-origin",
      }).then((res) => {
        if (res.ok) {
          const row = button.closest("tr");
          if (row) row.remove();
        } else {
          window.alert(button.dataset.failMessage);
        }
      });
    });
  });
});
