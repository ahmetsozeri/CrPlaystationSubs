package com.crplaystationsubs.tv;

import com.sun.net.httpserver.HttpServer;
import com.sun.net.httpserver.HttpExchange;
import java.net.InetSocketAddress;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.io.IOException;
import java.io.OutputStream;
import java.util.concurrent.atomic.AtomicInteger;

/** Actual Java HTTP networking; only org.json is stubbed for host compilation.
 * No Android runtime, overlay, or real TV is tested here.
 */
public final class ApiClientLocalNetworkTest {
    private static int checks = 0;
    private static void confirm(boolean value, String text) {
        if (!value) throw new AssertionError(text);
        checks++;
    }
    private static HttpServer server() throws Exception {
        HttpServer result = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        result.setExecutor(null);
        return result;
    }
    private static void reply(HttpExchange request, int code, String content) throws IOException {
        byte[] bytes = content.getBytes(StandardCharsets.UTF_8);
        request.sendResponseHeaders(code, bytes.length);
        try (OutputStream out = request.getResponseBody()) { out.write(bytes); }
    }
    public static void main(String[] args) throws Exception {
        for (String bad : new String[]{"localhost", "example.com", "127.0.0.1.example.com", "8.8.8.8"}) {
            try {
                new ApiClient(bad, 8787, "secret");
                throw new AssertionError("A non-private/non-numeric host was accepted: " + bad);
            } catch (IllegalArgumentException expected) {
                confirm(true, "Host rejected");
            }
        }
        AtomicInteger redirectHits = new AtomicInteger(0);
        HttpServer target = server();
        target.createContext("/escape", exchange -> {
            redirectHits.incrementAndGet();
            reply(exchange, 200, "{}");
        });
        target.start();
        HttpServer origin = server();
        origin.createContext("/api/v1/history", exchange -> {
            exchange.getResponseHeaders().add("Location", "http://127.0.0.1:" +
                    target.getAddress().getPort() + "/escape");
            reply(exchange, 302, "moved");
        });
        origin.start();
        try {
            ApiClient client = new ApiClient("127.0.0.1", origin.getAddress().getPort(), "secret");
            try {
                client.recentHistory(30);
                throw new AssertionError("HTTP redirect unexpectedly followed");
            } catch (IOException expected) {
                confirm(expected.getMessage().contains("HTTP 302"), "Expected explicit redirect rejection");
            }
            confirm(redirectHits.get() == 0, "A redirect must never reach a new host");
        } finally {
            origin.stop(0);
            target.stop(0);
        }
        HttpServer huge = server();
        huge.createContext("/api/v1/history", exchange -> reply(exchange, 200, "x".repeat(524300)));
        huge.start();
        try {
            ApiClient client = new ApiClient("127.0.0.1", huge.getAddress().getPort(), "secret");
            try {
                client.recentHistory(30);
                throw new AssertionError("Unbounded server response accepted");
            } catch (IllegalStateException expected) {
                confirm(expected.getMessage().contains("too large"), "Response size cap enforced");
            }
        } finally { huge.stop(0); }
        // A malformed/chunked LAN response may omit Content-Length and send
        // a single enormous line. The client must reject it while streaming,
        // not after readLine() materializes the entire unbounded line.
        HttpServer chunked = server();
        chunked.createContext("/api/v1/history", exchange -> {
            exchange.sendResponseHeaders(200, 0); // Chunked transfer encoding
            try (OutputStream out = exchange.getResponseBody()) {
                byte[] block = new byte[8192];
                java.util.Arrays.fill(block, (byte) 'x');
                for (int i=0; i<130; i++) out.write(block);
            } catch (IOException expectedDisconnect) { /* client rejected oversized body */ }
        });
        chunked.start();
        try {
            ApiClient client = new ApiClient("127.0.0.1", chunked.getAddress().getPort(), "secret");
            try {
                client.recentHistory(30);
                throw new AssertionError("Unbounded chunked LAN response accepted");
            } catch (IllegalStateException expected) {
                confirm(expected.getMessage().contains("too large"),
                        "Chunked response was rejected during bounded streaming");
            }
        } finally { chunked.stop(0); }
        // Actual localhost POST on the new, bounded, optional ACK channel.
        AtomicInteger acknowledgements = new AtomicInteger(0);
        HttpServer receipt = server();
        receipt.createContext("/api/v1/ack", exchange -> {
            if (exchange.getRequestMethod().equals("POST") &&
                    "secret".equals(exchange.getRequestHeaders().getFirst("X-CRPS-Token"))) {
                acknowledgements.incrementAndGet();
                reply(exchange, 200, "{\"accepted\":true}");
            } else reply(exchange, 401, "{}");
        });
        receipt.start();
        try {
            ApiClient client = new ApiClient("127.0.0.1", receipt.getAddress().getPort(), "secret");
            confirm(client.acknowledge(5, "0123456789abcdef0123456789abcdef"),
                    "Authenticated ACK accepted via real HTTP");
            confirm(!client.acknowledge(-1, "0123456789abcdef0123456789abcdef"),
                    "Invalid sequence never transmitted");
            confirm(!client.acknowledge(5, "wrong-session"),
                    "Invalid session never transmitted");
            confirm(acknowledgements.get() == 1,
                    "Only the valid client ACK reached the HTTP server");
        } finally { receipt.stop(0); }
        System.out.println("TV API local network contract: " + checks + "/" + checks +
                           " host JVM checks passed (JSON stub)");
    }
}
