"""Where event files come from: Google Drive (production) or a local folder (dev/tests)."""
from __future__ import annotations

import io
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, Protocol

CHUNK = 1024 * 1024
_ID = r"[A-Za-z0-9_-]{10,}"


@dataclass
class SourceFile:
    id: str
    name: str
    mime: str | None
    modified_time: str
    size: int | None


class MediaSource(Protocol):
    def list_files(self) -> list[SourceFile]: ...
    def download(self, file_id: str, dest: Path) -> None: ...
    def open_stream(self, file_id: str) -> Iterator[bytes]: ...


def parse_folder_id(link_or_id: str) -> str:
    s = (link_or_id or "").strip()
    for pat in (rf"/folders/({_ID})", rf"[?&]id=({_ID})"):
        m = re.search(pat, s)
        if m and "google.com" in s:
            return m.group(1)
    if re.fullmatch(_ID, s):
        return s
    raise ValueError("That doesn't look like a Google Drive folder link")


class LocalFolderSource:
    def __init__(self, root: Path):
        self.root = Path(root).resolve()

    def _path(self, file_id: str) -> Path:
        p = (self.root / file_id).resolve()
        if self.root not in p.parents:
            raise ValueError("path outside source folder")
        return p

    def list_files(self) -> list[SourceFile]:
        if not self.root.is_dir():
            raise FileNotFoundError(f"folder not found: {self.root}")
        out = []
        for p in sorted(self.root.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                st = p.stat()
                out.append(SourceFile(
                    id=p.relative_to(self.root).as_posix(), name=p.name, mime=None,
                    modified_time=datetime.fromtimestamp(st.st_mtime, timezone.utc).isoformat(),
                    size=st.st_size,
                ))
        return out

    def download(self, file_id: str, dest: Path) -> None:
        dest.write_bytes(self._path(file_id).read_bytes())

    def open_stream(self, file_id: str) -> Iterator[bytes]:
        with open(self._path(file_id), "rb") as fh:
            while chunk := fh.read(CHUNK):
                yield chunk


class GoogleDriveSource:
    """Read-only access through a service account the folder is shared with."""

    SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]
    FOLDER_MIME = "application/vnd.google-apps.folder"

    def __init__(self, folder_id: str, service_account_file: str):
        from google.oauth2 import service_account
        from googleapiclient.discovery import build

        creds = service_account.Credentials.from_service_account_file(service_account_file, scopes=self.SCOPES)
        self.folder_id = folder_id
        self.svc = build("drive", "v3", credentials=creds, cache_discovery=False)

    def _children(self, folder_id: str) -> Iterator[dict]:
        token = None
        while True:
            resp = self.svc.files().list(
                q=f"'{folder_id}' in parents and trashed=false",
                fields="nextPageToken, files(id,name,mimeType,modifiedTime,size)",
                pageSize=1000, pageToken=token,
                supportsAllDrives=True, includeItemsFromAllDrives=True,
            ).execute()
            yield from resp.get("files", [])
            token = resp.get("nextPageToken")
            if not token:
                return

    def list_files(self) -> list[SourceFile]:
        out, stack, seen = [], [self.folder_id], set()
        while stack:
            fid = stack.pop()
            if fid in seen:
                continue
            seen.add(fid)
            for f in self._children(fid):
                if f["mimeType"] == self.FOLDER_MIME:
                    stack.append(f["id"])
                elif not f["mimeType"].startswith("application/vnd.google-apps"):
                    out.append(SourceFile(f["id"], f["name"], f["mimeType"], f["modifiedTime"],
                                          int(f["size"]) if f.get("size") else None))
        return out

    def check_access(self) -> int:
        return len(self.list_files())

    def _downloader(self, file_id: str, fh) -> None:
        from googleapiclient.http import MediaIoBaseDownload

        req = self.svc.files().get_media(fileId=file_id, supportsAllDrives=True)
        dl = MediaIoBaseDownload(fh, req, chunksize=16 * CHUNK)
        done = False
        while not done:
            _, done = dl.next_chunk()
            yield

    def download(self, file_id: str, dest: Path) -> None:
        with open(dest, "wb") as fh:
            for _ in self._downloader(file_id, fh):
                pass

    def open_stream(self, file_id: str) -> Iterator[bytes]:
        buf = io.BytesIO()
        for _ in self._downloader(file_id, buf):
            data = buf.getvalue()
            buf.seek(0)
            buf.truncate()
            if data:
                yield data
