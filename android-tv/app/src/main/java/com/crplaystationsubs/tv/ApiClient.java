package com.crplaystationsubs.tv;

import org.json.JSONObject;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.InetAddress;
import java.net.URL;
import java.nio.charset.StandardCharsets;

/** HTTP is restricted to the local network; it is not encrypted. */
final class ApiClient {
    /** Authentication must be restarted, not retried forever with a stale key. */
    static final class PairingExpired extends IOException {
        PairingExpired() { super("TV pairing expired or was revoked"); }
    }
    private final String baseUrl;
    private final String token;

    ApiClient(String host, int port, String token) throws Exception {
        // A hostile hostname could trigger DNS, even though our protocol is
        // deliberately LAN-only. Accept numeric IPv4 addresses exclusively.
        if (host == null || !host.matches("(?:[0-9]{1,3}\\.){3}[0-9]{1,3}")) {
            throw new IllegalArgumentException("Only numeric IPv4 LAN hosts are supported");
        }
        InetAddress address = InetAddress.getByName(host);
        if (!(address.isSiteLocalAddress() || address.isLoopbackAddress())) {
            throw new IllegalArgumentException("Only a private LAN IPv4 address is supported");
        }
        if (host.contains(":") || port < 1 || port > 65535) {
            throw new IllegalArgumentException("Invalid TV server address");
        }
        this.baseUrl = "http://" + host + ":" + port;
        this.token = token;
    }

    private JSONObject exchange(String path, JSONObject post) throws Exception {
        HttpURLConnection connection = (HttpURLConnection) new URL(baseUrl + path).openConnection();
        connection.setConnectTimeout(3000);
        // The long-poll endpoint waits up to 20 seconds on Windows. Pairing,
        // acknowledgements and history requests must NOT occupy the UI or
        // the bounded ACK executor for 23 seconds on a stalled computer.
        connection.setReadTimeout(path.startsWith("/api/v1/events?") ? 23000 : 5000);
        connection.setUseCaches(false);
        // Do not let HTTP 30x silently send credentials or data to another host.
        connection.setInstanceFollowRedirects(false);
        if (token != null && !token.isEmpty()) connection.setRequestProperty("X-CRPS-Token", token);
        try {
            if (post != null) {
                connection.setRequestMethod("POST");
                connection.setDoOutput(true);
                connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
                byte[] data = post.toString().getBytes(StandardCharsets.UTF_8);
                try (OutputStream output = connection.getOutputStream()) { output.write(data); }
            }
            int code = connection.getResponseCode();
            if (code == 401) throw new PairingExpired();
            if (code != 200) throw new IOException("Server returned HTTP " + code);
            final int maxCharacters = 524288;
            // Enforce a bound WHILE reading. BufferedReader.readLine() first
            // materializes an entire line, which lets a broken or malicious
            // LAN server allocate huge strings before the old size check.
            // Server JSON is one line, so read it in fixed-size chunks.
            if (connection.getContentLengthLong() > maxCharacters) {
                throw new IllegalStateException("Server response too large");
            }
            try (BufferedReader reader = new BufferedReader(
                    new InputStreamReader(connection.getInputStream(), StandardCharsets.UTF_8))) {
                StringBuilder json = new StringBuilder();
                char[] buffer = new char[4096];
                int count;
                while ((count = reader.read(buffer, 0,
                        Math.min(buffer.length, maxCharacters + 1 - json.length()))) != -1) {
                    json.append(buffer, 0, count);
                    if (json.length() > maxCharacters)
                        throw new IllegalStateException("Server response too large");
                }
                return new JSONObject(json.toString());
            }
        } finally {
            connection.disconnect();
        }
    }

    String pair(String pin) throws Exception {
        JSONObject request = new JSONObject();
        request.put("pin", pin);
        return exchange("/api/v1/pair", request).getString("token");
    }

    boolean acknowledge(long seq, String session) throws Exception {
        if (session == null || !session.matches("[a-f0-9]{32}") || seq < 1) return false;
        JSONObject data = new JSONObject();
        data.put("session", session);
        data.put("seq", seq);
        return exchange("/api/v1/ack", data).optBoolean("accepted", false);
    }

    JSONObject recentHistory(int limit) throws Exception {
        int bounded = Math.max(1, Math.min(50, limit));
        return exchange("/api/v1/history?limit=" + bounded, null);
    }

    JSONObject poll(long after, String session) throws Exception {
        // Session IDs are server generated hexadecimal strings; never include
        // untrusted URI fragments in the request.
        if (session == null || !session.matches("[a-f0-9]{0,64}")) session = "";
        return exchange("/api/v1/events?after=" + after + "&session=" + session, null);
    }
}
