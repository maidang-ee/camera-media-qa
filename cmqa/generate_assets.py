"""Generate a synthetic camera test corpus: good captures plus captures with planted defects.

Every file is described in assets/manifest.json with the defects it was built to contain.
The suite is then scored against that ground truth, so a check that misses a planted
defect (or flags a clean file) shows up as a failure of the test suite itself.

Usage:  python -m cmqa.generate_assets [--out assets]
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import tifffile
from PIL import Image, ImageDraw, ImageFilter

from cmqa.spec import PHOTO_SPEC, VIDEO_SPEC

RNG = np.random.default_rng(7)
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

# EXIF tag ids
MAKE, MODEL, ORIENTATION, DATETIME = 0x010F, 0x0110, 0x0112, 0x0132
EXIF_IFD = 0x8769
EXPOSURE_TIME, FNUMBER, ISO, DATETIME_ORIGINAL = 0x829A, 0x829D, 0x8827, 0x9003


# --------------------------------------------------------------------------- photo
def scene(width: int, height: int, seed: int = 0) -> Image.Image:
    """A synthetic test chart: neutral gradient, colour patches, and sharp edges."""
    rng = np.random.default_rng(seed)
    x = np.linspace(0.15, 0.85, width)[None, :, None]
    y = np.linspace(0.0, 1.0, height)[:, None, None]
    base = (0.55 * x + 0.15 * y) * 255 * np.ones((height, width, 3))
    base += rng.normal(0, 2.0, base.shape)  # mild sensor-like noise
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    # colour checker style patches
    colors = [(115, 82, 68), (194, 150, 130), (98, 122, 157), (87, 108, 67),
              (133, 128, 177), (103, 189, 170), (214, 126, 44), (80, 91, 166),
              (193, 90, 99), (94, 60, 108), (157, 188, 64), (224, 163, 46)]
    pw, ph = width // 10, height // 8
    for i, c in enumerate(colors):
        cx = width // 12 + (i % 6) * (pw + pw // 4)
        cy = height // 10 + (i // 6) * (ph + ph // 4)
        d.rectangle([cx, cy, cx + pw, cy + ph], fill=c)
    # slanted-edge and line-pair targets for the focus check
    for k in range(18):
        x0 = width // 2 + k * (width // 60)
        d.line([x0, int(height * 0.55), x0 + width // 40, int(height * 0.9)],
               fill=(15, 15, 15) if k % 2 else (240, 240, 240), width=3)
    d.polygon([(width * 0.1, height * 0.9), (width * 0.4, height * 0.55),
               (width * 0.42, height * 0.9)], fill=(30, 30, 30))
    return img


def exif(orientation: int = 1, full: bool = True) -> Image.Exif:
    e = Image.Exif()
    e[ORIENTATION] = orientation
    if full:
        e[MAKE] = "CMQA"
        e[MODEL] = "SynthCam 1"
        e[DATETIME] = "2026:12:15 10:00:00"
        ifd = e.get_ifd(EXIF_IFD)
        ifd[EXPOSURE_TIME] = 1 / 120
        ifd[FNUMBER] = 1.8
        ifd[ISO] = 100
        ifd[DATETIME_ORIGINAL] = "2026:12:15 10:00:00"
    return e


def make_photos(out: Path) -> list[dict]:
    w, h = PHOTO_SPEC["width"], PHOTO_SPEC["height"]
    cases: list[dict] = []

    def save(name: str, img: Image.Image, ex: Image.Exif | None, defects: list[str], note: str):
        path = out / "photo" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        kwargs = {"quality": 92}
        if ex is not None:
            kwargs["exif"] = ex
        img.save(path, "JPEG", **kwargs)
        cases.append({"file": f"photo/{name}", "kind": "photo", "expected_defects": defects, "note": note})

    good = scene(w, h, seed=1)
    save("good_01.jpg", good, exif(), [], "clean capture")
    save("good_02_portrait.jpg", scene(w, h, seed=2), exif(orientation=6), [],
         "clean capture, rotated 90° via EXIF orientation 6")
    save("missing_exif.jpg", good, exif(full=False), ["exif_missing_fields"],
         "capture written without camera EXIF (Make/Model/exposure/ISO)")
    save("invalid_orientation.jpg", good, exif(orientation=9), ["exif_bad_orientation"],
         "EXIF orientation 9 is out of range 1-8")
    save("out_of_focus.jpg", good.filter(ImageFilter.GaussianBlur(6)), exif(), ["out_of_focus"],
         "AF miss: whole frame blurred")
    bright = np.clip(np.asarray(good, dtype=np.float32) * 2.6 + 40, 0, 255).astype(np.uint8)
    save("overexposed.jpg", Image.fromarray(bright), exif(), ["overexposed"],
         "AE overshoot: large highlight clipping")
    cast = np.asarray(good, dtype=np.float32) * np.array([0.72, 0.9, 1.25])
    save("blue_cast.jpg", Image.fromarray(np.clip(cast, 0, 255).astype(np.uint8)), exif(), ["color_cast"],
         "AWB error: strong blue cast")
    save("wrong_resolution.jpg", good.resize((w // 2, h // 2)), exif(), ["wrong_resolution"],
         "saved at half the specified resolution")

    # truncated file: valid header, data cut off mid-stream
    src = out / "photo" / "good_01.jpg"
    data = src.read_bytes()
    (out / "photo" / "truncated.jpg").write_bytes(data[: len(data) // 3])
    cases.append({"file": "photo/truncated.jpg", "kind": "photo", "expected_defects": ["decode_error"],
                  "note": "file write interrupted, two thirds of the JPEG missing"})
    return cases


# --------------------------------------------------------------------------- video
def video_frames(n: int, w: int, h: int, freeze: range | None = None, black: range | None = None):
    base = np.asarray(scene(w, h, seed=3), dtype=np.uint8)
    for i in range(n):
        j = freeze.start if freeze and i in freeze else i
        frame = np.roll(base, shift=j * 6, axis=1).copy()  # slow pan
        # moving marker so every frame is unique
        y = 40 + (j * 7) % (h - 80)
        frame[y:y + 30, 40:70] = (255, 40, 40)
        if black and i in black:
            frame[:] = 0
        yield frame


def write_video(path: Path, frames, w: int, h: int, fps: float):
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = imageio_ffmpeg.write_frames(str(path), (w, h), fps=fps, codec="libx264",
                                         pix_fmt_out="yuv420p", quality=7, macro_block_size=8,
                                         ffmpeg_log_level="error")
    writer.send(None)
    for f in frames:
        writer.send(np.ascontiguousarray(f))
    writer.close()


def make_videos(out: Path) -> list[dict]:
    w, h, fps = VIDEO_SPEC["width"], VIDEO_SPEC["height"], VIDEO_SPEC["fps"]
    n = int(fps * VIDEO_SPEC["min_duration_s"]) + 15
    cases = []

    def add(name, defects, note):
        cases.append({"file": f"video/{name}", "kind": "video", "expected_defects": defects, "note": note})

    write_video(out / "video" / "good.mp4", video_frames(n, w, h), w, h, fps)
    add("good.mp4", [], "clean 30 fps recording")

    write_video(out / "video" / "frozen.mp4", video_frames(n, w, h, freeze=range(40, 60)), w, h, fps)
    add("frozen.mp4", ["frozen_frames"], "pipeline stall: same frame repeated for 20 frames")

    write_video(out / "video" / "black_frames.mp4", video_frames(n, w, h, black=range(30, 36)), w, h, fps)
    add("black_frames.mp4", ["black_frames"], "6 black frames mid-recording (sensor dropout)")

    write_video(out / "video" / "wrong_fps.mp4", video_frames(n, w, h), w, h, 24)
    add("wrong_fps.mp4", ["wrong_fps"], "recorded at 24 fps when the mode is 30 fps")

    # dropped frames: remove frames 45-54 but keep original timestamps (variable frame rate)
    subprocess.run([FFMPEG, "-y", "-loglevel", "error", "-i", str(out / "video" / "good.mp4"),
                    "-vf", "select='not(between(n,45,54))'", "-fps_mode", "vfr",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(out / "video" / "dropped_frames.mp4")],
                   check=True)
    add("dropped_frames.mp4", ["dropped_frames"], "10 frames dropped, leaving a 367 ms timestamp gap")
    return cases


# --------------------------------------------------------------------------- RAW (DNG)
def write_dng(path: Path, raw: np.ndarray, black: int = 64, white: int = 4095):
    tags = [
        (50706, "B", 4, (1, 4, 0, 0), True),   # DNGVersion
        (50707, "B", 4, (1, 1, 0, 0), True),   # DNGBackwardVersion
        (33421, "H", 2, (2, 2), True),         # CFARepeatPatternDim
        (33422, "B", 4, (0, 1, 1, 2), True),   # CFAPattern = RGGB
        (50710, "B", 3, (0, 1, 2), True),      # CFAPlaneColor
        (50711, "H", 1, 1, True),              # CFALayout
        (50714, "H", 1, black, True),          # BlackLevel
        (50717, "H", 1, white, True),          # WhiteLevel
        (271, "s", 0, "CMQA", True),
        (272, "s", 0, "SynthCam 1", True),
        (50708, "s", 0, "CMQA SynthCam 1", True),
        (50721, "2i", 9, (1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1), True),  # ColorMatrix1
        (50778, "H", 1, 21, True),             # CalibrationIlluminant1 = D65
        (50728, "2I", 3, (1, 1, 1, 1, 1, 1), True),  # AsShotNeutral
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    tifffile.imwrite(path, raw.astype(np.uint16), photometric=32803, bitspersample=16,
                     extratags=tags, subfiletype=0)


def make_raw(out: Path) -> list[dict]:
    h, w = 480, 640
    cases = []

    def add(name, defects, note):
        cases.append({"file": f"raw/{name}", "kind": "raw", "expected_defects": defects, "note": note})

    dark = RNG.normal(64, 2.0, (h, w))
    write_dng(out / "raw" / "dark_clean.dng", np.clip(dark, 0, 4095))
    add("dark_clean.dng", [], "lens-capped dark frame, no defective pixels")

    hot = dark.copy()
    ys, xs = RNG.integers(0, h, 40), RNG.integers(0, w, 40)
    hot[ys, xs] = RNG.integers(1500, 4095, 40)
    write_dng(out / "raw" / "dark_hot_pixels.dng", np.clip(hot, 0, 4095))
    add("dark_hot_pixels.dng", ["hot_pixels"], "dark frame with 40 hot pixels")

    lit = np.asarray(scene(w, h, seed=4).convert("L"), dtype=np.float32) / 255 * 3000 + 64
    write_dng(out / "raw" / "scene_clean.dng", lit)
    add("scene_clean.dng", [], "normally exposed RAW scene")

    clipped = np.clip(lit * 3.0, 0, 4095)
    write_dng(out / "raw" / "scene_clipped.dng", clipped)
    add("scene_clipped.dng", ["raw_clipping"], "RAW scene with heavy highlight clipping at white level")
    return cases


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="assets")
    out = Path(ap.parse_args().out)
    out.mkdir(parents=True, exist_ok=True)
    cases = make_photos(out) + make_videos(out) + make_raw(out)
    (out / "manifest.json").write_text(json.dumps({"cases": cases}, indent=2))
    planted = sum(len(c["expected_defects"]) for c in cases)
    print(f"Generated {len(cases)} files ({planted} planted defects) in {out}/")


if __name__ == "__main__":
    main()
