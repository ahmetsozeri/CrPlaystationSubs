"""Executable smoke test independent of the UI and any PlayStation console.

Run through the *frozen* Windows EXE after PyInstaller finishes. A generated
JSON report lets the build step distinguish a real working OCR executable from
an EXE file which merely exists. It never screenshots a game, contacts PSN or
requires a cloud translation service. This is not physical product acceptance.
"""
from __future__ import annotations

from pathlib import Path
import importlib.util
import json
import subprocess
import sys

from .acceptance import synthetic_ocr_gate
from .runtime import bundled_executable, bundled_tessdata

MANDATORY_MODULES = ('PIL', 'pytesseract', 'ctranslate2', 'transformers',
                     'sentencepiece', 'sacremoses')


def inspect_dependencies():
    return {name: bool(importlib.util.find_spec(name)) for name in MANDATORY_MODULES}


def run_selftest(*, dependencies=None, ocr_gate=None, executable_lookup=None,
                 tessdata_lookup=None, frozen=None, probe=None) -> dict:
    """Return explicit binary acceptance evidence without assuming a neural model.

    Every real use of this function probes Tesseract on an original sample and
    makes a bounded local '--version' subprocess call. Unit tests can inject
    results to test blocker handling and error paths; injected tests never
    constitute frozen-Windows evidence.
    """
    import sys as _sys
    deps = dependencies if dependencies is not None else inspect_dependencies()
    frozen_mode = bool(getattr(_sys, 'frozen', False)) if frozen is None else frozen
    find_exe = executable_lookup or bundled_executable
    find_data = tessdata_lookup or bundled_tessdata
    exe = find_exe('tesseract')
    tessdata = find_data()
    version = ''
    if exe:
        try:
            command = probe or (lambda cmd: subprocess.run(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, timeout=5, check=True).stdout)
            version = str(command([str(exe), '--version'])).splitlines()[0][:120]
        except (OSError, subprocess.SubprocessError, ValueError, IndexError):
            version = ''
    gate = (ocr_gate or synthetic_ocr_gate)()
    missing = sorted(name for name in MANDATORY_MODULES if not deps.get(name, False))
    errors = []
    if missing: errors.append('missing_runtime_modules: ' + ', '.join(missing))
    if not exe or not version: errors.append('tesseract_binary_unavailable')
    if gate.status != 'confirmed': errors.append('ocr_smoke_failed: ' + gate.detail[:160])
    # A source/dev test may omit bundled tessdata, but a native EXE intended for
    # portable distribution must include the English recognition data itself.
    if frozen_mode and tessdata is None: errors.append('portable_english_tessdata_missing')
    return {
        'schema': 1, 'app': 'CrPlaystationSubs',
        'frozen_windows_binary': bool(frozen_mode and _sys.platform == 'win32'),
        'runtime_modules_present': not missing,
        'ocr_synthetic_sample_confirmed': gate.status == 'confirmed',
        'tesseract_version': version,
        'bundled_tessdata_present': tessdata is not None,
        'status': 'passed' if not errors else 'blocked',
        'errors': errors,
        'real_ps5_video_tested': False,
        'real_neural_en_tr_inference_tested': False,
        'onvo_hdmi_overlay_tested': False,
        'product_ready': False,
    }


def write_selftest_report(destination: str | Path, *, test_runner=None) -> int:
    """Always emit a diagnostic file, including if a dependency crashes.

    PyInstaller --windowed has no standard stdout/stderr. A file is the only
    reliable diagnostic channel for an unattended Windows build.
    """
    target = Path(destination).expanduser().resolve()
    try:
        report = (test_runner or run_selftest)()
    except Exception as exc:
        report = {'schema':1,'app':'CrPlaystationSubs','status':'blocked',
                  'errors':['selftest_exception: ' + type(exc).__name__ + ': ' + str(exc)[:140]],
                  'product_ready':False}
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + '.tmp')
    temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(target)
    return 0 if report.get('status') == 'passed' else 2


