# Thresholds

Single home for every number used across this pack. Skills cite this file by
key instead of restating a value. If a skill needs a number that is not here,
add it here first, then cite it.

Every entry carries a unit and a tag:

- `[platform guidance]` - stated by Shopify, Google or Meta in their own
  documentation or interface.
- `[heuristic]` - a practitioner starting point, not a platform rule.

## Every threshold is ONE number, not a range

A range is not a threshold. "10 to 20 percent" means two people applying the
same rule to the same store land in different places, both defensibly, and
neither can explain the number to a client. So every entry below states a
single default and, where the value genuinely depends on the store, the rule
for moving it.

**Use the default unless the recalibration rule fires.** When you move a
value, say in the output which one you moved, to what, and why. An
unexplained recalibration is worse than the default, because it reads as a
fact.

## Denominators

| Term | Means | Not |
|---|---|---|
| **product** | one product record in the Shopify catalog, identified by its Product ID | a variant. A product with 6 variants is one product and up to 6 items in the feed |
| **variant** | one purchasable SKU under a product, with its own price, barcode and inventory | the product it belongs to. Two variants of the same product sharing a title are not a duplicate title problem, they are the same title by design |
| **catalog** | every ACTIVE product exported from Products > Export in the period under review | the full historical export including archived and draft products, unless the skill says otherwise |
| **feed title** | the `title` field as it will reach Google or Meta through the sales channel app, after any channel-level title override | the Shopify admin product title, which can differ from the synced feed title once an override is set |
| **order** | one completed order as recorded in Shopify, counted once regardless of line item count | a checkout, a cart or a session. An abandoned checkout is not an order |
| **purchase event** | a conversion event on the ad platform's own reporting, in the SAME attribution window and SAME day range as the Shopify order count it is compared against | any conversion count pulled on a mismatched window or a different date range in the account's timezone |

## Feed and catalog

| Key | Value | Tag | Notes |
|---|---|---|---|
| `feed.title_max_chars` | **150 characters** | [platform guidance] | Google Merchant Center's documented limit on the product title attribute. A title over this is truncated on ingestion, not just in the UI. |
| `feed.title_front_load_chars` | **70 characters** | [heuristic] | What actually shows in a Shopping ad's grid tile before truncation on a typical mobile viewport. The brand, the core noun and the one differentiator (size, material, flavor) need to sit inside this window; everything after it is filler for search matching only. |
| `feed.duplicate_title_share` | **20% of active catalog** | [heuristic] | Share of products sharing an identical feed title with at least one other product before it is worth a fix pass rather than a one-off note. Below this, name the specific products and move on; above it, the finding is a naming convention problem, not a handful of products. |
| `feed.missing_gtin_share` | **10% of active catalog** | [heuristic] | Share of products whose manufacturer-assigned GTIN is known to be available but absent from the export before it is a dedicated feed-risk pass. A blank Shopify barcode alone does not establish this status; do not invent an identifier. |
| `metafield.required_fields` | **product_type, one custom_product_type value, identifier state, and a Google product category mapping** | [heuristic] | `identifier state` is: manufacturer-assigned GTIN available and supplied, assigned but unavailable to the store, or no assigned identifier confirmed. A blank Barcode is evidence to investigate, not a universal GTIN defect. Store-specific required metafields are read from what the user names as required, not assumed. |
| `metafield.gap_share_flag` | **15% of active catalog** | [heuristic] | Share of products missing one or more of `metafield.required_fields` before the gap is reported as a catalog-wide production task rather than a per-product note. |
| `collection.min_products_for_campaign` | **8 products** | [heuristic] | Minimum live product count in a collection before it can carry its own ad set or campaign without starving delivery. Below this, map the collection to a shared campaign instead of a dedicated one. |
| `collection.orphan_product_share` | **5% of active catalog** | [heuristic] | Share of active products belonging to zero collections before it is flagged. A product in no collection cannot be targeted by a collection-based campaign structure and is invisible to this pack's own campaign map. |
| `merchant.reprocessing_days` | **3 business days** | [platform guidance] | Google Merchant Center's stated window for re-reviewing a product after a disapproval is fixed and resubmitted. A fix checked for status before this window has elapsed has not failed, it has not been reprocessed yet. |
| `merchant.top_disapproval_reasons` | **missing GTIN, price or availability mismatch, missing return policy, image policy violation** | [heuristic] | The four categories this pack sorts a diagnostics export into, so the triage skill has a fixed vocabulary instead of inventing categories per run. Each of the four is a real Merchant Center disapproval reason that Google documents, but the claim that these four are the MOST FREQUENT ones on Shopify-sourced feeds is a practitioner observation and Google publishes no such ranking. Tagged heuristic for that reason. If your own diagnostics export is dominated by a fifth reason, sort against yours. |

## Measurement and purchase events

