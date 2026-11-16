package com.crplaystationsubs.tv;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Intent;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.Typeface;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.provider.Settings;
import android.view.Gravity;
import android.view.WindowManager;
import android.widget.TextView;
import org.json.JSONObject;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.ThreadPoolExecutor;
import java.util.concurrent.TimeUnit;

/** Shows fresh network captions over another activity; HDMI overlay is device-dependent. */
public final class OverlayService extends Service {
    public static final String ACTION_HDMI_TEST = "com.crplaystationsubs.tv.action.HDMI_TEST";
    private static final String CHANNEL = "crps_tv_service";
    private final Handler ui = new Handler(Looper.getMainLooper());
    private WindowManager wm;
    private TextView caption;
    private boolean overlayAttached;
    private final NetworkListenerSupervisor listener = new NetworkListenerSupervisor();
    private volatile boolean alive;
    private static volatile boolean running;

    static boolean isRunning() { return running; }
    private volatile boolean previewMode;
    private long previewGeneration = 0;
    private Runnable previewTick;
    // Caption sequencing belongs to the current PC connection.  When a
    // different host/token is paired, that host may legitimately reuse a
    // session ID which was retired under the previous PC.  Reset only when
    // the actual network worker is replaced, never on every service start.
    private CaptionOrderGuard orderGuard = new CaptionOrderGuard();
    private static final class QueuedCaption {
        final JSONObject packet;
        final long receivedMonoMs;
        QueuedCaption(JSONObject packet, long receivedMonoMs) {
            this.packet = packet;
            this.receivedMonoMs = receivedMonoMs;
        }
    }
    // Each PC/token generation owns an independent UI handoff buffer. An old
    // posted UI drain must not consume a newly connected PC's first caption.
    private volatile LatestCaptionUiBuffer<QueuedCaption> uiEvents = new LatestCaptionUiBuffer<>();
    private long displayGeneration = 0;
    private volatile long lastContactMs;
    // Small bounded diagnostics channel. ACKs may be lost under load, but
    // subtitles must never wait for telemetry network I/O.
    private final ThreadPoolExecutor ackPool = new ThreadPoolExecutor(
            1, 1, 0L, TimeUnit.SECONDS, new ArrayBlockingQueue<>(8),
            task -> new Thread(task, "crps-tv-ack"),
            new ThreadPoolExecutor.DiscardOldestPolicy());

    @Override public void onCreate() {
        super.onCreate();
        NotificationManager notifications = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        if (Build.VERSION.SDK_INT >= 26) {
            notifications.createNotificationChannel(new NotificationChannel(CHANNEL,
                    "CrPlaystationSubs TV", NotificationManager.IMPORTANCE_LOW));
        }
        Intent open = new Intent(this, MainActivity.class);
        int flags = PendingIntent.FLAG_UPDATE_CURRENT;
        if (Build.VERSION.SDK_INT >= 23) flags |= PendingIntent.FLAG_IMMUTABLE;
        Notification note = new Notification.Builder(this, CHANNEL)
                .setContentTitle("CrPlaystationSubs TV")
                .setContentText("Türkçe altyazı dinleniyor")
                .setSmallIcon(android.R.drawable.ic_media_play)
                .setContentIntent(PendingIntent.getActivity(this, 0, open, flags))
                .build();
        startForeground(22, note);
    }

