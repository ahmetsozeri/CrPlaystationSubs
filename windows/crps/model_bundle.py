"""Portable CT2 MarianMT bundle: copy verified local model into the EXE folder.

A *successful* local model installation is not enough for distributing a
portable Windows app: users on another PC don't have the builder's LOCALAPPDATA.
This module makes the released executable use its own licensed CT2 files.
No weights are downloaded or fabricated here.
"""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
import os
import shutil
import sys
import tempfile

MODEL_SUBDIR = Path('models') / 'marian-ct2'
REQUIRED = ('model.bin', 'config.json', 'source_config.json',
            'tokenizer_config.json', 'vocab.json', 'source.spm',
            'target.spm', 'CRPS_MODEL_SOURCE.json')
OPTIONAL = ('special_tokens_map.json', 'generation_config.json', 'README.md')
# CTranslate2 uses its OWN native token vocabulary, not Hugging Face's
# vocab.json. Converter outputs are architecture/version dependent. Previous
# portable releases omitted them, causing frozen EXE neural load failure:
# "Cannot load the target vocabulary from the model directory".
# Bundled native vocabularies are included in MODEL_SHA256.json.
NATIVE_VOCABULARY = (
    'shared_vocabulary.json', 'source_vocabulary.json', 'target_vocabulary.json',
    'shared_vocabulary.txt', 'source_vocabulary.txt', 'target_vocabulary.txt',
)
MIN_MODEL_BYTES = 1_000_000

NOTICE = '''CrPlaystationSubs — bundled offline translation model

Model: Helsinki-NLP / OPUS-MT, opus-mt-tc-big-en-tr
Source: https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr
License: Creative Commons Attribution 4.0 International (CC BY 4.0)
License terms: https://creativecommons.org/licenses/by/4.0/

Modification: original model weights converted to CTranslate2 INT8 for local
Windows inference. The model is third-party research software; translation
accuracy and fitness are not guaranteed. All inference is offline once the
model has been obtained. Acknowledgment and license must accompany the model
when this distribution is shared.
'''


def _json(path: Path) -> dict:
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise ValueError('Invalid model metadata: ' + path.name)
    return data


def validate_model(directory: str | Path) -> Path:
    """Validate an installed model's *structure*, not semantic inference.

    Semantic Turkish inference is always checked separately by the frozen EXE.
    """
    root = Path(directory).expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError('Converted MarianMT model folder not found')
    for name in REQUIRED:
        candidate = root / name
        if candidate.is_symlink() or not candidate.is_file():
            raise ValueError('Missing or unsafe converted model file: ' + name)
        if candidate.stat().st_size == 0:
            raise ValueError('Empty converted model file: ' + name)
    if (root / 'model.bin').stat().st_size < MIN_MODEL_BYTES:
        raise ValueError('Converted model.bin is implausibly small')
    native = _json(root / 'config.json')
    if native.get('model_type') == 'marian':
        raise ValueError('CTranslate2 config overwritten by Hugging Face source config')
    if _json(root / 'source_config.json').get('model_type') != 'marian':
        raise ValueError('Original MarianMT source configuration absent')
    source = _json(root / 'CRPS_MODEL_SOURCE.json')
    if source.get('license', '').lower() not in ('cc-by-4.0', 'cc by 4.0'):
        raise ValueError('Model license is not verified for attribution')
    if source.get('attribution') != 'Helsinki-NLP / OPUS-MT':
        raise ValueError('Model attribution missing')
    return root


def require_official_release_provenance(directory: str | Path) -> None:
    """Reject a locally supplied model whose official identity was never proven.

    Old ambiguous v0.37 metadata is also blocked for production packaging.
    Ordinary local users may still translate using a user-provided checkpoint.
    """
    root = validate_model(directory)
    doc = _json(root / 'CRPS_MODEL_SOURCE.json')
    expected_revision = 'cba33a6f3befae9c71e6fd87528c0eb3c8a464e6'
    expected_sha = '1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1'
    if (doc.get('source_contract') != 'pinned-official-sha256-verified' or
            doc.get('official_weights_sha256_verified') is not True or
            doc.get('default_download_revision') != expected_revision or
            doc.get('default_download_weights_sha256') != expected_sha):
        raise ValueError('Official model SHA-256 provenance missing or unverified; '
                         'reinstall the pinned model before packaging')


def packaged_dir(*, executable: Path | None = None) -> Path | None:
    """Locate model beside an actual frozen EXE, never in PyInstaller _MEIPASS."""
    if executable is None:
        if not getattr(sys, 'frozen', False):
            return None
        executable = Path(sys.executable)
    candidate = Path(executable).resolve().parent / MODEL_SUBDIR
    return candidate if candidate.is_dir() else None


