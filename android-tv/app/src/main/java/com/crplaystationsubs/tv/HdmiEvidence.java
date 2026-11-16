package com.crplaystationsubs.tv;

/**
 * A *manual*, local-only HDMI observation recorded after an actual on-device
 * 60s probe. Neither an Android overlay permission grant nor a JVM test can
 * automatically establish HDMI compositing support on a vendor TV.
 */
final class HdmiEvidence {
    static final long CONFIRM_WINDOW_MS = 10 * 60 * 1000L;
    static final long MAX_RESULT_AGE_MS = 90L * 24 * 60 * 60 * 1000;

    static boolean mayConfirm(long lastProbeStartedEpochMs, long nowEpochMs) {
        return lastProbeStartedEpochMs > 0 && nowEpochMs >= lastProbeStartedEpochMs
                && nowEpochMs - lastProbeStartedEpochMs <= CONFIRM_WINDOW_MS;
    }

    static boolean isFresh(long recordedEpochMs, long nowEpochMs, String originalModel,
                           String currentModel) {
        return recordedEpochMs > 0 && nowEpochMs >= recordedEpochMs
                && nowEpochMs - recordedEpochMs <= MAX_RESULT_AGE_MS
                && originalModel != null && originalModel.equals(currentModel);
    }

    static String label(boolean sawOverlay, long recordedEpochMs, long nowEpochMs,
                        String originalModel, String currentModel) {
        if (!isFresh(recordedEpochMs, nowEpochMs, originalModel, currentModel)) {
            return "HDMI katman desteği: fiziksel cihazda doğrulanmadı";
        }
        return sawOverlay
                ? "Kullanıcı gözlemi: HDMI üzerinde TEST yazısı GÖRÜLDÜ (otomatik kanıt değil)"
                : "Kullanıcı gözlemi: HDMI üzerinde TEST yazısı GÖRÜLMEDİ";
    }

    private HdmiEvidence() { }
}
