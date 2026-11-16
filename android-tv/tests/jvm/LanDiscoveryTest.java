package com.crplaystationsubs.tv;

import java.net.DatagramPacket;
import java.net.DatagramSocket;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.util.Collections;

/** Real IPv4 UDP datagrams + strict nonce parsing; no Android OS in host test. */
public final class LanDiscoveryTest {
    private static int checks = 0;
    private static void check(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
        checks++;
    }

    private static byte[] bytes(String text) { return text.getBytes(StandardCharsets.US_ASCII); }

    public static void main(String[] args) throws Exception {
        InetAddress local = InetAddress.getByName("127.0.0.1");
        byte[] correct = bytes("CRPS_HERE_V1 0123456789abcdef 8787");
        LanDiscovery.Result parsed = LanDiscovery.parseOffer(correct, correct.length,
                "0123456789abcdef", local);
        check(parsed != null && parsed.port == 8787 && parsed.ipv4.equals("127.0.0.1"),
                "Matching nonce reply was rejected");
        check(LanDiscovery.parseOffer(correct, correct.length, "deadbeefdeadbeef", local) == null,
                "Unsolicited discovery reply accepted");
        byte[] tooLarge = bytes("CRPS_HERE_V1 0123456789abcdef 65536");
        check(LanDiscovery.parseOffer(tooLarge, tooLarge.length,
                "0123456789abcdef", local) == null, "Overflow port accepted");
        byte[] zero = bytes("CRPS_HERE_V1 0123456789abcdef 0");
        check(LanDiscovery.parseOffer(zero, zero.length,
                "0123456789abcdef", local) == null, "Zero port accepted");
        check(LanDiscovery.parseOffer(bytes("CRPS_HERE_V1 0123456789abcdef 8787"), correct.length,
                "0123456789abcdef", InetAddress.getByName("8.8.8.8")) == null,
                "Non-LAN source accepted");
        byte[] wrong = bytes("OTHER 0123456789abcdef 8787");
        check(LanDiscovery.parseOffer(wrong, wrong.length,
                "0123456789abcdef", local) == null, "Other protocol accepted");

        try (DatagramSocket server = new DatagramSocket(0, local)) {
            Thread worker = new Thread(() -> {
                try {
                    byte[] message = new byte[128];
                    DatagramPacket probe = new DatagramPacket(message, message.length);
                    server.receive(probe);
                    String body = new String(probe.getData(), 0, probe.getLength(),
                            StandardCharsets.US_ASCII);
                    check(body.matches("CRPS_FIND_V1 [a-f0-9]{16}"),
                            "Discovery request format incorrect");
                    String challenge = body.split(" ")[1];
                    byte[] forged = bytes("CRPS_HERE_V1 deadbeefdeadbeef 9999");
                    server.send(new DatagramPacket(forged, forged.length,
                            probe.getAddress(), probe.getPort()));
                    byte[] reply = bytes("CRPS_HERE_V1 " + challenge + " 8787");
                    server.send(new DatagramPacket(reply, reply.length,
                            probe.getAddress(), probe.getPort()));
                } catch (Exception error) { throw new RuntimeException(error); }
            }, "crps-discovery-host-test");
            worker.start();
            LanDiscovery.Result discovered = LanDiscovery.query(1800,
                    Collections.singletonList(local), server.getLocalPort());
            check(discovered != null && discovered.port == 8787 &&
                    discovered.ipv4.equals("127.0.0.1"), "UDP probe rejected valid LAN response");
            worker.join(2000);
            check(!worker.isAlive(), "UDP fixture thread did not exit");
        }
        System.out.println("TV LAN discovery: " + checks + "/" + checks + " Java host checks passed");
    }
}
