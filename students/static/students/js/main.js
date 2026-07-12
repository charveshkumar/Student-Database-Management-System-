document.addEventListener("DOMContentLoaded", function () {
    const root = document.documentElement;
    const themeButtons = document.querySelectorAll("[data-theme-choice]");
    const savedTheme = localStorage.getItem("studentdbms-theme") || "light";

    const menuBtn = document.getElementById("menu-toggle");
    const sidebar = document.getElementById("sidebar");
    const mainWrapper = document.getElementById("main-wrapper");

    function applyTheme(theme) {
        root.setAttribute("data-theme", theme);
        localStorage.setItem("studentdbms-theme", theme);

        themeButtons.forEach(function (button) {
            const isActive = button.dataset.themeChoice === theme;
            button.classList.toggle("active", isActive);
            button.setAttribute("aria-pressed", String(isActive));
        });
    }

    applyTheme(savedTheme);

    if (menuBtn) {
        menuBtn.addEventListener("click", function () {
            sidebar.classList.toggle("close");
            mainWrapper.classList.toggle("expand");
        });
    }

    themeButtons.forEach(function (button) {
        button.addEventListener("click", function () {
            applyTheme(button.dataset.themeChoice);
        });
    });

});
