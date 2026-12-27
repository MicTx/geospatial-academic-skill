#!/usr/bin/env python3
"""
Lint AGENT.md section/subsection numbering.

Validates:
  1. Every `### n.m` subsection's leading number `n` matches its parent `## n.` section.
  2. No duplicate `### n.m` subsection numbers within the doc.
  3. `## N.` top-level sections are present starting at 0 and sequential.

Exit 0 if clean, 1 with a printed report otherwise. Used by the eval criterion
`agent-md-numbering-consistent` to guard against renumber regressions.
"""

from __future__ import annotations

import re
import sys
from collections import Counter
from pathlib import Path


def lint(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    problems: list[str] = []
    current: str | None = None
    subs: list[str] = []

    for i, line in enumerate(lines, 1):
        h2 = re.match(r"## (\d+)\.", line)
        if h2:
            current = h2.group(1)
            continue
        h3 = re.match(r"### (\d+)\.(\d+)", line)
        if h3:
            n, m = h3.group(1), h3.group(2)
            subs.append(f"{n}.{m}")
            if current is None:
                problems.append(f"L{i}: subsection {n}.{m} has no preceding ## section")
            elif n != current:
                problems.append(
                    f"L{i}: subsection {n}.{m} under parent §{current} (prefix mismatch)"
                )

    dups = {k: v for k, v in Counter(subs).items() if v > 1}
    for num, count in dups.items():
        problems.append(f"duplicate subsection {num} appears {count} times")

    tops = [int(re.match(r"## (\d+)\.", l).group(1))
            for l in lines if re.match(r"## \d+\.", l)]
    if not tops:
        problems.append("no numbered sections")
    else:
        expected = list(range(len(tops)))
        if tops != expected:
            problems.append(
                f"top-level sections not sequential: {tops} (expected {expected})"
            )

    return problems


def main() -> int:
    path = Path(__file__).resolve().parent.parent / "AGENT.md"
    if not path.exists():
        print(f"ERROR: {path} not found", file=sys.stderr)
        return 1
    problems = lint(path)
    if problems:
        print(f"AGENT.md numbering issues ({len(problems)}):")
        for p in problems:
            print(f"  - {p}")
        return 1
    print("AGENT.md numbering consistent")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
