# Shopify exports this pack reads

Every skill in this pack works from something you paste in: a CSV export, a
diagnostics screen, or plain text copied out of a panel. Nothing in this pack
logs into your store, your Merchant Center account or your ad accounts. This
file says exactly where each export comes from and what its columns mean, so
you are not hunting for the right screen while a skill is waiting on you.

## Products export (Shopify Admin)

**Where:** Shopify Admin > Products > All products > Export > "All products"
or a filtered selection > "CSV for Excel, Numbers, or other spreadsheet
programs".

**Used by:** `product-title-rewrite-for-feed-shopify`,
`variant-and-duplicate-audit-shopify`, `metafield-gap-check-shopify`,
`collection-to-campaign-map-shopify`.

**Columns that matter to this pack:** `Handle`, `Title`, `Body (HTML)`,
`Vendor`, `Product Category`, `Type`, `Tags`, `Published`, `Option1 Name`,
`Option1 Value`, `Variant SKU`, `Variant Price`, `Variant Barcode`, `Image
Src`, `Status`. One row per variant; a product with 4 variants produces 4
rows sharing the same `Handle` and `Title`. Filter `Status = active` before
counting a catalog share, since the default export includes drafts and
archived products.

## Orders export (Shopify Admin)

**Where:** Shopify Admin > Orders > Export > choose a date range > "Orders"
(not "Orders and line items", unless a skill's `Required input` says
otherwise) > CSV.

**Used by:** `purchase-event-audit-shopify`, `orders-versus-ad-platform-shopify`,
`refund-and-subscription-adjustment-shopify`, `attribution-window-read-shopify`.

**Columns that matter to this pack:** `Name` (the order number), `Email`,
`Financial Status`, `Fulfillment Status`, `Currency`, `Subtotal`, `Total`,
`Discount Amount`, `Created at`, `Cancelled at`, `Source`, `Refunded Amount`.
`Created at` is in the store's own timezone; convert before comparing to an ad
platform export pulled in a different timezone.

## Analytics reports (Shopify Admin)

**Where:** Shopify Admin > Analytics > Reports > pick the report named in a
skill's `Required input` (commonly "Sales by product", "Sessions by
referrer", or "Sales attributed to marketing"). Each report has its own
"Export" button in the top right of the report view.

**Used by:** `collection-to-campaign-map-shopify`, `theme-speed-and-checkout-
friction-shopify` (for checkout abandonment), `weekly-shopify-readout-
shopify`.

## Merchant Center diagnostics

**Where:** Google Merchant Center > Products > Diagnostics, or the per-product
diagnostics panel. Copy the table as text, or export it where the interface
offers a download.

**Used by:** `merchant-center-disapproval-triage-shopify`.

**What to paste:** the product identifier (usually the Shopify variant SKU or
GTIN as it appears in the feed), the issue title Google shows, and the
affected item count if the diagnostics view groups by issue.

## Sales channel app overview

**Where:** Shopify Admin > Sales channels > "Google & YouTube" or "Facebook &
Instagram" > the channel's own dashboard, which shows feed status, product
approval counts and last sync time.

**Used by:** `sales-channel-connection-check-shopify`.

**What to paste:** the fields named in `channel.connection_health_fields` in
`references/shopify-thresholds.md`: feed status, product approval count, last
successful sync timestamp. A screenshot transcribed as text works as well as
a copy-paste.

## PageSpeed Insights result

**Where:** https://pagespeed.web.dev, run against a live product page URL, or
the same report exported from Google Search Console > Core Web Vitals if you
already have it there.

**Used by:** `product-page-paid-traffic-check-shopify`, `theme-speed-and-
checkout-friction-shopify`.

**What to paste:** the mobile performance score, LCP, CLS, and any
"Opportunities" or "Diagnostics" line items the tool lists.

## Ad platform reporting

**Where:** whichever ad platform is in scope, exported or copied from its own
reporting UI (Google Ads campaign report, Meta Ads Manager breakdown, or
similar). This pack never connects to an ad account directly.

**Used by:** `purchase-event-audit-shopify`, `orders-versus-ad-platform-
shopify`, `attribution-window-read-shopify`, `discount-and-promotion-sync-
shopify`.

**What to paste:** date range, attribution window setting (always state it),
reported purchases/conversions, and reported conversion value, for the same
date range as the matching Shopify export.

## Discount and promotion setup

**Where:** Shopify Admin > Discounts, for the discount's configured start
date, end date, type and value. For Shopify Markets pricing differences:
Shopify Admin > Settings > Markets > the specific market's price list.

**Used by:** `discount-and-promotion-sync-shopify`.

## What this pack will not fetch for you

No skill in this pack calls the Shopify Admin API, the Google Merchant Center
API, or any ad platform API. If an export is missing, the skill says which
input it needed and what it could not conclude without it, rather than
guessing at a plausible number.
