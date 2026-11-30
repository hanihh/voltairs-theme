/**
 * Ticks every [data-vt-countdown] on the page once a second. The value is the end
 * time in epoch seconds from the shop metafield vtx.sale_ends_at. When it reaches
 * zero the whole urgency box is removed. Nothing here sets or extends a deadline.
 */
const pad = (n) => String(n).padStart(2, '0');

function tick() {
  const now = Math.floor(Date.now() / 1000);
  for (const el of document.querySelectorAll('[data-vt-countdown]')) {
    const left = Number(el.dataset.vtCountdown) - now;
    if (left <= 0) {
      const box = el.closest('.vt-urgency, [data-vt-urgency]');
      el.closest('.vt-urgency__line')?.remove();
      if (box && (box.hasAttribute('data-vt-urgency') || !box.querySelector('.vt-urgency__line'))) box.remove();
      continue;
    }
    const d = Math.floor(left / 86400);
    const h = Math.floor((left % 86400) / 3600);
    const m = Math.floor((left % 3600) / 60);
    const s = left % 60;
    el.textContent = `${d > 0 ? `${d}d ` : ''}${pad(h)}:${pad(m)}:${pad(s)}`;
  }
}

tick();
setInterval(tick, 1000);
