---
name: product-title-rewrite-for-feed-shopify
description: Rewrites Shopify product titles so the front-loaded characters that actually survive into a Google Shopping or Meta catalog ad carry the brand, the product noun and the one differentiator that makes a shopper click. Use when a Shopify catalog was written for browsing on the storefront rather than for a shopping ad grid, when Merchant Center Ad Strength complains about titles, or when a launch adds a batch of new products with placeholder titles. Boundary against siblings: this skill rewrites the title text itself; variant-and-duplicate-audit finds where the SAME title got reused across products; metafield-gap-check finds missing structured fields, not title wording.
---

# Product Title Rewrite For Feed

All numeric thresholds cited here live in `../references/thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

A Shopify Products export has titles written for the storefront ("Classic Tee
- Soft Cotton, Made to Last"), which read fine on a product page and badly in
a Shopping ad tile. Use it before a Google Shopping or Meta catalog campaign
launch, when Merchant Center flags low Ad Strength or low title quality, when
a supplier feed dumped titles in a format the store never edited, or when a
product line grows fast and titles were typed once per SKU with no shared
pattern. It rewrites; it does not decide which products deserve a campaign
(`collection-to-campaign-map-shopify`) and it does not fix a disapproval
that already fired (`merchant-center-disapproval-triage-shopify`).

## Required input

- A Shopify Products export (Products > Export, CSV) containing at minimum
  `Handle`, `Title`, `Vendor`, `Type`, `Option1 Name`, `Option1 Value`. See
  `../references/shopify-exports.md` for the exact export path.
- Optional but improves the rewrite: `Product Category` (Google's taxonomy
  field, if mapped) and the store's brand name if it is not obviously the
  `Vendor` column.
- Without a real export, this skill will not invent product attributes,
  materials, sizes or use cases it was not given. A single pasted title with
  no catalog context gets a rewrite of that one line and an explicit note
  that no catalog-wide pattern could be checked.

## Analysis workflow

1. Group the export by `Handle` (one product, all its variant rows) and take
   the shared `Title`, `Vendor`, `Type`.
2. For each product, identify what belongs inside `feed.title_front_load_chars`:
   brand (if the store's brand is part of how shoppers search), the core
   product noun, and the ONE differentiator most likely to separate this
   product from a near-duplicate in the same catalog (material, size class,
   flavor, color family, use case). Do not front-load marketing language
   ("Best", "Amazing", "New") ahead of the noun.
3. Draft a rewritten title within `feed.title_max_chars`, front-loaded per
   step 2, with variant-specific detail (a single color or size) reserved for
   the variant-level title only where the store's feed setup supports
   per-variant titles; otherwise keep the parent title variant-agnostic and
   let the option values carry that detail through the feed.
4. Check the rewrite against every OTHER product in the same `Type` for a
   collision: two rewritten titles that would now read as identical to a
   shopper scanning a grid. A collision here defeats the whole exercise.
5. Score confidence per rewrite: `high` when the differentiator came from a
   real column (`Type`, an option value, `Product Category`), `low` when it
   had to be inferred from the free-text original title with no structured
   backing.
6. Flag any product whose original title already fits inside
   `feed.title_front_load_chars` with a clear noun and differentiator as
   `no_change_needed`, so the output does not churn titles that already work.
7. Roll up a catalog-level read: what share of the exported catalog needed a
   rewrite, and what pattern explains most of the rewrites (missing
   differentiator, marketing language up front, or truncation past
   `feed.title_max_chars`).

## Decision rules

- Original title exceeds `feed.title_max_chars`: `rewrite`, always, since
  Google Merchant Center truncates on ingestion, not just in the UI.
- Differentiator falls after `feed.title_front_load_chars`: `rewrite`, since
  the shopper never sees it in the ad tile.
- Marketing adjective occupies the first word: `rewrite`, replace with the
  product noun.
- Rewrite collides with another product's rewritten title in the same `Type`:
  `hold`, add a second differentiator (size class, pack count) before
  shipping either title.
- Differentiator inferred from free text with no structured column backing
  it: confidence `low`, and the output says which column would remove the
  guess (usually a `Type` or option value the store has not filled in).
- Title already front-loaded and within the character limit:
  `no_change_needed`.

## Output format

One table, one row per product:

| Handle | Original title | Rewritten title | Chars | Differentiator source | Confidence | Decision |
|---|---|---|---|---|---|---|

Then a short catalog read: percentage of the exported set that needed a
rewrite, and the single most common cause.

Then `What this could not see`, `Missing data`, `Approval gates` (none of
these titles are pushed anywhere by this skill; the gate is whoever edits
Shopify).

## Practical example

Illustrative export, 6 products, `Type = Running Shoe`.

Two titles, "Trailblazer Pro" and "Trailblazer Pro Max", both start with the
brand name and neither states a differentiator inside
`feed.title_front_load_chars`: a shopper scanning a grid
cannot tell them apart from the visible text alone. Rewrite: "Trailblazer Pro
Trail Running Shoe, Men's" and "Trailblazer Pro Max Trail Running Shoe, Wide
Fit, Men's", both under `feed.title_max_chars`.

One title, "New! Amazing Comfort Sneaker", leads with marketing language and
carries no differentiator at all in the source data; `Type` says only "Shoe"
and there is no option value naming a category. Rewrite is refused for this
one: the output marks it `needs_data`, names `Type` and a fit or category
option as the missing columns, and does not guess a differentiator from the
word "Comfort" alone.

Catalog read: 4 of 6 products needed a rewrite, and the dominant cause is
marketing language occupying the space `feed.title_front_load_chars` reserves
for the differentiator.

## Guardrails

- Never invent a material, size, flavor or use case not present in the
  export. A guessed differentiator is worse than a generic one, because it
  can misrepresent the product.
- Never push a rewritten title into Shopify, Merchant Center or an ad
  platform. This skill produces text for a human to paste into the Shopify
  admin.
- Mark every inferred (as opposed to column-backed) differentiator `low`
  confidence, in the row it applies to, not only in prose.
- Do not rewrite a title that is already compliant just to make the table
  look complete; use `no_change_needed`.
