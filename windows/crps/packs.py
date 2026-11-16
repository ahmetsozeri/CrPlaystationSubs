"""Independent local game subtitle pack importer.

Only user-supplied, rights-cleared material. No shipped game scripts,
third-party subtitle databases or network calls. Pack translations are stored
in a table separate from user corrections and machine-generated cache.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
import html
import json
from pathlib import Path
import re
from typing import Iterator

from .contracts import normalized

MAX_SOURCE_BYTES = 30 * 1024 * 1024
MAX_ENTRIES = 250_000
MAX_TEXT_CHARS = 1200
_EN_FIELDS = ('english', 'en', 'source', 'original', 'ingilizce')
_TR_FIELDS = ('turkish', 'tr', 'translation', 'target', 'turkce', 'türkçe')
_TIMING = re.compile(r'(?:\d\d:)?\d\d:\d\d[.,]\d{3}\s*-->\s*(?:\d\d:)?\d\d:\d\d[.,]\d{3}')
_INLINE_TAG = re.compile(r'<[^>]{1,200}>')


@dataclass(frozen=True)
class PackEntry:
    english: str
    turkish: str | None = None


def _field(row: dict, names: tuple[str, ...]) -> str | None:
    clean = {str(key).strip().casefold(): val for key, val in row.items()}
    for name in names:
        if name in clean and clean[name] is not None:
            return str(clean[name])
    return None


def _clean(text: str) -> str:
    text = normalized(text)
    if len(text) > MAX_TEXT_CHARS:
        raise ValueError(f'Subtitle line exceeds {MAX_TEXT_CHARS} characters')
    return text


def _from_csv(path: Path) -> Iterator[PackEntry]:
    with path.open('r', encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t' if path.suffix.lower() == '.tsv' else ',')
        if not reader.fieldnames or not any(x.casefold().strip() in _EN_FIELDS for x in reader.fieldnames):
            raise ValueError('CSV/TSV must include an english, en, or source header')
        for row in reader:
            en = _field(row, _EN_FIELDS)
            tr = _field(row, _TR_FIELDS)
            if en is not None:
                yield PackEntry(en, tr)


def _from_json(path: Path) -> Iterator[PackEntry]:
    obj = json.loads(path.read_text(encoding='utf-8-sig'))
    if isinstance(obj, dict) and isinstance(obj.get('entries'), list):
        obj = obj['entries']
    if isinstance(obj, dict):
        for en, tr in obj.items():
            if not isinstance(en, str) or not isinstance(tr, str):
                raise ValueError('JSON mapping must contain string source and target values')
            yield PackEntry(en, tr)
    elif isinstance(obj, list):
        for row in obj:
            if not isinstance(row, dict):
                raise ValueError('JSON entries must be objects with english/turkish keys')
            en = _field(row, _EN_FIELDS)
            if en is None:
                raise ValueError('JSON entry missing English text')
            yield PackEntry(en, _field(row, _TR_FIELDS))
    else:
        raise ValueError('JSON must be an object, an entries array, or an array of objects')


def _subtitle_blocks(text: str, is_vtt: bool) -> Iterator[PackEntry]:
    for block in re.split(r'\n\s*\n', text.replace('\r\n', '\n').replace('\r', '\n')):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if not lines: continue
        if lines[0].startswith(('WEBVTT', 'NOTE', 'STYLE', 'REGION')): continue
        timing_at = next((i for i, line in enumerate(lines) if '-->' in line), -1)
        if timing_at < 0: continue
        timing = lines[timing_at].replace('.', ',')
        if not _TIMING.search(timing): continue
        dialogue = lines[timing_at+1:]
        if not dialogue: continue
        # Convert subtitle styling to plain text, but do not interpret HTML in
        # user-provided CSV/JSON or game text data.
        raw = ' '.join(_INLINE_TAG.sub('', line) for line in dialogue)
        en = _clean(html.unescape(raw))
        if en: yield PackEntry(en)


def read_entries(path: str | Path) -> Iterator[PackEntry]:
    source = Path(path)
    if not source.is_file():
        raise FileNotFoundError(source)
    if source.stat().st_size > MAX_SOURCE_BYTES:
        raise ValueError('Input file is too large (limit: 30 MB)')
    suffix = source.suffix.lower()
    if suffix in ('.csv', '.tsv'):
        rows = _from_csv(source)
    elif suffix == '.json':
        rows = _from_json(source)
    elif suffix in ('.srt', '.vtt'):
        rows = _subtitle_blocks(source.read_text(encoding='utf-8-sig'), suffix == '.vtt')
    elif suffix == '.txt':
        rows = (PackEntry(line) for line in source.read_text(encoding='utf-8-sig').splitlines())
    else:
        raise ValueError('Supported formats: .csv, .tsv, .json, .srt, .vtt, .txt')
    for index, row in enumerate(rows, 1):
        if index > MAX_ENTRIES:
            raise ValueError(f'Too many subtitle records (limit: {MAX_ENTRIES})')
        en = _clean(row.english)
        tr = _clean(row.turkish) if row.turkish is not None else None
        if en:
            yield PackEntry(en, tr or None)
