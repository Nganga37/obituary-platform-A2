(function () {
  const form = document.getElementById("obituary-form");
  if (!form) return;

  const fields = {
    name: { el: form.querySelector("#name"), required: true, maxLen: 100 },
    date_of_birth: { el: form.querySelector("#date_of_birth"), required: true, isDate: true },
    date_of_death: { el: form.querySelector("#date_of_death"), required: true, isDate: true },
    author: { el: form.querySelector("#author"), required: true, maxLen: 100 },
    content: { el: form.querySelector("#content"), required: true },
  };

  function showError(name, show) {
    const errEl = form.querySelector(`[data-error-for="${name}"]`);
    const field = fields[name];
    if (!errEl || !field) return;
    field.el.classList.add("touched");
    errEl.classList.toggle("show", show);
  }

  function validateField(name) {
    const field = fields[name];
    const value = (field.el.value || "").trim();
    let valid = true;

    if (field.required && value.length === 0) valid = false;
    if (valid && field.maxLen && value.length > field.maxLen) valid = false;

    if (valid && field.isDate && value) {
      const parsed = new Date(value);
      if (isNaN(parsed.getTime())) valid = false;
    }

    showError(name, !valid);
    return valid;
  }

  function validateDateOrder() {
    const dob = fields.date_of_birth.el.value;
    const dod = fields.date_of_death.el.value;
    if (dob && dod && new Date(dob) > new Date(dod)) {
      showError("date_of_death", true);
      const errEl = form.querySelector('[data-error-for="date_of_death"]');
      if (errEl) errEl.textContent = "Date of death must be after date of birth.";
      return false;
    }
    return true;
  }

  Object.keys(fields).forEach((name) => {
    fields[name].el.addEventListener("blur", () => validateField(name));
    fields[name].el.addEventListener("input", () => {
      if (fields[name].el.classList.contains("touched")) validateField(name);
    });
  });

  form.addEventListener("submit", (e) => {
    let allValid = true;
    Object.keys(fields).forEach((name) => {
      if (!validateField(name)) allValid = false;
    });
    if (!validateDateOrder()) allValid = false;

    if (!allValid) {
      e.preventDefault();
      const firstInvalid = form.querySelector(".field-error.show");
      if (firstInvalid) {
        firstInvalid.closest(".field").querySelector("input, textarea").focus();
      }
    }
  });
})();
