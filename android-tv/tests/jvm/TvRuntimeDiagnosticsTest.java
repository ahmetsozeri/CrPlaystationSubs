package com.crplaystationsubs.tv;

/** Distinguishes transport, Android TextView and real physical HDMI acceptance. */
public final class TvRuntimeDiagnosticsTest {
    static int checks;
    static void ok(boolean value, String reason) {
        if (!value) throw new AssertionError(reason);
        checks++;
    }
    public static void main(String[] args) {
        long now = 1_000_000L;
        ok(!TvRuntimeDiagnostics.fresh(0, now, 40_000), "zero is unknown");
        ok(!TvRuntimeDiagnostics.fresh(now + 1, now, 40_000), "future timestamp cannot prove success");
        ok(TvRuntimeDiagnostics.fresh(now - 40_000, now, 40_000), "boundary accepted");
        ok(!TvRuntimeDiagnostics.fresh(now - 40_001, now, 40_000), "expired telemetry not accepted");
        ok(TvRuntimeDiagnostics.label(false, false, true, true, now, now, false, now)
                .contains("çalışmıyor"), "dead service cannot claim link");
        ok(TvRuntimeDiagnostics.label(true, true, true, false, now, now, false, now)
                .contains("YOK"), "denied overlay permission blocks display");
        ok(TvRuntimeDiagnostics.label(true, true, false, true, now, now, false, now)
                .contains("eşleştirmesi yok"), "HDMI test can run without pairing");
        String connected = TvRuntimeDiagnostics.label(true, true, true, true, now - 2, now - 1, false, now);
        ok(connected.contains("HTTP yanıtı ALINDI"), "fresh authenticated HTTP reported");
        ok(connected.contains("HDMI'da görüldüğü kanıtlanmadı"), "never present Android update as HDMI proof");
        ok(TvRuntimeDiagnostics.label(true, true, true, true, now - 40_001, now - 600_001, false, now)
                .contains("HTTP yanıtı YOK"), "stale successful response must expire");
        ok(TvRuntimeDiagnostics.label(true, true, true, true, now, now, true, now)
                .contains("yeniden PIN"), "revoked pairing visible");
        System.out.println("TvRuntimeDiagnostics: " + checks + "/" + checks + " JVM checks passed");
    }
}
