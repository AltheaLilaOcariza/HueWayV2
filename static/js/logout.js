// Logout button behavior - shared across all pages.
// Works with any form marked with the data-logout-form attribute.
(function () {
    "use strict";

    // Set to false to log out immediately without asking
    var ASK_CONFIRMATION = true;

    document.addEventListener("DOMContentLoaded", function () {
        var forms = document.querySelectorAll("[data-logout-form]");

        forms.forEach(function (form) {
            form.addEventListener("submit", function (event) {
                var button = form.querySelector(".logout-btn");

                // Ignore repeat clicks while the request is already going
                if (button && button.disabled) {
                    event.preventDefault();
                    return;
                }

                if (ASK_CONFIRMATION && !window.confirm("Are you sure you want to log out?")) {
                    event.preventDefault();
                    return;
                }

                // Prevent double-submitting
                if (button) {
                    button.classList.add("is-loading");
                    button.disabled = true;
                }
            });
        });
    });
})();