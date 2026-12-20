// Coupon table. Money is integer cents. Dates are YYYY-MM-DD (inclusive expiry).
export const COUPONS = {
  'SAVE10':   { type: 'percent', percent: 10, expires: '2026-12-31' },
  'SAVE15':   { type: 'percent', percent: 15, minSubtotal: 8000, expires: '2026-12-31' },
  'SPRING20': { type: 'percent', percent: 20, expires: '2026-03-31' },
  'FIVEOFF':  { type: 'fixed', amount: 500, expires: '2026-12-31' },
  'BIG25':    { type: 'fixed', amount: 2500, minSubtotal: 10000, expires: '2026-12-31' },
  'MUGBOGO':  { type: 'bogo', sku: 'MUG-01', expires: '2026-12-31' },
  'PENBOGO':  { type: 'bogo', sku: 'PEN-01', expires: '2026-12-31' },
  'SHIPFREE': { type: 'freeship', expires: '2026-12-31' },
  'OLD5':     { type: 'fixed', amount: 500, expires: '2025-12-31' },
};
