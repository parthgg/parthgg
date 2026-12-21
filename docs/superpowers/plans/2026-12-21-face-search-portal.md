# Face Search Portal Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A self-hosted web portal where a studio indexes faces in an event's Google Drive folder and guests find their own photos/videos with a selfie.

**Architecture:** One FastAPI app (`facesearch/`) with SQLite, an in-process single-worker scan queue, OpenCV YuNet+SFace face model behind a `FaceModel` protocol, and a `MediaSource` protocol with Google Drive (service account) and local-folder implementations (the latter for tests/dev). Server-rendered Jinja pages with small vanilla JS for camera and gallery.

**Tech Stack:** Python 3.11+, FastAPI, Uvicorn, Jinja2, SQLite (stdlib), numpy, opencv-python-headless, Pillow + pillow-heif + rawpy, ffmpeg (system), authlib (Google OIDC), google-api-python-client, qrcode, pytest + httpx TestClient. Docker + Caddy for deploy.

**Spec:** `docs/superpowers/specs/2026-12-21-face-search-portal-design.md`

## Global Constraints

- Face models: OpenCV YuNet `face_detection_yunet_2023mar.onnx` + SFace `face_recognition_sface_2021dec.onnx`, downloaded from huggingface.co/opencv at build time; CPU only.
- Drive access read-only (`https://www.googleapis.com/auth/drive.readonly`); guests never receive Drive links.
- Guest Google scopes: `openid email profile` only.
- Selfie images are never written to disk; only the embedding is stored, per guest + event.
- Every guest-facing query is scoped to one published event.
- Video sampling: 1 frame per second. Transcode to H.264 MP4, max 1080p. Photo previews: thumbnail 400px, web 1600px longest side; delivered photo = full-resolution JPEG.
- Default retention: face data + guest embeddings auto-deleted 90 days after event date.
- Defaults per event: browse_all on, offer_originals off.
- Config via environment / `.env`.

## Review Focus

1. Selfie with no face or several faces → clear message ("no face found" / uses the largest face), never a 500.
2. Corrupt / unsupported file in Drive folder → marked skipped with error, scan continues.
3. Guest requesting media id from another event or an unpublished event → 404.
4. Re-scan after files deleted/changed in Drive → stale media and faces removed, changed files re-indexed.
5. Browse-all off → "browse" page and selfie upload fallback both refused server-side (not just hidden).

Tests for each are included in the owning task below.

---

## File structure

```
facesearch/
  config.py      Settings dataclass loaded from env
  db.py          schema, connect(), small query helpers
  faces.py       FaceModel protocol, OpenCVFaceModel, Face dataclass, best_matches()
  media.py       load_image(), make_derivatives(), sample_video_frames(), transcode_video(), collapse_appearances()
  sources.py     MediaSource protocol, LocalFolderSource, GoogleDriveSource, parse_folder_id()
  indexer.py     scan_event()
  jobs.py        JobQueue (single worker thread)
  retention.py   purge_expired()
  search.py      search_event(), save_guest_search()
  auth.py        admin password check, guest OAuth setup, session helpers
  routes_admin.py, routes_guest.py
  app.py         create_app(settings, model=None, source_factory=None)
  templates/*.html, static/{app.css, camera.js, gallery.js}
scripts/download_models.sh
tests/ (conftest with FakeFaceModel and LocalFolderSource fixtures)
Dockerfile, docker-compose.yml, Caddyfile, .env.example, README.md
```

### Task 1: Project skeleton, config, database

**Files:** Create `pyproject.toml`, `facesearch/__init__.py`, `facesearch/config.py`, `facesearch/db.py`, `tests/test_db.py`

**Interfaces — Produces:**
- `Settings` dataclass fields: `data_dir: Path, secret_key: str, base_url: str, admin_email: str, admin_password_hash: str, google_client_id: str, google_client_secret: str, service_account_file: str, models_dir: Path, dev_guest_login: bool`; `Settings.from_env() -> Settings`.
- `db.connect(path: Path) -> sqlite3.Connection` (row_factory=Row, foreign keys on, WAL), `db.init(conn)` creating tables from spec data model: `events(id, slug UNIQUE, name, event_date, drive_folder_id, cover_media_id, published, threshold REAL, browse_all, offer_originals, retention_days, created_at)`, `media(id, event_id, source_id, name, kind, modified_time, width, height, duration, status, error, UNIQUE(event_id, source_id))`, `faces(id, media_id, embedding BLOB, x,y,w,h, score, t_start, t_end)`, `guests(id, google_sub UNIQUE, email, name)`, `guest_searches(guest_id, event_id, embedding BLOB, consent_at, created_at, PRIMARY KEY(guest_id,event_id))`, `scan_jobs(id, event_id, status, total, done, faces, errors, log, started_at, finished_at)`. All child rows `ON DELETE CASCADE`.

