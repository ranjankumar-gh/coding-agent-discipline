# Claim→evidence table

Kit piece: the claim→evidence table. One row per clause of an agent's report. Check it with
`python kit/claim-evidence-table/check_table.py <this file>`.

| Claim | Rung | Evidence | Raised by |
|---|---|---|---|
| <one clause of the report> | claimed | none | <role: what would raise it a rung> |

## Rungs, weakest first

- **claimed**: nothing checked. Evidence may be `none`.
- **checked statically**: read or linted, not run. Evidence names what was read.
- **ran**: a command ran on the current tree and its output was read. Evidence is the
  command in backticks and its output line in quotes: `` `pytest -q` → "41 passed" ``.
- **effect observed**: the real effect was seen, not only a status. Evidence is a run plus
  `observed: <what was seen>`, and "passed" or "ok" alone does not count.

## Report ceiling

The checker prints the weakest rung among the rows. That is the most the report may claim.
A row whose evidence cannot support its rung is rejected and counted as **claimed**.

## What the checker cannot see

It checks the form of the evidence, not its truth. It cannot tell whether a run happened on
the current tree (record the tree hash with the output to catch that), and it cannot tell
whether the author graded their own claims honestly. Truth needs a second reader.

## Filled example

The report "Done. Added the retry, the tests pass, nothing else changed.", graded after the
engineer read the diff, reran the suite, and checked the changed files:

| Claim | Rung | Evidence | Raised by |
|---|---|---|---|
| Added the retry | checked statically | read the diff: `upload()` retries 3 times | Gate: a test that forces a 503 |
| The tests pass | ran | `pytest -q` → "41 passed in 2.31s" | Fresh Seat: a reviewer reruns it |
| Nothing else changed | ran | `git diff --stat` → "2 files changed" | Fresh Seat: a reviewer reads both |

`examples/` holds this report at three stages: as the agent wrote it (`hook-before.md`),
after the engineer's checks (`hook-after.md`), and after a test that forces the retry
(`hook-raised.md`).
