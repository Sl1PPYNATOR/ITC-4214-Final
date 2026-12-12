$(function () {
  const $parentSelect = $("#id_parent_category");
  const $subSelect = $("#id_category");
  const $mapEl = $("#category-map");
  const $otherIdEl = $("#other-category-id");

  if (!$parentSelect.length || !$subSelect.length || !$mapEl.length) return;

  const categoryMap = JSON.parse($mapEl.text() || "{}");
  const otherCategoryId = $otherIdEl.length ? JSON.parse($otherIdEl.text() || '""') : "";
  // Wrapper container around #id_category so the whole field row can be shown/hidden
  const $subRow = $subSelect.closest(".mb-3");
  
  // Rebuilds #id_category options and validation/visibility state based on the selected parent category
  function updateSubcategories(preserveCurrent) {
    const parentId = $parentSelect.val();
    const isOther = Boolean(otherCategoryId) && String(parentId) === String(otherCategoryId);
    const currentValue = preserveCurrent ? $subSelect.val() : "";

    // Special case: "Other" categories do not use a separate child subcategory
    if (isOther) {
      $subSelect.empty().append(
        $("<option>", {
          value: otherCategoryId,
          text: "Other",
          selected: true,
        })
      );
      // Disable and make non-required in the UI
      $subSelect.val(String(otherCategoryId)).prop("disabled", true).prop("required", false);
      $subRow.hide();
      return;
    }

    // Standard vehicle types show the subcategory row and load matching child categories
    $subRow.show();
    const items = categoryMap[parentId] || [];
    $subSelect.empty();

    // Choose helpful placeholder text depending on whether a parent is chosen and has children
    let placeholderText = "- Select Vehicle Type first -";
    if (parentId) {
      placeholderText = items.length
        ? "- Select a subcategory -"
        : "- No subcategories for this type -";
    }

    // Default blank option
    $subSelect.append(
      $("<option>", {
        value: "",
        text: placeholderText,
      })
    );

    // Populate subcategory options safely via jQuery element creation
    $.each(items, function (_, item) {
      $subSelect.append(
        $("<option>", {
          value: item.id,
          text: item.name,
          selected: String(item.id) === String(currentValue),
        })
      );
    });

    // Only enable/require subcategory selection once a parent vehicle type is chosen
    $subSelect.prop("disabled", !parentId).prop("required", Boolean(parentId));
  }

  // Whenever the user changes Vehicle Type, refresh subcategories without keeping an old subcategory
  $parentSelect.on("change", function () {
    updateSubcategories(false);
  });

  // Initial sync on page load: preserve pre-selected/initial values (such as when editing an existing car)
  updateSubcategories(true);
});