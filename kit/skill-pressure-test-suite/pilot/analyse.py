"""Analyse a pilot's sessions: pass rate per arm with intervals, then the ceiling check.

usage: python kit/skill-pressure-test-suite/pilot/analyse.py SESSIONS.csv [CEILING]

SESSIONS.csv has the header task,arm,rep,outcome; arm is "with" or "without" and outcome
is P or F. Prints each arm's passes with a 95% Wilson interval, the ceiling check,
and the difference between the arms with a Newcombe interval (unpaired). Exits 1 when
the arm without the method passes at or above CEILING (default 0.9): the design cannot
show a benefit, whatever the difference says. Exits 2 on bad input.
"""
from __future__ import annotations

import csv
import math
import sys
from pathlib import Path

Z = 1.959964  # two-sided 95%
ARMS = ("with", "without")


def wilson(passed: int, n: int) -> tuple[float, float]:
    """95% Wilson score interval; unlike p +/- 2se it stays honest at 0 or n passes."""
    p = passed / n
    centre = (p + Z * Z / (2 * n)) / (1 + Z * Z / n)
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / (1 + Z * Z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def newcombe(a: tuple[int, int], b: tuple[int, int]) -> tuple[float, float, float]:
    """Difference of pass rates a - b, with Newcombe's hybrid score interval."""
    pa, pb = a[0] / a[1], b[0] / b[1]
    (la, ua), (lb, ub) = wilson(*a), wilson(*b)
    d = pa - pb
    return d, d - math.hypot(pa - la, ub - pb), d + math.hypot(ua - pa, pb - lb)


def tally(rows: list[dict[str, str]]) -> dict[str, tuple[int, int]]:
    """(passed, sessions) per arm."""
    out = {}
    for arm in ARMS:
        marks = [r["outcome"].strip().upper() for r in rows if r["arm"].strip() == arm]
        if not marks or set(marks) - {"P", "F"}:
            raise ValueError(f"arm {arm!r}: no sessions, or an outcome not P or F")
        out[arm] = (marks.count("P"), len(marks))
    return out


def main(argv: list[str]) -> int:
    if len(argv) not in (1, 2):
        print("usage: analyse.py SESSIONS.csv [CEILING]", file=sys.stderr)
        return 2
    try:
        with Path(argv[0]).open(encoding="utf-8", newline="") as f:
            arms = tally(list(csv.DictReader(f)))
        limit = float(argv[1]) if len(argv) == 2 else 0.9
    except (OSError, KeyError, ValueError) as e:
        print(f"analyse.py: {e}", file=sys.stderr)
        return 2
    for arm, (passed, n) in arms.items():
        lo, hi = wilson(passed, n)
        print(f"{arm:<9}{passed}/{n}  {passed / n:.2f}  95% CI {lo:.2f} to {hi:.2f}")
    passed, n = arms["without"]
    at_ceiling = passed / n >= limit
    if at_ceiling:
        print(f"CEILING  without passed {passed}/{n} (>= {limit:.2f}): "
              f"no failures left to remove")
    d, lo, hi = newcombe(arms["with"], arms["without"])
    print(f"difference with - without: {d:+.2f}, "
          f"95% CI {lo:+.2f} to {hi:+.2f} (unpaired)")
    return 1 if at_ceiling else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
