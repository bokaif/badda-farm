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
    toastTimer = setTimeout(() => toast.classList.remove('show'), 2800);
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

  document.addEventListener('click', (e) => {
    const openBtn = e.target.closest('[data-drawer-open]');
    if (openBtn) {
      e.preventDefault();
      window.openDrawer(openBtn.getAttribute('data-drawer-open'));
      return;
    }

    const histBtn = e.target.closest('[data-open-history]');
    if (histBtn) {
      e.preventDefault();
      const c = JSON.parse(histBtn.getAttribute('data-open-history'));
      document.getElementById('hist-title').textContent = `${c.breed} · ${c.tag_number}`;
      document.getElementById('hist-sub').textContent = `${c.shed_name} · ${c.seller_name ? 'Purchased from ' + c.seller_name : 'Farm-born'}`;
      document.getElementById('hist-meta').innerHTML = `
        <div class="p-3 rounded-[12px] bg-[#F5F5F7]"><div class="text-[11px] text-[#86868B]">Age</div><div class="font-bold text-[#1D1D1F] tabular mt-0.5">${c.age_label}</div></div>
        <div class="p-3 rounded-[12px] bg-[#F5F5F7]"><div class="text-[11px] text-[#86868B]">Weight</div><div class="font-bold text-[#1D1D1F] tabular mt-0.5">${c.initial_weight} to ${c.live_weight} kg</div></div>
        <div class="p-3 rounded-[12px] bg-[#F5F5F7]"><div class="text-[11px] text-[#86868B]">Estimated Price</div><div class="font-bold text-[#0071E3] tabular mt-0.5">৳${Math.round(c.estimated_price).toLocaleString('en-IN')}</div></div>
        <div class="p-3 rounded-[12px] bg-[#F5F5F7]"><div class="text-[11px] text-[#86868B]">Status</div><div class="font-bold text-[#1D1D1F] mt-0.5">${c.availability_status} · ${c.health_status}</div></div>
      `;
      const weights = c.weights || [];
      document.getElementById('hist-weights').innerHTML = weights.length
        ? weights.map((w, i) => `<div class="p-3 rounded-[12px] bg-[#F5F5F7] flex justify-between text-[12.5px]"><span><strong>${w.val} kg</strong>${i === 0 ? ' (Initial)' : i === weights.length - 1 ? ' (Latest)' : ''} · ${w.worker_name}</span><span class="text-[#86868B] tabular">${w.date}</span></div>`).join('')
        : '<div class="text-xs text-[#86868B]">No weight records.</div>';
      const health = c.health_logs || [];
      document.getElementById('hist-health').innerHTML = health.length
        ? health.map(h => `<div class="p-3 rounded-[12px] bg-[#F5F5F7] space-y-1 text-[12.5px]"><div class="flex justify-between font-semibold"><span>${h.type} · ${h.status}</span><span class="text-[#86868B] tabular">${h.date}</span></div><div class="text-[#6E6E73]">${h.desc}</div><div class="text-[11px] text-[#86868B] tabular">By ${h.worker_name} · Next checkup: ${h.next}</div></div>`).join('')
        : '<div class="text-xs text-[#86868B]">No health records.</div>';
      window.openDrawer('drawer-history');
      return;
    }

    const editBtn = e.target.closest('[data-open-edit]');
    if (editBtn) {
      e.preventDefault();
      const c = JSON.parse(editBtn.getAttribute('data-open-edit'));
      document.getElementById('edit-tag-hidden').value = c.tag_number;
      document.getElementById('edit-tag-display').value = c.tag_number;
      document.getElementById('delete-tag').value = c.tag_number;
      document.getElementById('edit-cattle-sub').textContent = `${c.tag_number} · ${c.seller_name ? 'Seller: ' + c.seller_name : 'Farm-born'}`;
      document.getElementById('edit-breed').value = c.breed;
      document.getElementById('edit-gender').value = c.gender;
      document.getElementById('edit-dob').value = c.date_of_birth;
      document.getElementById('edit-shed').value = String(c.shed_id);
      document.getElementById('edit-rate').value = String(c.rate_id);
      document.getElementById('edit-sprice').value = c.selling_price !== null ? c.selling_price : '';
      document.getElementById('edit-live-wt').textContent = `${c.live_weight} kg`;
      document.getElementById('edit-est-val').textContent = `৳${Math.round(c.estimated_price).toLocaleString('en-IN')}`;
      document.getElementById('edit-derived-status').textContent = `${c.health_status} / ${c.availability_status}`;
      window.openDrawer('drawer-edit-cattle');
      return;
    }

    if (e.target.closest('[data-drawer-close]')) {
      window.closeDrawer();
      return;
    }
  });

  // Require second click before deleting cattle
  const delBtn = document.getElementById('btn-delete-cattle');
  if (delBtn) {
    delBtn.addEventListener('click', () => {
      if (!deleteArmed) {
        deleteArmed = true;
        delBtn.textContent = 'Confirm Delete?';
      } else {
        document.getElementById('form-delete-cattle').submit();
      }
    });
  }

  // Live stock preview on daily feeding form
  const dlFeed = document.getElementById('dl-feed');
  const dlQty  = document.getElementById('dl-qty');
  function syncStockPreview() {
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
    const ok    = qty > 0 && rem >= 0;
    if (btn) {
      btn.disabled = !ok;
      btn.style.opacity = ok ? '1' : '0.45';
    }
    box.innerHTML = ok
      ? `<div class="flex justify-between text-[#6E6E73]"><span>Current ${name} stock</span><strong class="text-[#1D1D1F] tabular">${stock.toLocaleString('en-IN')} ${unit}</strong></div>
         <div class="flex justify-between text-[#15803D] font-semibold"><span>Remaining after deduction</span><span class="tabular">${rem.toFixed(1)} ${unit}</span></div>`
      : `<div class="text-[#B91C1C] font-semibold">${qty <= 0 ? 'Enter a positive quantity.' : `Not enough stock. Only ${stock.toLocaleString('en-IN')} ${unit} left.`}</div>`;
  }
  if (dlFeed && dlQty) {
    dlFeed.addEventListener('change', syncStockPreview);
    dlQty.addEventListener('input', syncStockPreview);
    syncStockPreview();
  }

  // Multi-cow selection counter on customer catalog
  const cbs = document.querySelectorAll('.js-reserve-cb');
  const countEl = document.getElementById('selected-count');
  const multiBtn = document.getElementById('btn-reserve-selected');
  function syncSelection() {
    const checked = document.querySelectorAll('.js-reserve-cb:checked').length;
    if (countEl) countEl.textContent = `${checked} selected`;
    if (multiBtn) {
      multiBtn.disabled = checked === 0;
      multiBtn.style.opacity = checked > 0 ? '1' : '0.45';
    }
  }
  if (cbs.length) {
    cbs.forEach(cb => cb.addEventListener('change', syncSelection));
    syncSelection();
  }
  document.querySelectorAll('.js-single-reserve').forEach(btn => {
    btn.addEventListener('click', () => {
      cbs.forEach(cb => { cb.checked = false; });
    });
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
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      window.closeDrawer();
      closeMobileNav();
    }
  });
})();
