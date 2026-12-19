"""Regression contracts for the publication-ready report edition."""

from __future__ import annotations

import csv
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = ROOT / "chapters"

CANONICAL_TITLES = {
    "chapter08-qat-and-mixed-precision.tex": "QAT, fake quantization và mixed precision",
    "chapter10-asr-quantization.tex": "Quantization cho ASR",
    "chapter11-evaluation-and-decision.tex": "Đánh giá và quyết định triển khai",
}

FORBIDDEN_PUBLICATION_PHRASES = (
    "Hướng dẫn đọc",
    "Câu hỏi và bài tập tự kiểm tra",
    "Phần II",
    "Phần~II",
    "sau một phê duyệt riêng",
    "bộ xác minh",
    "nguồn JSON bằng script kiểm tra",
    "macro sinh tự động",
)


class ReportStructureTests(unittest.TestCase):
    """Check the class, front matter, report style and public headings."""

    def test_main_uses_oneside_report_style_without_reading_guide(self) -> None:
        main = (ROOT / "main.tex").read_text(encoding="utf-8")
        self.assertIn(r"\documentclass[11pt,oneside,openany]{book}", main)
        self.assertIn(r"\input{preamble/report-style}", main)
        self.assertNotIn("reading-guide", main)

    def test_title_page_has_exact_title_subtitle_and_date(self) -> None:
        title = (ROOT / "frontmatter" / "titlepage.tex").read_text(encoding="utf-8")
        self.assertIn("Quantization Guide for Qualcomm NPU", title)
        self.assertIn("Nền tảng, phương pháp và quyết định triển khai", title)
        self.assertIn("22/07/2026", title)
        self.assertNotIn("Neural Processing Unit", title)

    def test_report_style_centralizes_symmetric_layout_and_plain_pages(self) -> None:
        style_path = ROOT / "preamble" / "report-style.tex"
        self.assertTrue(style_path.exists(), "missing centralized report style")
        style = style_path.read_text(encoding="utf-8") if style_path.exists() else ""
        for token in (
            "letterpaper", "left=25mm", "right=25mm", "includeheadfoot",
            r"\setstretch{1.17}", r"\fancypagestyle{plain}",
            r"\fancyhead[C]", r"\fancyfoot[C]", r"\raggedbottom",
        ):
            self.assertIn(token, style)
        self.assertNotRegex(style, r"fancy(?:head|foot)\[(?:LO|RE|LE|RO)\]")

    def test_text_and_math_fonts_are_libertinus(self) -> None:
        packages = (ROOT / "preamble" / "packages.tex").read_text(encoding="utf-8")
        self.assertRegex(packages, r"\\usepackage(?:\[[^\]]*\])?\{unicode-math\}")
        self.assertIn(r"\setmainfont{Libertinus Serif}", packages)
        self.assertIn(r"\setmathfont{Libertinus Math}", packages)

    def test_report_style_disables_paragraph_indentation(self) -> None:
        style = (ROOT / "preamble" / "report-style.tex").read_text(encoding="utf-8")
        self.assertIn(r"\setlength{\parindent}{0pt}", style)

    def test_canonical_chapter_titles_have_no_optional_variant(self) -> None:
        for filename, title in CANONICAL_TITLES.items():
            source = next(CHAPTERS.rglob(filename)).read_text(encoding="utf-8")
            self.assertIn(rf"\chapter{{{title}}}", source)
            self.assertNotRegex(source, r"^\\chapter\[[^]]+\]", filename)


