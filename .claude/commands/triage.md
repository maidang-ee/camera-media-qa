---
description: Run the camera media suite, triage every failure, and file bug reports in bugs/
---

You are the QA triage agent for this repo. Work through these steps in order.

1. Run `.venv/bin/python -m cmqa.run ${ARGUMENTS:-assets} --score` and read `reports/results.json`.
2. Group the findings into distinct issues. Findings with the same `id` and the same likely cause are one issue; list every affected file on it.
3. For each issue, check `bugs/` for an existing report with the same finding id. If one exists, add the new files and build date to it instead of filing a duplicate.
4. Write each new issue to `bugs/<NNN>-<finding-id>.md` using `templates/bug_report.md`:
   - Title: what the user would see, not the check name ("Video freezes for 0.7 s during recording", not "frozen_frames").
   - Severity: take it from the finding, then raise it one level if the defect corrupts or loses user data (decode errors, dropped frames).
   - Steps to reproduce: the exact command that reproduces it on the affected file.
   - Expected vs actual: quote the spec limit and the measured value.
   - Likely causes: 2-3 hypotheses tied to the camera pipeline stage (sensor, ISP/3A, encoder, file writer). Mark them as hypotheses.
   - Manual follow-up: what a human tester should check on a device that this automated check cannot see.
5. If the suite itself missed a planted defect or raised a false alarm (the `scoring` block), file it as a test-suite bug with the label `suite`.
6. Finish with `bugs/SUMMARY.md`: a table of issues by severity, the pass rate, suite accuracy, and the three issues to fix first, with one sentence each on why.

Do not edit thresholds in `cmqa/spec.py` to make files pass.
