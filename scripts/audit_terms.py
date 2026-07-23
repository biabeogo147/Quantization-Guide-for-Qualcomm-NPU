#!/usr/bin/env python3
"""Audit the terminology registry and chapter macro contract."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from registry_common import audit_macro_contract, read_registry


EXPECTED_HEADER = [
    "key", "english_term", "vietnamese_term", "abbreviation", "definition",
    "role_in_quantization", "example", "definition_chapter", "first_use_anchor",
    "spelling_variants", "review_status",
]
DEFAULT_FORBIDDEN_PHRASES = ("theo chatgpt", "chatgpt cho rằng", "ai-generated")


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=Path("glossary/terms.csv"))
    parser.add_argument("--chapters", type=Path, default=Path("chapters/part1"))
    parser.add_argument("--forbid", action="append", default=[], metavar="PHRASE")
    return parser.parse_args()


def audit_forbidden(chapter_dir: Path, phrases: list[str]) -> list[str]:
    """Return forbidden-phrase findings from chapter sources."""
    errors: list[str] = []
    for path in sorted(chapter_dir.glob("*.tex")):
        lowered = path.read_text(encoding="utf-8").casefold()
        for phrase in phrases:
            if phrase.casefold() in lowered:
                errors.append(f"{path}: forbidden phrase '{phrase}'")
    return errors


def main() -> int:
    """Run the audit and return 0 pass, 1 findings, or 2 input error."""
    args = parse_args()
    try:
        rows, errors = read_registry(args.csv, EXPECTED_HEADER, {"abbreviation", "example"})
        errors.extend(audit_forbidden(args.chapters, list(DEFAULT_FORBIDDEN_PHRASES) + args.forbid))
        errors.extend(
            audit_macro_contract(rows, args.chapters, "FirstTerm", ("Term", "Acronym"))
        )
    except (OSError, csv.Error) as exc:
        print(f"ERROR: cannot audit terms: {exc}")
        return 2
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        print(f"FAIL: term audit found {len(errors)} issue(s)")
        return 1
    print(f"PASS: term audit checked {len(rows)} registry row(s) bidirectionally")
    return 0


if __name__ == "__main__":
    sys.exit(main())
