document.addEventListener("DOMContentLoaded", () => {
  const roleRadios = document.querySelectorAll('input[name="role"]');
  const companyField = document.getElementById("company-name-field");
  if (roleRadios.length && companyField) {
    const syncCompanyField = () => {
      const selected = document.querySelector('input[name="role"]:checked');
      companyField.hidden = !selected || selected.value !== "company";
    };
    roleRadios.forEach((radio) => radio.addEventListener("change", syncCompanyField));
    syncCompanyField();
  }

  // The form at /post-job is only ever linked to from the nav for
  // company accounts, and the page itself redirects a job_seeker who
  // browses here directly straight back to the board — but this file has
  // no idea what role the current session holds, and neither does the
  // endpoint it calls. It just fires the POST.
  const jobForm = document.getElementById("post-job-form");
  if (jobForm) {
    jobForm.addEventListener("submit", (event) => {
      event.preventDefault();
      const body = {
        title: jobForm.title.value,
        description: jobForm.description.value,
        location: jobForm.location.value,
        salary_range: jobForm.salary_range.value,
        employment_type: jobForm.employment_type.value,
      };
      fetch(jobForm.dataset.apiUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      }).then(async (res) => {
        if (res.ok) {
          window.location.href = jobForm.dataset.redirectUrl;
          return;
        }
        const data = await res.json().catch(() => ({}));
        const errorEl = document.getElementById("post-job-error");
        errorEl.textContent = data.error || jobForm.dataset.failMessage;
        errorEl.hidden = false;
      });
    });
  }
});
