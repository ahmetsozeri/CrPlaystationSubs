"""Local integrity manifest for a Windows EXE + Android TV APK delivery.

This does NOT claim that a PS5 stream, the target HDMI compositor or a Marian
model actually worked. A bundle is a collection of bytes, not product proof.

Build-time verification consumes *fresh* native test reports already produced by
the Windows build scripts, and checks that the real APK is a valid ZIP with
AndroidManifest.xml and at least one classes.dex. Signature verification is
performed separately by Android SDK apksigner in the Windows script.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import hashlib
import json
import os
import re
import zipfile

APP = 'CrPlaystationSubs'
from . import __version__
SCHEMA = 1
MAX_FILES = 10_000
MAX_JSON_BYTES = 16 * 1024 * 1024
_SKIP = frozenset(('DELIVERY_BUNDLE.json', 'BUILD_REPORT.json', 'DELIVERY_BUNDLE.json.tmp'))
_HASH = re.compile(r'^[0-9a-f]{64}$')


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def _json(path: Path) -> dict:
    if not path.is_file() or path.stat().st_size > MAX_JSON_BYTES:
        raise ValueError('Missing or excessive acceptance report: ' + path.name)
    data = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(data, dict):
        raise ValueError('Acceptance report must be a JSON object')
    return data


def _real_file(path: Path, root: Path) -> bool:
    """Reject links outside the bundle and directory/unsupported files."""
    if not path.is_file() or path.is_symlink():
        return False
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError:
        return False
    return True


def _files(directory: Path) -> dict[str, Path]:
    if not directory.is_dir():
        raise ValueError('Windows release folder is absent')
    files: dict[str, Path] = {}
    for path in directory.rglob('*'):
        if path.is_symlink():
            raise ValueError('Release bundle must not contain symbolic links: ' + path.name)
        if not path.is_file():
            continue
        relative = path.relative_to(directory).as_posix()
        if '..' in Path(relative).parts or '\\' in relative:
            raise ValueError('Unsafe path in release folder')
        if relative not in _SKIP:
            files[relative] = path
            if len(files) > MAX_FILES:
                raise ValueError('Release contains an excessive number of files')
    return dict(sorted(files.items()))


def check_apk(apk: Path) -> dict:
    """Validate required untrusted APK ZIP entries; signature is a separate gate."""
    if not apk.is_file() or apk.stat().st_size < 100:
        raise ValueError('APK missing or unreasonably small')
    with zipfile.ZipFile(apk) as z:
        if z.testzip() is not None:
            raise ValueError('APK ZIP CRC failure')
        names = z.namelist()
        if len(names) != len(set(names)):
            raise ValueError('APK contains ambiguous duplicate ZIP paths')
        if any(name.startswith('/') or '..' in Path(name).parts or '\\' in name
               for name in names):
            raise ValueError('APK contains an unsafe ZIP path')
        has_manifest = 'AndroidManifest.xml' in names
        dex = sorted(name for name in names if re.fullmatch(r'classes(?:\d+)?\.dex', name))
        if not has_manifest or not dex:
            raise ValueError('APK missing Android manifest or Java bytecode')
        # A ZIP with these entries is not necessarily a usable Android APK.
        return {'zip_crc_passed': True, 'has_manifest': True,
                'dex_files': len(dex), 'signature_verified': False}


def check_reports(directory: Path, *, require_neural: bool = True) -> dict:
    app = directory / APP
    binary = _json(app / 'BINARY_SELFTEST.json')
    neural = _json(app / 'NEURAL_BINARY_SELFTEST.json') if require_neural else None
    pipeline = _json(app / 'PIPELINE_BINARY_SELFTEST.json') if require_neural else None
    window = _json(app / 'WINDOW_CAPTURE_BINARY_SELFTEST.json') if require_neural else None
    ocr = (binary.get('status') == 'passed' and binary.get('frozen_windows_binary') is True
           and binary.get('ocr_synthetic_sample_confirmed') is True
           and binary.get('runtime_modules_present') is True
           and binary.get('bundled_tessdata_present') is True)
    if not ocr:
        raise ValueError('Native EXE OCR acceptance was not confirmed')
    if neural is not None and not (
        neural.get('status') == 'passed' and
        neural.get('native_windows_binary') is True and
        neural.get('model_smoke_confirmed') is True and
        neural.get('packaged_model_verified') is True and
        neural.get('test_injected') is False and
        type(neural.get('sample_count')) is int and neural['sample_count'] >= 2
    ):
        raise ValueError('Native EXE neural acceptance was not confirmed')
    # Real CT2 inference alone is insufficient to deliver Turkish captions.
    # The frozen release must also pass through CaptionEngine, localhost PIN
    # pairing, real long-poll and an accepted latest-caption HTTP receipt.
    if pipeline is not None and not (
        pipeline.get('status') == 'passed' and
        pipeline.get('native_windows_binary') is True and
        pipeline.get('model_injected') is False and
        pipeline.get('packaged_model_verified') is True and
        pipeline.get('authenticated_http_pairing') is True and
        pipeline.get('native_ocr_read_confirmed') is True and
        type(pipeline.get('ocr_to_neural_show_events')) is int and
        pipeline['ocr_to_neural_show_events'] >= 1 and
        type(pipeline.get('ocr_elapsed_ms')) is int and
        pipeline['ocr_elapsed_ms'] >= 0 and
        pipeline.get('product_ready') is False and
        pipeline.get('realtime_deadline_ms') == 1600 and
        type(pipeline.get('realtime_trials')) is int and pipeline['realtime_trials'] == 3 and
        type(pipeline.get('realtime_shown')) is int and 0 <= pipeline['realtime_shown'] <= 3 and
        isinstance(pipeline.get('realtime_latencies_ms'), list) and
        len(pipeline['realtime_latencies_ms']) == 3 and
        all(x is None or (type(x) is int and 0 <= x <= 1600) for x in pipeline['realtime_latencies_ms']) and
        pipeline.get('realtime_engine_candidate') is (pipeline['realtime_shown'] == 3) and
        type(pipeline.get('translated_show_events')) is int and
        pipeline['translated_show_events'] >= 3 and
        type(pipeline.get('accepted_tv_receipts')) is int and
        pipeline['accepted_tv_receipts'] >= 3
    ):
        raise ValueError('Native EXE neural/LAN pipeline acceptance was not confirmed')
    # MP4 replay cannot prove live Windows visible-window ImageGrab. Reject
    # any native release that skipped the actual HWND OCR / occlusion test.
    if window is not None and not (
        window.get('schema') == 1 and
        window.get('status') == 'passed' and
        window.get('host') == 'real-windows-visible-desktop' and
        window.get('real_visible_windows_pixels_tested') is True and
        window.get('real_win32_occlusion_rejection') is True and
        window.get('real_bundled_neural_translation') is True and
        window.get('sample_count') == 2 and
        isinstance(window.get('samples'), list) and len(window['samples']) == 2 and
        all(isinstance(x, dict) and x.get('show_event_observed') is True and
            isinstance(x.get('ocr'), str) and bool(x['ocr']) and
            isinstance(x.get('turkish'), str) and bool(x['turkish'])
            for x in window['samples']) and
        window.get('product_ready') is False and
        window.get('real_ps5_tested') is False and
        window.get('remote_play_video_verified') is False and
        window.get('onvo_external_hdmi_tested') is False
    ):
        raise ValueError('Real Win32 visible-window OCR/MarianMT/occlusion acceptance was not confirmed')
    return {'native_exe_ocr_report_passed': True,
            'native_exe_neural_report_passed': neural is not None,
            'native_exe_pipeline_report_passed': pipeline is not None,
            'native_visible_window_capture_report_passed': window is not None,
            'requires_neural': require_neural}


def create_bundle_report(directory: Path, *, require_neural: bool = True,
                         android_signature_verified: bool = False,
                         android_identity_verified: bool = False) -> dict:
    """Only Windows build script may call with verified Android SDK signature.

    The boolean is supplied by the caller after apksigner exits successfully;
    it is recorded as a claim, not independently proven by Python's ZIP tools.
    """
    directory = Path(directory).resolve()
    exe = directory / APP / (APP + '.exe')
    apk = directory / 'CrPlaystationSubs_TV_debug.apk'
    if not _real_file(exe, directory) or not _real_file(apk, directory):
        raise ValueError('Real EXE and Android APK are required')
    reports = check_reports(directory, require_neural=require_neural)
    apk_info = check_apk(apk)
    assets = _files(directory)
    names = set(assets)
    for required in (f'{APP}/{APP}.exe', 'CrPlaystationSubs_TV_debug.apk',
                     f'{APP}/BINARY_SELFTEST.json', f'{APP}/LICENSE',
                     f'{APP}/THIRD_PARTY_README.md'):
        if required not in names:
            raise ValueError('Missing distribution requirement: ' + required)
    if require_neural and f'{APP}/NEURAL_BINARY_SELFTEST.json' not in names:
        raise ValueError('Neural acceptance report missing')
    if require_neural and f'{APP}/WINDOW_CAPTURE_BINARY_SELFTEST.json' not in names:
        raise ValueError('Real Win32 desktop capture acceptance report missing')
    if require_neural and f'{APP}/PIPELINE_BINARY_SELFTEST.json' not in names:
        raise ValueError('Native neural-to-LAN acceptance report missing')
    if require_neural:
        from .model_bundle import MODEL_SUBDIR, verify_model_manifest
        expected_model = directory / APP / MODEL_SUBDIR
        verify_model_manifest(expected_model)
        for filename in ('model.bin', 'MODEL_NOTICE.txt', 'MODEL_SHA256.json'):
            if f'{APP}/{MODEL_SUBDIR.as_posix()}/{filename}' not in names:
                raise ValueError('Portable neural model file missing: ' + filename)
    items = [{'path': relative, 'size': path.stat().st_size, 'sha256': sha256(path)}
             for relative, path in assets.items()]
    return {'schema': SCHEMA, 'app': APP, 'version': __version__,
            'status': 'build_artifacts_verified' if android_signature_verified and android_identity_verified and require_neural
            else 'development_artifacts_only',
            'files': items,
            'file_count': len(items),
            'exe_sha256': sha256(exe), 'apk_sha256': sha256(apk),
            'native_reports': reports,
            'apk_evidence': {**apk_info, 'signature_verified': android_signature_verified,
                             'source_identity_verified': android_identity_verified},
            'real_ps5_session_confirmed': False, 'onvo_hdmi_overlay_confirmed': False,
            'real_playback_latency_confirmed': False, 'product_ready': False,
            'warnings': ['Build artifacts are not physical PS5/ONVO acceptance.',
                         'The build driver must verify APK signature using Android SDK apksigner.']}


def save_bundle_report(target: Path, report: dict) -> None:
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_name(target.name + '.tmp')
    temp.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    os.replace(temp, target)


def verify_bundle_report(directory: Path, *, report_name='DELIVERY_BUNDLE.json') -> bool:
    """Verify every file's checksum; rejects added, missing and modified files."""
    directory = Path(directory).resolve()
    report = _json(directory / report_name)
    if (report.get('schema') != SCHEMA or report.get('app') != APP or
            report.get('version') != __version__ or report.get('product_ready') is not False):
        raise ValueError('Invalid distribution manifest metadata')
    if report.get('status') == 'build_artifacts_verified' and not (
            isinstance(report.get('apk_evidence'), dict) and
            report['apk_evidence'].get('signature_verified') is True and
            report['apk_evidence'].get('source_identity_verified') is True and
            isinstance(report.get('native_reports'), dict) and
            report['native_reports'].get('native_exe_neural_report_passed') is True and
            report['native_reports'].get('native_exe_pipeline_report_passed') is True and
            report['native_reports'].get('native_visible_window_capture_report_passed') is True):
        raise ValueError('Native APK identity/signature or neural report evidence incomplete')
    expected = report.get('files')
    if not isinstance(expected, list) or not expected or len(expected) > MAX_FILES:
        raise ValueError('Invalid file table')
    files = _files(directory)
    seen = set()
    for row in expected:
        if not isinstance(row, dict):
            raise ValueError('Invalid manifest entry')
        rel, size, digest = row.get('path'), row.get('size'), row.get('sha256')
        if not isinstance(rel, str) or rel in seen or rel not in files:
            raise ValueError('Missing or duplicate distribution file')
        if not isinstance(size, int) or type(size) is bool or not isinstance(digest, str) or not _HASH.fullmatch(digest):
            raise ValueError('Invalid distribution file metadata')
        seen.add(rel)
        if files[rel].stat().st_size != size or sha256(files[rel]) != digest:
            raise ValueError('Altered distribution file: ' + rel)
    if set(files) != seen:
        raise ValueError('Unlisted file in release bundle')
    if report.get('exe_sha256') != sha256(directory / APP / (APP+'.exe')):
        raise ValueError('EXE hash differs from bundle manifest')
    if report.get('apk_sha256') != sha256(directory / 'CrPlaystationSubs_TV_debug.apk'):
        raise ValueError('APK hash differs from bundle manifest')
    return True
