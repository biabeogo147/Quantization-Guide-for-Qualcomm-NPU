#!/usr/bin/env python3
"""Audit the symbol registry and chapter macro contract."""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

from registry_common import audit_macro_contract, read_registry


EXPECTED_HEADER = [
    "key", "latex_symbol", "meaning", "domain", "data_type", "unit", "scope",
    "definition_chapter", "first_use_anchor", "review_status",
]
AMBIGUOUS_BARE_SYMBOLS = {"a", "b", "K", "L", "S", "n"}


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=Path("glossary/symbols.csv"))
    parser.add_argument("--chapters", type=Path, default=Path("chapters/part1"))
    return parser.parse_args()


def main() -> int:
    """Run the audit and return 0 pass, 1 findings, or 2 input error."""
    args = parse_args()
    try:
        rows, errors = read_registry(args.csv, EXPECTED_HEADER, set())
        seen_symbols: dict[tuple[str, str], tuple[str, str]] = {}
        for row in rows:
            symbol = row["latex_symbol"]
            scope = row["scope"].casefold()
            if not symbol or not scope:
                continue
            if symbol in AMBIGUOUS_BARE_SYMBOLS:
                errors.append(
                    f"line {row['_line_number']}: ambiguous bare symbol '{symbol}' "
                    "must use a descriptive subscript"
                )
            pair = (symbol, scope)
            if pair in seen_symbols:
                earlier_key, earlier_line = seen_symbols[pair]
                errors.append(
                    f"line {row['_line_number']}: duplicate symbol '{symbol}' in scope "
                    f"'{row['scope']}' (key '{earlier_key}', line {earlier_line})"
                )
            else:
                seen_symbols[pair] = (row["key"], row["_line_number"])
        errors.extend(
            audit_macro_contract(rows, args.chapters, "FirstSymbol", ("Symbol",))
        )
    except (OSError, csv.Error) as exc:
        print(f"ERROR: cannot audit symbols: {exc}")
        return 2
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        print(f"FAIL: symbol audit found {len(errors)} issue(s)")
        return 1
    print(f"PASS: symbol audit checked {len(rows)} registry row(s) bidirectionally")
    return 0


if __name__ == "__main__":
    sys.exit(main())
