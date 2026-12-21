import subprocess
import threading
import time

import cv2
import pytest

from facesearch import db
from facesearch.config import Settings
from facesearch.indexer import scan_event
from facesearch.jobs import JobQueue
from facesearch.sources import LocalFolderSource
from tests.conftest import solid

RED, GREEN, BLUE, WHITE = (0, 0, 255), (0, 255, 0), (255, 0, 0), (255, 255, 255)


@pytest.fixture
def env(tmp_path):
    settings = Settings(data_dir=tmp_path / "data", secret_key="k")
    conn = db.connect(settings.db_path)
    db.init(conn)
    eid = conn.execute("INSERT INTO events(slug,name,event_date,drive_folder_id) VALUES('e','E','2026-12-01','x')").lastrowid
    folder = tmp_path / "drive"
    folder.mkdir()
    return settings, conn, eid, folder


def faces_for(conn, name):
    return conn.execute(
        "SELECT COUNT(*) FROM faces f JOIN media m ON m.id=f.media_id WHERE m.name=?", (name,)
    ).fetchone()[0]


def test_scan_indexes_photos_and_faces(env, fake_model):
    settings, conn, eid, folder = env
    cv2.imwrite(str(folder / "alice.png"), solid(RED, WHITE))
    cv2.imwrite(str(folder / "pair.png"), solid(RED, GREEN))
    cv2.imwrite(str(folder / "empty.png"), solid(WHITE))
    (folder / "notes.txt").write_text("hi")
    res = scan_event(conn, settings, eid, LocalFolderSource(folder), fake_model)
    assert res["total"] == 3 and res["done"] == 3 and res["errors"] == 0
    assert faces_for(conn, "alice.png") == 1
    assert faces_for(conn, "pair.png") == 2
    assert faces_for(conn, "empty.png") == 0
    m = conn.execute("SELECT * FROM media WHERE name='pair.png'").fetchone()
    assert m["status"] == "ok" and (m["width"], m["height"]) == (160, 120)
    assert (settings.media_dir / str(eid) / f"{m['id']}_thumb.jpg").exists()


def test_rescan_removes_deleted_and_reindexes_changed(env, fake_model):
    settings, conn, eid, folder = env
    cv2.imwrite(str(folder / "a.png"), solid(RED, WHITE))
    cv2.imwrite(str(folder / "b.png"), solid(GREEN, WHITE))
    src = LocalFolderSource(folder)
    scan_event(conn, settings, eid, src, fake_model)
    old_a = conn.execute("SELECT id FROM media WHERE name='a.png'").fetchone()["id"]
    (folder / "a.png").unlink()
    time.sleep(0.01)
    cv2.imwrite(str(folder / "b.png"), solid(BLUE, GREEN))
    import os
    os.utime(folder / "b.png", (time.time() + 5, time.time() + 5))
    res = scan_event(conn, settings, eid, src, fake_model)
    assert res["removed"] == 1 and res["done"] == 1
    assert conn.execute("SELECT COUNT(*) FROM media").fetchone()[0] == 1
    assert faces_for(conn, "b.png") == 2
    assert not (settings.media_dir / str(eid) / f"{old_a}_thumb.jpg").exists()


def test_rescan_skips_unchanged(env, fake_model):
    settings, conn, eid, folder = env
    cv2.imwrite(str(folder / "a.png"), solid(RED, WHITE))
    src = LocalFolderSource(folder)
    scan_event(conn, settings, eid, src, fake_model)
    res = scan_event(conn, settings, eid, src, fake_model)
    assert res["done"] == 0 and res["skipped"] == 1 and faces_for(conn, "a.png") == 1


def test_scan_continues_after_corrupt_file(env, fake_model):
    settings, conn, eid, folder = env
    (folder / "broken.jpg").write_bytes(b"garbage")
    cv2.imwrite(str(folder / "ok.png"), solid(RED, WHITE))
    res = scan_event(conn, settings, eid, LocalFolderSource(folder), fake_model)
    assert res["errors"] == 1 and res["done"] == 1
    bad = conn.execute("SELECT * FROM media WHERE name='broken.jpg'").fetchone()
    assert bad["status"] == "error" and "decode" in bad["error"]
    assert faces_for(conn, "ok.png") == 1


def test_scan_indexes_video_appearances(env, fake_model):
    settings, conn, eid, folder = env
    # 2s white, 3s red ("Alice"), 2s white
    subprocess.run([
        "ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=white:s=160x120:r=10:d=2",
        "-f", "lavfi", "-i", "color=c=red:s=160x120:r=10:d=3",
        "-f", "lavfi", "-i", "color=c=white:s=160x120:r=10:d=2",
        "-filter_complex", "[0][1][2]concat=n=3:v=1", "-pix_fmt", "yuv444p", "-c:v", "libx264", "-qp", "0",
        str(folder / "run.mov")], check=True)
    progress = []
    res = scan_event(conn, settings, eid, LocalFolderSource(folder), fake_model, progress=progress.append)
    assert res["errors"] == 0, conn.execute("SELECT error FROM media").fetchall()[0][0]
    rows = conn.execute("SELECT t_start, t_end FROM faces").fetchall()
    assert len(rows) == 1
    assert 1.5 <= rows[0]["t_start"] <= 3 and 3.5 <= rows[0]["t_end"] <= 5
    m = conn.execute("SELECT * FROM media").fetchone()
    assert m["kind"] == "video" and m["duration"] > 6
    assert (settings.media_dir / str(eid) / f"{m['id']}.mp4").exists()
    assert (settings.media_dir / str(eid) / f"{m['id']}_poster.jpg").exists()
    assert progress and progress[-1]["done"] == 1


def test_job_queue_runs_and_refuses_duplicates():
    started, release, ran = threading.Event(), threading.Event(), []

    def run(eid):
        started.set()
        release.wait(5)
        ran.append(eid)

    q = JobQueue(run)
    assert q.submit(1)
    started.wait(5)
    assert q.submit(2)
    assert not q.submit(2)  # already queued
    assert q.is_busy(1) and q.is_busy(2)
    release.set()
    q.join(5)
    assert ran == [1, 2]


def test_duplicate_source_ids_do_not_abort_scan(env, fake_model):
    settings, conn, eid, folder = env
    cv2.imwrite(str(folder / "a.png"), solid(RED, WHITE))
    src = LocalFolderSource(folder)
    files = src.list_files()

    class Dup:
        def list_files(self):
            return files + files

        def download(self, fid, dest):
            src.download(fid, dest)

    res = scan_event(conn, settings, eid, Dup(), fake_model)
    assert res["done"] == 1 and res["errors"] == 0


def test_force_rescan_reprocesses_unchanged(env, fake_model):
    settings, conn, eid, folder = env
    cv2.imwrite(str(folder / "a.png"), solid(RED, WHITE))
    src = LocalFolderSource(folder)
    scan_event(conn, settings, eid, src, fake_model)
    conn.execute("DELETE FROM faces")
    res = scan_event(conn, settings, eid, src, fake_model, force=True)
    assert res["done"] == 1 and faces_for(conn, "a.png") == 1
