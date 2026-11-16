"""Reconstruct subtitle lines from Tesseract word geometry.

Tesseract's data API returns one word at a time. Joining every word with a
space silently merges *different speakers* in two-line captions and makes
quality post-editing ambiguous. This module is pure Python and never assumes
an OCR observation is a successful translation.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
import math


@dataclass(frozen=True)
class OcrLine:
    text: str
    confidence: float
    left: int
    top: int


@dataclass(frozen=True)
class OcrLayout:
    text: str
    confidence: float
    lines: tuple[OcrLine, ...]
    speaker_change: bool


_SPEAKER = re.compile(r"^(?:[-–—]\s*|[A-Za-zÀ-ÿ][\wÀ-ÿ .'-]{0,24}:\s*)\S")


def assemble_tesseract(data: dict, threshold: float = 35.0) -> OcrLayout:
    """Rebuild reading order and preserve *explicit* speaker boundaries.

    For ordinary wrapped subtitles we still merge lines as prose: a wrap does
    not mean a new speaker. A delimiter is inserted only when multiple lines
    independently carry speaker markers. No semantic guesses are made.

    Older Tesseract mocks lacking geometric fields receive an ordered one-line
    fallback; this also keeps the public OCR adapter return type unchanged.
    """
    texts = data.get("text", ())
    scores = data.get("conf", ())
    structured = all(k in data for k in ("block_num", "par_num", "line_num", "left", "top"))
    groups: dict[tuple[int, int, int], list[tuple[int, int, str, float]]] = {}
    flat = []
    for index, (raw, raw_score) in enumerate(zip(texts, scores)):
        word = str(raw).strip()
        try:
            score = float(raw_score)
        except (ValueError, TypeError):
            continue
        if not word or not math.isfinite(score) or score < threshold:
            continue
        flat.append((word, score))
        if structured:
            try:
                block = int(data["block_num"][index])
                paragraph = int(data["par_num"][index])
                line = int(data["line_num"][index])
                left = int(data["left"][index])
                top = int(data["top"][index])
            except (ValueError, TypeError, IndexError, KeyError):
                structured = False
                continue
            groups.setdefault((block, paragraph, line), []).append((left, top, word, score))
    if not flat:
        return OcrLayout("", 0.0, (), False)
    # Fail closed to the old stable behavior if a partial OCR dictionary lacks
    # usable geometry rather than fabricating line boundaries.
    if not structured or not groups:
        text = " ".join(word for word, _ in flat)
        mean = sum(score for _, score in flat) / len(flat) / 100.0
        return OcrLayout(text, mean, (OcrLine(text, mean, 0, 0),), False)

    lines = []
    for words in groups.values():
        words = sorted(words, key=lambda item: item[0])
        sentence = " ".join(part[2] for part in words)
        confidence = sum(part[3] for part in words) / len(words) / 100.0
        lines.append(OcrLine(sentence, confidence, min(w[0] for w in words), min(w[1] for w in words)))
    lines.sort(key=lambda line: (line.top, line.left))
    speaker_change = len(lines) >= 2 and all(_SPEAKER.match(line.text) for line in lines)
    # ' / ' is a stable *textual* separator retained by the existing whitespace
    # normalizer and visible to the local MT model. We do not split into
    # multiple TV events, which would skip the first speaker in a fast scene.
    text = (" / " if speaker_change else " ").join(line.text for line in lines)
    confidence = sum(score for _, score in flat) / len(flat) / 100.0
    return OcrLayout(text, confidence, tuple(lines), speaker_change)
