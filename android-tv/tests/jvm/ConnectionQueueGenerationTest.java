package com.crplaystationsubs.tv;

/** The old Android main-thread Runnable can be queued while a new PC pairs.
 *  With per-connection buffers, it must never steal/drop the first new event.
 *  Pure Java behavior: a real ONVO screen is not tested here. */
public final class ConnectionQueueGenerationTest {
    static int checks;
    static void check(boolean answer, String message) {
        if (!answer) throw new AssertionError(message);
        checks++;
    }
    public static void main(String[] args) {
        LatestCaptionUiBuffer<String> oldQueue = new LatestCaptionUiBuffer<>();
        check(oldQueue.offer("OLD-PC"), "old PC queued its UI drain");
        LatestCaptionUiBuffer<String> newQueue = new LatestCaptionUiBuffer<>();
        check(newQueue.offer("NEW-PC-FIRST"), "new PC schedules an independent first drain");
        check("OLD-PC".equals(oldQueue.take()), "old UI callback only consumes old queue");
        check("NEW-PC-FIRST".equals(newQueue.take()), "new PC first caption survives old drain");
        check(newQueue.offer("NEW-PC-SECOND"), "new PC is free for next dialogue");
        check("NEW-PC-SECOND".equals(newQueue.take()), "new PC continues rendering");
        System.out.println("TV queue generation isolation: "+checks+"/"+checks+
                " host JVM checks passed (not Android runtime)");
    }
}
