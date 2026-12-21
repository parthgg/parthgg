from facesearch import db


def _event(conn, slug="run"):
    cur = conn.execute(
        "INSERT INTO events(slug, name, event_date, drive_folder_id) VALUES (?,?,?,?)",
        (slug, "Run", "2026-12-01", "folder"),
    )
    return cur.lastrowid


def test_init_creates_tables(tmp_path):
    conn = db.connect(tmp_path / "a.db")
    db.init(conn)
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    assert {"events", "media", "faces", "guests", "guest_searches", "scan_jobs"} <= names


def test_event_defaults(tmp_path):
    conn = db.connect(tmp_path / "a.db")
    db.init(conn)
    ev = conn.execute("SELECT * FROM events WHERE id=?", (_event(conn),)).fetchone()
    assert ev["browse_all"] == 1 and ev["offer_originals"] == 0
    assert ev["retention_days"] == 90 and ev["published"] == 0


def test_event_delete_cascades(tmp_path):
    conn = db.connect(tmp_path / "a.db")
    db.init(conn)
    eid = _event(conn)
    mid = conn.execute(
        "INSERT INTO media(event_id, source_id, name, kind, modified_time) VALUES (?,?,?,?,?)",
        (eid, "f1", "a.jpg", "photo", "t"),
    ).lastrowid
    conn.execute("INSERT INTO faces(media_id, embedding, x, y, w, h, score) VALUES (?,?,0,0,1,1,0.9)", (mid, b"x"))
    conn.execute("DELETE FROM events WHERE id=?", (eid,))
    assert conn.execute("SELECT COUNT(*) FROM faces").fetchone()[0] == 0
