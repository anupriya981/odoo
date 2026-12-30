(function () {
  'use strict';

  // Quantity steppers
  document.querySelectorAll('.ci-qty button').forEach((btn) => {
    btn.addEventListener('click', () => {
      const input = btn.parentElement.querySelector('input');
      if (!input) return;
      const step = parseInt(btn.dataset.qty || '1', 10);
      const next = Math.max(1, Math.min(10, (parseInt(input.value, 10) || 1) + step));
      input.value = next;
    });
  });

  // Remove item with confirm
  document.querySelectorAll('.ci-link').forEach((link) => {
    if (link.textContent.trim().toLowerCase().startsWith('remove')) {
      link.addEventListener('click', () => {
        const item = link.closest('.cart-item');
        if (!item) return;
        item.style.transition = 'opacity .3s ease, transform .3s ease, max-height .3s ease, padding .3s ease, margin .3s ease';
        item.style.opacity = '0';
        item.style.transform = 'translateX(20px)';
        setTimeout(() => item.remove(), 300);
      });
    }
  });

  // Apply promo (visual only)
  const applyBtn = document.querySelector('.promo-apply');
  if (applyBtn) {
    applyBtn.addEventListener('click', () => {
      const input = document.querySelector('.promo-input input');
      const hint = document.querySelector('.promo-hint');
      if (input && hint && input.value.trim()) {
        hint.innerHTML = '<i class="bi bi-check-circle text-success"></i> <strong>' + input.value.toUpperCase() + '</strong> applied successfully';
      }
    });
  }

  // Clear cart with simple confirm
  const clearBtn = document.querySelector('.clear-cart');
  if (clearBtn) {
    clearBtn.addEventListener('click', () => {
      if (confirm('Remove all items from your cart?')) {
        document.querySelectorAll('.cart-item').forEach((item) => item.remove());
      }
    });
  }
})();
