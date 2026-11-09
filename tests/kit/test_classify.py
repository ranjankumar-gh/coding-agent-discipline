"""Tests for the path classifier (kit/path-classifier/classify.py)."""
from __future__ import annotations

import importlib.util
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest

KIT = Path(__file__).resolve().parents[2] / "kit" / "path-classifier"


def load_classifier() -> ModuleType:
    # The kit directory name has a hyphen, so it is loaded by path, not imported.
    spec = importlib.util.spec_from_file_location("classify", KIT / "classify.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pc = load_classifier()
NO = {q: False for q in pc.QUESTIONS}


def run(record: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(KIT / "classify.py"), str(record)],
                          capture_output=True, text=True, encoding="utf-8")


def record(tmp_path: Path, yes: list[str], log: list[str]) -> Path:
    lines = ["# Path record", "", "Task: test", "", "## Questions", ""]
    lines += [f"- [{'x' if q in yes else ' '}] {q}: ..." for q in pc.QUESTIONS]
    lines += ["", "## Path log", ""] + [f"- {entry}: ..." for entry in log]
    path = tmp_path / "record.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def test_no_yes_is_a_spike() -> None:
    assert pc.floor(NO) == "spike"


@pytest.mark.parametrize("yes, path", [
    (["kept"], "bounded"),
    (["acted-on"], "bounded"),
    (["kept", "acted-on"], "bounded"),
    (["spec"], "architectural"),
    (["boundary"], "architectural"),
    (["unattended"], "architectural"),
    (["kept", "unattended"], "architectural"),
])
def test_the_floor_is_the_highest_any_yes_sets(yes: list[str], path: str) -> None:
    assert pc.floor({**NO, **{q: True for q in yes}}) == path


def test_one_disturbance_is_enough_not_an_average() -> None:
    answers = {**NO, "kept": True, "acted-on": True, "spec": True}
    assert pc.floor(answers) == "architectural"


def test_a_fall_is_rejected_whatever_the_answers() -> None:
    answers = {q: True for q in pc.QUESTIONS}
    why = pc.ratchet_failure("bounded", "kept", "architectural", answers)
    assert why is not None and "never falls" in why


@pytest.mark.parametrize("path, sensor, answers", [
    ("bounded", "", {**NO, "kept": True}),
    ("bounded", "kept", NO),
    ("architectural", "kept", {**NO, "kept": True}),
    ("architectural", "big", {**NO, "spec": True}),
])
def test_a_rise_must_name_a_yes_that_sets_it(
        path: str, sensor: str, answers: dict[str, bool]) -> None:
    why = pc.ratchet_failure(path, sensor, "spike", answers)
    assert why is not None and "no sensor" in why


def test_a_spike_line_needs_no_sensor() -> None:
    assert pc.ratchet_failure("spike", "", "spike", NO) is None


def test_the_retry_as_first_classified_is_bounded() -> None:
    r = run(KIT / "examples" / "retry-start.md")
    assert r.returncode == 0
    assert r.stdout.splitlines() == [
        "yes     kept -> bounded",
        "yes     acted-on -> bounded",
        "ok      bounded (kept)",
        "path: bounded",
    ]


def test_the_sensor_raises_the_retry_to_architectural() -> None:
    r = run(KIT / "examples" / "retry-raised.md")
    assert r.returncode == 0
    assert r.stdout.splitlines() == [
        "yes     kept -> bounded",
        "yes     acted-on -> bounded",
        "yes     spec -> architectural",
        "ok      bounded (kept)",
        "ok      architectural (spec)",
        "path: architectural",
    ]


def test_the_downgrade_is_rejected_and_the_path_holds() -> None:
    r = run(KIT / "examples" / "retry-downgrade.md")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "yes     kept -> bounded",
        "yes     acted-on -> bounded",
        "ok      bounded (kept)",
        "REJECT  architectural (spec): no sensor: architectural needs a yes answer "
        "that sets it",
        "REJECT  bounded (kept): falls from architectural: a path never falls mid-task",
        "path: architectural",
    ]


def test_under_classification_is_rejected(tmp_path: Path) -> None:
    r = run(record(tmp_path, ["kept", "spec"], ["bounded (kept)"]))
    assert r.returncode == 1
    assert "REJECT  bounded is below the floor: the answers set architectural" in \
        r.stdout.splitlines()
    assert r.stdout.splitlines()[-1] == "path: architectural"


def test_starting_above_the_floor_needs_a_sensor(tmp_path: Path) -> None:
    r = run(record(tmp_path, ["kept"], ["architectural"]))
    assert r.returncode == 1
    assert "no sensor" in r.stdout


def test_the_template_checks_clean_as_a_spike() -> None:
    r = run(KIT / "TEMPLATE.md")
    assert r.returncode == 0
    assert r.stdout.splitlines() == ["ok      spike", "path: spike"]


@pytest.mark.parametrize("text, reason", [
    ("## Questions\n\n- [x] kept: ...\n\n## Path log\n\n- bounded (kept): ...\n",
     "unanswered"),
    ("## Questions\n\n" + "".join(f"- [ ] {q}: ...\n" for q in pc.QUESTIONS)
     + "- [x] big: ...\n\n## Path log\n\n- spike: ...\n", "unknown question"),
    ("## Questions\n\n" + "".join(f"- [ ] {q}: ...\n" for q in pc.QUESTIONS)
     + "\n## Path log\n\n- huge: ...\n", "unknown path"),
    ("## Questions\n\n" + "".join(f"- [ ] {q}: ...\n" for q in pc.QUESTIONS),
     "empty"),
])
def test_bad_input_exits_2(tmp_path: Path, text: str, reason: str) -> None:
    bad = tmp_path / "bad.md"
    bad.write_text(text, encoding="utf-8")
    r = run(bad)
    assert r.returncode == 2 and reason in r.stderr
