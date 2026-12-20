import { test } from 'node:test';
import assert from 'node:assert/strict';
import { priceCart } from '../src/pricing.js';

test('subtotal of a simple cart', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'MUG-01', qty: 2 }] });
  assert.equal(r.subtotal, 2598);
});

test('domestic shipping below threshold, 8% tax', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'TEE-01', qty: 1 }] });
  assert.equal(r.shipping, 599);
  assert.equal(r.tax, 200); // 2499 * 8% = 199.92 -> 200
  assert.equal(r.total, 2499 + 599 + 200);
});
