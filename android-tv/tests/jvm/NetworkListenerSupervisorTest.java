package com.crplaystationsubs.tv;

import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;

public final class NetworkListenerSupervisorTest {
    static int count = 0;
    static void check(boolean ok, String why) {
        if (!ok) throw new AssertionError(why);
        count++;
    }
    static void waitFor(BooleanTest flag, String reason) throws Exception {
        long limit = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
        while (!flag.get() && System.nanoTime() < limit) Thread.sleep(2);
        check(flag.get(), reason);
    }
    interface BooleanTest { boolean get(); }
    public static void main(String[] args) throws Exception {
        NetworkListenerSupervisor supervisor = new NetworkListenerSupervisor();
        AtomicInteger started = new AtomicInteger();
        CountDownLatch entered = new CountDownLatch(1);
        CountDownLatch exit = new CountDownLatch(1);
        try {
            check(supervisor.startIfIdle(() -> {
                started.incrementAndGet();
                entered.countDown();
                try {exit.await();} catch (InterruptedException ignored) {}
            }), "first start succeeds");
            check(entered.await(1, TimeUnit.SECONDS), "first worker actually entered");
            check(supervisor.isActive(), "listener remains alive");
            check(!supervisor.startIfIdle(() -> { throw new AssertionError("duplicate"); }),
                    "another Start does not create duplicate network reader");
            check(started.get() == 1, "only one network worker runs");
            exit.countDown();
            waitFor(() -> !supervisor.isActive(), "dead listener retires its reference");
            CountDownLatch second = new CountDownLatch(1);
            check(supervisor.startIfIdle(() -> {
                started.incrementAndGet();
                second.countDown();
            }), "Start can reconnect after failure/exit");
            check(second.await(1, TimeUnit.SECONDS), "new reader actually ran");
            waitFor(() -> !supervisor.isActive(), "completed listener is forgotten");
            check(started.get() == 2, "restart created one replacement");
            CountDownLatch waiting = new CountDownLatch(1);
            check(supervisor.startIfIdle(() -> {
                waiting.countDown();
                try {Thread.sleep(10000);} catch (InterruptedException ignored) {}
            }), "third listener starts");
            check(waiting.await(1, TimeUnit.SECONDS), "third reader entered");
            supervisor.stop();
            check(!supervisor.isActive(), "destroy interrupts and detaches listener");
            supervisor.stop();
            check(!supervisor.isActive(), "destroy can safely run again");
            try {supervisor.startIfIdle(null);throw new AssertionError("null allowed");}
            catch (IllegalArgumentException expected) {check(true, "bad worker rejected");}
        } finally { exit.countDown(); supervisor.stop(); }
        System.out.println("NetworkListenerSupervisor: " + count + "/" + count + " JVM checks passed");
    }
}