| Key | Value | Tag | Notes |
|---|---|---|---|
| `purchase.event_match_rate_floor` | **90%** | [heuristic] | Purchase events recorded by the ad platform's pixel or Conversions API, divided by completed Shopify orders in the same window, same currency and same channel. Below this floor, the gap is signal loss worth investigating before any ROAS number from that platform is trusted. |
| `purchase.value_mismatch_flag` | **5% difference** between summed order value in Shopify and summed purchase value reported by the ad platform, for orders that matched on both sides | [heuristic] | A value gap this size on already-matched orders usually means currency conversion, tax inclusion, or discount timing differs between the two systems, not that the platform under- or over-counted revenue. |
| `orders.discrepancy_flag` | **10%** | [heuristic] | Gap between orders attributed to a channel by Shopify Analytics and conversions reported by that same platform's ad account, in the same date range. Above this, reconcile before trusting either number for budget decisions. |
| `refund.adjustment_window_days` | **30 days** | [heuristic] | How far back this pack looks for refunds and subscription cancellations against orders originally counted as conversions. Most ad platforms do not automatically claw back a reported purchase when Shopify records a later refund, so a refund inside this window is a manual adjustment to make before reporting net revenue. |
| `refund.material_share_flag` | **8% of counted purchases in the period** | [heuristic] | Share of previously reported purchases that were later refunded or cancelled before the gap is large enough to change a scaling decision. Below this, note it and move on. |
| `attribution.platform_default_window` | **7-day click, 1-day view** | [platform guidance] | Meta Ads Manager's default attribution setting, recorded 2026-09-03. This is a platform default and platforms change defaults, so treat this entry as expiring: re-check it in Ads Manager before quoting it after 2026-12-03. The rule that does not expire: always state the window an export was pulled on, because comparing a 7-day click number against a 1-day click number is not a comparison. |
| `attribution.order_settlement_lag_hours` | **24 hours** | [heuristic] | Typical delay between a checkout completing and its order appearing as fully processed (payment captured, fraud check cleared) in a Shopify Orders export. A reconciliation run inside this window after checkout will read as missing orders that are not actually missing yet. |

## Product page and paid traffic

| Key | Value | Tag | Notes |
|---|---|---|---|
| `pagespeed.mobile_score_floor` | **50 out of 100** | [platform guidance] | Google PageSpeed Insights' own banding: 90 to 100 is fast, 50 to 89 needs improvement, below 50 is slow. A product page under this floor is a page paid traffic should not be sent to until fixed. |
| `pagespeed.lcp_seconds_floor` | **2.5 seconds** | [platform guidance] | Google's Core Web Vitals "good" threshold for Largest Contentful Paint. On a product page this is almost always the hero image or the price block. |
| `pagespeed.cls_floor` | **0.1** | [platform guidance] | Google's Core Web Vitals "good" threshold for Cumulative Layout Shift. Sticky add-to-cart bars and late-loading review widgets are the most common Shopify theme causes above this. |
| `product_page.trust_signal_above_fold` | **at least one of: review count, shipping/returns line, or payment badges, visible without scrolling on mobile** | [heuristic] | A cold paid-traffic visitor decides to keep reading before scrolling. A page with zero trust signal above the fold is asking a stranger to scroll on faith. |
| `checkout.abandonment_rate_flag` | **75%** | [heuristic] | Share of started checkouts (from Shopify Analytics) that do not convert to an order, above which checkout friction, not the ad or the page, is the first place to look. Shopify's own benchmark range for ecommerce generally sits high, so this floor is set deliberately high to avoid flagging normal abandonment as a defect. |
| `theme.speed_budget_seconds` | **3 seconds** | [heuristic] | Time to largest contentful paint on a 4G mobile connection, as the practical budget for a product page receiving paid traffic. Looser than `pagespeed.lcp_seconds_floor` on purpose: this key is the budget to design to, the Core Web Vitals number is the platform's own bar. |
| `checkout.paid_organic_step_gap` | **20% relative** | [heuristic] | Paid traffic trails organic at a funnel step by this relative margin before the split is prioritized; smaller differences are reported without assigning the cause. |
| `ad_to_page.message_match_minimum` | **headline claim, price or offer, and hero image subject must all match between the ad and the landing product page** | [heuristic] | The three-part check this pack runs. A page that matches on two of three still breaks the scent for a cold visitor coming from a specific ad. |

## Sales channels and promotions

| Key | Value | Tag | Notes |
|---|---|---|---|
| `channel.feed_sync_lag_hours` | **24 hours** | [heuristic] | The Google & YouTube and Facebook & Instagram sales channel apps sync product data on a rolling schedule rather than instantly, which the apps state; the 24 hour figure is a practitioner allowance, not a published sync interval, so it is tagged heuristic. A price or inventory change checked inside this window on the ad platform side has not failed to sync, it has not synced yet. Recalibrate by changing one test product's price and timing the first appearance of the new price on the channel side. |
| `channel.connection_health_fields` | **feed status, product approval count, and last successful sync timestamp** | [heuristic] | The three fields this pack reads from a sales channel app's overview screen to call a connection healthy, rather than inferring health from ad performance alone. |
| `discount.price_mismatch_flag` | **any live discount code or automatic discount whose resulting price is not reflected in the synced feed price within `channel.feed_sync_lag_hours`** | [heuristic] | Shopify Markets and app-based discounts can change the checkout price without changing the product's base price, which the feed reads. A mismatch here is a Shopify Ads / Merchant Center policy risk (price shown in the ad must match price at checkout), not just a promo tracking gap. |
| `discount.promo_window_days` | **the discount's own start and end date, plus 1 day** on each side | [heuristic] | The window this pack checks ad copy and landing pages against for stale promo messaging. The extra day covers timezone differences between the discount's configured timezone and the ad platform's reporting timezone. |

## Readout composition

| Key | Value | Tag | Notes |
|---|---|---|---|
| `readout.stale_input_days` | **7 days** | [heuristic] | An input skill's underlying export older than this when the weekly readout runs is treated as stale: the readout cites it as `stale_input` rather than folding it into a fresh verdict. |
