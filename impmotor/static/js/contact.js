$(document).ready(function () {
  // Read a named cookie (used here to retrieve 'csrftoken' cookie)
  function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== "") {
      const cookies = document.cookie.split(";");
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim();
        if (cookie.substring(0, name.length + 1) === name + "=") {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
          break;
        }
      }
    }
    return cookieValue;
  }

  // Grab CSRF token for AJAX POST requests
  const csrftoken = getCookie("csrftoken");
  // Locate the contact form; exit early if this script runs on a page without it
  const $form = $("#contactForm");
  if ($form.length === 0) return;

  const fieldMap = {
    name: $("#contactName"),
    email: $("#contactEmail"),
    subject: $("#contactSubject"),
    message: $("#contactMessage"),
  };

  // Highlight invalid fields
  function setFieldError(fieldName, messageText) {
    const $input = fieldMap[fieldName];
    const $feedback = $form.find(`[data-feedback-for="${fieldName}"]`);
    if ($input && $input.length) {
      $input.addClass("is-invalid");
    }
    if ($feedback.length && messageText) {
      $feedback.text(messageText);
    }
  }

  // Remove invalid styling before new validation/submit attempt
  function clearErrors() {
    $.each(fieldMap, function (_, $input) {
      if ($input && $input.length) {
        $input.removeClass("is-invalid");
      }
    });
  }

  // Handle form submission asynchronously
  $form.on("submit", function (event) {
    // Prevent standard full-page form submission and bubbling
    event.preventDefault();
    event.stopPropagation();
    clearErrors();

    // Run native HTML5 validation (required, email format, maxlength)
    const formElement = $form[0];
    if (!formElement.checkValidity()) {
      $.each(fieldMap, function (name, $input) {
        if ($input && $input.length && !$input[0].checkValidity()) {
          setFieldError(name, $input[0].validationMessage);
        }
      });
      return;
    }

    // Disable the submit button while the request is in flight to prevent duplicate sends
    const $submitBtn = $form.find('button[type="submit"]');
    $submitBtn.prop("disabled", true);

    $.ajax({
      url: $form.attr("action"),
      type: "POST",
      // FormData captures all form fields plus Django's hidden csrfmiddlewaretoken input
      data: new FormData(formElement),
      // Required when sending FormData so jQuery does not serialize or override headers
      processData: false,
      contentType: false,
      headers: {
        "X-Requested-With": "XMLHttpRequest",
        "X-CSRFToken": csrftoken,
      },
      success: function (payload) {
        if (!payload || !payload.ok) return;

        // Populate confirmation modal safely via .text() (prevents HTML/XSS injection)
        $("#confName").text(payload.data.name);
        $("#confEmail").text(payload.data.email);
        $("#confSubject").text(payload.data.subject);
        $("#confMessage").text(payload.data.message);

        // Open the Bootstrap confirmation modal
        const $modalEl = $("#confirmationModal");
        if ($modalEl.length && window.bootstrap) {
          bootstrap.Modal.getOrCreateInstance($modalEl[0]).show();
        }

        formElement.reset();
      },
      error: function (xhr) {
        // Display server-side Django form validation errors if returned as JSON
        const payload = xhr.responseJSON;
        if (payload && payload.errors) {
          $.each(payload.errors, function (fieldName, msgs) {
            setFieldError(fieldName, msgs[0]);
          });
        } else {
          setFieldError("message", "Could not submit your message. Please try again.");
        }
      },
      complete: function () {
        $submitBtn.prop("disabled", false);
      },
    });
  });
});