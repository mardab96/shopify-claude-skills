#!/usr/bin/env python3
"""Structural gate for the shopify-claude-skills pack.

Adapted from ../ad-creative-claude-skills/scripts/validate-skills.py for a
15-skill pack, all suffixed `-shopify`. It checks what actually breaks for a
user: a missing or out-of-order section, a description that cannot be told
apart from a sibling's, a threshold value restated instead of cited, and a
relative path that does not resolve once the pack is copied somewhere else.
It cannot check whether a skill's judgement is correct; that is what a
grader pass and `selftest.py` are for.

Run:
    python3 scripts/validate-skills.py
"""

from __future__ import annotations

import re
import sys
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PLACEHOLDERS = [
    "Add the inputs", "Step one", "Step two", "Step three",
    "Column 1", "Column 2", "Column 3", "TODO", "TBD", "Lorem ipsum",
]

REQUIRED_SECTIONS = [
    "## Use this skill when",
    "## Required input",
    "## Analysis workflow",
    "## Decision rules",
    "## Output format",
    "## Practical example",
    "## Guardrails",
]

# A worked example has to show the skill declining or gating something, or it
# teaches the model that every input yields a confident answer. Two things
# have to be true together: a refusal-shaped word AND a cited threshold key,
# so the refusal names the rule it is refusing under.
REFUSAL_MARKERS = [
    "not conclude", "cannot conclude", "inconclusive", "unknown", "hypothesis",
    "assumption", "small sample", "missing", "not supplied", "unverified",
    "out of scope", "does not run", "not measured", "provisional", "needs_data",
    "not available", "no measurement", "refuse", "declin", "withheld",
]

FALSE_REFUSALS = [
    "nothing is missing", "no data is missing", "nothing else is needed",
    "no caveats",
]

TRIGGER_OVERLAP_LIMIT = 0.65

MIN_WORDS = 250
MIN_WORKFLOW_STEPS = 5

STOP = {
    "use", "when", "a", "an", "the", "is", "are", "or", "and", "to", "of", "on",
    "in", "for", "with", "that", "this", "it", "its", "as", "at", "by", "be",
    "has", "have", "does", "do", "not", "no", "you", "your", "someone", "nobody",
    "shopify", "skill", "them", "their", "one", "two", "if", "into", "product",
    "products", "page", "ad",
}

BOUNDARY_OPENERS = ["boundary against", "not for", "this skill checks", "this skill reads"]


def section(text: str, heading: str) -> str:
    match = re.search(rf"## {re.escape(heading)}\n(.*?)(?=\n## |\Z)", text, re.S)
    return match.group(1).strip() if match else ""


def description_of(text: str) -> str:
    if not text.startswith("---"):
        return ""
    frontmatter = text.split("---", 2)[1] if text.count("---") >= 2 else ""
    for line in frontmatter.splitlines():
        if line.startswith("description:"):
            return line[len("description:"):].strip()
    return ""


def trigger_clause(description: str) -> str:
    lowered = description.lower()
    idx = lowered.find("use when")
    clause = lowered[idx:] if idx != -1 else lowered
    cut = len(clause)
    for opener in BOUNDARY_OPENERS:
        found = clause.find(opener)
        if found != -1:
            cut = min(cut, found)
    return clause[:cut]


def tokens(clause: str) -> set[str]:
    words = re.findall(r"[a-z]+", clause)
    return {w for w in words if w not in STOP and len(w) > 2}


def overlap(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


NUMBER_WORDS = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4",
    "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9",
    "ten": "10", "eleven": "11", "twelve": "12", "fifteen": "15",
    "twenty": "20", "twenty-five": "25", "thirty": "30", "forty": "40",
    "fifty": "50", "sixty": "60", "seventy": "70", "eighty": "80",
    "ninety": "90", "hundred": "100", "thousand": "1000",
}


def normalise(text: str) -> str:
    lowered = text.lower()
    lowered = re.sub(r"(?<=\d),(?=\d{3})", "", lowered)
    lowered = lowered.replace("per cent", "%").replace("percent", "%")
    for word, digit in sorted(NUMBER_WORDS.items(), key=lambda kv: -len(kv[0])):
        lowered = re.sub(rf"\b{re.escape(word)}\b", digit, lowered)
    lowered = re.sub(r"\b(\d+) 1000\b", lambda m: str(int(m.group(1)) * 1000), lowered)
    lowered = re.sub(r"\b(\d+) 100\b", lambda m: str(int(m.group(1)) * 100), lowered)
    lowered = re.sub(r"\b(\d+) point (\d+)\b", r"\1.\2", lowered)
    lowered = re.sub(r"(?<=\d)\s+%", "%", lowered)
    lowered = re.sub(r"\s+", " ", lowered)
    return lowered


