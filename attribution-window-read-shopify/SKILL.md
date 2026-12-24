---
name: attribution-window-read-shopify
description: Reads two conversion numbers that were pulled on different attribution windows or different order-settlement timing and states whether the gap between them is explained by the window difference before either number gets called wrong. Use when someone compares a platform's 7-day click number against a 1-day click number, or against Shopify's own order timestamp, and treats the difference as a performance change. Boundary against siblings: this skill diagnoses a WINDOW mismatch specifically; purchase-event-audit diagnoses whether events fired at all, and orders-versus-ad-platform reconciles totals across platforms once windows are already aligned.
---

# Attribution Window Read

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

Two conversion figures disagree and the first thing to check, before any
tracking or pixel investigation, is whether they were even measured the same
way: same attribution window, same timezone, same definition of when an
order counts. Use it when a platform's reported conversions dropped right
after an attribution setting changed (Meta's default, or a manual account
setting), when comparing Google's data-driven attribution against Meta's
click/view windows for the same campaign, or when a Shopify order count and
a platform's purchase count are being compared without either side stating
its window. This skill does not check whether the underlying pixel fired
correctly (`purchase-event-audit-shopify`) and does not reconcile revenue
totals (`orders-versus-ad-platform-shopify`); it isolates whether a window
difference alone accounts for a gap.

## Required input

- The two figures being compared, each with its date range, attribution window,
  timezone, and attribution model stated. If either figure's window, period,
  or model is unstated, name that as the first fix needed before any read is
  possible.
- If comparing against a Shopify order count: whether it reflects `Created at`
  or a later fulfillment/payment-capture timestamp.
- Without both windows, periods, and models named, this skill will not assume a
  default; it will say what is missing and refuse to characterize the gap as
  explained or unexplained.

## Analysis workflow

1. State both date ranges, windows, timezones, and attribution models
   explicitly, including whether each is click-through, view-through, or both.
2. Compare each stated window against `attribution.platform_default_window`
   (Meta's default). A window that differs from the default was likely
   changed deliberately or inherited from an account-level setting change;
   name that possibility rather than treating the current window as always
   having been in place.
3. Where one side of the comparison is a Shopify order count, check whether
   its `Created at` timestamp was taken close to real-time, inside
   `attribution.order_settlement_lag_hours` of the comparison being run; if
   so, some orders in the tail of the range may not be reflected yet, and
   this is a settlement-lag explanation, not an attribution-window one, but
   it is checked in the same pass since both produce the same symptom
   (Shopify appears to lag the platform).
4. Before assigning a window verdict, confirm that the date ranges cover the
   same period and that the attribution models are comparable. Different
   periods or non-comparable models are `needs_data`; do not attribute their
   gap to window length alone.
5. Estimate, in plain terms, the DIRECTION a window difference should push
   the gap: a shorter window (1-day click) will always report FEWER
   conversions than a longer one (7-day click) for the same underlying
   activity, never more. If the actual gap runs the opposite direction from
   what the window difference predicts, the window is not the explanation
   and something else is.
6. If both windows are identical and the gap persists, state plainly that
   attribution window is ruled out as the cause and route the comparison to
   `purchase-event-audit-shopify` or `orders-versus-ad-platform-shopify` as
   appropriate, rather than attempting a diagnosis this skill has no data
   for.
7. If a setting change date is known (an account owner switched Meta's
   attribution setting on a specific date), split the comparison at that
   date and note that before/after figures either side of it are not
   comparable to each other without adjustment.

## Decision rules

- Windows differ and the gap direction matches what a shorter window
  predicts (fewer reported conversions): `explained_by_window`, no further
  investigation needed on this axis.
- Windows differ but the gap runs the opposite direction (the shorter-window
  figure is HIGHER): `unexplained`, window is ruled out, route to a
  measurement-integrity check instead.
- Windows are identical and a gap still exists: `not_a_window_issue`, route
  to `purchase-event-audit-shopify` (single platform) or
  `orders-versus-ad-platform-shopify` (cross-platform).
- Either figure's period, window, timezone, or attribution model was not
  stated, or the periods/models are not comparable: `needs_data`, no verdict
  produced until the comparison basis is aligned.
- Shopify-side figure pulled inside `attribution.order_settlement_lag_hours`
  of the comparison: named as a confound in the same output, not silently
  absorbed into the "explained by window" verdict.

## Output format

Summary line: both windows stated, verdict.

Table:

| Side | Figure | Window | Timezone | Model |
|---|---|---|---|---|

Then one paragraph: does the gap direction match what the window difference
predicts, and the verdict.

Then `What this could not see`, `Missing data`, `Approval gates`.

## Practical example

Illustrative made-up case, not a real account.

Store reports Meta conversions "dropped" from a prior week. Prior week's
figure was pulled under a 28-day click / 1-day view window (a custom setting
an account manager had set); this week's figure is pulled under
`attribution.platform_default_window` (7-day click / 1-day view), after the
account reverted to Meta's default during a routine account review.

Direction check: a 7-day window will always report fewer conversions than a
28-day window for the same underlying purchases, since it has less time to
attribute a click to a later purchase. The reported drop runs in that same
direction. `explained_by_window`: the "drop" is a measurement change, not a
performance change, and the output states this before any creative or
budget diagnosis is suggested.

A second comparison in the same request, Shopify orders against the same
week's Meta figure, was pulled with `Created at` inside
`attribution.order_settlement_lag_hours` of the moment the comparison was
run: flagged as a settlement-lag confound in the output, separate from the
window verdict above, since it is a different mechanism with the same
symptom.

A third figure the store mentioned, a Google Ads data-driven attribution
number for the same week, was referenced but not supplied with its own
window or model detail; against `attribution.platform_default_window`, an
unstated window cannot be checked, so that comparison is `needs_data` and no
verdict is produced for it.

## Guardrails

- Never characterize a gap as explained by attribution window without
  checking the DIRECTION the window difference predicts.
- Never assume a default window when one side did not state it; ask.
- This skill produces a diagnosis only, and changes no attribution setting
  in any platform.