class PublicationContentTests(unittest.TestCase):
    """Check removed internal material and standardized chapter endings."""

    def test_forbidden_publication_phrases_are_absent(self) -> None:
        public_files = [ROOT / "main.tex", ROOT / "README.md", *CHAPTERS.rglob("*.tex")]
        public_files.extend((ROOT / "planning").glob("*.md"))
        combined = "\n".join(path.read_text(encoding="utf-8") for path in public_files)
        for phrase in FORBIDDEN_PUBLICATION_PHRASES:
            self.assertNotIn(phrase, combined, phrase)

    def test_all_chapters_end_with_glossary_reference(self) -> None:
        expected = r"\hyperref[chap:glossary]{Bảng thuật ngữ}"
        for path in sorted(CHAPTERS.rglob("*.tex")):
            source = path.read_text(encoding="utf-8")
            self.assertEqual(source.count(r"\section{Thuật ngữ mới của chương}"), 1)
            tail = source.split(r"\section{Thuật ngữ mới của chương}", 1)[1]
            self.assertIn(expected, tail, path.name)

    def test_every_misconception_has_explicit_correction(self) -> None:
        for path in sorted(CHAPTERS.rglob("*.tex")):
            source = path.read_text(encoding="utf-8")
            section = source.split(r"\section{Trường hợp thường gây hiểu nhầm}", 1)[1]
            section = section.split(r"\section{Liên hệ với inference và NPU}", 1)[0]
            self.assertIn(r"\textbf{Hiểu nhầm:}", section, path.name)
            self.assertIn(r"\textbf{Đính chính:}", section, path.name)
            self.assertEqual(
                section.count(r"\textbf{Hiểu nhầm:}"),
                section.count(r"\textbf{Đính chính:}"),
                path.name,
            )

    def test_numbered_formula_groups_use_parameter_and_meaning_blocks(self) -> None:
        total = 0
        for path in sorted(CHAPTERS.rglob("*.tex")):
            source = path.read_text(encoding="utf-8")
            groups = list(re.finditer(r"\\begin\{(?:equation|align)\}.*?\\end\{(?:equation|align)\}", source, re.S))
            total += len(groups)
            for index, match in enumerate(groups):
                next_start = groups[index + 1].start() if index + 1 < len(groups) else len(source)
                following = source[match.end():next_start]
                self.assertIn("Trong đó:", following, f"{path.name}:{match.start()}")
                self.assertRegex(following, r"\\begin\{itemize\}\[leftmargin=\*,nosep\]")
                self.assertIn(r"\FormulaMeaning", following)
        self.assertEqual(total, 45)


class SymbolAndBackMatterTests(unittest.TestCase):
    """Check disambiguated symbols and generated back-matter contracts."""

    def test_ambiguous_bare_symbols_are_not_registered(self) -> None:
        with (ROOT / "glossary" / "symbols.csv").open(encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        offenders = [(row["key"], row["latex_symbol"]) for row in rows if row["latex_symbol"] in {"a", "b", "K", "L", "S", "n"}]
        self.assertEqual(offenders, [])
        self.assertEqual(sum(row["key"] == "benchmark-speedup" for row in rows), 0)
        self.assertEqual(sum(row["key"] == "speedup" and row["latex_symbol"] == r"\rho" for row in rows), 1)

    def test_glossary_generator_adds_labels_and_ragged_right_columns(self) -> None:
        generator = (ROOT / "scripts" / "generate_glossary.py").read_text(encoding="utf-8")
        self.assertIn(r'\label{chap:glossary}', generator)
        self.assertIn(r'\label{chap:symbols}', generator)
        self.assertIn(r"\RaggedRight\arraybackslash", generator)

    def test_numeric_formats_keeps_descriptions_outside_bit_boxes(self) -> None:
        source = (ROOT / "figures" / "part1" / "numeric-formats.tex").read_text(encoding="utf-8")

        import xml.etree.ElementTree as xml
        nodes = xml.parse(ROOT / "diagrams/numeric-formats.drawio").findall(".//mxCell[@vertex]")
        self.assertTrue(any("−127" in n.get("value") for n in nodes))
        for n in nodes:
            geometry = n.find("mxGeometry")
            self.assertLessEqual(float(geometry.get("x"))+float(geometry.get("width")),800)
        self.assertIn("diagrams/numeric-formats.pdf", source)
        self.assertIn("bit cao nhất tham gia trực tiếp với trọng số âm", source)
        self.assertTrue(any("UINT8" in n.get("value") for n in nodes))
        self.assertIn(r"\label{fig:numeric-formats}", source)
        self.assertIn(
            r"\caption{Sơ đồ khái niệm của định dạng nguyên và dấu phẩy động. Các vùng ở hàng cuối chỉ thể hiện ba vai trò, không biểu thị số bit của một định dạng cụ thể. Bù hai không tách thành trường dấu và trường độ lớn: bit cao nhất tham gia trực tiếp với trọng số âm.}",
            source,
        )


if __name__ == "__main__":
    unittest.main()
