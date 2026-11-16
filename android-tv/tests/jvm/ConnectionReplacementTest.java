package com.crplaystationsubs.tv;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;

/** Simulates re-pairing to another PC while the previous HTTP poll is blocked.
 *  The previous reader may ignore thread interrupts, like HttpURLConnection.
 *  Host JVM check, NOT an actual Android or ONVO execution. */
public final class ConnectionReplacementTest {
    static int checks;
    static void check(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
        checks++;
    }
    public static void main(String[] args) throws Exception {
        NetworkListenerSupervisor listener = new NetworkListenerSupervisor();
        CountDownLatch oldStarted = new CountDownLatch(1);
        CountDownLatch oldCanReturn = new CountDownLatch(1);
        CountDownLatch oldCompleted = new CountDownLatch(1);
        CountDownLatch newStarted = new CountDownLatch(1);
        AtomicBoolean staleAccepted = new AtomicBoolean(false);
        AtomicBoolean freshAccepted = new AtomicBoolean(false);
        AtomicInteger oldInterrupts = new AtomicInteger();
        try {
            check(listener.startForConnection("192.168.1.10:8787|old-private-token", () -> {
                Thread owner = Thread.currentThread();
                oldStarted.countDown();
                while (true) {
                    try {
                        oldCanReturn.await();
                        break;
                    } catch (InterruptedException ignored) {
                        // A blocked Android socket may ignore interrupts.
                        oldInterrupts.incrementAndGet();
                    }
                }
                staleAccepted.set(listener.isCurrent(owner));
                oldCompleted.countDown();
            }), "initial PC connection starts");
            check(oldStarted.await(2, TimeUnit.SECONDS), "old reader entered its socket wait");
            check(!listener.startForConnection("192.168.1.10:8787|old-private-token",
                    () -> { throw new AssertionError("duplicate reader"); }),
                    "same token and host must not create duplicate reader");
            check(listener.startForConnection("192.168.1.11:8787|new-private-token", () -> {
                freshAccepted.set(listener.isCurrent(Thread.currentThread()));
                newStarted.countDown();
            }), "different host or token replaces live reader");
            check(newStarted.await(2, TimeUnit.SECONDS), "new reader executed immediately");
            check(freshAccepted.get(), "new reader owns current network session");
            oldCanReturn.countDown();
            check(oldCompleted.await(2, TimeUnit.SECONDS), "old blocked poll eventually returns");
            check(!staleAccepted.get(), "old PC response rejected after reconnection");
            check(oldInterrupts.get() > 0, "old connection receives best-effort interruption");
            CountDownLatch reused = new CountDownLatch(1);
            check(listener.startForConnection("192.168.1.11:8787|new-private-token", () -> {
                reused.countDown();
            }), "completed reader can start again on same connection");
            check(reused.await(2, TimeUnit.SECONDS), "restarted reader executed");
            try { listener.startForConnection("", () -> {}); throw new AssertionError("empty identity accepted"); }
            catch (IllegalArgumentException expected) { check(true,"empty identity rejected"); }
            listener.stop();
            check(!listener.isCurrent(Thread.currentThread()), "stop invalidates ownership");
        } finally {
            oldCanReturn.countDown();
            listener.stop();
        }
        System.out.println("TV connection replacement: " + checks + "/" + checks +
                " JVM checks passed (NOT Android runtime)");
    }
}
