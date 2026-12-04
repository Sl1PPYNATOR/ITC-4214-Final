$(function () {
    if (typeof window.jQuery === "undefined") {
        console.error("jQuery is missing! Please ensure jQuery is loaded before main.js.");
        return;
    }

    const savedTheme = localStorage.getItem("theme");
    const isDark = savedTheme === "dark";

    applyThemeState(isDark);
    highlightCurrentPageLink();

    $(document).on("click", "#darkModeToggle", function () {
        const nowDark = !$("body").hasClass("dark-mode");
        localStorage.setItem("theme", nowDark ? "dark" : "light");
        applyThemeState(nowDark);
    });
});

function applyThemeState(isDark) {
    $("body").toggleClass("dark-mode", isDark);
    document.documentElement.setAttribute("data-bs-theme", isDark ? "dark" : "light");
    syncDarkModeLabel(isDark);
}

function syncDarkModeLabel(isDark) {
    const $toggleBtn = $("#darkModeToggle");
    if ($toggleBtn.length === 0) return;

    const $icon = $toggleBtn.find("i");
    const label = isDark ? "Switch to light mode" : "Switch to dark mode";

    $toggleBtn.attr("aria-label", label).attr("title", label);

    if ($icon.length > 0) {
        $icon.toggleClass("bi-sun-fill", isDark);
        $icon.toggleClass("bi-moon-stars-fill", !isDark);
    }
}

function highlightCurrentPageLink() {
    const currentPath = window.location.pathname;
    const $links = $(".navbar-nav .nav-link");

    $links.removeClass("active");

    $links.each(function () {
        const $link = $(this);
        const href = $link.attr("href");
        if (!href || href === "#") return;

        if (href === "/") {
            if (currentPath === "/") {
                $link.addClass("active");
            }
        } else if (currentPath.startsWith(href)) {
            $link.addClass("active");
        }
    });
}