"""Settings loaded from environment variables."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _bool(v: str | None) -> bool:
    return (v or "").strip().lower() in {"1", "true", "yes", "on"}


@dataclass
class Settings:
    data_dir: Path
    secret_key: str
    base_url: str = "http://localhost:8000"
    admin_email: str = "admin@example.com"
    admin_password_hash: str = ""
    google_client_id: str = ""
    google_client_secret: str = ""
    service_account_file: str = ""
    models_dir: Path = Path("models")
    dev_guest_login: bool = False
    studio_name: str = "Face Search"
    local_source_root: Path | None = None  # dev/testing: read "Drive folders" from sub-folders here

    @property
    def db_path(self) -> Path:
        return self.data_dir / "facesearch.db"

    @property
    def media_dir(self) -> Path:
        return self.data_dir / "media"

    @classmethod
    def from_env(cls) -> "Settings":
        e = os.environ
        secret = e.get("SECRET_KEY", "")
        if not secret:
            raise RuntimeError("SECRET_KEY must be set")
        return cls(
            data_dir=Path(e.get("DATA_DIR", "data")),
            secret_key=secret,
            base_url=e.get("BASE_URL", "http://localhost:8000").rstrip("/"),
            admin_email=e.get("ADMIN_EMAIL", "admin@example.com"),
            admin_password_hash=e.get("ADMIN_PASSWORD_HASH", ""),
            google_client_id=e.get("GOOGLE_CLIENT_ID", ""),
            google_client_secret=e.get("GOOGLE_CLIENT_SECRET", ""),
            service_account_file=e.get("GOOGLE_SERVICE_ACCOUNT_FILE", ""),
            models_dir=Path(e.get("MODELS_DIR", "models")),
            dev_guest_login=_bool(e.get("DEV_GUEST_LOGIN")),
            studio_name=e.get("STUDIO_NAME", "Face Search"),
            local_source_root=Path(e["LOCAL_SOURCE_ROOT"]) if e.get("LOCAL_SOURCE_ROOT") else None,
        )
