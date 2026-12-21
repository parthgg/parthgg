"""Decoding photos/videos and making web-friendly derivatives."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Iterator, Literal

import cv2
import numpy as np
from PIL import Image, ImageOps

from .faces import Face

try:  # HEIC/HEIF support
    import pillow_heif

    pillow_heif.register_heif_opener()
except Exception:  # pragma: no cover
    pass

PHOTO_EXT = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif", ".tif", ".tiff", ".bmp"}
RAW_EXT = {".cr2", ".cr3", ".nef", ".arw", ".dng", ".raf", ".orf", ".rw2"}
VIDEO_EXT = {".mp4", ".mov", ".m4v", ".avi", ".mkv", ".mts", ".m2ts", ".webm", ".3gp", ".mxf"}
THUMB, WEB = 400, 1600


class UnsupportedMedia(Exception):
    pass


def classify(name: str, mime: str | None) -> Literal["photo", "video"] | None:
    ext = Path(name).suffix.lower()
    if ext in PHOTO_EXT or ext in RAW_EXT:
        return "photo"
    if ext in VIDEO_EXT:
        return "video"
    if mime:
        if mime.startswith("image/"):
            return "photo"
        if mime.startswith("video/"):
            return "video"
    return None


def load_image(path: Path) -> np.ndarray:
    """Decode to BGR uint8, honouring EXIF orientation. Raises UnsupportedMedia."""
    path = Path(path)
    try:
        if path.suffix.lower() in RAW_EXT:
            import rawpy

            with rawpy.imread(str(path)) as raw:
                rgb = raw.postprocess(use_camera_wb=True)
            return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    except Exception as exc:  # noqa: BLE001 - any decoder failure means unsupported
        raise UnsupportedMedia(f"cannot decode {path.name}: {exc}") from exc


def _resize_max(bgr: np.ndarray, side: int) -> np.ndarray:
    h, w = bgr.shape[:2]
    s = side / max(h, w)
    if s >= 1:
        return bgr
    return cv2.resize(bgr, (round(w * s), round(h * s)), interpolation=cv2.INTER_AREA)


def _write_jpg(path: Path, bgr: np.ndarray, quality: int) -> None:
    ok, buf = cv2.imencode(".jpg", bgr, [cv2.IMWRITE_JPEG_QUALITY, quality])
    if not ok:
        raise UnsupportedMedia("jpeg encode failed")
    path.write_bytes(buf.tobytes())


def make_photo_derivatives(bgr: np.ndarray, out_dir: Path, media_id: int) -> tuple[int, int]:
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_jpg(out_dir / f"{media_id}_thumb.jpg", _resize_max(bgr, THUMB), 80)
    _write_jpg(out_dir / f"{media_id}_web.jpg", _resize_max(bgr, WEB), 85)
    _write_jpg(out_dir / f"{media_id}_full.jpg", bgr, 92)
    h, w = bgr.shape[:2]
    return w, h


def probe_video(path: Path) -> tuple[int, int, float]:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", str(path)],
        capture_output=True, text=True,
    )
    try:
        info = json.loads(r.stdout)
        st = info["streams"][0]
        w, h = int(st["width"]), int(st["height"])
        rot = 0
        for sd in st.get("side_data_list", []) or []:
            rot = int(sd.get("rotation", 0) or 0)
        if abs(rot) in (90, 270):
            w, h = h, w
        return w, h, float(info["format"].get("duration", 0) or 0)
    except Exception as exc:  # noqa: BLE001
        raise UnsupportedMedia(f"cannot read video {path.name}: {r.stderr.strip()[:200]}") from exc


def probe_duration(path: Path) -> float:
    return probe_video(path)[2]


def sample_video_frames(path: Path, fps: float = 1.0) -> Iterator[tuple[float, np.ndarray]]:
    """Yield (seconds, BGR frame) at `fps` frames per second, decoded by ffmpeg."""
    w, h, _ = probe_video(path)
    proc = subprocess.Popen(
        ["ffmpeg", "-loglevel", "error", "-i", str(path), "-vf", f"fps={fps},scale={w}:{h}",
         "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
        stdout=subprocess.PIPE,
    )
    size = w * h * 3
    i = 0
    try:
        while True:
            buf = proc.stdout.read(size)
            if len(buf) < size:
                break
            yield i / fps, np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            i += 1
    finally:
        proc.stdout.close()
        proc.kill()
        proc.wait()


def _ffmpeg(args: list[str]) -> None:
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise UnsupportedMedia(f"ffmpeg failed: {r.stderr.strip()[:300]}")


def transcode_video(src: Path, dst: Path) -> None:
    """H.264/AAC MP4, at most 1080p on the short side's equivalent, web-optimised."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    _ffmpeg([
        "-i", str(src),
        "-vf", "scale='if(gt(iw,ih),min(1920,iw),-2)':'if(gt(iw,ih),-2,min(1920,ih))'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(dst),
    ])


def video_poster(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        _ffmpeg(["-ss", "1", "-i", str(src), "-frames:v", "1", "-vf", f"scale='min({WEB},iw)':-2", str(dst)])
    except UnsupportedMedia:
        pass
    if not dst.exists() or dst.stat().st_size == 0:  # clip shorter than 1s
        _ffmpeg(["-i", str(src), "-frames:v", "1", "-vf", f"scale='min({WEB},iw)':-2", str(dst)])


def collapse_appearances(
    hits: list[tuple[float, Face]], same_threshold: float = 0.5, gap: float = 2.0
) -> list[tuple[float, float, Face]]:
    """Merge per-frame faces of the same person seen within `gap` seconds into one span."""
    tracks: list[list] = []  # [t_start, t_end, best_face, last_embedding]
    for t, face in sorted(hits, key=lambda h: h[0]):
        best, best_sim = None, same_threshold
        for tr in tracks:
            if t - tr[1] > gap:
                continue
            sim = float(tr[3] @ face.embedding)
            if sim >= best_sim:
                best, best_sim = tr, sim
        if best is None:
            tracks.append([t, t, face, face.embedding])
        else:
            best[1] = t
            best[3] = face.embedding
            if face.score > best[2].score:
                best[2] = face
    return [(tr[0], tr[1], tr[2]) for tr in tracks]
