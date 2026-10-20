document.addEventListener('DOMContentLoaded', function() {
    const languageSelect = document.getElementById('languageSelect');
    if (languageSelect) {
        languageSelect.addEventListener('change', function(e) {
            const selectedOption = e.target.options[e.target.selectedIndex].text;
            const dialectHint = document.getElementById('dialectHint');
            if (dialectHint) {
                dialectHint.textContent = "Selected Dialect / Option: " + selectedOption;
            }
        });
    }
});