package com.crplaystationsubs.tv;

/**
 * Never display a caption after it expired while waiting for Android's UI.
 *
 * Server time is not compared with device wall clock: they are not synchronized.
 * The server's remaining_ms is a relative TTL captured when the event was
 * served. We only subtract local monotonic time spent waiting in the Android
 * network-to-UI handoff. Network transport latency remains unmeasured here.
 * No Android dependencies; the production calculation is JVM-testable.
 */
public final class CaptionPresentationClock {
    private CaptionPresentationClock() { }

    public static long remainingAfterUiWait(long fromServerMs,
                                             long arrivedMonotonicMs,
                                             long nowMonotonicMs) {
        if (fromServerMs <= 0 || arrivedMonotonicMs < 0 ||
                nowMonotonicMs < arrivedMonotonicMs) return 0;
        long waited = nowMonotonicMs - arrivedMonotonicMs;
        if (waited >= fromServerMs) return 0;
        return Math.min(10000L, fromServerMs - waited);
    }
}
