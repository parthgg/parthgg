"""A single background worker so only one scan runs at a time."""
from __future__ import annotations

import logging
import queue
import threading
from typing import Callable

log = logging.getLogger(__name__)


class JobQueue:
    def __init__(self, run: Callable[[int], None]):
        self._run = run
        self._q: queue.Queue[int] = queue.Queue()
        self._pending: set[int] = set()
        self._lock = threading.Lock()
        threading.Thread(target=self._worker, daemon=True, name="scan-worker").start()

    def submit(self, event_id: int) -> bool:
        """Queue a scan; False if this event is already queued or running."""
        with self._lock:
            if event_id in self._pending:
                return False
            self._pending.add(event_id)
        self._q.put(event_id)
        return True

    def is_busy(self, event_id: int) -> bool:
        with self._lock:
            return event_id in self._pending

    def join(self, timeout: float | None = None) -> None:
        import time

        end = None if timeout is None else time.monotonic() + timeout
        while True:
            with self._lock:
                if not self._pending:
                    return
            if end is not None and time.monotonic() > end:
                return
            time.sleep(0.02)

    def _worker(self) -> None:
        while True:
            eid = self._q.get()
            try:
                self._run(eid)
            except Exception:  # noqa: BLE001
                log.exception("scan job for event %s crashed", eid)
            finally:
                with self._lock:
                    self._pending.discard(eid)
