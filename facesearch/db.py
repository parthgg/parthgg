"""SQLite storage."""
from __future__ import annotations

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY,
  slug TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  event_date TEXT,
  drive_folder_id TEXT NOT NULL,
  cover_media_id INTEGER,
  published INTEGER NOT NULL DEFAULT 0,
  threshold REAL,
  browse_all INTEGER NOT NULL DEFAULT 1,
  offer_originals INTEGER NOT NULL DEFAULT 0,
  retention_days INTEGER DEFAULT 90,
  faces_purged INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS media (
  id INTEGER PRIMARY KEY,
  event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  source_id TEXT NOT NULL,
  name TEXT NOT NULL,
  kind TEXT NOT NULL,
  modified_time TEXT,
  width INTEGER, height INTEGER, duration REAL,
  status TEXT NOT NULL DEFAULT 'pending',
  error TEXT,
  UNIQUE(event_id, source_id)
);
CREATE INDEX IF NOT EXISTS media_event ON media(event_id);
CREATE TABLE IF NOT EXISTS faces (
  id INTEGER PRIMARY KEY,
  media_id INTEGER NOT NULL REFERENCES media(id) ON DELETE CASCADE,
  embedding BLOB NOT NULL,
  x INTEGER, y INTEGER, w INTEGER, h INTEGER,
  score REAL,
  t_start REAL, t_end REAL
);
CREATE INDEX IF NOT EXISTS faces_media ON faces(media_id);
CREATE TABLE IF NOT EXISTS guests (
  id INTEGER PRIMARY KEY,
  google_sub TEXT UNIQUE NOT NULL,
  email TEXT, name TEXT
);
CREATE TABLE IF NOT EXISTS guest_searches (
  guest_id INTEGER NOT NULL REFERENCES guests(id) ON DELETE CASCADE,
  event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  embedding BLOB,
  consent_at TEXT,
  created_at TEXT NOT NULL DEFAULT (datetime('now')),
  PRIMARY KEY (guest_id, event_id)
);
CREATE TABLE IF NOT EXISTS scan_jobs (
  id INTEGER PRIMARY KEY,
  event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
  status TEXT NOT NULL DEFAULT 'queued',
  total INTEGER DEFAULT 0, done INTEGER DEFAULT 0,
  faces INTEGER DEFAULT 0, errors INTEGER DEFAULT 0,
  log TEXT DEFAULT '',
  started_at TEXT, finished_at TEXT
);
"""


def connect(path: Path) -> sqlite3.Connection:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, check_same_thread=False, isolation_level=None, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
