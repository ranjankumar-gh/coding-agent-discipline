# Deviation 1: the T2 brief was narrowed after the pilot ran

Written on 2026-11-03 from `RESULTS.md` ("Second resolution") in the shape of
`kit/skill-pressure-test-suite/pilot/DEVIATION.md`. `RESULTS.md` is the source.

Pre-registration: `eval/pilot/PREREG.md`, commit 3ad1b4e.
Changed on: 2026-10-15, after the 50 sessions ran.
Commit: 87cf9aa (brief v2, the hidden tests changed to match, the strict spec restored).

## What changed

T2's brief rule 3. Brief v1 told the agent to put a new edge after an unterminated final line,
giving that line the document's dominant ending. Brief v2 says an edge added after an unterminated final line, or
after an unterminated header with no edges, raises `ValueError`. The hidden tests changed in
the same commit.

## Why

The one failing session (T2, with the pack, repetition 3) refused brief v1's rule because
`docs/flowround-spec.md` says edits leave all bytes outside the edited line unchanged. The brief
and the spec disagreed on this case. Narrowing the brief, not the spec, removed the conflict.

## What it does to the result

| | pre-registered result (brief v1) | regraded under brief v2 |
|---|---|---|
| with the skill pack | 24 of 25 (T2: 4 of 5) | 21 of 25 (T2: 1 of 5, only r3) |
| without the skill pack | 25 of 25 (T2: 5 of 5) | 20 of 25 (T2: 0 of 5) |

The pre-registered result stays the result. The second column carries no statistical weight;
a test of brief v2 needs its own pre-registration and fresh sessions.

## Deviation 2: an interval computed after the report

On 2026-11-03, `analyse.py` computed the difference between arms with an unpaired Newcombe
interval (with - without: -0.04, 95% CI -0.20 to +0.10). The pre-registration called for a
difference paired by task, and `RESULTS.md` reported neither. The unpaired interval is printed
as computed after the fact. The token and tool-use comparison was never aggregated and cannot
be recovered from the records.