    @Override public int onStartCommand(Intent intent, int flags, int startId) {
        if (!Settings.canDrawOverlays(this)) {
            getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                    .putString("diag_overlay_error", "Katman izni yok").apply();
            stopSelf(); return START_NOT_STICKY;
        }
        if (!alive) {
            if (!createOverlay()) { stopSelf(); return START_NOT_STICKY; }
            alive = true;
        }
        running = true;
        if (intent != null && ACTION_HDMI_TEST.equals(intent.getAction())) {
            startHdmiTest();
            return START_NOT_STICKY;
        }
        // A normal start cancels any previous HDMI test and resumes the real
        // caption listener. A null Android restart must not invent pairing.
        previewMode = false;
        previewGeneration++;
        if (previewTick != null) ui.removeCallbacks(previewTick);
        hide();
        // Re-pairing to a different Windows PC must replace the *active*
        // listener, not just restart one that has exited. Otherwise the old
        // host/token can continue displaying its subtitles indefinitely.
        android.content.SharedPreferences prefs = getSharedPreferences("crps_tv", MODE_PRIVATE);
        String host = prefs.getString("host", "");
        int port = prefs.getInt("port", 8787);
        String token = prefs.getString("token", "");
        if (token.isEmpty()) { stopSelf(); return START_NOT_STICKY; }
        String identity = host + ":" + port + "|" + token; // memory only; never log
        // Bind this queue to the *worker instance* before starting it. Reading
        // a shared uiEvents field later would race with a second host change.
        final LatestCaptionUiBuffer<QueuedCaption> newQueue = new LatestCaptionUiBuffer<>();
        if (listener.startForConnection(identity,
                () -> receiveLoop(host, port, token, newQueue))) {
            // Retire old-PC telemetry only AFTER the listener generation has
            // changed. Otherwise a last old-PC response can arrive between
            // clearing these flags and retiring that connection.
            prefs.edit().remove("diag_last_http_epoch")
                    .remove("diag_last_show_epoch").apply();
            uiEvents = newQueue;
            orderGuard = new CaptionOrderGuard();
            // Old HTTP ACK diagnostics can block the single telemetry worker
            // and give misleading confirmation for the retired Windows PC.
            // They are nonessential; keep new captions/receipts prioritized.
            ackPool.getQueue().clear();
            hide();
        }
        return START_STICKY;
    }

    private void startHdmiTest() {
        previewMode = true;
        final long generation = ++previewGeneration;
        if (previewTick != null) ui.removeCallbacks(previewTick);
        hide();
        final HdmiOverlayProbe probe = new HdmiOverlayProbe(
                android.os.SystemClock.elapsedRealtime());
        // Keep the HDMI evidence tied to an actually attached, visible view.
        // A permission grant or an intent dispatch alone proves nothing.
        final long requestedEpoch = getSharedPreferences("crps_tv", MODE_PRIVATE)
                .getLong("hdmi_probe_requested_epoch", 0L);
        previewTick = new Runnable() {
            @Override public void run() {
                if (!alive || !previewMode || previewGeneration != generation) return;
                String next = probe.overlayText(android.os.SystemClock.elapsedRealtime());
                if (next.isEmpty()) {
                    previewMode = false;
                    hide();
                    // The 60-second HDMI check must not terminate an already
                    // running subtitle session.  With no active Windows
                    // connection it is a self-contained temporary service.
                    // A revoked pairing during the test also leaves no live
                    // reader, in which case the service stops normally.
                    if (!listener.isActive()) stopSelf();
                    return;
                }
                caption.setText(next);
                caption.setVisibility(TextView.VISIBLE);
                if (overlayAttached && requestedEpoch > 0L) {
                    android.content.SharedPreferences prefs =
                            getSharedPreferences("crps_tv", MODE_PRIVATE);
                    if (prefs.getLong("hdmi_probe_requested_epoch", 0L) == requestedEpoch) {
                        prefs.edit().putLong("hdmi_probe_started_epoch",
                                System.currentTimeMillis())
                                .remove("hdmi_probe_requested_epoch").apply();
                    }
                }
                ui.postDelayed(this, 1000);
            }
        };
        ui.post(previewTick);
    }

