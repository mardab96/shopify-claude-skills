---
name: discount-and-promotion-sync-shopify
description: Checks whether a live Shopify discount or Shopify Markets price actually shows up at the price shoppers see in the feed and at checkout, and flags the specific policy risk of an ad promising a price the checkout does not honor. Use when a promotional campaign is launching or already live, whenever an automatic discount, a discount code, or a Markets price difference is part of the ad's offer. Boundary against siblings: ad-to-product-page-match checks one ad against one page's price at a point in time; this skill checks a discount's sync and honesty across its whole promo window and across feed versus checkout.
---

# Discount And Promotion Sync

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

A promotion is live or about to launch and the ad's promised price needs to
match what the feed shows and what checkout actually charges, for the whole
window the promotion runs, not just at the moment it was set up. Use it
before launching a sale campaign, partway through a promo to catch drift
(an automatic discount that expired a day early relative to the ad
schedule, for instance), and whenever Shopify Markets serves a different
price to a different region than the one an ad's audience is targeting. It
does not check a single ad-to-page pairing broadly
(`ad-to-product-page-match-shopify` is the general version); this skill is
specifically about price and promo honesty over the promo's own window.

## Required input

- The discount's Shopify Admin setup: type (automatic or code), start date,
  end date, value, and which products/collections it applies to.
- The feed price as it currently shows on the ad platform (Merchant Center
  product view, or the price shown in the ad itself if pulled from the live
  ad).
- If Shopify Markets is in use: the price list for the specific market the
  ad targets.
- For each checked market, an observed checkout price or checkout test for the
  affected product and discount.
- Without the discount's actual configured dates and the feed's current
  price, this skill will not assume a promotion synced correctly just
  because it was set up correctly; setup and live sync are different
  questions.

## Analysis workflow

1. Confirm today's date (or the date under review) against the discount's
   start and end dates, widened by `discount.promo_window_days` on each side
   to cover timezone differences between Shopify's discount timezone and the
   ad platform's reporting timezone.
2. Compare the discount's resulting price (base price minus discount value,
   or the automatic discount's stated resulting price), the price currently
   shown in the feed or live ad, and the observed checkout price.
3. Where a mismatch exists, check whether it falls inside
   `channel.feed_sync_lag_hours` of the discount's start or end date; a
   mismatch inside that window since the discount just started or just
   ended is a sync-timing gap, not a policy violation yet.
4. Where a mismatch persists past `channel.feed_sync_lag_hours` from either
   boundary, apply `discount.price_mismatch_flag`: this is a live policy
   risk only when the feed/ad price differs from the observed checkout price.
5. For Shopify Markets stores, repeat the price comparison per targeted
   market, since a single "the price is right" check on the default market
   can hide a mismatch in a market the ad specifically targets.
6. For code-based discounts (not automatic), check whether the ad's copy
   states the code is required; a feed or ad showing a discounted price with
   no mention that a code is needed is itself a promise the checkout will
   not honor for a visitor who does not know to enter one.
7. Where the promotion has already ended per its configured end date, check
   whether the ad or feed still shows the promotional price; a live ad
   running past a discount's end date is the most common and most visible
   version of this problem.

## Decision rules

- Feed/ad price does not match the discount's resulting price, and it is
  outside `channel.feed_sync_lag_hours` of a start or end boundary:
  `policy_risk`, named as the priority fix, since this is an active
  misrepresentation risk, not a cosmetic mismatch.
- Mismatch falls inside `channel.feed_sync_lag_hours` of a boundary:
  `pending_sync`, not yet a policy risk, recheck after the window.
- Discount has passed its end date and the ad/feed still shows the
  promotional price: `policy_risk`, highest priority, since this is live and
  visible to every shopper landing on it right now.
- Code-based discount advertised without stating a code is required:
  `fix_copy`, name the missing disclosure.
- Shopify Markets price for the ad's targeted market differs from what was
  checked on the default market: `needs_data` on markets not individually
  verified, `policy_risk` on any market individually confirmed mismatched.
- Checkout price not observed for a checked market: `needs_data` for whether
  checkout honors the advertised price; do not infer it from configuration.
- No discount configuration or no current feed/ad price supplied:
  `needs_data`.

## Output format

Summary line: overall verdict, promo window (against
`discount.promo_window_days`), markets checked.

Table:

| Market | Discount resulting price | Feed/ad price shown | Match | Verdict |
|---|---|---|---|---|

Then `What this could not see`, `Missing data`, `Approval gates` (no
discount, price or ad is edited by this skill).

## Practical example

Illustrative made-up case, not a real account.

Automatic discount: 25% off, configured 2026-08-25 to 2026-08-31, store
timezone. Checked on 2026-09-02.

The discount ended 2026-08-31, two days before this check, well outside
`discount.promo_window_days` (the discount's own window plus one day on each
side, so the buffer closed 2026-09-01). The feed still shows the discounted
price for the affected collection, and a checkout test observed the regular
price: `policy_risk`, named as the priority finding, since the ad is currently
promising a price checkout will not charge for a shopper who lands on it today.

Default market price checked and confirmed mismatched (discounted price
still showing); the store's second configured market (a Shopify Markets
price list for a different currency) was not separately checked in this
run, since no market-specific feed data was supplied: that market's row is
`needs_data`, not silently assumed to share the default market's finding.

## Guardrails

- Never call a mismatch a policy risk before checking whether it falls
  inside `channel.feed_sync_lag_hours` of a start or end boundary.
- Never assume one market's price check applies to another market without
  data for that market specifically.
- Do not edit any discount, price, or ad. Output is a diagnosis for a person
  to act on before the next sync cycle.
