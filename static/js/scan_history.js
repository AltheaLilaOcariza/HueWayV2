document.addEventListener('DOMContentLoaded', function() {
    const deleteButtons = document.querySelectorAll('.delete-item-btn');
    
    deleteButtons.forEach(button => {
        button.addEventListener('click', function() {
            const row = this.closest('.history-item-row');
            if (row) {
                row.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
                row.style.opacity = '0';
                row.style.transform = 'scale(0.95)';
                setTimeout(() => {
                    row.remove();
                    
                    
                    const list = document.getElementById('historyItemsList');
                    if (list && list.querySelectorAll('.history-item-row').length === 0) {
                        list.innerHTML = `
                          <div style="text-align: center; padding: 3rem 1rem; color: #555; font-weight: 800;" id="emptyHistoryState">
                            <p style="font-size: 1.1rem; margin-bottom: 0.5rem;">No scan history yet.</p>
                            <p style="font-size: 0.85rem; color: #777;">Capture or upload a new scan to display it here!</p>
                          </div>
                        `;
                    }
                }, 300);
            }
        });
    });
});