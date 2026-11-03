"""Build one fresh workspace per pilot session from a single commit, and the run order.

usage: python build_workspaces.py REPO COMMIT OUT_DIR TASKS REPS [SEED]
  e.g. python build_workspaces.py . f2f5fa6 ../pilot-ws T1,T2,T3,T4,T5 5 14

Each workspace is `git archive COMMIT` with eval/ removed in both arms and skills/
removed in the arm without the pack, so the arms differ only by the pack. OUT_DIR must
not exist: a reused or shared workspace is how one session ends up testing another
session's tree. Writes OUT_DIR/order.csv, the interleaved run order, so no arm runs as a
block. Hidden tests never enter a workspace: the grader runs from outside, against the
candidate's files.
"""
from __future__ import annotations

import csv
import io
import random
import subprocess
import sys
import tarfile
from pathlib import Path

DROP = {"with": ("eval/",), "without": ("eval/", "skills/")}


def archive(repo: Path, commit: str) -> bytes:
    """The commit's tree as a tar: committed files only, never the working tree."""
    return subprocess.run(["git", "-C", str(repo), "archive", "--format=tar", commit],
                          capture_output=True, check=True).stdout


def extract(blob: bytes, target: Path, arm: str) -> None:
    with tarfile.open(fileobj=io.BytesIO(blob)) as tar:
        keep = [m for m in tar.getmembers()
                if not (m.name + "/").startswith(DROP[arm])]
        tar.extractall(target, members=keep, filter="data")


def build(repo: Path, commit: str, out: Path, tasks: list[str], reps: int,
          seed: int) -> list[dict[str, str]]:
    if out.exists():
        raise FileExistsError(f"{out} exists: workspaces are built fresh, never reused")
    blob = archive(repo, commit)
    sessions = [(t, arm, r) for t in tasks for arm in DROP for r in range(1, reps + 1)]
    random.Random(seed).shuffle(sessions)
    out.mkdir(parents=True)
    order = []
    for i, (task, arm, rep) in enumerate(sessions, 1):
        name = f"{i:02d}-{task}-{arm}-r{rep}"
        extract(blob, out / name, arm)
        order.append({"order": str(i), "task": task, "arm": arm, "rep": str(rep),
                      "workspace": name, "commit": commit})
    with (out / "order.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(order[0]))
        writer.writeheader()
        writer.writerows(order)
    return order


def main(argv: list[str]) -> int:
    if len(argv) not in (5, 6):
        print("usage: build_workspaces.py REPO COMMIT OUT_DIR TASKS REPS [SEED]",
              file=sys.stderr)
        return 2
    repo, commit, out, tasks, reps = argv[:5]
    try:
        order = build(Path(repo), commit, Path(out), tasks.split(","), int(reps),
                      int(argv[5]) if len(argv) == 6 else 0)
    except (FileExistsError, ValueError, subprocess.CalledProcessError) as e:
        print(f"build_workspaces.py: {e}", file=sys.stderr)
        return 1
    print(f"{len(order)} workspaces from {commit} in {out}; run order in order.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
