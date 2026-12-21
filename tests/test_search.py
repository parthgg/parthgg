from datetime import date

import numpy as np
import pytest

from facesearch import db
from facesearch.config import Settings
from facesearch.retention import purge_expired
from facesearch.search import delete_guest_search, get_guest_search, save_guest_search, search_event
from tests.conftest import unit

A, B = unit([1, 0, 0]), unit([0, 1, 0])


@pytest.fixture
def conn(tmp_path):
    c = db.connect(tmp_path / "x.db")
    db.init(c)
    return c


def event(conn, slug, d="2026-12-01", retention=90):
    return conn.execute("INSERT INTO events(slug,name,event_date,drive_folder_id,retention_days) VALUES(?,?,?,?,?)",
                        (slug, slug, d, "f", retention)).lastrowid


def add(conn, eid, name, kind="photo", status="ok", faces=()):
    mid = conn.execute("INSERT INTO media(event_id,source_id,name,kind,status) VALUES(?,?,?,?,?)",
                       (eid, name, name, kind, status)).lastrowid
    for emb, ts, te in faces:
        conn.execute("INSERT INTO faces(media_id,embedding,x,y,w,h,score,t_start,t_end) VALUES(?,?,0,0,1,1,.9,?,?)",
                     (mid, emb.tobytes(), ts, te))
    return mid


def test_search_scoped_to_event(conn):
    e1, e2 = event(conn, "a"), event(conn, "b")
    p1 = add(conn, e1, "1.jpg", faces=[(A, None, None)])
    add(conn, e1, "2.jpg", faces=[(B, None, None)])
    add(conn, e2, "3.jpg", faces=[(A, None, None)])
    add(conn, e1, "4.jpg", status="error", faces=[(A, None, None)])
    res = search_event(conn, e1, A, 0.36)
    assert [m["id"] for m in res["photos"]] == [p1]
    assert res["videos"] == []


def test_search_dedupes_photo_with_two_matching_faces(conn):
    e = event(conn, "a")
    add(conn, e, "mirror.jpg", faces=[(A, None, None), (A, None, None)])
    assert len(search_event(conn, e, A, 0.36)["photos"]) == 1


def test_search_groups_video_times(conn):
    e = event(conn, "a")
    v = add(conn, e, "run.mp4", kind="video", faces=[(A, 30.0, 34.0), (B, 1.0, 2.0), (A, 5.0, 9.0)])
    res = search_event(conn, e, A, 0.36)
    assert res["photos"] == []
    assert res["videos"][0]["media"]["id"] == v
    assert res["videos"][0]["times"] == [5.0, 30.0]


def test_guest_search_roundtrip(conn):
    e = event(conn, "a")
    g = conn.execute("INSERT INTO guests(google_sub,email,name) VALUES('s','e','n')").lastrowid
    assert get_guest_search(conn, g, e) is None
    save_guest_search(conn, g, e, A)
    assert np.allclose(get_guest_search(conn, g, e), A)
    delete_guest_search(conn, g, e)
    assert get_guest_search(conn, g, e) is None


def test_purge_expired_only_old_events(conn, tmp_path):
    old, new, keep = event(conn, "old", "2026-01-01"), event(conn, "new", "2026-12-01"), event(conn, "keep", "2020-01-01", None)
    for e in (old, new, keep):
        add(conn, e, f"{e}.jpg", faces=[(A, None, None)])
    g = conn.execute("INSERT INTO guests(google_sub) VALUES('s')").lastrowid
    save_guest_search(conn, g, old, A)
    n = purge_expired(conn, Settings(data_dir=tmp_path, secret_key="k"), today=date(2026, 12, 21))
    assert n == 1
    counts = dict(conn.execute("SELECT m.event_id, COUNT(f.id) FROM media m LEFT JOIN faces f ON f.media_id=m.id GROUP BY m.event_id").fetchall())
    assert counts == {old: 0, new: 1, keep: 1}
    assert get_guest_search(conn, g, old) is None
