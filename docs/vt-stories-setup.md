# VT Stories: per-product social proof

Section: `sections/vt-stories.liquid`. Card: `snippets/vt-story-card.liquid`. Styles: end of `assets/vt-pdp.css`.

## Data (per product)

Product metafield `vtx.stories`: list of `vt_story` metaobjects. Optional `vtx.stories_heading` (single line text) replaces the heading for that product.

| `vt_story` field | Type | Meaning |
| --- | --- | --- |
| image | file (image) | photo of the product in use (optional) |
| result | single line text | short chip, e.g. "1 carry-on" |
| rating | integer 1 to 5 | optional stars on the card. Empty = no stars |
| quote | multi-line text | what they said |
| name | single line text | who |
| context | single line text | trip or relation, e.g. "Spain trip" |

## Setup

1. Shopify admin, Settings, Custom data: create metaobject definition `vt_story` (fields above), then product metafield `vtx.stories` (list, reference to `vt_story`).
2. On each product, fill the list. Different product, different stories.
3. Add the "VT Stories" section to that product's template (once). Products that share a template share the section, but each reads its own metafield.

## Display rules (by story count)

| Stories | Result |
| --- | --- |
| 0 | section hidden |
| 1 | section hidden (one story is weak proof) |
| 2 | two large cards across the full width (stacked on phones) |
| 3 | three cards in a row (swipe row on phones) |
| 4 or more | four-column grid (swipe row on phones) |

No fallback stories: a product without its own stories shows nothing.

## Ratings rule

Enter a rating only if that person gave it. No guessed or averaged stars, and no overall score on the page (brand rule and FTC 16 CFR Part 465).
