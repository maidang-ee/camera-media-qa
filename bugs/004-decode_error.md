# Photo is saved but won't open

| Field | Value |
|---|---|
| Severity | critical |
| Component | Photo capture |
| Finding id | `decode_error` |
| Affected files | `assets/photo/truncated.jpg` |
| Reproducible | always |

## Steps to reproduce
1. `.venv/bin/python -m cmqa.generate_assets`
2. `.venv/bin/python -m cmqa.run assets`
3. Open `reports/results.json` and find `photo/truncated.jpg`.

## Expected
Every saved photo decodes completely.

## Actual
file does not decode: image file is truncated (17 bytes not processed). Measured: `None`; limit: `None`.

## Likely causes (hypotheses)
- File write interrupted (app backgrounded, storage full, or crash during save).
- Write not flushed before the file was closed.

## Manual follow-up on device
- Capture, then immediately background the app or lock the device; repeat with storage nearly full.
- Check that Photos shows a thumbnail and opens the full image.
