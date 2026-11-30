import { CartAddEvent, CartUpdateEvent, ThemeEvents } from '@theme/events';

/**
 * vt-offer: quantity offer block and gift reconciler.
 *
 * Prices come from the real variant price. Percent-off and gifts only reach the
 * cart through Shopify automatic discounts (see docs/vt-offer-setup.md), so the
 * script checks that a gift really came out free and leaves it out when it did not.
 *
 * Gift rule travels on the gift cart lines, so no per-product config is needed:
 *   gift line:  _vt_gift = 'true', _vt_gift_for (product id), _vt_gift_min
 * Underscore properties stay out of the cart display but exist in cart.js.
 */

const SOURCE_ID = 'vt-offer';
const GIFT = '_vt_gift';
const GIFT_FOR = '_vt_gift_for';
const GIFT_MIN = '_vt_gift_min';

/** @param {string} route */
const js = (route) => (route.endsWith('.js') ? route : `${route}.js`);

/**
 * @param {string} route
 * @param {object} body
 */
async function post(route, body) {
  const response = await fetch(route, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(body),
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok || data.status) throw new Error(data.description || data.message || `${route} ${response.status}`);
  return data;
}

const getCart = async () => (await fetch(js(Theme.routes.cart_url))).json();

/** @returns {string[]} */
function cartSectionIds() {
  return [...document.querySelectorAll('cart-items-component[data-section-id]')].flatMap((el) =>
    el instanceof HTMLElement && el.dataset.sectionId ? [el.dataset.sectionId] : []
  );
}

/**
 * Announces a cart change without popping the drawer open.
 * @param {{item_count: number}} cart
 * @param {Record<string, string>} [sections]
 */
function announce(cart, sections) {
  const drawers = [...document.querySelectorAll('cart-drawer-component[auto-open]')];
  const saved = drawers.map((el) => /** @type {[Element, string | null]} */ ([el, el.getAttribute('auto-open')]));
  for (const [el] of saved) el.removeAttribute('auto-open');
  try {
    document.dispatchEvent(new CartUpdateEvent(cart, SOURCE_ID, { itemCount: cart.item_count, sections }));
  } finally {
    for (const [el, value] of saved) el.setAttribute('auto-open', value ?? '');
  }
}

/**
 * Re-renders cart sections, then announces.
 * @param {any} cart
 */
async function refresh(cart) {
  const ids = cartSectionIds();
  if (ids.length) {
    cart = await post(js(Theme.routes.cart_update_url), {
      updates: {},
      sections: ids.join(','),
      sections_url: window.location.pathname,
    });
  }
  announce(cart, cart.sections);
}

/* ------------------------------------------------------------------ */
/* Cart reconciler: takes a gift back out when the kit quantity drops below its tier */
/* ------------------------------------------------------------------ */

let running = false;

async function reconcile() {
  if (running) return;
  running = true;
  try {
    let cart = await getCart();
    let changed = false;
    const items = cart.items ?? [];
    const qty = (/** @type {number} */ productId) =>
      items.filter((i) => i.product_id === productId).reduce((n, i) => n + i.quantity, 0);

    // A gift goes back out when the kit quantity falls below the tier that earned it.
    for (const line of items.filter((i) => i.properties?.[GIFT] === 'true')) {
      if (qty(Number(line.properties[GIFT_FOR])) < Number(line.properties[GIFT_MIN])) {
        cart = await post(js(Theme.routes.cart_change_url), { id: line.key, quantity: 0 });
        changed = true;
      }
    }

    if (changed) await refresh(cart);
  } catch (_) {
    // The cart works without this. Never block checkout over it.
  } finally {
    running = false;
  }
}

if (!window.__vtOfferReconciler) {
  window.__vtOfferReconciler = true;
  document.addEventListener(ThemeEvents.cartUpdate, (event) => {
    if (/** @type {CustomEvent} */ (event).detail?.sourceId === SOURCE_ID) return;
    reconcile();
  });
  reconcile();
}

/* ------------------------------------------------------------------ */
/* Offer block                                                          */
/* ------------------------------------------------------------------ */

