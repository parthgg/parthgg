import io
import zipfile

import cv2
import pytest
from fastapi.testclient import TestClient

from tests.conftest import solid
from tests.webutil import (GREEN, RED, WHITE, create_event, csrf, fill_drive, login_admin, make_app, scan_now)


def png(img):
    return cv2.imencode(".png", img)[1].tobytes()


@pytest.fixture
def site(tmp_path):
    app, folder = make_app(tmp_path)
    fill_drive(folder)
    admin = TestClient(app)
    login_admin(admin)
    eid = create_event(admin)
    scan_now(admin, app, eid)
    slug = app.state.db().execute("SELECT slug FROM events WHERE id=?", (eid,)).fetchone()["slug"]

    def set_(**kw):
        tok = csrf(admin.get(f"/admin/events/{eid}").text)
        data = {"csrf": tok, "name": "City Marathon", "event_date": "2026-12-01", "published": "on",
                "browse_all": "on", "retention_days": "90"}
        for k, v in kw.items():
            if v is None:
                data.pop(k, None)
            else:
                data[k] = v
        admin.post(f"/admin/events/{eid}/settings", data=data)

    set_()
    return app, slug, eid, set_


def guest(app, name="Alice"):
    c = TestClient(app)
    page = c.get("/login?next=/").text
    c.post("/dev-login", data={"csrf": csrf(page), "name": name, "email": f"{name.lower()}@x.test"})
    return c


def consent(c, slug):
    page = c.get(f"/e/{slug}/consent").text
    r = c.post(f"/e/{slug}/consent", data={"csrf": csrf(page), "agree": "on"}, follow_redirects=False)
    assert r.status_code == 303


def search(c, slug, img, source="camera"):
    page = c.get(f"/e/{slug}/scan").text
    return c.post(f"/e/{slug}/search", data={"csrf": csrf(page), "source": source},
                  files={"selfie": ("s.png", png(img), "image/png")})


