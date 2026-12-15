# 30 fps recording mode records at 24 fps

| Field | Value |
|---|---|
| Severity | major |
| Component | Video recording |
| Finding id | `wrong_fps` |
| Affected files | `assets/video/wrong_fps.mp4` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `video/wrong_fps.mp4`.

## Expected
30 ± 0.5 fps in 30 fps mode.

## Actual
frame rate does not match recording mode. Measured: `24.0`; limit: `30.0`.

## Likely causes (hypotheses)
- Sensor mode table maps the 30 fps setting to a 24 fps mode.
- Setting not applied when switching modes quickly.

## Manual follow-up on device
- Switch between 24/30/60 fps in settings and record a clip after each switch; check the frame rate in file info.
