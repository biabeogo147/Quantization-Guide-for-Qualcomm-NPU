#!/usr/bin/env python3
"""Validate typed numeric examples and generate referenceable LaTeX values."""

from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import Decimal, InvalidOperation, ROUND_CEILING, ROUND_HALF_EVEN
from pathlib import Path
from typing import Any


ResultValue = int | Decimal | str | list[int]


DIGIT_NAMES = {
    "0": "Zero", "1": "One", "2": "Two", "3": "Three", "4": "Four",
    "5": "Five", "6": "Six", "7": "Seven", "8": "Eight", "9": "Nine",
}


def require_int(value: Any, field: str) -> int:
    """Return a strict JSON integer or raise a descriptive error."""
    if type(value) is not int:
        raise ValueError(f"{field} must be an integer")
    return value


def require_decimal(value: Any, field: str) -> Decimal:
    """Return a decimal encoded as a JSON string."""
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a decimal string")
    try:
        result = Decimal(value)
    except InvalidOperation as exc:
        raise ValueError(f"{field} is not a valid decimal string") from exc
    if not result.is_finite():
        raise ValueError(f"{field} must be finite")
    return result


def require_decimal_array(value: Any, field: str) -> list[Decimal]:
    """Return a non-empty array of finite decimal strings."""
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field} must be a non-empty array")
    return [require_decimal(item, f"{field}[]") for item in value]


def affine_quantize(value: Decimal, scale: Decimal, zero_point: int) -> int:
    """Apply affine quantization with ties-to-even rounding."""
    if scale <= 0:
        raise ValueError("scale must be positive")
    return int((value / scale).to_integral_value(rounding=ROUND_HALF_EVEN)) + zero_point


