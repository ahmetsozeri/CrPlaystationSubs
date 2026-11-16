package com.crplaystationsubs.tv;

public final class SetupRequestGuardTest {
    static int checks;
    static void check(boolean valid, String message) {
        checks++;
        if (!valid) throw new AssertionError(message);
    }
    public static void main(String[] args) throws Exception {
        SetupRequestGuard guard = new SetupRequestGuard();
        long firstDiscover = guard.startDiscovery();
        long laterDiscover = guard.startDiscovery();
        check(!guard.currentDiscovery(firstDiscover), "First discovery response should be ignored");
        check(guard.currentDiscovery(laterDiscover), "Most recent discovery should win");
        guard.addressEdited();
        check(!guard.currentDiscovery(laterDiscover), "Manual host edit must retire discovery");

        long lookup = guard.startDiscovery();
        long pair = guard.startPairing();
        check(!guard.currentDiscovery(lookup), "Pair request supersedes discovery");
        check(guard.currentPairing(pair), "Pair request initially current");
        long newerPair = guard.startPairing();
        check(!guard.currentPairing(pair), "Older successful pair must be discarded");
        check(guard.currentPairing(newerPair), "Newest pair must survive");
        guard.pinEdited();
        check(!guard.currentPairing(newerPair), "PIN edit must retire in-flight pair");
        long scanningPair = guard.startPairing();
        guard.startDiscovery();
        check(!guard.currentPairing(scanningPair), "New discovery must retire prior PIN attempt");

        long historyOld = guard.startHistory();
        check(guard.currentHistory(historyOld), "History request current before host changes");
        guard.startPairing();
        check(!guard.currentHistory(historyOld), "Re-pair must retire old-PC history response");
        long historyBeforeEdit = guard.startHistory();
        guard.addressEdited();
        check(!guard.currentHistory(historyBeforeEdit), "Editing PC address retires in-flight history");
        long historyNewest = guard.startHistory();
        check(guard.currentHistory(historyNewest), "New history request is current");
        long laterHistory = guard.startHistory();
        check(!guard.currentHistory(historyNewest), "Latest history request wins");
        check(guard.currentHistory(laterHistory), "Newer history request accepted");
        long beforeStop = guard.startPairing();
        guard.stop();
        check(!guard.currentPairing(beforeStop), "Destroyed Activity must not accept response");
        check(!guard.currentDiscovery(guard.startDiscovery()), "No response valid after destroy");
        check(!guard.currentHistory(guard.startHistory()), "History response after destroy rejected");
        // Simulate a successful old PC request that finishes AFTER a newly
        // selected PC has started. Java thread interleaving, not just source
        // string assertions: only the latest response may update the state.
        SetupRequestGuard interleaved = new SetupRequestGuard();
        java.util.concurrent.CountDownLatch allowOld = new java.util.concurrent.CountDownLatch(1);
        java.util.concurrent.CountDownLatch oldReady = new java.util.concurrent.CountDownLatch(1);
        java.util.concurrent.atomic.AtomicReference<String> accepted =
                new java.util.concurrent.atomic.AtomicReference<>("");
        long oldId = interleaved.startPairing();
        Thread oldResponse = new Thread(() -> {
            oldReady.countDown();
            try { allowOld.await(); } catch (InterruptedException exc) { Thread.currentThread().interrupt(); }
            if (interleaved.currentPairing(oldId)) accepted.set("OLD_PC");
        }, "late-old-pair-success");
        oldResponse.start();
        oldReady.await();
        long newId = interleaved.startPairing();
        if (interleaved.currentPairing(newId)) accepted.set("NEW_PC");
        allowOld.countDown();
        oldResponse.join(1000);
        check(!oldResponse.isAlive(), "Late response worker finished");
        check("NEW_PC".equals(accepted.get()), "Old success cannot overwrite newest pairing");
        System.out.println("SetupRequestGuardTest " + checks + "/" + checks);
    }
}
