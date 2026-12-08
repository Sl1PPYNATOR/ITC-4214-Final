$(function () {
  const $modal = $("#cancelOrderModal");
  const $form = $("#cancelOrderForm");
  const $label = $("#cancelOrderLabel");

  if (!$modal.length || !$form.length) {
    return;
  }

  $modal.on("show.bs.modal", function (event) {
    const $trigger = $(event.relatedTarget);
    if (!$trigger.length) {
      return;
    }

    const cancelUrl = $trigger.data("cancel-url");
    const orderId = $trigger.data("order-id");

    if (cancelUrl) {
      $form.attr("action", cancelUrl);
    }

    if ($label.length) {
      $label.text(orderId ? `Order #${orderId}` : "this order");
    }
  });
});
