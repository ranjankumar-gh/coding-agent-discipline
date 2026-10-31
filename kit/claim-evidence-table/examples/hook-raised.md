| Claim | Rung | Evidence | Raised by |
|---|---|---|---|
| Added the retry | effect observed | `pytest -k retry` → "1 passed"; observed: attempt 2 sent after a 503 | none needed |
| The tests pass | ran | `pytest -q` → "42 passed in 2.40s" | Fresh Seat: a reviewer reruns it |
| Nothing else changed | ran | `git diff --stat` → "3 files changed" | Fresh Seat: a reviewer reads all three |
