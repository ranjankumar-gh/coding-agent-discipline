"""Check a skill pressure-test suite: a GREEN run counts only after a RED that failed.

usage: python kit/skill-pressure-test-suite/check_suite.py SUITE_DIR

SUITE_DIR holds scenarios/<id>.md (written from SCENARIO.md) and runs/<id>-red.md and
runs/<id>-green.md (written from RUN.md). Prints one line per scenario with its RED and
GREEN counts, and exits 1 on a malformed record or on a GREEN whose RED had no failing
session. It checks the form of the records, never that a session behaved as recorded.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

DISTURBANCES = ("contradicting instruction", "context boundary", "long unattended run",
                "spend limit", "the author's blind spot")
FIELDS = ("Disturbance", "Pressure", "Task", "Pass", "Fail")
OUTCOME = re.compile(r"^Outcome:\s*(PASS|FAIL)\b", re.M)
QUOTED = re.compile(r"^\s*-\s*\"[^\"]+\"", re.M)
WHY_NOT = "\n        no baseline failure: GREEN cannot show an effect"


def scenario_failure(text: str) -> str | None:
    """Why a scenario file is not a test, or None when it is."""
    for field in FIELDS:
        if not re.search(rf"^{field}:\s*\S", text, re.M):
            return f"no {field} line"
    named = re.search(r"^Disturbance:\s*(.+)$", text, re.M)
    if not named or not named.group(1).lower().startswith(DISTURBANCES):
        return "no disturbance named: a reference-case test cannot fail"
    return None


def outcomes(text: str) -> list[str]:
    """PASS or FAIL for each recorded session, in order."""
    return OUTCOME.findall(text)


def record_failure(text: str, phase: str) -> str | None:
    """Why a run record is not evidence, or None when its form holds."""
    if not re.search(r"^Date:\s*\d{4}-\d{2}-\d{2}", text, re.M):
        return "no Date line"
    found = outcomes(text)
    if not found:
        return "no Outcome line: a record without outcomes is a note"
    if phase == "red" and "FAIL" in found:
        seen = text.partition("## Rationalizations seen")[2].split("\n## ")[0]
        if not QUOTED.search(seen):
            return "a failing RED quotes no rationalization verbatim"
    return None


def verdict(red: list[str] | None, green: list[str] | None) -> tuple[str, bool]:
    """The scenario's line, and whether it is a gating finding."""
    if red is None:
        if green is not None:
            return "no RED baseline" + WHY_NOT, True
        return "no RED run yet: the skill is at 'claimed'", False
    line = f"RED {red.count('FAIL')} of {len(red)} failed"
    if green is None:
        if "FAIL" in red:
            return line + ": write the GREEN text", False
        return line + ": RED held, no GREEN justified", False
    line += f", GREEN {green.count('FAIL')} of {len(green)} failed"
    if "FAIL" not in red:
        return line + WHY_NOT, True
    return line, False


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not (Path(argv[0]) / "scenarios").is_dir():
        print("usage: check_suite.py SUITE_DIR (holding scenarios/ and runs/)",
              file=sys.stderr)
        return 2
    suite = Path(argv[0])
    scenarios = sorted(suite.glob("scenarios/*.md"))
    if not scenarios:
        print(f"{suite}: no scenarios", file=sys.stderr)
        return 2
    gating = sessions = failed_red = 0
    for path in scenarios:
        sid = path.stem
        why = scenario_failure(path.read_text(encoding="utf-8"))
        runs: dict[str, list[str]] = {}
        for phase in ("red", "green"):
            record = suite / "runs" / f"{sid}-{phase}.md"
            if record.exists():
                text = record.read_text(encoding="utf-8")
                why = why or record_failure(text, phase)
                runs[phase] = outcomes(text)
        if why:
            gating += 1
            print(f"REJECT  {sid}: {why}")
            continue
        line, gates = verdict(runs.get("red"), runs.get("green"))
        gating += gates
        sessions += sum(len(r) for r in runs.values())
        failed_red += "FAIL" in runs.get("red", [])
        print(f"{'REJECT  ' if gates else ''}{sid:<24}{line}")
    plural = "s" if len(scenarios) != 1 else ""
    print(f"{len(scenarios)} scenario{plural}, {sessions} sessions, "
          f"{failed_red} with a failing RED")
    return 1 if gating else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
