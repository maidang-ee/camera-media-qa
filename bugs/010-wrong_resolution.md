# Photo is saved at half resolution

| Field | Value |
|---|---|
| Severity | major |
| Component | Photo capture |
| Finding id | `wrong_resolution` |
| Affected files | `assets/photo/wrong_resolution.jpg` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `photo/wrong_resolution.jpg`.

## Expected
1600×1200.

## Actual
resolution does not match capture spec. Measured: `800x600`; limit: `1600x1200`.

## Likely causes (hypotheses)
- Binning or preview-size mode used for the full capture.
- Scaler setting not reset after a lower-resolution mode.

## Manual follow-up on device
- Switch between photo formats and aspect ratios, then check pixel size in file info.
