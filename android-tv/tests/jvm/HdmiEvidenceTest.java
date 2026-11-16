package com.crplaystationsubs.tv;

public final class HdmiEvidenceTest {
    static int tests;
    static void check(boolean b, String reason) { if (!b) throw new AssertionError(reason); tests++; }
    public static void main(String[] args) {
        long now = 1_000_000L;
        check(!HdmiEvidence.mayConfirm(0, now), "cannot claim support without test");
        check(!HdmiEvidence.mayConfirm(now + 1, now), "cannot confirm future probe");
        check(HdmiEvidence.mayConfirm(now - 600_000, now), "10min window accepted");
        check(!HdmiEvidence.mayConfirm(now - 600_001, now), "expired probe rejected");
        check(HdmiEvidence.isFresh(now - 1, now, "ONVO-model", "ONVO-model"), "same model valid");
        check(!HdmiEvidence.isFresh(now - 1, now, "ONVO", "other"), "different TV invalid");
        check(!HdmiEvidence.isFresh(now + 1, now, "ONVO", "ONVO"), "future observation invalid");
        check(!HdmiEvidence.isFresh(now - HdmiEvidence.MAX_RESULT_AGE_MS - 1, now, "ONVO", "ONVO"),
                "stale observation invalid");
        check(HdmiEvidence.label(true, now, now, "ONVO", "ONVO").contains("Kullanıcı gözlemi"),
                "positive result explicitly user reported");
        check(HdmiEvidence.label(false, now, now, "ONVO", "ONVO").contains("GÖRÜLMEDİ"),
                "negative result visible");
        check(HdmiEvidence.label(true, 0, now, "ONVO", "ONVO").contains("doğrulanmadı"),
                "no test means unknown");
        System.out.println("HdmiEvidence: " + tests + "/" + tests + " host JVM checks passed");
    }
}
