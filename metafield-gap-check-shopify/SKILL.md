---
name: metafield-gap-check-shopify
description: Reads a Shopify Products export against the structured fields a feed and a shopper both need (product type, GTIN, category mapping, and whatever the store has declared required) and reports how much of the catalog is missing them. Use when a Merchant Center feed keeps getting partial disapprovals, when a new product batch was entered fast and metafields were skipped, or before mapping a Google product category for the first time. Boundary against siblings: this skill checks whether structured DATA exists; merchant-center-disapproval-triage reads what Google already rejected because of it, and product-title-rewrite-for-feed touches only the title text.
---

# Metafield Gap Check

All numeric thresholds cited here live in `../references/thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

The store's Merchant Center feed shows a chunk of products disapproved or
flagged for missing attributes, or a new product batch went live with
`Type`, `Product Category` or `Variant Barcode` left blank because launch
pressure skipped the data-entry pass. Use it before turning on Shopping or
catalog ads for a new set of products, on a recurring cadence for a catalog
that adds SKUs weekly, or when `merchant-center-disapproval-triage-shopify`
keeps surfacing the same missing-attribute reason and the store wants to know
how deep the gap runs before fixing it product by product.

## Required input

- A Shopify Products export (Products > Export, CSV) with `Handle`, `Title`,
  `Type`, `Product Category`, `Tags`, `Variant Barcode`, `Status`. See
  `../references/shopify-exports.md`.
- The store's own list of required fields beyond the pack default, if any
  (a size chart metafield, a material metafield, a care-instructions field).
  Without this, the skill checks only `metafield.required_fields` from
  `../references/thresholds.md` and says explicitly that it did not check
  any store-specific field it was not told about.
- Without a real export, this skill will not estimate a gap share from a
  general impression of "the catalog is probably fine on GTINs"; it says it
  has nothing to check.

## Analysis workflow

1. Filter the export to `Status = active`, and state the excluded row count.
2. For each product (grouped by `Handle`), check `metafield.required_fields`:
   `product_type` (the `Type` column), a `custom_product_type` value (present
   in `Tags` or a dedicated column if the export includes one), `Variant
   Barcode` on every variant row, and a `Product Category` value that maps to
   Google's taxonomy.
3. Record which of the four is missing per product, not just whether the
   product has a gap. A product missing only `Product Category` has a
   different fix than one missing a barcode on every variant.
4. Roll up a per-field gap share across the active catalog: what percentage
   of products is missing each individual field, separately, since a single
   blended "has a gap" number hides which field to fix first.
5. Compare the combined gap share (any product missing at least one required
   field) against `metafield.gap_share_flag`.
6. If the store supplied its own required fields beyond the default, repeat
   steps 2 to 5 for those fields and report them as a separate table, since
   they are not backed by `metafield.required_fields` and should not be
   blended into the platform-relevant gap share.
7. Group products by `Type` and note which product types carry most of the
   gap. A gap concentrated in one type usually means one category's import
   template or entry workflow, not the whole catalog.

## Decision rules

- Combined gap share across `metafield.required_fields` exceeds
  `metafield.gap_share_flag`: the finding is reported as a catalog-wide
  production task, with the worst single field named first.
- Product missing `Variant Barcode` on any variant: `fix`, always, since this
  is the field most often behind a Merchant Center disapproval
  (`merchant.top_disapproval_reasons`).
- Product missing `Product Category` only, with `Type` and barcode present:
  `fix`, lower urgency than a barcode gap, since Google can sometimes infer
  a category without it but ad relevance suffers.
- Gap concentrated in one `Type` above the others: name it explicitly as a
  process finding, not a per-product list.
- Store-specific field named as required but not present as an exportable
  column: `needs_data`, name what export or metafield definition would make
  it checkable.

## Output format

Summary line: active product count, combined gap share (against
`metafield.gap_share_flag`), worst single field and its share.

Table, one row per required field:

| Field | Products missing it | Share of active catalog | Worst-affected `Type` |
|---|---|---|---|

Then, if any single product needs individual attention (e.g. missing three of
four fields), a short list of those Handles.

Then `What this could not see`, `Missing data`, `Approval gates` (this skill
edits nothing in Shopify).

## Practical example

Illustrative export, 80 active products.

`Variant Barcode` missing on 6 products (7.5%), all within `Type = Candle`,
under `metafield.gap_share_flag` on its own but concentrated entirely
in one type, so the output names "Candle" as the process finding rather than
listing six rows as unrelated one-offs.

`Product Category` missing on 14 products (17.5%) spread across four types,
above `metafield.gap_share_flag`, reported as a catalog-wide task: map
Google product categories for the uncovered types before the next feed sync.

The store named "care_instructions" as its own required metafield but the
export supplied has no column for it. That check is refused: `needs_data`,
with the note that a metafield-inclusive export (using a metafield app's own
export, since standard Products export does not include custom metafields)
is what would make it checkable.

## Guardrails

- Never assume a missing column means the field is empty in Shopify; a
  standard Products export omits custom metafields entirely; say which
  fields this pack's default export can and cannot see.
- Never blend a store-specific required field into the platform gap share
  that decision rules and `metafield.gap_share_flag` are calibrated for.
- Do not edit, tag, or bulk-update any product. Output is a list for a human
  to act on in Shopify admin or a bulk editor app.
