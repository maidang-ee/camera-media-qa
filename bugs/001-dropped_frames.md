# Video skips about a third of a second mid-recording

| Field | Value |
|---|---|
| Severity | critical |
| Component | Video recording |
| Finding id | `dropped_frames` |
| Affected files | `assets/video/dropped_frames.mp4` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `video/dropped_frames.mp4`.

## Expected
Every frame interval is 33.3 ms (30 fps) for the whole recording.

## Actual
10 frame(s) dropped; timestamp gap at 1.47s. Measured: `10`; limit: `0`.

## Likely causes (hypotheses)
- Encoder or ISP back-pressure: frames dropped when the encoder queue is full.
- Thermal or bandwidth throttling causing the sensor to skip readouts.
- Timestamp source switching mid-stream (frames present but mis-stamped).

## Manual follow-up on device
- Record 60 s clips while the device is warm and check playback for visible jumps.
- Repeat with other apps running to test bandwidth pressure.
