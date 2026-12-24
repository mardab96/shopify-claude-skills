---
name: collection-to-campaign-map-shopify
description: Maps Shopify collections to a proposed ad campaign or ad set structure, sized by live product count rather than by how the collections were organized for browsing. Use when a store's campaign structure was copied from its collection list without checking whether any collection actually has enough live inventory to carry a dedicated ad set. Boundary against siblings: this skill decides which collections deserve their own campaign versus a shared one; sales-channel-connection-check verifies the feed connection itself is healthy, and it assumes nothing about ad creative or copy.
---

# Collection To Campaign Map

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

A store's ad account has one campaign or ad set per Shopify collection
because that was the fastest way to launch, and nobody has checked whether
each collection actually has enough live products to deliver against. Use it
before a Performance Max or Shopping campaign restructure, when a new
collection is added and someone asks whether it needs its own campaign, or
when delivery on a small collection's campaign has been thin and the
question is whether the structure itself is the cause. It does not check
feed health (`sales-channel-connection-check-shopify`) and it does not judge
ad creative.

## Required input

- A Shopify Products export (Products > Export, CSV) with `Handle`, `Status`,
  and the collections each product belongs to (export a per-collection CSV
  from each collection's own page, or supply a products-to-collections
  mapping if the store has one). See `../references/shopify-exports.md`.
- The current campaign or ad set structure, pasted as a plain list mapping
  campaign name to the collection it targets, if a restructure recommendation
  is wanted rather than a collection-only read.
- Optional: Shopify Analytics "Sales by product" export, to weight the
  recommendation by which products in a thin collection actually sell.
- Without a products-to-collections mapping, this skill cannot size any
  collection and will say so rather than guessing from collection names.

## Analysis workflow

1. Build a per-collection live product count: filter to `Status = active`,
   count distinct `Handle`s per collection.
2. Flag every product belonging to zero collections and size that group
   against `collection.orphan_product_share`.
3. Compare each collection's live product count against
   `collection.min_products_for_campaign`.
4. For collections at or above the floor, propose keeping or creating a
   dedicated campaign or ad set.
5. For collections below the floor, propose grouping them: either fold into
   a broader existing collection's campaign, or combine two or more
   under-floor collections that share a clear common theme (same category,
   same price tier) into one shared ad set, and name the theme, not just "the
   leftover group".
6. If a current campaign structure was supplied, diff it against the
   proposed map: which live campaigns target a collection now below the
   floor, and which growing collections have no dedicated campaign yet.
7. If a sales export was supplied, note any collection at or above the floor
   on product count but where the majority of its sales concentrate in one
   or two SKUs; that collection can carry a campaign, but single-product
   creative may outperform a full collection ad within it.
8. Roll up: total collections, how many clear the floor, how many need
   grouping, and the orphan product share against
   `collection.orphan_product_share`.

## Decision rules

- Collection live product count at or above
  `collection.min_products_for_campaign`: `keep_or_create` a dedicated
  campaign or ad set for it.
- Collection below the floor: `group`, name the collection or theme it should
  join, never leave it as a standalone recommendation without a merge target.
- Orphan product share (zero collections) exceeds
  `collection.orphan_product_share`: reported as a catalog organization
  finding before any campaign recommendation, since those products cannot be
  targeted by ANY collection-based structure until assigned.
- Existing campaign targets a collection now below the floor: `flag`, this is
  likely the cause of thin delivery reported elsewhere, not a creative
  problem.
- No products-to-collections mapping supplied: `needs_data`, no campaign map
  is produced.

## Output format

Summary line: total collections checked, orphan product share, collections
clearing the floor versus needing grouping.

Table, one row per collection:

| Collection | Live products | vs. floor | Decision | Group with (if applicable) |
|---|---|---|---|---|

If a current structure was supplied, a second table: campaign name,
targeted collection, current product count, flag if below floor.

Then `What this could not see`, `Missing data`, `Approval gates` (no campaign,
ad set or budget is created, paused or changed by this skill).

## Practical example

Illustrative store, 9 collections, products-to-collections mapping supplied.

"Summer Dresses" carries 22 live products, above
`collection.min_products_for_campaign` (8): `keep_or_create`.

"Wide-Fit Sandals" carries 3 live products, below the floor: `group`, folded
into the broader "Sandals" collection's campaign (14 live products,
above-floor on its own) rather than left as a standalone recommendation,
since wide-fit is a subset the ads can still call out in copy without needing
its own delivery pool.

47 of 340 total exported products (13.8%) belong to zero collections, above
`collection.orphan_product_share`, so this is reported as a catalog
organization finding first: assign those 47 products to a collection before
finalizing any campaign map, since they cannot be targeted by this structure
at all yet.

The current structure supplied shows a dedicated campaign named "Wide-Fit
Sandals Campaign" targeting the 3-product collection: `flag`, likely
explanation for reported thin delivery on that campaign.

No sales export was supplied for this store, so the sales-concentration
check against `collection.min_products_for_campaign` in workflow step 7 did
not run; the output marks that check `needs_data` rather than assuming an
even spread of sales across the 22-product "Summer Dresses" collection.

## Guardrails

- Never propose a campaign for a collection below
  `collection.min_products_for_campaign` without naming a merge target.
- Never create, pause or edit a campaign, ad set or collection. Output is a
  proposed map for a human to build in the ad platform.
- State plainly when no sales data was supplied, and do not infer sales
  concentration from product count alone.
