---
name: sales-channel-connection-check-shopify
description: Reads the Google & YouTube or Facebook & Instagram sales channel app's own overview screen and states whether the feed connection is genuinely healthy, using the platform's own sync timing rather than treating any gap since a change as a broken connection. Use when ad performance moved and a broken feed connection is one of the suspects. Boundary against siblings: this skill checks the CONNECTION itself; merchant-center-disapproval-triage reads what Google rejected once the feed WAS received; discount-and-promotion-sync checks a specific price/promo sync, a narrower question than overall connection health.
---

# Sales Channel Connection Check

All numeric thresholds cited here live in `../references/thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

A store's Shopping or catalog ads went quiet, or a recently added product
never shows up on the ad platform side, and the question is whether the
Shopify-to-platform connection itself is the problem before looking anywhere
else. Use it after installing or reinstalling the Google & YouTube or
Facebook & Instagram sales channel app, after a Shopify plan change or a
domain change (either of which can break a channel connection), or as a
routine health check before a launch that depends on the feed being current.
It checks the connection's own health; it does not triage what a healthy
connection went on to have rejected (`merchant-center-disapproval-triage-
shopify`) and it does not check a specific discount's sync
(`discount-and-promotion-sync-shopify`).

## Required input

- The sales channel app's own overview screen content, pasted or
  transcribed: feed status, product approval count (approved / pending /
  disapproved), and last successful sync timestamp. See
  `../references/shopify-exports.md` for exactly where this lives.
- The current active product count from a Shopify Products export, to
  compare against the channel's reported approved/pending/disapproved total.
- Without the channel's own overview data, this skill will not infer
  connection health from ad performance trends alone; a performance drop is
  consistent with many causes and this skill checks only the connection.

## Analysis workflow

1. Read the three fields in `channel.connection_health_fields`: feed status,
   product approval count, last successful sync timestamp.
2. Compute how long ago the last successful sync happened, and compare
   against `channel.feed_sync_lag_hours`.
3. Compare the channel's total product count (approved + pending +
   disapproved) against the Shopify active product count. A material gap
   here (the channel knows about noticeably fewer products than Shopify has
   active) points at a scope or filter issue in the channel app's own
   settings, not a sync timing issue.
4. If feed status itself shows an error state (not just a pending count),
   treat this separately from sync timing; an error state does not resolve
   itself by waiting out `channel.feed_sync_lag_hours`.
5. If a specific recently added or edited product is the trigger for the
   check, confirm whether enough time has passed since that edit relative to
   `channel.feed_sync_lag_hours` before treating its absence as a defect.
6. Where the store recently changed plans, domain, or reinstalled the
   channel app, name that as the most likely cause of a broken (not merely
   delayed) connection, since these are the events most associated with a
   full disconnection rather than a sync lag.
7. State the overall verdict distinctly from any individual product's status;
   a healthy connection can still show product-level disapprovals, which are
   a different skill's question once the connection itself is confirmed
   healthy.

## Decision rules

- Feed status shows an active error state: `broken`, named as the primary
  finding regardless of sync timing.
- Last successful sync is older than `channel.feed_sync_lag_hours` with no
  error state shown: `stale`, distinct from `broken`; recommend checking
  again after the lag window before escalating.
- Last successful sync is within `channel.feed_sync_lag_hours` and feed
  status shows no error: `healthy`, even if some individual products show
  disapprovals (route those to `merchant-center-disapproval-triage-shopify`).
- Channel's total product count differs materially from the Shopify active
  count: `scope_gap`, named as a channel app setting to review (collection
  filters, product type exclusions), separate from the sync-timing verdict.
- Recent plan change, domain change, or app reinstall reported: named as the
  probable trigger for any `broken` verdict found.
- Channel overview data not supplied: `needs_data`.

## Output format

Summary line: connection verdict, last sync age (against
`channel.feed_sync_lag_hours`).

Table:

| Field | Value | Threshold | Verdict |
|---|---|---|---|
| Feed status | | | |
| Last successful sync | | `channel.feed_sync_lag_hours` | |
| Channel product count vs. Shopify active count | | | |

Then `What this could not see`, `Missing data`, `Approval gates` (no
reconnection, resync or settings change is performed by this skill).

## Practical example

Store reports Shopping impressions dropped to near zero three days after a
Shopify domain change. Channel overview pasted: feed status "Action
required", last successful sync 4 days ago, 0 approved products showing
(down from 340 the week before).

Feed status showing an active error state: `broken`, named as the primary
finding. Last sync age (4 days) also exceeds `channel.feed_sync_lag_hours`
, but this is reported as a consequence of the broken state, not a
separate stale-sync verdict, since a connection actively erroring will not
resolve by waiting.

The domain change three days prior is named as the probable trigger: Google
& YouTube channel connections commonly require re-verification after a
primary domain change, and the timing lines up. The output states this as
the probable cause, not a confirmed one, since this skill has no direct
visibility into the channel app's own error detail beyond what was pasted.

The current Shopify active product count was not supplied for this store, so
the scope-gap check against `channel.connection_health_fields` in workflow
step 3 is `needs_data`; the `broken` verdict above rests on the feed status
field alone.

## Guardrails

- Never infer connection health from ad spend or impression trends alone
  without the channel's own overview data.
- Distinguish `broken` from `stale`; they call for different next actions
  and collapsing them into one "connection issue" verdict loses that.
- Do not reconnect, resync, or change any channel app setting.
