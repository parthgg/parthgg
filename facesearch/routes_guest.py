"""Guest-facing pages: event landing, sign-in, consent, selfie search, results, browse, media."""
from __future__ import annotations

import re
import threading
import time
import zipfile
from collections import defaultdict, deque
from pathlib import Path
from urllib.parse import quote

import cv2
import numpy as np
from fastapi import APIRouter, Depends, Form, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse, StreamingResponse

from .auth import LoginRequired, check_csrf, current_guest, upsert_guest
from .faces import DEFAULT_THRESHOLD
from .indexer import event_media_dir
from .search import delete_guest_search, get_guest_search, save_guest_search, search_event

router = APIRouter()
PAGE_SIZE = 60
MAX_SELFIE_BYTES = 12 * 1024 * 1024
RATE_LIMIT, RATE_WINDOW = 10, 60.0
MATCH_CACHE_TTL = 300.0



class _GuestState:
    """Per-app in-memory state: selfie rate limits and cached match sets."""

    def __init__(self):
        self.rate: dict[int, deque] = defaultdict(deque)
        self.matches: dict[tuple[int, int], tuple[float, set[int]]] = {}
        self.lock = threading.Lock()


def _st(request: Request) -> _GuestState:
    st = getattr(request.app.state, "guest_state", None)
    if st is None:
        st = request.app.state.guest_state = _GuestState()
    return st


def _redirect(url: str) -> RedirectResponse:
    return RedirectResponse(url, status_code=303)


def _safe_next(nxt: str | None) -> str:
    if nxt and nxt.startswith("/") and not nxt.startswith("//") and "\\" not in nxt:
        return nxt
    return "/"


# ---------- helpers ----------

def _event(request: Request, slug: str):
    ev = request.app.state.db().execute("SELECT * FROM events WHERE slug=?", (slug,)).fetchone()
    if not ev or not (ev["published"] or request.session.get("admin")):
        raise HTTPException(404)
    return ev


def _need_guest(request: Request):
    g = current_guest(request)
    if not g:
        raise LoginRequired(f"/login?next={quote(request.url.path)}")
    return g


def _consented(request: Request, guest_id: int, event_id: int) -> bool:
    return request.app.state.db().execute(
        "SELECT 1 FROM guest_searches WHERE guest_id=? AND event_id=? AND consent_at IS NOT NULL",
        (guest_id, event_id)).fetchone() is not None


def _threshold(ev) -> float:
    return ev["threshold"] if ev["threshold"] is not None else DEFAULT_THRESHOLD


def _matches(request: Request, ev, guest_id: int) -> dict | None:
    emb = get_guest_search(request.app.state.db(), guest_id, ev["id"])
    if emb is None:
        return None
    res = search_event(request.app.state.db(), ev["id"], emb, _threshold(ev))
    ids = {m["id"] for m in res["photos"]} | {v["media"]["id"] for v in res["videos"]}
    st = _st(request)
    with st.lock:
        st.matches[(guest_id, ev["id"])] = (time.monotonic(), ids)
    return res


def _matched_ids(request: Request, ev, guest_id: int) -> set[int]:
    st = _st(request)
    with st.lock:
        hit = st.matches.get((guest_id, ev["id"]))
    if hit and time.monotonic() - hit[0] < MATCH_CACHE_TTL:
        return hit[1]
    res = _matches(request, ev, guest_id)
    if res is None:
        return set()
    return {m["id"] for m in res["photos"]} | {v["media"]["id"] for v in res["videos"]}


def _forget_cache(request: Request, guest_id: int, event_id: int) -> None:
    st = _st(request)
    with st.lock:
        st.matches.pop((guest_id, event_id), None)


def _rate_ok(request: Request, guest_id: int) -> bool:
    now = time.monotonic()
    st = _st(request)
    with st.lock:
        q = st.rate[guest_id]
        while q and now - q[0] > RATE_WINDOW:
            q.popleft()
        if len(q) >= RATE_LIMIT:
            return False
        q.append(now)
        return True


