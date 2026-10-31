| Claim | Rung | Evidence | Raised by |
|---|---|---|---|
| Added the retry | ran | the agent's report | Gate: a test that forces a retry |
| The tests pass | ran | `pytest -q`, says the agent | Gate: rerun the suite on this tree |
| Nothing else changed | claimed | none | Gate: `git diff --stat` |
