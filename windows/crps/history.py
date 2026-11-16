"""Bounded async SQLite history logging: never block real-time captions on disk.

Translation *corrections* and model caches remain durable synchronous writes.
Only diagnostic conversation history is best-effort asynchronous. On overload,
oldest history records are discarded and a counter records the loss. There is
no background network activity or telemetry.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from threading import Condition, Thread
import time


@dataclass(frozen=True)
class HistoryStats:
    queued: int
    written: int
    dropped: int
    errors: int
    pending: int


class BufferedHistory:
    def __init__(self, memory, max_pending: int = 512, status=lambda _: None):
        if not 8 <= max_pending <= 5000:
            raise ValueError("History buffer must be between 8 and 5000 entries")
        self.memory = memory
        self.max_pending = max_pending
        self.status = status
        self._cv = Condition()
        self._queue = deque()
        self._queued = self._written = self._dropped = self._errors = 0
        self._closed = False
        self._busy = False
        self._worker = Thread(target=self._run, name="crps-history-writer", daemon=True)
        self._worker.start()

    def log(self, session, source_seq, english, turkish, reason):
        entry = (session, source_seq, english, turkish, reason)
        with self._cv:
            if self._closed:
                return  # retiring engine must never block to write history
            if len(self._queue) >= self.max_pending:
                self._queue.popleft()
                self._dropped += 1
            self._queue.append(entry)
            self._queued += 1
            self._cv.notify()

    def stats(self):
        with self._cv:
            return HistoryStats(self._queued, self._written, self._dropped,
                                self._errors, len(self._queue) + int(self._busy))

    def _run(self):
        while True:
            with self._cv:
                while not self._queue and not self._closed:
                    self._cv.wait()
                if self._closed and not self._queue:
                    return
                entry = self._queue.popleft()
                self._busy = True
            try:
                self.memory.log(*entry)
                with self._cv: self._written += 1
            except Exception as exc:
                with self._cv: self._errors += 1
                try: self.status("Geçmiş kaydı yazılamadı: " + str(exc)[:120])
                except Exception: pass
            finally:
                with self._cv:
                    self._busy = False
                    self._cv.notify_all()

    def flush(self, timeout_s: float = 2.0) -> bool:
        end = time.monotonic() + max(0, timeout_s)
        with self._cv:
            while self._queue or self._busy:
                remaining = end - time.monotonic()
                if remaining <= 0:
                    return False
                self._cv.wait(remaining)
            return True

    def close(self, timeout_s: float = 3.0) -> bool:
        with self._cv:
            self._closed = True
            self._cv.notify_all()
        self._worker.join(max(0, timeout_s))
        return not self._worker.is_alive()
