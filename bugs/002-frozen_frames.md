# Video freezes for about 0.7 s during recording

| Field | Value |
|---|---|
| Severity | critical |
| Component | Video recording |
| Finding id | `frozen_frames` |
| Affected files | `assets/video/frozen.mp4` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `video/frozen.mp4`.

## Expected
Consecutive frames differ while the scene is moving; at most 3 identical frames in a row.

## Actual
20 identical frames starting at frame 40. Measured: `20`; limit: `3`.

## Likely causes (hypotheses)
- ISP pipeline stall: the last buffer is re-encoded while a new one isn't ready.
- Encoder repeating frames to hold constant frame rate after upstream drops (see bug 001: a constant-frame-rate decoder turns drops into repeats).

## Manual follow-up on device
- Pan across a busy scene on device and look for the image stopping while audio continues.
