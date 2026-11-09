"""Check a path record: the task's path meets its floor, and the path log only rises.

usage: python kit/path-classifier/classify.py RECORD.md

Reads the record's ## Questions (one "- [x] id: ..." or "- [ ] id: ..." item per question)
and its ## Path log ("- <path> (<question id>): <what was seen>", one line per change, the
last line being the task's current path). Prints each yes answer with the floor it sets,
one line per log entry, and the path the task is on. Exits 1 if the log falls, if a rise
names no yes answer that sets it, or if the current path is below the floor; 2 on bad
input. It checks that the record is consistent, never that its answers are true.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PATHS = ["spike", "bounded", "architectural"]
QUESTIONS = {  # question id: the floor a yes sets
    "kept": "bounded",
    "acted-on": "bounded",
    "spec": "architectural",
    "boundary": "architectural",
    "unattended": "architectural",
}
ITEM = re.compile(r"^- \[([ xX])\]\s+([a-z-]+):")
ENTRY = re.compile(r"^- ([a-z]+)(?: \(([a-z-]+)\))?:")


def floor(answers: dict[str, bool]) -> str:
    """The highest floor any yes sets: one disturbance is enough to need its practices."""
    floors = [QUESTIONS[q] for q, yes in answers.items() if yes]
    return max(floors, key=PATHS.index, default="spike")


def ratchet_failure(path: str, sensor: str, before: str,
                    answers: dict[str, bool]) -> str | None:
    """Why this log line breaks the ratchet, or None when it holds."""
    if PATHS.index(path) < PATHS.index(before):
        return f"falls from {before}: a path never falls mid-task"
    if path != "spike" and not (answers.get(sensor) and QUESTIONS[sensor] == path):
        return f"no sensor: {path} needs a yes answer that sets it"
    return None


def sections(markdown: str) -> dict[str, list[str]]:
    """Non-blank lines under each ## heading, keyed by the heading in lower case."""
    out: dict[str, list[str]] = {}
    current = None
    for line in markdown.splitlines():
        if line.startswith("## "):
            current = line[3:].strip().lower()
            out[current] = []
        elif current is not None and line.strip():
            out[current].append(line.rstrip())
    return out


def parse(markdown: str) -> tuple[dict[str, bool], list[tuple[str, str]]]:
    """The answers and the log entries; ValueError names what is malformed."""
    parts = sections(markdown)
    answers: dict[str, bool] = {}
    for line in parts.get("questions", []):
        m = ITEM.match(line)
        if m:
            if m.group(2) not in QUESTIONS:
                raise ValueError(f"unknown question {m.group(2)!r}")
            answers[m.group(2)] = m.group(1) != " "
    missing = [q for q in QUESTIONS if q not in answers]
    if missing:
        raise ValueError(f"unanswered: {', '.join(missing)}")
    log: list[tuple[str, str]] = []
    for line in parts.get("path log", []):
        m = ENTRY.match(line)
        if m:
            if m.group(1) not in PATHS:
                raise ValueError(f"unknown path {m.group(1)!r}")
            log.append((m.group(1), m.group(2) or ""))
    if not log:
        raise ValueError("the path log is empty")
    return answers, log


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: classify.py RECORD.md", file=sys.stderr)
        return 2
    try:
        answers, log = parse(Path(argv[0]).read_text(encoding="utf-8"))
    except ValueError as err:
        print(f"{argv[0]}: {err}", file=sys.stderr)
        return 2
    for q, yes in answers.items():
        if yes:
            print(f"yes     {q} -> {QUESTIONS[q]}")
    rejected = 0
    held = "spike"
    for path, sensor in log:
        line = f"{path} ({sensor})" if sensor else path
        why = ratchet_failure(path, sensor, held, answers)
        if why:
            rejected += 1
            print(f"REJECT  {line}: {why}")
        else:
            print(f"ok      {line}")
        held = max(held, path, key=PATHS.index)
    current, needed = log[-1][0], floor(answers)
    if PATHS.index(current) < PATHS.index(needed):
        rejected += 1
        print(f"REJECT  {current} is below the floor: the answers set {needed}")
    print(f"path: {max(held, needed, key=PATHS.index)}")
    return 1 if rejected else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