    private boolean createOverlay() {
        // Token revocation can set alive=false slightly before Android runs
        // stopSelf(); if the user starts a newly paired listener at that
        // instant, never add a duplicate window or leak the previous view.
        if (overlayAttached) return true;
        wm = (WindowManager) getSystemService(WINDOW_SERVICE);
        caption = new TextView(this);
        android.content.SharedPreferences prefs = getSharedPreferences("crps_tv", MODE_PRIVATE);
        CaptionStyle style = new CaptionStyle(prefs.getInt("caption_sp", 25),
                                             prefs.getInt("caption_bottom_dp", 88),
                                             prefs.getBoolean("caption_shaded", true));
        caption.setTextSize(style.textSp);
        caption.setTextColor(Color.WHITE);
        caption.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        caption.setGravity(Gravity.CENTER);
        caption.setPadding(dp(18), dp(8), dp(18), dp(8));
        caption.setShadowLayer(5f, 2f, 2f, Color.BLACK);
        caption.setBackgroundColor(style.shaded ? 0x990A1424 : Color.TRANSPARENT);
        caption.setVisibility(TextView.INVISIBLE);
        WindowManager.LayoutParams params = new WindowManager.LayoutParams(
                WindowManager.LayoutParams.MATCH_PARENT,
                WindowManager.LayoutParams.WRAP_CONTENT,
                Build.VERSION.SDK_INT >= 26 ? WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY : WindowManager.LayoutParams.TYPE_PHONE,
                WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE |
                WindowManager.LayoutParams.FLAG_NOT_TOUCHABLE |
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN,
                PixelFormat.TRANSLUCENT);
        params.gravity = Gravity.BOTTOM | Gravity.CENTER_HORIZONTAL;
        params.y = dp(style.bottomDp);
        try {
            wm.addView(caption, params);
            overlayAttached = true;
            getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                    .putBoolean("diag_window_attached", true)
                    .remove("diag_overlay_error").apply();
            return true;
        } catch (Exception exception) {
            getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                    .putBoolean("diag_window_attached", false)
                    .putString("diag_overlay_error",
                            "Pencere hatası: " + exception.getClass().getSimpleName()).apply();
            return false;
        }
    }

    private int dp(int value) { return (int) (getResources().getDisplayMetrics().density * value); }

    private void hide() {
        displayGeneration++;
        if (caption != null) caption.setVisibility(TextView.INVISIBLE);
    }

    private boolean update(JSONObject packet, long receivedMonoMs) {
        String nextSession = packet.optString("session", "");
        long nextSource = packet.optLong("source_seq", -1);
        long nextEvent = packet.optLong("seq", -1);
        String previousSession = orderGuard.currentSession();
        if (!orderGuard.accept(nextSession, nextSource, nextEvent)) return false;
        if (!previousSession.equals(nextSession)) hide();
        String kind = packet.optString("kind", "");
        if (!kind.equals("show")) { hide(); return false; }
        String translated = packet.optString("text", "");
        long timeRemaining = CaptionPresentationClock.remainingAfterUiWait(
                packet.optLong("remaining_ms", 0), receivedMonoMs,
                android.os.SystemClock.elapsedRealtime());
        if (translated.isEmpty() || timeRemaining <= 0) { hide(); return false; }
        caption.setText(translated);
        caption.setVisibility(TextView.VISIBLE);
        long current = ++displayGeneration;
        ui.postDelayed(() -> {
            if (displayGeneration == current) hide();
        }, Math.min(timeRemaining, 10000));
        return true;
    }

    private void queueLatestCaption(JSONObject event, ApiClient client, Thread owner,
                                    LatestCaptionUiBuffer<QueuedCaption> thisConnectionQueue) {
        // Network long-poll can receive further captions while the Android
        // main thread is busy. Coalesce unrendered captions instead of
        // flashing a backlog of stale dialogue onto the HDMI overlay.
        if (!thisConnectionQueue.offer(new QueuedCaption(event,
                android.os.SystemClock.elapsedRealtime()))) return;
        ui.post(() -> {
            QueuedCaption latest = thisConnectionQueue.take();
            if (!alive || !listener.isCurrent(owner) || previewMode || latest == null ||
                    !update(latest.packet, latest.receivedMonoMs)) return;
            final String acceptedSession = latest.packet.optString("session", "");
            final long acceptedSeq = latest.packet.optLong("seq", 0);
            try {
                ackPool.execute(() -> {
                    // This confirms a real TextView update, not HDMI visibility.
                    // The current worker check prevents old PC telemetry.
                    if (listener.isCurrent(owner)) {
                        getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                                .putLong("diag_last_show_epoch", System.currentTimeMillis())
                                .apply();
                    }
                    // Retired connections must never report stale delivery.
                    if (!listener.isCurrent(owner)) return;
                    try { client.acknowledge(acceptedSeq, acceptedSession); }
                    catch (Exception ignored) { /* optional diagnostics */ }
                });
            } catch (java.util.concurrent.RejectedExecutionException ignored) { }
        });
    }

