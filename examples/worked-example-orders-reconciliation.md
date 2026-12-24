# Worked example: orders versus ad platform

Source data: `sample-orders-export.csv` (a Shopify Orders export, 22 rows,
period 2026-08-17 to 2026-08-23, store timezone) and
`sample-ad-platform-report.csv` (two platforms' self-reported purchase
counts for the identical period). Covers `orders-versus-ad-platform-shopify`,
run through `scripts/order_ad_reconciliation.py`.

## Reconciliation script output

```
$ python3 scripts/order_ad_reconciliation.py examples/sample-orders-export.csv examples/sample-ad-platform-report.csv
Shopify distinct paid orders in export: 20
Descriptive count-gap review floor (orders.discrepancy_flag): 10%
Counts require matching period, store timezone, paid status, currency and declared attribution basis; they are not causal credit or incrementality.

google: reported=11 shopify_attributed=12 gap=-8.3% (platform lower) status=within review floor basis=Shopify Analytics Sales attributed to marketing; identical period/store timezone
facebook: reported=7 shopify_attributed=6 gap=+16.7% (platform higher) status=review basis=Shopify Analytics Sales attributed to marketing; identical period/store timezone

```

Of the 22 exported rows, 2 (`#1021`, `#1022`) show `Financial Status =
refunded` and are excluded from the paid count per the skill's workflow;
20 paid orders remain as the base for reconciliation.

## Reading this diagnostic

The platform report supplies the count from Shopify Analytics **Sales
attributed to marketing**, with the same period and store timezone stated.
The Orders export is used only to establish 20 distinct paid orders; its
`Source` values (`web`, `direct / none`, or similar sales-channel/referral
labels) are not treated as paid-ad proof.

**Google**: 11 platform-reported purchases versus 12 Shopify Analytics
attributed orders gives a -8.3% descriptive gap (platform lower), inside the
10% review floor. It is not proof the systems agree on causal credit.

**Facebook**: 7 reported purchases versus 6 Shopify Analytics attributed
orders gives a +16.7% gap (platform higher), above the review floor. Inspect
period, timezone, status, currency, attribution settings, and the exports;
this is not a budget instruction.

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
