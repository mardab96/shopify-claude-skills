---
name: merchant-center-disapproval-triage-shopify
description: Sorts a pasted Google Merchant Center diagnostics export into a fixed set of known disapproval causes, matches each to the Shopify field that actually needs editing, and states when a fix is genuinely live versus still inside the platform's own reprocessing window. Use when a feed shows disapproved or partially disapproved items and the diagnostics screen is too long to read one item at a time. Boundary against siblings: this skill triages what Google has already rejected; metafield-gap-check looks for the missing data BEFORE Google rejects anything, and product-title-rewrite-for-feed only touches titles.
---

# Merchant Center Disapproval Triage

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

Merchant Center's Diagnostics page shows a wall of disapproved or "affects
serving" items and the honest next step is not obvious from the summary
count alone. Use it right after a feed sync when disapprovals spike, when a
Shopping campaign's impressions drop and Merchant Center is the suspect, or
after a batch fix has been pushed and the question is whether it worked yet
or is still inside Google's own reprocessing window. It does not check
whether the underlying Shopify data was missing before Google ever saw it
(`metafield-gap-check-shopify` answers that, proactively, before a
disapproval happens).

## Required input

- The Merchant Center Diagnostics table, pasted as text: item identifier
  (SKU or GTIN as it appears in the feed), issue title as Google states it,
  and affected item count if the view groups by issue. See
  `../references/shopify-exports.md` for where this comes from.
- The date the diagnostics were pulled, and, if a fix was already pushed, the
  date it was pushed. Without a fix date, no reprocessing-window read can be
  made.
- Without a real diagnostics paste, this skill will not guess which
  disapproval reasons a store "probably" has from `merchant.
  top_disapproval_reasons` alone; it names that list only as a sorting
  vocabulary, not as a stand-in for real diagnostics.

## Analysis workflow

1. Parse each row into: item identifier, issue title, affected count.
2. Map each issue title to one of `merchant.top_disapproval_reasons` (missing
   GTIN, price or availability mismatch, missing return policy, image policy
   violation) where it matches; anything that does not match cleanly goes into
   an `other` bucket rather than being forced into the nearest category.
3. For each mapped category, name the Shopify field or setting that actually
   fixes it: missing GTIN maps to `Variant Barcode`; price or availability
   mismatch maps to the live Shopify price/inventory versus what synced,
   which usually means a `channel.feed_sync_lag_hours` timing issue rather
   than a data error (see step 5); missing return policy maps to the store's
   Shopify Markets or policy page settings feeding the channel app; image
   policy usually maps to the primary product image itself.
4. Roll up affected issue instances by category. Counts may overlap across
   issue groups unless item identifiers were deduplicated; prioritize the
   largest observed category, not a generic ranking.
5. For any item where a fix date was supplied, check whether
   `merchant.reprocessing_days` has elapsed since the fix. If not, the item
   is `pending_reprocess`, not still broken, and should not be treated as a
   failed fix.
6. For price or availability mismatches specifically, check whether the
   mismatch could be explained by `discount.price_mismatch_flag` (a live
   discount changing checkout price without changing the base product
   price); if the store has that context, name it, since the fix there is
   different (sync the discount, not the base price).
7. Flag any item appearing in the diagnostics with an issue title that maps
   to none of `merchant.top_disapproval_reasons` and was not resolved by the
   `other` bucket's own review; these get `needs_data` rather than a guessed
   fix.
8. If a current Products export is also supplied alongside the diagnostics,
   check the active catalog's missing-barcode share against
   `feed.missing_gtin_share`. A catalog already above that share predicts
   more missing-GTIN disapprovals arriving after this run than the current
   diagnostics snapshot shows, and is worth naming as a forward-looking risk,
   separate from the items already disapproved.

## Decision rules

- Issue maps to missing GTIN: `fix`, edit `Variant Barcode` in Shopify.
- Issue maps to price or availability mismatch, fix date supplied, less than
  `merchant.reprocessing_days` elapsed: `pending_reprocess`, not a failed
  fix.
- Issue maps to price or availability mismatch, fix date supplied, more than
  `merchant.reprocessing_days` elapsed, still showing disapproved: `escalate`,
  the fix did not take and needs a second look at the actual synced value,
  not just the Shopify admin value.
- Issue maps to missing return policy or image policy: `fix`, but flag as a
  store-level setting rather than a per-product edit, since it typically
  affects every item in the feed rather than one SKU.
- Issue title does not match any category in
  `merchant.top_disapproval_reasons`: `other`, and named explicitly rather
  than folded into the nearest-sounding category.
- Products export supplied and its missing-barcode share exceeds
  `feed.missing_gtin_share`: named as a forward-looking risk in the output,
  separate from the reactive fixes above.

## Output format

Summary line: affected issue instances (which may overlap across issue groups),
largest observed category, share `pending_reprocess`.

Table, one row per category:

| Category | Affected items | Shopify field/setting to fix | Status | Notes |
|---|---|---|---|---|

Then an `other` list: issue titles that did not map cleanly, verbatim, so a
human can classify them.

Then `What this could not see`, `Missing data`, `Approval gates` (no fix is
applied to Shopify or resubmitted to Merchant Center by this skill).

## Practical example

Illustrative diagnostics paste, 3 issue groups, pulled 2026-08-28.

"Missing required attribute [gtin]", 34 items: maps directly to missing GTIN,
`fix`, edit `Variant Barcode` for those 34 SKUs. This is the largest group and
leads the output.

"Price mismatch", 9 items, fix pushed 2026-08-27 per the store's note: only 1
day has elapsed against `merchant.reprocessing_days` (3 business days), so
these 9 are `pending_reprocess`, not re-flagged as still broken, and the
output says explicitly not to re-check before 2026-09-01 at the earliest.

"Promotional overlay on image", 2 items: does not match any category in
`merchant.top_disapproval_reasons` cleanly enough to auto-map; placed in the
`other` list verbatim for human classification rather than forced into
"image policy violation" on a guess.

## Guardrails

- Never mark an item `pending_reprocess` without a supplied fix date; absent
  a date, an unresolved item is reported as unresolved, not excused.
- Never resubmit, edit or push anything to Merchant Center or Shopify.
- Do not force an unmatched issue title into the nearest category; use
  `other` and show the verbatim text.
