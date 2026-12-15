# Dark RAW frames show 40 hot pixels

| Field | Value |
|---|---|
| Severity | major |
| Component | RAW capture |
| Finding id | `hot_pixels` |
| Affected files | `assets/raw/dark_hot_pixels.dng` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `raw/dark_hot_pixels.dng`.

## Expected
At most 5 pixels more than 200 DN above black level in a dark frame.

## Actual
40 hot pixels in dark frame. Measured: `40`; limit: `5`.

## Likely causes (hypotheses)
- Defect-pixel correction not applied on the RAW path.
- Sensor unit outside its defect-pixel spec (check other units).

## Manual follow-up on device
- Shoot a lens-capped long exposure in RAW on several units and compare counts.
