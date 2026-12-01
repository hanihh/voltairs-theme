# VT Stories: per-product social proof

Section: `sections/vt-stories.liquid`. Card: `snippets/vt-story-card.liquid`. Styles: end of `assets/vt-pdp.css`.

## Data (per product)

Product metafield `vtx.stories`: list of `vt_story` metaobjects. Optional `vtx.stories_heading` (single line text) replaces the heading for that product.

| `vt_story` field | Type | Meaning |
| --- | --- | --- |
| image | file (image) | photo of the product in use (optional) |
| result | single line text | short chip, e.g. "1 carry-on" |
| quote | multi-line text | what they said |
| name | single line text | who |
| context | single line text | trip or relation, e.g. "Spain trip" |

## Setup

1. Shopify admin, Settings, Custom data: create metaobject definition `vt_story` (fields above), then product metafield `vtx.stories` (list, reference to `vt_story`).
2. On each product, fill the list. Different product, different stories.
3. Add the "VT Stories" section to that product's template (once).

Empty metafield: the section falls back to its own blocks (same on every product). Both empty: nothing renders.
