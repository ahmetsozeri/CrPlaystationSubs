"""CrPlaystationSubs Windows launcher, with headless packaged-EXE smoke mode.

--selfcheck-out writes the real OCR/dependency result as JSON. In PyInstaller
--windowed there is no console, so never assume stdout/stderr is available.
This check never authenticates to PS5 or makes a claim about Android HDMI.
"""
from __future__ import annotations
import argparse


def main(argv=None):
    parser = argparse.ArgumentParser(description='CrPlaystationSubs Windows launcher')
    parser.add_argument('--selfcheck-out', metavar='PATH',
                        help='Headless local bundle/dependency/OCR check; write JSON report')
    parser.add_argument('--model-selfcheck-out', metavar='PATH',
                        help='Headless real MarianMT smoke INSIDE frozen EXE; JSON report')
    parser.add_argument('--require-bundled-model', action='store_true',
                        help='For release testing: refuse user-profile models, test packaged weights only')
    parser.add_argument('--visible-window-selfcheck-out', metavar='JSON',
                        help='Live Win32 pixels, Tesseract, bundled MarianMT and occlusion proof')
    parser.add_argument('--pipeline-selfcheck-out', metavar='JSON',
                        help='Real packaged CT2 to CaptionEngine to authenticated HTTP loopback TV pipeline')
    parser.add_argument('--accept-video', metavar='MP4',
                        help='Run actual local neural/video acceptance; no dictionary fallback')
    for axis in ('left', 'top', 'width', 'height'):
        parser.add_argument('--' + axis, type=int)
    parser.add_argument('--fps', type=float, default=8.0)
    parser.add_argument('--seconds', type=float, default=90.0)
    parser.add_argument('--report', metavar='JSON',
                        help='Acceptance report path (default: private user app data)')
    options = parser.parse_args(argv)
    if options.selfcheck_out:
        from crps.binary_selftest import write_selftest_report
        return write_selftest_report(options.selfcheck_out)
    if options.model_selfcheck_out:
        from crps.binary_selftest import write_neural_selftest_report
        return write_neural_selftest_report(
            options.model_selfcheck_out, require_bundled=options.require_bundled_model)
    if options.pipeline_selfcheck_out:
        from crps.native_pipeline_selftest import write_native_pipeline_report
        return write_native_pipeline_report(options.pipeline_selfcheck_out)
    if options.visible_window_selfcheck_out:
        from crps.visible_window_selftest import write_visible_window_report
        return write_visible_window_report(options.visible_window_selfcheck_out)
    if options.accept_video is not None:
        # --windowed native EXE has no console. Always write a machine-readable
        # success or blocker report to the current user's local app-data dir.
        from crps.settings import data_dir, load_settings
        from crps.real_video_acceptance import rehearse
        from crps.capture import CaptureRegion
        from pathlib import Path
        import json
        path = (Path(options.report).expanduser().resolve() if options.report
                else data_dir() / 'REAL_VIDEO_ACCEPTANCE.json')
        result = None
        try:
            configured = load_settings()
            fields = (options.left if options.left is not None else configured.region_left,
                      options.top if options.top is not None else configured.region_top,
                      options.width if options.width is not None else configured.region_width,
                      options.height if options.height is not None else configured.region_height)
            region = CaptureRegion(*fields)
            evidence = rehearse(Path(options.accept_video), region, configured,
                                fps=options.fps, max_seconds=options.seconds)
            result = evidence.as_dict()
            # Status deliberately means non-echo model output, NOT certified
            # Turkish meaning, PS5 streaming, or ONVO HDMI playback.
            result['product_ready'] = False
            code = 0 if evidence.status == 'neural_non_echo_output_observed' else 2
        except Exception as exc:
            result = {'schema': 1, 'app': 'CrPlaystationSubs', 'status': 'blocked',
                      'error_type': type(exc).__name__,
                      'error': str(exc)[:300], 'product_ready': False,
                      'real_neural_en_tr_inference_confirmed': False,
                      'real_ps5_video_tested': False,
                      'onvo_hdmi_overlay_tested': False}
            code = 2
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(path.suffix + '.tmp')
        temp.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
        temp.replace(path)
        return code
    # Lazy import avoids initializing Tk and opening a desktop window during
    # the post-build acceptance test.
    from crps.gui import Application
    Application().run()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
