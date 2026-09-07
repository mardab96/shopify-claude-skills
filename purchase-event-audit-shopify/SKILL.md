---
name: purchase-event-audit-shopify
description: Matches Shopify order counts against ad platform purchase events for the same date range and states the match rate, so a store stops trusting a ROAS number before checking whether the pixel is even seeing most of the orders. Use when reported conversions look too low, too high, or just untrustworthy relative to the orders actually landing in Shopify. Boundary against siblings: this skill checks whether events fired at all; orders-versus-ad-platform checks a broader revenue and count reconciliation across multiple channels at once, and attribution-window-read checks whether a mismatched WINDOW, not a missing event, explains a gap.
---

# Purchase Event Audit

All numeric thresholds cited here live in `../references/thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

A store's reported ROAS moved and the first question should always be
whether the pixel or Conversions API is seeing the orders that actually
happened, not whether the ads got worse. Use it after a theme change, a
checkout extension update, a cookie consent banner change, or a Shopify app
install that could have broken a tracking script, and on a recurring cadence
for any account spending real budget on paid social or Google, since silent
pixel decay is common and invisible from inside the ad platform's own UI.
This skill checks whether events matched at all; it does not reconcile
multi-channel revenue totals (`orders-versus-ad-platform-shopify`) and it
does not diagnose a window mismatch specifically
(`attribution-window-read-shopify`).

## Required input

- A Shopify Orders export (Orders > Export, "Orders") for a defined date
  range, with `Name`, `Created at`, `Financial Status`, `Total`, `Currency`,
  `Source`. See `../references/shopify-exports.md`.
- The ad platform's reported purchase event count and value for the SAME date
  range, in the store's timezone, with the attribution window setting stated.
- Without both exports covering the same range in the same timezone, this
  skill will not produce a match rate; a mismatched range makes any
  percentage meaningless rather than approximately right.

## Analysis workflow

1. Filter the Shopify export to `Financial Status = paid` (or the store's
   definition of a completed order) within the date range, and count orders.
2. Subtract orders created within `attribution.order_settlement_lag_hours` of
   the range's end boundary from the comparison, since those may not have
   been fully processed when the ad platform's own count was pulled; note
   the excluded count.
3. Take the ad platform's reported purchase count for the identical range and
   the stated attribution window.
4. Compute the match rate: ad platform purchase count divided by adjusted
   Shopify order count, expressed as a percentage.
5. Compare the match rate against `purchase.event_match_rate_floor`.
6. If a match rate below the floor is found, check whether `Source` in the
   Shopify export shows an unusually high share of orders with no referrer
   or a direct/none source in the window under review; a spike there often
   correlates with a broken client-side pixel rather than a platform
   under-count, though this skill states this as a correlation to check, not
   a diagnosis.
7. Where both a purchase count AND a purchase value were supplied, separately
   check value on orders that DID match, against `purchase.
  value_mismatch_flag`, since a healthy count match can still hide a currency
  or tax-inclusion gap in reported value.
8. Name where the event is installed before naming a cause. In Shopify the
   purchase event reaches an ad platform through one of three places, and
   they fail differently: a channel app (the Google & YouTube app or the
   Facebook & Instagram app) that owns its own pixel, a custom pixel under
   Settings > Customer events built on the Web Pixels API, or, on older
   stores, a script pasted into the checkout's Additional Scripts field.
   Ask which one this store uses. A store that never migrated off Additional
   Scripts loses its purchase event when checkout extensibility is enforced
   on its plan, and that loss looks exactly like a bad week of ads. Two
   installs firing at once is the opposite defect and shows up as a match
   rate above 100 percent, not below it.
9. State the match rate, the value check (if run), which of the three
   installs the store is running, and what evidence would improve confidence
   (a Conversions API event log, if the store has one) if the count alone
   leaves the cause ambiguous.

## Decision rules

- Match rate at or above `purchase.event_match_rate_floor`: `healthy`,
  report the rate and move on; no root-cause investigation prescribed.
- Match rate below `purchase.event_match_rate_floor`: `investigate`, name the
  gap in absolute orders as well as percentage, since a store owner acts on
  the order count more readily than the rate alone.
- Value gap on matched orders exceeds `purchase.value_mismatch_flag` while
  the count match is healthy: `investigate` on value specifically, and name
  currency/tax/discount timing as the first three things to check before
  assuming under-reporting.
- Date ranges or timezones do not align between the two exports: `needs_data`,
  no match rate produced.
- Orders within `attribution.order_settlement_lag_hours` of the range
  boundary: excluded from the denominator, named explicitly, not silently
  dropped.

## Output format

Summary line: Shopify orders (adjusted), ad platform purchases, match rate
(against `purchase.event_match_rate_floor`), verdict.

Table:

| Metric | Shopify | Ad platform | Gap | Verdict |
|---|---|---|---|---|
| Order/purchase count | | | | |
| Order/purchase value | | | | |

Then `What this could not see`, `Missing data`, `Approval gates` (this skill
changes no pixel, tag or Conversions API setting).

## Practical example

Illustrative range: 2026-08-17 to 2026-08-23, store timezone.

Shopify export: 214 paid orders in range. 6 of those were created in the
final `attribution.order_settlement_lag_hours` before the range
boundary; excluded, leaving 208 in the denominator.

Ad platform (Meta, 7-day click / 1-day view per
`attribution.platform_default_window`) reports 179 purchases for the same
range.

Match rate: 179 / 208 = 86.1%, below `purchase.event_match_rate_floor`.
`investigate`, gap named as 29 orders, roughly 14% of the period's volume,
not captured by the platform's own purchase event. `Source` in the Shopify
export shows a rise in direct/none-attributed orders in the same week versus
the prior week, which is consistent with a pixel issue but is stated as a
correlation the store should check against a recent theme or app change, not
as a confirmed cause, since this skill's evidence stops at the order and
event counts.

No purchase value was supplied alongside the platform's purchase count, so
the value check against `purchase.value_mismatch_flag` in workflow step 7 is
`needs_data`; only the count-side match rate above is reported.

## Guardrails

- Never treat a below-floor match rate as proof of a specific technical
  cause; name what it is consistent with and what would confirm it.
- Never compare counts pulled on different date ranges or different
  attribution windows without flagging the mismatch first.
- Do not touch any pixel, Conversions API configuration, or ad account
  setting.
