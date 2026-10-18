(function () {
    const theme = localStorage.getItem("huewayTheme") || "pink";
    const darkMode = localStorage.getItem("huewayDarkMode") === "true";

    document.documentElement.dataset.theme = theme;
    document.documentElement.classList.toggle("dark-mode", darkMode);
})();