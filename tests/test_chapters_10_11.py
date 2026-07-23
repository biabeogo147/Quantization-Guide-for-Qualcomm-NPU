"""Focused contracts for Chapters 10--11 and their verified examples."""

from __future__ import annotations

import importlib.util
import json
import unittest
from decimal import Decimal
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = PROJECT_ROOT / "scripts" / "verify_examples.py"
SPEC = importlib.util.spec_from_file_location("verify_examples_ch10_11", MODULE_PATH)
assert SPEC and SPEC.loader
verify_examples = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify_examples)


class ChapterTenAndElevenNumericTests(unittest.TestCase):
    """Check exact arithmetic used by the ASR and evaluation chapters."""

    def test_audio_sample_and_frame_counts(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "audio_sample_count",
            "inputs": {"sample_rate": 16_000, "duration_seconds": "1.0"},
        }), 16_000)
        self.assertEqual(verify_examples.calculate({
            "formula": "frame_count",
            "inputs": {"sample_count": 16_000, "frame_length": 400,
                       "frame_hop": 160},
        }), 98)
        self.assertEqual(verify_examples.calculate({
            "formula": "frame_count",
            "inputs": {"sample_count": 399, "frame_length": 400,
                       "frame_hop": 160},
        }), 0)

    def test_edit_error_rate_and_rtf(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "edit_error_rate",
            "inputs": {"substitutions": 1, "deletions": 1,
                       "insertions": 1, "reference_units": 10},
        }), Decimal("0.3"))
        self.assertEqual(verify_examples.calculate({
            "formula": "real_time_factor",
            "inputs": {"processing_seconds": "2.4", "audio_seconds": "6.0"},
        }), Decimal("0.4"))

    def test_percent_reduction_and_amortized_latency(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "percent_reduction",
            "inputs": {"old_value": "40", "new_value": "25"},
        }), Decimal("37.5"))
        self.assertEqual(verify_examples.calculate({
            "formula": "amortized_latency",
            "inputs": {"startup": "120", "steady_per_run": "8", "run_count": 20},
        }), Decimal("14"))

    def test_invalid_denominators_are_rejected(self) -> None:
        invalid = (
            {"formula": "edit_error_rate", "inputs": {
                "substitutions": 0, "deletions": 0, "insertions": 0,
                "reference_units": 0,
            }},
            {"formula": "real_time_factor", "inputs": {
                "processing_seconds": "1", "audio_seconds": "0",
            }},
            {"formula": "percent_reduction", "inputs": {
                "old_value": "0", "new_value": "0",
            }},
            {"formula": "amortized_latency", "inputs": {
                "startup": "1", "steady_per_run": "1", "run_count": 0,
            }},
        )
        for example in invalid:
            with self.subTest(formula=example["formula"]), self.assertRaises(ValueError):
                verify_examples.calculate(example)

    def test_declared_examples_cover_required_worked_results(self) -> None:
        document = json.loads(
            (PROJECT_ROOT / "examples" / "examples.json").read_text(encoding="utf-8")
        )
        keys = {example["key"] for example in document["examples"]}
        required = {
            "asr-one-second-samples", "asr-one-second-frames", "asr-wer",
            "asr-rtf", "evaluation-speedup", "evaluation-latency-reduction",
            "evaluation-amortized-latency", "evaluation-pninetyfive-rank",
            "evaluation-pninetyfive-value",
        }
        self.assertTrue(required <= keys, required - keys)


class ChapterTenAndElevenSourceTests(unittest.TestCase):
    """Prevent skeletal chapters and missing figure wiring from passing."""

    def test_chapters_are_substantive_and_use_planned_figures(self) -> None:
        requirements = {
            "chapter10-asr-quantization.tex": (
                "figures/part1/asr-streaming-state",
                ("Automatic Speech Recognition", "Short-Time Fourier Transform",
                 "Word Error Rate", "Real-Time Factor"),
            ),
            "chapter11-evaluation-and-decision.tex": (
                "figures/part1/evidence-layers",
                ("acceptance gate", "nearest-rank", "provenance", "checksum"),
            ),
        }
        chapter_dir = PROJECT_ROOT / "chapters" / "part1"
        for filename, (figure, markers) in requirements.items():
            text = (chapter_dir / filename).read_text(encoding="utf-8")
            self.assertGreater(len(text), 12_000, filename)
            self.assertIn(figure, text)
            for marker in markers:
                self.assertIn(marker, text, f"{filename}: {marker}")

    def test_planned_figures_exist_and_have_caption_and_label(self) -> None:
        for filename in ("asr-streaming-state.tex", "evidence-layers.tex"):
            text = (PROJECT_ROOT / "figures" / "part1" / filename).read_text(
                encoding="utf-8"
            )
            self.assertIn(r"\caption{", text)
            self.assertIn(r"\label{fig:", text)


if __name__ == "__main__":
    unittest.main()
