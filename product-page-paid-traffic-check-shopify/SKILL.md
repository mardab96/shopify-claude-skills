---
name: product-page-paid-traffic-check-shopify
description: Reads a PageSpeed Insights result and the visible content of a Shopify product page and states whether the page is fit to receive paid traffic, using the platform's own Core Web Vitals bands rather than a subjective "feels slow" read. Use when sending a new campaign's traffic to a product page for the first time, or when conversion rate on paid traffic is lower than organic to the same page. Boundary against siblings: this skill checks the PAGE on its own; ad-to-product-page-match checks whether the page matches a SPECIFIC ad's promise; theme-speed-and-checkout-friction goes past the product page into the cart and checkout flow.
---

# Product Page Paid Traffic Check

All numeric thresholds cited here live in `../references/shopify-thresholds.md`.
Export instructions live in `../references/shopify-exports.md`.

## Use this skill when

A campaign is about to point traffic at a specific Shopify product page for
the first time, or an existing page's paid conversion rate lags its organic
rate on the same URL, which usually means the page itself, not the audience,
is the first thing to check. Use it before launch, not after a week of spend
has already been judged against it, and any time a theme update touches
product page templates. It reads one page's own fitness; it does not compare
the page against a specific ad's claim (`ad-to-product-page-match-shopify`)
and it does not extend into the cart or checkout steps
(`theme-speed-and-checkout-friction-shopify`).

## Required input

- A PageSpeed Insights result (mobile) for the specific product page URL:
  performance score, LCP, CLS, and any listed opportunities. See
  `../references/shopify-exports.md` for where to run this.
- The visible content of the page as a paying visitor sees it above the
  fold on mobile: pasted text or a description of what appears (price,
  reviews, shipping line, images) without scrolling.
- Without a PageSpeed result, this skill will not estimate speed from a
  general theme reputation; it checks content-only signals and states
  plainly that the speed half of the check did not run.

## Analysis workflow

1. Read the PageSpeed mobile performance score against
   `pagespeed.mobile_score_floor`.
2. Read LCP against `pagespeed.lcp_seconds_floor` and CLS against
   `pagespeed.cls_floor` individually; a page can pass the blended score and
   still fail one Core Web Vital that matters more for a specific traffic
   type (a CLS failure on a page with an above-fold add-to-cart bar hurts
   more on paid traffic that lands mid-scroll from a deep link).
3. Check `product_page.trust_signal_above_fold`: is at least one of review
   count, shipping/returns line, or payment badges visible without
   scrolling, from the pasted above-fold content.
4. If PageSpeed lists specific opportunities (render-blocking resources,
   unoptimized images, unused JavaScript), note which are Shopify
   theme-editable (image sizing, app script count) versus which require a
   developer, since the fix path differs.
5. Cross-check whether a high app or script count is visible in the
   PageSpeed diagnostics (multiple third-party scripts flagged); a
   Shopify store carrying many marketing apps is a common, checkable cause
   of both LCP and CLS failures.
6. State a combined verdict: a page can be `ready` on content and `hold` on
   speed, or the reverse, and the output must not collapse the two into one
   number that hides which lever to pull first.
7. Where the page previously ran paid traffic, note (if supplied) whether
   paid conversion rate trails organic rate on the same URL, as the
   real-world signal that corroborates or contradicts the PageSpeed read.

## Decision rules

- Mobile performance score below `pagespeed.mobile_score_floor`: `hold`,
  paid traffic should not launch to this URL until the score clears the
  floor, named as the primary blocker.
- LCP exceeds `pagespeed.lcp_seconds_floor` even if the blended score
  passes: `hold` on speed specifically, name the largest content element
  PageSpeed identifies.
- CLS exceeds `pagespeed.cls_floor`: `hold` on speed specifically, name the
  likely cause if PageSpeed's diagnostics identify one (late-loading widget,
  web font swap, sticky bar).
- No trust signal visible above the fold per
  `product_page.trust_signal_above_fold`: `fix_content`, independent of the
  speed verdict.
- Page clears speed and content checks: `ready`.
- No PageSpeed result supplied: speed section `needs_data`, content section
  still evaluated and reported on its own.

## Output format

Summary line: overall verdict (`ready` / `hold` / `fix_content` / mixed,
stated plainly rather than averaged).

Table:

| Check | Value | Threshold | Verdict |
|---|---|---|---|
| Mobile performance score | | `pagespeed.mobile_score_floor` | |
| LCP | | `pagespeed.lcp_seconds_floor` | |
| CLS | | `pagespeed.cls_floor` | |
| Trust signal above fold | | `product_page.trust_signal_above_fold` | |

Then `What this could not see`, `Missing data`, `Approval gates` (this skill
edits no theme file and changes no page).

## Practical example

Illustrative made-up case, not a real account.

Product page for a hero SKU about to receive a new Meta campaign's traffic.

PageSpeed mobile score: 41, below `pagespeed.mobile_score_floor` (50). LCP:
4.1 seconds, above `pagespeed.lcp_seconds_floor` (2.5s), with PageSpeed
naming the hero product image as the largest contentful element and flagging
it as unoptimized (served at 2x the displayed size). CLS: 0.06, under
`pagespeed.cls_floor` (0.1), so CLS is not a blocker here.

Above-fold content pasted shows price and an add-to-cart button but no
review count, shipping line, or payment badge visible without scrolling:
fails `product_page.trust_signal_above_fold`.

Verdict: `hold`, two independent blockers named rather than one blended
score: resize the hero image before launch (speed), and add a trust signal
above the fold (content). The output states these as two separate fixes with
two separate owners (a theme edit and a merchandising edit), not one ticket.

No prior paid-versus-organic conversion rate comparison was supplied for
this URL, so step 7's corroboration check against the PageSpeed read is
`needs_data`; the `hold` verdict above rests on `pagespeed.mobile_score_floor`
and `product_page.trust_signal_above_fold` alone, not on a confirmed
real-world conversion gap.

## Guardrails

- Never blend speed and content into one score; a page can fail either
  independently and both fixes need to be visible.
- Never estimate a PageSpeed score from a theme's general reputation without
  a real result for this URL.
- Do not edit the theme, resize an image, or change page content. Output is
  a diagnosis for the team that owns the theme.
