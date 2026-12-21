"""Command line: python -m facesearch {serve,hash-password,purge}."""
from __future__ import annotations

import argparse
import getpass
import logging
import sys


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="facesearch")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve", help="run the web server")
    s.add_argument("--host", default="0.0.0.0")
    s.add_argument("--port", type=int, default=8000)
    h = sub.add_parser("hash-password", help="print a password hash for ADMIN_PASSWORD_HASH")
    h.add_argument("password", nargs="?")
    sub.add_parser("purge", help="delete face data of events past their retention period")
    args = p.parse_args(argv)

    if args.cmd == "hash-password":
        from .auth import hash_password

        pw = args.password or getpass.getpass("Admin password: ")
        print(hash_password(pw))
        return 0

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    from .config import Settings

    settings = Settings.from_env()
    if args.cmd == "purge":
        from . import db
        from .retention import purge_expired

        conn = db.connect(settings.db_path)
        db.init(conn)
        print(f"purged {purge_expired(conn, settings)} event(s)")
        return 0

    import uvicorn

    from .app import create_app

    if not settings.admin_password_hash:
        print("ADMIN_PASSWORD_HASH is not set: run `python -m facesearch hash-password`", file=sys.stderr)
        return 1
    uvicorn.run(create_app(settings), host=args.host, port=args.port, proxy_headers=True, forwarded_allow_ips="*")
    return 0


if __name__ == "__main__":
    sys.exit(main())
