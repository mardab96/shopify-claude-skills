# Changelog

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
