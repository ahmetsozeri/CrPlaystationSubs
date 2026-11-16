package com.crplaystationsubs.tv;

/**
 * Owns the latest pending discovery/pairing requests on the TV setup screen.
 *
 * Each network response is untrusted until the UI thread verifies both its
 * request generation and the current address/PIN text. A slow old PC must not
 * overwrite a newer successful pairing. Independent JVM tests exercise the
 * same guard used by Android MainActivity.
 */
final class SetupRequestGuard {
    private long discoveryGeneration;
    private long pairingGeneration;
    private long historyGeneration;
    private boolean active = true;

    synchronized long startDiscovery() {
        discoveryGeneration++;
        historyGeneration++; // never display old-PC history after selecting a new host
        pairingGeneration++; // scanning for another PC retires an older PIN attempt
        return discoveryGeneration;
    }

    synchronized long startPairing() {
        discoveryGeneration++; // old discovery must not overwrite paired host
        historyGeneration++;
        pairingGeneration++;
        return pairingGeneration;
    }

    synchronized void addressEdited() {
        discoveryGeneration++;
        historyGeneration++;
        pairingGeneration++;
    }

    synchronized void pinEdited() {
        pairingGeneration++;
    }

    synchronized long startHistory() {
        return ++historyGeneration;
    }

    synchronized boolean currentHistory(long generation) {
        return active && generation == historyGeneration;
    }

    synchronized boolean currentDiscovery(long generation) {
        return active && generation == discoveryGeneration;
    }

    synchronized boolean currentPairing(long generation) {
        return active && generation == pairingGeneration;
    }

    synchronized void stop() {
        active = false;
        discoveryGeneration++;
        pairingGeneration++;
        historyGeneration++;
    }
}
