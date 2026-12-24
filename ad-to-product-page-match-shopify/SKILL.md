---
name: ad-to-product-page-match-shopify
description: Checks a specific ad's headline, offer and hero image against the Shopify product page it links to, and states whether the three-part promise the ad made is visible to the arriving visitor without scrolling or guessing. Use when launching a new ad-to-page pairing, or when a specific ad's click-through rate is healthy but its on-page conversion rate is not. Boundary against siblings: this skill compares ONE ad to ONE page; product-page-paid-traffic-check judges the page on its own regardless of any specific ad; discount-and-promotion-sync checks whether a PRICE promise specifically stays true through checkout over time.
---

# Ad To Product Page Match

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

An ad is driving clicks but the product page it lands on converts those
clicks worse than the same page converts organic traffic, which is the
classic signature of a broken promise: the ad said one thing, the page
delivers something adjacent but not the same thing, and a cold visitor has no
patience for closing that gap themselves. Use it before launching any new
ad-to-page pairing, and any time an ad's landing URL is changed without the
ad copy being reviewed against the new destination. It does not judge the
page's general fitness for paid traffic on its own
(`product-page-paid-traffic-check-shopify`), and it does not track whether a
discount mentioned in an ad stays synced to the checkout price over the
campaign's life (`discount-and-promotion-sync-shopify`).

## Required input

- The ad's headline/primary text and the specific claim or offer it makes
  (price, discount, product benefit, or urgency line), and the hero image's
  subject.
- The landing product page's URL and its above-the-fold content on mobile as
  a paying visitor would see it: pasted text or a description of price,
  hero image subject, and headline/title as rendered.
- Without both the ad copy and the page's actual above-fold content, this
  skill will not assume the two match; it names which side is missing.

## Analysis workflow

1. Extract the three components `ad_to_page.message_match_minimum` checks:
   the ad's headline claim, its stated price or offer, and its hero image
   subject.
2. Extract the same three from the landing page's above-the-fold content:
   the page's own headline/title, the price as displayed, and the hero image
   subject shown.
3. Compare headline claim to page headline: does the specific benefit or
   angle the ad led with appear in the page's own title or immediately
   visible copy, in language a visitor would recognize as the same claim,
   not merely the same product category.
4. Compare price/offer: if the ad states a specific price or percentage off,
   check that the SAME number is what the page shows at the point the
   visitor lands, not a price that requires a code entered later or a
   different variant selected first.
5. Compare hero image subject: does the ad's hero image show the same
   product, color, or configuration the page opens on, or does the visitor
   land on a different variant's default image and have to search for the
   one they clicked on.
6. Score each of the three independently as match or mismatch; do not
   average them into one pass/fail, since which one broke changes the fix
   (a copy edit versus a deep-link-to-variant fix).
7. Where the mismatch is the price, cross-check whether a live discount not
   reflected on the base page is the cause, and note that
   `discount-and-promotion-sync-shopify` is the skill to run next if so.

## Decision rules

- All three of `ad_to_page.message_match_minimum` match: `ready`.
- Any one of the three mismatches: `hold`, name which one specifically and
  the smallest fix (page edit, deep link to the correct variant, or ad copy
  edit) rather than a full page rebuild.
- Two or more mismatch: `hold`, and state plainly that click-through rate on
  this ad is measuring an audience's interest in a promise the page does not
  keep, so a healthy CTR here should not be read as a healthy ad.
- Price mismatch traced to a live discount not reflected in the base page
  price: overall `hold`; additionally `route_to_discount_sync` for the price
  component, naming the specific discount if known.
- Either the ad copy or the page's above-fold content was not supplied:
  `needs_data`, no verdict.

## Output format

Summary line: overall verdict, which components matched.

Table:

| Component | Ad says | Page shows | Match |
|---|---|---|---|
| Headline claim | | | |
| Price/offer | | | |
| Hero image subject | | | |

Then `What this could not see`, `Missing data`, `Approval gates` (no ad or
page is edited by this skill).

## Practical example

Illustrative made-up case, not a real account.

Ad: "30% off our best-selling wool blanket, this week only", hero image
shows the blanket in charcoal grey. Landing page: product title "Merino Wool
Throw Blanket", price displayed as full price with no discount visible,
default product image shown in cream.

Headline claim: page title reads as the same product family, close enough to
count as a match on the benefit level (wool blanket), `match`.

Price/offer: ad promises 30% off, page shows full price with no code field
or automatic discount applied at landing: `mismatch`.

Hero image subject: ad shows charcoal grey, page opens on cream: `mismatch`.

Verdict: `hold`, two of three checks fail. The price mismatch is checked
against a known live discount code the store confirmed exists but is not
auto-applied on landing, so this is `route_to_discount_sync` for the price
component specifically, alongside a straightforward fix for the image
mismatch (deep-link the ad to the charcoal variant's URL, or update the
default page image if charcoal is the true best-seller).

A second ad in the same set links to a collection page rather than a single
product page; `ad_to_page.message_match_minimum` assumes a product-level
landing page, and this skill will not guess a hero image subject from a
collection grid. That check is `needs_data` rather than forced into a verdict.

## Guardrails

- Never average the three components into one score; report each and its
  own fix path.
- Never assume a discount code shown in ad copy is applied automatically at
  landing without checking the page.
- Do not edit the ad, the landing URL, or the page. Output is a diagnosis.
