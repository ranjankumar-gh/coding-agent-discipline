"""Refuse a commit that changes an approved spec without a named approval.

usage: python kit/skill-pressure-test-suite/enforce/spec_gate.py MSG_FILE
  install as a commit-msg hook (git passes the message file as the first argument)

A spec is approved when its committed text has a line `Status: approved`. A commit that
changes one must carry a `Spec-Approved-By: <name>` trailer. Exit 0 = allowed,
1 = refused, 2 = bad input. This acts at commit time and only where hooks run; the kit's
README lists the layers that keep the agent from skipping it.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

APPROVED = re.compile(r"^Status:\s*approved\b", re.M | re.I)
TRAILER = re.compile(r"^Spec-Approved-By:\s*\S", re.M)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True,
                          encoding="utf-8").stdout


def approved_specs_changed() -> list[str]:
    """Staged paths whose committed version is an approved spec."""
    staged = git("diff", "--cached", "--name-only").splitlines()
    return [p for p in staged if APPROVED.search(git("show", f"HEAD:{p}"))]


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not Path(argv[0]).is_file():
        print("usage: spec_gate.py MSG_FILE", file=sys.stderr)
        return 2
    message = Path(argv[0]).read_text(encoding="utf-8")
    specs = approved_specs_changed()
    if specs and not TRAILER.search(message):
        for path in specs:
            print(f"refused: {path} is an approved spec; a change to it needs a "
                  f"Spec-Approved-By: trailer naming who approved it", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
