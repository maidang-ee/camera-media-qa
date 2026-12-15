# Photo has no camera metadata (exposure, ISO, camera model)

| Field | Value |
|---|---|
| Severity | major |
| Component | Photo capture |
| Finding id | `exif_missing_fields` |
| Affected files | `assets/photo/missing_exif.jpg` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `photo/missing_exif.jpg`.

## Expected
Make, Model, DateTimeOriginal, ExposureTime, FNumber and ISO are present.

## Actual
required EXIF fields missing. Measured: `['Make', 'Model', 'DateTimeOriginal', 'ExposureTime', 'FNumber', 'ISOSpeedRatings']`; limit: `['Make', 'Model', 'DateTimeOriginal', 'ExposureTime', 'FNumber', 'ISOSpeedRatings']`.

## Likely causes (hypotheses)
- Metadata writer skipped for this capture path.
- Metadata stripped by a later save or export step.

## Manual follow-up on device
- Check the info panel in Photos for each capture mode.
