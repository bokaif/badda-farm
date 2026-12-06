(() => {
  let activeDrawer = null;
  let toastTimer = null;

  const drawerBackdrop = document.getElementById('drawer-backdrop');
  const mobileBackdrop = document.getElementById('mobile-nav-backdrop');
  const sidebarEl      = document.getElementById('app-sidebar');

  window.showToast = (message) => {
    const toast = document.getElementById('apple-toast');
    const text  = document.getElementById('apple-toast-text');
    if (!toast || !text) return;
    text.textContent = message;
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 2600);
  };

  window.openDrawer = (drawerId) => {
    const panel = document.getElementById(drawerId);
    if (!panel || !drawerBackdrop) return;
    activeDrawer = panel;
    drawerBackdrop.classList.add('open');
    panel.classList.add('open');
  };

  window.closeDrawer = () => {
    if (activeDrawer) activeDrawer.classList.remove('open');
    if (drawerBackdrop) drawerBackdrop.classList.remove('open');
    activeDrawer = null;
  };

  function closeMobileNav() {
    if (sidebarEl) sidebarEl.classList.remove('open');
    if (mobileBackdrop) mobileBackdrop.classList.remove('open');
  }

  document.addEventListener('click', (e) => {
    const openBtn = e.target.closest('[data-drawer-open]');
    if (openBtn) {
      e.preventDefault();
      window.openDrawer(openBtn.getAttribute('data-drawer-open'));
      return;
    }
    if (e.target.closest('[data-drawer-close]')) {
      window.closeDrawer();
      return;
    }
    const toastBtn = e.target.closest('[data-toast]');
    if (toastBtn) {
      e.preventDefault();
      window.showToast(toastBtn.getAttribute('data-toast'));
    }
  });

  if (drawerBackdrop) drawerBackdrop.addEventListener('click', window.closeDrawer);
  if (mobileBackdrop) mobileBackdrop.addEventListener('click', closeMobileNav);

  const mobileBtn = document.getElementById('btn-mobile-menu');
  if (mobileBtn) {
    mobileBtn.addEventListener('click', () => {
      sidebarEl.classList.add('open');
      mobileBackdrop.classList.add('open');
    });
  }

  const profileBtn = document.getElementById('btn-profile-menu');
  const profilePop = document.getElementById('profile-popover');
  if (profileBtn && profilePop) {
    profileBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      const open = profilePop.classList.toggle('open');
      profileBtn.setAttribute('aria-expanded', String(open));
    });
    document.addEventListener('click', () => profilePop.classList.remove('open'));
  }

  document.querySelectorAll('.segmented').forEach((seg) => {
    const indicator = seg.querySelector('.segmented-indicator');
    const buttons   = seg.querySelectorAll('.segmented-btn');
    const targetSel = seg.getAttribute('data-filter-target');

    const move = (btn) => {
      if (!indicator || !btn) return;
      indicator.style.width = `${btn.offsetWidth}px`;
      indicator.style.transform = `translateX(${btn.offsetLeft - 3}px)`;
    };

    const initial = seg.querySelector('.segmented-btn.active') || buttons[0];
    requestAnimationFrame(() => move(initial));

    buttons.forEach((btn) => {
      btn.addEventListener('click', () => {
        buttons.forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        move(btn);
        if (targetSel) filterCards(targetSel, btn.dataset.value, document.getElementById('global-search')?.value || '');
      });
    });

    window.addEventListener('resize', () => move(seg.querySelector('.segmented-btn.active')));
  });

  function filterCards(selector, statusVal, query) {
    const q = (query || '').trim().toLowerCase();
    document.querySelectorAll(selector).forEach((card) => {
      const cStatus = card.getAttribute('data-status') || '';
      const cHealth = card.getAttribute('data-health') || '';
      const cText   = (card.getAttribute('data-search') || '').toLowerCase();
      const okStatus = !statusVal || statusVal === 'all'
        || (statusVal === 'Needs Checkup' ? cHealth === 'Needs Checkup' : cStatus === statusVal);
      const okQuery = !q || cText.includes(q);
      card.style.display = (okStatus && okQuery) ? '' : 'none';
    });
  }

  const searchInput = document.getElementById('global-search');
  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      const activeSeg = document.querySelector('.segmented[data-filter-target] .segmented-btn.active');
      const val = activeSeg ? activeSeg.dataset.value : 'all';
      filterCards('[data-cattle-card]', val, e.target.value);
    });
  }

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      window.closeDrawer();
      closeMobileNav();
      if (profilePop) profilePop.classList.remove('open');
    }
  });
})();
