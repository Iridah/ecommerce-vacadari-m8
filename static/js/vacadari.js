/* ─── Vacadari E-Commerce · Main JS ───────────────────────────────────────── */

document.addEventListener('DOMContentLoaded', () => {

  // ── Auto-dismiss alerts after 5 seconds ──────────────────────────────────
  document.querySelectorAll('.alert.fade.show').forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 5000);
  });

  // ── Confirm before submitting delete forms ────────────────────────────────
  document.querySelectorAll('form[data-confirm]').forEach(form => {
    form.addEventListener('submit', e => {
      const msg = form.dataset.confirm || '¿Estás seguro?';
      if (!confirm(msg)) e.preventDefault();
    });
  });

  // ── Quantity input: prevent manual values out of range ────────────────────
  document.querySelectorAll('input[type="number"][name="cantidad"]').forEach(input => {
    input.addEventListener('change', () => {
      const min = parseInt(input.min ?? 0);
      const max = parseInt(input.max ?? 9999);
      let val = parseInt(input.value);
      if (isNaN(val) || val < min) input.value = min;
      if (val > max)               input.value = max;
    });
  });

  // ── Cart quantity +/- buttons (generic, outside detalle_producto) ─────────
  document.querySelectorAll('[data-qty-btn]').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = document.getElementById(btn.dataset.qtyBtn);
      if (!target) return;
      let val = parseInt(target.value) || 1;
      const max = parseInt(target.max) || 999;
      const action = btn.dataset.action;
      if (action === 'inc' && val < max) target.value = val + 1;
      if (action === 'dec' && val > 1)   target.value = val - 1;
    });
  });

  // ── Highlight active nav link based on current path ───────────────────────
  const currentPath = window.location.pathname;
  document.querySelectorAll('.navbar .nav-link').forEach(link => {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });

  // ── Tooltip initialization (Bootstrap) ───────────────────────────────────
  document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
    bootstrap.Tooltip.getOrCreateInstance(el);
  });

});
