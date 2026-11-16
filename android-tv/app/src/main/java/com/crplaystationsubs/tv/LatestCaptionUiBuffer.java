package com.crplaystationsubs.tv;

/**
 * Bounded hand-off from the network polling thread to Android's UI thread.
 *
 * A busy UI can fall several spoken lines behind even if the server keeps
 * current timestamps. Never enqueue an unbounded set of stale captions:
 * replace one not-yet-rendered event with the newest event, then render only
 * that event. CaptionOrderGuard still decides whether the accepted event is
 * newer than the current session/source/event tuple.
 *
 * This class has no Android dependencies and is JVM-regression-testable.
 */
final class LatestCaptionUiBuffer<T> {
    private T latest;
    private boolean scheduled;
    private long replaced;

    /** Submit latest event; true means the caller should post one UI drain. */
    synchronized boolean offer(T item) {
        if (item == null) throw new IllegalArgumentException("UI event required");
        if (latest != null) replaced++;
        latest = item;
        if (scheduled) return false;
        scheduled = true;
        return true;
    }

    /** UI only. New arrival after drain triggers a fresh post by offer(). */
    synchronized T take() {
        T value = latest;
        latest = null;
        scheduled = false;
        return value;
    }

    synchronized void clear() {
        latest = null;
        // Existing scheduled runnable can drain null; don't enqueue another
        // runnable until that one takes the cleared queue.
    }

    synchronized long replacedCount() { return replaced; }
}
