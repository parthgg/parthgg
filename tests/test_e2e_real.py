"""Full flow with the real OpenCV face model on real (LFW) faces."""
import cv2
import numpy as np
from fastapi.testclient import TestClient

from facesearch.app import create_app
from facesearch.auth import hash_password
from facesearch.config import Settings
from facesearch.faces import OpenCVFaceModel
from facesearch.sources import LocalFolderSource
from tests.conftest import MODELS_DIR, TEST_FACES, needs_real
from tests.webutil import FOLDER, csrf


@needs_real
def test_selfie_finds_own_photos_and_group_photo(tmp_path):
    people = sorted(p for p in TEST_FACES.iterdir() if p.is_dir())
    a, b = people[0], people[1]
    drive = tmp_path / "drive" / FOLDER
    drive.mkdir(parents=True)
    for i in (1, 2, 3):
        (drive / f"a{i}.jpg").write_bytes((a / f"{i}.jpg").read_bytes())
        (drive / f"b{i}.jpg").write_bytes((b / f"{i}.jpg").read_bytes())
    group = np.hstack([cv2.imread(str(a / "4.jpg")), cv2.imread(str(b / "4.jpg"))])
    cv2.imwrite(str(drive / "group.jpg"), group)

    settings = Settings(data_dir=tmp_path / "data", secret_key="s", admin_email="ad@x.test",
                        admin_password_hash=hash_password("pw"), dev_guest_login=True, models_dir=MODELS_DIR)
    app = create_app(settings, model=OpenCVFaceModel(MODELS_DIR),
                     source_factory=lambda fid: LocalFolderSource(tmp_path / "drive" / fid), start_background=False)
    admin = TestClient(app)
    admin.post("/admin/login", data={"email": "ad@x.test", "password": "pw", "csrf": csrf(admin.get("/admin/login").text)})
    r = admin.post("/admin/events", data={"name": "Real", "event_date": "2026-12-01", "folder": FOLDER,
                                          "csrf": csrf(admin.get("/admin").text)}, follow_redirects=False)
    eid = int(r.headers["location"].split("/")[-1])
    tok = csrf(admin.get(f"/admin/events/{eid}").text)
    admin.post(f"/admin/events/{eid}/settings", data={"csrf": tok, "name": "Real", "published": "on", "browse_all": "on"})
    admin.post(f"/admin/events/{eid}/scan", data={"csrf": tok})
    app.state.jobs.join(60)
    slug = app.state.db().execute("SELECT slug FROM events").fetchone()["slug"]

    g = TestClient(app)
    g.post("/dev-login", data={"csrf": csrf(g.get("/login").text), "name": "A", "email": "a@x.test"})
    g.post(f"/e/{slug}/consent", data={"csrf": csrf(g.get(f"/e/{slug}/consent").text), "agree": "on"})
    selfie = (a / "5.jpg").read_bytes()
    r = g.post(f"/e/{slug}/search", data={"csrf": csrf(g.get(f"/e/{slug}/scan").text), "source": "camera"},
               files={"selfie": ("s.jpg", selfie, "image/jpeg")})
    assert r.status_code == 200, r.text
    page = g.get(f"/e/{slug}/me").text
    ids = {m["name"]: m["id"] for m in app.state.db().execute("SELECT id, name FROM media")}
    for name in ("a1.jpg", "a2.jpg", "a3.jpg", "group.jpg"):
        assert f"/m/{ids[name]}/thumb" in page, name
    for name in ("b1.jpg", "b2.jpg", "b3.jpg"):
        assert f"/m/{ids[name]}/thumb" not in page, name
