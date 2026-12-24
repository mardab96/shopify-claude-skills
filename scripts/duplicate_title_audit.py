#!/usr/bin/env python3
"""Deterministic counting for variant-and-duplicate-audit-shopify.

Owner skill: variant-and-duplicate-audit-shopify. That skill produces the
classification (legitimate variant versus real duplicate listing) and the
verdict; this script produces the count, because a duplicate share eyeballed
across a few hundred rows of a Products export is the kind of arithmetic that
is wrong often enough to matter and wrong quietly.

Reads a Shopify Products export (Products > Export, CSV) and reports:
  - distinct active products (grouped by Handle)
  - groups of handles that share an identical Title (a real duplicate
    listing, since Shopify treats each Handle as its own product)
  - the share of the active catalog involved in a duplicate-listing group,
    read against `feed.duplicate_title_share` in references/shopify-thresholds.md

Run:
    python3 scripts/duplicate_title_audit.py [path/to/products.csv]

Defaults to examples/sample-products-export.csv when no path is given.
"""

from __future__ import annotations

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THRESHOLDS = ROOT / "references" / "shopify-thresholds.md"
DEFAULT_CSV = ROOT / "examples" / "sample-products-export.csv"


def parse_threshold_percent(key: str) -> float:
    """Pull a bare percentage value for `key` out of shopify-thresholds.md.

    Matches the table row format shown in shopify-thresholds.md: a bolded percentage in the second column of the row whose first column is the key.
    Raises if the key is not found, so a renamed or deleted key fails loudly
    here rather than silently falling back to a stale default.
    """
    text = THRESHOLDS.read_text(encoding="utf-8")
    pattern = rf"\|\s*`{re.escape(key)}`\s*\|\s*\*\*(\d+(?:\.\d+)?)%"
    match = re.search(pattern, text)
    if not match:
        raise ValueError(f"threshold key {key!r} not found in {THRESHOLDS}")
    return float(match.group(1))


def load_products(path: Path) -> tuple[list[dict], list[str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        return list(reader), reader.fieldnames or []


def normalized_title(title: str) -> str:
    return " ".join(title.casefold().split())


def audit(rows: list[dict]) -> dict:
    active_rows = [r for r in rows if r.get("Status", "").strip().lower() == "active"]

    # One representative row per Handle, since a multi-variant product
    # repeats its Handle and Title on every variant row.
    handle_title: dict[str, str] = {}
    title_display: dict[str, str] = {}
    for row in active_rows:
        handle = row["Handle"].strip()
        display_title = row["Title"].strip()
        title = normalized_title(display_title)
        if not handle or not title:
            continue
        if {handle.casefold(), title} <= {"total", "totals", "grand total"}:
            # The export's own sum is not a product.
            print(f"NOTE: totals row left out: {handle}", file=sys.stderr)
            continue
        handle_title.setdefault(handle, title)
        title_display.setdefault(title, display_title)

    total_active_products = len(handle_title)

    title_to_handles: dict[str, set[str]] = defaultdict(set)
    for handle, title in handle_title.items():
        title_to_handles[title].add(handle)

    duplicate_groups = {
        title_display[title]: sorted(handles)
        for title, handles in title_to_handles.items()
        if len(handles) > 1
    }
    duplicate_handles = {h for handles in duplicate_groups.values() for h in handles}
    share = (
        100.0 * len(duplicate_handles) / total_active_products
        if total_active_products
        else 0.0
    )

    return {
        "total_active_products": total_active_products,
        "duplicate_groups": duplicate_groups,
        "duplicate_handle_count": len(duplicate_handles),
        "duplicate_share_pct": share,
    }


def main() -> int:
    csv_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_CSV
    if not csv_path.exists():
        print(f"products export not found: {csv_path}")
        return 1

    rows, headers = load_products(csv_path)
    missing = {"Handle", "Title", "Status"} - set(headers)
    if missing:
        print(f"needs_data: products export lacks required column(s): {', '.join(sorted(missing))}")
        return 2
    if not rows:
        print("needs_data: products export has no product rows")
        return 2
    result = audit(rows)
    if not result["total_active_products"]:
        print("needs_data: no product row has Status active with a Handle and Title; no share was computed")
        return 2
    floor = parse_threshold_percent("feed.duplicate_title_share")

    print(f"Active products: {result['total_active_products']}")
    print(
        f"Duplicate-listing groups: {len(result['duplicate_groups'])} "
        f"({result['duplicate_handle_count']} handles, "
        f"{result['duplicate_share_pct']:.1f}% of active catalog, "
        f"floor feed.duplicate_title_share = {floor:.0f}%)"
    )
    verdict = "above floor" if result["duplicate_share_pct"] > floor else "at or under floor"
    print(f"Verdict: {verdict}")
    for title, handles in sorted(result["duplicate_groups"].items()):
        print(f"  - {title!r}: {', '.join(handles)}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
