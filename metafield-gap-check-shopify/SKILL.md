---
name: metafield-gap-check-shopify
description: Reads a Shopify Products export against the structured fields a feed and a shopper both need (product type, GTIN, category mapping, and whatever the store has declared required) and reports how much of the catalog is missing them. Use when a Merchant Center feed keeps getting partial disapprovals, when a new product batch was entered fast and metafields were skipped, or before mapping a Google product category for the first time. Boundary against siblings: this skill checks whether structured DATA exists; merchant-center-disapproval-triage reads what Google already rejected because of it, and product-title-rewrite-for-feed touches only the title text.
---

# Metafield Gap Check

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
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
- For any identifier finding: Merchant Center diagnostics plus the
  manufacturer/distributor's identifier status per affected product or type
  (assigned and available, assigned but unavailable, or no assigned identifier).
  A blank Shopify barcode alone is not enough to infer a missing GTIN.
- The store's own list of required fields beyond the pack default, if any
  (a size chart metafield, a material metafield, a care-instructions field).
  Without this, the skill checks only `metafield.required_fields` from
  `../references/shopify-thresholds.md` and says explicitly that it did not check
  any store-specific field it was not told about.
- Without a real export, this skill will not estimate a gap share from a
  general impression of "the catalog is probably fine on GTINs"; it says it
  has nothing to check.

## Analysis workflow

1. Filter the export to `Status = active`, and state the excluded row count.
2. For each product (grouped by `Handle`), check `metafield.required_fields`:
   `product_type` (the `Type` column), a `custom_product_type` value from a
   dedicated column or from `Tags` only when the store supplies its tag
   convention, identifier state, and a `Product Category` value that maps to
   Google's taxonomy. A blank `Variant Barcode` is `needs_data` until the
   assigned-identifier status is supplied; never treat it as permission to
   create a GTIN.
3. Record which field is missing or unresolved per product, not just whether
   the product has a gap. A product with an assigned GTIN available but absent
   has a different fix from one confirmed to have no assigned identifier.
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
- Product has a manufacturer-assigned GTIN available but absent from the feed:
  `fix`, using the actual assigned value per affected variant; never invent,
  guess, or copy an identifier from another product.
- Product has an assigned identifier but the store cannot obtain it: `needs_data`;
  do not submit a substitute barcode.
- Product is confirmed to have no assigned identifier: no GTIN fix. Record the
  identifier state and follow the feed's applicable identifier handling; do not
  label it a universal Merchant Center failure.
- Product has a blank `Variant Barcode` without identifier status: `needs_data`,
  not `fix`.
- Identifier status unavailable for a blank-barcode product: keep it out of the
  confirmed GTIN-gap share and name it separately as `needs_data`.
- Product missing `Product Category` only, with other checkable fields present:
  `fix`, lower urgency than a confirmed available-identifier gap, since Google
  can sometimes infer a category without it but ad relevance suffers.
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

Then list the Handle and affected variant for every product that needs an
individual `fix` or identifier-status follow-up; distinguish the two.

Then `What this could not see`, `Missing data`, `Approval gates` (this skill
edits nothing in Shopify).

## Practical example

Illustrative export, 80 active products.

`Variant Barcode` is blank on 6 Candle products (7.5%). The store has not
provided manufacturer/distributor identifier status or a matching Merchant
Center diagnostic, so this is `needs_data`, not six GTIN fixes. The output asks
whether each affected variant has an assigned GTIN available, an assigned but
unavailable identifier, or no assigned identifier; it does not fabricate one.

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
