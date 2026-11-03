# <pilot name>: pre-registration

Registered <YYYY-MM-DD>, before any session runs. Commit this file first. Any change after
this date goes in a deviation record (`DEVIATION.md`), never into this file.

## Question

<One question, with the arms in it: does <the pack, at tree hash ...> raise the rate at which
<the agent> completes <the task kind> correctly, compared with the same agent and brief
without it?>

## Arms

- **with**: <what the session has: the pack's files, the sentence that says it is there>
- **without**: <the same workspace with the pack removed>
- What else differs between the arms: <write it down; "nothing" is rarely true>

## Tasks

<Task ids and one-line titles. Briefs and hidden tests stay outside the workspaces.>
Ceiling check before registering: <the unassisted pass rate on a calibration run of these
tasks. If the arm without the method cannot fail, the pilot cannot show a benefit.>

## Repetitions and order

<tasks x reps x arms = N sessions>. One fresh workspace per session from one commit
(`build_workspaces.py`), never reused. Interleaved run order, written before the first run.

## Grading

<The grader command, run from outside the workspace against the candidate's files. What a
missing file counts as. What an infrastructure failure counts as, and how often it is re-run.>
What the grader cannot see: <the failures the method targets that a byte check misses>

## Metrics and analysis

- Primary: <pass or fail per session>. Pass rate per arm with a 95% Wilson interval
  (`analyse.py`), and the difference between arms with its interval.
- Secondary: <cost, turns>. Say now how they will be collected and aggregated.

## Stop rules

<The session count is fixed. No re-runs of failed sessions for a better result.>

## Known limits

<What the design does not control: injected context, file access outside the workspace,
the size of the task set.>
