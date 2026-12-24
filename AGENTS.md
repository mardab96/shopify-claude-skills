# How this pack behaves

Guidance for any agent running these skills. Fifteen prompts become a system
only if the order and the blocking rules below are honoured.

## The pack has a direction of travel

```
feed & catalog (1-5) ──► measurement (6-9) ──► product page (10-12) ──► channel & promo (13-14)
        ▲                                                                        │
        └──────────────────── the-weekly-shopify-readout (15) ◄──────────────────┘
```

Read left to right when auditing a store for the first time: fix the feed
before trusting the measurement built on top of it, fix measurement before
judging a page's conversion rate, and check the page before blaming the
checkout. Read right to left when something is already visibly wrong: a
readout flags the section, and the section's own skills trace it back to a
feed or catalog cause where one exists.

## Blocking rules

These are the places where one skill's answer invalidates another's. Apply
them without being asked.

1. **A duplicate-listing group blocks a clean feed read until resolved.**
   `feed.duplicate_title_share`. Two Shopify Handles sharing an identical
   title split reviews, ad spend and search rank across two product pages.
   `product-title-rewrite-for-feed-shopify` should not rewrite both titles in
   a duplicate-listing pair as if they were two real products; run
   `variant-and-duplicate-audit-shopify` first and consolidate before
   rewriting.
2. **A metafield gap changes what a title rewrite is allowed to claim.**
   `metafield.required_fields`. `product-title-rewrite-for-feed-shopify`
   must not invent a differentiator (material, category, size class) that a
   `metafield-gap-check-shopify` run would have shown is genuinely absent
   from the product's structured data; an inferred differentiator with no
   column behind it is marked `low` confidence in both skills for the same
   reason.
3. **A Merchant Center disapproval and a metafield gap are the same finding
   read at two different times.** A disapproval already reactive
   (`merchant-center-disapproval-triage-shopify`) on missing GTIN predicts
   more of the same once `metafield-gap-check-shopify` is run on the full
   catalog; run the gap check after a disapproval spike to size the problem
   beyond what Merchant Center has already rejected, per
   `feed.missing_gtin_share`.
4. **A below-floor purchase event match rate voids everything measured on
   top of it.** `purchase.event_match_rate_floor`. If
   `purchase-event-audit-shopify` returns `investigate`, treat any ROAS,
   discrepancy or attribution reading from that same platform and period as
   provisional until the match rate is explained; `orders-versus-ad-
   platform-shopify` and `attribution-window-read-shopify` may still run,
   but their outputs inherit the same caveat rather than reporting a clean
   number over a broken measurement layer.
5. **A window mismatch and a discrepancy are different diagnoses and must
   not be merged.** Run `attribution-window-read-shopify` before
   `orders-versus-ad-platform-shopify` reports a cross-platform discrepancy
   as real; a gap fully explained by differing attribution windows is not
   evidence a platform is over- or under-reporting.
6. **A refund adjustment never overwrites the gross figure.**
   `refund.material_share_flag`. `refund-and-subscription-adjustment-
   shopify` always reports gross and adjusted revenue side by side. No
   downstream skill, including `weekly-shopify-readout-shopify`, may cite
   only the adjusted figure as if it were the platform's own reported
   number, or only the gross figure once an adjustment run exists for the
   same period.
7. **A page cleared for paid traffic is not the same claim as an ad matching
   that page.** `product-page-paid-traffic-check-shopify` clearing a page
   does not mean `ad-to-product-page-match-shopify` will clear every ad that
   links to it; a healthy page can still be paired with a mismatched ad, and
   the two skills' verdicts are reported independently, never folded into
   one page-level score.
8. **A live discount past its window is the single highest-priority finding
   in this pack whenever it appears.** `discount.price_mismatch_flag`. An ad
   or feed showing a price checkout will not honor is an active
   misrepresentation risk to every visitor landing on it right now, which is
   why `weekly-shopify-readout-shopify` leads with any `policy_risk` verdict
   regardless of which of the four sections it came from.
9. **Delivery lag is not the same finding as a broken connection.**
   `channel.feed_sync_lag_hours`. `sales-channel-connection-check-shopify`
   keeps `stale` and `broken` as separate verdicts; a product missing from a
   feed inside the sync window has not failed the same way as a feed
   actively erroring, and treating both as "the feed is broken" produces the
   wrong next action (wait, versus reconnect).
10. **`the-weekly-shopify-readout-shopify` composes, it does not
    re-derive.** When an input skill has not been run, the readout says
    which one is missing and what it therefore cannot state. It never fills
    the gap with a judgement of its own, and it never upgrades a `low`
    confidence finding to a stated fact on aggregation.

