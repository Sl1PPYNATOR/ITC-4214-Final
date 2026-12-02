$(function () {
  const $parentSelect = $("#id_parent_category");
  const $subSelect = $("#id_category");
  const $mapEl = $("#category-map");
  const $otherIdEl = $("#other-category-id");

  if (!$parentSelect.length || !$subSelect.length || !$mapEl.length) return;

  const categoryMap = JSON.parse($mapEl.text() || "{}");
  const otherCategoryId = $otherIdEl.length ? JSON.parse($otherIdEl.text() || '""') : "";
  const $subRow = $subSelect.closest(".mb-3");

  function updateSubcategories(preserveCurrent) {
    const parentId = $parentSelect.val();
    const isOther = Boolean(otherCategoryId) && String(parentId) === String(otherCategoryId);
    const currentValue = preserveCurrent ? $subSelect.val() : "";

    if (isOther) {
      $subSelect.empty().append(
        $("<option>", {
          value: otherCategoryId,
          text: "Other",
          selected: true,
        })
      );
      $subSelect.val(String(otherCategoryId)).prop("disabled", true).prop("required", false);
      $subRow.hide();
      return;
    }

    $subRow.show();
    const items = categoryMap[parentId] || [];
    $subSelect.empty();

    let placeholderText = "- Select Vehicle Type first -";
    if (parentId) {
      placeholderText = items.length
        ? "- Select a subcategory -"
        : "- No subcategories for this type -";
    }

    $subSelect.append(
      $("<option>", {
        value: "",
        text: placeholderText,
      })
    );

    $.each(items, function (_, item) {
      $subSelect.append(
        $("<option>", {
          value: item.id,
          text: item.name,
          selected: String(item.id) === String(currentValue),
        })
      );
    });

    $subSelect.prop("disabled", !parentId).prop("required", Boolean(parentId));
  }

  $parentSelect.on("change", function () {
    updateSubcategories(false);
  });

  updateSubcategories(true);
});