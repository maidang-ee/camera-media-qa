# Test plan: camera output quality

**Scope:** files the camera writes: still photos (JPEG), video recordings (MP4/H.264) and RAW captures (DNG).
**Out of scope:** the camera app UI, capture latency, and on-device performance. Those need a device and a human, and are listed under manual tests.

## Approach

Each failure mode is sorted into one of two buckets:

- **Automate** when the defect is objective and can be measured from the output file: a number against a spec limit, the same answer every run.
- **Test manually** when the defect depends on human perception, on-device interaction, or behavior over time that a file can't capture.

The automated suite is tested itself: a synthetic corpus contains files with known, planted defects, and the suite must catch 100% of them with 0 false alarms (`pytest`).

## Coverage matrix

| Area | Failure mode | Pipeline stage | How tested | Check id | Limit (`cmqa/spec.py`) |
|---|---|---|---|---|---|
| Photo | File won't open / truncated | File writer | Automated | `decode_error` | must decode |
| Photo | Wrong output resolution | ISP scaler / encoder | Automated | `wrong_resolution` | 1600×1200 |
| Photo | Missing capture metadata | Metadata writer | Automated | `exif_missing_fields` | Make, Model, DateTimeOriginal, ExposureTime, FNumber, ISO |
| Photo | Invalid orientation tag | Metadata writer | Automated | `exif_bad_orientation` | 1–8 |
| Photo | Out of focus (AF miss) | AF | Automated | `out_of_focus` | Laplacian variance ≥ 60 |
| Photo | Overexposed (AE) | AE | Automated | `overexposed` | ≤ 5% clipped highlights |
| Photo | Underexposed (AE) | AE | Automated | `underexposed` | ≤ 10% clipped shadows |
| Photo | Color cast (AWB) | AWB | Automated | `color_cast` | gray-world imbalance ≤ 0.20 |
| Photo | Skin tones / overall look | ISP tuning | **Manual** | — | side-by-side review vs. reference device |
| Photo | Shutter lag, burst feel | Capture pipeline | **Manual** | — | on device, timed with a reference clock |
| Video | File won't decode | Muxer / file writer | Automated | `decode_error` | must decode |
| Video | Wrong output resolution | Sensor mode / encoder | Automated | `wrong_resolution` | 1280×720 |
| Video | Wrong frame rate for mode | Sensor mode / encoder | Automated | `wrong_fps` | 30 ± 0.5 fps |
| Video | Dropped frames | Pipeline / encoder | Automated | `dropped_frames` | no gap > 1.5 frame intervals |
| Video | Frozen frames (stall) | ISP / encoder | Automated | `frozen_frames` | ≤ 3 identical frames in a row |
| Video | Black frames (dropout) | Sensor / ISP | Automated | `black_frames` | 0 |
| Video | Too short / cut off | Recorder | Automated | `short_duration` | ≥ 3.0 s |
| Video | Stabilization feel, judder | OIS / EIS | **Manual** | — | handheld walk test, reviewed on device |
| Video | Audio/video sync | Muxer | **Manual** (automation candidate) | — | clap test, ≤ 1 frame offset |
| RAW | File won't decode | File writer | Automated | `decode_error` | must decode and demosaic |
| RAW | Bad black/white levels | Sensor calibration | Automated | `bad_levels` | white > black |
| RAW | Hot pixels | Sensor / defect-pixel correction | Automated | `hot_pixels` | ≤ 5 in a dark frame |
| RAW | Highlight clipping | AE / sensor | Automated | `raw_clipping` | ≤ 2% photosites at white level |
| RAW | RAW vs. processed look | ISP / editor | **Manual** | — | open in Photos and Lightroom, compare |

## Entry and exit criteria

- **Entry:** a build is testable when it produces files for all three media types.
- **Exit:** no open critical issues, no major issues without an owner, and the suite at 100% detection / 0 false alarms.

## Reporting

Each run writes `reports/report.md` for engineers and managers. The Claude Code `/triage` command turns failures into bug reports in `bugs/`, merges duplicates, and writes `bugs/SUMMARY.md` with the issues to fix first.
