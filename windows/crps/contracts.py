"""Versioned on-wire models and text normalization; standard-library only."""
from __future__ import annotations

from dataclasses import dataclass
import re
import time
import uuid

PROTOCOL_VERSION = 1
# Bound untrusted OCR text before tokenization, disk I/O or neural inference.
# Real subtitle lines are much shorter; an entire HUD/screen is not dialogue.
MAX_SOURCE_CHARACTERS = 600
_WS = re.compile(r"\s+")


def normalized(text: str) -> str:
    """Normalize OCR whitespace without changing case or punctuation."""
    return _WS.sub(" ", text or "").strip()


def key_for(text: str) -> str:
    return normalized(text).casefold()


@dataclass(frozen=True)
class SourceLine:
    seq: int
    session: str
    english: str
    captured_mono: float
    deadline_mono: float
    created_epoch_ms: int


@dataclass(frozen=True)
class TvEvent:
    seq: int
    session: str
    kind: str  # show or clear
    text: str = ""
    source_seq: int = 0
    hold_ms: int = 2200
    created_epoch_ms: int = 0

    def as_dict(self, remaining_ms: int | None = None) -> dict:
        out = {
            "v": PROTOCOL_VERSION,
            "seq": self.seq,
            "session": self.session,
            "kind": self.kind,
            "text": self.text,
            "source_seq": self.source_seq,
            "hold_ms": self.hold_ms,
            "created_epoch_ms": self.created_epoch_ms,
        }
        if remaining_ms is not None:
            out["remaining_ms"] = max(0, remaining_ms)
        return out


def new_session() -> str:
    return uuid.uuid4().hex


def now_epoch_ms() -> int:
    return int(time.time() * 1000)
