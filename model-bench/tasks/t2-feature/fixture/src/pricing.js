import { CATALOG } from './catalog.js';

// Current (v1) pricing: subtotal only. See SPEC.md for v2.
export function priceCart(cart) {
  let subtotal = 0;
  for (const item of cart.items) {
    subtotal += CATALOG[item.sku].price * item.qty;
  }
  return { subtotal, discount: 0, shipping: 0, tax: 0, total: subtotal };
}
