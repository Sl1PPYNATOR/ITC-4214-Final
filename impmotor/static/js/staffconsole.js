$(document).ready(function () {
  $(document).on("click", ".clickable-row", function (event) {
    // Ignore clicks on anything inside the actions container
    if ($(event.target).closest("a, button, form, .row-actions").length > 0) {
      return;
    }

    // no navigation if user is highlighting text to copy it
    const selection = window.getSelection();
    if (selection && selection.toString().length > 0) {
      return;
    }

    const href = $(this).data("href");
    if (href) {
      window.location.href = href;
    }
  });
});