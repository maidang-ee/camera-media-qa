# Triage summary

Written by the Claude Code `/triage` agent from `reports/results.json`.

**Run:** 18 files · 5 pass · 13 fail (72% fail rate on a corpus built to fail)
**Suite accuracy:** 13 of 13 planted defects detected · 0 false alarms

| Severity | Count | Issues |
|---|---|---|
| Critical | 4 | [001 dropped frames](001-dropped_frames.md), [002 frozen frames](002-frozen_frames.md), [003 black frames](003-black_frames.md), [004 photo won't open](004-decode_error.md) |
| Major | 8 | [005 wrong fps](005-wrong_fps.md), [006 out of focus](006-out_of_focus.md), [007 overexposed](007-overexposed.md), [008 RAW clipping](008-raw_clipping.md), [009 hot pixels](009-hot_pixels.md), [010 half resolution](010-wrong_resolution.md), [011 missing EXIF](011-exif_missing_fields.md), [012 bad orientation](012-exif_bad_orientation.md) |
| Minor | 1 | [013 blue cast](013-color_cast.md) |

## Fix first

1. **004: Photo is saved but won't open.** The user loses the photo with no way to recover it; this is the worst outcome a camera can have.
2. **001: Video skips frames.** Lost frames can't be recovered, and 002 may be the same root cause seen through a constant-frame-rate decoder, so fixing 001 may close two bugs.
3. **003: Recording flashes black.** Very visible to users in every clip it affects, and usually points to a sensor or mode-switch timing problem that will show up elsewhere too.
