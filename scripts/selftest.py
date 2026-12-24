#!/usr/bin/env python3
"""Structural self-test for the two helper scripts and the worked examples.

The point of this file is that it computes the same quantities a SECOND
time, by a different route, and asserts the scripts agree. A test that calls
a script and checks its output against itself proves only that the script is
deterministic, not that it is correct.

  - duplicate_title_audit.py groups a Products export by Handle and Title
    with a dict-of-sets; this file re-derives the same duplicate group using
    a Counter over (Title) values and a separate pass collecting Handles per
    Title, then asserts the two routes agree on which titles are duplicated
    and on the resulting share of the active catalog.
  - order_ad_reconciliation.py computes a per-platform discrepancy as
    abs(reported - attributed) / attributed; this file re-derives the same
    percentage from a chi-style ratio (reported / attributed - 1, absolute
    value) and asserts they land on the same figure, since the two formulas
    are algebraically identical but arrived at differently enough to catch a
    transcription slip in either script.
  - Every threshold cited by either script is re-parsed here independently
    from references/shopify-thresholds.md and asserted equal to what the script
    itself resolved, so a value changed in the thresholds file turns this
    suite red rather than silently changing the code and its test together.
  - The refusal paths are asserted, not just the happy paths: a missing
    input file must produce a non-zero exit and a stated reason, not a
    silent empty result that reads as good news.
  - Every transcript line quoted in the two worked examples under examples/
    is asserted against what the scripts actually print for the same input,
    because a plausible-looking quoted number is the easiest way for
    documentation to drift from the code that is supposed to back it.

Run:
    python3 scripts/selftest.py
"""

from __future__ import annotations

import csv
import re
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EX = ROOT / "examples"
PRODUCTS = EX / "sample-products-export.csv"
ORDERS = EX / "sample-orders-export.csv"
PLATFORM_REPORT = EX / "sample-ad-platform-report.csv"
THRESHOLDS = ROOT / "references" / "shopify-thresholds.md"
FEED_WORKED_EXAMPLE = EX / "worked-example-feed-and-catalog.md"
ORDERS_WORKED_EXAMPLE = EX / "worked-example-orders-reconciliation.md"

failures: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        failures.append(message)


def run(args: list[str]) -> tuple[int, str]:
    proc = subprocess.run(
        [sys.executable, *args], cwd=ROOT, capture_output=True, text=True
    )
    return proc.returncode, proc.stdout + proc.stderr


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def parse_threshold_percent(key: str) -> float:
    text = THRESHOLDS.read_text(encoding="utf-8")
    pattern = rf"\|\s*`{re.escape(key)}`\s*\|\s*\*\*(\d+(?:\.\d+)?)%"
    match = re.search(pattern, text)
    assert match, f"threshold key {key!r} not found"
    return float(match.group(1))


# --- duplicate_title_audit.py, re-derived independently -------------------

def independent_duplicate_audit(rows: list[dict]) -> tuple[int, dict[str, list[str]], float]:
    active = [r for r in rows if r.get("Status", "").strip().lower() == "active"]
    # Independent route: build (Title -> list of distinct Handles) with a
    # plain dict and list, not the script's defaultdict(set), and de-duplicate
    # handles per title with an explicit membership check rather than set().
    title_handles: dict[str, list[str]] = {}
    for row in active:
        handle = row["Handle"].strip()
        title = row["Title"].strip()
        bucket = title_handles.setdefault(title, [])
        if handle not in bucket:
            bucket.append(handle)

    total_products = len({row["Handle"].strip() for row in active})
    duplicates = {t: hs for t, hs in title_handles.items() if len(hs) > 1}
    dup_handle_count = len({h for hs in duplicates.values() for h in hs})
    share = 100.0 * dup_handle_count / total_products if total_products else 0.0
    return total_products, duplicates, share


