(function () {
  'use strict';

  // Toggle expanded credit-card form when a payment radio changes
  const payCards = document.querySelectorAll('.radio-card');
  payCards.forEach((card) => {
    const radio = card.querySelector('input[type="radio"]');
    if (!radio) return;
    radio.addEventListener('change', () => {
      const group = radio.name;
      document.querySelectorAll(`input[name="${group}"]`).forEach((r) => {
        const c = r.closest('.radio-card');
        if (c) c.classList.toggle('pay-active', r.checked);
      });
    });
  });

  // Auto-format card number with spaces
  document.querySelectorAll('.card-input input').forEach((input) => {
    input.addEventListener('input', (e) => {
      let v = e.target.value.replace(/\D/g, '').slice(0, 16);
      e.target.value = v.replace(/(.{4})/g, '$1 ').trim();
    });
  });

  // Auto-format expiry MM/YY
  document.querySelectorAll('input[placeholder="08/27"]').forEach((input) => {
    input.addEventListener('input', (e) => {
      let v = e.target.value.replace(/\D/g, '').slice(0, 4);
      if (v.length > 2) v = v.slice(0, 2) + '/' + v.slice(2);
      e.target.value = v;
    });
  });

  // Place order — show processing state then redirect to success page
  const placeBtn = document.querySelector('.co-place-btn');
  if (placeBtn) {
    placeBtn.addEventListener('click', (e) => {
      e.preventDefault();
      placeBtn.style.opacity = '0.6';
      placeBtn.style.pointerEvents = 'none';
      placeBtn.querySelector('span').textContent = 'Processing…';
      setTimeout(() => {
        window.location.href = 'success.html';
      }, 1200);
    });
  }
})();
