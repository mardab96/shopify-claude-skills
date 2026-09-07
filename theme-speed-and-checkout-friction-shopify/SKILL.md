---
name: theme-speed-and-checkout-friction-shopify
description: Reads a Shopify Analytics checkout funnel report and a PageSpeed result for the cart or checkout step and states whether the store is losing paid traffic between add-to-cart and completed order for a reason the store can fix. Use when add-to-cart rate is healthy but completed-order rate lags it, and nobody has separated the theme's speed from the checkout flow's own friction. Boundary against siblings: product-page-paid-traffic-check stops at the product page; this skill picks up from add-to-cart through checkout completion.
---

# Theme Speed And Checkout Friction

All numeric thresholds cited here live in `../references/thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

Paid traffic reaches the product page and adds to cart at a reasonable rate,
but the completed-order rate downstream of that lags what organic traffic
achieves through the same funnel, which points at the cart-to-checkout path
rather than the product page or the ad itself. Use it when a Shopify
Analytics funnel report shows a specific drop-off step, after a theme update
touches the cart drawer or checkout extensions, or when
`product-page-paid-traffic-check-shopify` has already cleared the product
page and the gap is still unexplained. It does not evaluate the product page
itself, which is the earlier skill's job.

## Required input

- A Shopify Analytics checkout funnel report (sessions, added to cart,
  reached checkout, completed order), for the period and, if possible,
  segmented by paid versus organic traffic. See
  `../references/shopify-exports.md`.
- A PageSpeed Insights result for the cart page or checkout step if the
  theme renders a custom cart page (native Shopify Checkout itself is not
  independently measurable by PageSpeed; note this limitation rather than
  working around it).
- Without a funnel report, this skill cannot locate WHICH step is losing
  visitors and will not guess which one from a single completed-order rate
  alone.

## Analysis workflow

1. Read the funnel report step by step: sessions to add-to-cart, add-to-cart
   to reached-checkout, reached-checkout to completed-order. Compute the
   rate at each step.
2. Compute cart abandonment specifically: started checkouts that did not
   convert to an order, against `checkout.abandonment_rate_flag`.
3. If the report is segmented by paid versus organic, compare the same
   step-by-step rates between the two; a step where paid trails organic by a
   wide margin is more informative than the blended rate alone.
4. If a PageSpeed result for the cart step was supplied, check it against
   `theme.speed_budget_seconds`, which is a looser, practical budget than
   the strict Core Web Vitals floor used earlier in the funnel, since a
   returning-to-cart visitor has already committed more than a first-time
   product page visitor and tolerates a little more load time before
   abandoning.
5. Where checkout itself (not a custom cart page) is the step losing
   visitors, note that Shopify's own checkout is not directly theme-editable
   outside Shopify Plus, and the fix path shifts to payment methods offered
   (is Shop Pay or another express option enabled), shipping cost surprise
   at checkout, or required account creation, none of which this skill can
   see from a funnel report alone; name these as the checked-for-plausibility
   candidates rather than confirmed causes.
6. Roll up a single named bottleneck step, not a list of every step's rate,
   since a store acting on this needs one place to look first.
7. State whether the same step showed the same rate in the prior comparable
   period, if supplied, to separate a persistent friction point from a
   recent regression.

## Decision rules

- Cart abandonment (started checkout, no order) exceeds
  `checkout.abandonment_rate_flag`: `investigate_checkout`, name it as the
  bottleneck step.
- Cart-step PageSpeed result exceeds `theme.speed_budget_seconds`:
  `fix_speed`, independent of the abandonment-rate verdict, since a slow
  cart and a high-friction checkout are different problems that can
  co-occur.
- Paid-traffic rate at a given step trails organic by a wide, clearly stated
  margin in the same report: named explicitly as the step to prioritize,
  since a universal problem (same rate for both) points at the theme or
  checkout config, while a paid-only gap points at audience quality or
  ad-to-page mismatch instead.
- No funnel report supplied: `needs_data`, no bottleneck named.
- Bottleneck traced to native Shopify Checkout rather than a custom cart
  page: named as `checkout_config`, with candidate causes listed as
  unconfirmed plausibilities, not diagnosed causes.

## Output format

Summary line: named bottleneck step, its rate, verdict.

Table:

| Step | Sessions | Rate | vs. prior period | vs. paid/organic split |
|---|---|---|---|---|

Then, if a cart-page PageSpeed result was supplied, its score against
`theme.speed_budget_seconds`.

Then `What this could not see`, `Missing data`, `Approval gates` (no theme
file, checkout setting or payment method is changed by this skill).

## Practical example

Funnel report, one week, paid traffic segment: 1,200 sessions, 310
add-to-cart (25.8%), 298 reached checkout (96.1% of add-to-cart), 71
completed orders (23.8% of reached-checkout).

Cart abandonment: (298-71)/298 = 76.2%, above the flag set in
`checkout.abandonment_rate_flag`: `investigate_checkout`, named as the bottleneck, not the earlier
add-to-cart step, which is healthy relative to the organic segment supplied
in the same report (organic add-to-cart rate: 24.9%, close enough not to flag).

No custom cart page PageSpeed result was supplied, since this store uses
Shopify's native cart drawer with checkout handled entirely by Shopify
Checkout; that section is marked `not_applicable` rather than `needs_data`,
and the output lists express payment method availability and shipping-cost
visibility as the two checkout-config candidates worth a manual look, stated
as unconfirmed plausibilities since this skill has no data source that would
confirm either.

## Guardrails

- Never name a bottleneck step without a funnel report showing step-by-step
  rates.
- Never present a checkout-config candidate cause as confirmed; this skill
  has no visibility into Shopify Checkout's own configuration.
- Do not change any theme file, checkout setting, or payment method.