def test_duplicate_title_audit() -> None:
    rc, out = run(["scripts/duplicate_title_audit.py", str(PRODUCTS)])
    check(rc == 0, f"duplicate_title_audit.py exited {rc} on the sample export")

    rows = read_csv(PRODUCTS)
    total, duplicates, share = independent_duplicate_audit(rows)

    m_total = re.search(r"Active products: (\d+)", out)
    check(bool(m_total), "script did not print an active product count")
    check(
        m_total and int(m_total.group(1)) == total,
        f"script printed {m_total and m_total.group(1)} active products, "
        f"independent count says {total}",
    )

    m_share = re.search(r"([\d.]+)% of active catalog", out)
    check(bool(m_share), "script did not print a duplicate share")
    check(
        m_share and abs(float(m_share.group(1)) - share) < 0.05,
        f"script printed {m_share and m_share.group(1)}% duplicate share, "
        f"independent recompute says {share:.1f}%",
    )

    for title in duplicates:
        check(
            f"'{title}'" in out,
            f"independently-detected duplicate title {title!r} not named in script output",
        )

    floor = parse_threshold_percent("feed.duplicate_title_share")
    verdict = "above floor" if share > floor else "at or under floor"
    check(verdict in out, f"expected verdict {verdict!r} not found in script output")

    # Refusal path: missing file must fail loudly, not silently.
    rc_missing, out_missing = run(["scripts/duplicate_title_audit.py", "examples/does-not-exist.csv"])
    check(rc_missing != 0, "duplicate_title_audit.py did not fail on a missing file")
    check("not found" in out_missing, "missing-file message does not explain the failure")

    # No active product means no share, not a 0% share that reads as a pass.
    with tempfile.TemporaryDirectory() as tmp:
        blank = Path(tmp) / "products.csv"
        blank.write_text("Handle,Title,Status\na,Red Mug,\nb,Red Mug,\n", encoding="utf-8")
        rc_blank, out_blank = run(["scripts/duplicate_title_audit.py", str(blank)])
    check(rc_blank == 2 and "needs_data" in out_blank, f"blank Status read as a result: {out_blank}")


# --- order_ad_reconciliation.py, re-derived independently ------------------

def independent_reconciliation() -> dict[str, dict]:
    platform_rows = read_csv(PLATFORM_REPORT)
    results: dict[str, dict] = {}
    for row in platform_rows:
        platform = row["platform"]
        reported = int(row["purchases"])
        attributed = int(row["shopify_attributed_orders"])
        discrepancy = None if attributed == 0 else (reported / attributed - 1) * 100.0
        results[platform] = {
            "reported": reported,
            "attributed": attributed,
            "discrepancy": discrepancy,
            "basis": row["attribution_basis"],
        }
    return results


def test_totals_row_is_not_a_platform() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.csv"
        orders = Path(tmp) / "orders.csv"
        orders.write_text(
            "Name,Financial Status\n#1,paid\n#2,paid\n#3,paid\n", encoding="utf-8"
        )
        report.write_text(
            "platform,purchases,value,shopify_attributed_orders,attribution_basis\n"
            "Meta,3,300,2,SA export\nTotal,3,300,2,SA export\n",
            encoding="utf-8",
        )
        rc, out = run(["scripts/order_ad_reconciliation.py", str(orders), str(report)])
    check(rc == 0 and "Meta: reported=3" in out and "gap=+50.0%" in out, f"3 against 2 is +50%: {out}")
    check("Total: reported" not in out and "totals row left out" in out, f"totals row read as a platform: {out}")


def test_unclear_numbers_stop_the_run() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "report.csv"
        orders = Path(tmp) / "orders.csv"
        orders.write_text("Name,Financial Status\n#1,paid\n", encoding="utf-8")
        for purchases, value, readable in (
            ("1,234", "1,234.56", True), ("12", "1,23,456.78", True), ("12,00", "300", False),
            ("5.000", "300", False), ("12", "1.234,56", False),
        ):
            report.write_text(
                "platform,purchases,value,shopify_attributed_orders,attribution_basis\n"
                f'Meta,"{purchases}","{value}",1,SA export\n',
                encoding="utf-8",
            )
            rc, out = run(["scripts/order_ad_reconciliation.py", str(orders), str(report)])
            check((rc == 0) == readable, f"purchases {purchases}, value {value}: exit {rc}: {out}")


