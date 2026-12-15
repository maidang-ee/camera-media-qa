"""Automated checks for photos (JPEG), videos (MP4) and RAW captures (DNG).

Every check returns a list of Finding objects. An empty list means the check passed.
A finding id (e.g. "out_of_focus") is stable, so results can be compared to ground truth
and tracked across builds.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import asdict, dataclass
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import ExifTags, Image, ImageOps

from cmqa.spec import PHOTO_SPEC, RAW_SPEC, VIDEO_SPEC

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


@dataclass
class Finding:
    id: str
    severity: str  # "critical" | "major" | "minor"
    message: str
    measured: object = None
    limit: object = None

    def to_dict(self):
        return asdict(self)


# --------------------------------------------------------------------------- helpers
def luma(rgb: np.ndarray) -> np.ndarray:
    rgb = rgb.astype(np.float32)
    return 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]


def laplacian_variance(gray: np.ndarray) -> float:
    g = gray.astype(np.float32)
    lap = (-4 * g[1:-1, 1:-1] + g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:])
    return float(lap.var())


# --------------------------------------------------------------------------- photo
def check_photo(path: Path, spec: dict = PHOTO_SPEC) -> list[Finding]:
    try:
        with Image.open(path) as im:
            im.load()
            exif = im.getexif()
            rgb = np.asarray(im.convert("RGB"))
            raw_size = im.size
    except Exception as e:  # truncated, corrupt or unsupported file
        return [Finding("decode_error", "critical", f"file does not decode: {e}")]

    findings: list[Finding] = []

    # resolution (sensor orientation, before EXIF rotation)
    if raw_size != (spec["width"], spec["height"]):
        findings.append(Finding("wrong_resolution", "major", "resolution does not match capture spec",
                                f"{raw_size[0]}x{raw_size[1]}", f"{spec['width']}x{spec['height']}"))

    # EXIF fields
    names = {ExifTags.TAGS.get(k, k): v for k, v in exif.items()}
    names.update({ExifTags.TAGS.get(k, k): v for k, v in exif.get_ifd(0x8769).items()})
    missing = [f for f in spec["required_exif"] if f not in names]
    if missing:
        findings.append(Finding("exif_missing_fields", "major", "required EXIF fields missing",
                                missing, spec["required_exif"]))
    orientation = names.get("Orientation", 1)
    if orientation not in range(1, 9):
        findings.append(Finding("exif_bad_orientation", "major",
                                "EXIF orientation out of range; viewers may show the photo sideways",
                                orientation, "1-8"))

    y = luma(rgb)

    # focus
    sharp = laplacian_variance(y)
    if sharp < spec["min_sharpness"]:
        findings.append(Finding("out_of_focus", "major", "image is soft; possible AF miss",
                                round(sharp, 1), spec["min_sharpness"]))

    # exposure
    hi = float((y >= 250).mean())
    lo = float((y <= 5).mean())
    if hi > spec["max_clipped_highlights"]:
        findings.append(Finding("overexposed", "major", "highlight clipping above limit",
                                round(hi, 3), spec["max_clipped_highlights"]))
    if lo > spec["max_clipped_shadows"]:
        findings.append(Finding("underexposed", "major", "shadow clipping above limit",
                                round(lo, 3), spec["max_clipped_shadows"]))

    # white balance (gray world), on unclipped pixels only
    mask = (y > 10) & (y < 245)
    if mask.any():
        r, g, b = (float(rgb[..., c][mask].mean()) for c in range(3))
        cast = max(abs(r / g - 1), abs(b / g - 1))
        if cast > spec["max_color_cast"]:
            hue = "blue" if b > r else "red/yellow"
            findings.append(Finding("color_cast", "minor", f"strong {hue} cast; possible AWB error",
                                    round(cast, 3), spec["max_color_cast"]))
    return findings


# --------------------------------------------------------------------------- video
def probe_video(path: Path) -> dict:
    """Read stream info and every frame's presentation timestamp using ffmpeg's showinfo."""
    proc = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path), "-vf", "showinfo", "-f", "null", "-"],
                          capture_output=True, text=True)
    err = proc.stderr
    if proc.returncode != 0:
        raise RuntimeError(err.strip().splitlines()[-1] if err.strip() else "ffmpeg failed")
    stream = re.search(r"Video: (\w+).*?, (\d+)x(\d+).*?, ([\d.]+) fps", err)
    pts = [float(t) for t in re.findall(r"pts_time:([\d.]+)", err)]
    return {
        "codec": stream.group(1) if stream else None,
        "width": int(stream.group(2)) if stream else None,
        "height": int(stream.group(3)) if stream else None,
        "nominal_fps": float(stream.group(4)) if stream else None,
        "pts": pts,
    }


def check_video(path: Path, spec: dict = VIDEO_SPEC) -> list[Finding]:
    try:
        info = probe_video(path)
    except Exception as e:
        return [Finding("decode_error", "critical", f"video does not decode: {e}")]

    findings: list[Finding] = []
    pts = info["pts"]
    if (info["width"], info["height"]) != (spec["width"], spec["height"]):
        findings.append(Finding("wrong_resolution", "major", "resolution does not match recording mode",
                                f"{info['width']}x{info['height']}", f"{spec['width']}x{spec['height']}"))

    if len(pts) > 1:
        intervals = np.diff(pts)
        median_interval = float(np.median(intervals))
        measured_fps = 1 / median_interval if median_interval else 0
        if abs(measured_fps - spec["fps"]) > spec["fps_tolerance"]:
            findings.append(Finding("wrong_fps", "major", "frame rate does not match recording mode",
                                    round(measured_fps, 2), spec["fps"]))
        else:
            frame = 1 / spec["fps"]
            gaps = [(pts[i], float(d)) for i, d in enumerate(intervals) if d > spec["max_gap_frames"] * frame]
            if gaps:
                lost = sum(round(d / frame) - 1 for _, d in gaps)
                at = ", ".join(f"{t:.2f}s" for t, _ in gaps[:3])
                findings.append(Finding("dropped_frames", "critical",
                                        f"{lost} frame(s) dropped; timestamp gap at {at}", lost, 0))
        duration = pts[-1] - pts[0] + median_interval
        if duration < spec["min_duration_s"]:
            findings.append(Finding("short_duration", "major", "recording shorter than requested",
                                    round(duration, 2), spec["min_duration_s"]))

    # frame content: frozen and black frames
    # passthrough: decode each stored frame once, so a timestamp gap is not filled with copies
    reader = imageio_ffmpeg.read_frames(str(path), output_params=["-fps_mode", "passthrough"])
    meta = reader.__next__()
    w, h = meta["size"]
    prev = None
    run = longest = 0
    freeze_start = None
    black = []
    for i, buf in enumerate(reader):
        y = luma(np.frombuffer(buf, np.uint8).reshape(h, w, 3)[::4, ::4])
        if y.mean() < spec["black_luma"]:
            black.append(i)
        if prev is not None and np.abs(y - prev).mean() < spec["freeze_diff"] and y.mean() >= spec["black_luma"]:
            run += 1
            if run > longest:
                longest, freeze_start = run, i - run
        else:
            run = 0
        prev = y
    if longest + 1 > spec["max_frozen_run"]:
        findings.append(Finding("frozen_frames", "critical",
                                f"{longest + 1} identical frames starting at frame {freeze_start}",
                                longest + 1, spec["max_frozen_run"]))
    if black:
        findings.append(Finding("black_frames", "critical",
                                f"{len(black)} black frame(s), first at frame {black[0]}", len(black), 0))
    return findings


# --------------------------------------------------------------------------- RAW
def check_raw(path: Path, spec: dict = RAW_SPEC) -> list[Finding]:
    import rawpy

    try:
        with rawpy.imread(str(path)) as r:
            raw = r.raw_image_visible.astype(np.int32)
            black = int(np.mean(r.black_level_per_channel))
            white = int(r.white_level)
            r.postprocess(half_size=True)  # make sure a full demosaic path works
    except Exception as e:
        return [Finding("decode_error", "critical", f"RAW does not decode: {e}")]

    findings: list[Finding] = []
    if white <= black:
        findings.append(Finding("bad_levels", "critical", "white level is not above black level",
                                {"black": black, "white": white}))
        return findings

    is_dark_frame = np.median(raw) < black + 20
    if is_dark_frame:
        hot = int((raw > black + spec["hot_pixel_dn"]).sum())
        if hot > spec["max_hot_pixels"]:
            findings.append(Finding("hot_pixels", "major", f"{hot} hot pixels in dark frame",
                                    hot, spec["max_hot_pixels"]))
    else:
        clipped = float((raw >= white).mean())
        if clipped > spec["max_clipped_fraction"]:
            findings.append(Finding("raw_clipping", "major", "RAW highlights clipped at white level",
                                    round(clipped, 3), spec["max_clipped_fraction"]))
    return findings


CHECKS = {"photo": check_photo, "video": check_video, "raw": check_raw}
SUFFIX_KIND = {".jpg": "photo", ".jpeg": "photo", ".png": "photo", ".mp4": "video", ".mov": "video", ".dng": "raw"}
