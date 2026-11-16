"""Produce ONE complete EXE+APK native release, never fictitious binaries.

Only execute after both actual Windows and Android builds succeed. The archive
preserves every PyInstaller support DLL, genuine CT2 weight, Tesseract binary,
SDK-verified debug APK, license and test report; it is not HDMI acceptance.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import zipfile


def digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def _valid_reports(directory: Path) -> dict:
    report = json.loads((directory / 'DELIVERY_BUNDLE.json').read_text(encoding='utf-8-sig'))
    if report.get('status') != 'build_artifacts_verified' or report.get('product_ready') is not False:
        raise ValueError('Release is not native model/OCR/APK verified')
    if report.get('real_ps5_session_confirmed') is not False or report.get('onvo_hdmi_overlay_confirmed') is not False:
        raise ValueError('Unexpected physical-device acceptance claim')
    return report


def package_release(release: Path, output: Path, *, verify=None) -> dict:
    """Fail closed and preserve the original distribution files byte for byte.

    Tests may inject a report checker; the CLI always invokes the genuine
    source-side release_bundle.verify_bundle_report, never a mock.
    """
    release = Path(release).resolve()
    output = Path(output).resolve()
    if not release.is_dir() or output == release or release in output.parents:
        raise ValueError('Output must be outside the actual release directory')
    checker = verify
    if checker is None:
        root = Path(__file__).resolve().parent.parent
        sys.path.insert(0, str(root / 'windows'))
        from crps.release_bundle import verify_bundle_report
        checker = verify_bundle_report
    if checker(release) is not True:
        raise ValueError('Release checksum verification did not pass')
    report = _valid_reports(release)
    relative_paths = [Path(row['path']) for row in report['files']]
    # BUILD_REPORT is optional, but both mandatory manifest and the 2 real
    # binaries must remain in the published archive. Reject input links.
    required = {'CrPlaystationSubs/CrPlaystationSubs.exe', 'CrPlaystationSubs_TV_debug.apk'}
    if not required.issubset({p.as_posix() for p in relative_paths}):
        raise ValueError('Verified manifest is missing real native binaries')
    included = relative_paths + [Path('DELIVERY_BUNDLE.json')]
    build_report = release / 'BUILD_REPORT.json'
    if build_report.is_file():
        metadata = json.loads(build_report.read_text(encoding='utf-8-sig'))
        # A stale or manually edited summary must not make the verified
        # binary artifact claim a successful real HDMI/PS5 session.
        if (metadata.get('product_ready') is not False or
                metadata.get('real_ps5_video_session_verified') is not False or
                metadata.get('onvo_android_9_hdmi_overlay_verified') is not False):
            raise ValueError('Unsafe or stale BUILD_REPORT physical-acceptance claims')
        included.append(Path('BUILD_REPORT.json'))
    for rel in included:
        src = release / rel
        if src.is_symlink() or not src.is_file() or not src.resolve().is_relative_to(release):
            raise ValueError('Unsafe release file: ' + rel.as_posix())
    if output.exists():
        raise FileExistsError('Refusing to overwrite an existing native release')
    output.parent.mkdir(parents=True, exist_ok=True)
    partial = output.with_name(output.name + '.partial')
    partial.unlink(missing_ok=True)
    try:
        with zipfile.ZipFile(partial, 'w', compression=zipfile.ZIP_DEFLATED,
                             compresslevel=6, allowZip64=True) as z:
            for rel in included:
                z.write(release / rel, arcname='CrPlaystationSubs_release/' + rel.as_posix())
        with zipfile.ZipFile(partial) as z:
            invalid = z.testzip()
            if invalid is not None or len(z.infolist()) != len(included):
                raise ValueError('Native delivery archive failed CRC/file count validation')
            for row in report['files']:
                item = 'CrPlaystationSubs_release/' + row['path']
                # ZIP CRC alone does not bind the archived bytes to the native
                # release manifest. Streaming SHA verifies the actual ZIP entry.
                h = hashlib.sha256()
                with z.open(item) as src:
                    for block in iter(lambda: src.read(4 * 1024 * 1024), b''):
                        h.update(block)
                if h.hexdigest() != row['sha256']:
                    raise ValueError('ZIP entry differs from native release manifest: ' + item)
        partial.replace(output)
        checksum = digest(output)
        output.with_name(output.name + '.sha256').write_text(
            checksum + '  ' + output.name + '\n', encoding='ascii')
        return {'file_count': len(included), 'size_bytes': output.stat().st_size,
                'sha256': checksum, 'product_ready': False,
                'physical_hdmi_acceptance': False}
    finally:
        partial.unlink(missing_ok=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Package verified real native EXE+APK')
    parser.add_argument('--release', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        result = package_release(args.release, args.output)
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        print('NATIVE DELIVERY BLOCKED: ' + str(exc), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
