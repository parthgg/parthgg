import re

import cv2
import pytest
from fastapi.testclient import TestClient

from facesearch.app import create_app
from facesearch.auth import hash_password
from facesearch.config import Settings
from facesearch.sources import LocalFolderSource
from tests.conftest import FakeFaceModel, solid

RED, GREEN, BLUE, WHITE = (0, 0, 255), (0, 255, 0), (255, 0, 0), (255, 255, 255)
FOLDER = "folder_abcdefghijkl"


def csrf(html: str) -> str:
    m = re.search(r'name="csrf" value="([^"]+)"', html)
    assert m, "no csrf token in page"
    return m.group(1)


def make_app(tmp_path, **overrides):
    drive = tmp_path / "drive"
    (drive / FOLDER).mkdir(parents=True, exist_ok=True)
    settings = Settings(
        data_dir=tmp_path / "data", secret_key="test-secret", admin_email="admin@studio.test",
        admin_password_hash=hash_password("pw"), dev_guest_login=True, **overrides,
    )
    app = create_app(settings, model=FakeFaceModel(),
                     source_factory=lambda fid: LocalFolderSource(drive / fid), start_background=False)
    return app, drive / FOLDER


def login_admin(client):
    page = client.get("/admin/login").text
    r = client.post("/admin/login", data={"email": "admin@studio.test", "password": "pw", "csrf": csrf(page)})
    assert r.status_code in (200, 303)


def create_event(client, name="City Marathon", date="2026-12-01"):
    page = client.get("/admin").text
    r = client.post("/admin/events", data={"name": name, "event_date": date,
                                           "folder": f"https://drive.google.com/drive/folders/{FOLDER}",
                                           "csrf": csrf(page)}, follow_redirects=False)
    assert r.status_code == 303, r.text
    return int(r.headers["location"].rstrip("/").split("/")[-1])


def fill_drive(folder):
    cv2.imwrite(str(folder / "alice.png"), solid(RED, WHITE))
    cv2.imwrite(str(folder / "bob.png"), solid(GREEN, WHITE))
    cv2.imwrite(str(folder / "both.png"), solid(RED, GREEN))
    cv2.imwrite(str(folder / "nobody.png"), solid(WHITE))


def scan_now(client, app, eid):
    page = client.get(f"/admin/events/{eid}").text
    r = client.post(f"/admin/events/{eid}/scan", data={"csrf": csrf(page)}, follow_redirects=False)
    assert r.status_code == 303
    app.state.jobs.join(20)
