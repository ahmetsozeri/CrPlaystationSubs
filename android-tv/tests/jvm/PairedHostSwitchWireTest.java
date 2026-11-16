package com.crplaystationsubs.tv;

import com.sun.net.httpserver.HttpServer;
import com.sun.net.httpserver.HttpExchange;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;

/** Real localhost HTTP across two separate Windows-like endpoints and two TV
 *  listener threads, with the first server deliberately responding late.
 *  Android UI and physical HDMI compositor are NOT tested here. */
public final class PairedHostSwitchWireTest {
    static int checks;
    static void check(boolean yes, String what) {
        if (!yes) throw new AssertionError(what);
        checks++;
    }
    static void reply(HttpExchange request, String text) throws Exception {
        byte[] data=text.getBytes(StandardCharsets.UTF_8);
        request.getResponseHeaders().add("Content-Type","application/json");
        request.sendResponseHeaders(200,data.length);
        try(OutputStream output=request.getResponseBody()) { output.write(data); }
    }
    static HttpServer server() throws Exception {
        return HttpServer.create(new InetSocketAddress("127.0.0.1",0),0);
    }
    public static void main(String[] args) throws Exception {
        HttpServer oldPc=server(), newPc=server();
        CountDownLatch oldReceived=new CountDownLatch(1), allowOld=new CountDownLatch(1);
        CountDownLatch oldFinished=new CountDownLatch(1), newFinished=new CountDownLatch(1);
        AtomicReference<String> rendered=new AtomicReference<>("");
        AtomicReference<Throwable> failure=new AtomicReference<>();
        NetworkListenerSupervisor listeners=new NetworkListenerSupervisor();
        oldPc.createContext("/api/v1/events", req -> {
            oldReceived.countDown();
            try {
                allowOld.await(2,TimeUnit.SECONDS);
                reply(req,"{\"type\":\"event\",\"event\":{\"text\":\"ESKI-PC\"}}");
            } catch(Exception ignored) { }
        });
        newPc.createContext("/api/v1/events", req -> {
            try { reply(req,"{\"type\":\"event\",\"event\":{\"text\":\"YENI-PC\"}}"); }
            catch(Exception ignored) { }
        });
        oldPc.start(); newPc.start();
        try {
            ApiClient oldClient=new ApiClient("127.0.0.1",oldPc.getAddress().getPort(),"old-token");
            ApiClient newClient=new ApiClient("127.0.0.1",newPc.getAddress().getPort(),"new-token");
            check(listeners.startForConnection("old-pc|old-token", () -> {
                Thread owner=Thread.currentThread();
                try {
                    String message=oldClient.poll(0,"").getJSONObject("event").getString("text");
                    if (listeners.isCurrent(owner)) rendered.set(message);
                } catch(Exception error) {failure.set(error);}
                finally {oldFinished.countDown();}
            }),"old listener starts");
            check(oldReceived.await(2,TimeUnit.SECONDS),"old PC HTTP poll is pending");
            check(listeners.startForConnection("new-pc|new-token", () -> {
                Thread owner=Thread.currentThread();
                try {
                    String message=newClient.poll(0,"").getJSONObject("event").getString("text");
                    if (listeners.isCurrent(owner)) rendered.set(message);
                } catch(Exception error) {failure.set(error);}
                finally {newFinished.countDown();}
            }),"new PC replaces old reader while previous HTTP request is blocked");
            check(newFinished.await(2,TimeUnit.SECONDS),"new PC delivers first subtitle through actual HTTP");
            check("YENI-PC".equals(rendered.get()),"new paired PC subtitle accepted");
            allowOld.countDown();
            check(oldFinished.await(2,TimeUnit.SECONDS),"old PC HTTP read ultimately returns");
            check("YENI-PC".equals(rendered.get()),"old subtitle cannot overwrite new PC's subtitle");
            check(failure.get()==null,"both local HTTP requests completed without exception");
        } finally {
            allowOld.countDown();
            listeners.stop();
            oldPc.stop(0);newPc.stop(0);
        }
        System.out.println("TV paired host change over real localhost HTTP: "+checks+"/"+checks+
                " JVM checks passed (not physical ONVO)");
    }
}
