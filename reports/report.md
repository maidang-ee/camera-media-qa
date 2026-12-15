# Camera media test report

**18 files checked · 5 pass · 13 fail**

## Suite accuracy (against planted defects)

- Detected 13 of 13 planted defects (100%)
- Missed: none
- False alarms: none

## Results

| File | Type | Result | Findings |
|---|---|---|---|
| `photo/blue_cast.jpg` | photo | ❌ fail | **minor** `color_cast`: strong blue cast; possible AWB error |
| `photo/good_01.jpg` | photo | ✅ pass | — |
| `photo/good_02_portrait.jpg` | photo | ✅ pass | — |
| `photo/invalid_orientation.jpg` | photo | ❌ fail | **major** `exif_bad_orientation`: EXIF orientation out of range; viewers may show the photo sideways |
| `photo/missing_exif.jpg` | photo | ❌ fail | **major** `exif_missing_fields`: required EXIF fields missing |
| `photo/out_of_focus.jpg` | photo | ❌ fail | **major** `out_of_focus`: image is soft; possible AF miss |
| `photo/overexposed.jpg` | photo | ❌ fail | **major** `overexposed`: highlight clipping above limit |
| `photo/truncated.jpg` | photo | ❌ fail | **critical** `decode_error`: file does not decode: image file is truncated (17 bytes not processed) |
| `photo/wrong_resolution.jpg` | photo | ❌ fail | **major** `wrong_resolution`: resolution does not match capture spec |
| `raw/dark_clean.dng` | raw | ✅ pass | — |
| `raw/dark_hot_pixels.dng` | raw | ❌ fail | **major** `hot_pixels`: 40 hot pixels in dark frame |
| `raw/scene_clean.dng` | raw | ✅ pass | — |
| `raw/scene_clipped.dng` | raw | ❌ fail | **major** `raw_clipping`: RAW highlights clipped at white level |
| `video/black_frames.mp4` | video | ❌ fail | **critical** `black_frames`: 6 black frame(s), first at frame 30 |
| `video/dropped_frames.mp4` | video | ❌ fail | **critical** `dropped_frames`: 10 frame(s) dropped; timestamp gap at 1.47s |
| `video/frozen.mp4` | video | ❌ fail | **critical** `frozen_frames`: 20 identical frames starting at frame 40 |
| `video/good.mp4` | video | ✅ pass | — |
| `video/wrong_fps.mp4` | video | ❌ fail | **major** `wrong_fps`: frame rate does not match recording mode |
