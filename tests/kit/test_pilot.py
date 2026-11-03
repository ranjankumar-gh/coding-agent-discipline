"""Tests for the pilot harness (kit/skill-pressure-test-suite/pilot)."""
from __future__ import annotations

import csv
import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]
PILOT = ROOT / "kit" / "skill-pressure-test-suite" / "pilot"


def load(name: str) -> ModuleType:
    # The kit directory name has a hyphen, so it is loaded by path, not imported.
    spec = importlib.util.spec_from_file_location(name, PILOT / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


an = load("analyse")
bw = load("build_workspaces")


def analyse(path: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(PILOT / "analyse.py"), str(path)],
                          capture_output=True, text=True, encoding="utf-8")


def test_the_v1_pilot_prints_its_intervals_and_the_ceiling() -> None:
    r = analyse(ROOT / "eval" / "pilot" / "sessions-v1.csv")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "with     24/25  0.96  95% CI 0.80 to 0.99",
        "without  25/25  1.00  95% CI 0.87 to 1.00",
        "CEILING  without passed 25/25 (>= 0.90): no failures left to remove",
        "difference with - without: -0.04, 95% CI -0.20 to +0.10 (unpaired)",
    ]


def test_the_v2_regrade_matches_the_results_file_and_is_not_at_ceiling() -> None:
    r = analyse(ROOT / "eval" / "pilot" / "sessions-v2-regrade.csv")
    assert r.returncode == 0
    lines = r.stdout.splitlines()
    assert lines[0].startswith("with     21/25  0.84")
    assert lines[1].startswith("without  20/25  0.80")
    assert not any(l.startswith("CEILING") for l in lines)


def test_the_v1_csv_is_the_results_grid() -> None:
    with (ROOT / "eval" / "pilot" / "sessions-v1.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 50
    fails = [(r["task"], r["arm"], r["rep"]) for r in rows if r["outcome"] == "F"]
    assert fails == [("T2", "with", "3")]


@pytest.mark.parametrize("passed, n, lo, hi", [
    (24, 25, 0.80, 0.99), (25, 25, 0.87, 1.00), (0, 10, 0.00, 0.28)])
def test_wilson_interval(passed: int, n: int, lo: float, hi: float) -> None:
    got = an.wilson(passed, n)
    assert (round(got[0], 2), round(got[1], 2)) == (lo, hi)


def test_an_outcome_that_is_not_p_or_f_is_bad_input(tmp_path: Path) -> None:
    bad = tmp_path / "s.csv"
    bad.write_text("task,arm,rep,outcome\nT1,with,1,pass\nT1,without,1,P\n",
                   encoding="utf-8")
    assert analyse(bad).returncode == 2


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "repo"
    for rel in ("src/flowround/edit.py", "skills/x/SKILL.md", "eval/pilot/RESULTS.md",
                "evaluation.md"):
        (r / rel).parent.mkdir(parents=True, exist_ok=True)
        (r / rel).write_text("x\n", encoding="utf-8")
    git(r.parent, "init", "-q", str(r))
    git(r, "add", "-A")
    git(r, "-c", "user.name=t", "-c", "user.email=t@example.com",
        "commit", "-q", "--no-verify", "-m", "init")
    return r


def test_workspaces_drop_eval_in_both_arms_and_skills_in_one(
        repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "ws"
    order = bw.build(repo, "HEAD", out, ["T1", "T2"], 2, seed=1)
    assert len(order) == 8 and (out / "order.csv").exists()
    for row in order:
        ws = out / row["workspace"]
        assert (ws / "src" / "flowround" / "edit.py").exists()
        assert (ws / "evaluation.md").exists()
        assert not (ws / "eval").exists()
        assert (ws / "skills").exists() == (row["arm"] == "with")
    arms = [row["arm"] for row in order]
    assert arms != sorted(arms), "the run order is interleaved, not one arm as a block"


def test_an_existing_output_directory_is_refused(repo: Path, tmp_path: Path) -> None:
    out = tmp_path / "ws"
    out.mkdir()
    with pytest.raises(FileExistsError):
        bw.build(repo, "HEAD", out, ["T1"], 1, seed=0)
