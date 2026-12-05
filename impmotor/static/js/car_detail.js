$(function () {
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

  function escapeHtml(text) {
    return $("<div>").text(text).html();
  }

  const csrftoken = getCookie("csrftoken");

  // Wishlist Toggle
  const $wishlistBtn = $("#wishlistToggleBtn");
  if ($wishlistBtn.length) {
    $wishlistBtn.on("click", function () {
      const url = $wishlistBtn.data("url");

      $.ajax({
        url: url,
        method: "POST",
        headers: { "X-CSRFToken": csrftoken },
        success: function (data) {
          if (!data.ok) return;

          const $icon = $wishlistBtn.find("i");
          const $label = $("#wishlistBtnText");
          $("#wishlistCountDisplay").text(data.wishlist_count);

          if (data.wishlisted) {
            $wishlistBtn.removeClass("btn-outline-danger").addClass("btn-danger");
            $icon.attr("class", "bi bi-heart-fill me-1");
            $label.text("Saved in Wishlist");
          } else {
            $wishlistBtn.removeClass("btn-danger").addClass("btn-outline-danger");
            $icon.attr("class", "bi bi-heart me-1");
            $label.text("Add to Wishlist");
          }
        },
      });
    });
  }

  // Asynchronous Rating & Review Submission
  const $reviewForm = $("#reviewAjaxForm");
  if ($reviewForm.length) {
    $reviewForm.on("submit", function (e) {
      e.preventDefault();

      const $alertBox = $("#reviewAlert");
      const $submitBtn = $("#reviewSubmitBtn");
      $submitBtn.prop("disabled", true);

      $.ajax({
        url: $reviewForm.attr("action"),
        method: "POST",
        data: $reviewForm.serialize(),
        headers: { "X-CSRFToken": csrftoken },
        success: function (data) {
          $submitBtn.prop("disabled", false);
          if (!data.ok) return;

          $("#avgRatingDisplay").text(data.avg_rating);
          $("#reviewCountDisplay").text(data.review_count);
          $("#reviewsHeaderCount").text(data.review_count);

          $("#noReviewsPlaceholder").remove();

          const rev = data.review;
          const commentHtml = rev.comment
            ? `<p class="mb-0 small">${escapeHtml(rev.comment)}</p>`
            : "";

          const cardHtml = `
            <div class="border rounded p-3" data-review-user="${escapeHtml(rev.username)}">
              <div class="d-flex justify-content-between align-items-center mb-1">
                <div class="fw-semibold">
                    ${escapeHtml(rev.username)}
                    <span class="badge bg-warning text-dark ms-1">
                    ${rev.rating} / 5 <i class="bi bi-star-fill ms-1"></i>
                    </span>
                </div>
                <small class="text-muted">${escapeHtml(rev.updated_at)}</small>
              </div>
              ${commentHtml}
            </div>`;

          const $list = $("#reviewsList");
          const $existingCard = $list.find(
            `[data-review-user="${CSS.escape(rev.username)}"]`
          );

          if ($existingCard.length) {
            $existingCard.replaceWith(cardHtml);
          } else {
            $list.prepend(cardHtml);
          }

          $submitBtn.text("Update Review");
          $alertBox
            .attr("class", "alert alert-success py-2 small")
            .text("Your rating and review have been saved.");
        },
        error: function () {
          $submitBtn.prop("disabled", false);
          $alertBox
            .attr("class", "alert alert-danger py-2 small")
            .text("Could not save your review. Please check your rating and try again.");
        },
      });
    });
  }
});