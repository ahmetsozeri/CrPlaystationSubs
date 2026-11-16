package com.crplaystationsubs.tv;

public final class HdmiOverlayProbeTest {
    private static int checked = 0;
    private static void check(boolean truth, String message) {
        if (!truth) throw new AssertionError(message);
        checked++;
    }
    public static void main(String[] args) {
        HdmiOverlayProbe probe = new HdmiOverlayProbe(1000L);
        check(probe.isActive(1000), "initially active");
        check(probe.remainingMs(1000) == 60000, "exact 60s");
        check(probe.remainingMs(1001) == 59999, "monotonic remaining");
        check(probe.overlayText(1000).contains("HDMI KATMAN TESTİ"), "distinct test label");
        check(probe.overlayText(1000).contains("60 saniye"), "initial text");
        check(probe.overlayText(1001).contains("60 saniye"), "seconds rounded up");
        check(probe.overlayText(2000).contains("59 saniye"), "next second");
        check(probe.remainingMs(60999) == 1, "1 millisecond remaining");
        check(probe.overlayText(60999).contains("1 saniye"), "last visible text");
        check(!probe.isActive(61000), "expires exactly at 60s");
        check(probe.overlayText(61000).isEmpty(), "no stale test caption");
        check(probe.remainingMs(Long.MAX_VALUE) == 0, "overflow-safe expiration");
        check(probe.remainingMs(0) == 0, "invalid backwards clock");
        try { new HdmiOverlayProbe(-1); throw new AssertionError("negative start accepted"); }
        catch (IllegalArgumentException expected) { checked++; }
        System.out.println("HdmiOverlayProbe: " + checked + "/" + checked + " host JVM checks passed");
    }
}
