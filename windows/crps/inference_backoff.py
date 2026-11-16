"""Bounded retry control for failed *local neural* inference during gameplay.

Unlike a permanent circuit breaker, a stopped backend gets one probe after a
short cooldown and can recover without the user restarting the entire TV LAN
session. Manual/game-pack hits are never blocked by this gate.
"""
from __future__ import annotations

from threading import Lock
import time


class InferenceBackoff:
    def __init__(self, *, failures_to_pause: int = 3, cooldown_s: float = 8.0,
                 max_cooldown_s: float = 60.0, clock=time.monotonic):
        if not 1 <= failures_to_pause <= 20 or not .1 <= cooldown_s <= max_cooldown_s <= 300:
            raise ValueError('Invalid local inference retry policy')
        self.clock = clock
        self.failures_to_pause = failures_to_pause
        self.cooldown_s = cooldown_s
        self.max_cooldown_s = max_cooldown_s
        self._lock = Lock()
        self._failures = 0
        self._blocked_until = 0.0
        self._probe_running = False
        self._pause_period = cooldown_s

    def allow(self) -> bool:
        with self._lock:
            now = self.clock()
            if self._blocked_until:
                if now < self._blocked_until or self._probe_running:
                    return False
                self._probe_running = True
            return True

    def success(self) -> bool:
        """Return whether a previously paused backend recovered."""
        with self._lock:
            resumed = self._blocked_until > 0
            self._failures = 0
            self._blocked_until = 0.0
            self._probe_running = False
            self._pause_period = self.cooldown_s
            return resumed

    def failure(self) -> tuple[bool, float]:
        """Mark a failure; return (new_pause, current_wait_in_seconds)."""
        with self._lock:
            now = self.clock()
            if self._blocked_until:
                # Two workers may have been in flight before the pause; do not
                # lengthen the cooldown for the second late failure.
                if not self._probe_running:
                    return False, max(0, self._blocked_until - now)
                self._probe_running = False
                self._pause_period = min(self.max_cooldown_s, self._pause_period * 2)
                self._blocked_until = now + self._pause_period
                return True, self._pause_period
            self._failures += 1
            if self._failures < self.failures_to_pause:
                return False, 0.0
            self._blocked_until = now + self._pause_period
            self._probe_running = False
            return True, self._pause_period

    @property
    def seconds_until_probe(self) -> float:
        with self._lock:
            return max(0.0, self._blocked_until - self.clock())
