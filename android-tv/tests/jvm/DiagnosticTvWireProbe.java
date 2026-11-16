package com.crplaystationsubs.tv;

import org.json.JSONObject;

/** Cross-language live local diagnostic. NOT an APK or physical HDMI test. */
public final class DiagnosticTvWireProbe {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) throw new IllegalArgumentException("port and pairing PIN required");
        String host = "127.0.0.1";
        int port = Integer.parseInt(args[0]);
        String token = new ApiClient(host, port, "").pair(args[1]);
        ApiClient client = new ApiClient(host, port, token);
        JSONObject reply = client.poll(0, "");
        if (!"event".equals(reply.getString("type")))
            throw new AssertionError("Local TV test wasn't delivered");
        JSONObject event = reply.getJSONObject("event");
        String text = event.getString("text");
        if (!"show".equals(event.getString("kind")) ||
                !text.contains("TV bağlantı testi") || !text.contains("ğ ü ş ı ö ç"))
            throw new AssertionError("Expected test text and Turkish characters: " + text);
        if (event.optLong("remaining_ms", 0) <= 0)
            throw new AssertionError("Test caption arrived already expired");
        String session = event.getString("session");
        long eventId = event.optLong("seq", 0);
        if (!client.acknowledge(eventId, session))
            throw new AssertionError("UI acceptance ACK was rejected");
        if (client.acknowledge(eventId, session))
            throw new AssertionError("Duplicate receipt unexpectedly accepted");
        System.out.println("CRPS_DIAGNOSTIC_JAVA_RECEIVED_UTF8_ACKED source_seq=" +
                event.optLong("source_seq", -1));
    }
}