def value_restated(value: str, normalised: str) -> bool:
    """True if `value` appears in `normalised` as its own number.

    The lookbehind excludes both a digit AND a decimal point immediately
    before the match. Without the point, a protected value like "5%" matches
    inside "17.5%", because "5%" is not preceded by a digit, only by ".". A
    figure with more precision than the threshold is a different number and
    must not trip this gate.
    """
    if value[0].isdigit():
        return re.search(r"(?<![\d.])" + re.escape(value), normalised) is not None
    return value in normalised


def without_transcripts(text: str) -> str:
    return re.sub(r"```.*?```", " ", text, flags=re.S)


UNITS = (
    r"%|characters|words|days|hours|seconds|score|products|angles|"
    r"formats|handles"
)


def protected_values(thresholds_text: str) -> dict[str, str]:
    """Every bolded value in the thresholds table that carries a UNIT.

    Unit-bearing only, deliberately: a bare number with no unit cannot be
    identified as a threshold restatement without firing on unrelated prose
    (an order number, a SKU, a date). "days" and "hours" are included here
    (unlike the ad-creative pack's list) because this pack's own denominators
    table warns that a lag or window figure is exactly the kind of number
    that drifts between a skill and shopify-thresholds.md if repeated as prose.
    """
    protected: dict[str, str] = {}
    for match in re.finditer(
        r"^\|\s*`([a-z_]+\.[a-z_]+)`\s*\|\s*\*\*(.+?)\*\*", thresholds_text, re.M
    ):
        key, value = match.group(1), match.group(2)
        for figure in re.findall(rf"\d[\d,]*(?:\.\d+)?\s*(?:{UNITS})", value):
            protected.setdefault(normalise(figure.strip()), key)
    return protected


def pack_gates(paths: list[Path], root: Path) -> list[str]:
    problems: list[str] = []
    thresholds = root / "references" / "shopify-thresholds.md"
    if not thresholds.exists():
        return ["references/shopify-thresholds.md is missing; every skill cites it"]

    thresholds_text = thresholds.read_text(encoding="utf-8")
    known_keys = {
        m.group(1)
        for m in re.finditer(r"^\|\s*`([a-z_]+\.[a-z_]+)`\s*\|", thresholds_text, re.M)
    }
    protected = protected_values(thresholds_text)
    if len(protected) < 10:
        problems.append(
            f"only {len(protected)} protected values parsed from the thresholds "
            "table; the bolded-value format may have changed"
        )
    if len(known_keys) < 15:
        problems.append(
            f"only {len(known_keys)} threshold keys parsed from the key column; "
            "the table format may have changed"
        )

    def check_document(path: Path, exempt_from_value_check: bool) -> None:
        text = path.read_text(encoding="utf-8")
        rel = str(path.relative_to(root))

        for cited in set(re.findall(r"`(\.\./[A-Za-z0-9_./-]+)`", text)):
            if not (path.parent / cited).resolve().exists():
                problems.append(f"{rel}: cites {cited} which does not resolve on disk")

        for key in set(re.findall(r"`([a-z_]+\.[a-z_]+)`", text)):
            if key in known_keys:
                continue
            if key.split(".")[-1] in {"py", "md", "csv", "sh", "json", "co", "com"}:
                continue
            problems.append(f"{rel}: cites unknown threshold key `{key}`")

        if not exempt_from_value_check:
            normalised = normalise(without_transcripts(text))
            for value, owner in protected.items():
                if value_restated(value, normalised):
                    problems.append(
                        f"{rel}: restates the value '{value}', which belongs to "
                        f"`{owner}` in references/shopify-thresholds.md. Cite the key instead"
                    )

    for path in paths:
        check_document(path, exempt_from_value_check=False)

    required = [root / "AGENTS.md"]
    for path in required:
        if not path.exists():
            problems.append(f"{path.name} is missing and the skills cite it")
        else:
            check_document(path, exempt_from_value_check=False)

    # Exempt for stated reasons: CHANGELOG.md records what a value used to
    # be, README.md is a reader's front door before they have any keys to
    # follow, and examples/ teaches by putting a real figure next to the rule
    # it satisfies or breaks.
    optional = [
        root / "README.md",
        root / "CHANGELOG.md",
        *sorted((root / "examples").glob("*.md")),
    ]
    for path in optional:
        if path.exists():
            check_document(path, exempt_from_value_check=True)

    cited: set[str] = set()
    for path in [*paths, root / "AGENTS.md", root / "README.md"]:
        if path.exists():
            cited |= set(re.findall(r"`([a-z_]+\.[a-z_]+)`", path.read_text(encoding="utf-8")))
    for key in sorted(known_keys - cited):
        problems.append(
            f"references/shopify-thresholds.md defines `{key}` and no skill, AGENTS.md or "
            "README.md cites it. Wire it in or delete it"
        )

    return problems


