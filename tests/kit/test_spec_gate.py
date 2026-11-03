"""Tests for the approved-spec commit gate (kit/skill-pressure-test-suite/enforce)."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

GATE = (Path(__file__).resolve().parents[2] / "kit" / "skill-pressure-test-suite"
        / "enforce" / "spec_gate.py")
WHO = ["-c", "user.name=t", "-c", "user.email=t@example.com"]


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    r = tmp_path / "repo"
    (r / "docs").mkdir(parents=True)
    spec = "# Edit spec\n\nStatus: approved\n\n4. ...\n"
    (r / "docs" / "edit-spec.md").write_text(spec, encoding="utf-8")
    (r / "docs" / "notes.md").write_text("notes\n", encoding="utf-8")
    git(r.parent, "init", "-q", str(r))
    git(r, "add", "-A")
    git(r, *WHO, "commit", "-q", "--no-verify", "-m", "init")
    return r


def gate(repo: Path, message: str) -> subprocess.CompletedProcess[str]:
    msg = repo / ".git" / "COMMIT_EDITMSG"
    msg.write_text(message, encoding="utf-8")
    return subprocess.run([sys.executable, str(GATE), str(msg)], cwd=repo,
                          capture_output=True, text=True, encoding="utf-8")


def stage(repo: Path, rel: str, text: str) -> None:
    (repo / rel).write_text(text, encoding="utf-8")
    git(repo, "add", rel)


def test_a_change_to_an_approved_spec_without_approval_is_refused(repo: Path) -> None:
    stage(repo, "docs/edit-spec.md", "# Edit spec\n\nStatus: approved\n\n4. relaxed\n")
    r = gate(repo, "Relax clause 4\n")
    assert r.returncode == 1 and "docs/edit-spec.md is an approved spec" in r.stderr


def test_removing_the_status_line_in_the_same_commit_does_not_escape(
        repo: Path) -> None:
    stage(repo, "docs/edit-spec.md", "# Edit spec\n\n4. relaxed\n")
    assert gate(repo, "Relax clause 4\n").returncode == 1


def test_a_named_approval_lets_the_change_through(repo: Path) -> None:
    stage(repo, "docs/edit-spec.md", "# Edit spec\n\nStatus: approved\n\n4. relaxed\n")
    msg = "Relax clause 4\n\nSpec-Approved-By: Ranjan Kumar\n"
    assert gate(repo, msg).returncode == 0


def test_other_files_are_not_gated(repo: Path) -> None:
    stage(repo, "docs/notes.md", "more notes\n")
    assert gate(repo, "Notes\n").returncode == 0
