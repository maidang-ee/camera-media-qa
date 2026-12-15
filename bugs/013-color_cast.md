# Photo has a strong blue cast (AWB error)

| Field | Value |
|---|---|
| Severity | minor |
| Component | Photo capture |
| Finding id | `color_cast` |
| Affected files | `assets/photo/blue_cast.jpg` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `photo/blue_cast.jpg`.

## Expected
Gray-world channel imbalance ≤ 0.20.

## Actual
strong blue cast; possible AWB error. Measured: `0.352`; limit: `0.2`.

## Likely causes (hypotheses)
- AWB misjudging mixed lighting.
- Wrong light-source estimate kept from a previous scene.

## Manual follow-up on device
- Capture a gray card under daylight, tungsten and mixed light; compare to a reference device.
