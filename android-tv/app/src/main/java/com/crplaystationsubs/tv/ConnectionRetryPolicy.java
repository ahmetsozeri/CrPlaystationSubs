package com.crplaystationsubs.tv;

/** Bounded reconnection: fast recovery from short Wi-Fi hiccups, no busy loop. */
public final class ConnectionRetryPolicy {
    private int consecutiveFailures = 0;

    /** Delay after one failed poll; 350, 700, 1400, 2800, then 4000 ms. */
    public synchronized long nextDelayMs() {
        consecutiveFailures = Math.min(20, consecutiveFailures + 1);
        return Math.min(4000L, 350L << Math.min(4, consecutiveFailures - 1));
    }

    public synchronized void succeeded() { consecutiveFailures = 0; }
    public synchronized int failures() { return consecutiveFailures; }
}
