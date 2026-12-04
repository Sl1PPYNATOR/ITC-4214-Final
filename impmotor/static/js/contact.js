$(document).ready(function () {
  const $form = $("#contactForm");
  if ($form.length === 0) return;

  const fieldMap = {
    name: $("#contactName"),
    email: $("#contactEmail"),
    subject: $("#contactSubject"),
    message: $("#contactMessage"),
  };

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

  function clearErrors() {
    $.each(fieldMap, function (_, $input) {
      if ($input && $input.length) {
        $input.removeClass("is-invalid");
      }
    });
  }

  $form.on("submit", function (event) {
    event.preventDefault();
    event.stopPropagation();
    clearErrors();

    const formElement = $form[0];
    if (!formElement.checkValidity()) {
      $.each(fieldMap, function (name, $input) {
        if ($input && $input.length && !$input[0].checkValidity()) {
          setFieldError(name, $input[0].validationMessage);
        }
      });
      return;
    }

    const $submitBtn = $form.find('button[type="submit"]');
    $submitBtn.prop("disabled", true);

    $.ajax({
      url: $form.attr("action"),
      type: "POST",
      data: new FormData(formElement),
      processData: false,
      contentType: false,
      headers: {
        "X-Requested-With": "XMLHttpRequest",
      },
      success: function (payload) {
        if (!payload || !payload.ok) return;

        $("#confName").text(payload.data.name);
        $("#confEmail").text(payload.data.email);
        $("#confSubject").text(payload.data.subject);
        $("#confMessage").text(payload.data.message);

        const $modalEl = $("#confirmationModal");
        if ($modalEl.length && window.bootstrap) {
          bootstrap.Modal.getOrCreateInstance($modalEl[0]).show();
        }

        formElement.reset();
      },
      error: function (xhr) {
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