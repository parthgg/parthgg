"""Scan an event's source folder: index faces, make web copies, diff on re-scan."""
from __future__ import annotations

import logging
import shutil
import sqlite3
import tempfile
from pathlib import Path
from typing import Callable

import numpy as np

from . import media as M
from .config import Settings
from .faces import Face, FaceModel
from .sources import MediaSource, SourceFile

log = logging.getLogger(__name__)


def event_media_dir(settings: Settings, event_id: int) -> Path:
    return settings.media_dir / str(event_id)


def remove_derivatives(settings: Settings, event_id: int, media_id: int) -> None:
    d = event_media_dir(settings, event_id)
    for suffix in ("_thumb.jpg", "_web.jpg", "_full.jpg", "_poster.jpg", ".mp4"):
        (d / f"{media_id}{suffix}").unlink(missing_ok=True)


def _store_faces(conn: sqlite3.Connection, media_id: int, faces: list[tuple[float | None, float | None, Face]]) -> int:
    conn.executemany(
        "INSERT INTO faces(media_id, embedding, x, y, w, h, score, t_start, t_end) VALUES (?,?,?,?,?,?,?,?,?)",
        [(media_id, f.embedding.astype(np.float32).tobytes(), *f.box, f.score, ts, te) for ts, te, f in faces],
    )
    return len(faces)


def _process_photo(path: Path, out: Path, media_id: int, model: FaceModel) -> tuple[dict, list]:
    bgr = M.load_image(path)
    w, h = M.make_photo_derivatives(bgr, out, media_id)
    return {"width": w, "height": h}, [(None, None, f) for f in model.detect(bgr)]


def _process_video(path: Path, out: Path, media_id: int, model: FaceModel) -> tuple[dict, list]:
    w, h, duration = M.probe_video(path)
    M.transcode_video(path, out / f"{media_id}.mp4")
    M.video_poster(out / f"{media_id}.mp4", out / f"{media_id}_poster.jpg")
    hits = [(t, f) for t, frame in M.sample_video_frames(path, fps=1.0) for f in model.detect(frame)]
    apps = M.collapse_appearances(hits)
    return {"width": w, "height": h, "duration": duration}, apps


def scan_event(
    conn: sqlite3.Connection,
    settings: Settings,
    event_id: int,
    source: MediaSource,
    model: FaceModel,
    progress: Callable[[dict], None] | None = None,
    force: bool = False,
) -> dict:
    """Index new/changed files; `force` re-processes everything (e.g. after face data was deleted)."""
    unique: dict[str, SourceFile] = {}
    for f in source.list_files():
        if M.classify(f.name, f.mime):
            unique.setdefault(f.id, f)  # a Drive file can be listed under two folders
    files = list(unique.values())
    existing = {r["source_id"]: r for r in conn.execute("SELECT * FROM media WHERE event_id=?", (event_id,))}
    current = {f.id for f in files}
    stats = {"total": len(files), "done": 0, "skipped": 0, "errors": 0, "faces": 0, "removed": 0}

    for sid, row in existing.items():
        if sid not in current:
            remove_derivatives(settings, event_id, row["id"])
            conn.execute("DELETE FROM media WHERE id=?", (row["id"],))
            stats["removed"] += 1

    todo = []
    for f in files:
        row = existing.get(f.id)
        if not force and row and row["modified_time"] == f.modified_time and row["status"] == "ok":
            stats["skipped"] += 1
        else:
            todo.append((f, row))

    out = event_media_dir(settings, event_id)
    out.mkdir(parents=True, exist_ok=True)
    tmp_root = settings.data_dir / "tmp"
    tmp_root.mkdir(parents=True, exist_ok=True)

    for f, row in todo:
        kind = M.classify(f.name, f.mime)
        if row:
            media_id = row["id"]
            remove_derivatives(settings, event_id, media_id)
            conn.execute("DELETE FROM faces WHERE media_id=?", (media_id,))
            conn.execute("UPDATE media SET name=?, kind=?, modified_time=?, status='pending', error=NULL WHERE id=?",
                         (f.name, kind, f.modified_time, media_id))
        else:
            media_id = conn.execute(
                "INSERT INTO media(event_id, source_id, name, kind, modified_time) VALUES (?,?,?,?,?)",
                (event_id, f.id, f.name, kind, f.modified_time),
            ).lastrowid
        tmpdir = Path(tempfile.mkdtemp(dir=tmp_root))
        try:
            local = tmpdir / ("src" + Path(f.name).suffix.lower())
            source.download(f.id, local)
            proc = _process_photo if kind == "photo" else _process_video
            meta, faces = proc(local, out, media_id, model)
            conn.execute("BEGIN")
            n = _store_faces(conn, media_id, faces)
            conn.execute(
                "UPDATE media SET status='ok', width=?, height=?, duration=? WHERE id=?",
                (meta.get("width"), meta.get("height"), meta.get("duration"), media_id),
            )
            conn.execute("COMMIT")
            stats["faces"] += n
            stats["done"] += 1
        except Exception as exc:  # noqa: BLE001 - one bad file must not stop the scan
            if conn.in_transaction:
                conn.execute("ROLLBACK")
            log.warning("scan: %s failed: %s", f.name, exc)
            remove_derivatives(settings, event_id, media_id)
            conn.execute("UPDATE media SET status='error', error=? WHERE id=?", (str(exc)[:500], media_id))
            stats["errors"] += 1
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
        if progress:
            progress(dict(stats))
    if progress:
        progress(dict(stats))
    return stats
