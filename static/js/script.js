document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (form.querySelector('button[type="submit"]').textContent === 'Заказать') {
                if (!confirm('Подтвердить заказ?')) {
                    e.preventDefault();
                }
            }
        });
    });
});