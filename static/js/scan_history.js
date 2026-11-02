document.addEventListener('DOMContentLoaded', () => {
    const list  = document.getElementById('historyItemsList');
    const empty = document.getElementById('emptyHistoryState');

    document.querySelectorAll('.delete-form').forEach(form => {
        form.addEventListener('submit', async e => {
            e.preventDefault();

            const row = form.closest('.history-item-row');
            const btn = form.querySelector('button');
            btn.disabled = true;

            try {
                const res = await fetch(form.action, {
                    method: 'POST',
                    headers: { 'X-Requested-With': 'XMLHttpRequest' },
                    body: new FormData(form),   // includes the CSRF token
                });
                if (!res.ok) throw new Error('Delete failed');

                row.style.transition = 'opacity .3s ease, transform .3s ease';
                row.style.opacity = '0';
                row.style.transform = 'scale(.95)';

                setTimeout(() => {
                    row.remove();
                    if (!list.querySelector('.history-item-row')) empty.hidden = false;
                }, 300);
            } catch (err) {
                console.error(err);
                btn.disabled = false;
                alert('Could not delete this scan. Please try again.');
            }
        });
    });
});