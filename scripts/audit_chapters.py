#!/usr/bin/env python3
"""Audit the four-part chapter scaffold and inclusion order."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


import json
INDEX = json.loads((Path(__file__).resolve().parents[1] / "chapters/index.json").read_text(encoding="utf8"))
CHAPTERS = [(r["filename"],r["title"],r["label"]) for r in INDEX]
SECTIONS = [
    "Mục tiêu học tập", "Kiến thức tiên quyết", "Vấn đề cần giải quyết",
    "Khái niệm mới", "Giải thích trực giác", "Giải thích toán học",
    "Ví dụ số cụ thể", "Trường hợp thường gây hiểu nhầm",
    "Liên hệ với inference và NPU", "Tóm tắt chương",
    "Thuật ngữ mới của chương",
]


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chapters", type=Path, default=Path("chapters"))
    parser.add_argument("--main", type=Path, default=Path("main.tex"))
    return parser.parse_args()


def main() -> int:
    """Run the chapter audit."""
    args = parse_args()
    try:
        actual_files = sorted(args.chapters.rglob("*.tex"))
        main_text = args.main.read_text(encoding="utf-8")
    except OSError as exc:
        print(f"ERROR: cannot audit chapters: {exc}")
        return 2

    errors: list[str] = []
    expected_names = [item[0] for item in CHAPTERS]
    actual_names = [path.name for path in actual_files]
    if actual_names != expected_names:
        errors.append(f"chapter files mismatch: expected {expected_names}; found {actual_names}")

    chapter_pattern = re.compile(
        r"\\chapter(?:\s*\[[^\]]*\])?\s*\{([^{}]*)\}"
    )
    section_pattern = re.compile(r"\\section\s*\{([^{}]*)\}")
    for index, path in enumerate(actual_files[: len(CHAPTERS)]):
        expected_name, title, label = CHAPTERS[index]
        content = path.read_text(encoding="utf-8")
        chapter_matches = list(chapter_pattern.finditer(content))
        chapter_titles = [match.group(1) for match in chapter_matches]
        if chapter_titles != [title]:
            errors.append(
                f"{path.name}: expected exactly one matching chapter title"
            )
        matching_labels = list(re.finditer(
            rf"\\label\s*\{{\s*{re.escape(label)}\s*\}}", content
        ))
        if len(matching_labels) != 1:
            errors.append(
                f"{path.name}: expected exactly one matching label '{label}', "
                f"found {len(matching_labels)}"
            )
        section_matches = list(section_pattern.finditer(content))
        section_titles = [match.group(1) for match in section_matches]
        if section_titles != SECTIONS:
            errors.append(f"{path.name}: section headings or order mismatch")
        if len(chapter_matches) == 1 and len(matching_labels) == 1:
            chapter_position = chapter_matches[0].start()
            label_position = matching_labels[0].start()
            if chapter_position >= label_position:
                errors.append(
                    f"{path.name}: chapter command must precede matching chapter label"
                )
            if section_matches:
                first_section_position = section_matches[0].start()
                if chapter_position >= first_section_position:
                    errors.append(
                        f"{path.name}: chapter command must precede first required section"
                    )
                if label_position >= first_section_position:
                    errors.append(
                        f"{path.name}: chapter label must precede first required section"
                    )

    inclusion_pattern = re.compile(
        r"\\(?:input|include)\{chapters/part[1-4]/([^}]+)\}"
    )
    inclusions = inclusion_pattern.findall(main_text)
    expected_inclusions = [Path(name).stem for name in expected_names]
    if args.chapters == Path("chapters"):
        targets = [f"chapters/part{r['part']}/{Path(r['filename']).stem}" for r in INDEX]
        if re.findall(r"\\(?:input|include)\{(chapters/[^}]+)\}", main_text) != targets:
            errors.append("Unexpected chapter path or part")
    if inclusions != expected_inclusions:
        errors.append(
            f"main.tex inclusion order mismatch: expected {expected_inclusions}; found {inclusions}"
        )

    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        print(f"FAIL: chapter audit found {len(errors)} issue(s)")
        return 1
    print("PASS: exact 11-chapter scaffold and main.tex inclusion order verified")
    return 0


if __name__ == "__main__":
    sys.exit(main())
