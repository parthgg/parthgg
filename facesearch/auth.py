"""Admin password auth, CSRF tokens and guest session helpers."""
from __future__ import annotations

import hashlib
import hmac
import secrets

from fastapi import HTTPException, Request

SCRYPT = dict(n=2**14, r=8, p=1, dklen=32)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, **SCRYPT)
    return f"scrypt:{salt.hex()}:{digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        algo, salt_hex, digest_hex = stored.split(":")
    except (ValueError, AttributeError):
        return False
    if algo != "scrypt":
        return False
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt_hex), **SCRYPT)
    return hmac.compare_digest(digest.hex(), digest_hex)


def csrf_token(request: Request) -> str:
    tok = request.session.get("csrf")
    if not tok:
        tok = request.session["csrf"] = secrets.token_urlsafe(24)
    return tok


async def check_csrf(request: Request) -> None:
    form = await request.form()
    sent = form.get("csrf", "")
    if not sent or not hmac.compare_digest(str(sent), request.session.get("csrf", "")):
        raise HTTPException(403, "Your session expired. Go back, refresh the page and try again.")


class LoginRequired(Exception):
    def __init__(self, location: str):
        self.location = location


def require_admin(request: Request) -> None:
    if not request.session.get("admin"):
        raise LoginRequired("/admin/login")


def current_guest(request: Request):
    gid = request.session.get("guest_id")
    if not gid:
        return None
    return request.app.state.db().execute("SELECT * FROM guests WHERE id=?", (gid,)).fetchone()


def upsert_guest(conn, sub: str, email: str | None, name: str | None) -> int:
    conn.execute(
        "INSERT INTO guests(google_sub, email, name) VALUES (?,?,?) "
        "ON CONFLICT(google_sub) DO UPDATE SET email=excluded.email, name=excluded.name",
        (sub, email, name),
    )
    return conn.execute("SELECT id FROM guests WHERE google_sub=?", (sub,)).fetchone()["id"]
