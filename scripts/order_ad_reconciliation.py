#!/usr/bin/env python3
"""Compare platform-reported purchases with supplied Shopify channel attribution.

The Shopify Orders ``Source`` field is commonly a sales channel (for example
web or POS), not proof that paid Google or Meta caused an order. This helper
therefore uses Orders only to count distinct paid orders by ``Name``. A
platform report must separately carry the count from Shopify Analytics' *Sales
attributed to marketing* export for the identical period and store timezone.

Required Orders columns: ``Name`` and ``Financial Status``. Required platform
report columns: ``platform``, ``purchases``, ``value``,
``shopify_attributed_orders``, and ``attribution_basis``. The basis must name
the supplied Shopify attribution export; this script reports a descriptive
count gap, never causal credit, incrementality, or a budget action.

Run:
    python3 scripts/order_ad_reconciliation.py [orders.csv] [platform_report.csv]
"""

from __future__ import annotations

import csv
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
THRESHOLDS = ROOT / "references" / "shopify-thresholds.md"
DEFAULT_ORDERS = ROOT / "examples" / "sample-orders-export.csv"
DEFAULT_PLATFORM_REPORT = ROOT / "examples" / "sample-ad-platform-report.csv"


def parse_threshold_percent(key: str) -> float:
    text = THRESHOLDS.read_text(encoding="utf-8")
    match = re.search(rf"\|\s*`{re.escape(key)}`\s*\|\s*\*\*(\d+(?:\.\d+)?)%", text)
    if not match:
        raise ValueError(f"threshold key {key!r} not found in {THRESHOLDS}")
    return float(match.group(1))


def load_csv(path: Path) -> tuple[list[dict[str, str]], list[str]]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        return list(reader), reader.fieldnames or []


def require_columns(headers: list[str], required: set[str], label: str) -> None:
    missing = required - set(headers)
    if missing:
        raise ValueError(f"{label} lacks required column(s): {', '.join(sorted(missing))}")


def number(value: str | None, field: str, row_number: int, whole: bool = False) -> float:
    text = (value or "").strip()
    if re.search(r"\..*,|,(?!\d{3}(?!\d))[^,]*$", text) or (
        whole and re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+", text)
    ):
        raise ValueError(
            f"platform row {row_number}: {field} {text} uses a decimal comma or a dot between "
            "thousands; export it as 1234.56"
        )
    text = text.replace(",", "")
    try:
        parsed = float(text)
    except ValueError as exc:
        raise ValueError(f"platform row {row_number}: {field} is blank or non-numeric") from exc
    if not math.isfinite(parsed) or parsed < 0 or (whole and not parsed.is_integer()):
        qualifier = " a finite non-negative whole number" if whole else " finite and non-negative"
        raise ValueError(f"platform row {row_number}: {field} must be{qualifier}")
    return parsed


def distinct_paid_orders(rows: list[dict[str, str]]) -> int:
    names: set[str] = set()
    for row_number, row in enumerate(rows, start=2):
        name = row["Name"].strip()
        if not name:
            raise ValueError(f"orders row {row_number}: Name is blank")
        if row["Financial Status"].strip().casefold() == "paid":
            names.add(name)
    return len(names)


def reconcile(platform_rows: list[dict[str, str]]) -> list[dict[str, object]]:
    results: list[dict[str, object]] = []
    for row_number, row in enumerate(platform_rows, start=2):
        platform = row["platform"].strip()
        if platform.casefold() in {"total", "totals", "grand total"} or platform.casefold().startswith("total:"):
            # The report's own sum is not a platform.
            print(f"NOTE: totals row left out: {platform}", file=sys.stderr)
            continue
        basis = row["attribution_basis"].strip()
        if not platform or not basis:
            raise ValueError(f"platform row {row_number}: platform and attribution_basis are required")
        reported = number(row.get("purchases"), "purchases", row_number, whole=True)
        attributed = number(row.get("shopify_attributed_orders"), "shopify_attributed_orders", row_number, whole=True)
        number(row.get("value"), "value", row_number)
        gap = None if attributed == 0 else 100.0 * (reported - attributed) / attributed
        results.append({"platform": platform, "reported": int(reported), "attributed": int(attributed), "gap": gap, "basis": basis})
    return results


def main() -> int:
    orders_path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_ORDERS
    platform_path = Path(sys.argv[2]) if len(sys.argv) > 2 else DEFAULT_PLATFORM_REPORT
    for path in (orders_path, platform_path):
        if not path.exists():
            print(f"required file not found: {path}")
            return 1
    try:
        orders_rows, order_headers = load_csv(orders_path)
        platform_rows, platform_headers = load_csv(platform_path)
        require_columns(order_headers, {"Name", "Financial Status"}, "orders export")
        require_columns(platform_headers, {"platform", "purchases", "value", "shopify_attributed_orders", "attribution_basis"}, "platform report")
        if not orders_rows or not platform_rows:
            raise ValueError("orders export and platform report must each contain at least one data row")
        paid_total = distinct_paid_orders(orders_rows)
        results = reconcile(platform_rows)
        if not results:
            raise ValueError("platform report has no platform row besides the totals row")
        if any(result["attributed"] > paid_total for result in results):
            raise ValueError("Shopify attributed orders exceed the distinct paid-order total; check period, timezone, status, or export")
        floor = parse_threshold_percent("orders.discrepancy_flag")
    except (OSError, ValueError) as exc:
        print(f"needs_data: {exc}")
        return 2

    print(f"Shopify distinct paid orders in export: {paid_total}")
    print(f"Descriptive count-gap review floor (orders.discrepancy_flag): {floor:.0f}%")
    print("Counts require matching period, store timezone, paid status, currency and declared attribution basis; they are not causal credit or incrementality.\n")
    for result in results:
        if result["gap"] is None:
            gap_text, status = "n/a", "needs_data: zero Shopify-attributed orders"
        else:
            direction = "platform higher" if result["gap"] > 0 else "platform lower" if result["gap"] < 0 else "equal"
            gap_text = f"{result['gap']:+.1f}% ({direction})"
            status = "review" if abs(result["gap"]) > floor else "within review floor"
        print(f"{result['platform']}: reported={result['reported']} shopify_attributed={result['attributed']} gap={gap_text} status={status} basis={result['basis']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