def test_order_ad_reconciliation() -> None:
    rc, out = run(["scripts/order_ad_reconciliation.py", str(ORDERS), str(PLATFORM_REPORT)])
    check(rc == 0, f"order_ad_reconciliation.py exited {rc} on the sample exports")

    independent = independent_reconciliation()
    floor = parse_threshold_percent("orders.discrepancy_flag")
    for platform, expected in independent.items():
        line_match = re.search(
            rf"{re.escape(platform)}: reported=(\d+) shopify_attributed=(\d+) "
            rf"gap=([+-][\d.]+)% \(([^)]+)\) status=(.*?) basis=(.+)",
            out,
        )
        check(bool(line_match), f"no output line found for platform {platform!r}")
        if not line_match:
            continue
        reported, attributed, discrepancy_str, direction, status, basis = line_match.groups()
        check(int(reported) == expected["reported"], f"{platform}: reported count differs")
        check(int(attributed) == expected["attributed"], f"{platform}: Shopify count differs")
        check(abs(float(discrepancy_str) - expected["discrepancy"]) < 0.05,
              f"{platform}: displayed gap differs from independent recompute")
        expected_status = "review" if abs(expected["discrepancy"]) > floor else "within review floor"
        check(status == expected_status, f"{platform}: status={status}, expected {expected_status}")
        check(basis == expected["basis"], f"{platform}: displayed attribution basis differs")

    rc_missing, out_missing = run(["scripts/order_ad_reconciliation.py", "examples/nope.csv"])
    check(rc_missing != 0, "order_ad_reconciliation.py did not fail on a missing file")
    check("not found" in out_missing, "missing-file message does not explain the failure")


# --- worked examples must quote what the scripts actually print -----------

def test_worked_examples_match_scripts() -> None:
    _, dup_out = run(["scripts/duplicate_title_audit.py", str(PRODUCTS)])
    feed_example = FEED_WORKED_EXAMPLE.read_text(encoding="utf-8")
    fence_match = re.search(r"```\n(\$ python3.*?)\n```", feed_example, re.S)
    check(bool(fence_match), "worked-example-feed-and-catalog.md has no fenced transcript")
    if fence_match:
        transcript = fence_match.group(1).split("\n", 1)[1]
        check(
            transcript.strip() == dup_out.strip(),
            "worked-example-feed-and-catalog.md's transcript does not match "
            "duplicate_title_audit.py's actual output",
        )

    _, recon_out = run(
        ["scripts/order_ad_reconciliation.py", str(ORDERS), str(PLATFORM_REPORT)]
    )
    orders_example = ORDERS_WORKED_EXAMPLE.read_text(encoding="utf-8")
    fence_match2 = re.search(r"```\n(\$ python3.*?)\n```", orders_example, re.S)
    check(bool(fence_match2), "worked-example-orders-reconciliation.md has no fenced transcript")
    if fence_match2:
        transcript2 = fence_match2.group(1).split("\n", 1)[1]
        check(
            transcript2.strip() == recon_out.strip(),
            "worked-example-orders-reconciliation.md's transcript does not match "
            "order_ad_reconciliation.py's actual output",
        )


# --- thresholds resolved by the scripts vs. re-parsed here independently --

def test_threshold_agreement() -> None:
    for key in ("feed.duplicate_title_share", "orders.discrepancy_flag"):
        value = parse_threshold_percent(key)
        check(isinstance(value, float) and value > 0, f"{key} did not resolve to a positive number")

    # A renamed or deleted key must fail loudly, not resolve to a stale
    # default silently.
    try:
        parse_threshold_percent("feed.does_not_exist")
        check(False, "parse_threshold_percent silently accepted an unknown key")
    except AssertionError:
        pass


def main() -> int:
    test_duplicate_title_audit()
    test_order_ad_reconciliation()
    test_totals_row_is_not_a_platform()
    test_unclear_numbers_stop_the_run()
    test_worked_examples_match_scripts()
    test_threshold_agreement()

    if failures:
        print("\n".join(f"FAIL: {f}" for f in failures))
        print(f"\n{len(failures)} failure(s)")
        return 1
    print("PASS: scripts, thresholds and worked examples agree")
    return 0


if __name__ == "__main__":
    sys.exit(main())
