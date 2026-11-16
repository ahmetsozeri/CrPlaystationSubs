"""Minimal local configuration stored in the Windows user profile."""
from dataclasses import asdict, dataclass
from pathlib import Path
import json
import os
import sys

@dataclass
class AppSettings:
    game: str = "default"
    region_left: int = 350
    region_top: int = 700
    region_width: int = 1100
    region_height: int = 160
    capture_fps: float = 12
    translation_workers: int = 2  # fast dialogue; bounded to 1 or 2
    capture_window_title: str = ""  # optional visible Windows Remote Play window
    window_reference_width: int = 0  # calibrated client width; 0 means fixed coordinates
    window_reference_height: int = 0  # calibrated client height; 0 means fixed coordinates
    video_device_name: str = ""  # optional FFmpeg DirectShow video input
    backend: str = "memory"  # memory, ctranslate2, ollama, hybrid
    model_dir: str = ""
    # auto: portable EXE always uses its own bundled model, including when
    # migrating old settings from the builder's PC. custom: never silently
    # switch to bundled weights if a user-selected model is missing.
    model_path_policy: str = "auto"  # auto | custom
    translation_device: str = "cpu"  # cpu default reserves GPU for optional Qwen; cuda opt-in
    ollama_model: str = "qwen3:1.7b"
    port: int = 8787


def data_dir() -> Path:
    base = os.environ.get("LOCALAPPDATA") or str(Path.home() / ".local" / "share")
    path = Path(base) / "CrPlaystationSubs"
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_settings() -> AppSettings:
    path = data_dir() / "settings.json"
    from .model_bundle import packaged_dir, resolve_model_dir
    if not path.exists():
        settings = AppSettings()
        packaged = packaged_dir()
        if packaged is not None and (packaged / "model.bin").is_file():
            settings.backend = "ctranslate2"
            settings.model_dir = str(packaged)
        return settings
    try:
        vals = json.loads(path.read_text(encoding="utf-8"))
        settings = AppSettings(**{k: v for k, v in vals.items() if k in AppSettings.__dataclass_fields__})
        if settings.model_path_policy not in ('auto', 'custom'):
            raise ValueError('Invalid persisted model path policy')
        if settings.backend in ("ctranslate2", "hybrid"):
            if getattr(sys, 'frozen', False) and settings.model_path_policy == 'auto':
                # Legacy settings contained an absolute builder-PC model path.
                # Auto mode intentionally migrates even if the bundle was lost:
                # missing weights must fail clearly, never use stale user files.
                from .model_bundle import MODEL_SUBDIR
                settings.model_dir = str(Path(sys.executable).resolve().parent / MODEL_SUBDIR)
            else:
                resolved = resolve_model_dir(settings.model_dir)
                if (resolved / "model.bin").is_file():
                    settings.model_dir = str(resolved)
        return settings
    except (ValueError, TypeError):
        return AppSettings()


def save_settings(settings: AppSettings):
    path = data_dir() / "settings.json"
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(asdict(settings), ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)
