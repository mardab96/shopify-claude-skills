---
name: variant-and-duplicate-audit-shopify
description: Counts how many products in a Shopify catalog export share an identical or near-identical feed title, and separates a legitimate variant relationship from a real duplicate-listing problem that splits reviews, ad spend and search rank across two product pages. Use when a catalog has grown through imports, supplier feeds or repeated manual entry and nobody has counted how much of it is duplicated. Boundary against siblings: this skill counts and classifies duplication across the whole exported catalog; product-title-rewrite-for-feed fixes the wording of one title at a time and does not count catalog-wide duplication.
---

# Variant And Duplicate Audit

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.
The deterministic counting for this skill runs through
`../scripts/duplicate_title_audit.py`; this skill produces the classification
and the verdict, the script produces the count.

## Use this skill when

A catalog was built by importing a supplier feed, migrating from another
platform, or years of manual entry by different people, and the same shirt or
the same accessory shows up as two or three separate Shopify products instead
of one product with variants. Use it before a feed campaign launch, when
Merchant Center or a marketing report shows more listings than the store's
own SKU count, or when a "duplicate content" flag comes back from an SEO or
feed audit. It does not rewrite any title (`product-title-rewrite-for-feed-
shopify`) and it does not check whether required structured fields are
missing (`metafield-gap-check-shopify`).

## Required input

- A Shopify Products export (Products > Export, CSV), full catalog or a
  filtered selection, with `Handle`, `Title`, `Variant SKU`, `Variant Price`,
  `Option1 Name`, `Option1 Value`, `Status`. See
  `../references/shopify-exports.md`.
- Without this export, the skill cannot count anything catalog-wide; a single
  pasted pair of titles gets a same/different read for that pair only, with
  no share-of-catalog figure.

## Analysis workflow

1. Run `../scripts/duplicate_title_audit.py` against the export to get the
   deterministic count: distinct `Title` values, how many `Handle`s share
   each `Title`, and the resulting share of the active catalog involved in a
   shared title.
2. For every group the script returns, read the SKUs and option values inside
   it. A group is a legitimate single product with variants when every row
   shares one `Handle`; it is a real duplicate-listing problem when the same
   `Title` appears under two or more DIFFERENT `Handle`s, since Shopify
   treats each `Handle` as its own product, own URL, own review thread and
   own entry in the feed.
3. Within a real duplicate-listing group, check `Variant Price` and
   `Variant SKU` across the handles. Identical SKU under two handles is a
   listing error, not a pricing or inventory difference; different SKUs
   under identical titles usually means the same physical product was
   re-listed rather than added as a variant.
4. Roll the duplicate-listing handles up against `feed.duplicate_title_share`
   to size the problem at the catalog level, not just list the pairs.
5. For each confirmed duplicate-listing group, name the lower-value handle to
   consolidate (fewer reviews, lower session count if supplied, or the more
   recently created `Handle` where creation order is inferable) and the
   surviving handle to keep.
6. Separate out near-duplicates: titles differing by one word (plural,
   punctuation, a trailing size) that the script's exact-match count would
   miss. Flag these for human review rather than auto-classifying them, since
   a near-miss can be a legitimate distinct product.
7. Exclude archived and draft rows (`Status` not `active`) from the catalog
   share calculation, and say how many rows were excluded and why.

## Decision rules

- Same `Title`, same `Handle`: not a duplicate, this is a normal
  multi-variant product. No verdict needed.
- Same `Title`, different `Handle`s, same or near-identical `Variant SKU`:
  `consolidate`, name which handle to keep using the rule in workflow step 5.
- Same `Title`, different `Handle`s, genuinely different SKUs and different
  prices: `investigate`, since this can be a legitimate bundle-versus-single
  split rather than a listing error, and this skill does not have enough
  context to call it alone.
- Share of active catalog involved in duplicate-listing groups exceeds
  `feed.duplicate_title_share`: the finding is a process problem (import or
  entry workflow), not a list of one-off fixes, and the output says so before
  the table.
- Near-duplicate titles (one word or punctuation apart) found: `needs_data`,
  route to human review, never auto-consolidate on a fuzzy match alone.

## Output format

Summary line: total active products, distinct titles, duplicate-listing
groups found, share of catalog affected (against `feed.duplicate_title_share`).

Table, one row per duplicate-listing group:

| Shared title | Handles involved | SKUs | Prices | Decision | Keep | Consolidate |
|---|---|---|---|---|---|---|

Then `What this could not see`, `Missing data`, `Approval gates` (this skill
never merges, deletes or redirects a product; consolidation is a manual
Shopify admin action taken by a person).

## Practical example

Illustrative export, 40 active products, run through
`../scripts/duplicate_title_audit.py`.

The script returns 3 duplicate-listing groups covering 7 handles, 17.5% of
the 40-product catalog, under `feed.duplicate_title_share`, so this is
reported as three specific fixes rather than a catalog-wide process finding.

One group: "Canvas Tote Bag" appears under two handles with identical
`Variant SKU` values on both. `consolidate`, keep the handle with the earlier
creation-order signal in the export, since an identical SKU under two handles
is a listing error, not a real second product.

A second pair, "Ceramic Mug" and "Ceramic Mug Set", was NOT counted as a
duplicate by the script, because the titles are not identical; this skill
flags them for human review as a near-duplicate rather than deciding on their
behalf, since "Set" changing the pack count is plausibly a real distinct
product and this skill has no pack-count column to confirm it either way:
against `feed.duplicate_title_share`, an unconfirmed near-duplicate cannot be
folded into the counted share, so this pair is `needs_data`, not `consolidate`.

## Guardrails

- Never merge, delete, redirect or unpublish a product. Every consolidation
  in the output is a recommendation for a person to execute in Shopify admin.
- Never call two products duplicates on title similarity alone without the
  script's exact-match confirmation; route the fuzzy cases to `needs_data`.
- State the excluded row count (draft, archived) plainly rather than silently
  narrowing the catalog.
