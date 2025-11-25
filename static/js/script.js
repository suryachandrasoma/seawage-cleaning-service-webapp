// script.js
document.addEventListener('DOMContentLoaded', function() {
  const contactForm = document.getElementById('contactForm');
  const alertPlaceholder = document.getElementById('alertPlaceholder');

  function showAlert(message, type='success') {
    alertPlaceholder.innerHTML = `
      <div class="alert alert-${type} alert-dismissible fade show" role="alert">
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
      </div>`;
    window.scrollTo({ top: document.getElementById('contact').offsetTop - 80, behavior: 'smooth' });
  }

  contactForm.addEventListener('submit', async function(e) {
    e.preventDefault();
    // Basic HTML5 validation
    if (!contactForm.checkValidity()) {
      contactForm.classList.add('was-validated');
      return;
    }
    const formData = new FormData(contactForm);
    const payload = {};
    formData.forEach((v,k) => payload[k] = v);

    try {
      const res = await fetch('/contact', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify(payload)
      });
      if (!res.ok) {
        const data = await res.json();
        const errors = data.errors ? data.errors.join('<br/>') : 'Submission failed.';
        showAlert(errors, 'danger');
        return;
      }
      const data = await res.json();
      showAlert(data.msg || 'Request submitted!', 'success');
      contactForm.reset();
      contactForm.classList.remove('was-validated');
    } catch (err) {
      showAlert('Network error. Please try again later.', 'danger');
      console.error(err);
    }
  });
});
