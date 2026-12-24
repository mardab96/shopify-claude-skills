# Changelog

## 1.0.2 - 2026-12-24

- `order_ad_reconciliation.py` now stops instead of guessing when a number has a decimal comma, such as `12,00`, or orders have a dot between thousands, such as `5.000`. Before, it read 1200 and 5. Export your file with a decimal point and no dot between thousands.

## 1.0.1 - 2026-10-12

- README install block no longer copies repo-only files into `~/.claude/skills`.
- 7 worked examples labelled as illustrative.
- Renamed: `references/thresholds.md` is now `references/shopify-thresholds.md`, because other packs ship a file with the old name and a shared install overwrote one with another. Skills, helpers, README, AGENTS and the validator cite the new name; the values are unchanged. Upgrading: before deleting a `thresholds.md` already in `~/.claude/skills/references/`, check which pack it came from (compare with each cloned pack, for example with `shasum`). Nothing here deletes it for you.
- Catalog title audit now treats missing export data as `needs_data`; order reconciliation requires named Shopify Analytics attribution evidence, not Orders `Source`, and reports only descriptive count gaps.

- 2026-12-24: both helpers leave out a `Total` row and say so. Before, it was read as one more product or one more ad platform.
- 2026-12-24: `duplicate_title_audit.py` stops with `needs_data` when no product is marked active. Before, it printed a 0% share that looked like a pass.

## 1.0.0 - 2026-09-03

Initial release. 15 Claude Skills for running a Shopify store's paid
performance marketing work: feed and catalog data, purchase measurement and
signal quality, product pages under paid traffic, and the connection between
the store and the ad accounts pointed at it.

### Added

- `product-title-rewrite-for-feed-shopify`
- `variant-and-duplicate-audit-shopify`
- `metafield-gap-check-shopify`
- `collection-to-campaign-map-shopify`
- `merchant-center-disapproval-triage-shopify`
- `purchase-event-audit-shopify`
- `orders-versus-ad-platform-shopify`
- `refund-and-subscription-adjustment-shopify`
- `attribution-window-read-shopify`
- `product-page-paid-traffic-check-shopify`
- `ad-to-product-page-match-shopify`
- `theme-speed-and-checkout-friction-shopify`
- `sales-channel-connection-check-shopify`
- `discount-and-promotion-sync-shopify`
- `weekly-shopify-readout-shopify`, the composing readout
- `references/thresholds.md`, the single home for every numeric threshold
  cited across the pack
- `references/shopify-exports.md`, where each Shopify export, diagnostics
  screen and panel this pack reads actually comes from
- `scripts/duplicate_title_audit.py`, deterministic counting for
  `variant-and-duplicate-audit-shopify`
- `scripts/order_ad_reconciliation.py`, deterministic reconciliation for
  `orders-versus-ad-platform-shopify`
- `scripts/validate-skills.py`, the structural gate for the pack
- `scripts/selftest.py`, mutation-tested against both scripts
- `examples/`, two worked examples (feed and catalog; orders reconciliation)
  built from real sample Shopify exports

### Scope

This is the first version. No thresholds have been recalibrated yet; every
value in `references/thresholds.md` is the initial default and carries its
`[platform guidance]` or `[heuristic]` tag from first writing.
