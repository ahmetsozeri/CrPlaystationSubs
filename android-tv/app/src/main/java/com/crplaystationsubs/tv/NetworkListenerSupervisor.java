package com.crplaystationsubs.tv;

/**
 * One network polling thread per service instance, with a restartable lifecycle.
 *
 * If a malformed host, revoked login, or transport failure causes the worker
 * to exit, the user may press Start again after fixing the settings. Avoid
 * retaining a permanently-dead Thread reference that prevents reconnection.
 *
 * Android-independent, but the production OverlayService uses this class.
 */
final class NetworkListenerSupervisor {
    private Thread active;
    private String connectionKey;
    private long generations;

    synchronized boolean startIfIdle(Runnable worker) {
        if (worker == null) throw new IllegalArgumentException("Listener worker required");
        if (active != null && active.isAlive()) return false;
        return replaceWorker("", worker);
    }

    /**
     * Start on the selected Windows host/port/token. Re-pairing or selecting a
     * different PC retires the old reader immediately, even if its HTTP poll
     * remains blocked until its socket timeout. Older callbacks must check
     * isCurrent(Thread) before touching any UI or pairing preferences.
     * The key stays in memory and must never be logged or sent on the LAN.
     */
    synchronized boolean startForConnection(String key, Runnable worker) {
        if (key == null || key.isEmpty() || worker == null) {
            throw new IllegalArgumentException("Connection and reader required");
        }
        if (active != null && active.isAlive() && key.equals(connectionKey)) return false;
        return replaceWorker(key, worker);
    }

    private boolean replaceWorker(String key, Runnable worker) {
        Thread previous = active;
        final long next = ++generations;
        Thread created = new Thread(() -> {
            try {
                worker.run();
            } finally {
                completed(Thread.currentThread(), next);
            }
        }, "crps-tv-listener");
        active = created;
        connectionKey = key;
        try {
            created.start();
        } catch (RuntimeException | Error failure) {
            if (active == created) {
                active = null;
                connectionKey = null;
            }
            throw failure;
        }
        if (previous != null && previous != created) previous.interrupt();
        return true;
    }

    /** Reject callbacks from a retired reader, even when its blocked I/O wakes later. */
    synchronized boolean isCurrent(Thread worker) {
        return worker != null && active == worker && worker.isAlive();
    }

    private synchronized void completed(Thread finished, long generation) {
        if (generations == generation && active == finished) {
            active = null;
            connectionKey = null;
        }
    }

    synchronized void stop() {
        generations++;
        Thread thread = active;
        active = null;
        connectionKey = null;
        if (thread != null) thread.interrupt();
    }

    synchronized boolean isActive() {
        return active != null && active.isAlive();
    }
}
