"""Local-only, evidence-based Windows readiness diagnostics.

Never calls a public server and never pretends a dependency is ready because
its *integration code* exists. Checks performed before the user presses Start.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
import importlib.util
import json
import os
from pathlib import Path
import shutil
import sys
from urllib.request import urlopen


@dataclass(frozen=True)
class Probe:
    item: str
    status: str  # ready | optional | blocked
    detail: str
    action: str = ""

    def as_dict(self):
        return asdict(self)


def check_model_assets(path: str) -> Probe:
    if not path or not path.strip():
        return Probe("MarianMT modeli", "blocked", "Model klasörü seçilmedi",
                     "Çevrimdışı modeli kur komutunu çalıştır")
    folder = Path(path).expanduser()
    required = ("model.bin", "config.json", "source_config.json",
                "tokenizer_config.json", "source.spm", "target.spm", "vocab.json")
    missing = [filename for filename in required if not (folder / filename).is_file()]
    if missing:
        return Probe("MarianMT modeli", "blocked", "Eksik model dosyaları: " + ", ".join(missing),
                     "Windows model yükleyicisiyle doğrulanmış model oluştur")
    try:
        ct2_cfg = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        hf_cfg = json.loads((folder / "source_config.json").read_text(encoding="utf-8"))
        if not isinstance(ct2_cfg, dict) or ct2_cfg.get("model_type") == "marian":
            raise ValueError("native CT2 config missing or overwritten by Hugging Face config")
        if hf_cfg.get("model_type") != "marian":
            raise ValueError("source_config model_type is not marian")
        if (folder / "model.bin").stat().st_size < 1_000_000:
            raise ValueError("model.bin unexpectedly small")
    except (OSError, ValueError, TypeError) as exc:
        return Probe("MarianMT modeli", "blocked", f"Model doğrulanamadı: {exc}",
                     "Modeli yeniden kur")
    return Probe("MarianMT modeli", "ready", "Model dosyaları ve kimliği temel kontrolden geçti; gerçek çeviri ayrıca sınanmalı")


def _local_ollama(model: str, timeout_s: float = .7) -> Probe:
    try:
        with urlopen("http://127.0.0.1:11434/api/tags", timeout=timeout_s) as response:
            if response.status != 200:
                raise OSError(f"HTTP {response.status}")
            doc = json.loads(response.read(65536))
        names = [item.get("name", "") for item in doc.get("models", []) if isinstance(item, dict)]
        if model not in names and not any(name.split(":")[0] == model and ":" not in model for name in names):
            return Probe("Yerel Qwen / Ollama", "blocked", "Servis açık fakat seçilen model yok: " + model,
                         f"ollama pull {model} (ilk kurulumda internet gerekir)")
        return Probe("Yerel Qwen / Ollama", "ready", "127.0.0.1:11434 erişiliyor, model listede var; çıkarım henüz sınanmadı")
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return Probe("Yerel Qwen / Ollama", "blocked", "Yerel Ollama kullanılamıyor: " + str(exc)[:100],
                     "Ollama'yı kur, çalıştır ve seçilen modeli indir")


def evaluate(settings, *, platform: str | None = None,
             module_available=None, executable_available=None,
             ollama_probe=None, window_titles=None):
    """Composable checks, allowing tests to inject fake OS/dependency responses."""
    platform = platform or sys.platform
    module_available = module_available or (lambda name: importlib.util.find_spec(name) is not None)
    if executable_available is None:
        from .runtime import bundled_executable
        executable_available = lambda name: bundled_executable(name) is not None
    ollama_probe = ollama_probe or _local_ollama
    results = []
    if platform.startswith("win"):
        results.append(Probe("Windows ortamı", "ready", "Windows işletim sistemi"))
    else:
        results.append(Probe("Windows ortamı", "optional",
                             "Bu ortam Windows değil; gerçek Windows EXE kabul testi yapılamaz"))
    for package, title in (("PIL", "Pillow"), ("pytesseract", "Python OCR köprüsü")):
        results.append(Probe(title, "ready" if module_available(package) else "blocked",
                             "Python paketi bulundu" if module_available(package) else "Python paketi eksik",
                             "pip install -r requirements-ocr.txt"))
    results.append(Probe("Tesseract OCR", "ready" if executable_available("tesseract") else "blocked",
                         "OCR çalıştırıcısı PATH içinde" if executable_available("tesseract") else "tesseract.exe PATH içinde yok",
                         "Tesseract OCR ve eng dil modelini kur"))
    results.append(Probe("FFmpeg video testleri", "ready" if executable_available("ffmpeg") else "optional",
                         "FFmpeg PATH içinde" if executable_available("ffmpeg") else "FFmpeg yok; video-dosya testleri yapılamaz"))
    if settings.backend in ("ctranslate2", "hybrid"):
        if getattr(settings,'translation_device','cpu') not in ('cpu','cuda'):
            results.append(Probe('MarianMT donanımı','blocked','Bilinmeyen device seçimi'))
        if getattr(settings,'translation_device','cpu') == 'cuda':
            results.append(Probe('MarianMT CUDA','optional',
                                 'CUDA 12 ve uyumlu NVIDIA sürücü/kütüphaneleri gerekli; yalnız gerçek çıkarımla doğrulanabilir'))
        from .model_bundle import resolve_model_dir
        results.append(check_model_assets(str(resolve_model_dir(settings.model_dir))))
        for package in ("ctranslate2", "transformers", "sentencepiece"):
            found = module_available(package)
            results.append(Probe(f"Çeviri bağımlılığı: {package}", "ready" if found else "blocked",
                                 "Python paketi bulundu" if found else "Python paketi eksik",
                                 "pip install -r requirements-model.txt"))
    if settings.backend in ("ollama", "hybrid"):
        results.append(ollama_probe(settings.ollama_model))
    if settings.backend == "memory":
        results.append(Probe("Çeviri modu", "optional",
                             "Yalnız elle kaydedilmiş veya lisanslı paket çevirileri gösterilir"))
    # A *visible, external* viewer is a supported input source, but do not
    # confuse it with an embedded PS5 protocol receiver or a tested image.
    if platform.startswith('win'):
        try:
            from .remote_play_window import candidates
            if window_titles is None:
                from .capture import list_visible_windows
                window_titles = list_visible_windows()
            matches = candidates(window_titles)
            if matches:
                results.append(Probe('Görünür Remote Play penceresi', 'ready',
                    'Eşleşen pencere başlığı: ' + matches[0][:80] +
                    '; oyun görüntüsü ve OCR kalitesi ayrıca sınanmalı',
                    'Windows OCR bölgesi seçimiyle gerçek görüntüyü dene'))
            else:
                results.append(Probe('Görünür Remote Play penceresi', 'blocked',
                    'Görünür Remote Play penceresi bulunamadı',
                    'Remote Play görüntüsünü aç ve pencere seçiciyi çalıştır'))
        except (OSError, RuntimeError) as exc:
            results.append(Probe('Görünür Remote Play penceresi', 'blocked',
                                 'Pencere listesi okunamadı: ' + str(exc)[:100]))
    results.append(Probe("PS5 Remote Play video", "blocked",
                         "Kendi PS5 video alıcımız henüz uygulanmadı; görünür Windows OCR alternatifi ayrıdır"))
    results.append(Probe("Android TV APK", "blocked",
                         "Bu oturumda cihaz üzerinde APK kurulumu ve HDMI overlay doğrulanmadı"))
    return results


def to_report(probes):
    return {"name": "CrPlaystationSubs", "mode": "offline-first",
            "checks": [probe.as_dict() for probe in probes],
            "blocking_components": [p.item for p in probes if p.status == "blocked"]}


@dataclass(frozen=True)
class RealTranslationProof:
    backend: str
    status: str
    source: str
    result: str
    elapsed_ms: int
    detail: str


def prove_offline_translation(settings, *, fast_factory=None, ollama_factory=None,
                              clock=None) -> RealTranslationProof:
    """Execute one *actual* model inference; never substitute test translations.

    Factories are injectable only for tests. Production imports genuine CT2 or
    genuine Ollama adapters. A pass confirms inference exists, not semantic
    accuracy or the speed of a full gameplay session.
    """
    import time
    from .translation import CTranslate2Translator, LocalOllamaTranslator
    fast_factory = fast_factory or CTranslate2Translator
    ollama_factory = ollama_factory or LocalOllamaTranslator
    clock = clock or time.monotonic
    source = "Where is the door?"
    backend = settings.backend
    start = clock()
    if backend == "memory":
        return RealTranslationProof(backend, "not_applicable", source, "", 0,
                                    "Bellek modu nöral çeviri yapmaz")
    if backend not in ("ctranslate2", "hybrid", "ollama"):
        return RealTranslationProof(backend, "blocked", source, "", 0, "Bilinmeyen çeviri motoru")
    try:
        engine = (ollama_factory(settings.ollama_model) if backend == "ollama"
                  else (fast_factory(settings.model_dir,device=settings.translation_device)
                        if fast_factory is CTranslate2Translator else fast_factory(settings.model_dir)))
        actual = engine.translate(source, settings.game)
        elapsed = max(0, round((clock() - start) * 1000))
        if not isinstance(actual, str) or not actual.strip() or actual.casefold().strip() == source.casefold():
            raise RuntimeError("Türkçe çıktı üretilemedi veya kaynak metin aynen geri döndü")
        return RealTranslationProof(backend, "inference_confirmed", source, actual.strip(), elapsed,
                                    "Gerçek model yöntemi çağrıldı; anlam kalitesi ayrıca kontrol edilmeli")
    except Exception as exc:
        return RealTranslationProof(backend, "blocked", source, "",
                                    max(0, round((clock() - start)*1000)),
                                    type(exc).__name__ + ": " + str(exc)[:180])
