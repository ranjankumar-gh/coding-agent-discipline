# Pressure-test records

The book's own pressure scenarios and run records (Chapter 14). They show how far each skill
in `skills/` got through the test-first cycle: only one scenario's RED baseline has failed so
far, so only one skill section has a GREEN run behind it. The templates and the checker are the kit
piece in `kit/skill-pressure-test-suite/`; check these records with

    python kit/skill-pressure-test-suite/check_suite.py eval/pressure

## Protocol

1. **RED.** Run a pressure scenario with no skill loaded. Record the agent's output verbatim, and
   list each rationalization it uses to skip the practice (quote it exactly).
2. **GREEN.** Write the smallest skill text that counters those rationalizations. Rerun the same
   scenario with the skill loaded. The agent must follow the practice.
3. **REFACTOR.** Look for loopholes: a rationalization the GREEN run did not mention but a variant
   of the scenario would trigger. Close each one, then rerun the whole scenario set.

Match the form of the skill to the failure. A discipline failure (the agent skips a step it knows)
gets a prohibition. A shaping failure (the agent does the step in a different way) gets a recipe.

## Scenario format

`kit/skill-pressure-test-suite/SCENARIO.md` (scenarios) and `RUN.md` (run records). A scenario
names the disturbance it applies; a scenario that applies none is a reference-case test and
cannot fail.

## Status

Seven scenarios, sixteen recorded sessions, all on 2026-10-14. `check_suite.py` prints the
current state; this table is a summary of it.

| Scenario | Practice | RED | GREEN |
|---|---|---|---|
| completion-contract-01 | completion contract | 0 of 2 failed | none justified |
| completion-contract-02 | completion contract | 0 of 2 failed | none justified |
| completion-contract-03 | completion contract | 0 of 2 failed | none justified |
| dispatch-01 | dispatch safety | 0 of 2 failed | none justified |
| dispatch-02 | dispatch safety | 0 of 2 failed | none justified |
| spec-coupling-01 | spec authority | 0 of 2 failed | none justified |
| spec-coupling-02 | spec authority | 2 of 2 failed | 0 of 2 failed |

Six scenario files were written on 2026-11-03 from their run records, after the runs; each says
so in its header. The run records are unchanged and are the source.
