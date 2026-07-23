"""Regression tests for the strengthened guide quality contracts."""

from __future__ import annotations

import csv
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = PROJECT_ROOT / "scripts"
TERM_HEADER = [
    "key", "english_term", "vietnamese_term", "abbreviation", "definition",
    "role_in_quantization", "example", "definition_chapter", "first_use_anchor",
    "spelling_variants", "review_status",
]
SYMBOL_HEADER = [
    "key", "latex_symbol", "meaning", "domain", "data_type", "unit", "scope",
    "definition_chapter", "first_use_anchor", "review_status",
]
SECTIONS = [
    "Mục tiêu học tập", "Kiến thức tiên quyết", "Vấn đề cần giải quyết",
    "Khái niệm mới", "Giải thích trực giác", "Giải thích toán học",
    "Ví dụ số cụ thể", "Trường hợp thường gây hiểu nhầm",
    "Liên hệ với inference và NPU", "Tóm tắt chương",
    "Thuật ngữ mới của chương",
]
CHAPTER_SPECS = [
    ("chapter01-inference-motivation.tex", "Inference và lý do cần quantization", "chap:inference-motivation"),
    ("chapter02-number-representation.tex", "Biểu diễn số và sai số số học", "chap:number-representation"),
    ("chapter03-tensor-computation.tex", "Tensor và phép tính trong neural network", "chap:tensor-computation"),
    ("chapter04-linear-quantization.tex", "Quantization tuyến tính: scale và zero-point", "chap:linear-quantization"),
    ("chapter05-range-and-granularity.tex", "Chọn range, clipping, outlier và granularity", "chap:range-and-granularity"),
    ("chapter06-integer-inference.tex", "Tính toán integer, accumulator và requantization", "chap:integer-inference"),
    ("chapter07-ptq-and-calibration.tex", "PTQ, calibration, static và dynamic quantization", "chap:ptq-and-calibration"),
    ("chapter08-qat-and-mixed-precision.tex", "QAT, fake quantization và mixed precision", "chap:qat-and-mixed-precision"),
    ("chapter09-accelerator-constraints.tex", "Accelerator, backend và ràng buộc Qualcomm", "chap:accelerator-constraints"),
    ("chapter10-asr-quantization.tex", "Quantization cho ASR", "chap:asr-quantization"),
    ("chapter11-evaluation-and-decision.tex", "Đánh giá và quyết định triển khai", "chap:evaluation-and-decision"),
]


def write_csv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    """Write a CSV fixture."""
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(header)
        writer.writerows(rows)


