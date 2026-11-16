"""One-time authorized EN->TR model installer for Windows.

Downloads the official Helsinki-NLP MarianMT SafeTensors checkpoint from an
immutable official model revision. The moving default branch does not currently
include SafeTensors, but the model's existing, pinned official commit does.
Local legacy PyTorch snapshots can still be converted using tensor-only
weights_only=True loading. Then runs a *real* local inference smoke test and
atomically activates the new model. No weights are bundled in the source ZIP.

This file does NOT run from the live subtitle loop and never supplies fabricated
translations on network/model failure.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time

MODEL_ID = "Helsinki-NLP/opus-mt-tc-big-en-tr"
# The official pinned revision contains model.safetensors, unlike current main.
# Do not silently switch to mutable main or download a pickle checkpoint.
# Verified model tree: https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr/tree/cba33a6f3befae9c71e6fd87528c0eb3c8a464e6
SAFE_MODEL_REVISION = "cba33a6f3befae9c71e6fd87528c0eb3c8a464e6"
# Published SHA-256 from this exact immutable HF revision's model.safetensors.
# https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr/blob/cba33a6f3befae9c71e6fd87528c0eb3c8a464e6/model.safetensors
SAFE_MODEL_SHA256 = "1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1"
LICENSE = "CC-BY-4.0"
SOURCE_FILES = (
    "config.json", "source.spm", "target.spm", "tokenizer_config.json",
    "vocab.json", "special_tokens_map.json",
)
REQUIRED = ("model.safetensors",) + SOURCE_FILES
OPTIONAL = ("generation_config.json", "README.md")
WEIGHTS_FILE = "model.safetensors"
PUBLISHED_WEIGHTS_FILE = "pytorch_model.bin"


def check_metadata(source: Path) -> None:
    missing = [name for name in SOURCE_FILES if not (source / name).is_file()]
    if missing:
        raise RuntimeError("Missing model assets: " + ", ".join(missing))
    config = json.loads((source / "config.json").read_text(encoding="utf-8"))
    if config.get("model_type") != "marian":
        raise RuntimeError("Expected a MarianMT model; refusing incompatible weights")
    tok = json.loads((source / "tokenizer_config.json").read_text(encoding="utf-8"))
    if tok.get("source_lang") not in ("en", "eng") or tok.get("target_lang") not in ("tr", "tur"):
        raise RuntimeError("Unexpected tokenizer language pair: expected English -> Turkish")


def check_published_source(source: Path) -> None:
    """Verify upstream metadata before tensor-only conversion; no unpickling here."""
    check_metadata(source)
    if not (source / PUBLISHED_WEIGHTS_FILE).is_file():
        raise RuntimeError("Missing published model weights: pytorch_model.bin")
    if (source / PUBLISHED_WEIGHTS_FILE).stat().st_size < 10_000_000:
        raise RuntimeError("Published model weights appear truncated")


def prepare_safe_source(source: Path, work_dir: Path) -> Path:
    """Convert official PyTorch tensor weights to safetensors without general pickle loading.

    Accept an existing verified SafeTensors snapshot as-is. The official
    model currently has only pytorch_model.bin; torch.load(weights_only=True)
    rejects arbitrary Python objects. This conversion is intentionally NOT an
    automatic unsafe-pickle fallback. Avoid trusting unverified local archives.
    """
    if (source / WEIGHTS_FILE).is_file():
        check_source(source)
        return source
    check_published_source(source)
    try:
        import torch
        from safetensors.torch import save_file
    except ImportError as exc:
        raise RuntimeError("One-time conversion requires torch>=2.2 and safetensors") from exc
    print("Loading published PyTorch weights using weights_only=True...", flush=True)
    try:
        state = torch.load(str(source / PUBLISHED_WEIGHTS_FILE),
                           map_location="cpu", weights_only=True)
    except Exception as exc:
        raise RuntimeError("Tensor-only weight loading failed; unsafe pickle loading is forbidden") from exc
    if (not isinstance(state, dict) or not state or
            any(not isinstance(name, str) or not isinstance(value, torch.Tensor)
                for name, value in state.items())):
        raise RuntimeError("Published checkpoint is not a pure tensor state_dict")
    # Clone shared/tied storage, which safetensors cannot serialize directly.
    # Conversion is one-time; an estimated 1-2 GB RAM headroom is recommended.
    safe = work_dir / "safe-source"
    safe.mkdir(parents=True, exist_ok=True)
    for name in SOURCE_FILES + OPTIONAL:
        file = source / name
        if file.is_file(): shutil.copyfile(file, safe / name)
    try:
        tensors = {key: value.detach().cpu().contiguous().clone()
                   for key, value in state.items()}
        save_file(tensors, str(safe / WEIGHTS_FILE))
    except Exception as exc:
        raise RuntimeError("Could not serialize published tensors safely") from exc
    finally:
        del state
    check_source(safe)
    return safe


def default_out() -> Path:
    # Windows uses LOCALAPPDATA; fallback permits host smoke/regression tests.
    from crps.settings import data_dir
    return data_dir() / "models" / "opus-mt-tc-big-en-tr-int8"


def check_source(source: Path) -> None:
    check_metadata(source)
    if not (source / WEIGHTS_FILE).is_file():
        raise RuntimeError("Missing model assets: model.safetensors")
    weights = source / WEIGHTS_FILE
    if weights.stat().st_size < 10_000_000:
        raise RuntimeError("SafeTensors model weights suspiciously small or incomplete")
    # SafeTensors is a length-prefixed JSON header followed by tensor bytes.
    # This does not validate linguistic quality but catches renamed pickle or
    # HTML downloads before passing source files to transformers/torch.
    with weights.open("rb") as stream:
        header_size = int.from_bytes(stream.read(8), "little")
        if not 2 <= header_size <= 8_388_608:
            raise RuntimeError("Invalid SafeTensors header length")
        try:
            header = json.loads(stream.read(header_size).decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise RuntimeError("Invalid SafeTensors model header") from exc
    if not isinstance(header, dict) or not any(isinstance(v, dict) and
            "dtype" in v and "data_offsets" in v for v in header.values()):
        raise RuntimeError("No tensor metadata in SafeTensors header")


def locate_converter() -> Path:
    scripts = Path(sys.executable).resolve().parent
    for name in ("ct2-transformers-converter.exe", "ct2-transformers-converter"):
        path = scripts / name
        if path.is_file():
            return path
    which = shutil.which("ct2-transformers-converter")
    if which:
        return Path(which)
    raise RuntimeError("CTranslate2 model converter is not installed in the active Python environment")


def verify_official_weights(path: Path, expected: str = SAFE_MODEL_SHA256) -> None:
    """Pin every byte of the official 470 MB weights, not just the repo name.

    Streaming avoids reading a full model into memory. No fallback to moving
    'main', pickle checkpoints, or skipped hash checks when this fails.
    """
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        raise RuntimeError("Pinned official model.safetensors SHA-256 mismatch; refusing activation")


def verified_official_cache(destination: Path) -> bool:
    """Only trust a complete, pinned upstream snapshot, never a directory name.

    The cache survives converter crashes and interrupted Windows builds; an
    incomplete download must still be resumed through snapshot_download at
    the same immutable revision. No network request is made for a valid cache.
    """
    if not destination.is_dir() or destination.is_symlink():
        return False
    for name in REQUIRED:
        file = destination / name
        if not file.is_file() or file.is_symlink():
            return False
    try:
        check_source(destination)
        verify_official_weights(destination / WEIGHTS_FILE)
        return True
    except (OSError, RuntimeError, ValueError):
        return False


def acquire_model(destination: Path, source_override: Path | None = None) -> Path:
    if source_override is not None:
        if (source_override / WEIGHTS_FILE).is_file():
            check_source(source_override)
        else:
            check_published_source(source_override)
        return source_override
    # A complete cache eliminates repeated ~470 MB downloads if conversion,
    # disk space, native DLL installation or Windows packaging fails later.
    # Verify exact pinned bytes every time; never trust only file existence.
    if verified_official_cache(destination):
        print("Reusing SHA-256 verified pinned MarianMT source cache.", flush=True)
        return destination
    if destination.exists() and destination.is_symlink():
        raise RuntimeError("Official source cache path must not be a symbolic link")
    destination.mkdir(parents=True, exist_ok=True)
    for name in REQUIRED + OPTIONAL:
        if (destination / name).is_symlink():
            raise RuntimeError('Official source cache contains an unsafe symbolic link: ' + name)
    # A downloaded but corrupt model must not be accepted. Remove ONLY our
    # known managed cache entry to let Hugging Face fetch it again; leave all
    # user-provided --source files completely untouched.
    weights = destination / WEIGHTS_FILE
    if weights.exists() and not weights.is_symlink():
        try:
            verify_official_weights(weights)
        except (RuntimeError, OSError):
            weights.unlink()
    elif weights.is_symlink():
        raise RuntimeError("Official cached weights must not be a symbolic link")
    try:
        from huggingface_hub import snapshot_download
    except ImportError as exc:
        raise RuntimeError("Install huggingface-hub in the model preparation environment") from exc
    print("Downloading pinned official SafeTensors checkpoint (one-time; ~470 MB)...", flush=True)
    try:
        result = snapshot_download(
            repo_id=MODEL_ID,
            revision=SAFE_MODEL_REVISION,
            local_dir=str(destination),
            allow_patterns=list(REQUIRED) + list(OPTIONAL),
            ignore_patterns=[PUBLISHED_WEIGHTS_FILE, "tf_model.h5"],
        )
    except Exception as exc:
        raise RuntimeError(
            "Pinned official SafeTensors download failed. Check Internet/DNS "
            "and free disk space; do NOT fall back to unverified main/pickle: "
            + str(exc)[:160]
        ) from exc
    source = Path(result)
    check_source(source)
    verify_official_weights(source / WEIGHTS_FILE)
    return source


def official_source_verified(source: Path) -> bool:
    """A local --source is official ONLY if its complete weights match the pinned bytes.

    An arbitrary locally supplied Marian checkpoint may still be used by the
    user, but its identity and redistribution license are not established by
    compatible tokenizer metadata. Such a model must not inherit the official
    redistribution notice during conversion.
    """
    weights = source / WEIGHTS_FILE
    if not weights.is_file() or weights.is_symlink():
        return False
    try:
        verify_official_weights(weights)
        return True
    except (OSError, RuntimeError):
        return False


def verified_installed_origin(target: Path) -> bool:
    """The production builder requires a provenance record from the installer.

    This is not a substitute for a real inference test: both are mandatory.
    Legacy v0.37 ambiguous records must be reconstructed from pinned source.
    """
    try:
        doc = json.loads((target / 'CRPS_MODEL_SOURCE.json').read_text('utf-8'))
        return (doc.get('official_weights_sha256_verified') is True and
                doc.get('source_contract') == 'pinned-official-sha256-verified' and
                doc.get('default_download_revision') == SAFE_MODEL_REVISION and
                doc.get('default_download_weights_sha256') == SAFE_MODEL_SHA256 and
                doc.get('license') == LICENSE)
    except (OSError, ValueError, TypeError):
        return False


def convert_model(source: Path, destination: Path, converter: Path,
                  *, official_verified: bool = False) -> None:
    # CT2 converter generates its OWN config.json. Copying the Hugging Face
    # config.json over it corrupts the converted model. Keep HF metadata under
    # a distinct name so MarianTokenizer can load offline without cloud fetches.
    copied = [name for name in REQUIRED + OPTIONAL
              if name not in (WEIGHTS_FILE, "config.json") and (source / name).is_file()]
    cmd = [str(converter), "--model", str(source), "--output_dir", str(destination),
           "--quantization", "int8", "--copy_files", *copied]
    print("Converting to CTranslate2 INT8...", flush=True)
    subprocess.run(cmd, check=True)
    if not (destination / "config.json").is_file():
        raise RuntimeError("Converter did not generate its native CT2 config.json")
    ct2_cfg = json.loads((destination / "config.json").read_text(encoding="utf-8"))
    if ct2_cfg.get("model_type") == "marian" or not isinstance(ct2_cfg, dict):
        raise RuntimeError("Converted CT2 config.json was replaced by Hugging Face configuration")
    shutil.copyfile(source / "config.json", destination / "source_config.json")
    if not (destination / "model.bin").is_file():
        raise RuntimeError("Converter did not produce model.bin")
    for name in ("tokenizer_config.json", "vocab.json", "source.spm", "target.spm", "config.json", "source_config.json"):
        if not (destination / name).is_file():
            raise RuntimeError(f"Converter did not preserve {name}")
    (destination / "CRPS_MODEL_SOURCE.json").write_text(
        json.dumps({"source_contract": ("pinned-official-sha256-verified" if official_verified
                                         else "user-local-license-unverified"),
                    "official_weights_sha256_verified": bool(official_verified),
                    "license": LICENSE if official_verified else "unverified",
                    "attribution": "Helsinki-NLP / OPUS-MT" if official_verified else "user-provided model",
                    "variant": "ctranslate2-int8",
                    "weight_format": "safetensors (official pinned snapshot or locally converted)",
                    "default_download_revision": SAFE_MODEL_REVISION,
                    "default_download_weights_sha256": SAFE_MODEL_SHA256,
                    "note": "Confirm model license and attribution before redistributing binaries; "
                            "local --source inputs are user-provided and not verified against official checksums"},
                   indent=2, ensure_ascii=False), encoding="utf-8")


def smoke_test(folder: Path) -> str:
    from crps.translation import CTranslate2Translator
    engine = CTranslate2Translator(folder)
    # Validate two semantically unambiguous prompts, not just a non-empty string.
    # A model that echoes English, crashes mid-way, or emits unrelated text
    # must never become the active engine even if CT2 initialized correctly.
    questions = (
        ("Where are you going?", ("nereye", "nerey"), ("gid", "git")),
        ("Thank you.", ("teşekkür", "sağ ol", "sağol", "minnet"), ()),
    )
    outputs = []
    for english, main_cues, secondary_cues in questions:
        text = engine.translate(english)
        result = " ".join((text or "").lower().strip().split())
        if result == english.lower() or not result:
            raise RuntimeError("Offline inference returned the original English text or an empty result")
        if len(result) > 180 or not any(cue in result for cue in main_cues):
            raise RuntimeError(f"Offline inference failed a semantic Turkish smoke check for: {english}")
        if secondary_cues and not any(cue in result for cue in secondary_cues):
            raise RuntimeError(f"Offline inference failed the Turkish action-word check for: {english}")
        outputs.append(text)
    return outputs[0]


def publish(folder: Path, target: Path, activate=None) -> None:
    """Atomically activate a validated model, including the user setting.

    Keep the previous working model until *after* the new path is selected.
    Previously, a failed settings save happened after the backup was deleted.
    A stale .previous directory is never silently discarded on next startup.
    """
    target.parent.mkdir(parents=True, exist_ok=True)
    backup = target.with_name(target.name + ".previous")
    if backup.exists():
        if target.exists():
            raise RuntimeError("Unresolved previous model backup exists; refuse destructive overwrite")
        backup.rename(target)  # repair interrupted prior replacement before proceeding
    had_previous = target.exists()
    if had_previous:
        target.rename(backup)
    try:
        folder.rename(target)
        if activate is not None:
            activate()
    except BaseException:
        # A model is not installed until both neural smoke test *and* settings
        # activation succeed. Roll back the new model on either failure.
        if target.exists():
            shutil.rmtree(target)
        if had_previous and backup.exists():
            backup.rename(target)
        raise
    if had_previous and backup.exists():
        shutil.rmtree(backup)


def activate_settings(target: Path) -> None:
    from crps.settings import load_settings, save_settings
    settings = load_settings()
    settings.backend = "ctranslate2"
    settings.model_dir = str(target)
    save_settings(settings)


def installed_model_ready(target: Path) -> bool:
    """Structural gate only; never report a neural translation by file presence."""
    required = ('model.bin', 'config.json', 'source_config.json',
                'tokenizer_config.json', 'vocab.json', 'source.spm', 'target.spm')
    return target.is_dir() and all((target / name).is_file() and
                                   (target / name).stat().st_size > 0 for name in required)


def recover_interrupted_install(target: Path, smoke=smoke_test) -> str | None:
    """Recover a power-interrupted replace BEFORE attempting another 470 MB download.

    If the installer died after renaming the old working model to `.previous`
    but before the new directory was installed, the old weights are the only
    reliable copy. The backup is never overwritten or removed on a failed
    neural smoke, and a new download never starts in this ambiguous state.
    This test is real at runtime; host unit tests inject a fake smoke.
    """
    backup = target.with_name(target.name + '.previous')
    if not backup.exists():
        return None
    if target.exists():
        raise RuntimeError('Unresolved previous model backup exists; refuse destructive overwrite')
    if not installed_model_ready(backup):
        raise RuntimeError('Interrupted installation backup is incomplete; preserve it for manual recovery')
    sample = smoke(backup)
    if not isinstance(sample, str) or not sample.strip():
        raise RuntimeError('Interrupted installation backup failed real neural smoke; preserved')
    backup.rename(target)
    try:
        activate_settings(target)
    except BaseException:
        target.rename(backup)
        raise
    print('Recovered previous smoke-tested MarianMT model without re-downloading.', flush=True)
    return sample


def install(target: Path, source_override: Path | None = None,
            smoke=smoke_test, converter_path: Path | None = None,
            force: bool = False):
    target = target.expanduser().resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    backup = target.with_name(target.name + '.previous')
    # Repair an interrupted atomic replacement before an explicit forced
    # reinstall or source override. Never delete a still-good backup.
    recovered = recover_interrupted_install(target, smoke=smoke)
    if (recovered is not None and not force and source_override is None and
            verified_installed_origin(target)):
        return recovered
    # The previous working model may be restored for the user's protection,
    # but an old ambiguous license record is not a verified official release.
    # Continue one-time pinned-source conversion before saying MODEL READY.

    # Repeated Windows build must not redownload/convert the same 470 MB
    # checkpoint. Structure alone is NOT enough: repeat real EN->TR inference
    # with the installed model. Explicit --force / --source always reinstalls.
    if (not force and source_override is None and not backup.exists() and
            installed_model_ready(target) and verified_installed_origin(target)):
        try:
            sample = smoke(target)
            if not isinstance(sample, str) or not sample.strip():
                raise RuntimeError('Installed neural model returned no Turkish output')
        except Exception as exc:
            print('Existing model failed real smoke check; preparing fresh installation: '
                  + str(exc)[:160], flush=True)
        else:
            activate_settings(target)
            print('Verified existing real local model; download and conversion skipped.', flush=True)
            return sample
    with tempfile.TemporaryDirectory(prefix="crps-model-stage-", dir=str(target.parent)) as staging:
        root = Path(staging)
        # Keep the official immutable snapshot outside TemporaryDirectory.
        # If the native converter fails, next invocation reuses the verified
        # source instead of downloading 470 MB again. Local --source remains
        # strictly user-controlled and is never modified by this installer.
        official_cache = (target.parent / '.crps-official-source-cache' /
                          ('opus-mt-tc-big-en-tr-' + SAFE_MODEL_REVISION[:12]))
        downloaded = acquire_model(official_cache if source_override is None
                                   else root / 'download', source_override)
        source = prepare_safe_source(downloaded, root)
        check_source(source)
        # Default pinned downloads were already SHA-checked by acquire_model.
        # Local --source may look structurally identical but have entirely
        # different weights; do not attach the official license unless bytes
        # actually match the immutable release.
        official_verified = (source_override is None or official_source_verified(source))
        converted = root / "converted"
        convert_model(source, converted, converter_path or locate_converter(),
                      official_verified=official_verified)
        print("Running offline translation smoke-test (actual model required for production)...", flush=True)
        sample = smoke(converted)
        print("EN: Where are you going?", flush=True)
        print("TR: " + sample, flush=True)
        # Only publish after real smoke test; never replace good model on failure.
        publish(converted, target, activate=lambda: activate_settings(target))
    return sample


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="CrPlaystationSubs offline MarianMT model installer")
    parser.add_argument("--out", type=Path, default=default_out())
    parser.add_argument("--source", type=Path,
                        help="Local licensed model snapshot; skips model download")
    parser.add_argument("--force", action="store_true",
                        help="Reinstall even if the currently installed model passes real neural smoke")
    parser.add_argument("--verify-existing-only", action="store_true",
                        help="Real local neural smoke; never download or convert any model")
    args = parser.parse_args(argv)
    try:
        if args.verify_existing_only:
            target = args.out.expanduser().resolve()
            # An interrupted model replacement can leave only .previous.
            # Verify the old neural weights before restoring them; this
            # fast path must never trigger a new download.
            restored = recover_interrupted_install(target, smoke=smoke_test)
            if restored is not None:
                if not verified_installed_origin(target):
                    raise RuntimeError('Recovered model lacks official provenance; verify pinned source before distribution')
                print('Verified and restored previous real offline model: ' + restored)
                return 0
            if not installed_model_ready(target):
                raise RuntimeError('No complete installed local model to verify')
            verified = smoke_test(target)
            if not isinstance(verified, str) or not verified.strip():
                raise RuntimeError('Existing model neural smoke returned empty result')
            if not verified_installed_origin(target):
                raise RuntimeError('Existing model lacks verified official provenance; reinstall from pinned source')
            activate_settings(target)
            print('Existing real offline model verified and activated: ' + verified)
            return 0
        install(args.out, source_override=args.source, force=args.force)
    except (RuntimeError, OSError, subprocess.CalledProcessError, ValueError) as exc:
        print(f"MODEL SETUP FAILED: {exc}", file=sys.stderr)
        return 1
    print(f"Model installed: {args.out}")
    print("After the initial download, translations run entirely offline.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
