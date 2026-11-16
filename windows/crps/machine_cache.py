"""Best-effort bounded write-behind model cache.

Never wait for SQLite writes on the live translation-to-TV hot path.
Human corrections are still written synchronously by TranslationMemory.add.
Pending machine results are available in memory immediately; replaying a
result never waits for the background flush. The queue can discard entries on
long disk stalls without losing the subtitle itself.
"""
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass
from threading import Condition, Thread
import time


@dataclass(frozen=True)
class MachineCacheStats:
    queued: int
    written: int
    dropped: int
    errors: int
    pending: int


class BufferedMachineCache:
    def __init__(self, memory, max_pending: int = 512, on_status=lambda _: None):
        if not 8 <= max_pending <= 4096:
            raise ValueError("Invalid model cache capacity")
        self.memory = memory
        self.max_pending = max_pending
        self.on_status = on_status
        self._cv = Condition()
        self._pending = OrderedDict()
        self._hot = OrderedDict()
        self._closed = False
        self._busy = False
        self._queued = self._written = self._dropped = self._errors = 0
        self._thread = Thread(target=self._loop, name="crps-model-cache-writer", daemon=True)
        self._thread.start()

    def submit(self, english: str, turkish: str, game: str, engine_id: str) -> None:
        from .contracts import key_for
        key = (game, key_for(english), engine_id)
        with self._cv:
            if self._closed:
                return
            self._hot[key] = turkish
            self._hot.move_to_end(key)
            while len(self._hot) > 4096:
                self._hot.popitem(last=False)
            self._pending[key] = (english, turkish, game, engine_id)
            self._pending.move_to_end(key)
            while len(self._pending) > self.max_pending:
                self._pending.popitem(last=False)
                self._dropped += 1
            self._queued += 1
            self._cv.notify_all()

    def find(self, english: str, game: str, engine_id: str) -> str | None:
        from .contracts import key_for
        key = (game, key_for(english), engine_id)
        with self._cv:
            result = self._hot.get(key)
            if result is not None:
                self._hot.move_to_end(key)
            return result

    def stats(self) -> MachineCacheStats:
        with self._cv:
            return MachineCacheStats(self._queued, self._written, self._dropped,
                                     self._errors, len(self._pending) + int(self._busy))

    def _loop(self):
        while True:
            with self._cv:
                while not self._pending and not self._closed:
                    self._cv.wait()
                if self._closed and not self._pending:
                    return
                _, entry = self._pending.popitem(last=False)
                self._busy = True
            try:
                self.memory.add_machine(*entry)
                with self._cv:
                    self._written += 1
            except Exception as exc:
                with self._cv:
                    self._errors += 1
                try:
                    self.on_status("Yerel model önbelleği kaydedilemedi: " + str(exc)[:120])
                except Exception:
                    pass
            finally:
                with self._cv:
                    self._busy = False
                    self._cv.notify_all()

    def flush(self, timeout_s: float = 2.0) -> bool:
        end = time.monotonic() + max(0, timeout_s)
        with self._cv:
            while self._pending or self._busy:
                remaining = end - time.monotonic()
                if remaining <= 0:
                    return False
                self._cv.wait(remaining)
            return True

    def close(self, timeout_s: float = 1.5) -> bool:
        with self._cv:
            self._closed = True
            self._cv.notify_all()
        self._thread.join(max(0, timeout_s))
        return not self._thread.is_alive()