def calculate(example: dict[str, Any]) -> ResultValue:
    """Validate one typed formula and calculate its exact result."""
    formula = example.get("formula")
    inputs = example.get("inputs")
    if not isinstance(inputs, dict):
        raise ValueError("inputs must be an object")
    if formula in {"sample_minimum", "sample_maximum"}:
        values = require_decimal_array(inputs.get("values"), "inputs.values")
        return min(values) if formula == "sample_minimum" else max(values)
    if formula in {"nearest_rank_index", "nearest_rank_percentile"}:
        percentile = require_decimal(inputs.get("percentile"), "inputs.percentile")
        if not Decimal(0) < percentile <= Decimal(100):
            raise ValueError("inputs.percentile must be in (0, 100]")
        if formula == "nearest_rank_index":
            sample_count = require_int(inputs.get("sample_count"), "inputs.sample_count")
            if sample_count <= 0:
                raise ValueError("inputs.sample_count must be positive")
            return int(
                (percentile * Decimal(sample_count) / Decimal(100)).to_integral_value(
                    rounding=ROUND_CEILING
                )
            )
        values = sorted(require_decimal_array(inputs.get("values"), "inputs.values"))
        rank = int(
            (percentile * Decimal(len(values)) / Decimal(100)).to_integral_value(
                rounding=ROUND_CEILING
            )
        )
        return values[rank - 1]
    if formula == "total_latency":
        setup = require_decimal(inputs.get("setup"), "inputs.setup")
        partitions_raw = inputs.get("partitions")
        transfers_raw = inputs.get("transfers")
        if not isinstance(partitions_raw, list) or not isinstance(transfers_raw, list):
            raise ValueError("inputs.partitions and inputs.transfers must be arrays")
        partitions = [
            require_decimal(item, "inputs.partitions[]") for item in partitions_raw
        ]
        transfers = [require_decimal(item, "inputs.transfers[]") for item in transfers_raw]
        components = [setup, *partitions, *transfers]
        if any(component < 0 for component in components):
            raise ValueError("latency components must be non-negative")
        return sum(components, Decimal(0))
    if formula == "audio_sample_count":
        sample_rate = require_int(inputs.get("sample_rate"), "inputs.sample_rate")
        duration = require_decimal(inputs.get("duration_seconds"), "inputs.duration_seconds")
        if sample_rate <= 0 or duration < 0:
            raise ValueError("sample rate must be positive and duration non-negative")
        count = Decimal(sample_rate) * duration
        integral = count.to_integral_value()
        if count != integral:
            raise ValueError("sample rate times duration must be an integer sample count")
        return int(integral)
    if formula == "frame_count":
        sample_count = require_int(inputs.get("sample_count"), "inputs.sample_count")
        frame_length = require_int(inputs.get("frame_length"), "inputs.frame_length")
        frame_hop = require_int(inputs.get("frame_hop"), "inputs.frame_hop")
        if sample_count < 0 or frame_length <= 0 or frame_hop <= 0:
            raise ValueError("sample count must be non-negative; frame sizes must be positive")
        if sample_count < frame_length:
            return 0
        return 1 + (sample_count - frame_length) // frame_hop
    if formula == "edit_error_rate":
        substitutions = require_int(inputs.get("substitutions"), "inputs.substitutions")
        deletions = require_int(inputs.get("deletions"), "inputs.deletions")
        insertions = require_int(inputs.get("insertions"), "inputs.insertions")
        reference_units = require_int(inputs.get("reference_units"), "inputs.reference_units")
        if min(substitutions, deletions, insertions) < 0 or reference_units <= 0:
            raise ValueError("edit counts must be non-negative and reference units positive")
        return Decimal(substitutions + deletions + insertions) / Decimal(reference_units)
    if formula == "real_time_factor":
        processing = require_decimal(inputs.get("processing_seconds"), "inputs.processing_seconds")
        audio = require_decimal(inputs.get("audio_seconds"), "inputs.audio_seconds")
        if processing < 0 or audio <= 0:
            raise ValueError("processing time must be non-negative and audio duration positive")
        return processing / audio
    if formula == "percent_reduction":
        old_value = require_decimal(inputs.get("old_value"), "inputs.old_value")
        new_value = require_decimal(inputs.get("new_value"), "inputs.new_value")
        if old_value <= 0 or new_value < 0:
            raise ValueError("old value must be positive and new value non-negative")
        return (old_value - new_value) * Decimal(100) / old_value
    if formula == "amortized_latency":
        startup = require_decimal(inputs.get("startup"), "inputs.startup")
        steady = require_decimal(inputs.get("steady_per_run"), "inputs.steady_per_run")
        run_count = require_int(inputs.get("run_count"), "inputs.run_count")
        if startup < 0 or steady < 0 or run_count <= 0:
            raise ValueError("latencies must be non-negative and run count positive")
        return startup / Decimal(run_count) + steady
    if formula in {"affine_quantize", "requantize"}:
        value = require_decimal(inputs.get("value"), "inputs.value")
        scale = require_decimal(inputs.get("scale"), "inputs.scale")
        zero_point = require_int(inputs.get("zero_point"), "inputs.zero_point")
        return affine_quantize(value, scale, zero_point)
    if formula == "affine_dequantize":
        code = require_int(inputs.get("code"), "inputs.code")
        scale = require_decimal(inputs.get("scale"), "inputs.scale")
        zero_point = require_int(inputs.get("zero_point"), "inputs.zero_point")
        if scale <= 0:
            raise ValueError("scale must be positive")
        return scale * Decimal(code - zero_point)
    if formula == "affine_scale":
        real_min = require_decimal(inputs.get("real_min"), "inputs.real_min")
        real_max = require_decimal(inputs.get("real_max"), "inputs.real_max")
        q_min = require_int(inputs.get("q_min"), "inputs.q_min")
        q_max = require_int(inputs.get("q_max"), "inputs.q_max")
        if real_max <= real_min or q_max <= q_min:
            raise ValueError("real_max and q_max must exceed their lower bounds")
        return (real_max - real_min) / Decimal(q_max - q_min)
    if formula == "affine_zero_point":
        real_min = require_decimal(inputs.get("real_min"), "inputs.real_min")
        scale = require_decimal(inputs.get("scale"), "inputs.scale")
        q_min = require_int(inputs.get("q_min"), "inputs.q_min")
        if scale <= 0:
            raise ValueError("scale must be positive")
        return int((Decimal(q_min) - real_min / scale).to_integral_value(
            rounding=ROUND_HALF_EVEN
        ))
    if formula == "affine_quantize_clipped":
        value = require_decimal(inputs.get("value"), "inputs.value")
        scale = require_decimal(inputs.get("scale"), "inputs.scale")
        zero_point = require_int(inputs.get("zero_point"), "inputs.zero_point")
        q_min = require_int(inputs.get("q_min"), "inputs.q_min")
        q_max = require_int(inputs.get("q_max"), "inputs.q_max")
        if q_max < q_min:
            raise ValueError("q_max must not be below q_min")
        return min(q_max, max(q_min, affine_quantize(value, scale, zero_point)))
    if formula == "quantization_error":
        original = require_decimal(inputs.get("original"), "inputs.original")
        reconstructed = require_decimal(inputs.get("reconstructed"), "inputs.reconstructed")
        return original - reconstructed
    if formula == "weighted_mse":
        groups = inputs.get("squared_error_groups")
        if not isinstance(groups, list) or not groups:
            raise ValueError("inputs.squared_error_groups must be a non-empty array")
        weighted_sum = Decimal(0)
        total_count = 0
        for group in groups:
            if not isinstance(group, dict):
                raise ValueError("each squared-error group must be an object")
            squared_error = require_decimal(group.get("squared_error"), "squared_error")
            count = require_int(group.get("count"), "count")
            if squared_error < 0 or count < 0:
                raise ValueError("squared errors and counts must be non-negative")
            weighted_sum += squared_error * count
            total_count += count
        if total_count == 0:
            raise ValueError("weighted MSE needs at least one sample")
        return weighted_sum / Decimal(total_count)
    if formula == "dot_product":
        lhs = inputs.get("lhs")
        rhs = inputs.get("rhs")
        if not isinstance(lhs, list) or not isinstance(rhs, list) or len(lhs) != len(rhs):
            raise ValueError("inputs.lhs and inputs.rhs must be equal-length arrays")
        if not lhs:
            raise ValueError("dot-product arrays must not be empty")
        left = [require_int(value, "inputs.lhs[]") for value in lhs]
        right = [require_int(value, "inputs.rhs[]") for value in rhs]
        return sum(a * b for a, b in zip(left, right))
    if formula == "centered_dot_product":
        lhs = inputs.get("lhs")
        rhs = inputs.get("rhs")
        if not isinstance(lhs, list) or not isinstance(rhs, list) or len(lhs) != len(rhs):
            raise ValueError("inputs.lhs and inputs.rhs must be equal-length arrays")
        if not lhs:
            raise ValueError("centered dot-product arrays must not be empty")
        lhs_zero_point = require_int(inputs.get("lhs_zero_point"), "inputs.lhs_zero_point")
        rhs_zero_point = require_int(inputs.get("rhs_zero_point"), "inputs.rhs_zero_point")
        left = [require_int(value, "inputs.lhs[]") for value in lhs]
        right = [require_int(value, "inputs.rhs[]") for value in rhs]
        return sum((a - lhs_zero_point) * (b - rhs_zero_point)
                   for a, b in zip(left, right))
    if formula == "bias_quantize":
        bias = require_decimal(inputs.get("bias"), "inputs.bias")
        input_scale = require_decimal(inputs.get("input_scale"), "inputs.input_scale")
        weight_scale = require_decimal(inputs.get("weight_scale"), "inputs.weight_scale")
        combined_scale = input_scale * weight_scale
        if combined_scale <= 0:
            raise ValueError("input and weight scales must be positive")
        return int((bias / combined_scale).to_integral_value(rounding=ROUND_HALF_EVEN))
    if formula == "requantize_accumulator":
        accumulator = require_int(inputs.get("accumulator"), "inputs.accumulator")
        input_scale = require_decimal(inputs.get("input_scale"), "inputs.input_scale")
        weight_scale = require_decimal(inputs.get("weight_scale"), "inputs.weight_scale")
        output_scale = require_decimal(inputs.get("output_scale"), "inputs.output_scale")
        output_zero_point = require_int(inputs.get("output_zero_point"), "inputs.output_zero_point")
        q_min = require_int(inputs.get("q_min"), "inputs.q_min")
        q_max = require_int(inputs.get("q_max"), "inputs.q_max")
        if input_scale <= 0 or weight_scale <= 0 or output_scale <= 0:
            raise ValueError("all scales must be positive")
        if q_max < q_min:
            raise ValueError("q_max must not be below q_min")
        real_code = Decimal(accumulator) * input_scale * weight_scale / output_scale
        code = int(real_code.to_integral_value(rounding=ROUND_HALF_EVEN)) + output_zero_point
        return min(q_max, max(q_min, code))
    if formula == "accumulator_absolute_bound":
        length = require_int(inputs.get("length"), "inputs.length")
        max_abs_lhs = require_int(inputs.get("max_abs_lhs"), "inputs.max_abs_lhs")
        max_abs_rhs = require_int(inputs.get("max_abs_rhs"), "inputs.max_abs_rhs")
        if length < 0 or max_abs_lhs < 0 or max_abs_rhs < 0:
            raise ValueError("bound inputs must be non-negative")
        return length * max_abs_lhs * max_abs_rhs
    if formula == "model_size_bytes":
        parameter_count = require_int(inputs.get("parameter_count"), "inputs.parameter_count")
        bits = require_int(inputs.get("bits_per_parameter"), "inputs.bits_per_parameter")
        if parameter_count < 0 or bits <= 0:
            raise ValueError("parameter_count must be non-negative and bits_per_parameter positive")
        total_bits = parameter_count * bits
        if total_bits % 8:
            raise ValueError("model size must contain a whole number of bytes")
        return total_bits // 8
    if formula in {
        "integer_unsigned_max", "signed_twos_complement_min", "signed_twos_complement_max"
    }:
        bits = require_int(inputs.get("bits"), "inputs.bits")
        if bits <= 0:
            raise ValueError("inputs.bits must be positive")
        if formula == "integer_unsigned_max":
            return 2**bits - 1
        if formula == "signed_twos_complement_min":
            return -(2 ** (bits - 1))
        return 2 ** (bits - 1) - 1
    if formula == "matrix_vector":
        matrix = inputs.get("matrix")
        vector = inputs.get("vector")
        if not isinstance(matrix, list) or not matrix or not isinstance(vector, list) or not vector:
            raise ValueError("inputs.matrix and inputs.vector must be non-empty arrays")
        width = len(vector)
        typed_vector = [require_int(value, "inputs.vector[]") for value in vector]
        typed_rows: list[list[int]] = []
        for row in matrix:
            if not isinstance(row, list) or len(row) != width:
                raise ValueError("inputs.matrix must be rectangular and match inputs.vector")
            typed_rows.append([require_int(value, "inputs.matrix[][]") for value in row])
        return [sum(a * b for a, b in zip(row, typed_vector)) for row in typed_rows]
    if formula == "mac_count":
        output_elements = require_int(inputs.get("output_elements"), "inputs.output_elements")
        reduction_length = require_int(inputs.get("reduction_length"), "inputs.reduction_length")
        if output_elements < 0 or reduction_length < 0:
            raise ValueError("MAC dimensions must be non-negative")
        return output_elements * reduction_length
    if formula == "throughput":
        completed_work = require_int(inputs.get("completed_work"), "inputs.completed_work")
        elapsed_time = require_decimal(inputs.get("elapsed_time"), "inputs.elapsed_time")
        if completed_work < 0 or elapsed_time <= 0:
            raise ValueError("completed_work must be non-negative and elapsed_time positive")
        return Decimal(completed_work) / elapsed_time
    if formula == "speedup":
        old_latency = require_decimal(inputs.get("old_latency"), "inputs.old_latency")
        new_latency = require_decimal(inputs.get("new_latency"), "inputs.new_latency")
        if old_latency <= 0 or new_latency <= 0:
            raise ValueError("latencies must be positive")
        return old_latency / new_latency
    if formula == "ties_to_even_round":
        value = require_decimal(inputs.get("value"), "inputs.value")
        return int(value.to_integral_value(rounding=ROUND_HALF_EVEN))
    if formula == "uniform_step":
        lower = require_decimal(inputs.get("lower"), "inputs.lower")
        upper = require_decimal(inputs.get("upper"), "inputs.upper")
        levels = require_int(inputs.get("levels"), "inputs.levels")
        if upper <= lower or levels < 2:
            raise ValueError("upper must exceed lower and levels must be at least 2")
        return (upper - lower) / Decimal(levels - 1)
    if formula in {"two_complement_encode", "two_complement_decode"}:
        bits = require_int(inputs.get("bits"), "inputs.bits")
        if bits <= 0:
            raise ValueError("inputs.bits must be positive")
        modulus = 2**bits
        if formula == "two_complement_encode":
            value = require_int(inputs.get("value"), "inputs.value")
            if not -(2 ** (bits - 1)) <= value <= 2 ** (bits - 1) - 1:
                raise ValueError("inputs.value is outside the signed two's-complement range")
            return format(value % modulus, f"0{bits}b")
        code = require_int(inputs.get("code"), "inputs.code")
        if not 0 <= code < modulus:
            raise ValueError("inputs.code is outside the unsigned code range")
        return code - modulus if code >= 2 ** (bits - 1) else code
    raise ValueError(f"unsupported formula '{formula}'")


