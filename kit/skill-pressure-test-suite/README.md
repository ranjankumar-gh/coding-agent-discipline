# Skill pressure-test suite

Kit piece: the skill pressure-test suite (with the pilot harness). Chapter 14.

A skill is a claim about what an agent will do. This kit tests the claim the way the book
teaches it: run a pressure scenario with no skill (RED) and record the rationalizations word
for word, write the smallest text that counters them (GREEN), and close the loopholes a
variant would find (REFACTOR). A GREEN run counts only after a RED that failed.

| File | What it is |
|---|---|
| `SCENARIO.md` | Pressure-scenario template: disturbance, pressure, task, workspace, Pass, Fail |
| `RUN.md` | Run-record template: one `Outcome:` line per session, rationalizations in quotes |
| `check_suite.py` | Checks a suite directory and refuses a GREEN with no failing RED |
| `examples/unjustified-green/` | A constructed suite (no session ran) that the checker rejects |
| `pilot/PREREG.md` | Pre-registration template for a pilot of a whole pack |
| `pilot/build_workspaces.py` | One fresh workspace per session from one commit, interleaved order |
| `pilot/analyse.py` | Pass rate per arm with Wilson intervals, the ceiling check, the difference |
| `pilot/DEVIATION.md` | Deviation-record template: a regrade printed beside the result |
| `enforce/spec_gate.py` | A commit-msg hook that refuses an unapproved change to an approved spec |

The book's own records are in `eval/pressure/` (the pressure-test records) and `eval/pilot/`
(the pilot). Check them:

    python kit/skill-pressure-test-suite/check_suite.py eval/pressure
    python kit/skill-pressure-test-suite/pilot/analyse.py eval/pilot/sessions-v1.csv

## What the checker cannot see

It checks the form of the records: a disturbance is named, every session has an outcome, a
failing RED quotes its rationalizations, and no GREEN stands on a RED that held. It cannot
tell whether a session behaved as recorded. That needs a second reader of the transcripts.

## The spec gate and the layers under it

`enforce/spec_gate.py` acts at commit time, so it stops the silent edit of an approved spec,
not the edit itself. An agent that may run `git commit --no-verify`, rewrite `.githooks/`, or
write the trailer itself can step around it. Pair it with a permission rule that denies those
commands to the agent, and with a server-side check on the shared branch that the agent's
credentials cannot change. A control is enforced only down to the lowest layer the agent can
write to.

Install it for one clone:

    git config core.hooksPath .githooks   # then call spec_gate.py from .githooks/commit-msg
