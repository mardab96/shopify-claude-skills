# Worked example: feed and catalog

Source data: `sample-products-export.csv`, a Shopify Products export
(Products > Export, CSV), 13 rows, 11 handles, 1 draft product excluded.
Covers `variant-and-duplicate-audit-shopify`, `metafield-gap-check-shopify`
and `product-title-rewrite-for-feed-shopify`.

## Duplicate audit (`scripts/duplicate_title_audit.py`)

```
$ python3 scripts/duplicate_title_audit.py examples/sample-products-export.csv
Active products: 10
Duplicate-listing groups: 1 (2 handles, 20.0% of active catalog, floor feed.duplicate_title_share = 20%)
Verdict: at or under floor
  - 'Canvas Tote Bag': canvas-tote-bag-1, canvas-tote-bag-2
```

Reading, per `variant-and-duplicate-audit-shopify`'s decision rules: the
`Canvas Tote Bag` group has two different handles sharing an identical
`Variant SKU` (`TOTE-NAT-01`) and identical price, which is a listing error,
not a legitimate variant relationship (`Handle`s are always different
products in Shopify). `consolidate`, keep `canvas-tote-bag-1` (it carries the
`Product Category` value; `canvas-tote-bag-2` does not), fold the other in.

`Ceramic Mug` and `Ceramic Mug Set` are NOT counted by the script, since
their titles are not identical. Per the skill's guardrails this is routed to
human review as a near-duplicate rather than auto-consolidated: `Set of 4`
could plausibly be a real distinct product, and the export has no pack-count
column to confirm it either way.

The 20.0% duplicate share sits exactly at `feed.duplicate_title_share` (20%),
so the decision rule's "exceeds" condition is not met; this is reported as
one specific fix, not a catalog-wide process finding.

## Metafield gap check

`metafield.required_fields`: `product_type`, a `custom_product_type` value,
`Variant Barcode`, `Product Category`. Checked against the 10 active
products:

| Field | Missing | Share | Worst `Type` |
|---|---|---|---|
| Variant Barcode | 5 of 10 | 50.0% | Candle (2 of 3 missing) |
| Product Category | 6 of 10 | 60.0% | Candle (3 of 3 missing) |

Both exceed `metafield.gap_share_flag` (15%). The worst-affected type is
`Candle`: all three candle products are missing `Product Category`, and two
of three are missing `Variant Barcode`. Reported as a process finding on the
Candle line's entry workflow, not three unrelated one-off edits.

`trailblazer-pro-max` is also missing both fields; named individually since
it sits outside the Candle cluster and would otherwise be lost inside the
per-field roll-up.

## Title rewrite (`product-title-rewrite-for-feed-shopify`)

| Handle | Original title | Rewritten title | Confidence | Decision |
|---|---|---|---|---|
| candle-lavender | New! Amazing Comfort Candle | *(refused)* | n/a | `needs_data`, `Type` says only "Candle" with no scent or size column feed can front-load beyond what `Option1 Value` (Lavender) already carries; leading word "New!" is marketing language, not a differentiator, but no structured column supplies a replacement |
| candle-sandalwood | Sandalwood Candle | Sandalwood Scented Candle | `low` | `rewrite`, differentiator ("Scented") is inferred from `Type` = "Candle" rather than backed by a dedicated column, so confidence is `low`; a wax-type or size column would raise it to `high` |
| trailblazer-pro-max | Trailblazer Pro Max | Trailblazer Pro Max Trail Running Shoe, Wide Fit | `high` | `rewrite`, differentiator ("Trail Running Shoe", "Wide Fit") comes from `Type` and a plausible option value pattern shared with `trailblazer-pro`; both fit inside `feed.title_front_load_chars` (70 characters) |

The candle-lavender row shows the refusal this pack's own validator checks
for in every skill's practical example: a title with no structured
differentiator available gets `needs_data`, not an invented material.
