---
name: refund-and-subscription-adjustment-shopify
description: Reads Shopify refund and cancellation data against orders already counted as conversions and states how much reported revenue needs a downward adjustment before a scaling decision gets made on gross numbers. Use when a store runs subscriptions or has a refund rate high enough that platform-reported ROAS is optimistic relative to what actually stays booked. Boundary against siblings: this skill adjusts revenue AFTER the fact for refunds/cancellations; purchase-event-audit checks whether the original purchase event fired correctly, a separate and earlier question.
---

# Refund And Subscription Adjustment

All numeric thresholds cited here live in `../references/thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

A store has a return-heavy category (apparel sizing, made-to-order goods) or
runs subscriptions, and the ad platform's reported purchase value never
subtracts what came back as a refund or a cancelled subscription in the weeks
after the sale. Use it before a scaling decision that leans on a recent
period's ROAS, at the end of a month when refunds for that month's orders
have had time to land, or when a subscription product's real payback period
is the actual question rather than the first-order revenue number. It does
not check whether the original purchase event matched at all
(`purchase-event-audit-shopify` is the earlier question); this skill assumes
the original count was roughly right and asks what happened after.

## Required input

- A Shopify Orders export (Orders > Export) for the period being scaled on,
  with `Name`, `Created at`, `Total`, `Refunded Amount`, `Cancelled at`,
  `Financial Status`. See `../references/shopify-exports.md`.
- For subscription stores: whatever export the store's subscription app
  provides for cancellations and downgrades in the same window (this pack
  does not name a specific app, since Shopify subscriptions run through
  third-party apps with their own export formats; paste whatever columns are
  available: subscription ID, original order, cancellation date, reason if
  captured).
- Without a `Refunded Amount` or cancellation export, this skill will not
  estimate a refund rate from category norms; it says the adjustment cannot
  be computed and reports the gross figure as gross, explicitly unadjusted.

## Analysis workflow

1. Take the order set originally counted as conversions for the period under
   review (from `purchase-event-audit-shopify` or the platform's own report,
   whichever the user supplies as the baseline).
2. From the Shopify Orders export, sum `Refunded Amount` and identify orders
   with `Financial Status` showing a full or partial refund, within
   `refund.adjustment_window_days` of the original order date.
3. For subscription cancellations, match cancellation dates to original
   orders within the same window and estimate lost recurring value: at
   minimum, the value of the cancelled renewal that would have been expected
   in that window, stated as an estimate, not a guarantee of what would have
   renewed.
4. Compute the adjusted revenue: original counted revenue minus refunds minus
   estimated lost subscription value from step 3.
5. Compute the share of originally counted purchases that were later
   refunded or cancelled, and compare against `refund.material_share_flag`.
6. Where the refund reasons are captured in the export, roll up the top
   reason; a concentrated reason (one product's sizing, one SKU's quality
   issue) points at a product-level fix rather than a targeting or budget
   fix.
7. Restate the period's ROAS or revenue figure both ways: gross (as
   originally reported) and adjusted, so the two numbers sit next to each
   other rather than one silently replacing the other.

## Decision rules

- Refunded/cancelled share of counted purchases exceeds
  `refund.material_share_flag`: `adjust`, report both gross and adjusted
  figures, and state that a scaling decision on the gross figure is
  premature until the adjusted number is reviewed.
- Refunded/cancelled share within `refund.material_share_flag`: `note`,
  state the adjustment but do not block a scaling read on it.
- Refunds concentrated in one product or reason: `investigate_product`,
  named as a product-level finding, separate from the revenue adjustment
  itself.
- No refund or cancellation export supplied: `needs_data`, gross figure
  reported as gross, explicitly unadjusted, no verdict on materiality.
- Subscription cancellation value estimated rather than confirmed by an
  actual missed-renewal record: confidence `low` on that portion of the
  adjustment, stated in the same line as the number.

## Output format

Summary line: gross revenue for the period, adjusted revenue, refunded/
cancelled share (against `refund.material_share_flag`), verdict.

Table:

| Metric | Gross | Adjustment | Adjusted | Confidence |
|---|---|---|---|---|
| Revenue | | | | |
| Order/subscription count | | | | |

If refund reasons were captured, a short reasons table ranked by value.

Then `What this could not see`, `Missing data`, `Approval gates` (no refund
is issued and no subscription is cancelled by this skill).

## Practical example

Illustrative period: orders originally counted as conversions in July 2026,
checked against refunds landing through 2026-08-30, inside
`refund.adjustment_window_days` of each order.

Gross counted revenue: PLN 96,000 across 240 orders. Refunded Amount sums to
PLN 8,900 across 19 of those orders. Refund share: 19/240 = 7.9%, just under
`refund.material_share_flag`: `note`, not `adjust`, so the scaling read
is not blocked, but the adjusted figure (PLN 87,100) is still reported
alongside the gross one rather than omitted.

Refund reasons captured for 14 of the 19: 9 cite "wrong size", concentrated
in one product line. `investigate_product` flagged for that product's size
chart, separate from the revenue adjustment itself, which stands at `note`.

No subscription export was supplied for this store, since it does not run
subscriptions; that section of the output is marked `not_applicable` rather
than `needs_data`, since the input genuinely does not exist for this store.

## Guardrails

- Never present the gross figure as final once a refund or cancellation
  export exists; show both numbers.
- Never estimate a subscription's lost renewal value as certain; label it
  `low` confidence and say what would confirm it (an actual missed billing
  record).
- Do not process a refund, cancel a subscription, or issue store credit.
