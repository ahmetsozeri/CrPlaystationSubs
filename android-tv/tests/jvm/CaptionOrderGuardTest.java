package com.crplaystationsubs.tv;

/** Standalone JVM regression; run with javac + java, no Android SDK needed. */
public final class CaptionOrderGuardTest {
    private static void require(boolean condition, String message) {
        if (!condition) throw new AssertionError(message);
    }
    public static void main(String[] args) {
        CaptionOrderGuard gate = new CaptionOrderGuard();
        require(gate.accept("A", 1, 1), "first clear");
        require(gate.accept("A", 1, 2), "show after clear");
        require(!gate.accept("A", 1, 1), "late duplicate clear");
        require(!gate.accept("A", 1, 2), "duplicate show");
        require(gate.accept("A", 2, 3), "new dialogue clear");
        require(!gate.accept("A", 1, 4), "old source, new event number");
        require(gate.accept("B", 1, 1), "Windows restart reset");
        require(!gate.accept("A", 2, 5), "retired session cannot resurface");
        require(!gate.accept("", 2, 2), "empty session rejected");
        require(!gate.accept("B", 2, -1), "invalid event number rejected");
        require(gate.accept("B", 1, 2), "new show after restart");
        require(gate.resetTo("C"), "explicit reset advances receiver session");
        require(!gate.accept("B", 2, 100), "late event queued after reset is rejected");
        require(gate.accept("C", 1, 1), "first caption of new explicit session accepted");
        require(!gate.resetTo("A"), "retired session reset rejected");
        require(gate.resetTo("C"), "idempotent session reset is allowed");
        System.out.println("CaptionOrderGuard: 16 assertions passed (host Java, NOT Android runtime)");
    }
}
