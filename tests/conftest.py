import os
from pathlib import Path

import numpy as np
import pytest

from facesearch.faces import Face

ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = Path(os.environ.get("MODELS_DIR", ROOT / "models"))
TEST_FACES = Path(os.environ.get("FACESEARCH_TEST_FACES", ROOT / "data" / "test_faces"))

has_models = (MODELS_DIR / "face_detection_yunet_2023mar.onnx").exists() and (
    MODELS_DIR / "face_recognition_sface_2021dec.onnx"
).exists()
has_faces = TEST_FACES.exists() and any(TEST_FACES.iterdir())
needs_real = pytest.mark.skipif(
    not (has_models and has_faces),
    reason="needs models (scripts/download_models.sh) and test faces (scripts/fetch_test_faces.py)",
)


def unit(v):
    v = np.asarray(v, dtype=np.float32)
    return v / np.linalg.norm(v)


# Colour (BGR of the top-left pixel) -> identity vector, used by FakeFaceModel.
PEOPLE = {
    (0, 0, 255): unit([1, 0, 0, 0]),  # red = Alice
    (0, 255, 0): unit([0, 1, 0, 0]),  # green = Bob
    (255, 0, 0): unit([0, 0, 1, 0]),  # blue = Carol
}


class FakeFaceModel:
    """Detects one 'face' per solid-colour quadrant: the colour decides the identity.

    Images are split into left/right halves; each half whose top-left pixel
    colour is in PEOPLE yields one face. White/black halves yield no face.
    """

    def detect(self, bgr):
        h, w = bgr.shape[:2]
        faces = []
        for x0 in (0, w // 2):
            px = bgr[2, x0 + 2].astype(int)
            emb = next((v for c, v in PEOPLE.items() if np.abs(px - np.array(c)).max() < 40), None)
            if emb is not None:
                faces.append(Face(box=(x0, 0, w // 2, h), score=0.99, embedding=emb.copy()))
        return faces


@pytest.fixture
def fake_model():
    return FakeFaceModel()


def solid(colour_left, colour_right=None, size=(120, 160)):
    h, w = size
    img = np.zeros((h, w, 3), dtype=np.uint8)
    img[:, : w // 2] = colour_left
    img[:, w // 2 :] = colour_right if colour_right is not None else colour_left
    return img
