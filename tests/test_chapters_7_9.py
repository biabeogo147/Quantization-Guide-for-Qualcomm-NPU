"""Focused contracts for Chapters 7--9 and their verified examples."""

from __future__ import annotations

import importlib.util
import json
import unittest
from decimal import Decimal
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = PROJECT_ROOT / "scripts" / "verify_examples.py"
SPEC = importlib.util.spec_from_file_location("verify_examples_ch7_9", MODULE_PATH)
assert SPEC and SPEC.loader
verify_examples = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify_examples)


class ChapterSevenToNineNumericTests(unittest.TestCase):
    """Check the exact arithmetic used in the new worked examples."""

    def test_sample_extrema_accept_decimal_strings(self) -> None:
        values = ["0.1", "0.2", "0.4", "0.8", "4.0"]
        self.assertEqual(verify_examples.calculate({
            "formula": "sample_minimum", "inputs": {"values": values},
        }), Decimal("0.1"))
        self.assertEqual(verify_examples.calculate({
            "formula": "sample_maximum", "inputs": {"values": values},
        }), Decimal("4.0"))

    def test_nearest_rank_percentile_is_explicit(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "nearest_rank_index",
            "inputs": {"sample_count": 5, "percentile": "80"},
        }), 4)
        self.assertEqual(verify_examples.calculate({
            "formula": "nearest_rank_percentile",
            "inputs": {
                "values": ["0.1", "0.2", "0.4", "0.8", "4.0"],
                "percentile": "80",
            },
        }), Decimal("0.8"))

    def test_positive_calibration_range_includes_zero_for_unsigned_encoding(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "affine_scale",
            "inputs": {"real_min": "0", "real_max": "4.0", "q_min": 0, "q_max": 15},
        }), Decimal("4.0") / Decimal(15))
        self.assertEqual(verify_examples.calculate({
            "formula": "affine_scale",
            "inputs": {"real_min": "0", "real_max": "0.8", "q_min": 0, "q_max": 15},
        }), Decimal("0.8") / Decimal(15))
        document = json.loads(
            (PROJECT_ROOT / "examples" / "examples.json").read_text(encoding="utf-8")
        )
        by_key = {example["key"]: example for example in document["examples"]}
        self.assertEqual(
            by_key["calibration-minmax-scale"]["inputs"]["real_min"], "0"
        )
        self.assertEqual(
            by_key["calibration-percentile-scale"]["inputs"]["real_min"], "0"
        )

    def test_total_latency_sums_setup_partitions_and_transfers(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "total_latency",
            "inputs": {
                "setup": "2",
                "partitions": ["2", "3", "2"],
                "transfers": ["1.5", "1.5"],
            },
        }), Decimal("12.0"))
        document = json.loads(
            (PROJECT_ROOT / "examples" / "examples.json").read_text(encoding="utf-8")
        )
        by_key = {example["key"]: example for example in document["examples"]}
        self.assertEqual(
            by_key["partitioned-total-latency"]["inputs"]["partitions"],
            ["2", "3", "2"],
        )

    def test_total_latency_rejects_negative_components(self) -> None:
        with self.assertRaisesRegex(ValueError, "non-negative"):
            verify_examples.calculate({
                "formula": "total_latency",
                "inputs": {
                    "setup": "0", "partitions": ["-1"], "transfers": [],
                },
            })


class ChapterSevenToNineSourceTests(unittest.TestCase):
    """Prevent skeletal chapters or missing figure wiring from passing."""

    def test_chapters_are_substantive_and_use_the_planned_figures(self) -> None:
        requirements = {
            "chapter07-ptq-and-calibration.tex": (
                "figures/part1/ptq-calibration-pipeline",
                ("Post-Training Quantization", "MinMax", "Percentile", "QDQ"),
            ),
            "chapter08-qat-and-mixed-precision.tex": (
                "figures/part1/qat-fake-quantization",
                ("Quantization-Aware Training", "straight-through", "W8A16"),
            ),
            "chapter09-accelerator-constraints.tex": (
                "figures/part1/accelerator-partitioning",
                ("Execution Provider", "HTP", "EPContext", "T_{\\text{total}}"),
            ),
        }
        chapter_dir = PROJECT_ROOT / "chapters" / "part1"
        for filename, (figure, markers) in requirements.items():
            text = (chapter_dir / filename).read_text(encoding="utf-8")
            self.assertGreater(len(text), 8_000, filename)
            self.assertIn(figure, text)
            for marker in markers:
                self.assertIn(marker, text, f"{filename}: {marker}")

    def test_planned_figures_exist_and_have_caption_and_label(self) -> None:
        for filename in (
            "ptq-calibration-pipeline.tex",
            "qat-fake-quantization.tex",
            "accelerator-partitioning.tex",
        ):
            text = (PROJECT_ROOT / "figures" / "part1" / filename).read_text(
                encoding="utf-8"
            )
            self.assertIn(r"\caption{", text)
            self.assertIn(r"\label{fig:", text)


if __name__ == "__main__":
    unittest.main()
