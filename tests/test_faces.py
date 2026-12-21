import cv2
import numpy as np

from facesearch.faces import DEFAULT_THRESHOLD, OpenCVFaceModel, best_matches, strictness_to_threshold
from tests.conftest import MODELS_DIR, TEST_FACES, needs_real, unit


def test_best_matches_threshold_and_order():
    q = unit([1, 0, 0])
    embs = np.stack([unit([0, 1, 0]), unit([1, 0.1, 0]), unit([1, 0.5, 0]), unit([-1, 0, 0])])
    idx = best_matches(q, embs, threshold=0.8)
    assert list(idx) == [1, 2]


def test_best_matches_empty():
    assert len(best_matches(unit([1, 0]), np.zeros((0, 2), np.float32), 0.3)) == 0


def test_strictness_maps_to_range():
    assert strictness_to_threshold(0) == 0.30
    assert strictness_to_threshold(100) == 0.50
    assert abs(strictness_to_threshold(None) - DEFAULT_THRESHOLD) < 1e-9


@needs_real
def test_opencv_model_no_face_on_blank():
    model = OpenCVFaceModel(MODELS_DIR)
    assert model.detect(np.full((480, 640, 3), 255, np.uint8)) == []


@needs_real
def test_opencv_model_same_person_matches_other_does_not():
    model = OpenCVFaceModel(MODELS_DIR)
    people = sorted(p for p in TEST_FACES.iterdir() if p.is_dir())
    a, b = people[0], people[1]

    def emb(path):
        faces = model.detect(cv2.imread(str(path)))
        assert faces, f"no face in {path}"
        return max(faces, key=lambda f: f.box[2] * f.box[3]).embedding

    a1, a2 = emb(a / "1.jpg"), emb(a / "2.jpg")
    b1 = emb(b / "1.jpg")
    assert float(a1 @ a2) >= DEFAULT_THRESHOLD
    assert float(a1 @ b1) < DEFAULT_THRESHOLD
    assert abs(np.linalg.norm(a1) - 1) < 1e-4
