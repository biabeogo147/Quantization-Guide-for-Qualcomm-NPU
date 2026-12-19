#!/usr/bin/env python3
"""Run the complete portable verification workflow for the guide."""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def commands(python: str, update_generated: bool = False) -> list[list[str]]:
    """Return verification commands in their required execution order."""
    result = [
        [python, "-m", "unittest", "discover", "-s", "tests", "-v"],
    ]
    if update_generated:
        result.extend(
            [
                [python, "scripts/generate_glossary.py"],
                [python, "scripts/verify_examples.py"],
            ]
        )
    result.extend([
        [python, "scripts/generate_glossary.py", "--check"],
        [python, "scripts/verify_examples.py", "--check"],
        [python, "scripts/matrices.py"],
        [python, "scripts/audit_terms.py"],
        [python, "scripts/audit_symbols.py"],
        [python, "scripts/audit_chapters.py"],
        [python, "-m", "compileall", "-q", "scripts", "tests"],
        ["latexmk", "-r", "latexmkrc", "-outdir=build", "-C", "main.tex"],
        ["latexmk", "-r", "latexmkrc", "-outdir=build", "main.tex"],
        [python, "scripts/audit_latex_log.py", "build/main.log"],
    ])
    return result


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dry-run", action="store_true", help="print commands without executing them"
    )
    parser.add_argument(
        "--update-generated",
        action="store_true",
        help="write generated source artifacts before checking them",
    )
    return parser.parse_args()


def main() -> int:
    """Print or execute every verification command, stopping at first failure."""
    args = parse_args()
    for command in commands(sys.executable, update_generated=args.update_generated):
        rendered = subprocess.list2cmdline(command)
        if args.dry_run:
            print(f"DRY RUN: {rendered}")
            continue
        print(f"RUN: {rendered}", flush=True)
        try:
            result = subprocess.run(command, cwd=PROJECT_ROOT, check=False)
        except OSError as exc:
            print(f"ERROR: cannot run command: {exc}")
            return 2
        if result.returncode != 0:
            print(f"FAIL: command exited {result.returncode}: {rendered}")
            return 1
    action = "listed" if args.dry_run else "completed"
    print(f"PASS: verification workflow {action}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
