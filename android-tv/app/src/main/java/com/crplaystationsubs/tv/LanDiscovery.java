package com.crplaystationsubs.tv;

import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.Inet4Address;
import java.net.InetAddress;
import java.net.InterfaceAddress;
import java.net.NetworkInterface;
import java.net.SocketTimeoutException;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.ArrayList;
import java.util.Enumeration;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * On-demand, local IPv4 broadcast discovery; PIN pairing remains mandatory.
 *
 * No Internet API, account, multicast dependency or cloud service. Local
 * routers may block broadcasts; manual IPv4/port input always remains usable.
 * A discovered host is an *untrusted hint*, never an authorization token.
 */
final class LanDiscovery {
    static final int DISCOVERY_PORT = 8788;
    static final String FIND = "CRPS_FIND_V1";
    static final String OFFER = "CRPS_HERE_V1";
    private static final SecureRandom RANDOM = new SecureRandom();

    static final class Result {
        final String ipv4;
        final int port;
        Result(String ipv4, int port) { this.ipv4 = ipv4; this.port = port; }
    }

    private static String nonce() {
        byte[] random = new byte[8];
        RANDOM.nextBytes(random);
        StringBuilder result = new StringBuilder(16);
        for (byte b : random) result.append(String.format(java.util.Locale.ROOT, "%02x", b & 255));
        return result.toString();
    }

    static Result parseOffer(byte[] data, int length, String expectedNonce, InetAddress sender) {
        if (data == null || length < 1 || length > data.length || length > 96 ||
                expectedNonce == null || sender == null ||
                !(sender instanceof Inet4Address) ||
                !(sender.isSiteLocalAddress() || sender.isLoopbackAddress())) return null;
        String reply = new String(data, 0, length, StandardCharsets.US_ASCII);
        String[] parts = reply.split(" ", -1);
        if (parts.length != 3 || !OFFER.equals(parts[0]) ||
                !expectedNonce.equals(parts[1]) || !parts[2].matches("[0-9]{1,5}")) return null;
        try {
            int port = Integer.parseInt(parts[2]);
            if (port < 1 || port > 65535) return null;
            return new Result(sender.getHostAddress(), port);
        } catch (NumberFormatException error) {
            return null;
        }
    }

    /** Default targets: each up IPv4 interface's directed broadcast and LAN broadcast. */
    private static List<InetAddress> broadcastTargets() throws Exception {
        Set<InetAddress> targets = new LinkedHashSet<>();
        Enumeration<NetworkInterface> interfaces = NetworkInterface.getNetworkInterfaces();
        if (interfaces != null) while (interfaces.hasMoreElements()) {
            NetworkInterface iface = interfaces.nextElement();
            if (!iface.isUp() || iface.isLoopback()) continue;
            for (InterfaceAddress entry : iface.getInterfaceAddresses()) {
                InetAddress broadcast = entry.getBroadcast();
                if (broadcast instanceof Inet4Address) targets.add(broadcast);
            }
        }
        targets.add(InetAddress.getByName("255.255.255.255"));
        return new ArrayList<>(targets);
    }

    static Result find(long timeoutMs) throws Exception {
        return query(timeoutMs, broadcastTargets(), DISCOVERY_PORT);
    }

    /** Explicit destinations/port are injectable only for host UDP acceptance tests. */
    static Result query(long timeoutMs, List<InetAddress> destinations, int discoveryPort)
            throws Exception {
        if (timeoutMs < 50 || timeoutMs > 5000 || destinations == null ||
                destinations.isEmpty() || destinations.size() > 16 ||
                discoveryPort < 1 || discoveryPort > 65535) {
            throw new IllegalArgumentException("Invalid LAN discovery parameters");
        }
        String challenge = nonce();
        byte[] request = (FIND + " " + challenge).getBytes(StandardCharsets.US_ASCII);
        long deadlineNs = System.nanoTime() + timeoutMs * 1_000_000L;
        try (DatagramSocket socket = new DatagramSocket()) {
            socket.setBroadcast(true);
            for (InetAddress destination : destinations) {
                if (!(destination instanceof Inet4Address)) continue;
                DatagramPacket datagram = new DatagramPacket(request, request.length,
                        destination, discoveryPort);
                try { socket.send(datagram); }
                catch (java.io.IOException ignored) { /* unavailable interface */ }
            }
            byte[] buffer = new byte[128];
            while (true) {
                long remainsMs = (deadlineNs - System.nanoTime()) / 1_000_000L;
                if (remainsMs <= 0) return null;
                socket.setSoTimeout((int) Math.max(1, Math.min(remainsMs, 1000L)));
                DatagramPacket response = new DatagramPacket(buffer, buffer.length);
                try { socket.receive(response); }
                catch (SocketTimeoutException ignored) { continue; }
                Result found = parseOffer(response.getData(), response.getLength(),
                        challenge, response.getAddress());
                if (found != null) return found;
            }
        }
    }

    private LanDiscovery() { }
}
