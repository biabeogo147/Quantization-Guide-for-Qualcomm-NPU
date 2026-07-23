#!/usr/bin/env python3
"""Fail a build when a LaTeX log contains unresolved or fatal diagnostics."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


CHECKS = (
    ("undefined reference", re.compile(r"Reference [`'][^`']+['`] .*undefined|There were undefined references", re.IGNORECASE)),
    ("undefined citation", re.compile(r"Citation [`'][^`']+['`] .*undefined|undefined citations", re.IGNORECASE)),
    ("duplicate label", re.compile(r"Label [`'][^`']+['`] multiply defined|multiply-defined labels", re.IGNORECASE)),
    ("fatal LaTeX error", re.compile(r"^! |Fatal error occurred|Emergency stop|Undefined control sequence|^Package\s+\S+\s+Error:", re.IGNORECASE | re.MULTILINE)),
    ("missing character", re.compile(r"Missing character:", re.IGNORECASE)),
)
OVERFULL_PATTERN = re.compile(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", re.IGNORECASE)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="path to the main LaTeX log")
    return parser.parse_args()


def main() -> int:
    """Audit the requested log and return a stable process exit code."""
    args = parse_args()
    try:
        content = args.log.read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"ERROR: cannot read LaTeX log: {exc}")
        return 2

    findings = [name for name, pattern in CHECKS if pattern.search(content)]
    if any(float(match.group(1)) > 1.0 for match in OVERFULL_PATTERN.finditer(content)):
        findings.append("overfull hbox greater than 1 pt")
    if findings:
        for finding in findings:
            print(f"FAIL: {finding} detected in {args.log}")
        print(f"FAIL: LaTeX log audit found {len(findings)} issue class(es)")
        return 1
    print(f"PASS: no unresolved references, citations, duplicate labels, missing characters, significant overfull boxes, or fatal errors in {args.log}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
