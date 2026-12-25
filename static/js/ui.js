(() => {
  let activeModal = null;
  let toastTimer = null;
  let deleteArmed = false;
  let deleteWorkerArmed = false;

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

  window.openModal = (modalId) => {
    const modal = document.getElementById(modalId);
    if (!modal) return;
    if (activeModal) activeModal.classList.remove('open');
    activeModal = modal;
    modal.classList.add('open');
    document.body.style.overflow = 'hidden';
  };

  window.closeModal = () => {
    if (activeModal) activeModal.classList.remove('open');
    activeModal = null;
    document.body.style.overflow = '';
    deleteArmed = false;
    deleteWorkerArmed = false;
    const delBtn = document.getElementById('btn-delete-cattle');
    if (delBtn) delBtn.textContent = 'Delete';
    const delWorkerBtn = document.getElementById('btn-delete-worker');
    if (delWorkerBtn) delWorkerBtn.textContent = 'Delete';
  };

  function closeMobileNav() {
    if (sidebarEl) sidebarEl.classList.remove('open');
    if (mobileBackdrop) mobileBackdrop.classList.remove('open');
  }

  document.addEventListener('click', (e) => {
    const openBtn = e.target.closest('[data-modal-open]');
    if (openBtn) {
      e.preventDefault();
      window.openModal(openBtn.getAttribute('data-modal-open'));
      return;
    }

    const histBtn = e.target.closest('[data-open-history]');
    if (histBtn) {
      e.preventDefault();
      const c = JSON.parse(histBtn.getAttribute('data-open-history'));
      document.getElementById('hist-title').textContent = `${c.breed} (${c.tag_number})`;
      document.getElementById('hist-sub').textContent = `${c.shed_name} · ${c.seller_name ? 'Purchased from ' + c.seller_name : 'Farm-born'}`;
      document.getElementById('hist-meta').innerHTML = `
        <div class="p-2.5 rounded-[10px] bg-[#F5F5F7]"><div class="text-[10.5px] text-[#86868B]">Age</div><div class="font-semibold text-[#1D1D1F] tabular mt-0.5">${c.age_label}</div></div>
        <div class="p-2.5 rounded-[10px] bg-[#F5F5F7]"><div class="text-[10.5px] text-[#86868B]">Weight</div><div class="font-semibold text-[#1D1D1F] tabular mt-0.5">${c.initial_weight} to ${c.live_weight} kg</div></div>
        <div class="p-2.5 rounded-[10px] bg-[#F5F5F7]"><div class="text-[10.5px] text-[#86868B]">Est. Price</div><div class="font-semibold text-[#0071E3] tabular mt-0.5">৳${Math.round(c.estimated_price).toLocaleString('en-IN')}</div></div>
        <div class="p-2.5 rounded-[10px] bg-[#F5F5F7]"><div class="text-[10.5px] text-[#86868B]">Status</div><div class="font-semibold text-[#1D1D1F] mt-0.5">${c.availability_status} · ${c.health_status}</div></div>
      `;
      const weights = c.weights || [];
      document.getElementById('hist-weights').innerHTML = weights.length
        ? weights.map((w, i) => `<div class="py-2 px-3 rounded-[9px] bg-[#F5F5F7] flex justify-between text-[12px]"><span><strong>${w.val} kg</strong>${i === 0 ? ' (Initial)' : i === weights.length - 1 ? ' (Latest)' : ''} · ${w.worker_name}</span><span class="text-[#86868B] tabular">${w.date}</span></div>`).join('')
        : '<div class="text-xs text-[#86868B]">No weight records.</div>';
      const health = c.health_logs || [];
      document.getElementById('hist-health').innerHTML = health.length
        ? health.map(h => `<div class="py-2 px-3 rounded-[9px] bg-[#F5F5F7] space-y-0.5 text-[12px]"><div class="flex justify-between font-semibold"><span>${h.type} · ${h.status}</span><span class="text-[#86868B] tabular">${h.date}</span></div><div class="text-[#6E6E73]">${h.desc}</div><div class="text-[11px] text-[#86868B] tabular">${h.worker_name} · Next: ${h.next}</div></div>`).join('')
        : '<div class="text-xs text-[#86868B]">No health records.</div>';
      window.openModal('modal-history');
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
      window.openModal('modal-edit-cattle');
      return;
    }

    const editWorkerBtn = e.target.closest('[data-open-edit-worker]');
    if (editWorkerBtn) {
      e.preventDefault();
      const w = JSON.parse(editWorkerBtn.getAttribute('data-open-edit-worker'));
      document.getElementById('ew-id').value = w.user_id;
      document.getElementById('dw-id').value = w.user_id;
      document.getElementById('ew-sub').textContent = w.email;
      document.getElementById('ew-name').value = w.name;
      document.getElementById('ew-phone').value = w.phone || '';
      document.getElementById('ew-hire').value = w.hire_date || '';
      document.getElementById('ew-salary').value = w.salary || 0;
      document.querySelectorAll('[data-ew-shed]').forEach(cb => {
        cb.checked = (w.shed_ids || []).includes(Number(cb.value));
      });
      window.openModal('modal-edit-worker');
      return;
    }

    const pickHealthBtn = e.target.closest('[data-pick-health-tag]');
    if (pickHealthBtn) {
      e.preventDefault();
      const sel = document.getElementById('health-tag-select');
      if (sel) {
        sel.value = pickHealthBtn.getAttribute('data-pick-health-tag');
        sel.focus();
      }
      return;
    }

    if (e.target.closest('[data-modal-close]')) {
      window.closeModal();
      return;
    }

    if (e.target.classList.contains('modal-overlay')) {
      window.closeModal();
      return;
    }
  });

  // Confirm delete on second click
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

  const delWorkerBtn = document.getElementById('btn-delete-worker');
  if (delWorkerBtn) {
    delWorkerBtn.addEventListener('click', () => {
      if (!deleteWorkerArmed) {
        deleteWorkerArmed = true;
        delWorkerBtn.textContent = 'Confirm Delete?';
      } else {
        document.getElementById('form-delete-worker').submit();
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
    const qty   = parseFloat(dlQty.value) || 0;
    const rem   = stock - qty;
    const ok    = qty > 0 && rem >= 0;
    if (btn) {
      btn.disabled = !ok;
      btn.style.opacity = ok ? '1' : '0.4';
    }
    box.innerHTML = ok
      ? `<div class="flex justify-between text-[#6E6E73]"><span>Available</span><span class="tabular font-medium text-[#1D1D1F]">${stock.toLocaleString('en-IN')} ${unit}</span></div>
         <div class="flex justify-between text-[#1B7F3A] font-medium"><span>After deduction</span><span class="tabular">${rem.toFixed(1)} ${unit}</span></div>`
      : `<div class="text-[#C62828] font-medium">${qty <= 0 ? 'Enter a positive quantity.' : `Only ${stock.toLocaleString('en-IN')} ${unit} available.`}</div>`;
  }
  if (dlFeed && dlQty) {
    dlFeed.addEventListener('change', syncStockPreview);
    dlQty.addEventListener('input', syncStockPreview);
    syncStockPreview();
  }

  // Customer catalog floating multi-select bar
  const cbs = document.querySelectorAll('.js-reserve-cb');
  const countEl = document.getElementById('selected-count');
  const floatingBar = document.getElementById('floating-reserve-bar');
  function syncSelection() {
    const checked = document.querySelectorAll('.js-reserve-cb:checked').length;
    if (countEl) countEl.textContent = `${checked} ${checked === 1 ? 'cow' : 'cows'} selected`;
    if (floatingBar) floatingBar.classList.toggle('show', checked > 0);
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
      window.closeModal();
      closeMobileNav();
    }
  });
})();
