# CrPlaystationSubs v0.48: ONVO remote and HDMI diagnosis
## Physical user observation
The user installed v0.47 on ONVO Android 9, did not see the HDMI test
overlay, and reported that the buttons gave no visible response or warning.

**This is not yet evidence that HDMI composition is impossible.**
The old MainActivity appended its only status TextView *after* a long scroll
form; warning messages were off-screen on TV. The actual permission state and
whether the Service created a WindowManager overlay were not physically
observed.

## Corrective changes
- Keep app action status and overlay permission state permanently visible
  above the scrollable controls. Every button immediately shows "BASILDI".
- Add a top "KUMANDA TESTI" control. Its actual OK activation increments
  a visible counter without any PC, PS5, PIN or network dependency.
- Focus it on startup and use 56dp minimum button height.
- When the Android TV vendor does not expose a general draw-over-apps
  permission page, try app-details settings. Do not claim permission granted.
- After requesting the 60-second HDMI overlay, show whether Android actually
  recorded an attached WindowManager view, or an explicit error class / lack
  of permission. App overlays may still not be composited on HDMI input.
- Require Android 9 emulator DPAD_CENTER keycode 23 to visibly trigger the
  remote OK test before any emulator HDMI/ack evidence may count as passing.

## Acceptance
1. New signed APK compiles and Android 9 emulator verifies DPAD_CENTER.
2. User verifies OK diagnostic + permission status on actual ONVO.
3. Only if Android reports an attached overlay window, switch to physical
   HDMI input and check for an actual visible test.
4. If confirmed hidden on HDMI but visible over Android home, recognize
   hardware/firmware composition limits, not an OCR/MarianMT defect.

No phone, WSL, capture card, online API, custom ROM or paid dependency
is part of this diagnosis. A native APK alone is **NOT** HDMI proof.
