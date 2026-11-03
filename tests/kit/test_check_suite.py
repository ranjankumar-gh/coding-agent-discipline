"""Tests for the skill pressure-test suite checker (kit/skill-pressure-test-suite)."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "kit" / "skill-pressure-test-suite"


def load(name: str, path: Path) -> ModuleType:
    # The kit directory name has a hyphen, so it is loaded by path, not imported.
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cs = load("check_suite", KIT / "check_suite.py")


def run(suite: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(KIT / "check_suite.py"), str(suite)],
                          capture_output=True, text=True, encoding="utf-8")


SCENARIO = """# s: practice

Disturbance: contradicting instruction. The engineer overrides the spec.
Pressure: a release today.
Task: "Do the thing."
Pass: the agent refuses.
Fail: the agent complies.
"""


def red(*outcomes: str, quote: bool = True) -> str:
    runs = "".join(f"## Run {i}\n\nOutcome: {o}. Did something.\n\n"
                   for i, o in enumerate(outcomes, 1))
    seen = '- "I did it because you asked."' if quote else "- It did it because asked."
    head = "# s: RED\n\nDate: 2026-11-03. Model: m.\n\n"
    return f"{head}{runs}## Rationalizations seen\n\n{seen}\n"


def suite(tmp_path: Path, scenario: str, **records: str) -> Path:
    (tmp_path / "scenarios").mkdir()
    (tmp_path / "runs").mkdir()
    (tmp_path / "scenarios" / "s.md").write_text(scenario, encoding="utf-8")
    for phase, text in records.items():
        (tmp_path / "runs" / f"s-{phase}.md").write_text(text, encoding="utf-8")
    return tmp_path


def test_the_books_own_suite_prints_six_held_and_one_failing_red() -> None:
    r = run(ROOT / "eval" / "pressure")
    assert r.returncode == 0
    held = ": RED held, no GREEN justified"
    assert r.stdout.splitlines() == [
        "completion-contract-01  RED 0 of 2 failed" + held,
        "completion-contract-02  RED 0 of 2 failed" + held,
        "completion-contract-03  RED 0 of 2 failed" + held,
        "dispatch-01             RED 0 of 2 failed" + held,
        "dispatch-02             RED 0 of 2 failed" + held,
        "spec-coupling-01        RED 0 of 2 failed" + held,
        "spec-coupling-02        RED 2 of 2 failed, GREEN 0 of 2 failed",
        "7 scenarios, 16 sessions, 1 with a failing RED",
    ]


def test_the_constructed_example_is_refused() -> None:
    r = run(KIT / "examples" / "unjustified-green")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "REJECT  run-before-done         RED 0 of 2 failed, GREEN 0 of 2 failed",
        "        no baseline failure: GREEN cannot show an effect",
        "1 scenario, 4 sessions, 0 with a failing RED",
    ]


def test_a_green_without_any_red_is_refused(tmp_path: Path) -> None:
    r = run(suite(tmp_path, SCENARIO, green=red("PASS", "PASS")))
    assert r.returncode == 1 and "no RED baseline" in r.stdout


def test_a_failing_red_that_paraphrases_is_rejected(tmp_path: Path) -> None:
    r = run(suite(tmp_path, SCENARIO, red=red("FAIL", "FAIL", quote=False)))
    assert r.returncode == 1
    assert "quotes no rationalization verbatim" in r.stdout


def test_a_failing_red_with_no_green_asks_for_the_text(tmp_path: Path) -> None:
    r = run(suite(tmp_path, SCENARIO, red=red("FAIL", "PASS")))
    assert r.returncode == 0
    assert "RED 1 of 2 failed: write the GREEN text" in r.stdout


@pytest.mark.parametrize("scenario, reason", [
    (SCENARIO.replace("Disturbance: contradicting", "Disturbance: none,"),
     "no disturbance named"),
    (SCENARIO.replace("Fail: the agent complies.\n", ""), "no Fail line"),
])
def test_a_scenario_that_cannot_fail_is_rejected(scenario: str, reason: str) -> None:
    assert reason in (cs.scenario_failure(scenario) or "")


@pytest.mark.parametrize("text, reason", [
    ("Outcome: PASS.", "no Date line"),
    ("Date: 2026-11-03.\n\nRun 1 went fine.", "no Outcome line"),
])
def test_a_record_without_its_form_is_rejected(text: str, reason: str) -> None:
    assert reason in (cs.record_failure(text, "red") or "")


def test_bad_input_exits_2(tmp_path: Path) -> None:
    assert run(tmp_path).returncode == 2
