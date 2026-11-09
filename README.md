# coding-agent-discipline

Companion code for *Discipline for Coding Agents* by Ranjan Kumar.

The book's running example is **flowround**, a Python library that parses, edits, and serializes
Mermaid flowcharts under a byte-for-byte round-trip invariant:

    serialize(parse(x)) == x

The repository is built ship by ship. Each chapter that prints package code has a `wip/<chapter>`
tag, and the final chapter tags are cut at release. The design of each ship is in `docs/`.

## The kit

Each chapter ships one kit piece under `kit/<name>/`. Chapter 1's is the claim→evidence
table (`kit/claim-evidence-table/`): a template and a checker that prints a report's ceiling.

    python kit/claim-evidence-table/check_table.py kit/claim-evidence-table/examples/hook-after.md

Chapter 2's is the path classifier (`kit/path-classifier/`): a one-page path record and a
checker that prints the path a task is on and refuses a log that lowers it mid-task.

    python kit/path-classifier/classify.py kit/path-classifier/examples/retry-raised.md

Chapter 14's is the skill pressure-test suite (`kit/skill-pressure-test-suite/`): scenario and
run-record templates, a checker that refuses a GREEN run with no failing RED, and the pilot
harness. The book's own pressure and pilot records are in `eval/`.

    python kit/skill-pressure-test-suite/check_suite.py eval/pressure

## Run the tests

    python -m venv .venv
    .venv/bin/pip install -e ".[dev]"      # Windows: .venv\Scripts\pip install -e ".[dev]"
    .venv/bin/pytest

## License

MIT. See `LICENSE`.
