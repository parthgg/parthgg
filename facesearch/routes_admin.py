"""Studio admin pages."""
from __future__ import annotations

import io
import re
import secrets
import shutil

import qrcode
from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response

from .auth import check_csrf, require_admin, verify_password
from .faces import DEFAULT_THRESHOLD, MAX_THRESHOLD, MIN_THRESHOLD, strictness_to_threshold
from .indexer import event_media_dir
from .media import classify
from .sources import parse_folder_id

router = APIRouter()


def _redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


def _slugify(name: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "event"
    return f"{base}-{secrets.token_hex(3)}"


def _event_or_404(request: Request, event_id: int):
    ev = request.app.state.db().execute("SELECT * FROM events WHERE id=?", (event_id,)).fetchone()
    if not ev:
        raise HTTPException(404)
    return ev


def _threshold_to_strictness(t: float | None) -> int:
    t = DEFAULT_THRESHOLD if t is None else t
    return round((t - MIN_THRESHOLD) / (MAX_THRESHOLD - MIN_THRESHOLD) * 100)


def _event_url(request: Request, ev) -> str:
    return f"{request.app.state.settings.base_url}/e/{ev['slug']}"


@router.get("/admin/login")
def login_page(request: Request):
    return request.app.state.render(request, "admin_login.html")


@router.post("/admin/login", dependencies=[Depends(check_csrf)])
def login(request: Request, email: str = Form(""), password: str = Form("")):
    s = request.app.state.settings
    if email.strip().lower() == s.admin_email.lower() and verify_password(password, s.admin_password_hash):
        request.session["admin"] = True
        return _redirect("/admin")
    return request.app.state.render(request, "admin_login.html", {"error": "Wrong email or password."}, 401)


@router.post("/admin/logout", dependencies=[Depends(check_csrf)])
def logout(request: Request):
    request.session.pop("admin", None)
    return _redirect("/admin/login")


def _events_page(request: Request, error: str | None = None, form: dict | None = None, status: int = 200):
    conn = request.app.state.db()
    events = conn.execute(
        "SELECT e.*, (SELECT COUNT(*) FROM media m WHERE m.event_id=e.id) AS n_media, "
        "(SELECT COUNT(*) FROM guest_searches g WHERE g.event_id=e.id) AS n_guests "
        "FROM events e ORDER BY e.event_date DESC, e.id DESC"
    ).fetchall()
    return request.app.state.render(request, "admin_events.html", {
        "events": events, "error": error, "form": form or {},
        "sa_email": request.app.state.service_account_email,
    }, status)


@router.get("/admin", dependencies=[Depends(require_admin)])
def events(request: Request):
    return _events_page(request)


@router.post("/admin/events", dependencies=[Depends(require_admin), Depends(check_csrf)])
def create_event(request: Request, name: str = Form(...), event_date: str = Form(""), folder: str = Form(...)):
    form = {"name": name, "event_date": event_date, "folder": folder}
    try:
        folder_id = parse_folder_id(folder)
    except ValueError as exc:
        return _events_page(request, str(exc), form, 400)
    try:
        files = request.app.state.source_factory(folder_id).list_files()
    except Exception:  # noqa: BLE001
        sa = request.app.state.service_account_email or "the portal's service account"
        return _events_page(request, f"Can't open that folder. Share it with {sa} (Viewer) and try again.", form, 400)
    conn = request.app.state.db()
    eid = conn.execute(
        "INSERT INTO events(slug, name, event_date, drive_folder_id) VALUES (?,?,?,?)",
        (_slugify(name), name.strip() or "Untitled event", event_date or None, folder_id),
    ).lastrowid
    request.session[f"files_{eid}"] = _count_kinds(files)
    return _redirect(f"/admin/events/{eid}")


def _count_kinds(files) -> dict:
    counts = {"photo": 0, "video": 0}
    for f in files:
        k = classify(f.name, f.mime)
        if k:
            counts[k] += 1
    return counts


@router.get("/admin/events/{event_id}", dependencies=[Depends(require_admin)])
def event_detail(request: Request, event_id: int):
    ev = _event_or_404(request, event_id)
    conn = request.app.state.db()
    stats = conn.execute(
        "SELECT SUM(kind='photo' AND status='ok') AS photos, SUM(kind='video' AND status='ok') AS videos, "
        "SUM(status='error') AS errors FROM media WHERE event_id=?", (event_id,)
    ).fetchone()
    faces = conn.execute("SELECT COUNT(*) FROM faces f JOIN media m ON m.id=f.media_id WHERE m.event_id=?",
                         (event_id,)).fetchone()[0]
    guests = conn.execute("SELECT COUNT(*) FROM guest_searches WHERE event_id=?", (event_id,)).fetchone()[0]
    errors = conn.execute("SELECT name, error FROM media WHERE event_id=? AND status='error' ORDER BY name LIMIT 50",
                          (event_id,)).fetchall()
    job = conn.execute("SELECT * FROM scan_jobs WHERE event_id=? ORDER BY id DESC LIMIT 1", (event_id,)).fetchone()
    return request.app.state.render(request, "admin_event.html", {
        "ev": ev, "stats": stats, "faces": faces, "guests": guests, "errors": errors, "job": job,
        "busy": request.app.state.jobs.is_busy(event_id),
        "found": request.session.pop(f"files_{event_id}", None),
        "url": _event_url(request, ev), "strictness": _threshold_to_strictness(ev["threshold"]),
    })


@router.post("/admin/events/{event_id}/settings", dependencies=[Depends(require_admin), Depends(check_csrf)])
async def event_settings(request: Request, event_id: int):
    _event_or_404(request, event_id)
    f = await request.form()
    strict = str(f.get("strictness", "")).strip()
    retention = str(f.get("retention_days", "")).strip()
    try:
        retention_days = int(retention) if retention else None
        threshold = strictness_to_threshold(float(strict)) if strict else None
    except ValueError:
        raise HTTPException(400, "Strictness and retention must be numbers.")
    request.app.state.db().execute(
        "UPDATE events SET name=?, event_date=?, published=?, browse_all=?, offer_originals=?, threshold=?, "
        "retention_days=? WHERE id=?",
        (str(f.get("name", "")).strip() or "Untitled event", f.get("event_date") or None,
         int(f.get("published") == "on"), int(f.get("browse_all") == "on"), int(f.get("offer_originals") == "on"),
         threshold, retention_days, event_id),
    )
    return _redirect(f"/admin/events/{event_id}")


@router.post("/admin/events/{event_id}/scan", dependencies=[Depends(require_admin), Depends(check_csrf)])
def scan(request: Request, event_id: int):
    _event_or_404(request, event_id)
    request.app.state.jobs.submit(event_id)
    return _redirect(f"/admin/events/{event_id}")


@router.post("/admin/events/{event_id}/delete-faces", dependencies=[Depends(require_admin), Depends(check_csrf)])
def delete_faces(request: Request, event_id: int):
    _event_or_404(request, event_id)
    if request.app.state.jobs.is_busy(event_id):
        raise HTTPException(409, "A scan is running for this event. Wait for it to finish, then delete.")
    conn = request.app.state.db()
    conn.execute("DELETE FROM faces WHERE media_id IN (SELECT id FROM media WHERE event_id=?)", (event_id,))
    conn.execute("DELETE FROM guest_searches WHERE event_id=?", (event_id,))
    conn.execute("UPDATE events SET faces_purged=1 WHERE id=?", (event_id,))
    return _redirect(f"/admin/events/{event_id}")


@router.post("/admin/events/{event_id}/delete", dependencies=[Depends(require_admin), Depends(check_csrf)])
def delete_event(request: Request, event_id: int):
    _event_or_404(request, event_id)
    if request.app.state.jobs.is_busy(event_id):
        raise HTTPException(409, "A scan is running for this event. Wait for it to finish, then delete.")
    request.app.state.db().execute("DELETE FROM events WHERE id=?", (event_id,))
    shutil.rmtree(event_media_dir(request.app.state.settings, event_id), ignore_errors=True)
    return _redirect("/admin")


@router.get("/admin/events/{event_id}/qr.png", dependencies=[Depends(require_admin)])
def qr(request: Request, event_id: int):
    ev = _event_or_404(request, event_id)
    img = qrcode.make(_event_url(request, ev), box_size=12, border=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return Response(buf.getvalue(), media_type="image/png",
                    headers={"Content-Disposition": f'inline; filename="{ev["slug"]}-qr.png"'})


@router.get("/admin/events/{event_id}/status", dependencies=[Depends(require_admin)])
def status(request: Request, event_id: int):
    _event_or_404(request, event_id)
    job = request.app.state.db().execute(
        "SELECT * FROM scan_jobs WHERE event_id=? ORDER BY id DESC LIMIT 1", (event_id,)).fetchone()
    busy = request.app.state.jobs.is_busy(event_id)
    if not job:
        return JSONResponse({"status": "queued" if busy else "never", "busy": busy})
    d = dict(job)
    d["busy"] = busy
    return JSONResponse(d)
