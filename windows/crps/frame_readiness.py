"""Pure local diagnostics for a *visible* game/Remote Play window frame.

This detects blank or near-uniform captures, not PS5 auth, OCR accuracy or
DRM status. A visually varied frame is not proof the stream can be read later.
No screenshots are saved or transmitted.
"""
from __future__ import annotations
from dataclasses import dataclass
from PIL import ImageStat


@dataclass(frozen=True)
class FrameReadiness:
    status: str  # usable_sample | blank_sample
    mean_luma: float
    luma_stddev: float
    luma_range: int
    detail: str


def inspect_frame(image) -> FrameReadiness:
    """Analyze only aggregate brightness/variance, never pixel content or OCR text."""
    if image.width < 64 or image.height < 32:
        raise ValueError('Too small a sample image for game-frame diagnostics')
    sample = image.convert('L')
    sample.thumbnail((256, 144))
    stats = ImageStat.Stat(sample)
    mean = float(stats.mean[0])
    deviation = float(stats.stddev[0])
    low, high = sample.getextrema()
    span = int(high - low)
    uniform = span < 12 and deviation < 4.5
    if uniform:
        detail = ('Görüntü neredeyse tek renk. Pencere gizli, video siyah veya '
                  'yükleme ekranında olabilir. Bu durum gerçek PS5 karelerini doğrulamaz.')
    else:
        detail = ('Görünür pencereden değişken piksel verisi okunabildi. '
                  'Bu yalnız tek kare kanıtıdır; oyun/altyazı ya da HDR uyumluluğu değildir.')
    return FrameReadiness('blank_sample' if uniform else 'usable_sample',
                          round(mean, 2), round(deviation, 2), span, detail)