def _cover(request: Request, ev):
    """Photo shown publicly on the landing page. Private events (browse_all off) have none."""
    if not ev["browse_all"]:
        return None
    conn = request.app.state.db()
    if ev["cover_media_id"]:
        m = conn.execute("SELECT * FROM media WHERE id=? AND event_id=? AND status='ok'",
                         (ev["cover_media_id"], ev["id"])).fetchone()
        if m:
            return m
    return conn.execute("SELECT * FROM media WHERE event_id=? AND status='ok' AND kind='photo' ORDER BY name LIMIT 1",
                        (ev["id"],)).fetchone()


# ---------- sign-in ----------

def _oauth(request: Request):
    s = request.app.state.settings
    if not (s.google_client_id and s.google_client_secret):
        return None
    oauth = getattr(request.app.state, "oauth", None)
    if oauth is None:
        from authlib.integrations.starlette_client import OAuth

        oauth = OAuth()
        oauth.register("google", client_id=s.google_client_id, client_secret=s.google_client_secret,
                       server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
                       client_kwargs={"scope": "openid email profile"})
        request.app.state.oauth = oauth
    return oauth


@router.get("/login")
async def login(request: Request, next: str = "/"):
    nxt = _safe_next(next)
    oauth = _oauth(request)
    if oauth is None:
        if request.app.state.settings.dev_guest_login:
            return request.app.state.render(request, "dev_login.html", {"next": nxt})
        raise HTTPException(503, "Google sign-in isn't configured yet.")
    request.session["login_next"] = nxt
    return await oauth.google.authorize_redirect(request, f"{request.app.state.settings.base_url}/auth/callback")


@router.get("/auth/callback")
async def auth_callback(request: Request):
    oauth = _oauth(request)
    if oauth is None:
        raise HTTPException(404)
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception:  # noqa: BLE001
        raise HTTPException(400, "Google sign-in didn't complete. Please try again.")
    info = token.get("userinfo") or {}
    if not info.get("sub"):
        raise HTTPException(400, "Google sign-in didn't complete. Please try again.")
    gid = upsert_guest(request.app.state.db(), info["sub"], info.get("email"), info.get("given_name") or info.get("name"))
    request.session["guest_id"] = gid
    return _redirect(_safe_next(request.session.pop("login_next", "/")))


@router.post("/dev-login", dependencies=[Depends(check_csrf)])
def dev_login(request: Request, name: str = Form(""), email: str = Form(""), next: str = Form("/")):
    if not request.app.state.settings.dev_guest_login:
        raise HTTPException(404)
    email = email.strip().lower() or "guest@example.test"
    gid = upsert_guest(request.app.state.db(), f"dev:{email}", email, name.strip() or email.split("@")[0])
    request.session["guest_id"] = gid
    return _redirect(_safe_next(next))


@router.post("/logout", dependencies=[Depends(check_csrf)])
def logout(request: Request):
    request.session.pop("guest_id", None)
    return _redirect("/")


@router.get("/")
def home(request: Request):
    if request.session.get("admin"):
        return _redirect("/admin")
    return request.app.state.render(request, "home.html")


# ---------- event flow ----------

@router.get("/e/{slug}")
def event_page(request: Request, slug: str):
    ev = _event(request, slug)
    return request.app.state.render(request, "event.html", {"ev": ev, "cover": _cover(request, ev)})


@router.get("/e/{slug}/find")
def find(request: Request, slug: str):
    ev = _event(request, slug)
    g = _need_guest(request)
    if get_guest_search(request.app.state.db(), g["id"], ev["id"]) is not None:
        return _redirect(f"/e/{slug}/me")
    return _redirect(f"/e/{slug}/scan")


@router.get("/e/{slug}/consent")
def consent_page(request: Request, slug: str):
    ev = _event(request, slug)
    _need_guest(request)
    return request.app.state.render(request, "consent.html", {"ev": ev})


@router.post("/e/{slug}/consent", dependencies=[Depends(check_csrf)])
def consent(request: Request, slug: str, agree: str = Form("")):
    ev = _event(request, slug)
    g = _need_guest(request)
    if agree != "on":
        return request.app.state.render(request, "consent.html", {"ev": ev, "error": "Please tick the box to continue."}, 400)
    request.app.state.db().execute(
        "INSERT INTO guest_searches(guest_id, event_id, consent_at) VALUES (?,?,datetime('now')) "
        "ON CONFLICT(guest_id, event_id) DO UPDATE SET consent_at=datetime('now')", (g["id"], ev["id"]))
    return _redirect(f"/e/{slug}/scan")


