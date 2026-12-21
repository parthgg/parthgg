"""Automatic deletion of face data after each event's retention period."""
from __future__ import annotations

import logging
from datetime import date, timedelta

from .config import Settings

log = logging.getLogger(__name__)


def purge_expired(conn, settings: Settings, today: date | None = None) -> int:
    """Delete faces and guest selfie embeddings of expired events. Returns events purged."""
    today = today or date.today()
    purged = 0
    for ev in conn.execute(
        "SELECT id, event_date, retention_days FROM events WHERE retention_days IS NOT NULL AND faces_purged=0"
    ).fetchall():
        try:
            when = date.fromisoformat(ev["event_date"])
        except (TypeError, ValueError):
            continue
        if when + timedelta(days=int(ev["retention_days"])) < today:
            conn.execute("DELETE FROM faces WHERE media_id IN (SELECT id FROM media WHERE event_id=?)", (ev["id"],))
            conn.execute("DELETE FROM guest_searches WHERE event_id=?", (ev["id"],))
            conn.execute("UPDATE events SET faces_purged=1 WHERE id=?", (ev["id"],))
            log.info("retention: purged face data of event %s", ev["id"])
            purged += 1
    return purged
