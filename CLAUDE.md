# camera-media-qa: notes for Claude Code

This repo is an automated QA suite for camera output: photos (JPEG), videos (MP4) and RAW (DNG).
Claude Code works here as the QA agent: it runs the suite, triages failures, files bug reports,
and adds new checks when a new camera feature needs coverage.

## Commands

- Python env: `.venv/bin/python` (create with `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`)
- Generate the test corpus: `.venv/bin/python -m cmqa.generate_assets`
- Run the suite: `.venv/bin/python -m cmqa.run assets --score`
- Test the suite itself: `.venv/bin/python -m pytest -q`

## Layout

- `cmqa/spec.py`: capture specs and thresholds. Change limits here, never inline in a check.
- `cmqa/checks.py`: one `check_<kind>` function per media type; each returns `Finding`s with a stable `id`.
- `cmqa/generate_assets.py`: synthetic corpus with planted defects; ground truth in `assets/manifest.json`.
- `cmqa/run.py`: runner; writes `reports/results.json` and `reports/report.md`.
- `bugs/`: bug reports written by the triage agent, one file per issue, using `templates/bug_report.md`.

## Rules for the agent

- Never loosen a threshold in `spec.py` just to make a failing file pass. If a limit looks wrong, say why in the bug report and leave it for a human to decide.
- A new check needs a planted-defect file in `generate_assets.py` and must keep `pytest` green: 100% detection and 0 false alarms.
- Bug reports state facts from `results.json` (measured value vs limit). Do not guess a root cause; list likely causes as hypotheses.
- Anything that needs human eyes (subjective image quality, UX feel, motion smoothness) goes to the manual test list in `TEST_PLAN.md`, not into an automated check.
