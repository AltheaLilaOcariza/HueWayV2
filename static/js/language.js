document.addEventListener('DOMContentLoaded', function() {
  const languageSelect = document.getElementById('languageSelect');
  const dialectHint = document.getElementById('dialectHint');

  function updateDialectHint() {
    if (languageSelect && dialectHint) {
      const selectedOption = languageSelect.options[languageSelect.selectedIndex].text;
      dialectHint.textContent = "Selected Dialect / Option: " + selectedOption;
    }
  }

  if (languageSelect) {
    // Update when dropdown value changes
    languageSelect.addEventListener('change', updateDialectHint);
    
    // Update immediately on page load
    updateDialectHint();
  }
});