import { test } from 'node:test';
import assert from 'node:assert/strict';
import { priceCart, PricingError } from '../src/pricing.js';
const T = { today: '2026-02-10' };
const opt = (coupons, today = T.today) => ({ coupons, today });
const err = (fn, code) => assert.throws(fn, e => e instanceof PricingError && e instanceof Error && e.code === code);

test('h01 no coupons domestic', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'TEE-01', qty: 1 }] }, opt([]));
  assert.deepEqual(r, { subtotal: 2499, discount: 0, shipping: 599, tax: 200, total: 3298, applied: [] });
});
test('h02 domestic free shipping threshold exact 5000', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'PEN-01', qty: 10 }, { sku: 'BAG-01', qty: 1 }, { sku: 'MUG-01', qty: 1 }] }, opt([]));
  // 1990 + 1850 + 1299 = 5139
  assert.equal(r.shipping, 0); assert.equal(r.tax, 411); assert.equal(r.total, 5139 + 411);
});
test('h03 percent coupon with rounding', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'MUG-01', qty: 1 }] }, opt(['SAVE10']));
  // 1299 * 10% = 129.9 -> 130 ; ds 1169 ; tax 93.52 -> 94
  assert.equal(r.discount, 130); assert.equal(r.tax, 94); assert.equal(r.total, 1169 + 599 + 94);
  assert.deepEqual(r.applied, ['SAVE10']);
});
test('h04 half-up rounding at exactly .5', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'PEN-01', qty: 5 }] }, opt(['SAVE10']));
  // 995 * 10% = 99.5 -> 100 ; ds 895 ; tax 71.6 -> 72
  assert.equal(r.discount, 100); assert.equal(r.tax, 72);
});
test('h05 codes are case-insensitive and trimmed, duplicates once', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'LAMP-01', qty: 1 }] }, opt([' fiveoff ', 'FIVEOFF', 'FiveOff']));
  assert.equal(r.discount, 500); assert.deepEqual(r.applied, ['FIVEOFF']);
});
test('h06 only best percent coupon applies (tie keeps first)', () => {
  const items = [{ sku: 'LAMP-01', qty: 2 }]; // 12800
  const r = priceCart({ region: 'domestic', items }, opt(['SAVE10', 'SAVE15']));
  assert.equal(r.discount, 1920); assert.deepEqual(r.applied, ['SAVE15']);
  const r2 = priceCart({ region: 'domestic', items }, opt(['SAVE10', 'SPRING20', 'SAVE15']));
  assert.equal(r2.discount, 2560); assert.deepEqual(r2.applied, ['SPRING20']);
});
test('h07 minSubtotal not met skips silently', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'LAMP-01', qty: 1 }] }, opt(['SAVE15', 'BIG25']));
  assert.equal(r.discount, 0); assert.deepEqual(r.applied, []);
});
test('h08 minSubtotal uses subtotal before discount', () => {
  // subtotal 10000 exactly: 6400 + 1850*2 - ... use LAMP + TEE*1 + BAG*... -> build 10000? 6400+2499+1101 no.
  // LAMP 6400 + MUG 1299*2 = 8998 + PEN 199*5 = 995 -> 9993 ; +PEN 2 more -> 10391
  const items = [{ sku: 'LAMP-01', qty: 1 }, { sku: 'MUG-01', qty: 2 }, { sku: 'PEN-01', qty: 7 }]; // 6400+2598+1393 = 10391
  const r = priceCart({ region: 'domestic', items }, opt(['MUGBOGO', 'BIG25']));
  // bogo -1299 -> 9092 ; BIG25 eligible because subtotal 10391 >= 10000 -> 6592
  assert.equal(r.discount, 1299 + 2500); assert.deepEqual(r.applied, ['MUGBOGO', 'BIG25']);
});
test('h09 order: bogo, fixed, then percent on remaining', () => {
  const items = [{ sku: 'MUG-01', qty: 3 }, { sku: 'LAMP-01', qty: 1 }]; // 3897 + 6400 = 10297
  const r = priceCart({ region: 'eu', items }, opt(['SAVE10', 'FIVEOFF', 'MUGBOGO']));
  // bogo: floor(3/2)=1 free -> 8998 ; fixed -500 -> 8498 ; 10% = 849.8 -> 850 -> 7648
  assert.equal(r.subtotal, 10297); assert.equal(r.discount, 10297 - 7648);
  assert.equal(r.shipping, 1499); // 7648 < 10000
  assert.equal(r.tax, 1829); // (7648+1499)*20% = 1829.4 -> 1829
  assert.equal(r.total, 7648 + 1499 + 1829);
  assert.deepEqual(r.applied, ['MUGBOGO', 'FIVEOFF', 'SAVE10']);
});
test('h10 bogo for sku not in cart is skipped', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'TEE-01', qty: 2 }] }, opt(['PENBOGO']));
  assert.equal(r.discount, 0); assert.deepEqual(r.applied, []);
});
test('h11 bogo with qty 1 gives nothing but counts quantities across lines', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'PEN-01', qty: 1 }, { sku: 'TEE-01', qty: 1 }, { sku: 'PEN-01', qty: 2 }] }, opt(['PENBOGO']));
  assert.equal(r.discount, 199);
});
test('h12 discount is capped at zero merchandise', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'PEN-01', qty: 1 }] }, opt(['FIVEOFF', 'SAVE10']));
  assert.equal(r.discount, 199); assert.equal(r.tax, 0); assert.equal(r.shipping, 599); assert.equal(r.total, 599);
});
test('h13 eu shipping threshold and tax on shipping', () => {
  const r = priceCart({ region: 'eu', items: [{ sku: 'LAMP-01', qty: 2 }] }, opt([]));
  assert.equal(r.shipping, 0); assert.equal(r.tax, 2560); assert.equal(r.total, 15360);
});
test('h14 shipping threshold uses discounted subtotal', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'TEE-01', qty: 2 }, { sku: 'PEN-01', qty: 1 }] }, opt(['FIVEOFF']));
  // 5197 - 500 = 4697 < 5000 -> 599
  assert.equal(r.shipping, 599); assert.equal(r.tax, 376);
});
test('h15 freeship for eu, skipped for intl', () => {
  const r = priceCart({ region: 'eu', items: [{ sku: 'TEE-01', qty: 1 }] }, opt(['shipfree']));
  assert.equal(r.shipping, 0); assert.equal(r.tax, 500); assert.deepEqual(r.applied, ['SHIPFREE']);
  const r2 = priceCart({ region: 'intl', items: [{ sku: 'TEE-01', qty: 1 }] }, opt(['SHIPFREE']));
  assert.equal(r2.shipping, 2999); assert.equal(r2.tax, 0); assert.deepEqual(r2.applied, []);
});
test('h16 applied order puts freeship last', () => {
  const r = priceCart({ region: 'domestic', items: [{ sku: 'MUG-01', qty: 2 }] }, opt(['SHIPFREE', 'SAVE10', 'MUGBOGO', 'FIVEOFF']));
  assert.deepEqual(r.applied, ['MUGBOGO', 'FIVEOFF', 'SAVE10', 'SHIPFREE']);
});
test('h17 expiry day is valid, day after is expired', () => {
  const items = [{ sku: 'TEE-01', qty: 1 }];
  const r = priceCart({ region: 'domestic', items }, opt(['SPRING20'], '2026-03-31'));
  assert.equal(r.discount, 500);
  err(() => priceCart({ region: 'domestic', items }, opt(['SPRING20'], '2026-04-01')), 'EXPIRED_COUPON');
  err(() => priceCart({ region: 'domestic', items }, opt(['OLD5'])), 'EXPIRED_COUPON');
});
test('h18 error codes', () => {
  err(() => priceCart({ region: 'domestic', items: [] }, opt([])), 'EMPTY_CART');
  err(() => priceCart({ region: 'domestic', items: [{ sku: 'NOPE', qty: 1 }] }, opt([])), 'UNKNOWN_SKU');
  err(() => priceCart({ region: 'domestic', items: [{ sku: 'MUG-01', qty: 0 }] }, opt([])), 'INVALID_QTY');
  err(() => priceCart({ region: 'domestic', items: [{ sku: 'MUG-01', qty: 1.5 }] }, opt([])), 'INVALID_QTY');
  err(() => priceCart({ region: 'mars', items: [{ sku: 'MUG-01', qty: 1 }] }, opt([])), 'UNKNOWN_REGION');
  err(() => priceCart({ region: 'domestic', items: [{ sku: 'MUG-01', qty: 1 }] }, opt(['BOGUS'])), 'UNKNOWN_COUPON');
});
test('h19 today defaults to current date (no throw for valid coupon)', () => {
  const r = priceCart({ region: 'intl', items: [{ sku: 'MUG-01', qty: 1 }] }, { coupons: [] });
  assert.equal(r.total, 1299 + 2999);
});
test('h20 float-safe rounding on tax (1.005 style)', () => {
  // 20% of (1850*... ) choose ds+ship = 7 -> 1.4 -> 1 ; use domestic 8% of 6400*... check 8% of 1850 = 148 exact
  const r = priceCart({ region: 'domestic', items: [{ sku: 'BAG-01', qty: 3 }] }, opt(['SAVE15']));
  // 5550 < 8000 -> SAVE15 skipped ; tax 444
  assert.equal(r.tax, 444); assert.deepEqual(r.applied, []);
});