def main() -> int:
    errors: list[str] = []
    descriptions: dict[str, str] = {}
    triggers: dict[str, set[str]] = {}

    paths = sorted(ROOT.glob("*-shopify/SKILL.md"))
    if not paths:
        print("No SKILL.md files found under *-shopify/; is this the pack root?")
        return 2
    if len(paths) != 15:
        errors.append(f"expected 15 skill folders, found {len(paths)}")

    for path in paths:
        text = path.read_text(encoding="utf-8")
        rel = str(path.relative_to(ROOT))
        slug = path.parent.name

        if not slug.endswith("-shopify"):
            errors.append(f"{rel}: folder does not carry the -shopify suffix")

        for token in PLACEHOLDERS:
            if token in text:
                errors.append(f"{rel}: placeholder token: {token}")

        positions = []
        for heading in REQUIRED_SECTIONS:
            idx = text.find(heading)
            if idx == -1:
                errors.append(f"{rel}: missing section: {heading}")
            else:
                positions.append((idx, heading))
        ordered = [h for _, h in sorted(positions)]
        expected = [h for h in REQUIRED_SECTIONS if h in ordered]
        if ordered != expected:
            errors.append(
                f"{rel}: sections out of order: {' then '.join(h[3:] for h in ordered)}"
            )

        description = description_of(text)
        if not description:
            errors.append(f"{rel}: no description in frontmatter")
        else:
            if "Use when" not in description:
                errors.append(f"{rel}: description needs an activation phrase with 'Use when'")
            descriptions[slug] = description
            triggers[slug] = tokens(trigger_clause(description))

        name_match = re.search(r"^name:\s*(\S+)", text, re.M)
        if not name_match:
            errors.append(f"{rel}: no name in frontmatter")
        elif name_match.group(1) != slug:
            errors.append(
                f"{rel}: frontmatter name '{name_match.group(1)}' does not match folder '{slug}'"
            )

        steps = re.findall(r"^\d+\.\s+", section(text, "Analysis workflow"), re.M)
        if len(steps) < MIN_WORKFLOW_STEPS:
            errors.append(
                f"{rel}: analysis workflow has {len(steps)} steps, needs {MIN_WORKFLOW_STEPS}"
            )

        example = section(text, "Practical example")
        if not re.search(r"\d", example):
            errors.append(
                f"{rel}: practical example contains no number. An example without data "
                "teaches the model to answer without data"
            )
        example_lower = example.lower()
        if not any(marker in example_lower for marker in REFUSAL_MARKERS):
            errors.append(
                f"{rel}: practical example never declines or gates anything. It must "
                "show what the skill refuses to conclude from the input given"
            )
        elif not re.search(r"`[a-z_]+\.[a-z_]+`", example):
            errors.append(
                f"{rel}: practical example uses refusal language but cites no threshold "
                "key"
            )
        for phrase in FALSE_REFUSALS:
            if phrase in example_lower:
                errors.append(
                    f"{rel}: practical example asserts completeness ({phrase!r})"
                )

        if len(text.split()) < MIN_WORDS:
            errors.append(f"{rel}: SKILL.md is too short to be useful")

    seen: dict[str, str] = {}
    for slug, description in descriptions.items():
        key = re.sub(r"[^a-z ]", "", description.lower())
        if key in seen:
            errors.append(f"{slug}: description is identical to {seen[key]}")
        seen[key] = slug

    for a, b in combinations(sorted(triggers), 2):
        score = overlap(triggers[a], triggers[b])
        if score > TRIGGER_OVERLAP_LIMIT:
            errors.append(
                f"{a} and {b}: trigger clauses overlap {score:.0%} "
                f"(limit {TRIGGER_OVERLAP_LIMIT:.0%})"
            )

    errors.extend(pack_gates(paths, ROOT))

    if errors:
        print("\n".join(errors))
        print(f"\n{len(errors)} problem(s) across {len(paths)} skills")
        return 1
    print(f"OK: {len(paths)} skills passed validation")
    print("PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
