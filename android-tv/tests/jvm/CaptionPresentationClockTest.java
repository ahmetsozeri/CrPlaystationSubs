package com.crplaystationsubs.tv;

/** Android-free unit tests for the real overlay's UI queue TTL subtraction. */
public final class CaptionPresentationClockTest {
    private static int assertions = 0;
    static void check(long expected, long actual) {
        if(expected!=actual) throw new AssertionError("Expected "+expected+" but received "+actual);
        assertions++;
    }
    public static void main(String[] args) {
        check(1000, CaptionPresentationClock.remainingAfterUiWait(1000, 500, 500));
        check(650, CaptionPresentationClock.remainingAfterUiWait(1000, 500, 850));
        check(1, CaptionPresentationClock.remainingAfterUiWait(1000, 500, 1499));
        check(0, CaptionPresentationClock.remainingAfterUiWait(1000, 500, 1500));
        check(0, CaptionPresentationClock.remainingAfterUiWait(1000, 500, 2500));
        check(0, CaptionPresentationClock.remainingAfterUiWait(-10, 500, 500));
        check(0, CaptionPresentationClock.remainingAfterUiWait(1000, -1, 500));
        check(0, CaptionPresentationClock.remainingAfterUiWait(1000, 600, 599));
        check(10000, CaptionPresentationClock.remainingAfterUiWait(50000, 500, 500));
        System.out.println("Caption presentation clock: " + assertions + "/" + assertions +
                           " JVM assertions (not physical TV display)");
    }
}