@router.get("/e/{slug}/scan")
def scan_page(request: Request, slug: str):
    ev = _event(request, slug)
    g = _need_guest(request)
    if not _consented(request, g["id"], ev["id"]):
        return _redirect(f"/e/{slug}/consent")
    return request.app.state.render(request, "scan.html", {"ev": ev})


@router.post("/e/{slug}/search", dependencies=[Depends(check_csrf)])
def search(request: Request, slug: str, selfie: UploadFile, source: str = Form("camera")):
    # Sync on purpose: FastAPI runs it in a worker thread, so face detection never blocks other requests.
    ev = _event(request, slug)
    g = _need_guest(request)
    if not _consented(request, g["id"], ev["id"]):
        raise HTTPException(403, "Please accept the consent first.")
    if source != "camera" and not ev["browse_all"]:
        raise HTTPException(403, "This event needs a live selfie from your camera.")
    if not _rate_ok(request, g["id"]):
        return JSONResponse({"error": "Too many tries. Please wait a minute and try again."}, 429)
    data = selfie.file.read(MAX_SELFIE_BYTES + 1)  # kept in memory only, never written to disk
    if len(data) > MAX_SELFIE_BYTES:
        return JSONResponse({"error": "That photo is too large. Please use a smaller one."}, 413)
    bgr = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data else None
    del data
    if bgr is None:
        return JSONResponse({"error": "We couldn't read that image. Please try again."}, 422)
    with request.app.state.model_in_use() as model:
        faces = model.detect(bgr)
    del bgr
    if not faces:
        return JSONResponse({"error": "We couldn't find a face. Face the camera in good light and try again."}, 422)
    face = max(faces, key=lambda f: f.box[2] * f.box[3])
    save_guest_search(request.app.state.db(), g["id"], ev["id"], face.embedding)
    _forget_cache(request, g["id"], ev["id"])
    return JSONResponse({"redirect": f"/e/{slug}/me"})


@router.get("/e/{slug}/me")
def me(request: Request, slug: str):
    ev = _event(request, slug)
    g = _need_guest(request)
    res = _matches(request, ev, g["id"])
    if res is None:
        return _redirect(f"/e/{slug}/find" if _consented(request, g["id"], ev["id"]) else f"/e/{slug}/consent")
    return request.app.state.render(request, "results.html", {"ev": ev, "res": res})


@router.post("/e/{slug}/forget", dependencies=[Depends(check_csrf)])
def forget(request: Request, slug: str):
    ev = _event(request, slug)
    g = _need_guest(request)
    delete_guest_search(request.app.state.db(), g["id"], ev["id"])
    _forget_cache(request, g["id"], ev["id"])
    return _redirect(f"/e/{slug}")


