# RAW capture clips highlights at the sensor

| Field | Value |
|---|---|
| Severity | major |
| Component | RAW capture |
| Finding id | `raw_clipping` |
| Affected files | `assets/raw/scene_clipped.dng` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `raw/scene_clipped.dng`.

## Expected
At most 2% of photosites at the white level.

## Actual
RAW highlights clipped at white level. Measured: `0.378`; limit: `0.02`.

## Likely causes (hypotheses)
- RAW exposure taken from the processed-photo AE target, without RAW headroom.
- White level written incorrectly in DNG metadata.

## Manual follow-up on device
- Shoot a bright scene in RAW and in JPEG; compare highlight recovery in an editor.
