import { CATALOG } from './catalog.js';
import { COUPONS } from './coupons.js';

export class PricingError extends Error {
  constructor(code, message) { super(message || code); this.code = code; this.name = 'PricingError'; }
}
const roundPct = (amount, pct) => Math.floor((amount * pct + 50) / 100);
const todayStr = () => new Date().toISOString().slice(0, 10);

export function priceCart(cart, options = {}) {
  const { coupons = [], today = todayStr() } = options;
  if (!['domestic', 'eu', 'intl'].includes(cart.region)) throw new PricingError('UNKNOWN_REGION');
  if (!cart.items || cart.items.length === 0) throw new PricingError('EMPTY_CART');
  let subtotal = 0;
  const qtyBySku = {};
  for (const it of cart.items) {
    if (!CATALOG[it.sku]) throw new PricingError('UNKNOWN_SKU');
    if (!Number.isInteger(it.qty) || it.qty < 1) throw new PricingError('INVALID_QTY');
    subtotal += CATALOG[it.sku].price * it.qty;
    qtyBySku[it.sku] = (qtyBySku[it.sku] || 0) + it.qty;
  }
  const codes = [];
  for (const raw of coupons) {
    const code = String(raw).trim().toUpperCase();
    if (codes.includes(code)) continue;
    const c = COUPONS[code];
    if (!c) throw new PricingError('UNKNOWN_COUPON');
    if (today > c.expires) throw new PricingError('EXPIRED_COUPON');
    codes.push(code);
  }
  const eligible = codes.filter(c => !(COUPONS[c].minSubtotal && subtotal < COUPONS[c].minSubtotal));
  const applied = [];
  let remaining = subtotal;
  for (const code of eligible.filter(c => COUPONS[c].type === 'bogo')) {
    const c = COUPONS[code]; const q = qtyBySku[c.sku];
    if (!q) continue;
    remaining = Math.max(0, remaining - Math.floor(q / 2) * CATALOG[c.sku].price);
    applied.push(code);
  }
  for (const code of eligible.filter(c => COUPONS[c].type === 'fixed')) {
    remaining = Math.max(0, remaining - COUPONS[code].amount); applied.push(code);
  }
  let best = null;
  for (const code of eligible.filter(c => COUPONS[c].type === 'percent')) {
    if (!best || COUPONS[code].percent > COUPONS[best].percent) best = code;
  }
  if (best) { remaining = Math.max(0, remaining - roundPct(remaining, COUPONS[best].percent)); applied.push(best); }
  const ds = remaining;
  let shipping = cart.region === 'domestic' ? (ds >= 5000 ? 0 : 599) : cart.region === 'eu' ? (ds >= 10000 ? 0 : 1499) : 2999;
  const fs = eligible.find(c => COUPONS[c].type === 'freeship');
  if (fs && cart.region !== 'intl') { shipping = 0; applied.push(fs); }
  const tax = cart.region === 'domestic' ? roundPct(ds, 8) : cart.region === 'eu' ? roundPct(ds + shipping, 20) : 0;
  return { subtotal, discount: subtotal - ds, shipping, tax, total: ds + shipping + tax, applied };
}
