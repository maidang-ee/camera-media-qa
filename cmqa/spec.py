"""Capture specs and pass/fail thresholds. Each check cites the spec it enforces."""

PHOTO_SPEC = {
    "width": 1600,
    "height": 1200,
    "required_exif": ["Make", "Model", "DateTimeOriginal", "ExposureTime", "FNumber", "ISOSpeedRatings"],
    # focus: variance of the Laplacian on the luma channel; below this = soft / AF miss
    "min_sharpness": 60.0,
    # exposure: share of pixels at >= 250 (highlights) or <= 5 (shadows)
    "max_clipped_highlights": 0.05,
    "max_clipped_shadows": 0.10,
    # AWB: gray-world channel imbalance, max(|R/G-1|, |B/G-1|)
    "max_color_cast": 0.20,
}

VIDEO_SPEC = {
    "width": 1280,
    "height": 720,
    "fps": 30.0,
    "fps_tolerance": 0.5,
    "min_duration_s": 3.0,
    # a gap longer than this many frame intervals counts as dropped frames
    "max_gap_frames": 1.5,
    # frames whose mean abs difference from the previous frame is below this are "identical"
    "freeze_diff": 0.5,
    "max_frozen_run": 3,
    "black_luma": 8.0,
}

RAW_SPEC = {
    # hot pixel: a dark-frame pixel this many DN above the black level
    "hot_pixel_dn": 200,
    "max_hot_pixels": 5,
    # share of photosites at or above the white level
    "max_clipped_fraction": 0.02,
}
