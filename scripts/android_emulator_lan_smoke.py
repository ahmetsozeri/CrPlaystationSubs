#!/usr/bin/env python3
"""Actual Android 9 Ui/HTTP/overlay ACK integration against original Python LAN.

The native TV APK talks to the production LanServer class over the Android
emulator's private 10.0.2.2 host bridge. Only the subtitle payload is synthetic:
the test intentionally does NOT claim neural translation, physical TV or PS5.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
import sys
import time
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "windows"))
from crps.lan import EventBus, LanServer
from crps.contracts import TvEvent, new_session, now_epoch_ms
from android_emulator_smoke import adb, tap_control, get_ui, overlay_window_registered
from android_visible_overlay_evidence import capture_visible_text, foreground_changed_from_tv

PKG = "com.crplaystationsubs.tv"

def visible_fields():
    nodes = []
    for node in get_ui().iter("node"):
        if node.attrib.get("class") == "android.widget.EditText":
            b = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                             node.attrib.get("bounds", ""))
            if b:
                x1, y1, x2, y2 = map(int, b.groups())
                if x2>x1 and y2>y1:
                    nodes.append(((x1+x2)//2, (y1+y2)//2))
    return nodes

def type_field(xy, value):
    adb("shell", "input", "tap", str(xy[0]), str(xy[1]))
    adb("shell", "input", "text", value)
    adb("shell", "input", "keyevent", "4")  # hide input keyboard

def prefs():
    out = adb("shell", "run-as", PKG, "cat", "shared_prefs/crps_tv.xml",
              check=False, timeout=15)
    # No token is logged or included in CI evidence.
    def field(name):
        m = re.search(r'<string name="' + re.escape(name) + r'">([^<]*)</string>', out)
        return m.group(1) if m else ""
    return {"host": field("host"), "token_present": len(field("token")) >= 16}

def run(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    evidence = {
        "app": PKG, "android_version": "9", "production_lan_server": False,
        "real_android_http_pairing": False,
        "real_android_foreground_listener": False,
        "real_android_ack_received": False,
        "real_caption_pixels_over_other_android_app": False,
        "real_ps5_tested": False, "neural_model_tested_in_this_step": False,
        "external_hdmi_compositor_tested": False,
        "status": "blocked"
    }
    server = None
    try:
        bus = EventBus()
        server = LanServer(bus, host="0.0.0.0", port=8787, discovery_port=None)
        server.start()
        evidence["production_lan_server"] = True
        pin = server.gate.open()
        # The previous screenshot proof switched to HOME. Bring the publicly
        # exported MainActivity to foreground before editing setup fields.
        # Do NOT start the non-exported service directly through ADB.
        adb("shell", "am", "start", "-W", "-n", f"{PKG}/.MainActivity")
        time.sleep(1.0)
        # Get to the top of the setup screen even if prior HDMI probe scrolled.
        for _ in range(5):
            adb("shell", "input", "swipe", "500", "350", "500", "1480", "250")
        fields = visible_fields()
        if len(fields) < 3:
            raise RuntimeError("Could not locate actual Android host/port/PIN fields")
        type_field(fields[0], "10.0.2.2")
        # A vendor ScrollView reflows as Android's soft keyboard opens/closes.
        # Old cached screen coordinates may then tap a DIFFERENT EditText,
        # leaving PIN empty and making a correct LAN endpoint look broken.
        time.sleep(0.6)
        fields = visible_fields()
        if len(fields) < 3:
            raise RuntimeError("PIN field not visible after keyboard reflow")
        # Port is already 8787 on a fresh app; do not risk appending digits.
        type_field(fields[2], pin)
        time.sleep(0.6)
        # Confirm what Android's actual widgets hold, not what 'adb input text'
        # claimed to type. Never record or print the one-time secret PIN.
        ui = get_ui()
        edit_texts = [node.attrib.get("text", "") for node in ui.iter("node")
                      if node.attrib.get("class") == "android.widget.EditText"]
        evidence["host_field_entered"] = len(edit_texts) >= 3 and edit_texts[0] == "10.0.2.2"
        evidence["pin_field_filled"] = len(edit_texts) >= 3 and len(edit_texts[2]) == 6
        if not evidence["host_field_entered"] or not evidence["pin_field_filled"]:
            raise RuntimeError("Android form reflow prevented host/PIN entry")
        if not tap_control("Bilgisayarla eşleştir"):
            raise RuntimeError("Pairing button inaccessible on Android UI")
        for _ in range(12):
            time.sleep(0.75)
            cur = prefs()
            if cur["host"] == "10.0.2.2" and cur["token_present"]:
                evidence["real_android_http_pairing"] = True
                break
        if not evidence["real_android_http_pairing"]:
            screen = get_ui()
            messages = [node.attrib.get("text", "") for node in screen.iter("node")]
            evidence["pairing_ui_feedback"] = next((
                value[:160] for value in messages
                if value.startswith(("Eşleştirme başarısız", "Geçerli IPv4",
                                     "Bilgisayara bağlanılıyor", "Eşleştirme başarılı"))
            ), "not-visible")
            raise RuntimeError("Real Android app did not persist successful PIN pairing")
        if not tap_control("Altyazı gösterimini başlat"):
            raise RuntimeError("Start caption listener button inaccessible")
        for _ in range(10):
            svc = adb("shell", "dumpsys", "activity", "services", PKG)
            if "OverlayService" in svc and "isForeground=true" in svc:
                evidence["real_android_foreground_listener"] = True
                break
            time.sleep(0.5)
        if not evidence["real_android_foreground_listener"]:
            raise RuntimeError("Android TV caption listener is not running")
        # ACKs alone are not proof of Android cross-app visibility.
        adb("shell", "input", "keyevent", "3")  # HOME, not HDMI
        time.sleep(1.0)
        resumed = adb("shell", "dumpsys", "activity", "activities", timeout=25)
        evidence["different_foreground_app"] = foreground_changed_from_tv(resumed, PKG)
        if not evidence["different_foreground_app"]:
            raise RuntimeError("TV setup remains foreground, cross-app overlay untested")
        windows = adb("shell", "dumpsys", "window", "windows", timeout=25)
        evidence["registered_overlay_on_other_app"] = overlay_window_registered(windows)
        if not evidence["registered_overlay_on_other_app"]:
            raise RuntimeError("Android overlay window is not registered over launcher")
        # Before any SHOW event the TextView is intentionally INVISIBLE.
        # Only screenshot OCR after the LAN ACK may claim visible pixels.
        # The transport is real, the test caption is deliberately synthetic.
        # Nothing here is a substitute for the model's separate Windows tests.
        orig = new_session()
        for seq in range(1, 5):
            bus.send(TvEvent(seq=seq, session=orig, kind="show",
                             text="CI TURKCE ALTYAZI DOGRULAMA", source_seq=seq,
                             hold_ms=13000, created_epoch_ms=now_epoch_ms()))
            for _ in range(12):
                if bus.delivery_stats().acknowledged >= 1:
                    evidence["real_android_ack_received"] = True
                    break
                time.sleep(0.6)
            if evidence["real_android_ack_received"]:
                break
        if not evidence["real_android_ack_received"]:
            raise RuntimeError("Real Android overlay listener did not ACK a received LAN caption")
        # Verify visible pixels while another app is foreground. Window
        # attachment plus LAN ACK is not enough to establish drawn captions.
        rendered = capture_visible_text(output, "subtitle_over_launcher",
                         expected=("TURKCE", "ALTYAZI", "DOGRULAMA"), minimum=2)
        evidence["caption_screenshot_ocr"] = rendered
        evidence["real_caption_pixels_over_other_android_app"] = rendered["visible_text_confirmed"]
        if not evidence["real_caption_pixels_over_other_android_app"]:
            raise RuntimeError("LAN ACK was received but subtitle pixels were invisible")
        evidence["status"] = "passed_android_emulator_lan_ack_and_screenshot_only"
    except Exception as exc:
        evidence["error"] = type(exc).__name__ + ": " + str(exc)[:600]
    finally:
        if server:
            server.stop()
        (output / "lan_ack_evidence.json").write_text(
            json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(evidence, ensure_ascii=False, indent=2))
    return evidence["status"].startswith("passed_")

if __name__ == "__main__":
    import argparse
    args = argparse.ArgumentParser()
    args.add_argument("--output", default="android-emulator-evidence")
    cfg = args.parse_args()
    raise SystemExit(0 if run(cfg.output) else 2)
