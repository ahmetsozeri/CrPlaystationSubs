"""Static TV remote UX contract, not physical hardware acceptance."""
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parents[1]
MAIN=(ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv/MainActivity.java').read_text(encoding='utf-8')
SERVICE=(ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv/OverlayService.java').read_text(encoding='utf-8')
EMULATOR=(ROOT/'scripts/android_emulator_smoke.py').read_text(encoding='utf-8')
class RemoteUiTests(unittest.TestCase):
    def test_action_banner_pinned_above_scroll(self):
        self.assertLess(MAIN.index('outer.addView(state);'), MAIN.index('outer.addView(scroll,'))
        self.assertNotIn('root.addView(state);',MAIN)
    def test_permission_feedback_pinned(self):
        self.assertIn('outer.addView(permissionState);',MAIN)
        self.assertIn('KATMAN İZNİ VERİLMEDİ',MAIN)
        self.assertIn('Settings.canDrawOverlays(this)',MAIN)
    def test_remote_ok_visible_feedback(self):
        self.assertIn('KUMANDA TESTİ',MAIN)
        self.assertIn('OK algılandı:',MAIN)
        self.assertIn('remoteTest.setFocusableInTouchMode(true)',MAIN)
        self.assertIn('outer.addView(remoteTest);',MAIN)
        self.assertNotIn('root.addView(remoteTest);',MAIN)
        self.assertIn('onWindowFocusChanged(boolean hasFocus)',MAIN)
        self.assertIn('remoteTestButton.requestFocus()',MAIN)
        self.assertIn('dispatchKeyEvent(KeyEvent event)',MAIN)
        self.assertIn('remoteTestButton.performClick()',MAIN)
        self.assertIn('BASILDI:',MAIN)
    def test_returning_from_vendor_permission_settings_focuses_hdmi(self):
        self.assertIn('overlayPermissionRequestPending = true;', MAIN)
        self.assertIn('overlayPermissionRequestPending = false;', MAIN)
        self.assertIn('hdmiShortcutButton.post(() -> hdmiShortcutButton.requestFocus())', MAIN)
        self.assertIn('Katman izni VERİLMEDİ', MAIN)
        self.assertIn('başlatmak için OK', MAIN)

    def test_authorized_permission_automatically_focuses_next_hdmi_button(self):
        self.assertIn('hdmiShortcut.post(() ->', MAIN)
        self.assertIn('hdmiShortcut.requestFocus()', MAIN)
        self.assertIn('HDMI TESTİ SEÇİLDİ', MAIN)
        # Clicking permission may move focus, but MUST NOT auto-run the probe.
        self.assertIn('Button hdmiShortcut = button(', MAIN)
        self.assertIn('startHdmiTest()', MAIN)

    def test_last_user_action_is_not_overwritten_by_focus_hint(self):
        self.assertIn('outer.addView(lastActionState);', MAIN)
        self.assertIn('lastActionState.setText("SON İŞLEM: " + message)', MAIN)
        self.assertIn('b.setOnFocusChangeListener', MAIN)
        self.assertLess(MAIN.index('outer.addView(lastActionState);'),
                        MAIN.index('outer.addView(scroll,'))

    def test_permission_and_hdmi_buttons_are_pinned_before_scroll(self):
        self.assertIn('outer.addView(permissionShortcut);', MAIN)
        self.assertIn('outer.addView(hdmiShortcut);', MAIN)
        self.assertNotIn('root.addView(overlay);', MAIN)
        self.assertLess(MAIN.index('outer.addView(remoteTest);'),
                        MAIN.index('outer.addView(permissionShortcut);'))
        self.assertLess(MAIN.index('outer.addView(permissionShortcut);'),
                        MAIN.index('outer.addView(hdmiShortcut);'))
        self.assertLess(MAIN.index('outer.addView(hdmiShortcut);'),
                        MAIN.index('outer.addView(scroll,'))
    def test_dpad_focus_chain_reaches_hdmi_without_edit_boxes(self):
        self.assertIn('remoteTest.setNextFocusDownId(permissionShortcut.getId())', MAIN)
        self.assertIn('permissionShortcut.setNextFocusDownId(hdmiShortcut.getId())', MAIN)
        self.assertIn('hdmiShortcut.setNextFocusUpId(permissionShortcut.getId())', MAIN)
    def test_emulator_uses_real_dpad_for_hdmi_activation(self):
        self.assertIn('focus_and_click_with_tv_remote(\n            LABEL, max_moves=8)', EMULATOR)
        self.assertIn('"keyevent", "20"', EMULATOR)
        self.assertNotIn('if not tap_control(LABEL):', EMULATOR)
        self.assertIn('permission_dpad_feedback_visible', EMULATOR)
        self.assertIn('permission_dpad_navigation', EMULATOR)
        self.assertIn('focus_and_click_with_tv_remote(', EMULATOR)

    def test_lan_fields_have_accessibility_identity_not_order(self):
        self.assertIn('hostBox.setContentDescription("CRPS Windows IP address")',MAIN)
        self.assertIn('portBox.setContentDescription("CRPS Windows port")',MAIN)
        self.assertIn('pinBox.setContentDescription("CRPS pairing PIN")',MAIN)
        # PIN itself must never be placed in the accessibility label.
        self.assertNotIn('pinBox.setContentDescription(pinBox.getText()',MAIN)

    def test_vendor_permission_settings_fallback(self):
        self.assertIn('Settings.ACTION_APPLICATION_DETAILS_SETTINGS',MAIN)
        self.assertIn('HDMI testi izin olmadan çalışmaz',MAIN)
    def test_overlay_service_reports_failure(self):
        self.assertIn('diag_overlay_error',SERVICE)
        self.assertIn('Pencere hatası:',SERVICE)
        self.assertIn('hdmi_probe_started_epoch',MAIN)
    def test_dpad_center_required_by_android_emulator(self):
        self.assertIn('"keyevent", "23"',EMULATOR)
        self.assertIn('remote_dpad_ok_visible',EMULATOR)
        self.assertIn('pinned_permission_visible',EMULATOR)
        self.assertIn('"actual_hdmi_tested": False',EMULATOR)
if __name__=='__main__':unittest.main()
