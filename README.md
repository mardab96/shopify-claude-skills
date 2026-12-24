# 15 Claude Skills for Shopify

Full guide: [15 Claude Skills for Shopify](https://adlume.co/blog/shopify-claude-skills/) on the AdLume blog.

A pack of 15 production-ready Claude Skills for running a Shopify store's
performance marketing work: the product data feeding a Shopping or catalog
campaign, whether the purchases reported by an ad platform can be trusted,
whether a product page is fit to receive paid traffic, and whether the store
and the ad accounts pointed at it are actually still connected the way
everyone assumes.

This is not a general ecommerce pack. Every skill names a real Shopify
object: variants, metafields, collections, tags, Online Store 2.0 templates,
the Google & YouTube and Facebook & Instagram sales channel apps, Shopify
Markets, Shopify Flow, Products/Orders exports, Shopify Analytics reports,
discount codes, Shop Pay, checkout. None of it reads the same on WooCommerce
or Magento.

None of the 15 skills log into your store, your Merchant Center account or
your ad accounts. They read exports and pasted diagnostics you already have
and hand you a decision.

## What is inside

### Feed and catalog data

| # | Skill | Folder | What it answers |
|---|---|---|---|
| 1 | Product title rewrite for feed | `product-title-rewrite-for-feed-shopify` | What should this product's feed title actually say, inside the characters a shopper sees before truncation? |
| 2 | Variant and duplicate audit | `variant-and-duplicate-audit-shopify` | How much of this catalog is the same product listed twice under two different Shopify Handles? |
| 3 | Metafield gap check | `metafield-gap-check-shopify` | Which products are missing the structured data a feed needs before Google ever gets to judge the ad? |
| 4 | Collection to campaign map | `collection-to-campaign-map-shopify` | Which collections actually have enough live inventory to carry a dedicated campaign? |
| 5 | Merchant Center disapproval triage | `merchant-center-disapproval-triage-shopify` | Of everything Merchant Center just disapproved, what is the single highest-volume cause and which Shopify field fixes it? |

### Purchase measurement and signal quality

| # | Skill | Folder | What it answers |
|---|---|---|---|
| 6 | Purchase event audit | `purchase-event-audit-shopify` | Is the pixel or Conversions API even seeing most of the orders Shopify actually recorded? |
| 7 | Orders versus ad platform | `orders-versus-ad-platform-shopify` | Two platforms both claim credit for more orders than Shopify recorded. Which number is real? |
| 8 | Refund and subscription adjustment | `refund-and-subscription-adjustment-shopify` | How much of last month's reported revenue came back as a refund or a cancelled subscription? |
| 9 | Attribution window read | `attribution-window-read-shopify` | Did conversions actually drop, or did someone just compare a 7-day window against a 28-day one? |

### Product page under paid traffic

| # | Skill | Folder | What it answers |
|---|---|---|---|
| 10 | Product page paid traffic check | `product-page-paid-traffic-check-shopify` | Is this specific product page fit to receive paid traffic, by Google's own Core Web Vitals bands? |
| 11 | Ad to product page match | `ad-to-product-page-match-shopify` | Does the page a specific ad links to actually deliver the headline, price and image the ad promised? |
| 12 | Theme speed and checkout friction | `theme-speed-and-checkout-friction-shopify` | Add-to-cart is healthy. Where between cart and completed order is the store actually losing paid traffic? |

### Store and ad accounts

| # | Skill | Folder | What it answers |
|---|---|---|---|
| 13 | Sales channel connection check | `sales-channel-connection-check-shopify` | Is the Google & YouTube or Facebook & Instagram feed connection genuinely healthy, or just delayed? |
| 14 | Discount and promotion sync | `discount-and-promotion-sync-shopify` | Is the ad still promising a price checkout will not actually honor? |

### Orchestrator

| # | Skill | Folder | What it answers |
|---|---|---|---|
| 15 | The Weekly Shopify Readout | `weekly-shopify-readout-shopify` | Across whichever of the other 14 skills ran this week, what is the one thing to fix first? |

## Where to start

Run `variant-and-duplicate-audit-shopify` first on any store you have
inherited. A catalog built through imports, migrations or fast manual entry
almost always has the same product listed under two Handles somewhere, and
every feed-side skill after it gives a cleaner answer once that is known.

After that: `metafield-gap-check-shopify` to see how much of the catalog is
missing what a feed needs, then `merchant-center-disapproval-triage-shopify`
if disapprovals are already live.

If reported ROAS looks wrong before anything else, start at
`purchase-event-audit-shopify` rather than a budget change. The most common
expensive mistake in Shopify paid media is reallocating budget off a number
the pixel never actually measured correctly.

## How to install

### You do not need Claude Code

**Every skill is a markdown file and a markdown file is a prompt.** Open any
`SKILL.md` on GitHub, copy the whole thing, paste it into Claude, ChatGPT or
whatever you already use, then paste your Shopify export underneath. That is
most of the value with none of the setup.

The two Python scripts genuinely need a terminal, and only two of the 15
skills call them.

### Claude Code, for the full install

```bash
git clone https://github.com/mardab96/shopify-claude-skills.git
mkdir -p ~/.claude/skills/scripts
cp -r shopify-claude-skills/*-shopify \
      shopify-claude-skills/references \
      shopify-claude-skills/examples \
      ~/.claude/skills/
cp shopify-claude-skills/scripts/duplicate_title_audit.py \
   shopify-claude-skills/scripts/order_ad_reconciliation.py \
   ~/.claude/skills/scripts/
```

`*-shopify` with no trailing slash matters on macOS: `*-shopify/` in a `cp
-r` glob flattens every skill's `SKILL.md` into one file instead of copying
15 separate folders.

Three of those blocks are not optional, and it is worth knowing why:

- `references` holds every number the skills cite. Without it the thresholds
  do not resolve, and the skills fall back to inventing values, which is the
  exact failure this pack exists to prevent.
- `scripts` holds the two helpers (`duplicate_title_audit.py`,
  `order_ad_reconciliation.py`) that two skills call. The self-test and the
  validator stay in the cloned folder, because other packs ship files with the
  same names.
- `examples` holds the sample exports the worked examples run against, and
  the relative paths the skills cite resolve against it as a sibling folder.

`AGENTS.md` stays in the cloned repo as the contributor guide. The rules a skill
needs at run time, including the rule that a live discount past its window is
the highest-priority finding in the pack, are written inside the skills.

Start a new Claude Code session afterwards. Skills activate on their own
when the conversation matches their description.

**Upgrading from an earlier install.** This version renames `references/thresholds.md` to `references/shopify-thresholds.md`. Several packs in this series used the plain name, and a shared `~/.claude/skills/references/` kept whichever pack was installed last. The `cp` commands above add the new file and remove nothing, so an older `~/.claude/skills/references/thresholds.md` stays in place. Do not delete it blindly: it may belong to another pack or be your own edit.

1. Hash the installed file: `shasum -a 256 ~/.claude/skills/references/thresholds.md`.
2. Hash this pack's earlier copy from the repo history: `git -C shopify-claude-skills show $(git -C shopify-claude-skills rev-list -1 HEAD -- references/thresholds.md)~1:references/thresholds.md | shasum -a 256`.
3. Same hash: it is this pack's earlier file and this pack no longer cites it, so you may delete it by hand. Different hash, or you edited it: keep it, or move it to a backup folder.

### Other clients

Any client that reads `SKILL.md` files works. Point it at the cloned folder,
keeping `references/` and `scripts/` as siblings of the skill folders.

## How thresholds work

Every number in this pack lives in exactly one place:
`references/shopify-thresholds.md`. Skills cite it by key rather than restating the
value, so a threshold cannot drift between two skills that both depend on
it. The pack validator fails the build if a skill restates a pinned value
instead of citing its key.

Each entry is tagged:

- `[platform guidance]` - stated by Shopify, Google or Meta in their own
  documentation or interface.
- `[heuristic]` - a practitioner starting point. Recalibrate against the
  store's own history, and say which one you moved and why.

Most of the numbers here are `[heuristic]`, and that is the honest label.
Shopify, Google and Meta publish very little about what counts as a
"healthy" duplicate-title share or a "material" refund rate, which is
exactly why so much of this kind of advice gets stated with more confidence
than anyone has actually earned.

## The rules that do the most work

**A live discount past its window outranks everything else.**
`discount.price_mismatch_flag`. An ad or feed showing a price checkout will
not actually charge is a policy risk and a trust problem the moment it goes
live, not a cosmetic sync delay, and `the-weekly-shopify-readout-shopify`
leads with it regardless of which section it came from.

**Stale is not broken.** `channel.feed_sync_lag_hours` versus a genuine
`broken` connection state in `sales-channel-connection-check-shopify`. A
product missing from a feed inside the normal sync window has not failed
the same way a feed actively throwing an error has, and treating both the
same way sends someone reconnecting an app that only needed to wait.

**A duplicate listing is not a variant.** Two Shopify Handles sharing an
identical title split reviews, ad spend and search rank across two separate
product pages; a product with real variants shares one Handle.
`feed.duplicate_title_share` reads only the former.

**A discrepancy and a window mismatch are different diagnoses.** Two
conversion figures disagreeing because they were pulled on different
attribution windows is not evidence either platform over- or
under-reported; `attribution-window-read-shopify` rules that out first,
before `orders-versus-ad-platform-shopify` calls a gap real.

## What it is calibrated for

Written for a Shopify store already running paid social and/or Google
Shopping, checked weekly against real exports. Two places worth stating
because a threshold applied outside its band is worse than no threshold:

- **Very high SKU count catalogs** (hundreds to thousands of products). Feed
  and catalog work (skills 1-5) carries proportionally more weight here,
  since a duplicate-listing or metafield gap compounds in a way a
  20-product catalog never surfaces.
- **Subscription and repeat-purchase stores.**
  `refund-and-subscription-adjustment-shopify` matters more here than for a
  single-purchase store, since a cancelled renewal weeks out is invisible to
  any pixel or platform report pulled at the time of the original sale.

## What these skills will not do

- They will not log into your Shopify admin, Merchant Center account, or any
  ad account.
- They will not push a rewritten title, a consolidated listing, or a filled-
  in metafield back into Shopify. Every recommendation is a decision for a
  person with admin access this pack was never given.
- They will not invent a differentiator, a material, or a category for a
  product title rewrite that the export does not actually support.
- They will not call a discrepancy real before checking whether an
  attribution window mismatch explains it first.

## Running the gates yourself

Run these from inside the cloned folder. The install commands above do not copy
them into `~/.claude/skills/`, because other packs ship files with the same names.

```bash
cd shopify-claude-skills
python3 scripts/validate-skills.py   # structure, unique triggers, threshold citations
python3 scripts/selftest.py          # scripts, thresholds and worked examples agree
```

`selftest.py` earns its name by testing things a script cannot test about
itself. It recomputes `duplicate_title_audit.py`'s duplicate-share
arithmetic with a different grouping route and asserts the two agree. It
recomputes `order_ad_reconciliation.py`'s per-platform discrepancy with a
ratio formula instead of the script's difference formula and asserts they
land on the same figure. It re-parses `references/shopify-thresholds.md`
independently of both scripts and asserts they resolved the same values, so
a number changed there turns the suite red instead of silently changing the
code and its test together. It asserts every transcript line quoted in
`examples/worked-example-feed-and-catalog.md` and
`examples/worked-example-orders-reconciliation.md` is a line the scripts
really print today, and it asserts the refusal paths refuse: a missing
input file must exit non-zero and say why, because a silent empty result
reads as good news.

Both scripts' core arithmetic has been checked by mutation: each was broken
on a working copy, `selftest.py` was confirmed to go red, and the working
copy was restored. A gate never seen to fail is not known to be a gate.

Two things the gates do NOT do, said here rather than discovered later. They
cannot judge whether a worked example obeys its own skill's decision rules,
only that it is well-formed and cites a real threshold key. And the
value-restatement check exempts `README.md`, `CHANGELOG.md` and `examples/`,
for reasons written next to the exemption in `scripts/validate-skills.py`:
those three teach by putting a real number next to the rule it satisfies,
which is the opposite of what the rest of the pack enforces.

## Licence

MIT. Use them, change them, ship them inside your own process.
