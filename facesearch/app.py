"""FastAPI application factory."""
from __future__ import annotations

import json
import logging
import shutil
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.formparsers import MultiPartParser
from starlette.middleware.sessions import SessionMiddleware

from . import db
from .auth import LoginRequired, csrf_token, current_guest
from .config import Settings
from .faces import FaceModel
from .indexer import scan_event
from .jobs import JobQueue
from .retention import purge_expired
from .sources import GoogleDriveSource, LocalFolderSource, MediaSource

log = logging.getLogger(__name__)
HERE = Path(__file__).parent

# Keep uploaded selfies in memory: by default Starlette spools uploads over 1 MB to a temp file.
MultiPartParser.spool_max_size = 16 * 1024 * 1024


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def service_account_email(settings: Settings) -> str | None:
    try:
        return json.loads(Path(settings.service_account_file).read_text())["client_email"]
    except Exception:  # noqa: BLE001
        return None


def create_app(
    settings: Settings,
    model: FaceModel | None = None,
    source_factory: Callable[[str], MediaSource] | None = None,
    start_background: bool = True,
) -> FastAPI:
    app = FastAPI(title=settings.studio_name, docs_url=None, redoc_url=None, openapi_url=None)
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = settings.data_dir / "tmp"  # leftovers from a crash mid-scan
    if tmp_dir.exists():
        shutil.rmtree(tmp_dir, ignore_errors=True)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    init_conn = db.connect(settings.db_path)
    db.init(init_conn)
    init_conn.close()

    local = threading.local()

    def get_db():
        conn = getattr(local, "conn", None)
        if conn is None:
            conn = local.conn = db.connect(settings.db_path)
        return conn

    model_lock = threading.Lock()

    def get_model() -> FaceModel:
        nonlocal model
        with model_lock:
            if model is None:
                from .faces import OpenCVFaceModel

                model = OpenCVFaceModel(settings.models_dir)
            return model

    @contextmanager
    def model_in_use():
        # OpenCV DNN objects are not thread-safe; share one model behind a lock.
        m = get_model()
        with model_lock:
            yield m

    if source_factory:
        factory = source_factory
    elif settings.local_source_root:
        factory = lambda folder_id: LocalFolderSource(settings.local_source_root / folder_id)  # noqa: E731
    else:
        factory = lambda folder_id: GoogleDriveSource(folder_id, settings.service_account_file)  # noqa: E731

    def run_scan(event_id: int) -> None:
        conn = db.connect(settings.db_path)
        ev = conn.execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
        if not ev:
            return
        job = conn.execute("INSERT INTO scan_jobs(event_id, status, started_at) VALUES (?, 'running', ?)",
                           (event_id, _now())).lastrowid

        def progress(s: dict) -> None:
            conn.execute("UPDATE scan_jobs SET total=?, done=?, faces=?, errors=? WHERE id=?",
                         (s["total"], s["done"] + s["skipped"], s["faces"], s["errors"], job))

        class LockedModel:
            def detect(self, bgr):
                with model_in_use() as m:
                    return m.detect(bgr)

        try:
            force = bool(ev["faces_purged"])
            stats = scan_event(conn, settings, event_id, factory(ev["drive_folder_id"]), LockedModel(), progress,
                               force=force)
            conn.execute("UPDATE events SET faces_purged=0 WHERE id=?", (event_id,))
            log_text = f"{stats['done']} processed, {stats['skipped']} unchanged, {stats['removed']} removed"
            conn.execute("UPDATE scan_jobs SET status='done', finished_at=?, log=? WHERE id=?",
                         (_now(), log_text, job))
        except Exception as exc:  # noqa: BLE001
            log.exception("scan failed")
            conn.execute("UPDATE scan_jobs SET status='failed', finished_at=?, log=? WHERE id=?",
                         (_now(), str(exc)[:500], job))
        finally:
            conn.close()

    app.state.settings = settings
    app.state.db = get_db
    app.state.get_model = get_model
    app.state.model_in_use = model_in_use
    app.state.source_factory = factory
    app.state.jobs = JobQueue(run_scan)
    app.state.service_account_email = service_account_email(settings)

    if start_background:
        def retention_loop():
            while True:
                try:
                    conn = db.connect(settings.db_path)
                    purge_expired(conn, settings)
                    conn.close()
                except Exception:  # noqa: BLE001
                    log.exception("retention purge failed")
                time.sleep(6 * 3600)

        threading.Thread(target=retention_loop, daemon=True, name="retention").start()

    templates = Jinja2Templates(directory=str(HERE / "templates"))
    templates.env.globals["studio_name"] = settings.studio_name

    def render(request: Request, name: str, ctx: dict | None = None, status_code: int = 200) -> HTMLResponse:
        c = {"request": request, "csrf": csrf_token(request), "guest": current_guest(request),
             "is_admin": bool(request.session.get("admin"))}
        c.update(ctx or {})
        return templates.TemplateResponse(request, name, c, status_code=status_code)

    app.state.render = render
    app.state.templates = templates

    https = settings.base_url.startswith("https://")
    app.add_middleware(SessionMiddleware, secret_key=settings.secret_key, same_site="lax",
                       https_only=https, max_age=60 * 60 * 24 * 30, session_cookie="fs_session")
    app.mount("/static", StaticFiles(directory=str(HERE / "static")), name="static")

    @app.exception_handler(LoginRequired)
    async def _login_required(request: Request, exc: LoginRequired):
        return RedirectResponse(exc.location, status_code=303)

    @app.exception_handler(StarletteHTTPException)
    async def _http_error(request: Request, exc: StarletteHTTPException):
        msg = exc.detail if exc.status_code != 404 else "This page doesn't exist."
        return render(request, "error.html", {"message": msg, "code": exc.status_code}, exc.status_code)

    @app.get("/healthz")
    def healthz():
        return {"ok": True}

    from .routes_admin import router as admin_router

    app.include_router(admin_router)
    from .routes_guest import router as guest_router

    app.include_router(guest_router)
    return app