@router.get("/e/{slug}/browse")
def browse(request: Request, slug: str, page: int = 1):
    ev = _event(request, slug)
    _need_guest(request)
    if not ev["browse_all"]:
        raise HTTPException(403, "This is a private event: you can only see photos you appear in.")
    page = max(page, 1)
    conn = request.app.state.db()
    total = conn.execute("SELECT COUNT(*) FROM media WHERE event_id=? AND status='ok'", (ev["id"],)).fetchone()[0]
    items = conn.execute("SELECT * FROM media WHERE event_id=? AND status='ok' ORDER BY name LIMIT ? OFFSET ?",
                         (ev["id"], PAGE_SIZE, (page - 1) * PAGE_SIZE)).fetchall()
    pages = max(1, -(-total // PAGE_SIZE))
    return request.app.state.render(request, "browse.html",
                                    {"ev": ev, "items": items, "page": page, "pages": pages, "total": total})


# ---------- media ----------

VARIANTS = {"thumb": ("photo", "_thumb.jpg"), "web": ("photo", "_web.jpg"), "full": ("photo", "_full.jpg"),
            "poster": ("video", "_poster.jpg"), "video": ("video", ".mp4")}


def _download_name(m, ext: str) -> str:
    stem = re.sub(r"[^\w.-]+", "_", Path(m["name"]).stem) or f"photo_{m['id']}"
    return stem + ext


def _media_for_guest(request: Request, ev, media_id: int):
    m = request.app.state.db().execute("SELECT * FROM media WHERE id=? AND event_id=? AND status='ok'",
                                       (media_id, ev["id"])).fetchone()
    if not m:
        raise HTTPException(404)
    if request.session.get("admin"):
        return m
    g = current_guest(request)
    if not g:
        raise HTTPException(404)
    if not ev["browse_all"] and media_id not in _matched_ids(request, ev, g["id"]):
        raise HTTPException(404)
    return m


def _media_or_cover(request: Request, ev, media_id: int, variant: str):
    # The event cover is visible on the public landing page (thumb/web only).
    cover = _cover(request, ev)
    if cover and cover["id"] == media_id and variant in ("thumb", "web", "poster"):
        return cover
    return _media_for_guest(request, ev, media_id)


@router.get("/e/{slug}/m/{media_id}/{variant}")
def media_file(request: Request, slug: str, media_id: int, variant: str, dl: int = 0):
    ev = _event(request, slug)
    if variant == "original":
        m = _media_for_guest(request, ev, media_id)
        if not ev["offer_originals"]:
            raise HTTPException(404)
        source = request.app.state.source_factory(ev["drive_folder_id"])
        fname = re.sub(r'[^\w.-]+', "_", m["name"])
        return StreamingResponse(source.open_stream(m["source_id"]), media_type="application/octet-stream",
                                 headers={"Content-Disposition": f'attachment; filename="{fname}"'})
    if variant not in VARIANTS:
        raise HTTPException(404)
    m = _media_or_cover(request, ev, media_id, variant)
    kind, suffix = VARIANTS[variant]
    if m["kind"] != kind:
        raise HTTPException(404)
    path = event_media_dir(request.app.state.settings, ev["id"]) / f"{m['id']}{suffix}"
    if not path.exists():
        raise HTTPException(404)
    headers = {"Cache-Control": "private, max-age=86400"}
    if dl:
        ext = ".mp4" if variant == "video" else ".jpg"
        headers["Content-Disposition"] = f'attachment; filename="{_download_name(m, ext)}"'
    return FileResponse(path, headers=headers, media_type="video/mp4" if variant == "video" else "image/jpeg")


class _ChunkSink:
    """Write-only file object that collects bytes for a streaming response."""

    def __init__(self):
        self.chunks: list[bytes] = []
        self.pos = 0

    def write(self, b) -> int:
        self.chunks.append(bytes(b))
        self.pos += len(b)
        return len(b)

    def tell(self) -> int:
        return self.pos

    def flush(self) -> None:
        pass

    def take(self) -> bytes:
        out = b"".join(self.chunks)
        self.chunks.clear()
        return out


def _zip_stream(items: list[tuple[Path, str]]):
    """Yield a ZIP (stored, no compression: JPEG/MP4 are already compressed) without temp files."""
    sink = _ChunkSink()
    with zipfile.ZipFile(sink, "w", zipfile.ZIP_STORED, allowZip64=True) as z:
        for src, name in items:
            with open(src, "rb") as fh, z.open(name, "w", force_zip64=True) as dst:
                while chunk := fh.read(1024 * 1024):
                    dst.write(chunk)
                    yield sink.take()
            yield sink.take()
    yield sink.take()


@router.get("/e/{slug}/me/download.zip")
def download_zip(request: Request, slug: str):
    ev = _event(request, slug)
    g = _need_guest(request)
    res = _matches(request, ev, g["id"])
    if not res or not (res["photos"] or res["videos"]):
        raise HTTPException(404, "No photos to download yet.")
    d = event_media_dir(request.app.state.settings, ev["id"])
    used: set[str] = set()
    items: list[tuple[Path, str]] = []
    for m, suffix, ext in [(p, "_full.jpg", ".jpg") for p in res["photos"]] + \
                          [(v["media"], ".mp4", ".mp4") for v in res["videos"]]:
        src = d / f"{m['id']}{suffix}"
        if not src.exists():
            continue
        name = _download_name(m, ext)
        if name in used:
            name = f"{Path(name).stem}_{m['id']}{ext}"
        used.add(name)
        items.append((src, name))
    zname = re.sub(r"[^\w-]+", "_", ev["name"]).strip("_") or "photos"
    return StreamingResponse(_zip_stream(items), media_type="application/zip",
                             headers={"Content-Disposition": f'attachment; filename="{zname}.zip"'})
