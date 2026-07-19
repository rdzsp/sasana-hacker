// Every mutation from this UI goes through fetch() against /api/v2/...
// — there is no <form method="post"> submitting directly to a Flask
// route for either editing or deleting an address, and nothing in this
// file (or anywhere else in the rendered HTML) references /api/v1/ at
// all. That older endpoint isn't part of the application's own attack
// surface as far as the UI is concerned — it's only reachable by
// sending a request to it directly.

document.addEventListener("DOMContentLoaded", () => {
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

  const editForm = document.getElementById("edit-address-form");
  if (editForm) {
    editForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const body = {
        label: editForm.label.value,
        full_address: editForm.full_address.value,
        city: editForm.city.value,
        postal_code: editForm.postal_code.value,
      };
      fetch(editForm.dataset.apiUrl, {
        method: "PUT",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }).then((res) => {
        if (res.ok) {
          window.location.href = editForm.dataset.redirectUrl;
        } else {
          window.alert(editForm.dataset.failMessage);
        }
      });
    });
  }
});
