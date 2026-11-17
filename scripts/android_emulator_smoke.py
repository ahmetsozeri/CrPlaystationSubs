#!/usr/bin/env python3
"""REAL Android 9 emulator smoke for the compiled TV APK, not HDMI proof.

Runs the APK's actual MainActivity and its user-facing HDMI probe on an
Android API 28 emulator. Confirms foreground service + overlay WINDOW state;
does not simulate HDMI hardware, a PlayStation, or a live Windows connection.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from android_visible_overlay_evidence import capture_visible_text, foreground_changed_from_tv
import re
import subprocess
import time
import xml.etree.ElementTree as ET

PKG = "com.crplaystationsubs.tv"
ACTIVITY = f"{PKG}/.MainActivity"
LABEL = "HDMI katman testi"
OVERLAY_TYPE = "2038"  # TYPE_APPLICATION_OVERLAY, API 26+

def adb(*args, check=True, timeout=50):
    result = subprocess.run(["adb", *args], capture_output=True, text=True,
                            encoding="utf-8", errors="replace", timeout=timeout)
    if check and result.returncode:
        raise RuntimeError("adb " + " ".join(args) + ": " +
                           (result.stderr or result.stdout)[-500:])
    return result.stdout

def get_ui():
    adb("shell", "uiautomator", "dump", "/sdcard/crps_screen.xml", timeout=35)
    xml = adb("shell", "cat", "/sdcard/crps_screen.xml", timeout=15)
    at = xml.find("<?xml")
    if at < 0:
        raise RuntimeError("UiAutomator returned no Android XML hierarchy")
    return ET.fromstring(xml[at:])

def find_control_node(root, label):
    for node in root.iter("node"):
        title = node.attrib.get("text", "") or node.attrib.get("content-desc", "")
        if label in title:
            return node
    return None


def find_control(root, label):
    for node in root.iter("node"):
        title = node.attrib.get("text", "") or node.attrib.get("content-desc", "")
        if label in title:
            bounds = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]",
                                  node.attrib.get("bounds", ""))
            if bounds:
                x1, y1, x2, y2 = map(int, bounds.groups())
                if x2 > x1 and y2 > y1:
                    return (x1+x2)//2, (y1+y2)//2
    return None

def tap_control(title):
    # Actual TV setup lives in a ScrollView. Accessibility XML only contains
    # visible nodes on some Android versions, so scroll to find the button.
    for retry in range(8):
        root = get_ui()
        target = find_control(root, title)
        if target is not None:
            adb("shell", "input", "tap", str(target[0]), str(target[1]))
            return True
        adb("shell", "input", "swipe", "480", "1400", "480", "360", "360")
        time.sleep(0.8)
    return False

def focus_and_click_with_tv_remote(title: str, *, max_moves: int = 24):
    """Use actual D-pad moves + OK, never an adb touchscreen tap.

    A TV has no touchscreen. Android emulator tap-based success does NOT
    establish that a real TV remote can reach the HDMI button. Capture
    navigation trace so a failure distinguishes focus vs service/permission.
    """
    trace = []
    for move in range(max_moves + 1):
        tree = get_ui()
        selected = [(node.attrib.get("text", ""), node.attrib.get("class", ""))
                    for node in tree.iter("node")
                    if node.attrib.get("focused") == "true"]
        trace.append({"move": move, "focused": selected[:4]})
        if any(title in name and widget.endswith("Button")
               for name, widget in selected):
            adb("shell", "input", "keyevent", "23")  # DPAD_CENTER (OK)
            return trace
        if move < max_moves:
            adb("shell", "input", "keyevent", "20")  # DPAD_DOWN
            time.sleep(0.25)
    raise RuntimeError("TV remote could not focus '" + title
                       + "' after " + str(max_moves)
                       + " DPAD_DOWN presses; navigation=" + repr(trace[-8:]))

def overlay_window_registered(windows: str) -> bool:
    """The overlay window may exist but be deliberately invisible before SHOW.

    Registering an invisible TextView is correct; the real screenshot after
    receiving a caption proves whether a SHOW is actually visible.
    """
    entries = re.split(r"(?=^\s*Window #\d+ Window\{)", windows,
                       flags=re.MULTILINE)
    for piece in entries:
        if (re.search(r"\bpackage=com\.crplaystationsubs\.tv\b", piece) and
                re.search(r"\bty=(?:APPLICATION_OVERLAY|2038)\b", piece)):
            return True
    return False


def overlay_attached(windows):
    """Recognize the actual Android WindowManager overlay, not a service.

    Android 9's dumpsys calls it ty=APPLICATION_OVERLAY (symbolic), rather
    than numeric ty=2038. Verify the actual window belongs to our app, has
    a drawn surface and is visible. A service without a window must fail.
    """
    entries = re.split(r"(?=^\s*Window #\d+ Window\{)", windows,
                       flags=re.MULTILINE)
    for piece in entries:
        if not re.search(r"\bpackage=com\.crplaystationsubs\.tv\b", piece):
            continue
        if not re.search(r"\bty=(?:APPLICATION_OVERLAY|2038)\b", piece):
            continue
        if ("Surface: shown=true" in piece and
                re.search(r"\bisVisible=true\b", piece)):
            return True
    return False


def private_service_denied(output: str) -> bool:
    """Android shell must NOT start our non-exported foreground service.

    The actual app UI remains the only supported route. An earlier CI job
    tried direct 'adb am start-foreground-service' and failed; that is the
    correct security boundary, not a production Android crash.
    """
    lowered = output.lower()
    return ("not exported" in lowered or
            "permission denial" in lowered or
            "permission not exported" in lowered or
            "not allowed to start service" in lowered)


def require_private_service() -> bool:
    attempt = subprocess.run(["adb", "shell", "am", "start-foreground-service",
                              "-n", f"{PKG}/.OverlayService"],
                             capture_output=True, text=True, timeout=15)
    message = attempt.stdout + "\n" + attempt.stderr
    # A status code by itself is not evidence: Android may print an error and
    # return zero. Explicit permission denial is mandatory.
    return private_service_denied(message)


def wait_for_probe_cleanup(*, max_seconds: int = 77) -> bool:
    """The owner-created visible test layer must disappear after 60 seconds."""
    until = time.monotonic() + max_seconds
    while time.monotonic() < until:
        windows = adb("shell", "dumpsys", "window", "windows", timeout=25)
        if not overlay_attached(windows):
            return True
        time.sleep(2)
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apk", type=Path, required=True)
    ap.add_argument("--output", type=Path, default=Path("android-emulator-evidence"))
    args = ap.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    evidence = {"schema": 1, "android_api": 28, "compiled_apk": str(args.apk),
                "apk_installed": False, "activity_launched": False,
                "ui_control_found": False, "overlay_permission_granted": False,
                "external_private_service_denied": False,
                "hdmi_probe_auto_expired": False,
                "foreground_service_running": False, "overlay_window_type_2038": False,
                "background_app_visible_overlay_pixels": False,
                "actual_hdmi_tested": False, "real_ps5_tested": False,
                "status": "blocked"}
    try:
        if not args.apk.is_file():
            raise RuntimeError("Compiled Android APK is absent")
        sdk = adb("shell", "getprop", "ro.build.version.sdk").strip()
        if sdk != "28":
            raise RuntimeError("Expected Android 9 (API 28), emulator reports " + sdk)
        adb("install", "-r", str(args.apk), timeout=120)
        evidence["apk_installed"] = True
        adb("shell", "am", "start", "-W", "-n", ACTIVITY)
        time.sleep(3)
        activity = adb("shell", "dumpsys", "activity", "activities", timeout=25)
        process = adb("shell", "pidof", PKG, check=False).strip()
        if not process or PKG not in activity:
            raise RuntimeError("MainActivity did not start and remain running")
        evidence["activity_launched"] = True
        evidence["initial_activity_pid"] = process
        initial_ui = get_ui()
        evidence["initial_screen_title"] = bool(find_control(initial_ui, "CrPlaystationSubs TV"))
        if not evidence["initial_screen_title"]:
            raise RuntimeError("MainActivity visible screen heading missing")
        diagnostic = find_control_node(initial_ui, "KUMANDA TESTİ")
        evidence["remote_button_in_hierarchy"] = diagnostic is not None
        evidence["remote_button_initial_focus"] = (diagnostic.attrib.get("focused") == "true"
                                                    if diagnostic is not None else False)
        (args.output / "remote_before.xml").write_text(ET.tostring(initial_ui, encoding="unicode"), encoding="utf-8")
        # A real DPAD_CENTER button event, NOT touch emulation.
        adb("shell", "input", "keyevent", "23")
        time.sleep(0.9)
        after_ui = get_ui()
        (args.output / "remote_after.xml").write_text(ET.tostring(after_ui, encoding="unicode"), encoding="utf-8")
        evidence["remote_dpad_ok_visible"] = bool(find_control(after_ui, "OK algılandı"))
        if not evidence["remote_dpad_ok_visible"]:
            evidence["focused_after_ok"] = [
                (node.attrib.get("text","")[:90],node.attrib.get("class",""))
                for node in after_ui.iter("node") if node.attrib.get("focused") == "true"
            ][:5]
            screenshot = subprocess.run(["adb","exec-out","screencap","-p"],
                                        capture_output=True, timeout=25)
            if screenshot.returncode == 0 and screenshot.stdout.startswith(b"\x89PNG"):
                (args.output / "remote_after.png").write_bytes(screenshot.stdout)
        if not evidence["remote_dpad_ok_visible"]:
            raise RuntimeError("TV remote DPAD_CENTER did not visibly activate KUMANDA TESTI")
        evidence["pinned_permission_visible"] = bool(find_control(
            get_ui(), "KATMAN İZNİ"))
        if not evidence["pinned_permission_visible"]:
            raise RuntimeError("TV permission feedback hidden on unscrolled screen")
        adb("shell", "appops", "set", PKG, "SYSTEM_ALERT_WINDOW", "allow")
        ops = adb("shell", "appops", "get", PKG, "SYSTEM_ALERT_WINDOW")
        evidence["overlay_permission_granted"] = "allow" in ops.lower()
        if not evidence["overlay_permission_granted"]:
            raise RuntimeError("Android 9 overlay permission was not granted")
        # A shell process cannot own our private foreground service. This
        # regression protects the non-exported Android manifest contract.
        evidence["external_private_service_denied"] = require_private_service()
        if not evidence["external_private_service_denied"]:
            raise RuntimeError("Android external app was not explicitly denied private OverlayService start")
        # The user reported that permission/HDMI buttons gave no response.
        # Prove both buttons respond to the ACTUAL D-pad remote, not touch.
        evidence["permission_dpad_navigation"] = focus_and_click_with_tv_remote(
            "Altyazı katmanı iznini aç", max_moves=8)
        # Let Android finish the button click and the main-thread focus handoff.
        time.sleep(0.45)
        permission_ui = get_ui()
        (args.output / "permission_after.xml").write_text(
            ET.tostring(permission_ui, encoding="unicode"), encoding="utf-8")
        evidence["permission_dpad_feedback_visible"] = bool(
            find_control(permission_ui, "Katman izni zaten verilmiş"))
        evidence["permission_action_banner_visible"] = bool(
            find_control(permission_ui, "SON İŞLEM:"))
        if not evidence["permission_dpad_feedback_visible"]:
            # Visible short labels only; no pairing PIN is entered yet.
            evidence["permission_feedback_debug"] = [
                node.attrib.get("text", "")[:90] for node in permission_ui.iter("node")
                if ("KATMAN" in node.attrib.get("text", "") or
                    "İŞLEM" in node.attrib.get("text", "") or
                    "BASILDI" in node.attrib.get("text", "") or
                    "Katman" in node.attrib.get("text", ""))
            ][:8]
            raise RuntimeError("Remote activated overlay permission button but no visible feedback")
        evidence["hdmi_dpad_navigation"] = focus_and_click_with_tv_remote(
            LABEL, max_moves=8)
        evidence["hdmi_started_with_real_dpad_center"] = True
        evidence["ui_control_found"] = True
        # User-facing 60-second timer; inspect before it naturally expires.
        for _ in range(12):
            services = adb("shell", "dumpsys", "activity", "services", PKG, timeout=25)
            windows = adb("shell", "dumpsys", "window", "windows", timeout=25)
            evidence["foreground_service_running"] = "OverlayService" in services
            evidence["overlay_window_type_2038"] = overlay_attached(windows)
            if evidence["foreground_service_running"] and evidence["overlay_window_type_2038"]:
                break
            time.sleep(1)
        (args.output / "windows.txt").write_text(windows[-60000:], encoding="utf-8")
        (args.output / "services.txt").write_text(services[-30000:], encoding="utf-8")
        if not evidence["foreground_service_running"]:
            raise RuntimeError("Actual overlay foreground service did not run")
        if not evidence["overlay_window_type_2038"]:
            raise RuntimeError("No TYPE_APPLICATION_OVERLAY window attached to Android WindowManager")
        # A drawn WindowManager surface is weaker than a screenshot.
        # Prove that the overlay remains composited over another Android app
        # while HOME, not MainActivity, owns the foreground.
        adb("shell", "input", "keyevent", "3")
        time.sleep(1.5)
        foreground = adb("shell", "dumpsys", "activity", "activities", timeout=25)
        evidence["other_app_foreground"] = foreground_changed_from_tv(foreground, PKG)
        if not evidence["other_app_foreground"]:
            raise RuntimeError("Foreground Android application did not change to launcher")
        background_windows = adb("shell", "dumpsys", "window", "windows", timeout=25)
        evidence["overlay_window_survives_home"] = overlay_attached(background_windows)
        if not evidence["overlay_window_survives_home"]:
            raise RuntimeError("Overlay window disappeared when another Android app took focus")
        pixels = capture_visible_text(args.output, "hdmi_probe_over_launcher",
                                      expected=("HDMI", "KATMAN", "TESTI"), minimum=2)
        evidence["background_app_visible_overlay_pixels"] = pixels["visible_text_confirmed"]
        evidence["screenshot_ocr"] = pixels
        if not evidence["background_app_visible_overlay_pixels"]:
            raise RuntimeError("HDMI probe text absent from actual Android emulator screenshot")
        # A foreground service must NOT leave a permanent overlay after the
        # promised 60-second HDMI diagnostic ends. No PIN means no active
        # listener in this first phase. The owner starts and stops the probe.
        evidence["hdmi_probe_auto_expired"] = wait_for_probe_cleanup()
        if not evidence["hdmi_probe_auto_expired"]:
            raise RuntimeError("HDMI diagnostic overlay remained visible after 60-second expiry")
        evidence["status"] = "passed_android_9_emulator_only"
    except Exception as exc:
        evidence["error"] = type(exc).__name__ + ": " + str(exc)[:600]
    finally:
        (args.output / "evidence.json").write_text(
            json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps(evidence, ensure_ascii=False, indent=2))
    return 0 if evidence["status"] == "passed_android_9_emulator_only" else 2

if __name__ == "__main__":
    raise SystemExit(main())
