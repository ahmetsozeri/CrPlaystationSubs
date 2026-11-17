package com.crplaystationsubs.tv;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.Settings;
import android.graphics.Color;
import android.graphics.Typeface;
import android.view.ViewGroup;
import android.view.Gravity;
import android.view.View;
import android.view.KeyEvent;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import android.widget.ScrollView;
import android.text.InputType;
import android.text.TextWatcher;
import android.text.Editable;
import android.app.AlertDialog;
import org.json.JSONArray;
import org.json.JSONObject;

/** Fully original remote-control-friendly setup and explicit pairing UI. */
public final class MainActivity extends Activity {
    private EditText hostBox, portBox, pinBox;
    private TextView state, styleState, hdmiEvidenceState, runtimeDiagnosticsState;
    private TextView permissionState;
    // Separate last user action from changing D-pad focus hints. On vendor TVs,
    // focus callbacks arrive after click and used to overwrite the only result.
    private TextView lastActionState;
    private Button hdmiShortcutButton;
    // Only true when the user explicitly opened vendor overlay settings.
    private boolean overlayPermissionRequestPending;
    private int remoteTestCount;
    private Button remoteTestButton;
    private boolean initialRemoteFocusSet;
    private final SetupRequestGuard requests = new SetupRequestGuard();

    @Override public void onCreate(Bundle stateBundle) {
        super.onCreate(stateBundle);
        int pad = dp(22);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(pad, pad, pad, pad);
        root.setBackgroundColor(Color.rgb(16, 25, 40));

        // Vendor Android TVs may show only the top of a long form. Keep
        // permission and action feedback pinned OUTSIDE the scroll surface.
        LinearLayout outer = new LinearLayout(this);
        outer.setOrientation(LinearLayout.VERTICAL);
        outer.setBackgroundColor(0xFF101928);
        TextView heading = text("CrPlaystationSubs TV", 24, 0xFF53DDBD);
        heading.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        outer.addView(heading);
        state = text("KUMANDA: Oklarla seç, OK tuşuyla çalıştır.", 17, Color.WHITE);
        state.setBackgroundColor(0xFF275264);
        state.setPadding(dp(18), dp(8), dp(18), dp(8));
        outer.addView(state);
        permissionState = text("", 15, Color.WHITE);
        permissionState.setPadding(dp(18), dp(4), dp(18), dp(4));
        outer.addView(permissionState);
        // Do not hide revoked pairing when the new remote-first home opens.
        boolean pairingExpired = getSharedPreferences("crps_tv", MODE_PRIVATE)
                .getBoolean("pairing_expired", false);
        lastActionState = text(pairingExpired
                ? "SON İŞLEM: Eşleştirme süresi doldu veya iptal edildi. Windows'tan yeni PIN oluştur."
                : "SON İŞLEM: Henüz düğmeye basılmadı", 15, Color.WHITE);
        lastActionState.setBackgroundColor(0xFF33465C);
        lastActionState.setPadding(dp(18), dp(4), dp(18), dp(4));
        outer.addView(lastActionState);
        refreshPermissionBanner();
        Button remoteTest = button("KUMANDA TESTİ — OK'e bas", () -> {
            remoteTestCount++;
            showNotice("OK algılandı: " + remoteTestCount + " (kumanda çalışıyor)");
        });
        // Keep first-time remote diagnostics permanently visible above the scroll.
        remoteTest.setFocusableInTouchMode(true);
        remoteTestButton = remoteTest;
        outer.addView(remoteTest);
        // Critical TV-only acceptance controls MUST be reachable without
        // scrolling through edit fields. Soft keyboards on vendor Android 9
        // televisions can trap D-pad focus before permission and HDMI buttons.
        Button hdmiShortcut = button("HDMI katman testi (60 saniye)", () -> startHdmiTest());
        hdmiShortcutButton = hdmiShortcut;
        Button permissionShortcut = button("Altyazı katmanı iznini aç", () -> {
            requestOverlay();
            // Vendor Android's D-pad routing can skip the next button after
            // another control is clicked (verified on API 28). Focus the
            // explicit NEXT step only when the permission is already granted;
            // do NOT silently start the 60-second HDMI probe.
            if (Build.VERSION.SDK_INT < 23 || Settings.canDrawOverlays(this)) {
                hdmiShortcut.post(() -> {
                    if (hdmiShortcut.requestFocus()) {
                        state.setText("HDMI TESTİ SEÇİLDİ — başlatmak için OK'e bas");
                    }
                });
            }
        });
        remoteTest.setId(View.generateViewId());
        permissionShortcut.setId(View.generateViewId());
        hdmiShortcut.setId(View.generateViewId());
        remoteTest.setNextFocusDownId(permissionShortcut.getId());
        permissionShortcut.setNextFocusUpId(remoteTest.getId());
        permissionShortcut.setNextFocusDownId(hdmiShortcut.getId());
        hdmiShortcut.setNextFocusUpId(permissionShortcut.getId());
        outer.addView(permissionShortcut);
        outer.addView(hdmiShortcut);
        root.addView(text("Kumandada OK testi → katman izni → HDMI testi. "
                + "Üç kontrol de ekranın üstünde; aşağıdaki alanlar yalnız PC eşleştirme içindir.",
                14, Color.WHITE));

        hostBox = field("192.168.1.100", getSharedPreferences("crps_tv", MODE_PRIVATE).getString("host", ""));
        // Stable accessibility labels allow TV remote users and real Android
        // UI automation to identify inputs after keyboard-induced reflow.
        // Never put the PIN itself into the content description.
        hostBox.setContentDescription("CRPS Windows IP address");
        root.addView(hostBox);
        portBox = field("Windows port (varsayılan 8787)", String.valueOf(
                getSharedPreferences("crps_tv", MODE_PRIVATE).getInt("port", 8787)));
        portBox.setInputType(InputType.TYPE_CLASS_NUMBER);
        portBox.setContentDescription("CRPS Windows port");
        root.addView(portBox);
        pinBox = field("6 haneli eşleştirme kodu", "");
        pinBox.setInputType(InputType.TYPE_CLASS_NUMBER);
        pinBox.setContentDescription("CRPS pairing PIN");
        root.addView(pinBox);
        // Any intentional edit retires in-flight network responses. Discovery
        // results may arrive seconds after the user has manually chosen a PC.
        TextWatcher addressEdit = changed(() -> requests.addressEdited());
        hostBox.addTextChangedListener(addressEdit);
        portBox.addTextChangedListener(addressEdit);
        pinBox.addTextChangedListener(changed(() -> requests.pinEdited()));

        root.addView(button("Windows bilgisayarını otomatik bul", () -> discoverWindows()));
        root.addView(text("Aynı özel ağdaki bilgisayarı arar. Bulunamazsa IP adresini elle girebilirsin.",
                13, 0xFFA7B9D0));
        Button pair = button("Bilgisayarla eşleştir", () -> pair());
        root.addView(pair);
        // The ONVO permission and HDMI checks are pinned above the ScrollView.
        // Do not duplicate them below the pairing form (a TV remote can focus
        // the wrong copy or be trapped by the Android virtual keyboard).
        root.addView(text("Testi başlatıp televizyonun HDMI girişine geç. Yazıyı görürsen "
                + "Android katmanı HDMI üzerinde görüntülenebiliyor. Görünmezse bu "
                + "cihazda farklı bir gösterim yolu gerekebilir.", 13, 0xFFA7B9D0));
        hdmiEvidenceState = text("", 14, 0xFFA7B9D0);
        root.addView(hdmiEvidenceState);
        root.addView(button("HDMI'da TEST yazısını GÖRDÜM", () -> reportHdmiObservation(true)));
        root.addView(button("HDMI'da TEST yazısını GÖRMEDİM", () -> reportHdmiObservation(false)));
        root.addView(text("Bu iki düğme otomatik test değildir: HDMI ekranına baktıktan sonra "
                + "kendi gözlemini yalnız bu TV'ye kaydeder.", 12, 0xFFA7B9D0));
        refreshHdmiEvidence();
        Button start = button("Altyazı gösterimini başlat", () -> startOverlay());
        root.addView(start);
        runtimeDiagnosticsState = text("", 14, 0xFFA7B9D0);
        root.addView(runtimeDiagnosticsState);
        root.addView(button("Gerçek bağlantı durumunu yenile", () -> refreshRuntimeDiagnostics()));
        refreshRuntimeDiagnostics();
        Button stop = button("Gösterimi durdur", () -> stopService(new Intent(this, OverlayService.class)));
        root.addView(stop);
        root.addView(button("Son diyalogları göster (oyunun üstüne yazmaz)", () -> showHistory()));
        root.addView(text("Altyazı görünümü (HDMI üzerinde)", 18, 0xFF53DDBD));
        styleState = text("", 14, 0xFFA7B9D0);
        root.addView(styleState);
        LinearLayout sizes = new LinearLayout(this);
        sizes.setOrientation(LinearLayout.HORIZONTAL);
        sizes.addView(button("A−", () -> changeStyle(-2, 0, false)));
        sizes.addView(button("A+", () -> changeStyle(2, 0, false)));
        sizes.addView(button("Yukarı", () -> changeStyle(0, 20, false)));
        sizes.addView(button("Aşağı", () -> changeStyle(0, -20, false)));
        root.addView(sizes);
        root.addView(button("Arka planı aç/kapat", () -> changeStyle(0, 0, true)));
        root.addView(text("Görünüm değişiklikleri gösterim yeniden başlatıldığında uygulanır.",
                12, 0xFFA7B9D0));
        showStyle();
        root.addView(text("Yalnız yerel ağda kullan. HTTP aktarımı şifreli değildir.", 13, 0xFFA7B9D0));
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        scroll.addView(root);
        outer.addView(scroll, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
        setContentView(outer);
        remoteTest.post(() -> focusInitialRemoteTest());
    }

    private void focusInitialRemoteTest() {
        if (remoteTestButton != null && !initialRemoteFocusSet && hasWindowFocus()) {
            initialRemoteFocusSet = remoteTestButton.requestFocus();
        }
    }

    @Override public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        // onCreate may run before Android grants focus. Do not steal focus
        // once the user has navigated into the PIN or permission controls.
        if (hasFocus && !initialRemoteFocusSet && remoteTestButton != null) {
            remoteTestButton.post(() -> focusInitialRemoteTest());
        }
    }

    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        int code = event.getKeyCode();
        // Only intercept OK/Enter on the diagnostic itself, or when no view
        // owns focus. Never hijack a selected pairing or permissions button.
        if ((code == KeyEvent.KEYCODE_DPAD_CENTER || code == KeyEvent.KEYCODE_ENTER) &&
                remoteTestButton != null &&
                (getCurrentFocus() == remoteTestButton || getCurrentFocus() == null)) {
            if (event.getAction() == KeyEvent.ACTION_UP) remoteTestButton.performClick();
            return true;
        }
        return super.dispatchKeyEvent(event);
    }

    @Override protected void onResume() {
        super.onResume();
        if (hdmiEvidenceState != null) refreshHdmiEvidence();
        if (runtimeDiagnosticsState != null) refreshRuntimeDiagnostics();
        refreshPermissionBanner();
        // Returning from the TV's overlay settings should not strand the user
        // inside the IP/PIN edit fields. Permission grant selects HDMI, but
        // the user must still press OK to begin the 60-second hardware probe.
        if (overlayPermissionRequestPending) {
            overlayPermissionRequestPending = false;
            if (Build.VERSION.SDK_INT < 23 || Settings.canDrawOverlays(this)) {
                showNotice("Katman izni VERİLDİ — HDMI testi seçildi, başlatmak için OK'e bas.");
                if (hdmiShortcutButton != null) {
                    hdmiShortcutButton.post(() -> hdmiShortcutButton.requestFocus());
                }
            } else {
                showNotice("Katman izni VERİLMEDİ. HDMI testi henüz başlatılamaz.");
            }
        }
        if (lastActionState != null &&
                getSharedPreferences("crps_tv", MODE_PRIVATE)
                        .getBoolean("pairing_expired", false)) {
            lastActionState.setText(
                    "SON İŞLEM: Eşleştirme süresi doldu veya iptal edildi. Windows'tan yeni PIN oluştur.");
        }
    }

    @Override public void onDestroy() {
        requests.stop();
        super.onDestroy();
    }

    private static TextWatcher changed(Runnable change) {
        return new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int start, int count, int after) {}
            @Override public void onTextChanged(CharSequence s, int start, int before, int count) {
                change.run();
            }
            @Override public void afterTextChanged(Editable s) {}
        };
    }

    private void refreshPermissionBanner() {
        if (permissionState == null) return;
        boolean allowed = Build.VERSION.SDK_INT < 23 || Settings.canDrawOverlays(this);
        permissionState.setText(allowed
                ? "KATMAN İZNİ VERİLDİ — HDMI testi denenebilir"
                : "KATMAN İZNİ VERİLMEDİ — HDMI testi BAŞLAYAMAZ");
        permissionState.setBackgroundColor(allowed ? 0xFF205F43 : 0xFF8A4020);
    }

    private void showNotice(String message) {
        state.setText(message);
        // Keep the action result visible even if a later focus change rewrites
        // the focus-hint banner. This is essential for remote-only ONVO checks.
        if (lastActionState != null) lastActionState.setText("SON İŞLEM: " + message);
        Toast.makeText(this, message.length() > 110 ? message.substring(0, 110) : message,
                Toast.LENGTH_LONG).show();
    }

    private int dp(int n) { return (int) (getResources().getDisplayMetrics().density * n); }
    private TextView text(String content, int sp, int color) {
        TextView view = new TextView(this);
        view.setText(content);
        view.setTextColor(color);
        view.setTextSize(sp);
        view.setPadding(0, dp(10), 0, dp(8));
        return view;
    }
    private EditText field(String hint, String value) {
        EditText view = new EditText(this);
        view.setSingleLine(true);
        view.setTextColor(Color.WHITE);
        view.setHintTextColor(0xFF99AFC6);
        view.setHint(hint);
        view.setText(value);
        return view;
    }
    private Button button(String name, Runnable action) {
        Button b = new Button(this);
        b.setText(name);
        b.setAllCaps(false);
        b.setFocusable(true);
        b.setMinHeight(dp(56));
        b.setTextSize(17f);
        b.setOnFocusChangeListener((v, focused) -> {
            if (focused) state.setText("SEÇİLİ: " + name + " — OK'e bas");
        });
        b.setOnClickListener(v -> {
            showNotice("BASILDI: " + name);
            action.run();
        });
        return b;
    }

    private CaptionStyle style() {
        android.content.SharedPreferences prefs = getSharedPreferences("crps_tv", MODE_PRIVATE);
        return new CaptionStyle(prefs.getInt("caption_sp", 25),
                                prefs.getInt("caption_bottom_dp", 88),
                                prefs.getBoolean("caption_shaded", true));
    }

    private void showStyle() {
        if (styleState != null) styleState.setText(style().label());
    }

    private void changeStyle(int textStep, int verticalStep, boolean background) {
        CaptionStyle old = style();
        CaptionStyle next = background ? old.toggleBackground()
                : new CaptionStyle(old.textSp + textStep, old.bottomDp + verticalStep, old.shaded);
        getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                .putInt("caption_sp", next.textSp)
                .putInt("caption_bottom_dp", next.bottomDp)
                .putBoolean("caption_shaded", next.shaded).apply();
        showStyle();
    }

    private void discoverWindows() {
        final long request = requests.startDiscovery();
        state.setText("Yerel ağda Windows bilgisayarı aranıyor…");
        new Thread(() -> {
            try {
                LanDiscovery.Result result = LanDiscovery.find(2200);
                runOnUiThread(() -> {
                    if (!requests.currentDiscovery(request)) return;
                    if (result == null) {
                        state.setText("Windows bulunamadı. PC uygulamasının çalıştığını ve "
                                + "özel ağ güvenlik duvarında 8788/UDP iznini kontrol et; "
                                + "IP adresini elle de girebilirsin.");
                    } else {
                        hostBox.setText(result.ipv4);
                        portBox.setText(String.valueOf(result.port));
                        state.setText("Bilgisayar bulundu: " + result.ipv4 + ":" + result.port
                                + ". Bağlanmak için Windows'taki 6 haneli PIN'i gir.");
                    }
                });
            } catch (Exception failure) {
                runOnUiThread(() -> {
                    if (requests.currentDiscovery(request))
                        state.setText("Otomatik keşif başarısız. "
                                + "IP/port bilgilerini elle girip eşleştirmeyi dene.");
                });
            }
        }, "crps-tv-local-discovery").start();
    }

    private void pair() {
        // Clicking Pair again, even with an invalid PIN, retires a previous
        // in-flight request. Otherwise the older result can write credentials
        // after the user is explicitly trying to change/cancel that choice.
        final long request = requests.startPairing();
        String host = hostBox.getText().toString().trim();
        String pin = pinBox.getText().toString().trim();
        int port;
        try { port = Integer.parseInt(portBox.getText().toString().trim()); }
        catch (NumberFormatException e) { port = -1; }
        if (!host.matches("[0-9.]+") || !pin.matches("[0-9]{6}") || port < 1 || port > 65535) {
            state.setText("Geçerli IPv4, port ve altı haneli kod gerekli");
            return;
        }
        final int connectionPort = port;
        state.setText("Bilgisayara bağlanılıyor...");
        new Thread(() -> {
            try {
                String token = new ApiClient(host, connectionPort, "").pair(pin);
                // Never write SharedPreferences on the background thread. An
                // older successful response must not overwrite the newest PC.
                runOnUiThread(() -> {
                    if (!requests.currentPairing(request)) return;
                    if (!host.equals(hostBox.getText().toString().trim()) ||
                            !pin.equals(pinBox.getText().toString().trim()) ||
                            !String.valueOf(connectionPort).equals(portBox.getText().toString().trim()))
                        return;
                    getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                            .putString("host", host).putInt("port", connectionPort)
                            .putString("token", token).putBoolean("pairing_expired", false).apply();
                    // Never leave a successfully used six-digit PIN visible
                    // on a TV where other viewers may see the setup screen.
                    // This edit invalidates the completed request only.
                    pinBox.setText("");
                    if (OverlayService.isRunning()) {
                        // Switch an already running overlay to the new PC;
                        // do not force a separate Start press after re-pair.
                        startOverlay();
                        state.setText("Yeni bilgisayara eşleştirildi; altyazı bağlantısı yenilendi.");
                    } else {
                        state.setText("Eşleştirme başarılı. Şimdi katmanı başlatabilirsin.");
                    }
                });
            } catch (Exception error) {
                runOnUiThread(() -> {
                    if (requests.currentPairing(request))
                        state.setText("Eşleştirme başarısız: " + error.getMessage());
                });
            }
        }, "crps-pairing").start();
    }

    private void showHistory() {
        final long historyRequest = requests.startHistory();
        android.content.SharedPreferences prefs = getSharedPreferences("crps_tv", MODE_PRIVATE);
        String token = prefs.getString("token", "");
        String host = prefs.getString("host", "");
        int port = prefs.getInt("port", 8787);
        if (token.isEmpty()) {
            state.setText("Önce Windows ile eşleştir");
            return;
        }
        state.setText("Yerel konuşma geçmişi okunuyor...");
        new Thread(() -> {
            try {
                JSONObject obj = new ApiClient(host, port, token).recentHistory(30);
                JSONArray lines = obj.getJSONArray("entries");
                StringBuilder body = new StringBuilder();
                for (int i = lines.length() - 1; i >= 0; i--) {
                    JSONObject line = lines.getJSONObject(i);
                    String en = line.optString("english", "");
                    String tr = line.optString("turkish", "");
                    if (en.isEmpty()) continue;
                    if (body.length() > 0) body.append("\n\n");
                    body.append(en).append("\n");
                    body.append(tr.isEmpty() ? "(Türkçe çeviri yok / geç kaldı)" : tr);
                }
                String message = body.length() > 0 ? body.toString() : "Kayıt bulunamadı";
                runOnUiThread(() -> {
                    if (!requests.currentHistory(historyRequest)) return;
                    android.content.SharedPreferences current =
                            getSharedPreferences("crps_tv", MODE_PRIVATE);
                    if (!host.equals(current.getString("host", "")) ||
                            port != current.getInt("port", 8787) ||
                            !token.equals(current.getString("token", ""))) return;
                    state.setText("Konuşma geçmişi açıldı");
                    new AlertDialog.Builder(this).setTitle("Son yerel altyazılar")
                            .setMessage(message).setPositiveButton("Kapat", null).show();
                });
            } catch (Exception error) {
                runOnUiThread(() -> {
                    if (requests.currentHistory(historyRequest))
                        state.setText("Geçmiş alınamadı: " + error.getMessage());
                });
            }
        }, "crps-history-reader").start();
    }

    private void requestOverlay() {
        refreshPermissionBanner();
        if (Build.VERSION.SDK_INT < 23 || Settings.canDrawOverlays(this)) {
            showNotice("Katman izni zaten verilmiş. HDMI testini başlatabilirsin.");
            return;
        }
        showNotice("Katman izni ayarları açılıyor.");
        overlayPermissionRequestPending = true;
        try {
            startActivity(new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                    Uri.parse("package:" + getPackageName())));
        } catch (Exception primary) {
            try {
                startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                        Uri.parse("package:" + getPackageName())));
                showNotice("TV özel izin sayfasını sunmuyor; uygulama ayarları açıldı.");
            } catch (Exception secondary) {
                overlayPermissionRequestPending = false;
                showNotice("Bu TV katman izni sayfasını açmıyor. HDMI testi izin olmadan çalışmaz.");
            }
        }
    }

    private void refreshRuntimeDiagnostics() {
        android.content.SharedPreferences prefs = getSharedPreferences("crps_tv", MODE_PRIVATE);
        runtimeDiagnosticsState.setText(TvRuntimeDiagnostics.label(
                OverlayService.isRunning(), prefs.getBoolean("diag_window_attached", false),
                !prefs.getString("token", "").isEmpty(),
                Build.VERSION.SDK_INT < 23 || Settings.canDrawOverlays(this),
                prefs.getLong("diag_last_http_epoch", 0L),
                prefs.getLong("diag_last_show_epoch", 0L),
                prefs.getBoolean("pairing_expired", false), System.currentTimeMillis()));
    }

    private void refreshHdmiEvidence() {
        android.content.SharedPreferences prefs = getSharedPreferences("crps_tv", MODE_PRIVATE);
        boolean visible = prefs.getBoolean("hdmi_saw_caption", false);
        long recorded = prefs.getLong("hdmi_confirmed_epoch", 0L);
        String device = prefs.getString("hdmi_report_model", "");
        hdmiEvidenceState.setText(HdmiEvidence.label(visible, recorded,
                System.currentTimeMillis(), device, Build.MODEL));
    }

    private void reportHdmiObservation(boolean visible) {
        long now = System.currentTimeMillis();
        android.content.SharedPreferences prefs = getSharedPreferences("crps_tv", MODE_PRIVATE);
        if (!HdmiEvidence.mayConfirm(prefs.getLong("hdmi_probe_started_epoch", 0L), now)) {
            state.setText("Android HDMI test katmanı henüz oluşturulmadı veya test süresi eskidi. "
                    + "Katman iznini kontrol ederek testi yeniden başlat.");
            return;
        }
        prefs.edit().putBoolean("hdmi_saw_caption", visible)
                .putLong("hdmi_confirmed_epoch", now)
                .putString("hdmi_report_model", Build.MODEL)
                .remove("hdmi_probe_started_epoch").apply();
        refreshHdmiEvidence();
        state.setText(visible
                ? "HDMI sonucu kaydedildi: kullanıcı yazıyı gördü. Gerçek oyun testi ayrıca gerekli."
                : "HDMI sonucu kaydedildi: kullanıcı yazıyı görmedi. TV-only mimari uyumsuz olabilir.");
    }

    private void startHdmiTest() {
        // Invalidate older starts even when this attempt has no permission.
        // Otherwise a denied new test could still confirm a previous run.
        getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                .remove("hdmi_probe_started_epoch")
                .remove("hdmi_probe_requested_epoch")
                .remove("hdmi_confirmed_epoch")
                .remove("hdmi_saw_caption")
                .remove("hdmi_report_model").apply();
        refreshHdmiEvidence();
        if (Build.VERSION.SDK_INT >= 23 && !Settings.canDrawOverlays(this)) {
            state.setText("HDMI testi için önce katman iznini aç");
            requestOverlay();
            return;
        }
        try {
            getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                    .putLong("hdmi_probe_requested_epoch", System.currentTimeMillis())
                    .apply();
            Intent test = new Intent(this, OverlayService.class);
            test.setAction(OverlayService.ACTION_HDMI_TEST);
            if (Build.VERSION.SDK_INT >= 26) startForegroundService(test);
            else startService(test);
            // A startForegroundService request is NOT proof that Android
            // WindowManager accepted our TYPE_APPLICATION_OVERLAY window.
            // Only OverlayService may record hdmi_probe_started_epoch, after
            // making the real view visible. An earlier run's proof expires now.
            showNotice("HDMI testi BAŞLATMA isteği gönderildi. Pencere kontrol ediliyor...");
            new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
                android.content.SharedPreferences prefs = getSharedPreferences("crps_tv", MODE_PRIVATE);
                long started = prefs.getLong("hdmi_probe_started_epoch", 0L);
                if (started > 0 && prefs.getBoolean("diag_window_attached", false)) {
                    showNotice("Android katmanı AÇILDI — HDMI girişinde TEST yazısını ara.");
                } else {
                    String error = prefs.getString("diag_overlay_error", "");
                    showNotice("HDMI testi BAŞLATILAMADI. " + (error.isEmpty()
                            ? "Katman penceresi oluşturulmadı." : error));
                }
                refreshPermissionBanner();
            }, 1800);
        } catch (Exception exc) {
            getSharedPreferences("crps_tv", MODE_PRIVATE).edit()
                    .remove("hdmi_probe_requested_epoch").apply();
            state.setText("HDMI katman testi başlatılamadı: " + exc.getClass().getSimpleName());
        }
    }

    private void startOverlay() {
        if (Build.VERSION.SDK_INT >= 23 && !Settings.canDrawOverlays(this)) {
            state.setText("Önce altyazı katmanı izni verilmeli");
            return;
        }
        if (getSharedPreferences("crps_tv", MODE_PRIVATE).getString("token", "").isEmpty()) {
            state.setText("Önce Windows ile eşleştir");
            return;
        }
        Intent intent = new Intent(this, OverlayService.class);
        if (Build.VERSION.SDK_INT >= 26) startForegroundService(intent);
        else startService(intent);
        state.setText("Katman başlatma isteği gönderildi. Gerçek Windows bağlantısı ve Android pencere durumu için yukarıdaki bağlantı tanısını yenile. HDMI görünürlüğü ancak fiziksel TV testiyle anlaşılır.");
    }
}
