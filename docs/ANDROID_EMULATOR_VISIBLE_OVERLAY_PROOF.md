# Android 9: pixel-level cross-app overlay evidence

**Purpose:** Existing Android-9 tests passed service startup, a visible
WindowManager TYPE_APPLICATION_OVERLAY surface, and authenticated LAN ACK.
These do not prove actual subtitle pixels are composited over *another* app.

The added CI test starts the TV app through its normal UI, requests the
60-second original HDMI probe, switches to Android HOME, checks a different
Activity is resumed and confirms the overlay window remains attached. It
captures the real emulator framebuffer with ADB and runs Tesseract on the PNG:
at least two of HDMI/KATMAN/TESTI must be visible. It then verifies that
the temporary overlay disappears when the 60 seconds expire.

In the second phase, the emulator pairs with the actual Python LAN server,
opens the listener, switches to HOME and sends a synthetic original Turkish
caption. The server ACK *and* screenshot words TURKCE/ALTYAZI/DOGRULAMA
are required. One without the other is not a passing result.

PNG screenshots are saved as CI artifacts. Raw OCR transcript is not logged.
No real PS5 frames or user photos are used. This is proof of cross-app
Android emulator compositing, NOT proof that ONVO's external HDMI video
pipeline can display Android app overlays. Physical HDMI and concurrent
PS5 Remote Play are separate unresolved acceptance gates.

CI: .github/workflows/pre-device-smoke.yml. Reuses the already compiled,
signed v0.46 APK; it does not re-download MarianMT or rebuild the 390 MB EXE.


## Actual Android 9 CI proof — passed, 2026-11-16

GitHub Actions run 43956782456 completed both Windows desktop GUI and
Android 9 emulator jobs successfully. The *real* emulator framebuffer
showed HDMI/KATMAN/TESTI (3/3) over Android HOME, and the 60-second
test overlay was automatically removed. The production Python LAN
server paired via PIN, received a real Android ACK, and the actual
Android HOME screenshot contained TURKCE/ALTYAZI/DOGRULAMA (3/3).

Artifact ID 14272148481: crps-android9-emulator-evidence, SHA-256
05462333f8b1a6647acd531a8a7365ebd9b8b3c35ff6f6b22d6a9e9a6c75a0e8.

This is Android HOME compositing, not vendor HDMI input compositing.
The TV proof phrase is synthetic and not an ONVO game subtitle.
Real MarianMT Windows CI acceptance exists separately.
