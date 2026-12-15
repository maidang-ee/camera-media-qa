# Photo is badly overexposed

| Field | Value |
|---|---|
| Severity | major |
| Component | Photo capture |
| Finding id | `overexposed` |
| Affected files | `assets/photo/overexposed.jpg` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `photo/overexposed.jpg`.

## Expected
At most 5% of pixels clipped to white.

## Actual
highlight clipping above limit. Measured: `0.563`; limit: `0.05`.

## Likely causes (hypotheses)
- AE overshoot after a scene change (dark to bright).
- Exposure compensation stuck from a previous capture.

## Manual follow-up on device
- Point from a dark room to a window and capture immediately; repeat several times.
