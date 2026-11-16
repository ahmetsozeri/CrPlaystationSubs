"""Offline SHA-256 integrity verification for a completed Windows release."""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
import subprocess
import re
from crps.release_bundle import (create_bundle_report, save_bundle_report,
                                 verify_bundle_report)


def verify_apk_signature(apk: Path, apksigner: Path) -> None:
    """Prove APK signature with the actual Android SDK verifier, not a CLI flag.

    A caller cannot self-certify a debug APK by merely passing --apk-signed.
    The signer path must be an existing executable/batch file and the verifier
    must exit 0; the complete result is intentionally not logged as it may
    contain certificate metadata. No network access is used.
    """
    if not apk.is_file() or not apksigner.is_file():
        raise ValueError('Real APK and Android SDK apksigner tool are required')
    result = subprocess.run([str(apksigner), 'verify', '--verbose', '--print-certs', str(apk)],
                            capture_output=True, text=True, timeout=45, check=False)
    if result.returncode != 0:
        raise ValueError('Android SDK apksigner verify rejected this APK (exit ' + str(result.returncode) + ')')



def verify_apk_identity(apk: Path, aapt2: Path, source_gradle: Path) -> dict:
    """Check the *downloaded* APK, not its filename, against our Android 9 source.

    The combined release step downloads binaries from two independent CI jobs;
    it must verify identity again after download, not trust the original job's
    assertions or a ZIP that happens to contain classes.dex.
    """
    if not apk.is_file() or not aapt2.is_file() or not source_gradle.is_file():
        raise ValueError('APK, SDK aapt2 and Android source Gradle must exist')
    source = source_gradle.read_text(encoding='utf-8')
    def field(pattern: str, label: str) -> str:
        match = re.search(pattern, source)
        if not match:
            raise ValueError('Missing Android source field: ' + label)
        return match.group(1)
    app_id = field(r"\bapplicationId\s+['\"]([^'\"]+)['\"]", 'applicationId')
    version_name = field(r"\bversionName\s+['\"]([^'\"]+)['\"]", 'versionName')
    version_code = field(r'\bversionCode\s+(\d+)', 'versionCode')
    min_sdk = field(r'\bminSdk\s+(\d+)', 'minSdk')
    target_sdk = field(r'\btargetSdk\s+(\d+)', 'targetSdk')
    if (app_id != 'com.crplaystationsubs.tv' or min_sdk != '26' or
            target_sdk != '32'):
        raise ValueError('Unexpected Android source identity or SDK compatibility')
    from crps import __version__
    if version_name != __version__:
        raise ValueError('Android versionName differs from Windows source version')
    result = subprocess.run([str(aapt2), 'dump', 'badging', str(apk)],
                            capture_output=True, text=True, timeout=45, check=False)
    if result.returncode != 0:
        raise ValueError('Android SDK aapt2 could not inspect downloaded APK')
    # aapt2 may interleave platformBuildVersionCode/compileSdkVersion
    # attributes with package identity. Require actual field VALUES, but
    # never depend on their presentation order inside the package line.
    line = next((row.strip() for row in result.stdout.splitlines()
                 if row.strip().startswith('package:')), '')
    attributes = dict(re.findall(r"([A-Za-z][A-Za-z0-9_]*)='([^']*)'", line))
    # Android SDK 35 aapt2 uses minSdkVersion, while older aapt variants
    # report sdkVersion. Both are first-party SDK output and must be checked.
    sdk = re.search(r"\b(?:minSdkVersion|sdkVersion)\s*:\s*'(\d+)'", result.stdout)
    target = re.search(r"\btargetSdkVersion\s*:\s*'(\d+)'", result.stdout)
    actual = {'package': attributes.get('name'),
              'version_code': attributes.get('versionCode'),
              'version_name': attributes.get('versionName'),
              'min_sdk': sdk.group(1) if sdk else None,
              'target_sdk': target.group(1) if target else None}
    expected = {'package': app_id, 'version_code': version_code,
                'version_name': version_name, 'min_sdk': min_sdk,
                'target_sdk': target_sdk}
    if actual != expected:
        # Include only SDK and package lines for actionable Windows CI
        # diagnostics. Never substitute this text for a verified value.
        sdk_lines = [line.strip()[:180] for line in result.stdout.splitlines()
                     if 'sdk' in line.lower() or line.lstrip().startswith('package:')]
        raise ValueError('Real APK package/version/Android SDK differs from source: '
                         + ' observed=' + repr(actual)
                         + ' expected=' + repr(expected)
                         + ' aapt2=' + repr(sdk_lines[:12]))
    return {'package': app_id, 'version_code': int(version_code),
            'version_name': version_name, 'min_sdk': int(min_sdk),
            'target_sdk': int(target_sdk), 'sdk_aapt2_verified': True}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='CrPlaystationSubs native release integrity gate')
    parser.add_argument('--release', required=True, type=Path)
    parser.add_argument('--write', action='store_true', help='Create manifest after native build')
    parser.add_argument('--apksigner', type=Path, help='Real Android SDK apksigner.bat for mandatory verification')
    parser.add_argument('--aapt2', type=Path, help='Android SDK aapt2 executable for package/SDK/version verification')
    parser.add_argument('--development-only', action='store_true', help='No neural acceptance (not product proof)')
    args = parser.parse_args(argv)
    try:
        if args.write:
            if args.apksigner is None or args.aapt2 is None:
                raise ValueError('Native release requires BOTH Android SDK --apksigner and --aapt2')
            apk = args.release / 'CrPlaystationSubs_TV_debug.apk'
            verify_apk_signature(apk, args.apksigner)
            gradle = Path(__file__).resolve().parent.parent / 'android-tv/app/build.gradle'
            verify_apk_identity(apk, args.aapt2, gradle)
            report = create_bundle_report(args.release,
                                          require_neural=not args.development_only,
                                          android_signature_verified=True,
                                          android_identity_verified=True)
            save_bundle_report(args.release / 'DELIVERY_BUNDLE.json', report)
        verify_bundle_report(args.release)
        print('CrPlaystationSubs release files SHA-256 VERIFIED; NOT physical PS5 or ONVO HDMI proof')
        return 0
    except Exception as exc:
        print('CRPS RELEASE INTEGRITY BLOCKED: ' + type(exc).__name__ + ': ' + str(exc)[:250], file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
