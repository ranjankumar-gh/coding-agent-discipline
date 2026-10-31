"""Tests for the claim→evidence table checker (kit/claim-evidence-table/check_table.py)."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

KIT = Path(__file__).resolve().parents[2] / "kit" / "claim-evidence-table"


def load_checker() -> ModuleType:
    # The kit directory name has a hyphen, so it is loaded by path, not imported.
    spec = importlib.util.spec_from_file_location("check_table", KIT / "check_table.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ct = load_checker()


def run(report: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(KIT / "check_table.py"), str(report)],
                          capture_output=True, text=True, encoding="utf-8")


@pytest.mark.parametrize("rung, evidence, reason", [
    ("checked statically", "none", "names what was read"),
    ("ran", "the agent's report", "no command"),
    ("ran", "`pytest -q`, says the agent", "no output line"),
    ("effect observed", '`pytest` → "1 passed"', "no observed effect"),
    ("effect observed", '`pytest` → "1 passed"; observed: passed', "no observed effect"),
    ("tested", "anything", "unknown rung"),
])
def test_a_rung_its_evidence_cannot_support_is_rejected(
        rung: str, evidence: str, reason: str) -> None:
    why = ct.rule_failure(rung, evidence)
    assert why is not None and reason in why


@pytest.mark.parametrize("rung, evidence", [
    ("claimed", "none"),
    ("checked statically", "read the diff"),
    ("ran", '`pytest -q` → "41 passed in 2.31s"'),
    ("ran", '`pytest -q` -> "41 passed in 2.31s"'),
    ("effect observed", '`pytest -k retry` → "1 passed"; observed: attempt 2 sent'),
])
def test_supported_rungs_pass(rung: str, evidence: str) -> None:
    assert ct.rule_failure(rung, evidence) is None


def test_the_ceiling_is_the_weakest_rung_not_an_average() -> None:
    assert ct.ceiling(["effect observed", "ran", "checked statically"]) == \
        "checked statically"
    assert ct.ceiling(["effect observed"] * 9 + ["claimed"]) == "claimed"
    assert ct.ceiling([]) == "claimed"


def test_the_report_as_written_is_rejected_and_capped_at_claimed() -> None:
    r = run(KIT / "examples" / "hook-before.md")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "REJECT  Added the retry [ran]: no command: a run names the command that ran",
        "REJECT  The tests pass [ran]: no output line: a command alone is a plan, "
        "not a run",
        "ok      Nothing else changed [claimed]",
        "report ceiling: claimed",
    ]


def test_after_the_checks_the_ceiling_is_the_unrun_retry() -> None:
    r = run(KIT / "examples" / "hook-after.md")
    assert r.returncode == 0
    assert r.stdout.splitlines() == [
        "ok      Added the retry [checked statically]",
        "ok      The tests pass [ran]",
        "ok      Nothing else changed [ran]",
        "report ceiling: checked statically",
    ]


def test_forcing_the_retry_raises_the_ceiling_to_ran() -> None:
    r = run(KIT / "examples" / "hook-raised.md")
    assert r.returncode == 0
    assert r.stdout.splitlines()[-1] == "report ceiling: ran"


def test_the_template_checks_clean(tmp_path: Path) -> None:
    assert run(KIT / "TEMPLATE.md").returncode == 0
    empty = tmp_path / "empty.md"
    empty.write_text("no table here\n", encoding="utf-8")
    assert run(empty).returncode == 2
