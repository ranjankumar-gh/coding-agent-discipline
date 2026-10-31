"""Check a claim→evidence table: every row's rung must be supported by its evidence.

usage: python kit/claim-evidence-table/check_table.py REPORT.md

Reads the first Markdown table in REPORT.md (columns: Claim, Rung, Evidence, Raised by),
prints one line per row and the report ceiling, and exits 1 if any row claims a rung its
evidence cannot support. It checks the form of the evidence, never its truth.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RUNGS = ["claimed", "checked statically", "ran", "effect observed"]
COMMAND = re.compile(r"`[^`]+`")
OUTPUT = re.compile(r"(?:->|→)\s*\"[^\"]+\"")
OBSERVED = re.compile(r"observed:\s*(\S.*)$", re.I)
STATUS_ONLY = re.compile(r"^\W*(?:pass(?:ed)?|ok|green|success|exit 0)\W*$", re.I)


def rule_failure(rung: str, evidence: str) -> str | None:
    """Why this evidence cannot support this rung, or None when it can."""
    if rung not in RUNGS:
        return f"unknown rung {rung!r}"
    named = evidence.strip().lower() not in ("", "none")
    if rung == "checked statically" and not named:
        return "a static check names what was read or linted"
    if rung in ("ran", "effect observed"):
        if not COMMAND.search(evidence):
            return "no command: a run names the command that ran"
        if not OUTPUT.search(evidence):
            return "no output line: a command alone is a plan, not a run"
    if rung == "effect observed":
        seen = OBSERVED.search(evidence)
        if not seen or STATUS_ONLY.match(seen.group(1)):
            return "no observed effect: a green status is not the effect"
    return None


def ceiling(rungs: list[str]) -> str:
    """The weakest rung: one unsupported clause caps the whole report."""
    return min(rungs, key=RUNGS.index, default="claimed")


def rows(markdown: str) -> list[list[str]]:
    """Cells of the first Markdown table in the text, header and divider dropped."""
    table: list[list[str]] = []
    for line in markdown.splitlines():
        if line.lstrip().startswith("|"):
            table.append([c.strip() for c in line.strip().strip("|").split("|")])
        elif table:
            break
    return [r for r in table[2:] if len(r) >= 4]


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: check_table.py REPORT.md", file=sys.stderr)
        return 2
    table = rows(Path(argv[0]).read_text(encoding="utf-8"))
    if not table:
        print(f"{argv[0]}: no claim table found", file=sys.stderr)
        return 2
    graded: list[str] = []
    rejected = 0
    for claim, rung, evidence, *_ in table:
        rung = rung.lower()
        why = rule_failure(rung, evidence)
        if why:
            rejected += 1
            print(f"REJECT  {claim} [{rung}]: {why}")
            rung = "claimed"
        else:
            print(f"ok      {claim} [{rung}]")
        graded.append(rung)
    print(f"report ceiling: {ceiling(graded)}")
    return 1 if rejected else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
