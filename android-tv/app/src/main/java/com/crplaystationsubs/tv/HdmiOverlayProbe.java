package com.crplaystationsubs.tv;

/**
 * Independent HDMI overlay visibility probe (not a video decoder).
 *
 * A user can run this without a PC, pairing or a PS5 connection, switch the TV
 * to HDMI, and inspect whether Android's TYPE_APPLICATION_OVERLAY is actually
 * composited on top of the TV's external HDMI input. Some TVs use vendor video
 * pipelines which do NOT composite ordinary Android overlays onto HDMI.
 * This class intentionally owns no device APIs and is JVM-testable.
 */
public final class HdmiOverlayProbe {
    public static final long DURATION_MS = 60_000L;
    private final long startedMonoMs;

    public HdmiOverlayProbe(long startedMonoMs) {
        if (startedMonoMs < 0) throw new IllegalArgumentException("Monotonic timestamp required");
        this.startedMonoMs = startedMonoMs;
    }

    public long remainingMs(long nowMonoMs) {
        if (nowMonoMs < startedMonoMs) return 0;
        long elapsed = nowMonoMs - startedMonoMs;
        return elapsed >= DURATION_MS ? 0 : DURATION_MS - elapsed;
    }

    public boolean isActive(long nowMonoMs) { return remainingMs(nowMonoMs) > 0; }

    public String overlayText(long nowMonoMs) {
        long remain = remainingMs(nowMonoMs);
        if (remain == 0) return "";
        long seconds = (remain + 999) / 1000;
        return "CrPlaystationSubs • HDMI KATMAN TESTİ\n"
                + "Bu yazı HDMI girişinde görünüyorsa Android katmanı görüntüleniyor.\n"
                + "Kalan süre: " + seconds + " saniye";
    }
}
