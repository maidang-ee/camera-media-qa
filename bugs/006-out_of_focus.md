# Photo is blurred across the whole frame (AF miss)

| Field | Value |
|---|---|
| Severity | major |
| Component | Photo capture |
| Finding id | `out_of_focus` |
| Affected files | `assets/photo/out_of_focus.jpg` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `photo/out_of_focus.jpg`.

## Expected
Sharpness (Laplacian variance) ≥ 60.

## Actual
image is soft; possible AF miss. Measured: `0.6`; limit: `60.0`.

## Likely causes (hypotheses)
- AF did not converge before capture (low light or low contrast).
- OIS or AF actuator position not settled at exposure time.

## Manual follow-up on device
- Capture on a chart at several distances, in low light, and right after the app opens.