def test_event_page_public_but_scan_needs_login(site):
    app, slug, *_ = site
    c = TestClient(app)
    assert "City Marathon" in c.get(f"/e/{slug}").text
    r = c.get(f"/e/{slug}/scan", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"].startswith("/login?next=")


def test_login_next_must_be_local(site):
    app, *_ = site
    c = TestClient(app)
    page = c.get("/login?next=https://evil.test").text
    r = c.post("/dev-login", data={"csrf": csrf(page), "name": "A", "email": "a@x.test", "next": "//evil.test"},
               follow_redirects=False)
    assert r.headers["location"] == "/"


def test_search_requires_consent(site):
    app, slug, *_ = site
    c = guest(app)
    r = c.get(f"/e/{slug}/scan", follow_redirects=False)
    assert r.status_code == 303 and r.headers["location"] == f"/e/{slug}/consent"
    page = c.get(f"/e/{slug}/consent").text
    r = c.post(f"/e/{slug}/search", data={"csrf": csrf(page), "source": "camera"},
               files={"selfie": ("s.png", png(solid(RED, WHITE)), "image/png")})
    assert r.status_code == 403


def test_search_returns_matches(site):
    app, slug, *_ = site
    c = guest(app)
    consent(c, slug)
    r = search(c, slug, solid(RED, WHITE))
    assert r.json() == {"redirect": f"/e/{slug}/me"}
    page = c.get(f"/e/{slug}/me").text
    assert "2 photos" in page
    names = {r["name"] for r in app.state.db().execute("SELECT name FROM media")}
    assert names >= {"alice.png", "both.png"}


def test_no_face_selfie_message(site):
    app, slug, *_ = site
    c = guest(app)
    consent(c, slug)
    r = search(c, slug, solid(WHITE))
    assert r.status_code == 422 and "couldn't find a face" in r.json()["error"]


def test_undecodable_selfie_message(site):
    app, slug, *_ = site
    c = guest(app)
    consent(c, slug)
    page = c.get(f"/e/{slug}/scan").text
    r = c.post(f"/e/{slug}/search", data={"csrf": csrf(page), "source": "camera"},
               files={"selfie": ("s.png", b"junk", "image/png")})
    assert r.status_code == 422


def test_returning_guest_sees_results_without_rescan(site):
    app, slug, *_ = site
    c = guest(app)
    consent(c, slug)
    search(c, slug, solid(RED, WHITE))
    r = c.get(f"/e/{slug}/find", follow_redirects=False)
    assert r.headers["location"] == f"/e/{slug}/me"


def _media_id(app, name):
    return app.state.db().execute("SELECT id FROM media WHERE name=?", (name,)).fetchone()["id"]


def test_media_from_other_event_404(site, tmp_path):
    app, slug, eid, _ = site
    conn = app.state.db()
    other = conn.execute("INSERT INTO events(slug,name,drive_folder_id,published) VALUES('other','O','f',1)").lastrowid
    foreign = conn.execute("INSERT INTO media(event_id,source_id,name,kind,status) VALUES(?,?,?,?,'ok')",
                           (other, "z", "z.png", "photo")).lastrowid
    c = guest(app)
    assert c.get(f"/e/{slug}/m/{foreign}/thumb").status_code == 404
    assert c.get(f"/e/{slug}/m/{_media_id(app, 'alice.png')}/thumb").status_code == 200


def test_unpublished_event_404(site):
    app, slug, eid, set_ = site
    set_(published=None)
    c = guest(app)
    assert c.get(f"/e/{slug}").status_code == 404
    assert c.get(f"/e/{slug}/m/{_media_id(app, 'alice.png')}/thumb").status_code == 404


def test_browse_disabled_refused_and_upload_refused(site):
    app, slug, eid, set_ = site
    set_(browse_all=None)
    c = guest(app)
    assert c.get(f"/e/{slug}/browse").status_code == 403
    consent(c, slug)
    assert search(c, slug, solid(RED, WHITE), source="upload").status_code == 403
    # only own matches are viewable
    assert c.get(f"/e/{slug}/m/{_media_id(app, 'bob.png')}/thumb").status_code == 404
    assert search(c, slug, solid(RED, WHITE)).status_code == 200
    assert c.get(f"/e/{slug}/m/{_media_id(app, 'alice.png')}/thumb").status_code == 200
    assert c.get(f"/e/{slug}/m/{_media_id(app, 'bob.png')}/thumb").status_code == 404


def test_browse_lists_all(site):
    app, slug, *_ = site
    c = guest(app)
    page = c.get(f"/e/{slug}/browse").text
    assert page.count("/thumb") == 4


def test_forget_deletes_embedding(site):
    app, slug, *_ = site
    c = guest(app)
    consent(c, slug)
    search(c, slug, solid(RED, WHITE))
    page = c.get(f"/e/{slug}/me").text
    c.post(f"/e/{slug}/forget", data={"csrf": csrf(page)})
    assert app.state.db().execute("SELECT embedding FROM guest_searches").fetchone()["embedding"] is None
    assert c.get(f"/e/{slug}/me", follow_redirects=False).status_code == 303


def test_zip_contains_matches(site):
    app, slug, *_ = site
    c = guest(app)
    consent(c, slug)
    search(c, slug, solid(GREEN, WHITE))
    r = c.get(f"/e/{slug}/me/download.zip")
    names = sorted(zipfile.ZipFile(io.BytesIO(r.content)).namelist())
    assert names == ["bob.jpg", "both.jpg"]


def test_originals_only_when_enabled(site):
    app, slug, eid, set_ = site
    c = guest(app)
    mid = _media_id(app, "alice.png")
    assert c.get(f"/e/{slug}/m/{mid}/original").status_code == 404
    set_(offer_originals="on")
    r = c.get(f"/e/{slug}/m/{mid}/original")
    assert r.status_code == 200 and r.content[:4] == b"\x89PNG"
    assert "attachment" in r.headers["content-disposition"]


def test_rate_limit(site):
    app, slug, *_ = site
    c = guest(app)
    consent(c, slug)
    codes = [search(c, slug, solid(WHITE)).status_code for _ in range(12)]
    assert codes[-1] == 429


def test_expired_face_data_message(site):
    app, slug, eid, _ = site
    app.state.db().execute("UPDATE events SET faces_purged=1 WHERE id=?", (eid,))
    c = guest(app)
    assert "no longer available" in c.get(f"/e/{slug}").text


def test_private_event_has_no_public_cover(site):
    app, slug, eid, set_ = site
    set_(browse_all=None)
    page = TestClient(app).get(f"/e/{slug}").text
    assert "/m/" not in page


def test_cover_full_size_not_served_to_unmatched_guest_on_private_event(site):
    app, slug, eid, set_ = site
    set_(browse_all=None)
    c = guest(app, "Bob")
    cover = _media_id(app, "alice.png")  # alphabetically first photo
    for variant in ("thumb", "web", "full"):
        assert c.get(f"/e/{slug}/m/{cover}/{variant}").status_code == 404


def test_public_event_cover_served_without_login(site):
    app, slug, *_ = site
    page = TestClient(app).get(f"/e/{slug}").text
    assert f"/m/{_media_id(app, 'alice.png')}/web" in page
    assert TestClient(app).get(f"/e/{slug}/m/{_media_id(app, 'alice.png')}/web").status_code == 200
    assert TestClient(app).get(f"/e/{slug}/m/{_media_id(app, 'alice.png')}/full").status_code == 404


def test_selfie_search_does_not_run_on_event_loop(site):
    import inspect

    from facesearch.routes_guest import router

    route = next(r for r in router.routes if getattr(r, "path", "") == "/e/{slug}/search")
    assert not inspect.iscoroutinefunction(route.endpoint)


def test_selfie_uploads_stay_in_memory():
    from starlette.formparsers import MultiPartParser

    from facesearch.routes_guest import MAX_SELFIE_BYTES
    __import__("facesearch.app")  # importing the app configures the parser

    assert MultiPartParser.spool_max_size >= MAX_SELFIE_BYTES


def test_zip_download_streams_without_temp_file(site):
    app, slug, *_ = site
    c = guest(app)
    consent(c, slug)
    search(c, slug, solid(RED, WHITE))
    r = c.get(f"/e/{slug}/me/download.zip")
    assert r.status_code == 200 and "content-length" not in r.headers
    assert sorted(zipfile.ZipFile(io.BytesIO(r.content)).namelist()) == ["alice.jpg", "both.jpg"]
    tmp = app.state.settings.data_dir / "tmp"
    assert not tmp.exists() or not any(tmp.glob("*.zip"))