def expected_value(example: dict[str, Any], actual: ResultValue) -> ResultValue:
    """Validate and return the expected value using the result's exact type."""
    expected = example.get("expected")
    if not isinstance(expected, dict) or "value" not in expected:
        raise ValueError("expected.value is required")
    if isinstance(actual, list):
        values = expected["value"]
        if not isinstance(values, list):
            raise ValueError("expected.value must be an array")
        return [require_int(value, "expected.value[]") for value in values]
    if isinstance(actual, str):
        value = expected["value"]
        if not isinstance(value, str):
            raise ValueError("expected.value must be a string")
        return value
    if isinstance(actual, Decimal):
        return require_decimal(expected["value"], "expected.value")
    return require_int(expected["value"], "expected.value")


def macro_name(key: str) -> str:
    """Convert a kebab-case example key to a deterministic LaTeX macro name."""
    parts = [part for part in re.split(r"[^A-Za-z0-9]+", key) if part]
    if not parts:
        raise ValueError("example key must contain ASCII letters or digits")
    encoded_parts = []
    for part in parts:
        encoded = "".join(DIGIT_NAMES.get(character, character) for character in part)
        encoded_parts.append(encoded[:1].upper() + encoded[1:])
    return "Example" + "".join(encoded_parts)


def load_and_verify(path: Path) -> list[tuple[str, ResultValue]]:
    """Load the machine-readable source and verify every declared result."""
    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or document.get("schema_version") != 1:
        raise ValueError("schema_version must be 1")
    examples = document.get("examples")
    if not isinstance(examples, list):
        raise ValueError("examples must be an array")
    results: list[tuple[str, ResultValue]] = []
    seen_keys: set[str] = set()
    seen_macros: set[str] = set()
    for index, example in enumerate(examples):
        if not isinstance(example, dict):
            raise ValueError(f"examples[{index}] must be an object")
        key = example.get("key")
        if not isinstance(key, str) or not key:
            raise ValueError(f"examples[{index}].key must be a non-empty string")
        if key in seen_keys:
            raise ValueError(f"duplicate example key '{key}'")
        seen_keys.add(key)
        macro = macro_name(key)
        if macro in seen_macros:
            raise ValueError(f"example keys collide at LaTeX macro '{macro}'")
        seen_macros.add(macro)
        actual = calculate(example)
        expected = expected_value(example, actual)
        if actual != expected:
            raise ValueError(f"example '{key}' expected {expected}, calculated {actual}")
        results.append((macro, actual))
    return results


