"""Shared CSV and chapter-macro helpers for guide audits."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from pathlib import Path


REVIEW_STATUSES = {"draft", "reviewed", "approved"}


@dataclass(frozen=True)
class MacroUse:
    """A registry macro occurrence in deterministic chapter order."""

    kind: str
    key: str
    path: Path
    position: int
    order: tuple[int, int]


def read_registry(
    path: Path,
    expected_header: list[str],
    complete_exemptions: set[str],
) -> tuple[list[dict[str, str]], list[str]]:
    """Read a registry with exact-width and review-state validation."""
    errors: list[str] = []
    rows: list[dict[str, str]] = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, [])
        if header != expected_header:
            errors.append(
                "CSV header mismatch: expected "
                + ",".join(expected_header)
                + "; found "
                + ",".join(header)
            )
            return rows, errors
        for line_number, values in enumerate(reader, start=2):
            if not values or not any(value.strip() for value in values):
                continue
            if len(values) != len(expected_header):
                errors.append(
                    f"line {line_number}: expected {len(expected_header)} columns, "
                    f"found {len(values)}"
                )
            normalized = (values + [""] * len(expected_header))[: len(expected_header)]
            row = dict(zip(expected_header, (value.strip() for value in normalized)))
            row["_line_number"] = str(line_number)
            rows.append(row)

    seen: dict[str, int] = {}
    for row in rows:
        line_number = int(row["_line_number"])
        key = row["key"]
        normalized_key = key.casefold()
        if not key:
            errors.append(f"line {line_number}: required field 'key' is empty")
        elif normalized_key in seen:
            errors.append(
                f"line {line_number}: duplicate key '{key}' "
                f"(first seen on line {seen[normalized_key]})"
            )
        else:
            seen[normalized_key] = line_number

        status = row["review_status"].casefold()
        if status not in REVIEW_STATUSES:
            errors.append(
                f"line {line_number}: invalid review_status '{status}' "
                f"(expected one of: {', '.join(sorted(REVIEW_STATUSES))})"
            )
            continue
        if status in {"reviewed", "approved"}:
            for field in expected_header:
                if field in complete_exemptions:
                    continue
                if not row[field]:
                    errors.append(
                        f"line {line_number}: required field '{field}' is empty "
                        f"for review_status '{status}'"
                    )
    return rows, errors


def scan_macros(
    chapter_dir: Path,
    allowed_kinds: tuple[str, ...],
) -> tuple[list[MacroUse], dict[str, list[MacroUse]], list[Path]]:
    """Scan macros and labels in sorted chapter-file order."""
    files = sorted(chapter_dir.rglob("*.tex"))
    kind_pattern = "|".join(re.escape(kind) for kind in allowed_kinds)
    macro_pattern = re.compile(rf"\\({kind_pattern})\s*\{{\s*([^{{}}]+?)\s*\}}")
    label_pattern = re.compile(r"\\label\s*\{\s*([^{}]+?)\s*\}")
    uses: list[MacroUse] = []
    labels: dict[str, list[MacroUse]] = {}
    for file_index, path in enumerate(files):
        text = path.read_text(encoding="utf-8")
        for match in macro_pattern.finditer(text):
            uses.append(
                MacroUse(
                    kind=match.group(1),
                    key=match.group(2).strip(),
                    path=path,
                    position=match.start(),
                    order=(file_index, match.start()),
                )
            )
        for match in label_pattern.finditer(text):
            label = match.group(1).strip()
            labels.setdefault(label, []).append(
                MacroUse(
                    kind="label",
                    key=label,
                    path=path,
                    position=match.start(),
                    order=(file_index, match.start()),
                )
            )
    return uses, labels, files


def matching_chapters(files: list[Path], definition_chapter: str) -> list[Path]:
    """Resolve a metadata chapter token such as chapter07 to one source file."""
    return [
        path
        for path in files
        if path.stem == definition_chapter or path.stem.startswith(definition_chapter + "-")
    ]


def audit_macro_contract(
    rows: list[dict[str, str]],
    chapter_dir: Path,
    first_kind: str,
    ordinary_kinds: tuple[str, ...],
) -> list[str]:
    """Validate registry metadata against chapter macro use in both directions."""
    errors: list[str] = []
    all_kinds = (first_kind,) + ordinary_kinds
    uses, labels, files = scan_macros(chapter_dir, all_kinds)
    registry = {row["key"].casefold(): row for row in rows if row["key"]}

    for use in uses:
        if use.key.casefold() not in registry:
            errors.append(
                f"{use.path}: unregistered key '{use.key}' used by {use.kind}"
            )

    for normalized_key, row in registry.items():
        key_uses = [use for use in uses if use.key.casefold() == normalized_key]
        first_uses = [use for use in key_uses if use.kind == first_kind]
        ordinary_uses = [use for use in key_uses if use.kind in ordinary_kinds]
        status = row["review_status"].casefold()
        line_number = row["_line_number"]

        if len(first_uses) > 1:
            errors.append(f"key '{row['key']}': duplicate first definitions ({len(first_uses)})")
        if ordinary_uses and not first_uses:
            errors.append(
                f"key '{row['key']}': ordinary use has no preceding {first_kind}"
            )
        if status in {"reviewed", "approved"} and not first_uses:
            errors.append(
                f"line {line_number}: {status} key '{row['key']}' has no {first_kind} definition"
            )
        if first_uses and ordinary_uses and min(use.order for use in ordinary_uses) < first_uses[0].order:
            errors.append(f"key '{row['key']}': ordinary use occurs before {first_kind}")

        if not key_uses:
            continue
        definition_chapter = row["definition_chapter"]
        anchor = row["first_use_anchor"]
        if not definition_chapter:
            errors.append(
                f"line {line_number}: definition_chapter is required when key '{row['key']}' is used"
            )
        if not anchor:
            errors.append(
                f"line {line_number}: first_use_anchor is required when key '{row['key']}' is used"
            )
        matches = matching_chapters(files, definition_chapter) if definition_chapter else []
        if definition_chapter and len(matches) != 1:
            errors.append(
                f"key '{row['key']}': definition_chapter '{definition_chapter}' "
                f"matches {len(matches)} chapter files"
            )
        expected_path = matches[0] if len(matches) == 1 else None
        if first_uses and expected_path and first_uses[0].path != expected_path:
            errors.append(
                f"key '{row['key']}': definition_chapter metadata points to "
                f"{expected_path.name}, but {first_kind} is in {first_uses[0].path.name}"
            )

        anchor_uses = labels.get(anchor, []) if anchor else []
        if anchor and not anchor_uses:
            errors.append(
                f"key '{row['key']}': first_use_anchor '{anchor}' does not exist"
            )
        elif len(anchor_uses) > 1:
            errors.append(
                f"key '{row['key']}': first_use_anchor '{anchor}' is duplicated"
            )
        elif anchor_uses:
            anchor_use = anchor_uses[0]
            if expected_path and anchor_use.path != expected_path:
                errors.append(
                    f"key '{row['key']}': first_use_anchor '{anchor}' is not in "
                    f"definition_chapter '{definition_chapter}'"
                )
            if first_uses and anchor_use.order > first_uses[0].order:
                errors.append(
                    f"key '{row['key']}': first_use_anchor must precede {first_kind}"
                )
    return errors