/** @param {HTMLElement} root */
function initOffer(root) {
  if (root.dataset.vtReady) return;
  root.dataset.vtReady = 'true';

  const variants = JSON.parse(root.querySelector('[data-vt-variants]')?.textContent || '[]');
  const tiers = [...root.querySelectorAll('[data-vt-tier]')];
  const cta = /** @type {HTMLButtonElement} */ (root.querySelector('[data-vt-cta]'));
  const ctaLabel = root.querySelector('[data-vt-cta-label]');
  const errorEl = /** @type {HTMLElement} */ (root.querySelector('[data-vt-error]'));
  const productId = root.dataset.productId;
  const idleLabel = ctaLabel?.textContent ?? '';
  const money = new Intl.NumberFormat(document.documentElement.lang || undefined, {
    style: 'currency',
    currency: root.dataset.currency || 'USD',
  });

  let variant = variants.find((/** @type {any} */ v) => v.id === Number(new URLSearchParams(location.search).get('variant'))) ?? variants[0];

  const showError = (/** @type {string} */ text) => {
    errorEl.textContent = text;
    errorEl.hidden = !text;
  };

  const input = (/** @type {Element} */ tier) => /** @type {HTMLInputElement} */ (tier.querySelector('input'));
  const selected = () => tiers.map(input).find((i) => i.checked);

  /** Total in cents for a tier at the current variant price. */
  const total = (/** @type {HTMLInputElement} */ i) => {
    const q = Number(i.dataset.quantity);
    // Shopify rounds a percentage discount down to the cent, so the card does too.
    const off = Math.floor((variant.price * Number(i.dataset.discountPercent) * Number(i.dataset.discountedUnits)) / 100);
    return { total: variant.price * q - off, off };
  };

  const render = () => {
    for (const tier of tiers) {
      const i = input(tier);
      const { total: t, off } = total(i);
      const price = tier.querySelector('[data-vt-price]');
      const save = tier.querySelector('[data-vt-save-amt]');
      const stock = /** @type {HTMLElement | null} */ (tier.querySelector('[data-vt-stock]'));
      if (price) price.textContent = money.format(t / 100);
      const orig = tier.querySelector('[data-vt-orig]');
      if (orig) orig.textContent = money.format((variant.price * Number(i.dataset.quantity)) / 100);
      const unit = tier.querySelector('[data-vt-unit]');
      if (unit) unit.textContent = money.format(t / Number(i.dataset.quantity) / 100);
      if (save) save.textContent = money.format(off / 100);
      const short = variant.stock !== null && variant.stock < Number(i.dataset.quantity);
      i.disabled = short || !variant.available;
      if (stock) stock.hidden = !short;
      tier.classList.toggle('is-disabled', i.disabled);
    }
    // Move off a disabled tier to the first one that still works.
    if (selected()?.disabled) {
      const ok = tiers.map(input).find((i) => !i.disabled);
      if (ok) ok.checked = true;
    }
    const none = !variant.available || tiers.map(input).every((i) => i.disabled);
    cta.disabled = none;
    if (ctaLabel) ctaLabel.textContent = none ? root.dataset.labelSoldout || idleLabel : idleLabel;
  };

  tiers.forEach((t) => input(t).addEventListener('change', () => showError('')));

  document.addEventListener(ThemeEvents.variantUpdate, (event) => {
    const id = Number(/** @type {CustomEvent} */ (event).detail?.resource?.id);
    const next = variants.find((/** @type {any} */ v) => v.id === id);
    if (next) {
      variant = next;
      render();
    }
  });

  cta.addEventListener('click', async () => {
    const pick = selected();
    if (!pick || cta.getAttribute('aria-disabled') === 'true') return;
    showError('');
    cta.setAttribute('aria-disabled', 'true');
    if (ctaLabel) ctaLabel.textContent = root.dataset.labelBusy || idleLabel;

    const quantity = Number(pick.dataset.quantity) || 1;
    /** @type {{v: number, q: number}[]} */
    const gifts = pick.dataset.gifts ? JSON.parse(pick.dataset.gifts) : [];
    const items = [{ id: variant.id, quantity, properties: {} }];
    for (const gift of gifts) {
      items.push({
        id: gift.v,
        quantity: gift.q,
        properties: { [GIFT]: 'true', [GIFT_FOR]: String(productId), [GIFT_MIN]: String(quantity) },
      });
    }

    try {
      const sections = cartSectionIds().join(',');
      const data = await post(Theme.routes.cart_add_url, sections ? { items, sections } : { items });

      // Every gift line has to come out at 0.00, or the discount is missing or not combining.
      let giftFailed = false;
      if (gifts.length) {
        const cart = await getCart();
        const ids = new Set(gifts.map((g) => g.v));
        for (const l of cart.items.filter((i) => ids.has(i.variant_id) && i.properties?.[GIFT] === 'true')) {
          if (l.final_line_price !== 0) {
            giftFailed = true;
            await post(js(Theme.routes.cart_change_url), { id: l.key, quantity: 0 });
          }
        }
      }

      if (ctaLabel) ctaLabel.textContent = root.dataset.labelDone || idleLabel;
      root.dispatchEvent(
        new CartAddEvent({}, root.id, {
          source: SOURCE_ID,
          productId,
          variantId: String(variant.id),
          itemCount: quantity,
          sections: data.sections,
        })
      );
      if (giftFailed) showError(root.dataset.errorGift || '');
      setTimeout(() => {
        if (ctaLabel) ctaLabel.textContent = idleLabel;
      }, 2200);
    } catch (error) {
      console.error(error);
      showError(root.dataset.errorGeneric || '');
      if (ctaLabel) ctaLabel.textContent = idleLabel;
    } finally {
      cta.removeAttribute('aria-disabled');
    }
  });

  render();
}

document.querySelectorAll('[data-vt-offer]').forEach((el) => el instanceof HTMLElement && initOffer(el));
