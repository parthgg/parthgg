"""Face detection + embedding (OpenCV YuNet + SFace) and matching."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import cv2
import numpy as np

DETECTOR_FILE = "face_detection_yunet_2023mar.onnx"
RECOGNIZER_FILE = "face_recognition_sface_2021dec.onnx"

# SFace's published cosine-similarity threshold for "same person".
DEFAULT_THRESHOLD = 0.363
MIN_THRESHOLD, MAX_THRESHOLD = 0.30, 0.50
MAX_SIDE = 1600


@dataclass
class Face:
    box: tuple[int, int, int, int]  # x, y, w, h in original image pixels
    score: float
    embedding: np.ndarray  # float32, L2-normalised

    @property
    def area(self) -> int:
        return self.box[2] * self.box[3]


class FaceModel(Protocol):
    def detect(self, bgr: np.ndarray) -> list[Face]: ...


def strictness_to_threshold(strictness: float | None) -> float:
    """Admin slider 0 (loose) .. 100 (strict) -> cosine threshold. None = default."""
    if strictness is None:
        return DEFAULT_THRESHOLD
    s = min(max(float(strictness), 0.0), 100.0) / 100.0
    return round(MIN_THRESHOLD + s * (MAX_THRESHOLD - MIN_THRESHOLD), 4)


def best_matches(query: np.ndarray, embeddings: np.ndarray, threshold: float) -> np.ndarray:
    """Indices of rows with cosine similarity >= threshold, most similar first."""
    if len(embeddings) == 0:
        return np.zeros(0, dtype=np.int64)
    sims = embeddings @ query.astype(np.float32)
    idx = np.nonzero(sims >= threshold)[0]
    return idx[np.argsort(-sims[idx], kind="stable")]


class OpenCVFaceModel:
    def __init__(self, models_dir: Path, min_size: int = 40, score_threshold: float = 0.8):
        models_dir = Path(models_dir)
        self.min_size = min_size
        self.detector = cv2.FaceDetectorYN.create(
            str(models_dir / DETECTOR_FILE), "", (320, 320), score_threshold, 0.3, 5000
        )
        self.recognizer = cv2.FaceRecognizerSF.create(str(models_dir / RECOGNIZER_FILE), "")

    def detect(self, bgr: np.ndarray) -> list[Face]:
        h, w = bgr.shape[:2]
        scale = min(1.0, MAX_SIDE / max(h, w))
        img = bgr if scale == 1.0 else cv2.resize(bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
        self.detector.setInputSize((img.shape[1], img.shape[0]))
        _, dets = self.detector.detect(img)
        faces: list[Face] = []
        if dets is None:
            return faces
        for det in dets:
            fw, fh = det[2] / scale, det[3] / scale
            if min(fw, fh) < self.min_size:
                continue
            aligned = self.recognizer.alignCrop(img, det)
            feat = self.recognizer.feature(aligned).flatten().astype(np.float32)
            norm = np.linalg.norm(feat)
            if norm == 0:
                continue
            box = tuple(int(round(v / scale)) for v in det[:4])
            faces.append(Face(box=box, score=float(det[14]), embedding=feat / norm))
        return faces