## Where the arithmetic lives

Two scripts do the counting two skills must not do by eye.

- `variant-and-duplicate-audit-shopify` runs
  `scripts/duplicate_title_audit.py`, which reads
  `feed.duplicate_title_share` from `references/shopify-thresholds.md` at run time
  and groups a Shopify Products export by `Handle` and `Title` to find real
  duplicate listings. The script produces the count; the skill produces the
  classification (legitimate variant versus real duplicate) and the verdict.
- `orders-versus-ad-platform-shopify` runs
  `scripts/order_ad_reconciliation.py`, which reads
  `orders.discrepancy_flag` and matches a Shopify Orders export's `Source`
  column against a per-platform report to compute a discrepancy percentage
  per platform. The script produces the arithmetic; the skill produces the
  narrative verdict, including whether a discrepancy is plausible multi-touch
  overlap.

Both scripts parse their threshold values out of `references/shopify-thresholds.md`
at run time rather than carrying their own copies, so changing a number
there changes the scripts. `scripts/selftest.py` asserts that agreement.

## Thresholds

`references/shopify-thresholds.md` is the only home for a number. A skill cites the
key. A script names, in its docstring, the keys it implements and the skill
that owns the verdict. `scripts/validate-skills.py` fails the pack if a skill
restates a pinned value, cites a key that does not exist, or cites a
relative path that does not resolve.

When you move a threshold for a store, say in the output which key you
moved, to what, and why. An unexplained recalibration reads as a fact.

## What each skill needs, in one line

- **A Shopify Products export only**: `product-title-rewrite-for-feed-
  shopify`, `variant-and-duplicate-audit-shopify`, `metafield-gap-check-
  shopify`, `collection-to-campaign-map-shopify` (plus a products-to-
  collections mapping).
- **Merchant Center diagnostics, pasted as text**: `merchant-center-
  disapproval-triage-shopify`.
- **A Shopify Orders export plus an ad platform's own reporting**:
  `purchase-event-audit-shopify`, `orders-versus-ad-platform-shopify`,
  `refund-and-subscription-adjustment-shopify`.
- **Two already-pulled figures, each with its window stated**:
  `attribution-window-read-shopify`. Needs no fresh export of its own; it
  diagnoses a comparison someone else already ran.
- **A PageSpeed Insights result plus page content**: `product-page-paid-
  traffic-check-shopify`, `theme-speed-and-checkout-friction-shopify` (which
  also needs a Shopify Analytics checkout funnel report).
- **Ad copy plus a page's above-the-fold content, no export required**:
  `ad-to-product-page-match-shopify`.
- **A sales channel app's own overview screen**: `sales-channel-connection-
  check-shopify`.
- **A discount's Shopify Admin setup plus the current feed or ad price**:
  `discount-and-promotion-sync-shopify`.
- **The other 14 skills' own outputs, not a raw export**: `the-weekly-
  shopify-readout-shopify`.

## Industry notes

- **High SKU count, low per-product margin (apparel, home goods).** Feed and
  catalog work (skills 1-5) carries the most weight here, because a
  duplicate-listing or metafield gap compounds across hundreds of SKUs in a
  way a 20-product catalog never surfaces. Run `variant-and-duplicate-audit-
  shopify` before any campaign restructure.
- **Subscription and repeat-purchase stores.** `refund-and-subscription-
  adjustment-shopify` matters more than a single-purchase store, since a
  cancelled renewal several weeks out is invisible to any pixel or platform
  report pulled at the time of the original sale.
- **Stores running Shopify Markets.** `discount-and-promotion-sync-shopify`
  and `merchant-center-disapproval-triage-shopify` both need a per-market
  read, not a single default-market check; a price that is right in the
  store's home market can still be wrong in a market an ad specifically
  targets.
- **Stores that recently changed domain, plan, or reinstalled a sales
  channel app.** Run `sales-channel-connection-check-shopify` first; these
  events are the most common cause of a `broken` (not merely `stale`)
  connection, and every downstream measurement skill inherits a broken
  connection's silence as a false "nothing is converting" signal.

## Hard limits, in one place

Nothing here logs into Shopify, a Merchant Center account, or an ad account.
Nothing here edits a product, a discount, a theme file, a checkout setting,
or a campaign. Nothing here pushes a rewritten title, a consolidated
listing, or a filled-in metafield back into Shopify. Every recommendation in
this pack is a decision put in front of a person who has admin access this
pack was never given.
