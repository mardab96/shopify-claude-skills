# Worked example: orders versus ad platform

Source data: `sample-orders-export.csv` (a Shopify Orders export, 22 rows,
period 2026-08-17 to 2026-08-23, store timezone) and
`sample-ad-platform-report.csv` (two platforms' self-reported purchase
counts for the identical period). Covers `orders-versus-ad-platform-shopify`,
run through `scripts/order_ad_reconciliation.py`.

## Reconciliation script output

```
$ python3 scripts/order_ad_reconciliation.py examples/sample-orders-export.csv examples/sample-ad-platform-report.csv
Shopify paid orders in export: 20
Unattributed (no matching platform in Source): 2
Discrepancy floor (orders.discrepancy_flag): 10%

google: reported=11 shopify_attributed=12 discrepancy=8.3% verdict=healthy
facebook: reported=7 shopify_attributed=6 discrepancy=16.7% verdict=distrust_for_budgeting
```

Of the 22 exported rows, 2 (`#1021`, `#1022`) show `Financial Status =
refunded` and are excluded from the paid count per the skill's workflow;
20 paid orders remain as the base for reconciliation.

## Reading, per `orders-versus-ad-platform-shopify`'s decision rules

**Google**: Shopify's own `Source` column attributes 12 of the 20 paid
orders to `google / cpc`. Google's own reporting for the same period claims
11 purchases. Discrepancy: |11-12| / 12 = 8.3%, within
`orders.discrepancy_flag` (10%). Verdict: `healthy`. Google's reported
number is usable for a platform-level ROAS read alongside the Shopify total.

**Facebook**: Shopify attributes 6 of the 20 paid orders to `facebook /
paid`. Facebook's own reporting claims 7 purchases for the same period.
Discrepancy: |7-6| / 6 = 16.7%, above `orders.discrepancy_flag` (10%).
Verdict: `distrust_for_budgeting`. The gap (1 order) is small in absolute
terms at this volume, which is worth stating alongside the percentage: a
16.7% discrepancy on 6 orders is a different confidence level than the same
percentage on 600, and a store this size should re-run the check on a larger
window before reallocating budget off this read alone.

**Combined platform total** (11 + 7 = 18) sits below the store's 20 paid
orders, so there is no over-claiming at the combined level; the two
per-platform discrepancies above are what carry the verdict, exactly as the
skill's decision rules specify (a combined total under or over the store
total is not itself a flag).

**Unattributed orders**: 2 of 20 paid orders (`#1005`, `#1013`, both `direct
/ none`) match neither platform's Source pattern, 10% of the period's paid
volume. Named explicitly rather than folded into either platform's
denominator, since attributing them to either platform would understate that
platform's true discrepancy.

**Recommended source of truth for the period's headline revenue**: the
Shopify total, 20 paid orders x 100.00 PLN = 2,000.00 PLN, stated as the
number that cannot double-count across the two platforms.

## What this could not see

No purchase VALUE reconciliation was run in this example beyond the flat
2,000.00 PLN Shopify total; `sample-ad-platform-report.csv` supplies a
`value` column per platform but this worked example checks count only, per
`orders-versus-ad-platform-shopify`'s decision rules, which flag on count
discrepancy first. A store running this for real should repeat the same
percentage check on `value` once the count-level discrepancy is understood.