    private void receiveLoop(String host, int port, String token,
                             LatestCaptionUiBuffer<QueuedCaption> thisConnectionQueue) {
        final Thread owner = Thread.currentThread();
        long cursor = 0;
        String cursorSession = "";
        ConnectionRetryPolicy retry = new ConnectionRetryPolicy();
        try {
            ApiClient client = new ApiClient(host, port, token);
            lastContactMs = android.os.SystemClock.elapsedRealtime();
            while (alive && listener.isCurrent(owner)) {
                try {
                    JSONObject response = client.poll(cursor, cursorSession);
                    // HTTP reads are not always interrupted on Android. An
                    // old request that completes after re-pairing must not
                    // update the new PC's session, caption or connectivity.
                    if (!listener.isCurrent(owner)) return;
                    lastContactMs = android.os.SystemClock.elapsedRealtime();
                    // A real authenticated HTTP response (heartbeat/reset/
                    // event) is stronger evidence than starting a service.
                    getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                            .putLong("diag_last_http_epoch", System.currentTimeMillis())
                            .putBoolean("pairing_expired", false).apply();
                    retry.succeeded();
                    String type = response.optString("type", "");
                    if (type.equals("reset")) {
                        cursor = 0;
                        cursorSession = response.optString("session", "");
                        final String nextSession = cursorSession;
                        ui.post(() -> {
                            if (alive && listener.isCurrent(owner) &&
                                    orderGuard.resetTo(nextSession) && !previewMode) hide();
                        });
                        continue;
                    }
                    if (type.equals("event")) {
                        JSONObject event = response.getJSONObject("event");
                        cursor = event.optLong("seq", cursor);
                        cursorSession = event.optString("session", cursorSession);
                        if (!previewMode && listener.isCurrent(owner))
                            queueLatestCaption(event, client, owner, thisConnectionQueue);
                    } else if (type.equals("heartbeat")) {
                        cursor = response.optLong("seq", cursor);
                        cursorSession = response.optString("session", cursorSession);
                    }
                } catch (ApiClient.PairingExpired revoked) {
                    // A late HTTP 401 from a retired PC MUST NOT erase the
                    // successful pairing token of a newly selected PC.
                    if (!listener.isCurrent(owner)) return;
                    android.content.SharedPreferences prefs =
                            getSharedPreferences("crps_tv", MODE_PRIVATE);
                    if (!token.equals(prefs.getString("token", ""))) return;
                    prefs.edit().remove("token")
                            .putBoolean("pairing_expired", true).apply();
                    // A pending HDMI self-test must be able to finish its
                    // own 60-second timeout even if a previous LAN token
                    // gets revoked concurrently. Never leave it visible
                    // indefinitely by setting alive=false here.
                    if (!previewMode) alive = false;
                    ui.post(() -> {
                        if (listener.isCurrent(owner) && !previewMode) {
                            hide(); stopSelf();
                        }
                    });
                    return;
                } catch (Exception error) {
                    // Check *at execution time*; a delayed UI hide must never
                    // erase a freshly recovered network caption.
                    if (!listener.isCurrent(owner)) return;
                    if (android.os.SystemClock.elapsedRealtime() - lastContactMs > 4000) {
                        ui.post(() -> {
                            if (alive && listener.isCurrent(owner) && !previewMode &&
                                    android.os.SystemClock.elapsedRealtime() - lastContactMs > 4000)
                                hide();
                        });
                    }
                    Thread.sleep(retry.nextDelayMs());
                }
            }
        } catch (Exception error) {
            ui.post(() -> {
                if (alive && listener.isCurrent(owner) && !previewMode) hide();
            });
        }
    }

    @Override public void onDestroy() {
        running = false;
        getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                .putBoolean("diag_window_attached", false).apply();
        alive = false;
        previewMode = false;
        previewGeneration++;
        if (previewTick != null) ui.removeCallbacks(previewTick);
        uiEvents.clear();
        ackPool.shutdownNow();
        listener.stop();
        hide();
        if (wm != null && caption != null && overlayAttached) {
            try { wm.removeView(caption); } catch (Exception ignored) {}
            overlayAttached = false;
        }
        super.onDestroy();
    }

    @Override public IBinder onBind(Intent intent) { return null; }
}
