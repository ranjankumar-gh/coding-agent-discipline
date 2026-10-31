| Claim | Rung | Evidence | Raised by |
|---|---|---|---|
| Added the retry | checked statically | read the diff: `upload()` retries 3 times | Gate: a test that forces a 503 |
| The tests pass | ran | `pytest -q` → "41 passed in 2.31s" | Fresh Seat: a reviewer reruns it |
| Nothing else changed | ran | `git diff --stat` → "2 files changed" | Fresh Seat: a reviewer reads both |
