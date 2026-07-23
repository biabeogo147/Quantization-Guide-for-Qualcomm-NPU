"""Contract tests for the documentation audit command-line tools."""

from __future__ import annotations

import csv
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = PROJECT_ROOT / "scripts"

TERM_HEADER = [
    "key",
    "english_term",
    "vietnamese_term",
    "abbreviation",
    "definition",
    "role_in_quantization",
    "example",
    "definition_chapter",
    "first_use_anchor",
    "spelling_variants",
    "review_status",
]
SYMBOL_HEADER = [
    "key",
    "latex_symbol",
    "meaning",
    "domain",
    "data_type",
    "unit",
    "scope",
    "definition_chapter",
    "first_use_anchor",
    "review_status",
]


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    """Write a small UTF-8 CSV fixture."""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


class AuditCliTests(unittest.TestCase):
    """Exercise each audit through its public CLI."""

    def run_script(self, name: str, *args: str) -> subprocess.CompletedProcess[str]:
        """Run an audit script and capture its diagnostic stream."""
        return subprocess.run(
            [sys.executable, str(SCRIPTS / name), *args],
            cwd=PROJECT_ROOT,
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )

    def test_terms_accept_valid_registry_and_first_use(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            terms = root / "terms.csv"
            write_csv(
                terms,
                TERM_HEADER,
                [["ptq", "post-training quantization", "lượng tử hóa sau huấn luyện", "PTQ", "A method.", "Reduces inference cost.", "", "chapter07", "sec:ptq", "post training quantization", "approved"]],
            )
            (chapters / "chapter07.tex").write_text(
                "\\section{PTQ}\\label{sec:ptq}\\FirstTerm{ptq}{Post-training quantization (PTQ)} then \\Acronym{ptq}{PTQ}.",
                encoding="utf-8",
            )
            result = self.run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("PASS", result.stdout)

    def test_terms_reject_header_duplicate_and_status(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            terms = root / "terms.csv"
            bad_header = TERM_HEADER.copy()
            bad_header[1] = "wrong"
            write_csv(terms, bad_header, [["ptq"] * len(bad_header)])
            result = self.run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 1)
            self.assertIn("header", result.stdout.lower())

            write_csv(
                terms,
                TERM_HEADER,
                [
                    ["ptq", "", "", "", "", "", "", "", "", "", "approved"],
                    ["ptq", "", "", "", "", "", "", "", "", "", "unknown"],
                ],
            )
            result = self.run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 1)
            self.assertIn("duplicate key", result.stdout.lower())
            self.assertIn("review_status", result.stdout)

    def test_terms_reject_forbidden_phrase(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            terms = root / "terms.csv"
            write_csv(terms, TERM_HEADER, [])
            (chapters / "chapter01.tex").write_text("Theo ChatGPT, điều này đúng.", encoding="utf-8")
            result = self.run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 1)
            self.assertIn("forbidden phrase", result.stdout.lower())

    def test_terms_reject_ordinary_use_before_first_use(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            terms = root / "terms.csv"
            write_csv(
                terms,
                TERM_HEADER,
                [["ptq", "", "", "PTQ", "", "", "", "chapter07", "sec:ptq", "", "draft"]],
            )
            (chapters / "chapter07.tex").write_text(
                "\\Acronym{ptq}{PTQ} before \\FirstTerm{ptq}{post-training quantization}.",
                encoding="utf-8",
            )
            result = self.run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 1)
            self.assertIn("before", result.stdout.lower())

    def test_symbols_accept_distinct_scopes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            symbols = root / "symbols.csv"
            chapters = root / "chapters"
            chapters.mkdir()
            write_csv(
                symbols,
                SYMBOL_HEADER,
                [
                    ["scale_a", "s", "scale", "positive real", "float", "", "chapter04", "chapter04", "sec:a", "draft"],
                    ["scale_b", "s", "scale", "positive real", "float", "", "chapter06", "chapter06", "sec:b", "draft"],
                ],
            )
            result = self.run_script(
                "audit_symbols.py", "--csv", str(symbols), "--chapters", str(chapters)
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_symbols_reject_duplicate_symbol_in_scope(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            symbols = Path(raw) / "symbols.csv"
            write_csv(
                symbols,
                SYMBOL_HEADER,
                [
                    ["scale_a", "s", "", "", "", "", "chapter04", "", "", "draft"],
                    ["scale_b", "s", "", "", "", "", "chapter04", "", "", "approved"],
                ],
            )
            result = self.run_script("audit_symbols.py", "--csv", str(symbols))
            self.assertEqual(result.returncode, 1)
            self.assertIn("duplicate symbol", result.stdout.lower())

    def test_symbols_reject_header_duplicate_key_and_status(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            symbols = Path(raw) / "symbols.csv"
            bad_header = SYMBOL_HEADER.copy()
            bad_header[2] = "wrong"
            write_csv(symbols, bad_header, [])
            result = self.run_script("audit_symbols.py", "--csv", str(symbols))
            self.assertEqual(result.returncode, 1)
            self.assertIn("header", result.stdout.lower())

            write_csv(
                symbols,
                SYMBOL_HEADER,
                [
                    ["scale", "s", "", "", "", "", "chapter04", "", "", "approved"],
                    ["scale", "t", "", "", "", "", "chapter05", "", "", "unknown"],
                ],
            )
            result = self.run_script("audit_symbols.py", "--csv", str(symbols))
            self.assertEqual(result.returncode, 1)
            self.assertIn("duplicate key", result.stdout.lower())
            self.assertIn("review_status", result.stdout)

    def test_numeric_examples_are_verified(self) -> None:
        result = self.run_script("verify_examples.py", "--check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_latex_log_accepts_clean_log(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            log = Path(raw) / "main.log"
            log.write_text("This is LuaHBTeX\nOutput written on main.pdf.\n", encoding="utf-8")
            result = self.run_script("audit_latex_log.py", str(log))
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_latex_log_rejects_significant_overfull_box_and_missing_glyph(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            log = Path(raw) / "main.log"
            log.write_text(
                "Overfull \\hbox (1.2500pt too wide) in paragraph\n"
                "Missing character: There is no U+201C in font Example\n",
                encoding="utf-8",
            )
            result = self.run_script("audit_latex_log.py", str(log))
            self.assertEqual(result.returncode, 1)
            self.assertIn("overfull", result.stdout.lower())
            self.assertIn("missing character", result.stdout.lower())

    def test_latex_log_rejects_reference_citation_label_and_fatal_errors(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            log = Path(raw) / "main.log"
            log.write_text(
                "LaTeX Warning: Reference `sec:nope' on page 1 undefined.\n"
                "LaTeX Warning: Citation 'missing' on page 1 undefined.\n"
                "LaTeX Warning: Label `dup' multiply defined.\n"
                "! LaTeX Error: File `missing.sty' not found.\n",
                encoding="utf-8",
            )
            result = self.run_script("audit_latex_log.py", str(log))
            self.assertEqual(result.returncode, 1)
            self.assertIn("undefined reference", result.stdout.lower())
            self.assertIn("undefined citation", result.stdout.lower())
            self.assertIn("duplicate label", result.stdout.lower())
            self.assertIn("fatal", result.stdout.lower())


if __name__ == "__main__":
    unittest.main()