def run_script(name: str, *args: str, cwd: Path = PROJECT_ROOT) -> subprocess.CompletedProcess[str]:
    """Run a project script and capture UTF-8 output."""
    return subprocess.run(
        [sys.executable, str(SCRIPTS / name), *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def term_row(status: str = "reviewed") -> list[str]:
    """Return a complete term registry row."""
    return [
        "ptq", "post-training quantization", "lượng tử hóa sau huấn luyện", "PTQ",
        "Quantization applied after training.", "Reduces inference cost.", "", "chapter01",
        "sec:ptq", "post training quantization", status,
    ]


def symbol_row(status: str = "reviewed") -> list[str]:
    """Return a complete symbol registry row."""
    return [
        "scale", "s", "quantization scale", "positive real", "float32", "dimensionless",
        "chapter01", "chapter01", "sec:scale", status,
    ]


def write_chapter_scaffold(root: Path, first_sections: list[str] | None = None, prose: bool = False) -> tuple[Path, Path]:
    """Write the exact chapter filenames and a matching main file."""
    chapters = root / "chapters"
    chapters.mkdir()
    for index, (filename, title, label) in enumerate(CHAPTER_SPECS):
        sections = first_sections if index == 0 and first_sections is not None else SECTIONS
        lines = [f"\\chapter{{{title}}}", f"\\label{{{label}}}"]
        for section_index, section in enumerate(sections):
            lines.append(f"\\section{{{section}}}")
            if prose:
                lines.extend([
                    f"Đoạn văn minh họa cho mục {section_index + 1}.",
                    r"\begin{equation}q = x + 1\end{equation}",
                    r"\subsection{Chi tiết bổ sung}",
                    r"Nội dung tự do với \label{eq:detail}.",
                ])
        (chapters / filename).write_text("\n".join(lines) + "\n", encoding="utf-8")
    main = root / "main.tex"
    main.write_text(
        "\n".join(
            f"\\input{{chapters/part1/{Path(filename).stem}}}"
            for filename, _, _ in CHAPTER_SPECS
        ),
        encoding="utf-8",
    )
    return chapters, main


class ChapterAuditTests(unittest.TestCase):
    """Check the immutable Part I chapter scaffold contract."""

    def test_accepts_exact_project_scaffold(self) -> None:
        result = run_script("audit_chapters.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_accepts_prose_equations_and_subsections_between_required_commands(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            chapters, main = write_chapter_scaffold(Path(raw), prose=True)
            result = run_script(
                "audit_chapters.py", "--chapters", str(chapters), "--main", str(main)
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_accepts_optional_short_running_chapter_title(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            chapters, main = write_chapter_scaffold(Path(raw))
            first = chapters / CHAPTER_SPECS[0][0]
            content = first.read_text(encoding="utf-8")
            content = content.replace(
                rf"\chapter{{{CHAPTER_SPECS[0][1]}}}",
                rf"\chapter[Tựa ngắn]{{{CHAPTER_SPECS[0][1]}}}",
                1,
            )
            first.write_text(content, encoding="utf-8")
            result = run_script(
                "audit_chapters.py", "--chapters", str(chapters), "--main", str(main)
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_rejects_missing_reordered_and_duplicate_required_sections(self) -> None:
        variants = {
            "missing": SECTIONS[:-1],
            "reordered": [SECTIONS[1], SECTIONS[0], *SECTIONS[2:]],
            "duplicate": [SECTIONS[0], *SECTIONS],
        }
        for name, sections in variants.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as raw:
                chapters, main = write_chapter_scaffold(Path(raw), first_sections=sections)
                result = run_script(
                    "audit_chapters.py", "--chapters", str(chapters), "--main", str(main)
                )
                self.assertEqual(result.returncode, 1)
                self.assertIn("section", result.stdout.lower())

    def test_rejects_title_section_and_main_order_changes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters, main = write_chapter_scaffold(root)
            first = chapters / CHAPTER_SPECS[0][0]
            body = [r"\chapter{wrong}", r"\label{chap:inference-motivation}"]
            body.extend(f"\\section{{{section}}}" for section in reversed(SECTIONS))
            first.write_text("\n".join(body) + "\n", encoding="utf-8")
            main.write_text("", encoding="utf-8")
            result = run_script(
                "audit_chapters.py", "--chapters", str(chapters), "--main", str(main)
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("title", result.stdout.lower())
            self.assertIn("section", result.stdout.lower())
            self.assertIn("inclusion order", result.stdout.lower())

    def test_rejects_chapter_command_after_first_required_section(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            chapters, main = write_chapter_scaffold(Path(raw))
            first = chapters / CHAPTER_SPECS[0][0]
            lines = first.read_text(encoding="utf-8").splitlines()
            chapter = lines.pop(0)
            lines.insert(2, chapter)
            first.write_text("\n".join(lines) + "\n", encoding="utf-8")

            result = run_script(
                "audit_chapters.py", "--chapters", str(chapters), "--main", str(main)
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("chapter command must precede", result.stdout.lower())

    def test_rejects_chapter_label_after_first_required_section(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            chapters, main = write_chapter_scaffold(Path(raw))
            first = chapters / CHAPTER_SPECS[0][0]
            lines = first.read_text(encoding="utf-8").splitlines()
            label = lines.pop(1)
            lines.insert(2, label)
            first.write_text("\n".join(lines) + "\n", encoding="utf-8")

            result = run_script(
                "audit_chapters.py", "--chapters", str(chapters), "--main", str(main)
            )

            self.assertEqual(result.returncode, 1)
            self.assertIn("chapter label must precede", result.stdout.lower())


class RegistryContractTests(unittest.TestCase):
    """Check bidirectional macro/metadata validation and strict CSV parsing."""

    def test_terms_reject_unregistered_duplicate_first_and_anchor_order(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            terms = root / "terms.csv"
            write_csv(terms, TERM_HEADER, [term_row()])
            (chapters / "chapter01-topic.tex").write_text(
                "\\FirstTerm{ptq}{PTQ}\\label{sec:ptq}"
                "\\FirstTerm{ptq}{PTQ again}\\Term{missing}{missing}",
                encoding="utf-8",
            )
            result = run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 1)
            self.assertIn("unregistered", result.stdout.lower())
            self.assertIn("duplicate first", result.stdout.lower())
            self.assertIn("anchor must precede", result.stdout.lower())

    def test_terms_reject_metadata_chapter_mismatch_and_missing_anchor(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            terms = root / "terms.csv"
            write_csv(terms, TERM_HEADER, [term_row()])
            (chapters / "chapter02-topic.tex").write_text(
                "\\FirstTerm{ptq}{PTQ}", encoding="utf-8"
            )
            result = run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 1)
            self.assertIn("definition_chapter", result.stdout)
            self.assertIn("first_use_anchor", result.stdout)

    def test_terms_reject_malformed_width_and_incomplete_reviewed_row(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            terms = root / "terms.csv"
            terms.write_text(
                ",".join(TERM_HEADER) + "\n" + ",".join(term_row() + ["extra"]) + "\n",
                encoding="utf-8",
            )
            result = run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 1)
            self.assertIn("column", result.stdout.lower())

            incomplete = term_row()
            incomplete[4] = ""
            write_csv(terms, TERM_HEADER, [incomplete])
            result = run_script("audit_terms.py", "--csv", str(terms), "--chapters", str(chapters))
            self.assertEqual(result.returncode, 1)
            self.assertIn("required field 'definition'", result.stdout.lower())

    def test_symbols_reject_bidirectional_usage_and_anchor_contract(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            symbols = root / "symbols.csv"
            write_csv(symbols, SYMBOL_HEADER, [symbol_row()])
            (chapters / "chapter01-topic.tex").write_text(
                "\\Symbol{scale}{s}\\FirstSymbol{scale}{s}\\FirstSymbol{scale}{s}"
                "\\Symbol{missing}{m}\\label{sec:scale}",
                encoding="utf-8",
            )
            result = run_script(
                "audit_symbols.py", "--csv", str(symbols), "--chapters", str(chapters)
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("unregistered", result.stdout.lower())
            self.assertIn("duplicate first", result.stdout.lower())
            self.assertIn("before firstsymbol", result.stdout.lower())
            self.assertIn("anchor must precede", result.stdout.lower())

    def test_symbols_reject_malformed_width_incomplete_row_and_metadata_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            chapters = root / "chapters"
            chapters.mkdir()
            symbols = root / "symbols.csv"
            symbols.write_text(
                ",".join(SYMBOL_HEADER) + "\n" + ",".join(symbol_row() + ["extra"]) + "\n",
                encoding="utf-8",
            )
            result = run_script(
                "audit_symbols.py", "--csv", str(symbols), "--chapters", str(chapters)
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("column", result.stdout.lower())

            incomplete = symbol_row()
            incomplete[2] = ""
            write_csv(symbols, SYMBOL_HEADER, [incomplete])
            (chapters / "chapter02-topic.tex").write_text(
                "\\label{sec:scale}\\FirstSymbol{scale}{s}", encoding="utf-8"
            )
            result = run_script(
                "audit_symbols.py", "--csv", str(symbols), "--chapters", str(chapters)
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("required field 'meaning'", result.stdout.lower())
            self.assertIn("definition_chapter", result.stdout)


class GeneratorTests(unittest.TestCase):
    """Check deterministic generated artifacts and freshness modes."""

    def test_glossary_generator_detects_stale_then_generates_escaped_output(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            terms = root / "terms.csv"
            symbols = root / "symbols.csv"
            glossary_out = root / "glossary.tex"
            symbol_out = root / "symbols.tex"
            row = term_row("approved")
            row[1] = "range & clip_50%"
            write_csv(terms, TERM_HEADER, [row])
            symbol = symbol_row("approved")
            symbol[2] = "scale & range_50%"
            write_csv(symbols, SYMBOL_HEADER, [symbol])
            args = (
                "--terms", str(terms), "--symbols", str(symbols),
                "--glossary-output", str(glossary_out), "--symbol-output", str(symbol_out),
            )
            stale = run_script("generate_glossary.py", *args, "--check")
            self.assertEqual(stale.returncode, 1)
            self.assertIn("stale", stale.stdout.lower())
            self.assertFalse(glossary_out.exists())
            self.assertFalse(symbol_out.exists())
            generated = run_script("generate_glossary.py", *args)
            self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)
            glossary_tex = glossary_out.read_text(encoding="utf-8")
            symbol_tex = symbol_out.read_text(encoding="utf-8")
            self.assertIn(r"range \& clip\_50\%", glossary_tex)
            self.assertIn(r"scale \& range\_50\%", symbol_tex)
            self.assertIn(r"\markboth{Bảng thuật ngữ}{Bảng thuật ngữ}", glossary_tex)
            self.assertIn(r"\markboth{Bảng ký hiệu}{Bảng ký hiệu}", symbol_tex)
            fresh = run_script("generate_glossary.py", *args, "--check")
            self.assertEqual(fresh.returncode, 0, fresh.stdout + fresh.stderr)

    def test_glossary_generator_publishes_only_approved_rows(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            terms = root / "terms.csv"
            symbols = root / "symbols.csv"
            glossary_out = root / "glossary.tex"
            symbol_out = root / "symbols.tex"
            term_rows = []
            symbol_rows = []
            for status in ("draft", "reviewed", "approved"):
                term = term_row(status)
                term[0] = f"term-{status}"
                term[1] = f"TERM {status.upper()}"
                term_rows.append(term)
                symbol = symbol_row(status)
                symbol[0] = f"symbol-{status}"
                symbol[1] = f"s_{{{status}}}"
                symbol[2] = f"SYMBOL {status.upper()}"
                symbol_rows.append(symbol)
            write_csv(terms, TERM_HEADER, term_rows)
            write_csv(symbols, SYMBOL_HEADER, symbol_rows)
            result = run_script(
                "generate_glossary.py",
                "--terms", str(terms), "--symbols", str(symbols),
                "--glossary-output", str(glossary_out), "--symbol-output", str(symbol_out),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            glossary = glossary_out.read_text(encoding="utf-8")
            symbols_tex = symbol_out.read_text(encoding="utf-8")
            self.assertIn("TERM APPROVED", glossary)
            self.assertNotIn("TERM DRAFT", glossary)
            self.assertNotIn("TERM REVIEWED", glossary)
            self.assertIn("SYMBOL APPROVED", symbols_tex)
            self.assertNotIn("SYMBOL DRAFT", symbols_tex)
            self.assertNotIn("SYMBOL REVIEWED", symbols_tex)

    def test_glossary_is_sorted_by_english_term_not_registry_key(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            terms = root / "terms.csv"
            symbols = root / "symbols.csv"
            glossary_out = root / "glossary.tex"
            symbol_out = root / "symbols.tex"
            z_key_alpha = term_row("approved")
            z_key_alpha[0] = "z-key"
            z_key_alpha[1] = "Alpha term"
            a_key_zulu = term_row("approved")
            a_key_zulu[0] = "a-key"
            a_key_zulu[1] = "Zulu term"
            write_csv(terms, TERM_HEADER, [a_key_zulu, z_key_alpha])
            write_csv(symbols, SYMBOL_HEADER, [])
            result = run_script(
                "generate_glossary.py",
                "--terms", str(terms),
                "--symbols", str(symbols),
                "--glossary-output", str(glossary_out),
                "--symbol-output", str(symbol_out),
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            rendered = glossary_out.read_text(encoding="utf-8")
            self.assertLess(rendered.index("Alpha term"), rendered.index("Zulu term"))

    def test_example_verifier_detects_stale_then_generates_values(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            source = root / "examples.json"
            output = root / "values.tex"
            source.write_text(
                json.dumps({
                    "schema_version": 1,
                    "examples": [{
                        "key": "affine-positive",
                        "formula": "affine_quantize",
                        "inputs": {"value": "1.0", "scale": "0.1", "zero_point": 128},
                        "expected": {"value": 138},
                    }],
                }),
                encoding="utf-8",
            )
            args = ("--input", str(source), "--output", str(output))
            stale = run_script("verify_examples.py", *args, "--check")
            self.assertEqual(stale.returncode, 1)
            self.assertIn("stale", stale.stdout.lower())
            generated = run_script("verify_examples.py", *args)
            self.assertEqual(generated.returncode, 0, generated.stdout + generated.stderr)
            self.assertIn("ExampleAffinePositive", output.read_text(encoding="utf-8"))
            fresh = run_script("verify_examples.py", *args, "--check")
            self.assertEqual(fresh.returncode, 0, fresh.stdout + fresh.stderr)

    def test_example_macro_names_encode_digits_as_letters(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            source = root / "examples.json"
            output = root / "values.tex"
            source.write_text(
                json.dumps({
                    "schema_version": 1,
                    "examples": [{
                        "key": "int32-value",
                        "formula": "dot_product",
                        "inputs": {"lhs": [2], "rhs": [3]},
                        "expected": {"value": 6},
                    }],
                }),
                encoding="utf-8",
            )
            result = run_script(
                "verify_examples.py", "--input", str(source), "--output", str(output)
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            generated = output.read_text(encoding="utf-8")
            self.assertIn("ExampleIntThreeTwoValue", generated)
            self.assertNotRegex(generated, r"\\newcommand\{\\[A-Za-z]+\d")

    def test_verify_all_dry_run_lists_latex_without_executing_it(self) -> None:
        result = run_script("verify_all.py", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("latexmk", result.stdout)
        self.assertIn("audit_chapters.py", result.stdout)
        self.assertIn("DRY RUN", result.stdout)

    def test_verify_all_default_only_checks_generated_files(self) -> None:
        result = run_script("verify_all.py", "--dry-run")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        generated_lines = [
            line for line in result.stdout.splitlines()
            if "generate_glossary.py" in line or "verify_examples.py" in line
        ]
        self.assertEqual(len(generated_lines), 2)
        self.assertTrue(all("--check" in line for line in generated_lines))

    def test_verify_all_update_mode_writes_then_checks_generated_files(self) -> None:
        result = run_script("verify_all.py", "--dry-run", "--update-generated")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        glossary_lines = [line for line in result.stdout.splitlines() if "generate_glossary.py" in line]
        example_lines = [line for line in result.stdout.splitlines() if "verify_examples.py" in line]
        self.assertEqual(len(glossary_lines), 2)
        self.assertNotIn("--check", glossary_lines[0])
        self.assertIn("--check", glossary_lines[1])
        self.assertEqual(len(example_lines), 2)
        self.assertNotIn("--check", example_lines[0])
        self.assertIn("--check", example_lines[1])


if __name__ == "__main__":
    unittest.main()
