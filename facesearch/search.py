"""Matching a guest's face against one event."""
from __future__ import annotations

import sqlite3

import numpy as np

from .faces import best_matches


def _load_faces(conn: sqlite3.Connection, event_id: int):
    rows = conn.execute(
        "SELECT f.media_id, f.embedding, f.t_start FROM faces f JOIN media m ON m.id=f.media_id "
        "WHERE m.event_id=? AND m.status='ok'",
        (event_id,),
    ).fetchall()
    if not rows:
        return rows, np.zeros((0, 1), np.float32)
    return rows, np.stack([np.frombuffer(r["embedding"], np.float32) for r in rows])


def search_event(conn: sqlite3.Connection, event_id: int, embedding: np.ndarray, threshold: float) -> dict:
    rows, embs = _load_faces(conn, event_id)
    if len(rows) == 0 or embs.shape[1] != embedding.shape[0]:
        return {"photos": [], "videos": []}
    order: list[int] = []
    times: dict[int, set[float]] = {}
    for i in best_matches(embedding, embs, threshold):
        r = rows[int(i)]
        mid = r["media_id"]
        if mid not in times:
            order.append(mid)
            times[mid] = set()
        if r["t_start"] is not None:
            times[mid].add(float(r["t_start"]))
    if not order:
        return {"photos": [], "videos": []}
    q = ",".join("?" * len(order))
    media = {m["id"]: m for m in conn.execute(f"SELECT * FROM media WHERE id IN ({q})", order)}
    photos, videos = [], []
    for mid in order:  # best match first
        m = media[mid]
        if m["kind"] == "video":
            videos.append({"media": m, "times": sorted(times[mid])})
        else:
            photos.append(m)
    return {"photos": photos, "videos": videos}


def save_guest_search(conn, guest_id: int, event_id: int, embedding: np.ndarray) -> None:
    conn.execute(
        "INSERT INTO guest_searches(guest_id, event_id, embedding, consent_at) VALUES (?,?,?,datetime('now')) "
        "ON CONFLICT(guest_id, event_id) DO UPDATE SET embedding=excluded.embedding, created_at=datetime('now')",
        (guest_id, event_id, embedding.astype(np.float32).tobytes()),
    )


def get_guest_search(conn, guest_id: int, event_id: int) -> np.ndarray | None:
    r = conn.execute("SELECT embedding FROM guest_searches WHERE guest_id=? AND event_id=?",
                     (guest_id, event_id)).fetchone()
    if not r or r["embedding"] is None:
        return None
    return np.frombuffer(r["embedding"], np.float32)


def delete_guest_search(conn, guest_id: int, event_id: int) -> None:
    conn.execute("UPDATE guest_searches SET embedding=NULL WHERE guest_id=? AND event_id=?", (guest_id, event_id))
