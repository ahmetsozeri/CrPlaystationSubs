package com.crplaystationsubs.tv;

import org.json.JSONObject;

/**
 * Pair / live SHOW / ACK / duplicate-ACK / reset using Android's real ApiClient
 * source against the actual Python LanServer (running on localhost).
 * Only org.json is test-substituted. No simulated Python or Java HTTP server.
 */
public final class PythonServerWireProbe {
    public static void main(String[] args) throws Exception {
        if(args.length!=2) throw new IllegalArgumentException("port and temporary PIN required");
        int port=Integer.parseInt(args[0]);
        String pin=args[1];
        ApiClient unpaired=new ApiClient("127.0.0.1",port,"");
        String token=unpaired.pair(pin);
        if(token.length()<32) throw new AssertionError("Python server gave a short pairing token");
        ApiClient connected=new ApiClient("127.0.0.1",port,token);
        JSONObject response=connected.poll(0,"");
        if(!"event".equals(response.getString("type")))
            throw new AssertionError("Expected latest live event");
        JSONObject event=response.getJSONObject("event");
        if(!"show".equals(event.getString("kind")))
            throw new AssertionError("Expected translated caption event");
        if(!"Acele et!".equals(event.getString("text")))
            throw new AssertionError("Turkish UTF-8 payload not preserved");
        String session=event.getString("session");
        long sequence=event.optLong("seq",-1);
        if(sequence<1 || !session.matches("[a-f0-9]{32}"))
            throw new AssertionError("Invalid session/sequence");
        if(!connected.acknowledge(sequence,session))
            throw new AssertionError("Python server rejected first ACK");
        if(connected.acknowledge(sequence,session))
            throw new AssertionError("Python server accepted duplicate ACK");
        JSONObject reset=connected.poll(sequence+999,session);
        if(!"reset".equals(reset.getString("type")))
            throw new AssertionError("Future cursor did not cause reset");
        System.out.println("WINDOWS_JAVA_WIRE_PASS: pair, Turkish SHOW, ACK, duplicate rejection, reset");
    }
}
