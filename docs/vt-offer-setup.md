# VT offer: how it works and what Shopify needs

Block: `blocks/vt-offer.liquid`. Script: `assets/vt-offer.js`. Styles: end of `assets/vt-pdp.css`.
Replaces the BundleX widget on `product.voltairs`. No app, no per-order fee.

## Data (per product)

Product metafield `vtx.offer_tiers`: list of `vt_offer_tier` metaobjects.

| Field | Type | Meaning |
| --- | --- | --- |
| title | single line text | card title |
| subtitle | single line text | optional line under the title |
| quantity | integer | units added to the cart |
| discount_percent | integer | percent off the discounted units (0 for none) |
| discounted_units | integer | how many of the units get that percent off |
| badge | single line text | optional pill on the card |
| gifts | list of vt_offer_gift | free gifts added with this tier (any number, each with a quantity) |
| preselected | true or false | tier selected on load (first tier if none) |

Example: "2 Kits", quantity 2, discount_percent 50, discounted_units 1, gift_product the planner.
No tiers on a product: the block renders nothing and the normal price and buy buttons show.

Metaobject `vt_offer_gift`: product (product reference), quantity (integer), title (optional name in the gift row), subtitle (optional line under it).

## What Shopify must have (the page only shows prices, Shopify charges them)

Percent-off and gifts need automatic discounts. Without them the page would promise a price the checkout does not give.

1. Buy X Get Y, "Buy 1 kit, get 1 kit at 50% off". No uses limit per order, so 4 kits give 2 half-price units.
2. Buy X Get Y, "Buy 1 kit, get 1 extra bag at 100% off", no uses limit, so N kits give N free bags.
3. Buy X Get Y, "Buy 2 kits, get 1 planner at 100% off". Max 1 use per order.
4. All must combine with product discounts.

The script adds the gift line with hidden properties, checks it came out at $0, and removes it with an error message if the discount did not apply. It also removes gift lines when the kit quantity drops below the tier. It does not add them back: gifts are added only when the shopper picks the offer.

## Limits

- Gift add and remove only runs on pages that load `vt-offer.js` (product pages that show the offer). Changing the cart on another page does not re-check the gift unless the script is rendered site wide (one line in `layout/theme.liquid`).
- Prices on cards use the selected variant price. They update when the variant picker changes.
- The older `voltairs-preorder-offers` block and `voltairs-gift-reconciler` snippet are untouched.

## Look

Geometry was measured from the live BundleX widget (10px cards, inset overlay border, 16px padding, ribbon top-right). Ribbon and sale colors are block settings (`ribbon_color`, `sale_color`), default red `#d10a0a`.
