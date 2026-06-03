function confirmDelete(patientId, patientName) {
  document.getElementById('deletePatientName').textContent = patientName;
  document.getElementById('deleteForm').action = `/patient/${patientId}/delete`;
  document.getElementById('deleteModal').classList.add('open');
}

function closeDeleteModal() {
  document.getElementById('deleteModal').classList.remove('open');
}

document.addEventListener('DOMContentLoaded', function () {

  const overlay = document.createElement('div');
  overlay.id = 'loadingOverlay';
  overlay.innerHTML = '<div class="spinner"></div><p style="color:#6b7280;font-weight:600;font-size:0.9rem;">Analysing blood results with AI…</p>';
  document.body.appendChild(overlay);

  document.querySelectorAll('.flash-close').forEach(function (btn) {
    btn.addEventListener('click', function () {
      this.closest('.flash').remove();
    });
  });

  const form = document.getElementById('patientForm');

  if (form) {
    form.addEventListener('submit', function () {
      if (form.checkValidity()) {
        overlay.classList.add('active');
        const btn = document.getElementById('submitBtn');
        if (btn) {
          btn.disabled = true;
          btn.textContent = 'Processing…';
        }
      }
    });
  }

  const dobInput = document.getElementById('dob');
  if (dobInput) {
    const today = new Date().toISOString().split('T')[0];
    dobInput.setAttribute('max', today);
    dobInput.addEventListener('change', function () {
      if (this.value >= today) {
        this.setCustomValidity('Date of birth cannot be today or a future date.');
      } else {
        this.setCustomValidity('');
      }
    });
  }

  const numericFields = [
    { id: 'glucose',     min: 0, max: 1000 },
    { id: 'haemoglobin', min: 0, max: 25   },
    { id: 'cholesterol', min: 0, max: 1000 },
  ];

  numericFields.forEach(function ({ id, min, max }) {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('input', function () {
      const val = parseFloat(this.value);
      if (isNaN(val)) {
        this.setCustomValidity('Please enter a numeric value.');
      } else if (val < min || val > max) {
        this.setCustomValidity(`Value must be between ${min} and ${max}.`);
      } else {
        this.setCustomValidity('');
      }
    });
  });

});
