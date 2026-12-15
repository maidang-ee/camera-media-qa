---
description: Add automated coverage for a new camera feature or failure mode
argument-hint: <feature or failure mode, e.g. "Live Photo is missing its paired video">
---

Add automated test coverage for: $ARGUMENTS

1. Decide whether this can be checked automatically from the output file alone. If it needs a human judgment (subjective look, UX, timing felt on device), do not write a check: add it to the manual list in `TEST_PLAN.md` with clear pass/fail criteria, and stop.
2. Add the spec value or threshold to `cmqa/spec.py`, with a one-line comment on what it measures.
3. Add the check to `cmqa/checks.py`, returning a `Finding` with a new stable `id`.
4. Add at least one clean file and one planted-defect file for it in `cmqa/generate_assets.py`, with `expected_defects` in the manifest.
5. Regenerate the corpus and run `.venv/bin/python -m pytest -q`. The suite must stay at 100% detection and 0 false alarms; if a clean file now fails, fix the check, not the corpus.
6. Add a row for the new check to the coverage matrix in `TEST_PLAN.md`.
