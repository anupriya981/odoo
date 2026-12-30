(function () {
  'use strict';

  // Back-to-top + hide announcement on scroll
  const btt = document.getElementById('backToTop');
  window.addEventListener('scroll', () => {
    const y = window.scrollY;
    if (btt) btt.classList.toggle('visible', y > 600);
    document.body.classList.toggle('scrolled', y > 40);
  }, { passive: true });
  if (btt) {
    btt.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  // Category filter
  const pills = document.querySelectorAll('.cat-pill');
  const grid = document.getElementById('productGrid');
  pills.forEach((pill) => {
    pill.addEventListener('click', () => {
      pills.forEach((p) => p.classList.remove('active'));
      pill.classList.add('active');
      const cat = pill.dataset.cat;
      if (!grid) return;
      grid.querySelectorAll('[data-cat]').forEach((card) => {
        const show = cat === 'all' || card.dataset.cat === cat;
        card.style.display = show ? '' : 'none';
        if (show) {
          card.animate(
            [{ opacity: 0, transform: 'translateY(10px)' }, { opacity: 1, transform: 'translateY(0)' }],
            { duration: 350, easing: 'ease-out' }
          );
        }
      });
    });
  });

  // Hero pagination cycle (visual only)
  const dots = document.querySelectorAll('.hero-pagination .dot');
  if (dots.length) {
    let active = 0;
    setInterval(() => {
      dots[active].classList.remove('active');
      active = (active + 1) % dots.length;
      dots[active].classList.add('active');
    }, 4200);
  }

  // Product card → product detail page
  document.querySelectorAll('.product-card').forEach((card) => {
    card.addEventListener('click', (e) => {
      // Ignore clicks on action buttons inside the card
      if (e.target.closest('.wish-btn') || e.target.closest('.quick-add')) return;
      window.location.href = 'product.html';
    });
  });

  // "Add to Cart" quick-add buttons inside product cards → cart page
  document.querySelectorAll('.quick-add').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      window.location.href = 'cart.html';
    });
  });

})();
