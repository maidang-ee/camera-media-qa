# Recording flashes black for 6 frames

| Field | Value |
|---|---|
| Severity | critical |
| Component | Video recording |
| Finding id | `black_frames` |
| Affected files | `assets/video/black_frames.mp4` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `video/black_frames.mp4`.

## Expected
No black frames in a normally lit recording.

## Actual
6 black frame(s), first at frame 30. Measured: `6`; limit: `0`.

## Likely causes (hypotheses)
- Sensor dropout or a mode switch (e.g. HDR or lens switch) mid-recording.
- ISP output buffer delivered before it was written.

## Manual follow-up on device
- Record while zooming across lens switch points and while lighting changes.
