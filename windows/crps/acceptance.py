"""Evidence-based, offline acceptance gates for a user's Windows computer.

No fake EN->TR model, guessed Remote Play connection, APK or physical TV test
is treated as success. Executing this module never connects to PlayStation,
installs dependencies, sends screenshots to a network or saves game images.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from time import monotonic
import sys


@dataclass(frozen=True)
class Gate:
    name: str
    status: str  # confirmed / blocked / not_checked
    detail: str
    observed_ms: int = 0


@dataclass(frozen=True)
class AcceptanceReport:
    name: str
    source_only: bool
    gates: tuple[Gate, ...]

    def as_dict(self) -> dict:
        return {'name': self.name, 'source_only': self.source_only,
                'gates': [asdict(g) for g in self.gates],
                'completed_product': False}


def synthetic_ocr_gate(*, font_paths=None, reader_factory=None) -> Gate:
    """Run *real* Tesseract on an ORIGINAL rendered English game-like phrase.

    This is only a local OCR dependency acceptance check, not real gameplay.
    """
    started=monotonic()
    try:
        from PIL import Image, ImageDraw, ImageFont
        from .capture import RegionOcr
        candidates = font_paths if font_paths is not None else (
            'C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/segoeuib.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
        font_path = next((str(p) for p in candidates if Path(p).is_file()), None)
        if not font_path:
            return Gate('real_ocr', 'blocked', 'No usable English font for OCR check')
        picture=Image.new('RGB', (900, 150), (14, 20, 33))
        font=ImageFont.truetype(font_path, 34)
        ImageDraw.Draw(picture).text((85, 41), 'We must leave now!', font=font,
                                     fill='white', stroke_width=2, stroke_fill='black')
        factory = reader_factory or RegionOcr
        english, confidence=factory().read(picture)
        if not all(word in english.casefold() for word in ('must', 'leave', 'now')) or confidence < .55:
            return Gate('real_ocr', 'blocked',
                        'OCR did not reliably recover original sample: ' + english[:90],
                        max(0, round((monotonic()-started)*1000)))
        return Gate('real_ocr', 'confirmed', 'Real Tesseract read original synthetic subtitle',
                    max(0, round((monotonic()-started)*1000)))
    except Exception as exc:
        return Gate('real_ocr', 'blocked', type(exc).__name__ + ': ' + str(exc)[:140],
                    max(0, round((monotonic()-started)*1000)))


def visible_window_gate(window_title: str, *, screenshot_factory=None, platform=None) -> Gate:
    """Take one local, nonpersisted screenshot from the configured window.

    A varied sample is proof of only *visible pixel access*, not PS5 provenance,
    protected video capture, a playable 60fps stream or functional subtitles.
    """
    if (platform or sys.platform) != 'win32':
        return Gate('visible_window', 'not_checked', 'Requires a real Windows desktop')
    if not window_title.strip():
        return Gate('visible_window', 'blocked', 'Select an existing visible game window first')
    started=monotonic()
    try:
        from .frame_readiness import inspect_frame
        if screenshot_factory is None:
            from .calibration import screenshot_for_calibration
            screenshot_factory = screenshot_for_calibration
        picture=screenshot_factory(window_title)
        result=inspect_frame(picture)
        return Gate('visible_window',
                    'confirmed' if result.status == 'usable_sample' else 'blocked',
                    result.detail, max(0,round((monotonic()-started)*1000)))
    except Exception as exc:
        return Gate('visible_window','blocked',type(exc).__name__+': '+str(exc)[:140],
                    max(0,round((monotonic()-started)*1000)))


def neural_gate(settings, *, proof_factory=None) -> Gate:
    from .diagnostics import prove_offline_translation
    probe=proof_factory or prove_offline_translation
    result=probe(settings)
    return Gate('real_neural_en_tr',
                'confirmed' if result.status == 'inference_confirmed' else 'blocked',
                ('Real local inference: ' + result.result[:130]
                 if result.status == 'inference_confirmed' else result.detail),
                result.elapsed_ms)


def run_acceptance(settings, *, include_model=True, include_window=True,
                   platform=None, ocr_gate=None, window_gate=None, model_gate=None) -> AcceptanceReport:
    """Run requested checks and explicitly preserve untested device gates."""
    ocr = (ocr_gate or synthetic_ocr_gate)()
    gates = [ocr]
    if include_window:
        factory=window_gate or visible_window_gate
        gates.append(factory(settings.capture_window_title, platform=platform))
    else:
        gates.append(Gate('visible_window','not_checked','User skipped window capture check'))
    if include_model:
        gates.append((model_gate or neural_gate)(settings))
    else:
        gates.append(Gate('real_neural_en_tr','not_checked','Neural inference not requested'))
    gates.extend((
        Gate('native_ps5_receiver','blocked','No native PS5 Remote Play receiver has been implemented'),
        Gate('android_apk_installed','not_checked','Android SDK/device installation not verified'),
        Gate('onvo_hdmi_overlay','not_checked','No physical ONVO HDMI compositor test'),
    ))
    return AcceptanceReport('CrPlaystationSubs', True, tuple(gates))
