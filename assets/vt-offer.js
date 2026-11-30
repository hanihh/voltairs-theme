import { CartAddEvent, CartUpdateEvent, ThemeEvents } from '@theme/events';

/**
 * vt-offer: quantity offer block and gift reconciler.
 *
 * Prices come from the real variant price. Percent-off and gifts only reach the
 * cart through Shopify automatic discounts (see docs/vt-offer-setup.md), so the
 * script checks that a gift really came out free and leaves it out when it did not.
 *
 * A tier with a bundle product (metaobject field bundle_product) adds only that
 * fixed bundle. The bundle holds the kits and the gifts as components, and its
 * variant price is the price the card shows and checkout charges. No discount needed.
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
  let idleLabel = ctaLabel?.textContent ?? '';
  // While the sale runs the button says the claim label. At the end time it goes back.
  const saleEnd = Number(root.dataset.saleEnd) || 0;
  const endSale = () => {
    cta.classList.remove('vt-btn--claim');
    idleLabel = root.dataset.labelAdd || idleLabel;
    if (ctaLabel && !cta.disabled && cta.getAttribute('aria-disabled') !== 'true') ctaLabel.textContent = idleLabel;
  };
  if (saleEnd) {
    const ms = saleEnd * 1000 - Date.now();
    if (ms <= 0) endSale();
    else setTimeout(endSale, Math.min(ms, 2 ** 31 - 1));
  }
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
    const full = variant.price * q;
    // A bundle tier charges the bundle variant's own price, so the card shows exactly that.
    const bundlePrice = Number(i.dataset.bundlePrice);
    if (i.dataset.bundleVariant && bundlePrice > 0) return { total: bundlePrice, off: Math.max(0, full - bundlePrice) };
    // Shopify rounds a percentage discount down to the cent, so the card does too.
    const off = Math.floor((variant.price * Number(i.dataset.discountPercent) * Number(i.dataset.discountedUnits)) / 100);
    return { total: full - off, off };
  };

  // Real stock only. A bundle tier counts sets, so it uses the bundle's own stock.
  // Other tiers count how many of that tier the kit stock still covers.
  const updateLow = () => {
    const low = /** @type {HTMLElement | null} */ (root.querySelector('[data-vt-low]'));
    const pick = selected();
    if (!low || !pick) return;
    const max = Number(low.dataset.max) || 0;
    let left = null;
    if (pick.dataset.bundleVariant) {
      left = pick.dataset.bundleStock !== undefined ? Number(pick.dataset.bundleStock) : null;
    } else if (variant.stock !== null) {
      left = Math.floor(variant.stock / (Number(pick.dataset.quantity) || 1));
    }
    const show = left !== null && left > 0 && left <= max;
    low.hidden = !show;
    if (show) low.textContent = (low.dataset.text || '').replace('[n]', String(left));
  };

  const render = () => {
    for (const tier of tiers) {
      const i = input(tier);
      const { total: t, off } = total(i);
      const q = Number(i.dataset.quantity) || 1;
      const price = tier.querySelector('[data-vt-price]');
      const save = tier.querySelector('[data-vt-save-amt]');
      const stock = /** @type {HTMLElement | null} */ (tier.querySelector('[data-vt-stock]'));
      if (price) price.textContent = money.format(t / 100);
      const orig = tier.querySelector('[data-vt-orig]');
      if (orig) orig.textContent = money.format((variant.price * q) / 100);
      const per = tier.querySelector('[data-vt-per]');
      const bags = Number(i.dataset.bags) || 0;
      // Whole cents, rounded down, the same way the Liquid render does.
      if (per && bags) per.textContent = money.format(Math.floor(t / bags) / 100);
      const unit = tier.querySelector('[data-vt-unit]');
      // Round to a whole cent the same way the Liquid render does.
      if (unit) unit.textContent = money.format(Math.round(t / q) / 100);
      if (save) save.textContent = money.format(off / 100);
      const short = variant.stock !== null && variant.stock < q;
      const bundleOut = Boolean(i.dataset.bundleVariant) && i.dataset.bundleAvailable === 'false';
      i.disabled = short || bundleOut || !variant.available;
      if (stock) stock.hidden = !(short || bundleOut);
      tier.classList.toggle('is-disabled', i.disabled);
    }
    updateLow();
    // Move off a disabled tier to the first one that still works.
    if (selected()?.disabled) {
      const ok = tiers.map(input).find((i) => !i.disabled);
      if (ok) ok.checked = true;
    }
    const none = !variant.available || tiers.map(input).every((i) => i.disabled);
    cta.disabled = none;
    if (ctaLabel) ctaLabel.textContent = none ? root.dataset.labelSoldout || idleLabel : idleLabel;
  };

  tiers.forEach((t) => input(t).addEventListener('change', () => { showError(''); updateLow(); }));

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
    const bundleId = Number(pick.dataset.bundleVariant) || 0;
    /** @type {{v: number, q: number}[]} */
    const gifts = !bundleId && pick.dataset.gifts ? JSON.parse(pick.dataset.gifts) : [];
    // A bundle tier adds one fixed bundle: the kits and gifts are its components.
    const items = bundleId
      ? [{ id: bundleId, quantity: 1, properties: {} }]
      : [{ id: variant.id, quantity, properties: {} }];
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
      let renderedSections = data.sections;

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

      // The add response rendered the cart before a gift was taken out. Render it again
      // from the server cart, so the drawer never shows a line or total checkout drops.
      if (giftFailed && sections) {
        const fresh = await post(js(Theme.routes.cart_update_url), {
          updates: {},
          sections,
          sections_url: window.location.pathname,
        });
        renderedSections = fresh.sections;
      }

      if (ctaLabel) ctaLabel.textContent = root.dataset.labelDone || idleLabel;
      root.dispatchEvent(
        new CartAddEvent({}, root.id, {
          source: SOURCE_ID,
          productId,
          variantId: String(bundleId || variant.id),
          itemCount: bundleId ? 1 : quantity,
          sections: renderedSections,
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
