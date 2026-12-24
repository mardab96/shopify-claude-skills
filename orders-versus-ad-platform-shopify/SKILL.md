---
name: orders-versus-ad-platform-shopify
description: Reconciles Shopify's own channel-attributed order count and revenue against what each connected ad platform reports for the same window, across as many platforms as the store runs at once, and names which platform's number to trust for a budget decision. Use when Google and Meta both claim credit for more orders than Shopify recorded in total, or when a monthly report has to pick one revenue figure. Boundary against siblings: purchase-event-audit checks whether ONE platform's pixel is firing at all; this skill reconciles totals ACROSS platforms and against Shopify's own source-of-truth order count.
---

# Orders Versus Ad Platform

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.
The deterministic reconciliation math for this skill runs through
`../scripts/order_ad_reconciliation.py`; this skill produces the narrative
verdict, the script produces the arithmetic.

## Use this skill when

Two or more ad platforms each report a purchase count and, added together,
the total exceeds the orders Shopify actually recorded, which is normal (both
platforms can legitimately claim the same order) but nobody has checked how
much overlap that implies versus how much is real over-reporting. Use it at
the end of a reporting period before a budget reallocation decision, when a
platform's reported ROAS looks implausibly good against the store's own bank
deposits, or when a client asks "which number is real". It assumes
`purchase-event-audit-shopify` has already confirmed each platform's pixel is
matching at a reasonable rate; this skill's job is the cross-platform and
Shopify-total reconciliation, not the single-platform event check.

## Required input

- A Shopify Orders export (Orders > Export) for the period, with `Name`,
  `Created at`, `Financial Status`, `Total`, and `Currency`. `Source` is often
  a sales channel, not paid-ad attribution, so it is not a platform-credit
  input. See `../references/shopify-exports.md`.
- Each ad platform's reported purchase count and value for the identical
  period, with attribution window stated per platform.
- Shopify Analytics **Sales attributed to marketing** counts per platform for
  that same period and store timezone, with the exported attribution basis
  named. This is the helper's `shopify_attributed_orders` input.
- Without the Shopify Analytics attribution export, this skill can reconcile
  against the total but cannot issue a per-platform attribution verdict.
- Without a Shopify order total for the same period, this skill has nothing
  to reconcile platform numbers against and will not proceed to a verdict.

## Analysis workflow

1. Run `../scripts/order_ad_reconciliation.py` with the Orders export and a
   platform report containing platform purchases, value, the corresponding
   Shopify Analytics attributed-order count, and the declared attribution
   basis. It deduplicates paid Orders by `Name` and reports a descriptive gap;
   it does not infer causal credit, incrementality, or a budget action.
2. Confirm the same period, store timezone, paid status, currency, and
   attribution settings before reading the gap.
3. Use `orders.discrepancy_flag` only as a count-review threshold, not as a
   universal healthy/distrust verdict.
4. Without the Shopify Analytics channel count, return `needs_data` for that
   platform rather than infer paid attribution from Orders `Source`.
5. Repeat value reconciliation only where matching Shopify channel-attributed
   value and platform value are supplied; otherwise mark it `needs_data`.
6. Use Shopify's total for headline revenue because platform totals can
   overlap.

## Decision rules

- A helper count gap over `orders.discrepancy_flag`: `review`, with direction
  and absolute-order gap. It is not a budget instruction.
- A helper count gap within the floor: `within_review_floor`, not proof of
  healthy attribution.
- Without Shopify channel attribution, period/timezone alignment, or the
  exact mapping used by the helper: `needs_data` for a platform verdict.

## Output format

Summary line: Shopify total orders/revenue for the period, recommended
source of truth, platforms flagged.

Table, one row per platform, from `../scripts/order_ad_reconciliation.py`:

| Platform | Reported orders | Shopify-attributed orders | Discrepancy | vs. floor | Verdict |
|---|---|---|---|---|---|

Then `What this could not see`, `Missing data`, `Approval gates` (no budget
is moved by this skill; it names a discrepancy for a person to act on).

## Practical example

Illustrative period, 2026-08-01 to 2026-08-31. Shopify total: 512 paid
orders, PLN 187,400 revenue.

`../scripts/order_ad_reconciliation.py` run with Meta reporting 340 purchases
and Google reporting 210 purchases for the same period.

Meta: Shopify's own "Sales attributed to marketing" credits Meta with 298
orders for the period; Meta's self-report of 340 is a 14.1% discrepancy,
above `orders.discrepancy_flag`: `distrust_for_budgeting`, gap named as
42 orders.

Google: Shopify attribution credits Google with 195 orders; Google's
self-report of 210 is a 7.7% discrepancy, within the floor: `healthy`.

Combined platform total (550) exceeds Shopify's 512 total orders, which is
expected overlap and not itself flagged; the platform-level checks above are
what carried the verdict. Recommended source of truth for the month's
headline revenue: Shopify's PLN 187,400, stated as the number that cannot
double-count across platforms.

Revenue-side reconciliation (as opposed to order count) was not run in this
example, since neither platform's reported purchase VALUE was supplied
alongside its count; against `orders.discrepancy_flag`, only the count
comparison above is confirmed, and the value check is `needs_data`.

## Guardrails

- Never treat "platforms sum to more than Shopify's total" as a finding on
  its own; only a per-platform discrepancy against Shopify's own channel
  attribution is.
- Never recommend a budget shift; name the discrepancy and the recommended
  reporting source, leave the reallocation decision to a person.
- State the unattributed order share explicitly when it is large enough to
  affect the read.
