package com.crplaystationsubs.tv;

import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

/** Wire-level test: two genuine localhost HTTP pairing requests finish in
 * opposite order. Only the newest response may become the TV's credentials.
 * This is not an Android OS or physical HDMI acceptance test. */
public final class PairedRequestRaceWireTest {
    static int checks;
    static void check(boolean valid, String message) {
        checks++;
        if (!valid) throw new AssertionError(message);
    }
    static void respond(com.sun.net.httpserver.HttpExchange exchange, String token) throws Exception {
        byte[] body = ("{\"token\":\"" + token + "\"}").getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        exchange.sendResponseHeaders(200, body.length);
        try (java.io.OutputStream output = exchange.getResponseBody()) { output.write(body); }
    }
    public static void main(String[] args) throws Exception {
        HttpServer oldPc = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        HttpServer newPc = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        CountDownLatch oldReceived = new CountDownLatch(1), releaseOld = new CountDownLatch(1);
        AtomicReference<String> stored = new AtomicReference<>("");
        AtomicReference<Throwable> error = new AtomicReference<>();
        SetupRequestGuard requests = new SetupRequestGuard();
        oldPc.createContext("/api/v1/pair", request -> {
            oldReceived.countDown();
            try {
                releaseOld.await(3, TimeUnit.SECONDS);
                respond(request, "OLD_TOKEN");
            } catch (Exception e) { error.set(e); }
        });
        newPc.createContext("/api/v1/pair", request -> {
            try { respond(request, "NEW_TOKEN"); }
            catch (Exception e) { error.set(e); }
        });
        oldPc.start(); newPc.start();
        Thread previous = null;
        try {
            long oldGeneration = requests.startPairing();
            previous = new Thread(() -> {
                try {
                    String token = new ApiClient("127.0.0.1", oldPc.getAddress().getPort(), "")
                            .pair("111111");
                    if (requests.currentPairing(oldGeneration)) stored.set(token);
                } catch (Exception e) { error.set(e); }
            }, "slow-old-pin-reply");
            previous.start();
            check(oldReceived.await(2, TimeUnit.SECONDS), "First pairing request reached old PC");
            long newGeneration = requests.startPairing();
            String fresh = new ApiClient("127.0.0.1", newPc.getAddress().getPort(), "")
                    .pair("222222");
            check(requests.currentPairing(newGeneration), "Latest pair request is current");
            if (requests.currentPairing(newGeneration)) stored.set(fresh);
            check("NEW_TOKEN".equals(stored.get()), "New PC token committed over actual HTTP");
            releaseOld.countDown();
            previous.join(4000);
            check(!previous.isAlive(), "Old delayed HTTP request finishes");
            check("NEW_TOKEN".equals(stored.get()), "Old token cannot overwrite new credential");
            check(error.get() == null, "HTTP handlers complete without errors");
        } finally {
            releaseOld.countDown();
            if (previous != null) previous.join(4000);
            oldPc.stop(0);newPc.stop(0);
        }
        System.out.println("Two-PC PIN request race over HTTP " + checks + "/" + checks +
                " JVM checks passed (not physical ONVO)");
    }
}
