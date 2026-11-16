package com.crplaystationsubs.tv;

import java.net.InetAddress;
import java.util.Collections;

/** Real cross-language UDP acceptance: Java TV client -> Python Windows listener. */
public final class PythonDiscoveryWireProbe {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("Expected UDP port and TCP API port");
        int udp = Integer.parseInt(args[0]);
        int api = Integer.parseInt(args[1]);
        LanDiscovery.Result response = LanDiscovery.query(1600,
                Collections.singletonList(InetAddress.getByName("127.0.0.1")), udp);
        if (response == null || response.port != api ||
                !response.ipv4.equals("127.0.0.1")) {
            throw new AssertionError("Python discovery and Java packet validation do not agree");
        }
        System.out.println("PYTHON_TO_JAVA_DISCOVERY_OK " + response.ipv4 + ":" + response.port);
    }
}
