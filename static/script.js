// Confirm Dialog
document.querySelectorAll('form[data-confirm]').forEach(function (form) {
    form.addEventListener('submit', function (event) {
        var ok = confirm(form.dataset.confirm);
        if (!ok) {
            event.preventDefault();
        }
    });
});

// Sign Up Fields
var emailInput = document.getElementById('email');
if (emailInput) {
    function showFieldsForEmail() {
        var email = emailInput.value.toLowerCase();
        var type = 'External';
        if (email.endsWith('@binus.ac.id')) { type = 'Binusian'; }
        if (email.endsWith('@binus.edu')) { type = 'Lecturer'; }
        document.querySelectorAll('.typeFields').forEach(function (box) {
            box.style.display = (box.id === type) ? '' : 'none';
        });
    }
    emailInput.addEventListener('input', showFieldsForEmail);
    showFieldsForEmail();
}
