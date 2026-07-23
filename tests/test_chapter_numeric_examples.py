"""Tests for the machine-readable examples introduced in Chapters 1--6."""

from __future__ import annotations

import importlib.util
import unittest
from decimal import Decimal
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = PROJECT_ROOT / "scripts" / "verify_examples.py"
SPEC = importlib.util.spec_from_file_location("verify_examples", MODULE_PATH)
assert SPEC and SPEC.loader
verify_examples = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify_examples)


class ChapterNumericExampleTests(unittest.TestCase):
    """Exercise exact, typed calculations used by the first three chapters."""

    def test_model_size_bytes(self) -> None:
        example = {
            "formula": "model_size_bytes",
            "inputs": {"parameter_count": 100_000_000, "bits_per_parameter": 8},
        }
        self.assertEqual(verify_examples.calculate(example), 100_000_000)

    def test_unsigned_and_twos_complement_boundaries(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "integer_unsigned_max", "inputs": {"bits": 8}
        }), 255)
        self.assertEqual(verify_examples.calculate({
            "formula": "signed_twos_complement_min", "inputs": {"bits": 8}
        }), -128)
        self.assertEqual(verify_examples.calculate({
            "formula": "signed_twos_complement_max", "inputs": {"bits": 8}
        }), 127)

    def test_matrix_vector_returns_each_output_component(self) -> None:
        example = {
            "formula": "matrix_vector",
            "inputs": {"matrix": [[1, -2, 3], [0, 4, -1]], "vector": [2, 1, -1]},
        }
        self.assertEqual(verify_examples.calculate(example), [-3, 5])

    def test_matrix_vector_rejects_shape_mismatch(self) -> None:
        example = {
            "formula": "matrix_vector",
            "inputs": {"matrix": [[1, 2], [3]], "vector": [1, 2]},
        }
        with self.assertRaisesRegex(ValueError, "rectangular"):
            verify_examples.calculate(example)

    def test_mac_count(self) -> None:
        example = {
            "formula": "mac_count",
            "inputs": {"output_elements": 2, "reduction_length": 3},
        }
        self.assertEqual(verify_examples.calculate(example), 6)

    def test_render_expands_vector_result_deterministically(self) -> None:
        rendered = verify_examples.render([("ExampleMatrixVector", [-3, 5])])
        self.assertIn(r"\newcommand{\ExampleMatrixVectorOne}{-3}", rendered)
        self.assertIn(r"\newcommand{\ExampleMatrixVectorTwo}{5}", rendered)

    def test_throughput_and_speedup_use_exact_decimal_arithmetic(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "throughput",
            "inputs": {"completed_work": 250, "elapsed_time": "5"},
        }), Decimal("50"))
        self.assertEqual(verify_examples.calculate({
            "formula": "speedup",
            "inputs": {"old_latency": "40", "new_latency": "25"},
        }), Decimal("1.6"))

    def test_ties_to_even_rounding(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "ties_to_even_round", "inputs": {"value": "2.5"}
        }), 2)
        self.assertEqual(verify_examples.calculate({
            "formula": "ties_to_even_round", "inputs": {"value": "3.5"}
        }), 4)

    def test_uniform_step(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "uniform_step",
            "inputs": {"lower": "-1", "upper": "1", "levels": 5},
        }), Decimal("0.5"))

    def test_twos_complement_encode_and_decode(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "two_complement_encode", "inputs": {"value": -5, "bits": 8}
        }), "11111011")
        self.assertEqual(verify_examples.calculate({
            "formula": "two_complement_decode", "inputs": {"code": 255, "bits": 8}
        }), -1)

    def test_render_accepts_verified_binary_string(self) -> None:
        rendered = verify_examples.render([("ExampleNegativeFiveBits", "11111011")])
        self.assertIn(r"\newcommand{\ExampleNegativeFiveBits}{11111011}", rendered)

    def test_affine_parameters_and_clipping(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "affine_scale",
            "inputs": {"real_min": "-1", "real_max": "1", "q_min": 0, "q_max": 4},
        }), Decimal("0.5"))
        self.assertEqual(verify_examples.calculate({
            "formula": "affine_zero_point",
            "inputs": {"real_min": "-1", "scale": "0.5", "q_min": 0},
        }), 2)
        self.assertEqual(verify_examples.calculate({
            "formula": "affine_quantize_clipped",
            "inputs": {"value": "1.4", "scale": "0.5", "zero_point": 2,
                       "q_min": 0, "q_max": 4},
        }), 4)

    def test_quantization_error_metrics(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "quantization_error",
            "inputs": {"original": "0.6", "reconstructed": "0.5"},
        }), Decimal("0.1"))
        self.assertEqual(verify_examples.calculate({
            "formula": "weighted_mse",
            "inputs": {"squared_error_groups": [
                {"squared_error": "4", "count": 20},
                {"squared_error": "1", "count": 20},
                {"squared_error": "0", "count": 1},
            ]},
        }), Decimal("100") / Decimal("41"))
        self.assertEqual(verify_examples.calculate({
            "formula": "weighted_mse",
            "inputs": {"squared_error_groups": [
                {"squared_error": "0", "count": 40},
                {"squared_error": "36", "count": 1},
            ]},
        }), Decimal("36") / Decimal("41"))

    def test_centered_integer_dot_bias_and_requantization(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "centered_dot_product",
            "inputs": {"lhs": [130, 126], "lhs_zero_point": 128,
                       "rhs": [3, 5], "rhs_zero_point": 0},
        }), -4)
        self.assertEqual(verify_examples.calculate({
            "formula": "bias_quantize",
            "inputs": {"bias": "0.75", "input_scale": "0.25", "weight_scale": "0.5"},
        }), 6)
        self.assertEqual(verify_examples.calculate({
            "formula": "requantize_accumulator",
            "inputs": {"accumulator": 2, "input_scale": "0.25", "weight_scale": "0.5",
                       "output_scale": "0.1", "output_zero_point": 128,
                       "q_min": 0, "q_max": 255},
        }), 130)

    def test_accumulator_bound(self) -> None:
        self.assertEqual(verify_examples.calculate({
            "formula": "accumulator_absolute_bound",
            "inputs": {"length": 1000, "max_abs_lhs": 128, "max_abs_rhs": 127},
        }), 16_256_000)


if __name__ == "__main__":
    unittest.main()
