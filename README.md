# camera-media-qa

Automated QA for camera output (photos, videos and RAW files), with **Claude Code as the QA agent** that runs the suite, triages failures and files bug reports.

I'm a camera engineer who spent two years testing and calibrating smartphone camera modules (AF, OIS, ISP) for mass production. I built this to show how I'd approach camera *software* QA: test the files the camera writes, decide what to automate and what to leave to a human, and use an AI agent for the repetitive triage work.

## What it does

```
generate test corpus ──► run checks ──► report.md + results.json ──► /triage (Claude Code) ──► bugs/*.md + SUMMARY.md
 (planted defects)        photo/video/RAW                                                      
```

- **18 synthetic captures**: clean files plus files with 13 planted defects, each described in `assets/manifest.json`.
- **19 automated checks** across three media types, each mapped to a camera pipeline stage:
  - **Photo (JPEG):** decode, resolution, required EXIF, orientation, focus (AF), exposure (AE), color cast (AWB)
  - **Video (H.264/MP4):** frame rate, dropped frames from timestamp gaps, frozen frames, black frames, duration
  - **RAW (DNG):** decode and demosaic, black/white levels, hot pixels in dark frames, highlight clipping
- **The suite is tested too.** `pytest` checks that every planted defect is caught and every clean file passes. Current result: **13/13 detected, 0 false alarms.**
- **Claude Code agent commands** in `.claude/commands/`:
  - `/triage`: runs the suite, groups failures into issues, files bug reports (steps to reproduce, expected vs. actual, hypotheses by pipeline stage, manual follow-up), merges duplicates, and writes a prioritized summary.
  - `/new-check <feature>`: decides whether a failure mode can be automated; if so, adds the spec, the check, a planted-defect file and a test; if not, adds it to the manual test list.
- **[TEST_PLAN.md](TEST_PLAN.md)**: coverage matrix showing which failure modes are automated and which stay manual, and why.

## Example output

- [reports/report.md](reports/report.md): test report from one run
- [bugs/SUMMARY.md](bugs/SUMMARY.md): triage summary and the issues to fix first
- [bugs/001-dropped_frames.md](bugs/001-dropped_frames.md): an example bug report

## A bug the suite found in itself

The first run flagged the dropped-frames video as *also* having frozen frames, a false alarm. The cause: the video decoder outputs a constant frame rate, so it filled the timestamp gap with copies of the last frame, and the dropped frames looked like a freeze. Decoding with `-fps_mode passthrough` fixed it. It's also a useful lesson for device testing: a stall seen in playback may really be dropped frames upstream, so bug 002 notes it may share a root cause with bug 001.

## Run it

Requires Python 3.10+. FFmpeg comes with the `imageio-ffmpeg` package.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m cmqa.generate_assets          # build the test corpus in assets/
.venv/bin/python -m cmqa.run assets --score       # run checks, write reports/
.venv/bin/python -m pytest -q                     # test the suite itself
```

Then, in [Claude Code](https://claude.com/claude-code), from this folder:

```
/triage
/new-check "Live Photo is saved without its paired video"
```

## Point it at real captures

`python -m cmqa.run <folder>` checks any folder of `.jpg`, `.mp4`/`.mov` and `.dng` files against the specs in `cmqa/spec.py`. Adjust the resolution, frame rate and thresholds there to match the device and capture mode under test.

## Layout

| Path | What it is |
|---|---|
| `cmqa/spec.py` | Capture specs and pass/fail limits |
| `cmqa/checks.py` | The checks; each returns findings with a stable id, severity, measured value and limit |
| `cmqa/generate_assets.py` | Synthetic corpus with planted defects and ground truth |
| `cmqa/run.py` | Runner and report writer; `--score` compares results to ground truth |
| `tests/` | Tests for the suite |
| `.claude/commands/` | Claude Code agent commands |
| `CLAUDE.md` | Rules the agent follows (e.g. never loosen a threshold to make a test pass) |
| `bugs/` | Bug reports filed by the triage agent |

## License

MIT. See [LICENSE](LICENSE).
