"""Per-game OCR and translation preferences, independent of game script data.

Stores no copyrighted game dialogue or account credentials. JSON files are
saved under LOCALAPPDATA, named by a digest of the case-folded game name to
avoid unsafe Windows filename characters and path traversal.
"""
from __future__ import annotations
from dataclasses import asdict, fields
import hashlib
import json
from pathlib import Path
import re

from .capture import CaptureRegion
from .settings import AppSettings
from .contracts import normalized


class GameProfileStore:
    def __init__(self, folder: Path):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _name(name: str) -> str:
        value = normalized(name)
        if not value or len(value) > 120 or any(ord(char) < 32 for char in value):
            raise ValueError('Geçerli bir oyun adı gerekli (en fazla 120 karakter)')
        return value

    def _path(self, game: str) -> Path:
        safe = self._name(game).casefold()
        digest = hashlib.sha256(safe.encode('utf-8')).hexdigest()[:24]
        return self.folder / f'{digest}.json'

    @staticmethod
    def _validated(config: AppSettings) -> AppSettings:
        CaptureRegion(config.region_left, config.region_top,
                      config.region_width, config.region_height)
        if config.backend not in ('memory', 'ctranslate2', 'ollama', 'hybrid'):
            raise ValueError('Geçersiz çeviri motoru')
        if config.model_path_policy not in ('auto', 'custom'):
            raise ValueError('Geçersiz model seçim tercihi')
        if config.translation_device not in ('cpu', 'cuda'):
            raise ValueError('Geçersiz çeviri donanımı')
        if config.translation_workers not in (1, 2):
            raise ValueError('Geçersiz eşzamanlı çeviri sayısı')
        if not 1 <= config.capture_fps <= 20:
            raise ValueError('OCR FPS aralığı 1–20 olmalı')
        if not 1 <= config.port <= 65535:
            raise ValueError('Geçersiz TV bağlantı noktası')
        if len(config.capture_window_title) > 512 or len(config.video_device_name) > 200:
            raise ValueError('Görüntü kaynağı adı çok uzun')
        baseline = (config.window_reference_width, config.window_reference_height)
        if baseline != (0, 0) and not (32 <= baseline[0] <= 7680 and 32 <= baseline[1] <= 4320):
            raise ValueError('Geçersiz pencere kalibrasyon boyutu')
        return config

    def save(self, config: AppSettings) -> Path:
        self._name(config.game)
        self._validated(config)
        target = self._path(config.game)
        # Do not save tokens, credentials, or copied/transcribed game data.
        obj = {'schema': 1, 'settings': asdict(config)}
        tmp = target.with_suffix('.tmp')
        tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding='utf-8')
        tmp.replace(target)
        return target

    def load(self, game: str) -> AppSettings | None:
        target = self._path(game)
        if not target.is_file():
            return None
        if target.stat().st_size > 32_768:
            raise ValueError('Oyun profil dosyası beklenenden büyük')
        data = json.loads(target.read_text(encoding='utf-8'))
        if not isinstance(data, dict) or data.get('schema') != 1:
            raise ValueError('Desteklenmeyen oyun profil sürümü')
        settings = data.get('settings')
        expected = {item.name for item in fields(AppSettings)}
        if not isinstance(settings, dict) or not set(settings).issubset(expected):
            raise ValueError('Geçersiz oyun profil alanları')
        config = AppSettings(**settings)
        if config.game.casefold() != self._name(game).casefold():
            raise ValueError('Oyun profil kimliği eşleşmiyor')
        return self._validated(config)

    def names(self) -> list[str]:
        valid = []
        for target in self.folder.glob('*.json'):
            try:
                if target.stat().st_size > 32768:
                    continue
                raw = json.loads(target.read_text(encoding='utf-8'))
                game = raw['settings']['game']
                if self._path(game).name == target.name and self.load(game) is not None:
                    valid.append(game)
            except (KeyError, TypeError, ValueError, OSError):
                continue
        return sorted(set(valid), key=str.casefold)

    def delete(self, game: str) -> None:
        self._path(game).unlink(missing_ok=True)
