package com.crplaystationsubs.tv;

/**
 * User-facing, deliberately narrow TV runtime diagnostics. A successful HTTP
 * poll proves local transport, and a visible TextView update proves Android
 * accepted a window update. NEITHER proves HDMI hardware compositing.
 *
 * Pure Java so boundary cases can be tested without an Android emulator.
 */
final class TvRuntimeDiagnostics {
    static final long CONTACT_FRESH_MS = 40_000L;  // 20s long poll + retry margin
    static final long SHOW_RECENT_MS = 10 * 60_000L;

    static boolean fresh(long lastEpochMs, long nowEpochMs, long limitMs) {
        return lastEpochMs > 0L && nowEpochMs >= lastEpochMs
                && nowEpochMs - lastEpochMs <= limitMs;
    }

    static String label(boolean serviceRunning, boolean overlayAttached,
                        boolean paired, boolean permissionGranted,
                        long lastHttpEpochMs, long lastShownEpochMs,
                        boolean pairingExpired, long nowEpochMs) {
        if (!permissionGranted) return "Katman izni: YOK. Uygulama penceresi açılamaz.";
        if (!serviceRunning || !overlayAttached)
            return "Android katmanı: çalışmıyor. Başlatma/izin durumunu kontrol et.";
        StringBuilder result = new StringBuilder("Android katmanı: oluşturuldu (HDMI kanıtı değil).\n");
        if (pairingExpired) {
            result.append("Windows eşleştirmesi sona erdi; yeniden PIN eşleştirmesi gerekiyor.");
        } else if (!paired) {
            result.append("Windows eşleştirmesi yok. HDMI katman testi PC olmadan yapılabilir.");
        } else if (fresh(lastHttpEpochMs, nowEpochMs, CONTACT_FRESH_MS)) {
            result.append("Windows LAN: son 40 saniyede HTTP yanıtı ALINDI.");
        } else {
            result.append("Windows LAN: güncel başarılı HTTP yanıtı YOK. PC/özel ağ/PIN bağlantısını kontrol et.");
        }
        result.append("\n");
        if (fresh(lastShownEpochMs, nowEpochMs, SHOW_RECENT_MS)) {
            result.append("Altyazı: son 10 dakika içinde Android TextView'e yazıldı (HDMI'da görüldüğü kanıtlanmadı).");
        } else {
            result.append("Altyazı: yakın zamanda Android TextView'e yazıldığı doğrulanmadı.");
        }
        return result.toString();
    }

    private TvRuntimeDiagnostics() { }
}
