"""Pure parser regressions for real Android 9 WindowManager output."""
import unittest
from android_emulator_smoke import overlay_attached, overlay_window_registered, private_service_denied

HEADER = """WINDOW MANAGER WINDOWS (dumpsys window windows)
  Window #0 Window{123 u0 com.android.systemui}:
    mOwnerUid=10032 package=com.android.systemui appop=NONE
    mAttrs={(0,0) ty=STATUS_BAR fmt=TRANSLUCENT}
    Surface: shown=true
    isVisible=true
  Window #1 Window{456 u0 com.crplaystationsubs.tv}:
    mOwnerUid=10086 package=com.crplaystationsubs.tv appop=SYSTEM_ALERT_WINDOW
    mAttrs={(0,210)(fillxwrap) ty=APPLICATION_OVERLAY fmt=TRANSLUCENT
      fl=NOT_FOCUSABLE NOT_TOUCHABLE}
    Surface: shown=true layer=0 alpha=1.0
    mDrawState=HAS_DRAWN
    isVisible=true
  Window #2 Window{789 u0 com.crplaystationsubs.tv/.MainActivity}:
    mOwnerUid=10086 package=com.crplaystationsubs.tv appop=NONE
    mAttrs={(0,0)(fillxfill) ty=BASE_APPLICATION}
    Surface: shown=true
    isVisible=true
"""

class OverlayWindowParserTests(unittest.TestCase):
    def test_external_service_start_is_rejected_by_os(self):
        self.assertTrue(private_service_denied(
            "Error: Requires permission not exported from uid 10067"))
        self.assertTrue(private_service_denied(
            "java.lang.SecurityException: Permission Denial: not exported"))
        self.assertFalse(private_service_denied("Starting service: Intent { cmp=app/Service }"))
        self.assertFalse(private_service_denied("Success"))

    def test_android9_symbolic_overlay_with_visible_surface(self):
        self.assertTrue(overlay_attached(HEADER))

    def test_api26_numeric_overlay_type(self):
        self.assertTrue(overlay_attached(HEADER.replace(
            "ty=APPLICATION_OVERLAY", "ty=2038")))

    def test_no_overlay_only_main_activity(self):
        data = HEADER.replace("ty=APPLICATION_OVERLAY", "ty=BASE_APPLICATION")
        self.assertFalse(overlay_attached(data))

    def test_registered_empty_window_is_not_false_visible_proof(self):
        empty = HEADER.replace("Surface: shown=true layer=0", "Surface: shown=false layer=0")
        self.assertTrue(overlay_window_registered(empty))
        self.assertFalse(overlay_attached(empty))
        self.assertFalse(overlay_window_registered(empty.replace(
            "ty=APPLICATION_OVERLAY", "ty=BASE_APPLICATION")))

    def test_overlay_window_exists_but_no_surface(self):
        self.assertFalse(overlay_attached(HEADER.replace(
            "Surface: shown=true layer=0", "Surface: shown=false layer=0")))

    def test_overlay_window_invisible(self):
        before, after = HEADER.split("  Window #2 ")
        before = before.replace("    isVisible=true\n  Window #2 ", "    isVisible=false\n  Window #2 ")
        self.assertFalse(overlay_attached(before.replace(
            "    isVisible=true\n", "    isVisible=false\n") + "  Window #2 " + after))

    def test_unrelated_app_overlay_not_claimed(self):
        wrong = HEADER.replace("Window #1 Window{456 u0 com.crplaystationsubs.tv}",
                               "Window #1 Window{456 u0 com.other.tv}").replace(
            "mOwnerUid=10086 package=com.crplaystationsubs.tv appop=SYSTEM_ALERT_WINDOW",
            "mOwnerUid=10086 package=com.other.tv appop=SYSTEM_ALERT_WINDOW")
        self.assertFalse(overlay_attached(wrong))

if __name__ == "__main__":
    unittest.main()
