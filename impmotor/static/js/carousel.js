document.addEventListener("DOMContentLoaded", function () {
    if (typeof bootstrap === "undefined") {
        console.error("Bootstrap JS is missing!");
        return;
    }

    initializeCarousel("#home-carousel", "home-carousel-inner");
    initializeCarousel("#about-carousel", "about-carousel-inner");
});

function initializeCarousel(containerSelector, uniqueId) {
    const container = document.querySelector(containerSelector);
    if (!container) return;

    const carouselElement = container.querySelector(".carousel");
    if (!carouselElement) return;

    carouselElement.id = uniqueId;

    container.querySelectorAll("[data-bs-slide-to], [data-bs-slide]").forEach(function (control) {
        control.setAttribute("data-bs-target", "#" + uniqueId);
    });

    const slideMap = [
        { selector: ".slide-1", attr: "data-img1" },
        { selector: ".slide-2", attr: "data-img2" },
        { selector: ".slide-3", attr: "data-img3" },
    ];

    slideMap.forEach(function (item) {
        const img = container.querySelector(item.selector);
        const imgSrc = container.getAttribute(item.attr);
        if (img && imgSrc) {
            img.setAttribute("src", imgSrc);
        }
    });

    const myCarousel = new bootstrap.Carousel(carouselElement, {
        interval: 5000,
        ride: "carousel",
        touch: true,
    });

    const nextBtn = container.querySelector(".carousel-control-next");
    if (nextBtn) {
        nextBtn.addEventListener("click", function (e) {
            e.preventDefault();
            myCarousel.next();
        });
    }

    const prevBtn = container.querySelector(".carousel-control-prev");
    if (prevBtn) {
        prevBtn.addEventListener("click", function (e) {
            e.preventDefault();
            myCarousel.prev();
        });
    }

    container.querySelectorAll("[data-bs-slide-to]").forEach(function (indicator) {
        indicator.addEventListener("click", function (e) {
            e.preventDefault();
            const slideIndex = parseInt(indicator.getAttribute("data-bs-slide-to"), 10);
            if (!Number.isNaN(slideIndex)) {
                myCarousel.to(slideIndex);
            }
        });
    });

    console.log("Carousel component [" + uniqueId + "] initialized.");
}