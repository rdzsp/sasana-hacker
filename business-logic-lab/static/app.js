// The shop page never renders a price input anywhere — each "Buy now"
// button just carries the product's own real price in a data attribute,
// set server-side from the same catalog the product card's own display
// price comes from. This file always sends that same value straight
// through in the JSON body. Nothing stops a request crafted outside
// this file (Burp Repeater, curl, a replayed devtools Network entry)
// from sending a different price instead — see app.py's /checkout
// handler for what happens then.

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".buy-link").forEach((button) => {
    button.addEventListener("click", () => {
      const body = {
        product_id: Number(button.dataset.productId),
        quantity: 1,
        price: Number(button.dataset.price),
      };
      fetch(button.dataset.apiUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }).then(async (res) => {
        if (res.ok) {
          window.alert(button.dataset.successMessage);
          window.location.reload();
          return;
        }
        const data = await res.json().catch(() => ({}));
        window.alert(data.error || button.dataset.failMessage);
      });
    });
  });
});