def render(results: list[tuple[str, ResultValue]]) -> str:
    """Render verified results as deterministic LaTeX commands."""
    lines = ["% Generated by scripts/verify_examples.py; do not edit manually."]
    for macro, value in sorted(results):
        if isinstance(value, list):
            for index, component in enumerate(value, start=1):
                suffix = "".join(DIGIT_NAMES[digit] for digit in str(index))
                lines.append(rf"\newcommand{{\{macro}{suffix}}}{{{component}}}")
        else:
            lines.append(rf"\newcommand{{\{macro}}}{{{value}}}")
    lines.append("")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("examples/examples.json"))
    parser.add_argument("--output", type=Path, default=Path("examples/generated-values.tex"))
    parser.add_argument("--check", action="store_true", help="fail instead of writing stale output")
    return parser.parse_args()


def main() -> int:
    """Validate examples, then generate or freshness-check their LaTeX values."""
    args = parse_args()
    try:
        results = load_and_verify(args.input)
        content = render(results)
        existing = args.output.read_text(encoding="utf-8") if args.output.exists() else None
        if args.check:
            if existing != content:
                print(f"FAIL: stale generated output: {args.output}")
                return 1
        else:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(content, encoding="utf-8", newline="\n")
            print(f"WROTE: {args.output}")
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"FAIL: numeric example verification: {exc}")
        return 1
    action = "checked" if args.check else "generated"
    print(f"PASS: {action} {len(results)} verified numeric example(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
