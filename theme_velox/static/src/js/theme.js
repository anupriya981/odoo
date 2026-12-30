/** @odoo-module **/
import publicWidget from '@web/legacy/js/public/public_widget';

(function initSearchOverlay() {
    function isEditorActive() {
        return (
            document.body.classList.contains('editor_enable') ||
            document.body.classList.contains('o_website_preview') ||
            document.querySelector('.o_editable') !== null
        );
    }

    function wire() {
        if (isEditorActive()) return;

        const overlay = document.getElementById('searchOverlay');
        if (!overlay) return;
        const openBtn  = document.getElementById('openSearchBtn');
        const closeBtn = document.getElementById('closeSearchBtn');
        const input    = document.getElementById('searchInput');

        const open = () => {
            overlay.classList.add('active');
            document.body.style.overflow = 'hidden';
            if (input) setTimeout(() => input.focus(), 200);
        };
        const close = () => {
            overlay.classList.remove('active');
            document.body.style.overflow = '';
        };

        if (openBtn)  openBtn.addEventListener('click',  e => { e.preventDefault(); open(); });
        if (closeBtn) closeBtn.addEventListener('click',  close);
        overlay.addEventListener('click', e => { if (e.target === overlay) close(); });
        document.addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
    }

    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', wire, { once: true });
    } else {
        wire();
    }
})();

/* ── publicWidget — only handles things inside #wrapwrap ── */
publicWidget.registry.VeloxTheme = publicWidget.Widget.extend({
    selector: '#wrapwrap',
    disabledInEditableMode: false,

    start() {
        const sup = this._super(...arguments);
        this._navSticky();
        this._parallax();
        return sup;
    },

    _navSticky() {
        const nav = document.querySelector('.velox-nav');
        if (!nav) return;
        const onScroll = () => nav.classList.toggle('velox-nav-scrolled', window.scrollY > 40);
        window.addEventListener('scroll', onScroll, { passive: true });
        onScroll();
    },

    _parallax() {
        const hero = document.querySelector('.s_velox_hero');
        // Disable on: reduced-motion preference, touch/mobile devices, or small viewports
        if (!hero) return;
        if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
        if (window.matchMedia('(hover: none) and (pointer: coarse)').matches) return;
        if (window.innerWidth < 992) return;

        let ticking = false;
        window.addEventListener('scroll', () => {
            if (!ticking) {
                requestAnimationFrame(() => {
                    if (hero && hero.style) {
                        hero.style.backgroundPositionY = `calc(50% + ${window.scrollY * 0.25}px)`;
                    }
                    ticking = false;
                });
                ticking = true;
            }
        }, { passive: true });
    },
});
