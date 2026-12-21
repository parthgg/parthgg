from fastapi.testclient import TestClient

from facesearch.auth import hash_password, verify_password
from tests.webutil import create_event, csrf, fill_drive, login_admin, make_app, scan_now


def test_password_hashing():
    h = hash_password("secret")
    assert verify_password("secret", h) and not verify_password("nope", h)
    assert not verify_password("secret", "")


def test_admin_requires_login(tmp_path):
    app, _ = make_app(tmp_path)
    c = TestClient(app)
    r = c.get("/admin", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"].endswith("/admin/login")


def test_wrong_password_rejected(tmp_path):
    app, _ = make_app(tmp_path)
    c = TestClient(app)
    page = c.get("/admin/login").text
    r = c.post("/admin/login", data={"email": "admin@studio.test", "password": "bad", "csrf": csrf(page)})
    assert "Wrong email or password" in r.text
    assert c.get("/admin", follow_redirects=False).status_code == 303


def test_create_event_and_scan_flow(tmp_path):
    app, folder = make_app(tmp_path)
    fill_drive(folder)
    c = TestClient(app)
    login_admin(c)
    eid = create_event(c)
    page = c.get(f"/admin/events/{eid}").text
    assert "City Marathon" in page and "4 photos" in page
    scan_now(c, app, eid)
    st = c.get(f"/admin/events/{eid}/status").json()
    assert st["status"] == "done" and st["done"] == 4 and st["faces"] == 4
    assert c.get(f"/admin/events/{eid}/qr.png").headers["content-type"] == "image/png"


def test_create_event_with_bad_folder_shows_error(tmp_path):
    app, _ = make_app(tmp_path)
    c = TestClient(app)
    login_admin(c)
    page = c.get("/admin").text
    r = c.post("/admin/events", data={"name": "X", "event_date": "2026-12-01", "folder": "not a link",
                                      "csrf": csrf(page)})
    assert "look like a Google Drive folder link" in r.text
    r = c.post("/admin/events", data={"name": "X", "event_date": "2026-12-01", "folder": "missing_folder_123456",
                                      "csrf": csrf(page)})
    assert "open that folder" in r.text


def test_admin_post_rejects_bad_csrf(tmp_path):
    app, _ = make_app(tmp_path)
    c = TestClient(app)
    login_admin(c)
    r = c.post("/admin/events", data={"name": "X", "event_date": "2026-12-01", "folder": "x", "csrf": "forged"})
    assert r.status_code == 403


def test_settings_update_and_delete(tmp_path):
    app, folder = make_app(tmp_path)
    fill_drive(folder)
    c = TestClient(app)
    login_admin(c)
    eid = create_event(c)
    scan_now(c, app, eid)
    tok = csrf(c.get(f"/admin/events/{eid}").text)
    r = c.post(f"/admin/events/{eid}/settings", data={
        "csrf": tok, "name": "Renamed", "event_date": "2026-12-02", "published": "on",
        "offer_originals": "on", "strictness": "80", "retention_days": ""}, follow_redirects=False)
    assert r.status_code == 303
    ev = app.state.db().execute("SELECT * FROM events WHERE id=?", (eid,)).fetchone()
    assert ev["name"] == "Renamed" and ev["published"] == 1 and ev["browse_all"] == 0
    assert ev["offer_originals"] == 1 and abs(ev["threshold"] - 0.46) < 1e-9 and ev["retention_days"] is None
    c.post(f"/admin/events/{eid}/delete-faces", data={"csrf": tok})
    assert app.state.db().execute("SELECT COUNT(*) FROM faces").fetchone()[0] == 0
    c.post(f"/admin/events/{eid}/delete", data={"csrf": tok})
    assert app.state.db().execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0
    assert not (app.state.settings.media_dir / str(eid)).exists()


def test_password_hash_has_no_dollar_signs():
    # docker compose interpolates "$" in .env files, which would corrupt the hash
    assert "$" not in hash_password("x")


def test_local_source_root_setting_reads_local_folders(tmp_path):
    from facesearch.app import create_app
    from facesearch.config import Settings
    from facesearch.sources import LocalFolderSource
    from tests.conftest import FakeFaceModel

    (tmp_path / "events" / "my_event_folder01").mkdir(parents=True)
    s = Settings(data_dir=tmp_path / "d", secret_key="k", local_source_root=tmp_path / "events")
    app = create_app(s, model=FakeFaceModel(), start_background=False)
    src = app.state.source_factory("my_event_folder01")
    assert isinstance(src, LocalFolderSource) and src.list_files() == []


def test_rescan_after_delete_face_data_restores_faces(tmp_path):
    app, folder = make_app(tmp_path)
    fill_drive(folder)
    c = TestClient(app)
    login_admin(c)
    eid = create_event(c)
    scan_now(c, app, eid)
    tok = csrf(c.get(f"/admin/events/{eid}").text)
    c.post(f"/admin/events/{eid}/delete-faces", data={"csrf": tok})
    scan_now(c, app, eid)
    assert app.state.db().execute("SELECT COUNT(*) FROM faces").fetchone()[0] == 4


def test_delete_face_data_refused_while_scanning(tmp_path):
    app, folder = make_app(tmp_path)
    c = TestClient(app)
    login_admin(c)
    eid = create_event(c)
    tok = csrf(c.get(f"/admin/events/{eid}").text)
    app.state.jobs.is_busy = lambda e: True
    assert c.post(f"/admin/events/{eid}/delete-faces", data={"csrf": tok}).status_code == 409


def test_stale_tmp_files_cleaned_on_startup(tmp_path):
    from facesearch.app import create_app
    from facesearch.config import Settings
    from tests.conftest import FakeFaceModel

    s = Settings(data_dir=tmp_path / "d", secret_key="k")
    (s.data_dir / "tmp" / "old").mkdir(parents=True)
    (s.data_dir / "tmp" / "x.zip").write_bytes(b"z")
    create_app(s, model=FakeFaceModel(), start_background=False)
    assert list((s.data_dir / "tmp").iterdir()) == []
