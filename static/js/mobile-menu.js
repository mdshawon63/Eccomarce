const navbar = document.querySelector(".navbar");
const menuToggle = document.querySelector(".mobile-menu-toggle");
const mobileNav = document.querySelector("#mobile-nav");

function setMenuOpen(isOpen) {
    navbar.classList.toggle("menu-open", isOpen);
    document.body.classList.toggle("mobile-menu-open", isOpen);
    menuToggle.setAttribute("aria-expanded", String(isOpen));
    menuToggle.setAttribute("aria-label", isOpen ? "Close menu" : "Open menu");
}

menuToggle.addEventListener("click", function () {
    setMenuOpen(menuToggle.getAttribute("aria-expanded") !== "true");
});

navbar.querySelector(".mobile-menu-backdrop").addEventListener("click", function () {
    setMenuOpen(false);
});

mobileNav.addEventListener("click", function (event) {
    if (event.target.closest("a")) {
        setMenuOpen(false);
    }
});

document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && menuToggle.getAttribute("aria-expanded") === "true") {
        setMenuOpen(false);
        menuToggle.focus();
    }
});
