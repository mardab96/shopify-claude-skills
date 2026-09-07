#!/usr/bin/env python3
"""Deterministic reconciliation for orders-versus-ad-platform-shopify.

Owner skill: orders-versus-ad-platform-shopify. That skill produces the
narrative verdict (which platform to trust for a budget decision, whether a
discrepancy is plausible multi-touch overlap); this script produces the
arithmetic: per-platform discrepancy between what a platform reports and what
Shopify's own `Source` column attributes to it, read against
`orders.discrepancy_flag` in references/thresholds.md.

Reads:
  - a Shopify Orders export (Orders > Export, "Orders"), counting rows with
    Financial Status = paid and attributing each to a platform by matching
    the Source column against the platform name (case-insensitive substring)
  - a platform report CSV with columns: platform,purchases,value

Run:
    python3 scripts/order_ad_reconciliation.py [orders.csv] [platform_report.csv]

Defaults to the sample files under examples/ when no paths are given.
"""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THRESHOLDS = ROOT / "references" / "thresholds.md"
DEFAULT_ORDERS = ROOT / "examples" / "sample-orders-export.csv"
DEFAULT_PLATFORM_REPORT = ROOT / "examples" / "sample-ad-platform-report.csv"


def parse_threshold_percent(key: str) -> float:
    text = THRESHOLDS.read_text(encoding="utf-8")
    pattern = rf"\|\s*`{re.escape(key)}`\s*\|\s*\*\*(\d+(?:\.\d+)?)%"
    match = re.search(pattern, text)
    if not match:
        raise ValueError(f"threshold key {key!r} not found in {THRESHOLDS}")
    return float(match.group(1))


def load_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def paid_orders(rows: list[dict]) -> list[dict]:
    return [r for r in rows if r.get("Financial Status", "").strip().lower() == "paid"]


def attributed_count(rows: list[dict], platform: str) -> int:
    """Count paid orders whose Source column names this platform.

    Substring match on the platform name, case-insensitive, against Shopify's
    own `Source` column (e.g. "google / cpc", "facebook / paid"). Rows with no
    recognizable platform name (direct/none, or a source naming neither
    platform in the report) are not counted for ANY platform, and are reported
    separately as unattributed rather than folded into either count.
    """
    needle = platform.strip().lower()
    return sum(1 for r in rows if needle in r.get("Source", "").strip().lower())


def unattributed_count(rows: list[dict], platforms: list[str]) -> int:
    def matches_any(row: dict) -> bool:
        source = row.get("Source", "").strip().lower()
        return any(p.strip().lower() in source for p in platforms)

    return sum(1 for r in rows if not matches_any(r))


def reconcile(orders_rows: list[dict], platform_rows: list[dict]) -> list[dict]:
    paid = paid_orders(orders_rows)
    platforms = [r["platform"] for r in platform_rows]
    results = []
    for row in platform_rows:
        platform = row["platform"]
        reported = int(row["purchases"])
        attributed = attributed_count(paid, platform)
        if attributed == 0:
            discrepancy_pct = float("inf") if reported else 0.0
        else:
            discrepancy_pct = 100.0 * abs(reported - attributed) / attributed
        results.append(
            {
                "platform": platform,
                "reported": reported,
                "shopify_attributed": attributed,
                "discrepancy_pct": discrepancy_pct,
            }
        )
    return results


def main() -> int:
    orders_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_ORDERS
    platform_path = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_PLATFORM_REPORT

    for path in (orders_path, platform_path):
        if not path.exists():
            print(f"required file not found: {path}")
            return 1

    orders_rows = load_csv(orders_path)
    platform_rows = load_csv(platform_path)
    paid = paid_orders(orders_rows)
    floor = parse_threshold_percent("orders.discrepancy_flag")

    results = reconcile(orders_rows, platform_rows)
    platforms = [r["platform"] for r in platform_rows]
    unattributed = unattributed_count(paid, platforms)

    print(f"Shopify paid orders in export: {len(paid)}")
    print(f"Unattributed (no matching platform in Source): {unattributed}")
    print(f"Discrepancy floor (orders.discrepancy_flag): {floor:.0f}%\n")

    for r in results:
        verdict = (
            "distrust_for_budgeting" if r["discrepancy_pct"] > floor else "healthy"
        )
        pct_display = (
            "inf" if r["discrepancy_pct"] == float("inf") else f"{r['discrepancy_pct']:.1f}%"
        )
        print(
            f"{r['platform']}: reported={r['reported']} "
            f"shopify_attributed={r['shopify_attributed']} "
            f"discrepancy={pct_display} verdict={verdict}"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
