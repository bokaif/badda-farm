(() => {
  let activeDrawer = null;
  let toastTimer = null;
  let deleteArmed = false;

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
    if (activeDrawer) activeDrawer.classList.remove('open');
    activeDrawer = panel;
    drawerBackdrop.classList.add('open');
    panel.classList.add('open');
  };

  window.closeDrawer = () => {
    if (activeDrawer) activeDrawer.classList.remove('open');
    if (drawerBackdrop) drawerBackdrop.classList.remove('open');
    activeDrawer = null;
    deleteArmed = false;
    const delBtn = document.getElementById('btn-delete-cattle');
    if (delBtn) delBtn.textContent = 'Delete';
  };

  function closeMobileNav() {
    if (sidebarEl) sidebarEl.classList.remove('open');
    if (mobileBackdrop) mobileBackdrop.classList.remove('open');
  }

  function buildSparkline(weights) {
    if (!weights || !weights.length) return '<div class="text-xs text-[#86868B] p-3">No weight readings yet.</div>';
    const W = 380, H = 96, padX = 18, padY = 16;
    const vals = weights.map(w => Number(w.val));
    const minV = Math.min(...vals) - 4, maxV = Math.max(...vals) + 4;
    const span = Math.max(1, maxV - minV);
    const pts = weights.map((w, i) => ({
      x: weights.length === 1 ? W / 2 : padX + (i / (weights.length - 1)) * (W - padX * 2),
      y: H - padY - ((Number(w.val) - minV) / span) * (H - padY * 2),
      val: w.val
    }));
    const pathD = pts.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x.toFixed(1)} ${p.y.toFixed(1)}`).join(' ');
    const areaD = `${pathD} L ${pts[pts.length - 1].x.toFixed(1)} ${H - 4} L ${pts[0].x.toFixed(1)} ${H - 4} Z`;
    return `
      <svg viewBox="0 0 ${W} ${H}" class="w-full h-24 overflow-visible">
        <defs><linearGradient id="wtGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#0071E3" stop-opacity="0.22"/><stop offset="100%" stop-color="#0071E3" stop-opacity="0"/></linearGradient></defs>
        <path d="${areaD}" fill="url(#wtGrad)"/>
        <path d="${pathD}" fill="none" stroke="#0071E3" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>
        ${pts.map(p => `<circle cx="${p.x.toFixed(1)}" cy="${p.y.toFixed(1)}" r="4" fill="#fff" stroke="#0071E3" stroke-width="2.2"/><text x="${p.x.toFixed(1)}" y="${(p.y - 9).toFixed(1)}" text-anchor="middle" font-size="10.5" font-weight="600" fill="#1D1D1F">${p.val} kg</text>`).join('')}
      </svg>`;
  }

  function openReserveModal(c) {
    document.getElementById('res-cattle-id').value = c.cattle_id;
    document.getElementById('res-total-price').textContent = '৳' + Math.round(c.selling_price).toLocaleString('en-IN');
    document.getElementById('res-summary').innerHTML = `
      <div class="text-[15px] font-bold text-[#1D1D1F]">${c.breed} <span class="pill pill-neutral tabular ml-1">${c.tag_number}</span></div>
      <div class="text-[12.5px] text-[#6E6E73] tabular">${Math.round(c.live_weight)} kg · ${c.age_label} ${c.gender} · ${c.health_status}</div>
    `;
    window.openDrawer('drawer-reserve');
  }

  document.addEventListener('click', (e) => {
    const openBtn = e.target.closest('[data-drawer-open]');
    if (openBtn) { e.preventDefault(); window.openDrawer(openBtn.getAttribute('data-drawer-open')); return; }

    const hlBtn = e.target.closest('[data-open-health]');
    if (hlBtn) {
      e.preventDefault();
      const sel = document.getElementById('hl-cattle');
      if (sel) sel.value = hlBtn.getAttribute('data-open-health');
      window.openDrawer('drawer-add-health');
      return;
    }

    const resBtn = e.target.closest('[data-open-reserve]');
    if (resBtn) {
      e.preventDefault();
      openReserveModal(JSON.parse(resBtn.getAttribute('data-open-reserve')));
      return;
    }

    const detBtn = e.target.closest('[data-open-customer-detail]');
    if (detBtn) {
      e.preventDefault();
      const c = JSON.parse(detBtn.getAttribute('data-open-customer-detail'));
      document.getElementById('det-title').textContent = `${c.breed} · ${c.tag_number}`;
      document.getElementById('det-sub').textContent = `${c.age_label} ${c.gender} · ${Math.round(c.live_weight)} kg`;
      document.getElementById('det-reserve-btn').onclick = () => openReserveModal(c);
      const logs = c.health_logs || [];
      document.getElementById('det-body').innerHTML = `
        <div class="grid grid-cols-2 gap-3 text-[13px]">
          <div class="p-3.5 rounded-[14px] bg-[#F5F5F7]"><div class="text-[11px] text-[#86868B]">Live Weight</div><div class="font-bold text-[#1D1D1F] tabular mt-0.5">${Math.round(c.live_weight)} kg</div></div>
          <div class="p-3.5 rounded-[14px] bg-[#F5F5F7]"><div class="text-[11px] text-[#86868B]">Selling Price</div><div class="font-bold text-[#0071E3] tabular mt-0.5">৳${Math.round(c.selling_price).toLocaleString('en-IN')}</div></div>
          <div class="p-3.5 rounded-[14px] bg-[#F5F5F7]"><div class="text-[11px] text-[#86868B]">Age &amp; Gender</div><div class="font-semibold text-[#1D1D1F] mt-0.5">${c.age_label} · ${c.gender}</div></div>
          <div class="p-3.5 rounded-[14px] bg-[#F5F5F7]"><div class="text-[11px] text-[#86868B]">Health</div><div class="font-semibold text-[#15803D] mt-0.5">${c.health_status}</div></div>
        </div>
        <div class="space-y-2">
          <div class="text-[13px] font-semibold text-[#1D1D1F]">Recent Veterinary Records</div>
          ${logs.length ? logs.map(h => `<div class="p-3.5 rounded-[14px] bg-[#F5F5F7] space-y-1"><div class="flex justify-between text-[12px] font-semibold"><span>${h.type}</span><span class="text-[#86868B] tabular">${h.date}</span></div><div class="text-[12.5px] text-[#6E6E73]">${h.desc}</div></div>`).join('') : '<div class="text-xs text-[#86868B]">Routine vaccination cleared.</div>'}
        </div>`;
      window.openDrawer('drawer-cattle-details');
      return;
    }

    const editBtn = e.target.closest('[data-open-edit]');
    if (editBtn) {
      e.preventDefault();
      const c = JSON.parse(editBtn.getAttribute('data-open-edit'));
      document.getElementById('edit-id').value = c.cattle_id;
      document.getElementById('delete-cattle-id').value = c.cattle_id;
      document.getElementById('edit-cattle-sub').textContent = `${c.tag_number} · Seller: ${c.seller_name}`;
      document.getElementById('edit-tag').value = c.tag_number;
      document.getElementById('edit-breed').value = c.breed;
      document.getElementById('edit-shed').value = String(c.shed_id);
      document.getElementById('edit-avail').value = c.availability_status;
      document.getElementById('edit-health').value = c.health_status;
      document.getElementById('edit-sprice').value = Math.round(c.selling_price);
      document.getElementById('edit-est-val').textContent = '৳' + Math.round(c.estimated_price).toLocaleString('en-IN');
      window.openDrawer('drawer-edit-cattle');
      return;
    }

    const whBtn = e.target.closest('[data-open-wh]');
    if (whBtn) {
      e.preventDefault();
      const c = JSON.parse(whBtn.getAttribute('data-open-wh'));
      document.getElementById('wh-title').textContent = `${c.breed} · ${c.tag_number}`;
      document.getElementById('wh-sub').textContent = `${c.shed_name} · Live weight ${c.live_weight} kg`;
      document.getElementById('wh-cattle-id').value = c.cattle_id;
      document.getElementById('wh-weight-in').value = Math.round(c.live_weight) + 4;
      document.getElementById('wh-sparkline').innerHTML = buildSparkline(c.weights);
      const logs = c.health_logs || [];
      document.getElementById('wh-health-list').innerHTML = logs.length
        ? logs.map(h => `<div class="p-3.5 rounded-[14px] bg-[#F5F5F7] space-y-1"><div class="flex items-center justify-between"><span class="text-[12.5px] font-semibold text-[#1D1D1F]">#${h.no} · ${h.type}</span><span class="text-[11.5px] text-[#86868B] tabular">${h.date}</span></div><div class="text-[12.5px] text-[#6E6E73]">${h.desc}</div><div class="text-[11px] text-[#86868B] tabular">Next checkup: ${h.next}</div></div>`).join('')
        : '<div class="text-xs text-[#86868B]">No health logs recorded.</div>';
      window.openDrawer('drawer-weight-health');
      return;
    }

    const restockBtn = e.target.closest('[data-open-restock]');
    if (restockBtn) {
      e.preventDefault();
      const f = JSON.parse(restockBtn.getAttribute('data-open-restock'));
      document.getElementById('restock-feed-id').value = f.feed_id;
      document.getElementById('restock-title').textContent = `Restock ${f.feed_name}`;
      document.getElementById('restock-current-qty').textContent = `${Math.round(f.stock_qty).toLocaleString('en-IN')} ${f.unit}`;
      window.openDrawer('drawer-restock-feed');
      return;
    }

    const assignBtn = e.target.closest('[data-open-assign-sheds]');
    if (assignBtn) {
      e.preventDefault();
      const w = JSON.parse(assignBtn.getAttribute('data-open-assign-sheds'));
      document.getElementById('assign-worker-id').value = w.user_id;
      document.getElementById('assign-worker-title').textContent = `Assign Sheds · ${w.name}`;
      document.querySelectorAll('[data-assign-shed-cb]').forEach(cb => {
        cb.checked = (w.shed_ids || []).includes(Number(cb.value));
      });
      window.openDrawer('drawer-assign-sheds');
      return;
    }

    const custBtn = e.target.closest('[data-open-customer]');
    if (custBtn) {
      e.preventDefault();
      const c = JSON.parse(custBtn.getAttribute('data-open-customer'));
      document.getElementById('mc-id').value = c.user_id;
      document.getElementById('mc-title').textContent = c.name;
      document.getElementById('mc-sub').textContent = c.email;
      document.getElementById('mc-name').value = c.name;
      document.getElementById('mc-phone').value = c.phone;
      document.getElementById('mc-status').value = c.status;
      window.openDrawer('drawer-manage-customer');
      return;
    }

    if (e.target.closest('[data-drawer-close]')) { window.closeDrawer(); return; }

    const toastBtn = e.target.closest('[data-toast]');
    if (toastBtn) { e.preventDefault(); window.showToast(toastBtn.getAttribute('data-toast')); }
  });

  const dlFeed = document.getElementById('dl-feed');
  const dlQty  = document.getElementById('dl-qty');
  const dlCat  = document.getElementById('dl-cattle');
  function syncDailyStockPreview() {
    const box = document.getElementById('dl-stock-preview');
    const btn = document.getElementById('dl-submit-btn');
    if (!dlFeed || !dlQty || !box) return;
    const opt = dlFeed.options[dlFeed.selectedIndex];
    if (!opt) return;
    const stock = parseFloat(opt.dataset.stock) || 0;
    const unit  = opt.dataset.unit || 'kg';
    const name  = opt.dataset.name || 'Feed';
    const qty   = parseFloat(dlQty.value) || 0;
    const rem   = stock - qty;
    const ok    = rem >= 0;
    if (btn) { btn.disabled = !ok; btn.style.opacity = ok ? '1' : '0.45'; }
    box.innerHTML = ok
      ? `<div class="flex justify-between text-[#6E6E73]"><span>Current ${name} stock</span><strong class="text-[#1D1D1F] tabular">${stock.toLocaleString('en-IN')} ${unit}</strong></div>
         <div class="flex justify-between text-[#15803D] font-semibold"><span>Remaining stock after deduction</span><span class="tabular">${rem.toLocaleString('en-IN')} ${unit}</span></div>`
      : `<div class="text-[#B91C1C] font-semibold">Insufficient stock — only ${stock.toLocaleString('en-IN')} ${unit} available.</div>`;
  }
  if (dlFeed && dlQty) {
    dlFeed.addEventListener('change', syncDailyStockPreview);
    dlQty.addEventListener('input', syncDailyStockPreview);
    syncDailyStockPreview();
  }
  if (dlCat) {
    dlCat.addEventListener('change', () => {
      const opt = dlCat.options[dlCat.selectedIndex];
      const wtIn = document.getElementById('dl-weight');
      if (opt && wtIn && opt.dataset.weight) wtIn.value = Number(opt.dataset.weight) + 2;
    });
  }

  const delBtn = document.getElementById('btn-delete-cattle');
  if (delBtn) {
    delBtn.addEventListener('click', () => {
      if (!deleteArmed) { deleteArmed = true; delBtn.textContent = 'Confirm Delete?'; }
      else { document.getElementById('form-delete-cattle').submit(); }
    });
  }

  if (drawerBackdrop) drawerBackdrop.addEventListener('click', window.closeDrawer);
  if (mobileBackdrop) mobileBackdrop.addEventListener('click', closeMobileNav);

  const mobileBtn = document.getElementById('btn-mobile-menu');
  if (mobileBtn) {
    mobileBtn.addEventListener('click', () => { sidebarEl.classList.add('open'); mobileBackdrop.classList.add('open'); });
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

  function filterItems(selector, statusVal, query) {
    const q = (query || '').trim().toLowerCase();
    document.querySelectorAll(selector).forEach((el) => {
      const cStatus = el.getAttribute('data-status') || '';
      const cHealth = el.getAttribute('data-health') || '';
      const cText   = (el.getAttribute('data-search') || '').toLowerCase();
      const okStatus = !statusVal || statusVal === 'all'
        || (statusVal === 'Needs Checkup' ? cHealth === 'Needs Checkup' : cStatus === statusVal);
      const okQuery = !q || cText.includes(q);
      el.style.display = (okStatus && okQuery) ? '' : 'none';
    });
  }

  document.querySelectorAll('.segmented').forEach((seg) => {
    const indicator = seg.querySelector('.segmented-indicator');
    const buttons   = seg.querySelectorAll('.segmented-btn');
    const targetSel = seg.getAttribute('data-filter-target');
    const move = (btn) => {
      if (!indicator || !btn || btn.offsetWidth === 0) return;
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
        if (targetSel) filterItems(targetSel, btn.dataset.value, document.getElementById('global-search')?.value || '');
      });
    });
    window.addEventListener('resize', () => move(seg.querySelector('.segmented-btn.active')));
  });

  const searchInput = document.getElementById('global-search');
  if (searchInput) {
    searchInput.addEventListener('input', (e) => {
      const seg = document.querySelector('.segmented[data-filter-target]');
      const targetSel = seg ? seg.getAttribute('data-filter-target') : '[data-cattle-card]';
      const activeBtn = seg ? seg.querySelector('.segmented-btn.active') : null;
      filterItems(targetSel, activeBtn ? activeBtn.dataset.value : 'all', e.target.value);
    });
  }

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') { window.closeDrawer(); closeMobileNav(); if (profilePop) profilePop.classList.remove('open'); }
  });
})();
