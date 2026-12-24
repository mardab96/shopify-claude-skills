---
name: weekly-shopify-readout-shopify
description: Composes the other 14 skills' findings into one weekly readout naming what to fix in the feed, what to trust or distrust in reported numbers, and what to check on the product page, without re-deriving any verdict itself. Use when a recurring weekly cadence is due for a Shopify store running paid traffic, or before a client or team meeting that needs one summary instead of fourteen separate outputs. Boundary against siblings: this is the only skill in the pack that composes; every other skill in this pack produces its own standalone verdict and this one never overrides them.
---

# The Weekly Shopify Readout

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
This skill composes the outputs of the other 14 skills in this pack; it does
not run its own analysis workflow against a raw export.

## Use this skill when

A store running paid traffic through Shopify wants one weekly summary
instead of reading fourteen separate skill outputs, or a client meeting needs
a single page naming what changed, what to fix, and what number to trust
this week. Use it after running at least one of the other 14 skills for the
period, on a fixed weekly cadence once the pack is in regular use, or when
preparing a status update that needs to state plainly which inputs were
checked and which were not run this week. It never re-derives a verdict any
other skill already produced; if an input skill was not run, this readout
says so rather than filling the gap with its own read of the raw export.

## Required input

- The outputs (verdict tables, summary lines) of whichever of the other 14
  skills were run this week. At minimum one; the readout is honest about
  which of the 14 it is missing.
- The date each input skill's underlying export was pulled, to check against
  `readout.stale_input_days`.
- Without at least one completed skill output, this skill has nothing to
  compose and will not produce a readout from raw exports directly; route
  the raw export to the specific skill that owns it first.

## Analysis workflow

1. List which of the 14 skills were run this week, and for each, the date
   its underlying export was pulled.
2. For any input skill's export older than `readout.stale_input_days`, mark
   that section `stale_input` in the readout rather than presenting it as a
   fresh weekly finding.
3. Pull forward each run skill's own verdict and confidence label verbatim;
   do not soften, strengthen, or reinterpret a verdict in the act of
   summarizing it.
4. Group findings into four sections matching the pack's own structure: feed
   and catalog (skills 1 to 5), measurement (skills 6 to 9), product page
   (skills 10 to 12), and channel connections (skills 13 to 14).
5. Within each section, lead with anything carrying a `policy_risk`, `broken`,
   `distrust_for_budgeting`, or `hold` verdict from an input skill; these are
   the items with a deadline-shaped cost (an ad running on a price checkout
   will not honor, a feed connection actively erroring) and belong first
   regardless of section.
6. Name which of the 14 skills were NOT run this week, as a short list, so
   the reader knows what this readout cannot speak to, rather than reading
   silence as "nothing wrong there".
7. Close with one paragraph in plain language naming the single highest-
   priority action for the week, drawn from the highest-severity verdict
   pulled forward in step 5, not a new judgement invented for the readout.

## Decision rules

- An input skill's verdict is pulled forward exactly as that skill stated it,
  confidence label included; this readout may not upgrade a `low` confidence
  finding to a stated fact.
- Input skill's export older than `readout.stale_input_days`: section marked
  `stale_input`, not silently treated as current.
- Any `policy_risk`, `broken`, `distrust_for_budgeting`, or `hold` verdict from
  an input skill: leads the readout, regardless of which section it came from.
- A skill not run this week: named in the "not run" list; this readout never
  substitutes its own analysis for a skill that was not run.
- Two input skills' findings conflict (for example, `sales-channel-
  connection-check-shopify` says `healthy` while `merchant-center-
  disapproval-triage-shopify` shows a fresh spike): both are reported, the
  conflict named explicitly, and this readout does not pick one over the
  other without new evidence.

## Output format

One paragraph: the week's single highest-priority action.

Then four sections (feed and catalog, measurement, product page, channel
connections), each a short table pulling forward: skill name, verdict,
confidence, one-line finding.

Then a short list: skills not run this week.

Then `What this could not see`, `Missing data`, `Approval gates` (this
readout changes nothing directly; every action it names was already
scoped as a human action by the skill that found it).

## Practical example

Illustrative made-up case, not a real account.

Week of 2026-08-24 to 2026-08-30. Four of the 14 input skills were run:
`merchant-center-disapproval-triage-shopify` (found 34 items missing GTIN,
`fix`), `purchase-event-audit-shopify` (86.1% match rate, `investigate`,
below `purchase.event_match_rate_floor`), `discount-and-promotion-sync-
shopify` (found a promo running 2 days past its configured end date,
`policy_risk`), and `variant-and-duplicate-audit-shopify` (17.5% of catalog
in duplicate-listing groups, under `feed.duplicate_title_share`, three
specific fixes named).

Highest-priority action for the week: the expired promo still showing a
discounted price is the `policy_risk` verdict and leads the readout ahead of
the GTIN gap and the measurement gap, since it is actively misrepresenting
price to every visitor landing on the affected ad right now.

Ten of the 14 skills were not run this week, named explicitly in the "not
run" list, including `product-page-paid-traffic-check-shopify` and
`theme-speed-and-checkout-friction-shopify`; the readout states plainly that
it cannot speak to page speed or checkout friction this week, rather than
implying those are fine because nothing was said about them.

## Guardrails

- Never re-derive a verdict from a raw export inside this skill; every
  finding traces to one of the other 14 skills' own output.
- Never let a "not run" skill's silence read as a clean bill of health; name
  it.
- Never resolve a conflict between two input skills' findings by picking one
  silently; state the conflict.
