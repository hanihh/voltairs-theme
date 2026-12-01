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

## Card system

Every card uses the same frame: optional photo, quote (italic, with quote marks), footer with name and context on the left and stars on the right.
A story without a photo shows a gold quote mark instead. A story without a rating shows no stars; nothing else moves.
The `result` field is not shown. `rating_decimal` (optional, halves allowed, e.g. 4.5) wins over `rating`.

## Display rules (by story count)

| Stories | Desktop (990px and up) | Below 990px |
| --- | --- | --- |
| 0 or 1 | section hidden (one story is weak proof) | hidden |
| 2 | two wide cards (photo beside the text) | side by side, stacked on phones |
| 3 | one row of 3 | swipe row with snap |
| 4 | one row of 4 | swipe row with snap |
| 5 | 2 wide cards, then a row of 3 | swipe row with snap |
| 6 or more | full rows only: rows of 3 first, then rows of 4 (6: 3+3, 7: 3+4, 8: 4+4, 9: 3+3+3) | swipe row with snap |

Cards in a row always have the same height. The section computes the spans in Liquid (`vt-story--wide`, `vt-story--mid`), so there is never an orphan card.

No fallback stories: a product without its own stories shows nothing.

## Ratings rule

Enter a rating only if that person gave it. No guessed stars, no fake counts, no badges (brand rule and FTC 16 CFR Part 465).

Summary strip (next to the heading, under it on phones): average, stars and "Based on N ratings".
It is computed in `sections/vt-stories.liquid` from the ratings that exist (1 to 5), never hard-coded, and shows only with 2 or more ratings. Stories without a rating are left out of the average.
