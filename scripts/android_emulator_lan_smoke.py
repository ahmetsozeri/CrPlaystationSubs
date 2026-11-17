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

FIELD_NAMES = {
    "host": "CRPS Windows IP address",
    "port": "CRPS Windows port",
    "pin": "CRPS pairing PIN",
}

def find_labeled_field(root, label):
    """Select by accessible semantic identity, never by changing input order."""
    return next((node for node in root.iter("node")
                 if node.attrib.get("class") == "android.widget.EditText"
                 and node.attrib.get("content-desc") == label), None)

def field_summary(root):
    """Safe CI diagnostics: no IP/host value, PIN, or pairing token logged."""
    result = {}
    for key, label in FIELD_NAMES.items():
        node = find_labeled_field(root, label)
        result[key] = {
            "found": node is not None,
            "bounds": node.attrib.get("bounds", "") if node is not None else "",
            "focused": node.attrib.get("focused") == "true" if node is not None else False,
            "length": len(node.attrib.get("text", "")) if node is not None else 0,
        }
    return result

def enter_labeled_field(label, value, *, secret=False, max_tries=3):
    """Type into the same actual Android EditText after every keyboard reflow.

    Verify the widget text after entry, not merely 'adb input text' exit status.
    Never print or persist the PIN or an unredacted UI hierarchy.
    """
    for attempt in range(max_tries):
        root = get_ui()
        node = find_labeled_field(root, label)
        if node is None:
            raise RuntimeError("Android EditText not exposed: " + label)
        m = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                         node.attrib.get("bounds", ""))
        if not m:
            raise RuntimeError("Android EditText bounds invalid: " + label)
        x1, y1, x2, y2 = map(int, m.groups())
        if x2 <= x1 or y2 <= y1:
            raise RuntimeError("Android EditText bounds empty: " + label)
        adb("shell", "input", "tap", str((x1+x2)//2), str((y1+y2)//2))
        # Android edit focus must belong to the intended target even if the
        # soft keyboard unexpectedly shifts ScrollView and the tap is wrong.
        time.sleep(0.25)
        focused = find_labeled_field(get_ui(), label)
        if focused is None or focused.attrib.get("focused") != "true":
            adb("shell", "input", "keyevent", "4")
            time.sleep(0.2)
            continue
        # Fresh fields are empty (host/PIN), but retries may have typed a
        # partial value. Clear only the focused EditText, not a different one.
        existing_length = len(focused.attrib.get("text", ""))
        adb("shell", "input", "keyevent", "123")  # MOVE_END
        for _ in range(min(64, existing_length + 2)):
            adb("shell", "input", "keyevent", "67")  # DEL
        adb("shell", "input", "text", value)
        adb("shell", "input", "keyevent", "4")  # hide soft keyboard
        time.sleep(0.35)
        result = find_labeled_field(get_ui(), label)
        if result is None:
            continue
        actual = result.attrib.get("text", "")
        if (len(actual) == len(value) if secret else actual == value):
            return True
    return False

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
        # Re-enter the setup surface before targeting actual semantic fields.
        for _ in range(4):
            adb("shell", "input", "swipe", "500", "350", "500", "1480", "250")
        evidence["form_fields_before"] = field_summary(get_ui())
        evidence["host_field_entered"] = enter_labeled_field(
            FIELD_NAMES["host"], "10.0.2.2")
        # The port defaults to 8787; NEVER append to its current contents.
        port_node = find_labeled_field(get_ui(), FIELD_NAMES["port"])
        evidence["port_field_correct"] = (port_node is not None and
                                          port_node.attrib.get("text") == "8787")
        evidence["pin_field_filled"] = enter_labeled_field(
            FIELD_NAMES["pin"], pin, secret=True)
        evidence["form_fields_after"] = field_summary(get_ui())
        if not all((evidence["host_field_entered"],
                    evidence["port_field_correct"],
                    evidence["pin_field_filled"])):
            raise RuntimeError(
                "Android semantic field entry failed; see redacted form summary")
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
