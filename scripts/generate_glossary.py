#!/usr/bin/env python3
"""Generate deterministic LaTeX glossary and symbol tables from CSV registries."""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

from registry_common import read_registry


TERM_HEADER = [
    "key", "english_term", "vietnamese_term", "abbreviation", "definition",
    "role_in_quantization", "example", "definition_chapter", "first_use_anchor",
    "spelling_variants", "review_status",
]
SYMBOL_HEADER = [
    "key", "latex_symbol", "meaning", "domain", "data_type", "unit", "scope",
    "definition_chapter", "first_use_anchor", "review_status",
]
ESCAPES = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def latex_escape(value: str) -> str:
    """Escape user-authored CSV text for ordinary LaTeX text contexts."""
    return re.sub(r"[\\&%$#_{}~^]", lambda match: ESCAPES[match.group(0)], value)


def render_glossary(rows: list[dict[str, str]]) -> str:
    """Render the terminology longtable alphabetically by English term."""
    lines = [
        r"\chapter{Thuật ngữ và ký hiệu}\section*{Bảng thuật ngữ}",
        r"\label{chap:glossary}",
        r"\addcontentsline{toc}{section}{Bảng thuật ngữ}",
        r"\markboth{Bảng thuật ngữ}{Bảng thuật ngữ}",
        r"\begin{longtable}{@{}>{\RaggedRight\arraybackslash}p{0.23\textwidth}>{\RaggedRight\arraybackslash}p{0.29\textwidth}>{\RaggedRight\arraybackslash}p{0.40\textwidth}@{}}",
        r"\toprule",
        r"Thuật ngữ & Tiếng Việt & Định nghĩa \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"Thuật ngữ & Tiếng Việt & Định nghĩa \\",
        r"\midrule",
        r"\endhead",
        r"\midrule",
        r"\multicolumn{3}{r}{\small\itshape Tiếp ở trang sau} \\",
        r"\endfoot",
        r"\bottomrule",
        r"\endlastfoot",
    ]
    if rows:
        for row in sorted(
            rows,
            key=lambda item: (
                (item["english_term"] or item["key"]).casefold(),
                item["key"].casefold(),
            ),
        ):
            english = latex_escape(row["english_term"] or row["key"])
            vietnamese = latex_escape(row["vietnamese_term"])
            definition = latex_escape(row["definition"])
            lines.append(f"{english} & {vietnamese} & {definition} " + r"\\")
    else:
        lines.append(r"\multicolumn{3}{@{}l}{\emph{Chưa có mục thuật ngữ ở trạng thái approved.}} \\")
    lines.extend([r"\end{longtable}", ""])
    return "\n".join(lines)


def render_symbols(rows: list[dict[str, str]]) -> str:
    """Render the symbol longtable deterministically by key."""
    lines = [
        r"\clearpage\phantomsection\section*{Bảng ký hiệu}",
        r"\label{chap:symbols}",
        r"\addcontentsline{toc}{section}{Bảng ký hiệu}",
        r"\markboth{Bảng ký hiệu}{Bảng ký hiệu}",
        r"\begin{longtable}{@{}>{\RaggedRight\arraybackslash}p{0.16\textwidth}>{\RaggedRight\arraybackslash}p{0.46\textwidth}>{\RaggedRight\arraybackslash}p{0.30\textwidth}@{}}",
        r"\toprule",
        r"Ký hiệu & Ý nghĩa & Phạm vi \\",
        r"\midrule",
        r"\endfirsthead",
        r"\toprule",
        r"Ký hiệu & Ý nghĩa & Phạm vi \\",
        r"\midrule",
        r"\endhead",
        r"\midrule",
        r"\multicolumn{3}{r}{\small\itshape Tiếp ở trang sau} \\",
        r"\endfoot",
        r"\bottomrule",
        r"\endlastfoot",
    ]
    if rows:
        for row in sorted(rows, key=lambda item: item["key"].casefold()):
            symbol = row["latex_symbol"]
            meaning = latex_escape(row["meaning"])
            scope = latex_escape(row["scope"])
            lines.append(rf"\ensuremath{{{symbol}}} & {meaning} & {scope} " + r"\\")
    else:
        lines.append(r"\multicolumn{3}{@{}l}{\emph{Chưa có ký hiệu ở trạng thái approved.}} \\")
    lines.extend([r"\end{longtable}", ""])
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terms", type=Path, default=Path("glossary/terms.csv"))
    parser.add_argument("--symbols", type=Path, default=Path("glossary/symbols.csv"))
    parser.add_argument(
        "--glossary-output", type=Path, default=Path("glossary/generated-glossary.tex")
    )
    parser.add_argument(
        "--symbol-output", type=Path, default=Path("glossary/generated-symbol-table.tex")
    )
    parser.add_argument("--check", action="store_true", help="fail instead of writing stale output")
    return parser.parse_args()


def check_or_write(path: Path, content: str, check: bool) -> bool:
    """Return true when output is fresh or was written successfully."""
    existing = path.read_text(encoding="utf-8") if path.exists() else None
    if check:
        if existing != content:
            print(f"FAIL: stale generated output: {path}")
            return False
        return True
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")
    print(f"WROTE: {path}")
    return True


def main() -> int:
    """Generate tables or check that committed outputs are fresh."""
    args = parse_args()
    try:
        terms, term_errors = read_registry(
            args.terms, TERM_HEADER, {"abbreviation", "example"}
        )
        symbols, symbol_errors = read_registry(args.symbols, SYMBOL_HEADER, set())
        errors = term_errors + symbol_errors
        if errors:
            for error in errors:
                print(f"FAIL: {error}")
            return 1
        published_terms = [row for row in terms if row["review_status"].casefold() == "approved"]
        published_symbols = [
            row for row in symbols if row["review_status"].casefold() == "approved"
        ]
        glossary = render_glossary(published_terms)
        symbol_table = render_symbols(published_symbols)
        ok = check_or_write(args.glossary_output, glossary, args.check)
        ok = check_or_write(args.symbol_output, symbol_table, args.check) and ok
    except (OSError, csv.Error) as exc:
        print(f"ERROR: cannot generate glossary: {exc}")
        return 2
    if not ok:
        return 1
    action = "checked" if args.check else "generated"
    print(
        f"PASS: {action} approved glossary "
        f"({len(published_terms)} terms, {len(published_symbols)} symbols)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
