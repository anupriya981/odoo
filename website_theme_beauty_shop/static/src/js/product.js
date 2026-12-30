(function () {
  'use strict';

  /* Thumbnail swap */
  const mainImg = document.getElementById('pdMainImg');
  const thumbs = document.querySelectorAll('.pd-thumb');
  thumbs.forEach((t) => {
    t.addEventListener('click', () => {
      thumbs.forEach((x) => x.classList.remove('active'));
      t.classList.add('active');
      const src = t.dataset.src;
      if (src && mainImg) {
        mainImg.style.opacity = 0;
        setTimeout(() => {
          mainImg.src = src;
          mainImg.style.opacity = 1;
        }, 180);
      }
    });
  });

  /* Quantity */
  document.querySelectorAll('.pd-qty button').forEach((btn) => {
    btn.addEventListener('click', () => {
      const input = btn.parentElement.querySelector('input');
      if (!input) return;
      const step = parseInt(btn.dataset.qty || '1', 10);
      const next = Math.max(1, Math.min(10, (parseInt(input.value, 10) || 1) + step));
      input.value = next;
    });
  });

  /* Size pills */
  document.querySelectorAll('.pd-pills').forEach((group) => {
    const buttons = group.querySelectorAll('button');
    buttons.forEach((b) => {
      b.addEventListener('click', () => {
        buttons.forEach((x) => x.classList.remove('active'));
        b.classList.add('active');
      });
    });
  });

  /* Wishlist toggle */
  const wish = document.querySelector('.pd-wish');
  if (wish) {
    wish.addEventListener('click', () => {
      wish.classList.toggle('active');
      const icon = wish.querySelector('i');
      if (icon) icon.classList.toggle('bi-heart-fill');
    });
  }

  /* Tabs */
  const tabs = document.querySelectorAll('.pd-tab');
  const panels = document.querySelectorAll('.pd-panel');
  tabs.forEach((tab) => {
    tab.addEventListener('click', () => {
      tabs.forEach((t) => t.classList.remove('active'));
      panels.forEach((p) => p.classList.remove('active'));
      tab.classList.add('active');
      const id = 'panel-' + tab.dataset.tab;
      const panel = document.getElementById(id);
      if (panel) panel.classList.add('active');
    });
  });

  /* Sticky mobile bar — show after user scrolls past the main buy button */
  const buyZone = document.querySelector('.pd-buy');
  if (buyZone) {
    window.addEventListener('scroll', () => {
      const rect = buyZone.getBoundingClientRect();
      const passed = rect.bottom < 0;
      document.body.classList.toggle('pd-sticky-show', passed);
    }, { passive: true });
  }
})();
