package com.crplaystationsubs.tv;

/** Network-session semantics, JVM only. Never claim physical HDMI acceptance. */
public final class HostSwitchCaptionSessionTest {
    private static int checks;
    private static void check(boolean condition, String message) {
        checks++;
        if (!condition) throw new AssertionError(message);
    }
    public static void main(String[] args) {
        CaptionOrderGuard firstComputer = new CaptionOrderGuard();
        check(firstComputer.accept("same-session", 7, 20), "original PC event");
        check(firstComputer.resetTo("first-pc-next-session"), "original PC restarted");
        check(!firstComputer.accept("same-session", 8, 21), "late original PC rejected");

        // A newly paired PC must not inherit the first PC's retired-session
        // ledger. Session IDs belong to a connection generation, not the TV.
        CaptionOrderGuard newComputer = new CaptionOrderGuard();
        check(newComputer.accept("same-session", 1, 1), "fresh pairing accepts first event");
        check(newComputer.accept("same-session", 1, 2), "fresh pairing accepts next event");
        check(!newComputer.accept("same-session", 1, 1), "old event rejected inside new pairing");
        System.out.println("Host-switch caption session: " + checks + "/" + checks +
                           " JVM checks passed (not Android or HDMI)");
    }
}
