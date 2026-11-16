package com.crplaystationsubs.tv;

public final class ConnectionRetryPolicyTest {
    private static int tests = 0;
    private static void verify(boolean truth) {
        tests++;
        if (!truth) throw new AssertionError("failed retry policy test " + tests);
    }
    public static void main(String[] args) {
        ConnectionRetryPolicy retry = new ConnectionRetryPolicy();
        verify(retry.failures() == 0);
        verify(retry.nextDelayMs() == 350);
        verify(retry.nextDelayMs() == 700);
        verify(retry.nextDelayMs() == 1400);
        verify(retry.nextDelayMs() == 2800);
        verify(retry.nextDelayMs() == 4000);
        for (int i = 0; i < 40; i++) retry.nextDelayMs();
        verify(retry.nextDelayMs() == 4000);
        retry.succeeded();
        verify(retry.failures() == 0);
        verify(retry.nextDelayMs() == 350);
        System.out.println("Retry policy: " + tests + "/" + tests + " passed");
    }
}