- [ ] Test: `test_init_creates_tables` and `test_event_delete_cascades` (insert event→media→face, delete event, faces count 0).
- [ ] Implement, run `pytest tests/test_db.py -v` → PASS, commit.

### Task 2: Face model + matching

**Files:** Create `facesearch/faces.py`, `scripts/download_models.sh`, `tests/test_faces.py`, `tests/conftest.py`

**Interfaces — Produces:**
- `@dataclass Face(box: tuple[int,int,int,int], score: float, embedding: np.ndarray)` (embedding float32, L2-normalised).
- `class FaceModel(Protocol): def detect(self, bgr: np.ndarray) -> list[Face]`.
- `OpenCVFaceModel(models_dir: Path, min_size: int = 40, score_threshold: float = 0.8)`; resizes input so longest side ≤ 1600 before detection, rescales boxes back.
- `best_matches(query: np.ndarray, embeddings: np.ndarray, threshold: float) -> np.ndarray` returns indices where cosine ≥ threshold, sorted by similarity desc.
- `DEFAULT_THRESHOLD = 0.363` (SFace's published cosine threshold); admin strictness maps to 0.30–0.50.
- conftest: `FakeFaceModel` returning embeddings from a dict keyed by image colour, for fast unit tests.

- [ ] Tests: `test_best_matches_threshold_and_order`; `test_opencv_model_detects_face` (skipped if model files absent) on a real face image fixture, plus `test_opencv_model_no_face_on_blank`.
- [ ] Implement, PASS, commit.

### Task 3: Media processing

**Files:** Create `facesearch/media.py`, `tests/test_media.py`

**Interfaces — Produces:**
- `load_image(path: Path) -> np.ndarray` (BGR; EXIF-transposed; HEIC via pillow-heif; RAW extensions `.cr2 .cr3 .nef .arw .dng .raf .orf .rw2` via rawpy); raises `UnsupportedMedia`.
- `classify(name: str, mime: str|None) -> Literal["photo","video"]|None`.
- `make_photo_derivatives(bgr, out_dir: Path, media_id: int) -> tuple[int,int]` writes `{id}_thumb.jpg` (400), `{id}_web.jpg` (1600), `{id}_full.jpg`; returns (w,h).
- `sample_video_frames(path: Path, fps: float = 1.0) -> Iterator[tuple[float, np.ndarray]]` via ffmpeg pipe; `probe_duration(path) -> float`.
- `transcode_video(src: Path, dst: Path) -> None` (libx264, ≤1080p, aac, `+faststart`); `video_poster(src, dst)`.
- `collapse_appearances(hits: list[tuple[float, Face]], same_threshold: float = 0.5, gap: float = 2.0) -> list[tuple[float, float, Face]]` groups consecutive hits of the same person (cosine ≥ same_threshold, time gap ≤ gap) into (t_start, t_end, representative face with highest score).

- [ ] Tests: `test_load_image_applies_exif_rotation`, `test_load_image_rejects_corrupt` (raises UnsupportedMedia), `test_derivatives_sizes`, `test_sample_video_frames_count` (ffmpeg-generated 3s clip → 3 frames), `test_collapse_appearances_merges_and_splits`.
- [ ] Implement, PASS, commit.

### Task 4: Media sources

**Files:** Create `facesearch/sources.py`, `tests/test_sources.py`

**Interfaces — Produces:**
- `@dataclass SourceFile(id: str, name: str, mime: str|None, modified_time: str, size: int|None)`.
- `class MediaSource(Protocol): list_files() -> list[SourceFile]; download(file_id, dest: Path) -> None; open_stream(file_id) -> Iterator[bytes]`.
- `LocalFolderSource(root: Path)` (id = relative path, recursive).
- `GoogleDriveSource(folder_id: str, service_account_file: str)` (recursive via `'<id>' in parents and trashed=false`, paginated, `supportsAllDrives`), `check_access() -> int` file count.
- `parse_folder_id(link_or_id: str) -> str` handles `drive.google.com/drive/folders/<id>?…`, `…/u/0/folders/<id>`, `open?id=<id>`, bare id; raises ValueError.

- [ ] Tests: `test_parse_folder_id_variants`, `test_local_source_lists_recursively`.
- [ ] Implement, PASS, commit.

### Task 5: Indexer + job queue

**Files:** Create `facesearch/indexer.py`, `facesearch/jobs.py`, `tests/test_indexer.py`

**Interfaces:**
- Consumes: Tasks 1–4.
- Produces: `scan_event(conn, settings, event_id: int, source: MediaSource, model: FaceModel, progress: Callable[[dict], None] | None = None) -> dict` (counts: total, done, faces, errors, removed). Diff by `(source_id, modified_time)`: new/changed processed, unchanged skipped, missing deleted (with derivative files). Per-file errors set `media.status='error'`, continue. Derivatives at `data_dir/media/<event_id>/`.
- `JobQueue(run: Callable[[int], None])` with `.submit(event_id) -> job_id`, one worker thread, refuses duplicate queued event.

- [ ] Tests: `test_scan_indexes_photos_and_faces`, `test_rescan_removes_deleted_and_reindexes_changed`, `test_scan_continues_after_corrupt_file`, `test_scan_indexes_video_appearances` (fake model, generated video).
- [ ] Implement, PASS, commit.

### Task 6: Search, retention

**Files:** Create `facesearch/search.py`, `facesearch/retention.py`, `tests/test_search.py`

**Interfaces — Produces:**
- `search_event(conn, event_id, embedding, threshold) -> {"photos": [media rows], "videos": [{"media": row, "times": [t_start,…]}]}` — only `status='ok'` media in that event.
- `save_guest_search(conn, guest_id, event_id, embedding)`, `get_guest_search(...) -> np.ndarray|None`, `delete_guest_search(...)`.
- `purge_expired(conn, settings, today: date) -> int` deletes faces + guest_searches for events where `event_date + retention_days < today` (retention_days NULL = never).

- [ ] Tests: `test_search_scoped_to_event`, `test_search_groups_video_times`, `test_purge_expired_only_old_events`.
- [ ] Implement, PASS, commit.

### Task 7: Web app — admin

**Files:** Create `facesearch/app.py`, `facesearch/auth.py`, `facesearch/routes_admin.py`, templates `base.html, admin_login.html, admin_events.html, admin_event.html`, `static/app.css`, `tests/test_admin.py`

**Interfaces — Produces:** `create_app(settings, model=None, source_factory: Callable[[str], MediaSource] | None = None) -> FastAPI`; app.state holds settings, db path, model (lazy OpenCV), job queue, source_factory. `hash_password(pw) / verify_password(pw, hash)` (hashlib.scrypt). CSRF token in session, checked on every admin POST. Routes: `GET/POST /admin/login`, `POST /admin/logout`, `GET /admin`, `POST /admin/events`, `GET /admin/events/{id}`, `POST /admin/events/{id}/settings`, `/scan`, `/delete-faces`, `/delete`, `GET /admin/events/{id}/qr.png`, `GET /admin/events/{id}/status` (JSON progress).

- [ ] Tests: `test_admin_requires_login`, `test_create_event_and_scan_flow` (local source factory), `test_admin_post_rejects_bad_csrf`.
- [ ] Implement, PASS, commit.

### Task 8: Web app — guest

**Files:** Create `facesearch/routes_guest.py`, templates `event.html, consent.html, scan.html, results.html, browse.html`, `static/camera.js`, `static/gallery.js`, `tests/test_guest.py`

**Interfaces:** Routes: `GET /e/{slug}`, `GET /login?next=`, `GET /auth/callback`, `POST /logout`, `GET /e/{slug}/consent`, `POST /e/{slug}/consent`, `GET /e/{slug}/scan`, `POST /e/{slug}/search` (multipart `selfie`, `source=camera|upload`; rate-limit 10/min/guest; processed in memory), `GET /e/{slug}/me`, `POST /e/{slug}/forget`, `GET /e/{slug}/browse`, `GET /e/{slug}/m/{media_id}/{thumb|web|full|video|poster|original}`, `GET /e/{slug}/me/download.zip`. Dev mode (`DEV_GUEST_LOGIN=1`) offers a fake login for local testing.

- [ ] Tests: `test_guest_needs_login`, `test_search_requires_consent`, `test_search_returns_matches`, `test_no_face_selfie_message`, `test_media_from_other_event_404`, `test_unpublished_event_404`, `test_browse_disabled_refused_and_upload_refused`, `test_forget_deletes_embedding`, `test_zip_contains_matches`.
- [ ] Implement, PASS, commit.

### Task 9: End-to-end with real model, packaging, docs

**Files:** Create `tests/test_e2e_real.py`, `Dockerfile`, `docker-compose.yml`, `Caddyfile`, `.env.example`, `README.md`, `facesearch/__main__.py` (CLI: `serve`, `set-admin-password`, `purge`)

- [ ] e2e test (skipped without models/fixtures): local folder with photos of two people + a group photo; scan with OpenCVFaceModel; selfie of person A matches A's photos and the group photo, not B's.
- [ ] Docker build installs ffmpeg, downloads models; compose runs app + Caddy; daily purge via app scheduler thread.
- [ ] README: Google Cloud setup (OAuth client, service account, share folder), deploy steps, admin usage.
- [ ] Run full suite, browser-check pages with Playwright, commit, push.
