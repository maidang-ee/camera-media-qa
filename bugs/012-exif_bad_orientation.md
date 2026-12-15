# Photo orientation tag is invalid (9); may display sideways

| Field | Value |
|---|---|
| Severity | major |
| Component | Photo capture |
| Finding id | `exif_bad_orientation` |
| Affected files | `assets/photo/invalid_orientation.jpg` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `photo/invalid_orientation.jpg`.

## Expected
EXIF orientation between 1 and 8.

## Actual
EXIF orientation out of range; viewers may show the photo sideways. Measured: `9`; limit: `1-8`.

## Likely causes (hypotheses)
- Device-orientation value written without mapping to EXIF values.
- Unknown orientation (face up/down) not handled.

## Manual follow-up on device
- Capture with the device face up, face down, and in each rotation; open on another computer.
