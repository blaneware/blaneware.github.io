(function () {
  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

  function digits(value) {
    return String(value || "").replace(/\D/g, "");
  }

  function fieldValue(form, name) {
    var el = form.elements.namedItem(name);
    if (!el) return "";
    if (el.type === "checkbox") return !!el.checked;
    return String(el.value || "").trim();
  }

  function showStatus(form, kind, html) {
    var box = form.querySelector("[data-form-status]");
    if (!box) return;
    box.className = "form-status " + kind;
    box.innerHTML = html;
  }

  function collectErrors(payload) {
    var parts = [];
    if (!payload || typeof payload !== "object") return parts;
    if (payload.error) parts.push(String(payload.error));
    if (payload.message && payload.message !== payload.error) parts.push(String(payload.message));
    var bags = [payload.errors, payload.fields, payload.fieldErrors];
    bags.forEach(function (bag) {
      if (!bag) return;
      if (Array.isArray(bag)) {
        bag.forEach(function (item) {
          if (typeof item === "string") parts.push(item);
          else if (item && item.message) parts.push(String(item.message));
        });
      } else if (typeof bag === "object") {
        Object.keys(bag).forEach(function (key) {
          var val = bag[key];
          if (Array.isArray(val)) parts.push(key + ": " + val.join(" "));
          else if (val) parts.push(key + ": " + String(val));
        });
      }
    });
    return parts;
  }

  function isSpanish() {
    return (document.documentElement.lang || "").toLowerCase().indexOf("es") === 0;
  }

  function validate(form) {
    var errors = [];
    var es = isSpanish();
    var required = form.querySelectorAll("[required]");
    required.forEach(function (el) {
      var label = el.dataset.label || el.name;
      if (el.type === "checkbox") {
        if (!el.checked) errors.push(es ? "Complete: " + label + "." : label + " is required.");
        return;
      }
      if (!String(el.value || "").trim()) {
        errors.push(es ? "Complete: " + label + "." : label + " is required.");
      }
    });
    var email = form.querySelector('input[type="email"]');
    if (email && email.value && !EMAIL_RE.test(email.value.trim())) {
      errors.push(es ? "Escriba un correo electrónico válido." : "Enter a valid email address.");
    }
    var phone = form.querySelector('input[name="phone"]');
    if (phone && phone.value) {
      var d = digits(phone.value);
      var min = Number(phone.dataset.minDigits || 7);
      var max = Number(phone.dataset.maxDigits || 15);
      if (d.length < min || d.length > max) errors.push(es ? "Escriba un teléfono válido." : "Enter a valid phone number.");
    }
    var issue = form.querySelector('[name="issueDescription"]');
    if (issue && issue.value && issue.value.trim().length < 8) {
      errors.push("Describe the issue in at least 8 characters.");
    }
    var name = form.querySelector('[name="name"]');
    if (name && form.dataset.minName && name.value.trim().length < Number(form.dataset.minName)) {
      errors.push("Enter your name.");
    }
    return errors;
  }

  function buildPayload(form) {
    var payload = {};
    var fields = form.querySelectorAll("input, select, textarea");
    fields.forEach(function (el) {
      if (!el.name) return;
      if (el.type === "checkbox") {
        payload[el.name] = !!el.checked;
        return;
      }
      var value = String(el.value || "").trim();
      if (el.dataset.json === "number") {
        payload[el.name] = value === "" ? "" : Number(value);
        return;
      }
      payload[el.name] = value;
    });
    if (form.dataset.locale) payload.locale = form.dataset.locale;
    if (form.dataset.sourcePage) payload.sourcePage = form.dataset.sourcePage;
    return payload;
  }

  function bind(form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var mailto = form.dataset.mailto || "mailto:bwareracing@gmail.com";
      var clientErrors = validate(form);
      if (clientErrors.length) {
        showStatus(form, "error", clientErrors.join("<br>"));
        var box = form.querySelector("[data-form-status]");
        if (box) box.scrollIntoView({ behavior: "smooth", block: "center" });
        return;
      }
      var submit = form.querySelector('[type="submit"]');
      if (submit) submit.disabled = true;
      showStatus(form, "", form.dataset.sending || "Sending…");
      fetch(form.dataset.endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json"
        },
        body: JSON.stringify(buildPayload(form))
      })
        .then(function (res) {
          return res.json().then(function (data) {
            return { res: res, data: data };
          }).catch(function () {
            return { res: res, data: {} };
          });
        })
        .then(function (result) {
          var data = result.data || {};
          var ok = result.res.ok && data.reference && (data.ok === undefined || data.ok);
          if (!ok) {
            var msgs = collectErrors(data);
            if (!msgs.length) msgs.push(form.dataset.error || "The request could not be saved. Check the fields and try again.");
            showStatus(form, "error", msgs.join("<br>"));
            return;
          }
          form.reset();
          showStatus(
            form,
            "ok",
            '<div class="confirm" role="status"><strong>' +
              (form.dataset.successTitle || "Request received") +
              "</strong><p>" +
              (form.dataset.successLead || "Keep this reference number.") +
              '</p><p>Reference: <strong>' +
              String(data.reference) +
              "</strong></p></div>"
          );
        })
        .catch(function () {
          showStatus(
            form,
            "error",
            (form.dataset.network || "Network error. Email the same details and we will follow up.") +
              ' <a href="' +
              mailto +
              '">bwareracing@gmail.com</a>'
          );
        })
        .finally(function () {
          if (submit) submit.disabled = false;
        });
    });
  }

  document.querySelectorAll("form[data-endpoint]").forEach(bind);
})();
