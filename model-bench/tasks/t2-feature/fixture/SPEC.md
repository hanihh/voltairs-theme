# Pricing v2 specification

Implement v2 in `src/pricing.js`. Keep the export name `priceCart`.

## Signature

```js
priceCart(cart, options = {})
// cart:    { region: 'domestic' | 'eu' | 'intl', items: [{ sku: string, qty: number }] }
// options: { coupons?: string[], today?: 'YYYY-MM-DD' }   (today defaults to the current date)
// returns: { subtotal, discount, shipping, tax, total, applied }
```

All money values are **integer cents**. `applied` is an array of coupon codes (upper case) in the order they were applied.

Errors: throw an instance of `PricingError` (export it from `src/pricing.js`). It extends `Error` and has a `code` property.

| Case | code |
|---|---|
| `items` is empty | `EMPTY_CART` |
| SKU not in catalog | `UNKNOWN_SKU` |
| qty is not an integer >= 1 | `INVALID_QTY` |
| region is not one of the 3 regions | `UNKNOWN_REGION` |
| coupon code not in `COUPONS` | `UNKNOWN_COUPON` |
| coupon expired (`today` is after `expires`; the expiry day itself is valid) | `EXPIRED_COUPON` |

## Rounding

"Round" means round half up to a whole cent. Example: 199.5 -> 200, 199.49 -> 199. Do not use floating point arithmetic that can give wrong results (e.g. 1.005).

## Coupons

- Codes are case-insensitive and surrounding whitespace is ignored (`' save10 '` == `'SAVE10'`).
- A code given more than once is used once.
- `minSubtotal` is compared with the **subtotal before any discount**. If it is not met, the coupon is silently skipped (not in `applied`, no error).
- Apply in this order:
  1. **bogo**: for the coupon's SKU, `floor(qty / 2)` units are free. If the SKU is not in the cart, skip silently.
  2. **fixed**: subtract `amount`. Several fixed coupons stack, in the order given.
  3. **percent**: only ONE percent coupon is used: the one with the highest percent (tie: the first one given). Others are skipped silently. The discount is `round(remaining * percent / 100)` where `remaining` is the amount after steps 1-2.
  4. **freeship**: see shipping.
- The merchandise amount can not go below 0 (a discount larger than the remaining amount is capped).
- `discountedSubtotal = subtotal - discount`.

## Shipping (uses discountedSubtotal)

| Region | Rule |
|---|---|
| domestic | 0 if discountedSubtotal >= 5000, else 599 |
| eu | 0 if discountedSubtotal >= 10000, else 1499 |
| intl | always 2999 |

`freeship` makes shipping 0 for domestic and eu. For intl the coupon is skipped silently (not in `applied`).

## Tax

| Region | Rule |
|---|---|
| domestic | round(8% of discountedSubtotal). Shipping is not taxed. |
| eu | round(20% of (discountedSubtotal + shipping)) |
| intl | 0 |

## Total

`total = discountedSubtotal + shipping + tax`

## Order of `applied`

bogo codes, then fixed codes (in given order), then the percent code, then freeship.