def run_neural_selftest(*, model_factory=None, settings=None, frozen=None,
                        require_bundled=False, packaged_locator=None) -> dict:
    """Two real EN->TR sentences through the *packaged* MarianMT backend.

    This must run INSIDE the compiled EXE, not merely in the source install
    venv. Test-double injection is labelled so host mocks cannot become build
    acceptance evidence. It never accesses PSN, remote AI, or user game data.
    """
    from .settings import load_settings
    from .translation import CTranslate2Translator
    from time import monotonic
    import sys as _sys
    settings = settings or load_settings()
    injected = model_factory is not None
    native = bool(getattr(_sys, 'frozen', False) and _sys.platform == 'win32') if frozen is None else bool(frozen)
    report = {'schema': 1, 'app': 'CrPlaystationSubs',
              'status': 'blocked', 'backend': settings.backend,
              'packaged_model_verified': False,
              'native_windows_binary': native, 'test_injected': injected,
              'model_smoke_confirmed': False, 'product_ready': False,
              'real_ps5_video_tested': False, 'onvo_hdmi_overlay_tested': False}
    # Release acceptance is intentionally independent of the last user's
    # chosen runtime backend. Existing LOCALAPPDATA settings can say "memory"
    # or "ollama" even after a valid MarianMT model is bundled beside EXE.
    # We must prove the packaged model itself, not fail (or falsely pass)
    # because of unrelated preferences on the build machine.
    if not require_bundled and settings.backend not in ('ctranslate2', 'hybrid'):
        report['reason'] = 'CT2 model is not configured; source installer must pass before EXE packaging'
        return report
    if require_bundled:
        from .model_bundle import packaged_dir, verify_model_manifest
        bundle = (packaged_locator or packaged_dir)()
        if bundle is None:
            report['reason'] = 'Portable EXE does not contain a local MarianMT model'
            return report
        try:
            verify_model_manifest(bundle)
        except (OSError, ValueError, RuntimeError) as exc:
            report['reason'] = 'Portable MarianMT bundle invalid: ' + str(exc)[:170]
            return report
        model_dir = str(bundle)
        # CPU is the portability baseline: the builder's CUDA preference must
        # not require a CUDA DLL on a different Windows/CPU-only destination.
        effective_device = 'cpu'
        report['model_origin'] = 'verified_bundled_model'
    else:
        model_dir = settings.model_dir
        effective_device = settings.translation_device
        report['model_origin'] = 'configured_local_model'
    report['tested_device'] = effective_device
    start = monotonic()
    try:
        factory = model_factory or CTranslate2Translator
        backend = factory(model_dir, device=effective_device)
        report['model_load_ms'] = max(0, round((monotonic() - start) * 1000))
        checks = (
            ('Where are you going?', ('nereye', 'nerey'), ('gid', 'git')),
            ('Thank you.', ('teşekkür', 'sağ ol', 'sağol', 'minnet'), ()),
        )
        outputs = []
        inference_ms = []
        for english, main_cues, secondary_cues in checks:
            inference_started = monotonic()
            translated = backend.translate(english)
            inference_ms.append(max(0, round((monotonic() - inference_started) * 1000)))
            clean = ' '.join((translated or '').casefold().split())
            if (not clean or clean == english.casefold() or len(clean) > 180 or
                not any(cue in clean for cue in main_cues) or
                (secondary_cues and not any(cue in clean for cue in secondary_cues))):
                raise RuntimeError('Real MarianMT Turkish semantic smoke failed for: ' + english)
            outputs.append(translated)
        report['elapsed_ms'] = max(0, round((monotonic() - start) * 1000))
        report['sample_count'] = len(outputs)
        report['inference_ms'] = inference_ms
        report['inference_p50_ms'] = sorted(inference_ms)[(len(inference_ms) - 1) // 2]
        report['inference_p95_ms'] = sorted(inference_ms)[
            min(len(inference_ms) - 1, (len(inference_ms) * 95 + 99) // 100 - 1)]
        # Build-CPU observations for two short phrases only; not PS5->TV latency.
        report['status'] = 'passed' if native and not injected else 'host_fixture_only'
        report['model_smoke_confirmed'] = bool(native and not injected)
        report['packaged_model_verified'] = bool(require_bundled and native and not injected)
    except Exception as exc:
        report['reason'] = type(exc).__name__ + ': ' + str(exc)[:220]
        report['elapsed_ms'] = max(0, round((monotonic() - start) * 1000))
    return report


def write_neural_selftest_report(destination: str | Path, *, test_runner=None,
                                 require_bundled=False) -> int:
    """Atomically record genuine binary model acceptance or a clear blocker."""
    target = Path(destination).expanduser().resolve()
    try:
        report = (test_runner or (lambda: run_neural_selftest(
            require_bundled=require_bundled)))()
    except Exception as exc:
        report = {'schema': 1, 'status': 'blocked',
                  'reason': type(exc).__name__ + ': ' + str(exc)[:180],
                  'model_smoke_confirmed': False, 'product_ready': False}
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + '.tmp')
    temporary.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    temporary.replace(target)
    return 0 if report.get('status') == 'passed' and report.get('model_smoke_confirmed') else 2
