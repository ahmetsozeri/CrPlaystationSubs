package com.crplaystationsubs.tv;

public final class LatestCaptionUiBufferTest {
    private static int assertions;
    private static void check(boolean truth, String detail) {
        if (!truth) throw new AssertionError(detail);
        assertions++;
    }
    public static void main(String[] args) {
        LatestCaptionUiBuffer<String> buffer = new LatestCaptionUiBuffer<>();
        check(buffer.offer("a"), "first post triggers a UI runnable");
        boolean onlyOneUiPost = true;
        for (int i = 0; i < 1000; i++) {
            if (buffer.offer("line-" + i)) onlyOneUiPost = false;
        }
        check(onlyOneUiPost, "burst does not post additional UI runnable");
        check("line-999".equals(buffer.take()), "only latest pending caption rendered");
        check(buffer.replacedCount() == 1000, "overwrites counted");
        check(buffer.offer("new"), "new post allowed after previous drain");
        buffer.clear();
        check(buffer.take() == null, "reset/stop removed all undrawn events");
        check(buffer.offer("live"), "post after clear may start");
        check("live".equals(buffer.take()), "new live event survives");
        System.out.println("LatestCaptionUiBuffer: " + assertions + "/" + assertions + " host JVM checks passed");
    }
}
