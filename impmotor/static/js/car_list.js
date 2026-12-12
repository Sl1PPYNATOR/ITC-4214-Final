(function ($) {
  "use strict";

  // toggle the subcategory dropdown to match the selected parent category
  function syncSubcategories($parentSelect) {
    const $form = $parentSelect.closest(".catalogue-filter-form");
    const subMap = $form.data("subcategoryMap") || {};
    const targetSelector = $parentSelect.data("subTarget");
    const $subSelect = $(targetSelector);

    if (!$subSelect.length) {
      return;
    }

    const parentSlug = $parentSelect.val() || "";
    const currentSelected = String($subSelect.attr("data-selected") || "");
    const subs = parentSlug ? (subMap[parentSlug] || []) : [];

    $subSelect.empty().append(
      $("<option>", { value: "", text: "All in Category" })
    );

    $.each(subs, function (_, sub) {
      const $option = $("<option>", {
        value: sub.slug,
        text: sub.name,
      });

      if (sub.slug === currentSelected) {
        $option.prop("selected", true);
      }

      $subSelect.append($option);
    });

    if (subs.length === 0) {
      $subSelect.prop("disabled", true).val("");
    } else {
      $subSelect.prop("disabled", false);
    }

    $subSelect.removeAttr("data-selected");
  }

  $(function () {
    $(".category-parent-select").each(function () {
      const $select = $(this);
      syncSubcategories($select);
      $select.on("change", function () {
        syncSubcategories($select);
      });
    });
  });
})(jQuery);