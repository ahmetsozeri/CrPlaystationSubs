package com.crplaystationsubs.tv;

import org.json.JSONObject;

/** Genuine Java ApiClient reading fresh, original English OCR/SQLite translations
 * from a running Python LAN server. Host JVM only, not an installed TV APK.
 */
public final class VideoToTvWireProbe {
    public static void main(String[] args) throws Exception {
        if (args.length != 3) throw new IllegalArgumentException("port PIN minimumShows");
        int port = Integer.parseInt(args[0]);
        int minimumShows = Integer.parseInt(args[2]);
        String token = new ApiClient("127.0.0.1", port, "").pair(args[1]);
        ApiClient client = new ApiClient("127.0.0.1", port, token);
        System.out.println("TV_WIRE_READY");
        System.out.flush();
        long cursor = 0;
        String session = "";
        int shown = 0;
        int lastIndex = -1;
        long lastSequence = 0;
        long finishAt = System.nanoTime() + 25_000_000_000L;
        while (System.nanoTime() < finishAt && shown < minimumShows) {
            JSONObject response = client.poll(cursor, session);
            String type = response.optString("type", "");
            if ("reset".equals(type)) {
                cursor = 0;
                session = response.optString("session", "");
                continue;
            }
            if (!"event".equals(type)) continue;
            JSONObject event = response.getJSONObject("event");
            cursor = event.optLong("seq", cursor);
            session = event.optString("session", session);
            if (!"show".equals(event.optString("kind", ""))) continue;
            String text = event.optString("text", "");
            if (!text.startsWith("Türkçe cümle ")) throw new AssertionError("Unexpected Turkish: " + text);
            int index = Integer.parseInt(text.substring("Türkçe cümle ".length()));
            if (index <= lastIndex) throw new AssertionError("Caption order moved backward");
            if (cursor <= lastSequence) throw new AssertionError("LAN event cursor moved backward");
            if (event.optLong("remaining_ms", -1) <= 0) throw new AssertionError("Expired subtitle delivered");
            if (!client.acknowledge(cursor, session)) throw new AssertionError("ACK rejected");
            lastIndex = index;
            lastSequence = cursor;
            shown++;
        }
        System.out.println("VIDEO_OCR_TO_TV_JAVA: shown=" + shown + " last_index=" + lastIndex);
        if (shown < minimumShows) throw new AssertionError("Expected at least " + minimumShows + " subtitles");
    }
}