def resolve_model_dir(configured: str | Path | None) -> Path:
    """Resolve the user's *intent*, not whichever weights happen to exist.

    In a frozen EXE, the ordinary installed model path is an implicit
    default: it MUST resolve to the model shipped beside the EXE, even if the
    entire packaged directory is missing. This makes a damaged/incomplete
    release fail closed instead of quietly using stale weights from the local
    Windows profile (which would bypass the bundle integrity check).

    Explicit custom paths are never silently changed, not even when their
    model.bin is missing. Source/development mode still permits local models.
    """
    path = Path(configured).expanduser() if configured else None
    if getattr(sys, 'frozen', False):
        # Do NOT call packaged_dir() for this decision: it returns None when
        # the directory is absent, precisely when we need a clear failure.
        expected = Path(sys.executable).resolve().parent / MODEL_SUBDIR
        base = os.environ.get('LOCALAPPDATA') or str(Path.home() / '.local' / 'share')
        standard = Path(base) / 'CrPlaystationSubs' / 'models' / 'opus-mt-tc-big-en-tr-int8'
        def same(a: Path, b: Path) -> bool:
            return os.path.normcase(str(a.resolve())) == os.path.normcase(str(b.resolve()))
        if path is None or same(path, standard) or same(path, expected):
            return expected
    return path if path is not None else Path('')


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def bundle_model(source: str | Path, destination: str | Path) -> dict:
    """Copy a genuine converted local model, atomically and with a model notice.

    Model files may be hundreds of MB; the data is streamed, not held in RAM.
    If an existing target is present it survives any failed staging operation.
    """
    source = validate_model(source)
    destination = Path(destination).expanduser().absolute()
    if destination.resolve() == source:
        raise ValueError('Source and portable destination must be different')
    destination.parent.mkdir(parents=True, exist_ok=True)
    backup = destination.with_name(destination.name + '.previous')
    if backup.exists():
        raise ValueError('Unresolved previous model backup; manual recovery required')
    files = [name for name in REQUIRED + OPTIONAL + NATIVE_VOCABULARY if (source / name).is_file()]
    for name in files:
        if (source / name).is_symlink():
            raise ValueError('Model snapshot contains an unsafe symlink')
    with tempfile.TemporaryDirectory(prefix='.crps-model-', dir=destination.parent) as tmp:
        stage = Path(tmp) / 'marian-ct2'
        stage.mkdir()
        checksums = {}
        for name in files:
            original = source / name
            new = stage / name
            shutil.copyfile(original, new)
            digest = sha256(original)
            if digest != sha256(new):
                raise OSError('Model copy checksum mismatch: ' + name)
            checksums[name] = digest
        (stage / 'MODEL_NOTICE.txt').write_text(NOTICE, encoding='utf-8')
        checksums['MODEL_NOTICE.txt'] = sha256(stage / 'MODEL_NOTICE.txt')
        validate_model(stage)
        # Keep a model-local manifest. The full EXE/APK distribution receives a
        # second independent SHA-256 table from release_bundle.py.
        (stage / 'MODEL_SHA256.json').write_text(json.dumps({
            'schema': 1, 'model': 'opus-mt-tc-big-en-tr',
            'variant': 'ctranslate2-int8', 'files': checksums}, indent=2), encoding='utf-8')
        if destination.exists():
            if destination.is_symlink():
                raise ValueError('Existing portable model destination is a symlink')
            destination.rename(backup)
        try:
            stage.rename(destination)
        except BaseException:
            if backup.exists() and not destination.exists():
                backup.rename(destination)
            raise
    if backup.exists():
        shutil.rmtree(backup)
    return {'model_dir': str(destination), 'file_count': len(checksums),
            'model_size': (destination / 'model.bin').stat().st_size,
            'model_bin_sha256': checksums['model.bin'],
            'license_notice_included': True, 'neural_inference_tested': False}


def verify_model_manifest(directory: Path) -> bool:
    # Manifest/notice files are not part of validate_model.REQUIRED.  Reject
    # symlinks here too, before following any path.  This matters after users
    # move/restore an EXE folder or an external archiver extracts links.
    model_path = Path(directory).expanduser()
    if model_path.is_symlink():
        raise ValueError('Bundled model directory must not be a symbolic link')
    for name in ('MODEL_SHA256.json', 'MODEL_NOTICE.txt'):
        item = model_path / name
        if item.is_symlink() or not item.is_file():
            raise ValueError('Unsafe or missing bundled model file: ' + name)
    root = validate_model(model_path)
    origin = _json(root / 'CRPS_MODEL_SOURCE.json')
    # Legacy v0.37 bundles might OMIT source_contract altogether. The old
    # conditional accepted those unverified weights despite a valid local SHA
    # manifest; local file integrity cannot establish official provenance.
    # Require the complete attestation and exact pinned source, not just a
    # familiar display name or CC-BY notice. A *neural* smoke follows later.
    if (origin.get('source_contract') != 'pinned-official-sha256-verified' or
            origin.get('official_weights_sha256_verified') is not True or
            origin.get('default_download_revision') !=
                'cba33a6f3befae9c71e6fd87528c0eb3c8a464e6' or
            origin.get('default_download_weights_sha256') !=
                '1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1'):
        raise ValueError('Bundled model has ambiguous or unverified official source provenance')
    doc = _json(root / 'MODEL_SHA256.json')
    entries = doc.get('files')
    if doc.get('schema') != 1 or not isinstance(entries, dict) or not entries:
        raise ValueError('Invalid bundled model manifest')
    expected = set(REQUIRED) | {'MODEL_NOTICE.txt'}
    if not expected.issubset(entries):
        raise ValueError('Incomplete bundled model manifest')
    # A manifest can contain optional model files that are NOT checked by
    # validate_model(). Reject links for every entry, not just required files,
    # otherwise an optional README or tokenizer asset can escape the bundle.
    actual = {p.name for p in root.iterdir() if p.is_file() or p.is_symlink()} - {'MODEL_SHA256.json'}
    if set(entries) != actual:
        raise ValueError('Missing/unexpected model files')
    for name, digest in entries.items():
        if ('/' in name or '\\' in name or name in ('.', '..') or
                not isinstance(digest, str) or len(digest) != 64):
            raise ValueError('Unsafe model manifest entry')
        item = root / name
        if item.is_symlink() or not item.is_file():
            raise ValueError('Unsafe bundled model file: ' + name)
        if sha256(item) != digest:
            raise ValueError('Modified packaged model: ' + name)
    return True
