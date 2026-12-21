import subprocess

import cv2
import numpy as np
import pytest
from PIL import Image

from facesearch import media
from facesearch.faces import Face
from tests.conftest import unit


def test_classify():
    assert media.classify("a.JPG", None) == "photo"
    assert media.classify("a.nef", None) == "photo"
    assert media.classify("clip.MOV", None) == "video"
    assert media.classify("x", "video/mp4") == "video"
    assert media.classify("notes.txt", "text/plain") is None


def test_load_image_applies_exif_rotation(tmp_path):
    img = Image.new("RGB", (200, 100), (255, 0, 0))
    exif = img.getexif()
    exif[0x0112] = 6  # rotate 90 CW on display
    p = tmp_path / "r.jpg"
    img.save(p, exif=exif)
    bgr = media.load_image(p)
    assert bgr.shape[:2] == (200, 100)


def test_load_image_rejects_corrupt(tmp_path):
    p = tmp_path / "bad.jpg"
    p.write_bytes(b"not an image")
    with pytest.raises(media.UnsupportedMedia):
        media.load_image(p)


def test_derivatives_sizes(tmp_path):
    bgr = np.zeros((2000, 3000, 3), np.uint8)
    w, h = media.make_photo_derivatives(bgr, tmp_path, 7)
    assert (w, h) == (3000, 2000)
    assert max(Image.open(tmp_path / "7_thumb.jpg").size) == 400
    assert max(Image.open(tmp_path / "7_web.jpg").size) == 1600
    assert Image.open(tmp_path / "7_full.jpg").size == (3000, 2000)


@pytest.fixture
def clip(tmp_path):
    p = tmp_path / "clip.mov"
    subprocess.run(
        ["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=25:duration=3",
         "-c:v", "mpeg4", str(p)],
        check=True,
    )
    return p


def test_sample_video_frames_count(clip):
    frames = list(media.sample_video_frames(clip, fps=1.0))
    assert len(frames) == 3
    assert [round(t) for t, _ in frames] == [0, 1, 2]
    assert frames[0][1].shape == (240, 320, 3)
    assert abs(media.probe_duration(clip) - 3.0) < 0.2


def test_transcode_and_poster(clip, tmp_path):
    out = tmp_path / "o.mp4"
    media.transcode_video(clip, out)
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                            "stream=codec_name", "-of", "csv=p=0", str(out)], capture_output=True, text=True)
    assert probe.stdout.strip() == "h264"
    poster = tmp_path / "p.jpg"
    media.video_poster(clip, poster)
    assert cv2.imread(str(poster)) is not None


def _f(v):
    return Face(box=(0, 0, 10, 10), score=0.9, embedding=unit(v))


def test_collapse_appearances_merges_and_splits():
    a, b = [1, 0, 0], [0, 1, 0]
    hits = [(0.0, _f(a)), (1.0, _f(a)), (1.0, _f(b)), (2.0, _f(a)), (10.0, _f(a))]
    apps = media.collapse_appearances(hits)
    spans = sorted((s, e, round(float(f.embedding[0]))) for s, e, f in apps)
    assert spans == [(0.0, 2.0, 1), (1.0, 1.0, 0), (10.0, 10.0, 1)]


def test_rotated_phone_video_frames_are_upright(tmp_path):
    base, rot = tmp_path / "b.mp4", tmp_path / "r.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=320x240:rate=5:duration=2",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(base)], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-display_rotation", "90", "-i", str(base), "-c", "copy", str(rot)],
                   check=True)
    frames = list(media.sample_video_frames(rot))
    assert frames and frames[0][1].shape == (320, 240, 3)


def test_sample_video_frames_forces_probed_size(monkeypatch, clip):
    # If ffprobe misreports orientation (legacy rotate tags), frames must still be the size we read.
    monkeypatch.setattr(media, "probe_video", lambda p: (100, 80, 3.0))
    frames = list(media.sample_video_frames(clip))
    assert len(frames) == 3 and frames[0][1].shape == (80, 100, 3)
