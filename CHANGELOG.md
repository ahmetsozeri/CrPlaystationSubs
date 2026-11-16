## v0.48.1-dev — ONVO DPAD_CENTER native kabul onarımı (2026-11-17)

- Kumanda test düğmesi ekranın üstüne sabitlendi ve ilk pencere odağı güvenli şekilde atandı.
- OK/Enter yalnız tanılama düğmesi odaklıyken özel işleniyor; PIN/izin kontrolleri etkilenmiyor.
- Gerçek Android 9 DPAD testinde OK öncesi/sonrası UI XML ve hata durumunda PNG kaydı eklendi.
- versionCode 49 / versionName 0.48.1-dev. Fiziksel ONVO HDMI ve PS5 kabulü açık.

## v0.47.0-dev — Gerçek Windows pencere görüntü yakalama kabulü\n- Yeni frozen EXE kabulü: Win32 görünür pencere → ImageGrab → Tesseract → paketli MarianMT → CaptionEngine ve başka uygulama penceresini OCR reddi.\n- Zorunlu WINDOW_CAPTURE_BINARY_SELFTEST.json, SHA manifesti ve 1600ms tazelik kontrolü.\n- Kaynak regresyonu 634/634, 145 modül başarılı; gerçek PS5/ONVO kabulü yapılmadı.\n\n## v0.46.0-dev — Frozen Windows MP4→OCR→MarianMT native kabulü

- Gerçek paketli Windows EXE özgün 9 saniyelik MP4 üzerinde FFmpeg→Tesseract
  → pretrained MarianMT→CaptionEngine zincirini geçti (3/3, p95 468 ms).
- Replay'de gerçek CTranslate2 modeli video başlamadan önce ısıtılıyor.
  Test adapterları bu kanıtı taklit edemez.
- Native CI sonrası aynı derleme run'ındaki EXE ile otomatik video sınaması;
  Android 9 minSdk 26 / targetSdk 32 ve kaynak sürüm 0.46.0-dev.
- Test ortamında FFmpeg ayrıca kuruldu; ayrı haricî HDMI compositor ve PS5
  oynanış eşzamanlılığı fiziksel olarak doğrulanmadı.
---

## 0.45.0-dev — 16 Kasım 2026 — Cihazsız son kabul zinciri

- Gerçek video/FFmpeg/OCR/MarianMT prova yolu, canlı altyazının **1600 ms** geçerlilik süresini kullanır; önceki 1900 ms toleransı gerçek oynatımda geç kalan altyazıyı yanlışlıkla yeterli gösterebiliyordu. JSON kanıtına `live_caption_deadline_ms` eklendi.
- Android 9 emülatöründe gerçek APK ile önce özel `OverlayService`'in dışarıdan başlatılmasının reddedildiği doğrulanır; uygulamanın kendi HDMI test düğmesi üzerinden açılan overlay'in 60 saniye sonunda kapanması zorunludur. Bu ONVO HDMI kanıtı değildir.
- Windows native APK betikleri Android Build Tools 35'in `minSdkVersion:'26'` alanını da tanır; paket kimliği, targetSdk 32, sürüm, imza ve SHA kontrolleri gevşetilmez.
- Yeni `.github/workflows/native-release-device-smoke.yml` başarılı native EXE/APK derlemesinin **aynı run/commit** artifact'larını Windows masaüstü ve Android 9 emülatöründe test eder. Başarısızlık ürün kabulü değildir.
- Kaynak sürümü 0.45.0-dev olarak birlikte artırıldı. Fiziksel PS5+ONVO HDMI kabulü ayrı ve henüz yapılmamıştır.

## v0.44.0-dev — Native APK kimliği, sınırlandırılmış EXE kabulü

Windows/native teslim zincirine SDK `aapt2` ile ikinci kez APK paket/sürüm/Android 9
kimliği doğrulama eklendi. EXE öz testlerine zaman aşımı ve süreç ağacı temizliği
kondu; gerçek zamanlı raporu eksik olan dağıtımlar artık reddediliyor. Frozen
MarianTokenizer'ın paketlenmeyen PyTorch/TF/Flax bağımlılıklarını açması engellendi.
**Bu sürüm de yalnız kaynak teslimidir; gerçek EXE/APK, pretrained MarianMT
çıkarımı ve ONVO HDMI kabulü yoktur.** Güncel ayrıntı:
`docs/STATUS_20261116_PHASE44.md`, `docs/NATIVE_ACCEPTANCE_V44.md`.

---

## 0.43.0-dev — 16 Kasım 2026 — Native EXE/APK otomasyonu ve bütünlük kapıları

- **Öncelikli büyük geliştirme:** `.github/workflows/native-release.yml` ile resmî Windows runner üzerinde bağımsız gerçek Android SDK/Gradle debug APK ve pretrained MarianMT/Tesseract/PyInstaller EXE derlemeleri; yalnız ikisi başarılıysa birleşen SHA-256 denetimli teslim akışı. GitHub Actions çalıştırılmadı; bu kaynak altyapısıdır.
- `scripts/package_verified_native.py`: Gerçek release manifesti doğrulanmadan EXE/APK adı taşıyan ZIP oluşturmaz; model/OCR/LAN native raporlarını, model ve OCR lisanslarını, debug imzalı APK ve model ağırlıklarını eksiksiz taşır; ZIP CRC ve her ZIP girdisinin SHA-256 değerlerini tekrar denetler. Sahte cihaz başarısı içermez.
- `scripts/prepare_and_build_windows.ps1`: Yerel Windows tek komut derlemesi gerçek kabulü geçerse ek olarak tek native ZIP hazırlar. `-SkipModel` bilinçli olarak kabul paketi üretmez.
- `scripts/build_release_windows.ps1`: PyTorch/TF/JAX gibi yalnızca dönüşüm/eğitim tarafında gerekli runtime bağımlılıklarını EXE'ye gereksiz paketlemeden çıkarır. EXE neural/OCR selftest zorunluluğu korunur. Bazı Tesseract paketleri lisans dosyasını koymadığı için tam Apache-2.0 metni yedek olarak kaynakta korunur.
- `scripts/run_python_bounded.py`: Alt süreçlerin pipe tanıtıcısı açık kaldığında süresiz asılmasını önlemeyi hedefleyen süreç ağacı sonlandırma ve dosyaya çıktı yazma yapısı. Mevcut hostta 15. LAN grubu sonrası tam suite hâlâ tamamlanamadı; başarılı raporlanmadı.
- `windows/tests/test_verified_native_packager_v43.py`: Native ZIP, sahte rapor, yanlış fiziksel kabul, release checksum, CI bağımlılık ve lisans davranışları için 13 kaynak testi.
- **Gerçek kabul yok:** Bu Linux ortamında gerçek MarianMT ağırlığı/CT2, Android SDK, Windows EXE ve ONVO/PS5 bulunmadığından yeni native binary veya fiziksel kanıt üretilmedi. CI yerel derleme engelini aşmak için *çalıştırılabilir tarifi* sunar, çalıştırılmış job değildir.

## 0.42.0-dev — ONVO gerçek bağlantı tanılaması ve eski bilgisayar geçmişi izolasyonu

- TV UI üzerinde gerçek Android WindowManager `addView` sonucu, başarılı yetkili Windows HTTP yanıtı ve Android TextView güncellemesi ayrı duruma dönüştürüldü. Bu üçü HDMI compositing kanıtı DEĞİLDİR.
- Windows'tan son geçerli HTTP yanıtı 40 saniye sonra eskir; altyazı sunum olayı 10 dakika sonra eski sayılır; geleceğe ait/geçersiz zaman damgaları başarı kabul edilmez.
- Bilgisayar değiştirirken önceki HTTP/altyazı tanı kayıtları temizlenir. Eski PC'den geciken konuşma geçmişi yanıtları yeni eşleştirmeden sonra açılmaz; kullanıcı adres değiştirince de eski istek emekliye ayrılır.
- Uygulama yalnız startForegroundService isteğine bakıp artık `katman çalışıyor` demez; durum ekranından gerçek aşamalar kontrol edilir. HDMI TEST GÖRDÜM/GÖRMEDİM kullanıcının manuel fiziksel kabulüdür.
- Android `MainActivity.onResume()` cihaz gözlemi ve bağlantı durumunu yeniler. Host JVM mantık kontrolleri ve Android test API derlemesi çalıştırıldı; native Android SDK/APK ve ONVO HDMI donanım testi değildir.
- Çalıştırılabilir ürünün önündeki dört gerçek kapı (pretrained MarianMT, Windows EXE, Android APK, PS5/ONVO HDMI) hala açık; bu sürüm bunlar tamamlanmış gibi sunulamaz.

## 0.41.0-dev — native model ısıtma ve gerçek zamanlı üretim deadline kanıtı
- GUI motor yükleme işçisi, MarianMT int8 motorunu kısa gerçek yerel çıkarımla ısıtır; ilk oyun altyazısı için cold-start gecikmesini kaldırmayı hedefler.
- Frozen native pipeline, rahat 16s işlevsel kabulü 1600ms normal altyazı süresinden ayırır; 3 ayrı kaynak için yetişen/kaçan çıkarımları raporlar.
- Windows native build, gerçek zamanlı performansı ayrıca işaretler; yavaş CPU'yu yanlışlıkla hazır olarak etiketlemez.
- Resmî model/Windows EXE/Android APK/ONVO HDMI fiziksel kabulü henüz kanıtlanmamıştır.

## 0.40.0-dev — 2026-11-16 — Windows kurulum zinciri, OCR bölge görünürlüğü ve HDMI kabul yaşam döngüsü

- **Windows 11 otomatik hazırlık:** `scripts/ensure_python_windows.ps1` mevcut uyumlu Python 3.11/12 yorumlayıcısını denetler; yoksa kullanıcı onaylı `Python.Python.3.12` WinGet kurulumu sunar, PATH aynı oturumda yenilenir. Üretim build, model setup ve geliştirici EXE girişleri aynı güvenli yordamı kullanır.
- **Windows 11 / gerçek build hazırlığı:** `windows/setup_model_windows.ps1`, `scripts/build_release_windows.ps1` ve tarihsel `windows/build_windows.ps1` artık isteğe bağlı `py.exe` launcher kurulu değilse uygun 64-bit Python 3.11/3.12 yorumlayıcısını doğrudan bulup yeniden kullanır. Python 3.13 desteklenmiyor; uygun kurulum bulunamazsa derleme dürüstçe durur.
- **Android APK/JDK:** `scripts/ensure_jdk_windows.ps1` eklendi. Sistemde JDK 17/21 ve `javac.exe` bulunursa `JAVA_HOME` aynı PowerShell oturumunda doğrulanır. Bulunamazsa yalnız kullanıcı onayıyla resmî `EclipseAdoptium.Temurin.17.JDK` WinGet paketi interaktif kurulmaya çalışılır. SDK ve APK build betikleri bu adımı otomatik çağırır. Android SDK lisansları, Gradle checksum kontrolü ve APK imza doğrulaması korunmuştur.
- **Gerçek görünür PS Remote Play OCR:** Pencere bölgesinin yalnız merkezine bakmak kısmi örtüşmeleri kaçırıyordu. `visible_roi_probe_points()` OCR dikdörtgeninin merkezini ve dört iç köşesini hem `ImageGrab` öncesi hem de sonrası Win32 üst pencere kimliği üzerinden kontrol eder. Farklı pencere/özel içerik görülürse OCR reddedilir; gerçek oyun karesi olmadığı için PS5 kabulü sayılmaz.
- **ONVO HDMI kabulü:** Yeni 60 saniyelik test başlatıldığında önceki olumlu/olumsuz kullanıcı raporu da sıfırlanıp ekrandaki durum anında yenilenir; başarısız yeni testten sonra eski 90 günlük olumlu gözlem yanıltıcı biçimde görünmez. Uygulama başka Android uygulaması üzerinde overlay görse dahi HDMI üstü destek otomatik kanıtlanamaz.
- **Test/kanıt:** Linux host tam Python 567/567, Java JVM 166/166, 52 Android Java kaynağı stub derleme başarılı. Gerçek Tesseract ile sentetik örnek “We must leave now!” 178 ms. Bunlar native EXE, signed APK, pretrained MarianMT veya ONVO HDMI kanıtı değildir.

## 0.39.0-dev — 2026-11-16 — Native OCR→MarianMT→LAN kabul zinciri ve Windows tek-venv düzeltmesi

- Windows native PyInstaller EXE, model ve APK'nin tek komutlu paketleme yolunda yeniden kurulan ikinci ağır Python ortamı yerine kurulumda nöral kabulden geçmiş `.venv` kullanılıyor. Ayrı EXE geliştirme derlemesi için `.build-venv` fallback korunuyor; tüm release doğrulaması **gerçek EXE'yi üreten** interpreter'a sabitleniyor.
- `native_pipeline_selftest.py`: gerçek EXE içinde yalnız doğrudan İngilizce dize→model→HTTP testi değil, **gerçek Tesseract** ile orijinal çizilmiş bir örneğin OCR sonucunu `CaptionEngine`→paketli MarianMT→PIN/HTTP/ACK akışından geçirmek zorunlu oldu. Kayda `native_ocr_read_confirmed`, `ocr_to_neural_show_events` ve `ocr_elapsed_ms` eklendi. İki önceki metinle toplam üç HTTP teslimi gerekir. Host model fixture'ları native kanıt olarak sayılmaz.
- `model_bundle.py`: eski v0.37 kaydında `source_contract` alanı tamamen YOKSA dahi model bütünlük manifesti artık dağıtıma onay vermiyor. Resmî sabit revizyon ve weights SHA-256 bildirimi zorunlu. Yapısal checksum kontrolü gerçek inference yerine geçmez.
- Test fixture'ları yeni yapısal kanıt sözleşmesine göre uyarlandı; yeni regresyonlar ve host gerçek Tesseract OCR testi eklendi. Fiziksel PS5/ONVO kabulü, gerçek pretrained model, Windows EXE ve Android APK mevcut Linux ortamında yapılamadı.

## 0.38.0-dev — 2026-11-16 — MarianMT resmî kaynak kanıtı ve APK native kabul engelleri

- `windows/prepare_offline_model.py`: `--source` ile verilen yerel SafeTensors dosyasının byte SHA-256 değeri sabit resmî revizyona uymuyorsa model hâlâ yerelde denenebilir, ancak resmî checkpoint kimliği ve CC-BY-4.0 lisansı doğrulanmış gibi kaydedilmez. Doğrulanmış varsayılan modelden CT2 dönüşümü ayrı, açık provenance alanları üretir.
- `windows/bundle_model_windows.py` ve `windows/crps/model_bundle.py`: paketleme öncesinde açık resmî revizyon+SHA-256 kaydı aranır. v0.37 belirsiz kayıtları ile lisansı doğrulanmamış kullanıcı kaynakları Windows EXE dağıtımına kabul edilmez. Mevcut kurulumda provenance eksikse tek seferlik yeniden doğrulama/dönüştürme gerekir. Kesintiden kurtarılan eski `.previous` model de bu kuralın dışında kalamaz; önce güvenli biçimde geri getirilir, sonra doğrulanmamış kaynak olarak hazır sayılmaz.
- `scripts/build_tv_windows.ps1`: mevcut SDK kurulmuş olsa bile Java 17/21 doğrulanır; Gradle çıktısı taşıma öncesinde gerçek `apksigner` ve `aapt2` ile imza, uygulama kimliği, min/target SDK, versionCode/versionName açısından kontrol edilir. Başarısız/eskimiş `.apk` teslim dizinine kopyalanmaz.
- Yeni regressions: `test_release_source_provenance_v38.py`, `test_native_apk_verifier_v38.py`; eski model-reuse fikstürleri yeni provenance sözleşmesine uyarlanır.
- **Bu kaynak/hazırlık düzenlemeleri gerçek MarianMT çıkarımına, Windows EXE derlemesine, Android APK üretimine veya fiziksel HDMI kabulüne kanıt oluşturmaz.**

## 0.37.0-dev — 2026-11-16 — pinned MarianMT source cache & Android LAN/HDMI lifecycle

- Persist the **official pinned SHA-256-verified** 470 MB MarianMT SafeTensors
  download under the installed model parent, outside ephemeral converter staging.
  Subsequent Windows builds reuse the exact verified bytes after interrupted
  conversion; incomplete/corrupt cached weights are refetched from the same
  immutable revision. Reject symlinked cache files; never change user-supplied
  `--source` snapshots. No real pretrained inference was possible here.
- Android TV: a standalone 60s HDMI compositor probe stops its temporary
  overlay service at expiry, but does **not** terminate an already paired
  subtitle listener. Playback resumes for future events without reconnecting.
- Android TV: reset the caption ordering guard only when its host/port/token
  worker is replaced. A freshly paired PC can use session identifiers previously
  retired by another PC; late callbacks are still rejected by worker identity.
- Add regression coverage for cache interruption and PC session rollover.
  Real pretrained MarianMT/Windows EXE/Android APK/ONVO HDMI are NOT proven
  by the host tests or this source-only release.

## 0.36.0-dev — 2026-11-16 — model kurtarma, HDMI katman kanıtı ve native neural süre ölçümü

- Android HDMI probu: başlatma isteği artık gerçek pencere açılmasını kanıtlamaz;
  `OverlayService` katmanı ekleyip görünür yaptıktan sonra gözlem zamanını
  kaydeder. Yeni deneme eski denemenin zamanını geçersizleştirir.
- Gerçek MarianMT kurulumunda `.previous` yedeği, yalnız gerçek neural smoke
  geçerse indirmesiz geri alınır; bozuk yedek korunur ve ayar yazma hatası
  başarılı geri almayı bozar, dosya taşıma geri çevrilir. `--verify-existing-only`
  bu kurtarmayı ağ kullanmadan yapar.
- Native EXE MarianMT smoke çıktısı artık açılış, iki kısa cümle ve p50/p95
  CPU sürelerini kaydeder; sürüm manifesti gerçek kanıtı zorunlu tutar.
- Host doğrulama: 540 Python testi, 160 JVM assertion ve 52 Android Java
  kaynak stub derlemesi; **hiçbiri** pretrained neural/Windows EXE/APK/HDMI
  cihaz kanıtı değildir. Fiziksel cihaz kabulü ve bağımsız PS5 alıcısı eksik.

# Changelog

## 0.35.0-dev — 2026-11-16

- Android TV setup hardening: make discovery and PIN pairing requests generation-scoped so delayed old successful responses cannot replace the newest Windows PC/token. Manual host, port and PIN edits invalidate the corresponding pending work; destroying the activity cancels in-flight results.
- Move pairing credential writes to the latest accepted UI callback; concurrent callbacks can no longer race to overwrite SharedPreferences. Clear the PIN field after success.
- When an already running subtitle overlay is re-paired, automatically restart its listener for the newly paired host without needing to tap Start again. The existing service controls retire old callbacks and isolate UI queues.
- Add actual 2-server localhost HTTP pairing-race JVM acceptance, multi-threaded pure-Java request generation test and production Android setup source checks. These tests are host-level only: Android SDK APK, ONVO HDMI, pretrained EN→TR inference and native Windows EXE remain unverified.


## 0.34.0-dev — 2026-11-16

- Android TV now replaces a live listener when the user pairs to another Windows host or token. Late HTTP responses and stale queued UI messages from the old listener can no longer overwrite subtitles from the new PC or erase its pairing token.
- A new UI caption queue is allocated on pairing changes, so a pending UI drain from the previous PC cannot consume/drop the new PC's first caption.
- Superseded delivery ACK telemetry is dropped; only the current connection acknowledges caption acceptance. Avoid adding a second overlay view during a narrow token-revocation/re-pair race.
- Java HTTP client uses a shorter 5s timeout for pairing/ACK/history but retains long-poll timeout for captions; oversized chunked/unknown-length JSON is rejected while reading bounded 4-Ki character chunks instead of first materializing a potentially unlimited line.
- Real two-server localhost HTTP handover acceptance, non-interruptible previous worker test, and chunked streaming host test included. These are JVM/loopback tests, not an APK or HDMI hardware acceptance.
- Actual pretrained MarianMT translation, native Windows EXE, real Android APK, independent PS5 session and ONVO HDMI compositor remain unverified.


## 0.33.0-dev — 2026-11-16

- Android TV: add one-click discovery of a live Windows subtitle server on the same private IPv4 LAN, preserving manual IP/port and mandatory 6-digit PIN pairing. No external services or user secrets in discovery.
- Windows: add bounded UDP 8788 responder attached to the actual LanServer start/stop lifecycle; conflict or firewall errors never disable the TCP subtitle service.
- Windows firewall opt-in: add reversible Private/LocalSubnet-only UDP 8788 alongside the existing TCP subtitle rule; no silent policy change.
- Test actual Python UDP listener ↔ real Java UDP client on localhost, nonce spoof rejection, port lifecycle and JVM source compilation. Full source regression 525/525 Python, 113/113 Java JVM host, 49 Android Java files host API stub compilation.
- Resolve inherited test-race false negatives: Windows process first-frame startup timing and SQLite temp-directory cleanup ordering; preserve original failing logs. Real PS5, Android device, HDMI compositing, CT2 weights, native EXE and APK remain unverified.


## 0.32.0-dev — 2026-11-16

- Discard superseded subtitle delivery ACKs, not just those past time-to-live; a newer SHOW or CLEAR cancels pending older SHOW receipts. Verified via real localhost HTTP as well as EventBus tests.
- Add real-source Windows native binary acceptance through the packaged model, CaptionEngine, localhost PIN authentication, /events long-poll and /ack. Test-only translators are explicitly tagged `host_fixture_only` and **cannot** satisfy the Windows release gate.
- Require the new native `PIPELINE_BINARY_SELFTEST.json` alongside OCR and CT2 semantic proof before an EXE/APK distribution is marked `build_artifacts_verified`; development-only builds remove stale pipeline evidence.
- Full host regression: 517/517 Python, 121 modules, 41 groups, zero skipped; 104/104 Java host; 48 Android Java sources compiled against host API stubs. No native Windows EXE, Android APK, real pretrained Marian inference, PlayStation or HDMI hardware tested.


## 0.31.0-dev — 2026-11-16

- Prevent visible-window OCR from reading unrelated foreground application pixels: Win32 WindowFromPoint + GetAncestor(GA_ROOT) checks selected Remote Play HWND ownership before AND after screenshot.
- Automatically pause and clear captions on temporary window occlusion; resume capture when the correct window becomes visible again without manual OCR restart.
- Fix Tk frame readiness check which could inspect the CrPlaystationSubs UI itself: minimize before screenshot, restore on UI thread on success/failure.
- Block calibration of obscured/mixed game-window frames; support negative multi-monitor coordinates with ImageGrab(all_screens=True), matching the live OCR source.
- 504/504 Python host tests across 118 modules / 40 batches, 104/104 Java host tests, 48 Android Java source host compilations. No real Windows/PS5/Android/MarianMT acceptance.


## 0.30.0-dev — 2026-11-16

- Avoid expensive inference for a source line already superseded, cleared, or expired after a cold database lookup on the bounded translation worker.
- Cover the **default** PrioritizedTranslator path too, not only raw model adapters: move its authoritative cold `find_cached` to the engine worker and split out `translate_uncached` for use only after freshness was rechecked. Preserve standalone `translate` cache priority.
- Preserve manual correction precedence, instant hot translations and neural-model fallback when optional SQLite memory lookup fails.
- Before/after with real SQLite and a synthetic 280ms database delay (150ms subtitle lifetime): expired-line test model invocations v0.29 = 1, v0.30 = 0. **No real MarianMT performance claim**.
- Added 10 targeted tests across two files; 487/487 Python (115 modules, 39 batches), 104/104 Java host, 48 Android Java source host-stub compile and portable PYZ GUI smoke passed. No native binary or hardware acceptance.


## 0.29.0-dev — 2026-11-16

- Move cold SQLite/manual/pack lookups for direct translators off the live OCR caller thread into bounded CaptionEngine translation workers. Do not run `memory.find` or a potentially cold adapter `find_cached` on the OCR hot path; use RAM-only `find_hot`.
- Preserve manual and authorized pack precedence even with a raw CTranslate2 adapter, without delaying capture; preserve live cached instant subtitles.
- Keep neural translation working if an optional user SQLite memory lookup fails, and discard translations once original source freshness deadline passes.
- Compare unchanged v0.28 versus updated engine under identical synthetic 280ms disk waits: 281.22ms vs 0.07ms OCR on_text latency (not physical gameplay).
- 476/476 Python tests (113 modules, 38 batches), 104/104 JVM host checks, 48 Android Java sources compiled against temporary test stubs. Native model/Windows EXE/Android APK/ONVO HDMI acceptance still unavailable.


## 0.28.0-dev — 2026-11-16

- Fix the live Windows DirectShow FFmpeg filter to crop odd YUV420p coordinates and dimensions with `crop=...:exact=1`. A file-replay decoder had this fix, but the live virtual-camera path did not. Verified with real FFmpeg YUV420p and a 101×55 region at x=9,y=11.
- Timestamp each complete raw RGB frame at arrival in the FFmpeg pipe worker. Reject frames older than 0.9 seconds by default before OCR; keep only one latest frame, never turn stalled pixels into a freshly captured dialogue.
- Fix Windows one-command release builder's source-version probe after the Android build changed PowerShell's working directory to `android-tv`. The source directory is now passed explicitly to the build Python interpreter. Checked with an actual Python subprocess invoked from the Android project directory.
- Add two focused test modules covering exact live crop, freshness/timeout behavior, and release version imports from a different working directory.
- These are real source fixes and host tests, **not** native Windows EXE, Android APK, physical ONVO HDMI, actual PS5 video or MarianMT neural inference evidence.


## 0.27.0-dev — 2026-11-16

- Make raw FFmpeg pipe capture nonblocking for the OCR capture thread using a single-frame bounded queue and a 2.5-second frame deadline; preserve the last complete frame when FFmpeg exits.
- Add explicit FFmpeg DirectShow source restart with at most five restarts per 60 seconds, per-capture error/restart statistics, and capture generation checking to prevent old OCR work from leaking into a new video session.
- Clear the visible subtitle when video input is lost and show capture/reconnect counts in the Windows GUI.
- Reuse an installed MarianMT model *only after its real local neural smoke test passes*; add `--verify-existing-only` (never downloads) and `--force`.
- Reuse a compatible Windows model virtual environment and avoid reinstalling heavyweight PyTorch/Hugging Face preparation dependencies when the already installed CT2 model passes an actual EN-to-TR check.
- Verify host subprocess, reconnect, corruption, forced reinstall and cross-session freshness behaviors. Genuine Windows, neural model, PS5 and ONVO physical acceptance still pending.


## 0.26.0-dev — 2026-11-15

- Fix stale hard-coded v0.24 identifiers in Windows build result and delivery manifest; bind both to the actual project version and reject mismatched manifest verification.
- Add interactive, explicitly opt-in WinGet Tesseract bootstrap for clean Windows builds; check for English OCR data and handle custom install location. No silent agreement/elevation.
- Harden bundled model manifest verification against optional-file symbolic links, not just required files.
- Rebuild Python portable source launcher; 444/444 Python tests, 104/104 Java host tests; 48 Android Java sources compiled against host stubs.
- Genuine MarianMT inference, real Windows EXE, Android APK, PS5/ONVO hardware acceptance remain unverified.


## 0.25.0-dev — 2026-11-15

- Fix missing **entire** portable MarianMT model folder silently reverting to a stale local-profile model instead of failing closed.
- Track auto-migrated versus expressly custom model paths through existing Windows user settings and game profiles; explicitly missing custom paths never silently change.
- Reject LAN subtitle ACKs that arrive after the caption lifetime, avoiding false delivery-success metrics.
- Take Windows GUI version label from the package version rather than a long-outdated hard-coded label.
- Host regression checks cover previously failing cases. No real Windows EXE, Android SDK APK, PS5 or pretrained neural inference verified.


## 0.24.0-dev — 2026-11-15

- Fix a real frozen-Windows model precedence bug: an existing default LOCALAPPDATA Marian installation could override the EXE's checked, bundled model. Prefer the portable model for the canonical installer path; retain genuinely custom model paths.
- If packaged model data is damaged or missing, never silently fall back to default user-profile model. CT2 startup fails explicitly, instead of bypassing the shipped model integrity guarantee.
- Reject symlinks to bundled `MODEL_SHA256.json` and `MODEL_NOTICE.txt`, even if the checksum or link target matches.
- 5 new host regression cases include two that demonstrably failed on v0.23.0 and now pass. Verified original 617-file baseline preservation and full Python/JVM host regression. Real model weights, PS5, Windows EXE and ONVO hardware are still not available in this execution environment.


## 0.23.0-dev — 2026-11-15

- Native Windows release evidence now always tests the **bundled**, SHA-256-validated MarianMT on **CPU**, even when the build machine saved "memory", "ollama" or "cuda" user preferences; normal user preferences remain unchanged.
- At runtime the portable MarianMT folder is checked against `MODEL_SHA256.json` before CT2 loads it, so a corrupted distributed model cannot silently start.
- Live OCR uses the most recently calibrated current viewer dimensions, including when calibrated *after* the LAN/translation engine started. No stale ROI from another window is reused.
- Optional reversible Windows Defender Firewall onboarding (`TV_LAN_SETUP.cmd`) for the built EXE: Private profile + same local IPv4 subnet + TCP 8787 + exact executable. Visible user confirmation and UAC permission; no automatic firewall modification.
- Added focused tests for release-acceptance independence, packaged model integrity, live ROI use and firewall rule constraints. These are host tests, not proof of working Windows, PS5, neural inference or ONVO hardware.


## 0.22.0-dev — 2026-11-15

- Fix portable Windows release blocker: developer user-profile CT2 weights were not shipped with EXE. Bundle **real** previously validated CT2 model, tokenizer and required model files into onedir EXE with per-file SHA-256 and CC BY 4.0 attribution.
- Force actual frozen EXE neural acceptance to use packaged, checksummed model only, rejecting a source-PC-only model. Missing/tampered packaged weights block the production release.
- Bootstrap bundled model on clean Windows app-data profiles; maintain explicit memory mode and preserve valid separately selected user models.
- Harden delivery verifier: native neural JSON report and model manifest must confirm packaged model, not only a locally installed model.
- Add real on-disk model copy, integrity, relocation, bad-license, symlink and host-only fixture tests. Verified 409/409 Python tests (101 isolated modules), 104/104 JVM host checks and 48 Android Java source files using host API stubs. No model weights or built Windows/Android binaries in source ZIP.


## 0.21.0-dev — 2026-11-15

- Prevent stale binary OCR/neural acceptance JSON from validating a newly broken Windows EXE; require real subprocess completion and fresh reports.
- Add all-release-file SHA-256 manifest creation and verification, real SDK apksigner verification, APK structure checks and Android 9 package identity validation. These are build acceptance, not physical hardware proof.
- Add capped local neural inference retry with recovery and CPU thread allocation that reserves capacity for OCR. Manual/game-pack translations continue during neural outages.
- Repair live GUI model installation flow to track completion, prevent duplicate setup/restart while changing model files and refresh the installed model without losing other UI choices.
- Harden LAN POST Content-Length handling and ensure malformed pairing requests do not stop the server.
- Add an independent-process Python test runner with per-module timeout/logs and honest fail-on-skip/timeout behavior.
- Verified **397/397 Python** tests in **100 isolated modules**, **104/104 JVM host** checks, **48 Android Java sources** through host API stubs. Still no actual PS5 video, EN→TR weights, native Windows EXE, Android APK or ONVO physical acceptance.


## 0.20.0-dev — 2026-11-15

- Replace mutable-model-main / pickle conversion as the default download with an immutable official EN→TR model revision that contains SafeTensors. Only the safe model weights are downloaded. Streaming SHA-256 verification uses the official published 470 MB checkpoint digest; failed hash rejects installation.
- Keep explicit user-supplied legacy PyTorch checkpoint support using torch.load(weights_only=True) with no unsafe deserialization; no fallback from the pinned official download to a moving branch or pickle.
- Require real compiled Windows EXE MarianMT inference (two Turkish semantic smoke sentences), in addition to the existing executable OCR and dependency self-test. Fail the production EXE build if frozen model proof fails. An explicit development skip cannot claim the neural acceptance passed.
- Add isolated regression suites for the pinned model checksum, offline-source semantics, and native EXE smoke evidence (fakes never count as Windows proof).
- Host-only regressions: 349/349 Python (31 groups, zero skipped), 104/104 Java; stub Android compilation. Real neural model, Windows EXE, PS5 video stream and physical ONVO HDMI remain unverified.


## 0.19.0-dev — 2026-11-15

- Fix FFmpeg YUV420p crop rounding for odd subtitle ROI dimensions and coordinates with `crop:exact=1`; real decoding previously ended on a truncated RGB frame.
- Add a real local clip -> FFmpeg/Tesseract -> selected neural model -> EventBus and optional paired-TV LAN acceptance tool. No SQLite/manual translations are allowed to masquerade as neural output.
- Add windowed PyInstaller EXE `--accept-video` headless evidence flow, JSON report on both blockers and successes, and Windows `RUN_REAL_VIDEO_TEST.cmd` wrapper reusing calibrated OCR coordinates.
- Make replay report aggregate-only by default, count echoed model output separately, and label all injected translation adapters as **tests, not neural acceptance**.
- Regression: real FFmpeg odd/even crop frames, real OCR+LAN PIN/ACK pipeline, blocked missing-model cases and native launcher JSON contracts.


## 0.18.0-dev — 2026-11-15

- Replace one-slot OCR pending frame with bounded three-distinct-scene buffer, coalesce byte-identical captures and preserve repeat observation counts for low-confidence stabilization. Never deliver stale results.
- Try original-size Tesseract preprocessing for sufficiently large caption ROIs; fall back to 2x when recognition is uncertain.
- Allow FFmpeg DirectShow source to use 20 FPS, consistent with Windows UI selector.
- Add actual packed-Windows-EXE headless selfcheck: mandatory bundled runtime modules, subprocess Tesseract OCR on original synthetic caption, English OCR data, JSON proof, explicit failure on blockers. Windows PowerShell build waits for GUI-subsystem process exit.
- Compare previous/new code paths using three runs of real FFmpeg/Tesseract and live OcrMonitor: both 30/30, old overwritten-frame counts 35/37/37 vs new 8/2/0. Not physical game or neural model evidence.
- 324/324 Python tests in 29 groups, 104/104 JVM host checks, Android Java host-stub compile. No native EXE, APK or PS5/ONVO hardware acceptance.


## 0.17.0-dev — 2026-11-15

- Added one-command Windows build entry (`BUILD_WINDOWS.cmd` + orchestrator): actual offline model smoke check, native PyInstaller EXE and Gradle Android APK build attempts; creates a SHA-256 build report only if real binaries exist, never marks PS5/ONVO physical testing as complete.
- Added official Android Studio-free SDK command-line bootstrap on Windows. Pin Google SHA-256 for `commandlinetools-win-15859902_latest.zip` and verify **before** extraction; require explicit SDK license approval.
- Wired Android build script to automatically prepare missing Android platform 35 / build tools / platform tools, with JDK validation; existing Gradle 8.7 bootstrap retained.
- Fail closed on ambiguous remote-play window identity, preferring exact window title over partial matches.
- 309/309 Python tests (85 modules, 29 batches), 104/104 Java host checks, 48 Android Java sources host-stub compiled; still no real PS5, Marian neural inference, native Windows EXE or physical Android APK acceptance.


## 0.16.0-dev — 2026-11-15

- Bound LAN pairing tokens (maximum four, 24-hour lifetime) and per-IP rate-limit records; fully reclaim expired credentials. Persistent unlimited LAN authorization is removed.
- Limit simultaneous authenticated long polls to eight; a ninth client gets an immediate HTTP 503 instead of occupying an unbounded thread.
- Replace fragile Android OverlayService network Thread reference with the production NetworkListenerSupervisor: one live reader, explicit restart after terminal exit, clean teardown.
- Explain expired/revoked pairing on the TV and clear the notice after a successful PIN.
- Allow a user to record **manual** HDMI overlay visibility (seen/not seen) on the ONVO after the 60-second test; never auto-claim HDMI support.
- Add optional safe Windows ADB debug-APK deployment recipe for exactly one authorized target. Does not download Android SDK, root a device, or build an APK.
- Bootstrap pinned Gradle 8.7 on Windows from official HTTPS with an independently fetched SHA-256 checksum; the Android SDK and JDK still need to be installed, and the script has not been run on Windows.
- 297/297 Python tests, 83 modules in 28 batches, 0 skip; 104/104 JVM host checks; 48 host-compiled Java sources including API stubs. No real PS5, neural EN→TR, Android SDK/APK or physical HDMI acceptance.


## 0.15.0-dev — 2026-11-15

- Introduce optional, self-expiring **60-second Android HDMI overlay probe**, independent of Windows, pairing, PS5 or model; no secret/restricted HDMI APIs.
- Add **Windows-to-TV test subtitle** via production CaptionEngine and EventBus without contaminating SQLite or invoking local neural inference.
- Track explicit **source-sequence-scoped ACK receipts** so a different subtitle's network ACK cannot falsely mark the LAN test as successful.
- Run actual Python LAN HTTP to production Java ApiClient diagnostic test with Turkish UTF-8, PIN pairing and duplicate receipt checks.
- Compile Android MainActivity and OverlayService sources against temporary host Android API test stubs (NOT APK/Android SDK).
- 278/278 Python regressions and 78/78 Java host assertions passed, zero skipped; hardware PS5/ONVO and real neural model inference still untested.


## 0.14.0-dev — 2026-11-15

- Real integrated original-video → FFmpeg/Tesseract → SQLite → Python LAN server → Android-source Java ApiClient host JVM test. Validates ordered Turkish payload, freshness and ACK; does not test PS5 or neural models.
- Real local acceptance gates for OCR, visible-window pixel read and neural inference with explicit untested PS5/ONVO flags; GUI and portable `.pyz --acceptance`.
- Windows model installer and EXE build recipes prefer compatible 64-bit Python 3.12/3.11 rather than an arbitrary latest 3.x. Windows PowerShell not executed on this host.
- 268/268 host Python tests, 64/64 Java JVM checks, no device tests.
- Native PS5 capture, real offline EN→TR model, Windows EXE, Android APK and ONVO HDMI overlay are still unverified.


## 0.13.0-dev — 2026-11-15

- Fix a real game-translation priority regression: an in-memory AI output could outrank a newly edited global human correction or a newly imported large authorized game pack on the OCR hot path. A disk-free authoritative-change barrier now forces a worker-backed lookup and then warms the fresh corrected result.
- Bound malformed OCR/HUD input to 600 characters and Marian inputs to 256 tokens before costly local inference. Oversize is counted separately; no partial translations are fabricated.
- Add a genuine cross-language integration test: production Android Java `ApiClient` sources connect to production Python `LanServer` over real localhost TCP, verifying one-time PIN pairing, UTF-8 Turkish `show`, ACK, duplicate-ACK rejection and reset. Java-only host JSON substitute is excluded from Android production artifacts.
- Android TV presentation delay correction: subtract time spent waiting for the Android UI thread from the received caption's server-relative TTL. Never show an already-expired subtitle after a UI stall (network transit is NOT measured by this calculation).
- 257/257 Python host tests (split to avoid long-running process limits) and 64/64 Java host checks. No real PS5 receiver, neural model weights, native Windows EXE, Android APK or physical ONVO acceptance yet.

## 0.12.0-dev — 2026-11-15

- Add geometry-aware, multi-line Tesseract OCR text assembly; keep explicit speaker changes distinct while preserving ordinary wrapped sentences and original fallback behavior.
- Add genuine offline neural engine latency benchmark using 15 original short English examples, p50/p95 timing and explicit rejection of failed/echoed/empty outputs. This does not claim semantic translation quality or end-to-end game latency.
- Expose benchmark in Windows GUI, command-line entry point and portable Python `.pyz` launcher; missing real weights correctly block inference.
- Complete 249/249 host Python tests and 55/55 Java host assertions; real generated two-line OCR, Python GUI smoke and offline benchmark negative control. PS5, neural inference, native EXE and ONVO Android APK remain unverified.


## 0.11.0-dev — 2026-11-15

- Correct an actual release blocker: the upstream Helsinki-NLP model does not distribute `model.safetensors`. Download its published `pytorch_model.bin` and convert a tensor-only `torch.load(weights_only=True)` state_dict to temporary SafeTensors before CTranslate2 INT8 conversion; never run unsafe pickle loading.
- Verify the conversion path with actual PyTorch tensors, reject non-tensor malicious pickles, and keep the real neural translation acceptance test mandatory before activation.
- Move cold SQLite lookup off the OCR capture thread while retaining instant in-RAM user corrections/small game packs; never let a global correction incorrectly override a game-specific correction.
- Add latest-only Android TV network-to-UI caption coalescing to avoid stale queued subtitles during UI stalls, preserving session/order guards.
- Python: 233/233 independent host tests (22 bounded batches). Java: 55/55 host checks. No real PS5, real neural model, native EXE, or Android APK validation.


## 0.10.0-dev — 2026-11-15

- Publish the latest finished translation to the TV before best-effort SQLite history logging; a history failure no longer terminates a translation worker.
- Graceful bounded (five attempts) recovery for transient visible-window / desktop capture errors; explicit unrecoverable external video-source handling.
- Keep manually calibrated OCR regions aligned when an external game/Remote Play window changes size.
- Add a local-only single-frame black/uniform-window diagnostic to Windows GUI.
- Correct per-game profile validation to accept all UI-advertised capture rates up to 20 FPS.
- 15 new regressions across translation resilience, capture recovery, resized-window geometry, profile persistence and local frame inspection.
- 225/225 Python host tests (21 batches, 0 skipped) + 47/47 JVM host checks. No neural model inference or PS5/ONVO physical tests.


## 0.8.0-dev — 2026-11-15

- 1,000 concurrent out-of-order event callback stress test; retired session callbacks cannot overwrite the latest caption
- Bounded asynchronous neural cache writer, LRU for repeated SQLite lookups, and database connection/WAL optimization; manual corrections remain durable
- Scene-fingerprinted Qwen quality proposals, last-six English-line context, separate idle-time inference; a past-scene suggestion cannot be reused in a different context
- Localhost-only Ollama requests reject environment proxies and redirects
- 64-bit Win32 visible-window selection; asynchronous MarianMT warm-up and safe stop/cancel; original per-game OCR+engine profiles
- Optional licensed local MarianMT snapshot as model source; still requires real inference before activation
- Authorized LAN history retrieval; Android TV remote-control subtitle style, custom LAN port, conversation review, LAN-only HTTP redirect protection
- Clean stop/Start lifecycle of bounded history worker; Windows Python-source single-file `.pyz` launcher, verified by Xvfb GUI smoke (not native EXE)
- Reproducible real FFmpeg/Tesseract synthetic benchmarks: 10×500ms, 10×250ms, and 10 short one-word×250ms; plus 30×250ms normal and short repeating scenes, each 30/30 correct order; no PS5/neural model
- Fast-path high-confidence complete exclamations (Run!, Stop!) on one OCR frame; uncertain OCR still needs confirmation
- Manual/cached English lines now contribute to the following Qwen scene context even when instant lookup bypasses neural inference
- 190/190 Python host tests in two groups and 43 JVM host checks (including actual localhost HTTP; JSON stub for Android API)
- **No confirmed direct PS5 stream, real EN→TR model inference, Windows native EXE, Android APK or ONVO HDMI overlay**


## 0.7.0-dev — 2026-11-15

- Windows screenshot OCR calibration UI, real Tesseract candidate preview and test
- Local-only runtime diagnostics, separate actual translation inference probe
- Bounded async SQLite history writer (no disk writes in live subtitle path)
- DirectShow local video / virtual camera input (not PS5 Remote Play)
- Bounded Tesseract subprocess timeout with recoverable stale-frame skip
- Stale OCR stabilization and restart-safe Android TV retry state
- Pinned GUI controls, scrollable cards, physical-pixel Windows DPI awareness
- Build recipes for Windows EXE + Android TV debug APK; neither executed on target
- Fix critical Marian-to-CT2 conversion config.json collision: retain native CT2
  config.json, save original as source_config.json, load MarianTokenizer directly
- Stricter two-prompt semantic offline-model installer smoke test
- 142/142 Python host tests. Real models/PS5/EXE/APK not verified.


## 0.2.0-dev — 2026-11-14

- One-frame fast OCR acceptance for reliable multiword captions; blank-frame debounce
- Instant cached/manual translations bypass blocked AI inference; old results still rejected
- Per-game/per-engine SQLite machine translation cache (manual corrections always win)
- TV session generation reset with `session` identity included in polling
- Pairing survives Windows Stop/Start in same process; explicit revoke button
- Optional visible Windows window OCR selection; local FFmpeg video OCR benchmark
- Explicit SQLite connection cleanup and GUI live latency counters
- 48 host tests including real FFmpeg/Tesseract synthetic-video and HTTP restart tests
- Still **no validated PS5 receiver, real neural EN→TR inference, Windows EXE or Android APK**


## 0.1.0-dev — 2026-11-14

- Created original Windows GUI, timing-aware translation pipeline and local event transport
- Added local SQLite translation memory with game-specific overrides
- Added optional Windows screen-region Tesseract OCR (visible desktop only)
- Added optional CTranslate2/SentencePiece and local Ollama provider adapters
- Added Android TV Java overlay service and code-based LAN pairing
- Implemented 32 host tests (including real local HTTP and a real Tesseract synthetic-image test)
- Documented unimplemented PS5 receiver, untested native neural translation and missing executable builds


## 0.3.0-dev — 14 Kasım 2026

- Yavaş bir eski diyaloğun yeni diyaloğu bloke etmemesi için sınırlandırılmış 2 işçili
  son-gelen-öncelikli çeviri kuyruğu. Tek işçi modu korunur.
- MarianMT CTranslate2 adaptörü, orijinal HF tokenizer ve EOS semantiğiyle yeniden yazıldı.
  Ham SentencePiece tokenizasyonu ile çeviri yapma hatası giderildi.
- Lisans bildirimli, resmî model indirme / INT8 dönüştürme / gerçek çıkarım kabul testi
  / başarısız güncellemede mevcut modeli koruma akışı. Windows kaynak kurulum
  düğmesi, tek işlem model kurulum betiği ve `.venv` başlatma yolu.
- Yerel Ollama/Qwen için `think=false`, kısa bağlam ve çeviri zamanı sınırları.
- Android TV'de gerçek Java `CaptionOrderGuard`: eski oturumları, eski kaynakları
  ve tekrarlanan olay numaralarını reddetme.
- 60/60 Python testi, 11 Java guard kontrolü; gerçek Windows/PS5/ONVO/model testleri yok.

## 0.4.0-dev — 15 Kasım 2026

- Yeni, bağımsız oyun altyazı paketi sistemi: kullanım hakkı uygun CSV/TSV/JSON EN–TR
  çiftlerini oyun bazlı içe aktarma. Elle düzeltilmiş çeviriler her zaman üstün;
  paketler ayrı `game_packs` SQLite tablosunda. Hatalı dosya önceki paketi bozmaz.
- `.srt`, `.vtt` ve `.txt` İngilizce oyun metinlerini kurulu gerçek CTranslate2
  veya yerel Ollama ile **önceden** çevirme CLI'si (`windows/pack_tool.py`).
  Model çıktıları onaylanmış paketlerden ayrı, motor kimliğine özel önbelleğe yazılır.
- GUI'de doğrudan EN–TR paket içe aktarma ve dosya okurken donmayan işçi.
  Uygulama telif hakları kullanıcı onayını ister; hiçbir oyun metni dahil edilmez.
- Windows'ta gerçek FFmpeg → Tesseract → CaptionEngine → TV altyazı olayına
  kadar yerel, gerçek zamanlı video tekrar modu. Sentetik videodaki 3/3 diyalog
  gerçek OCR ile algılandı; bu **PS5 akışı değildir**.
- PlayStation 5 için kamuya açık DDP üzerinden özgün, yalnız-yerel-ağ UDP keşif
  ve durum tanılama. Simüle UDP konsolu ile test edildi; eşleştirme ve video yok.
- OCR tekrarlarında her karede SQLite sorgusunu kaldıran hızlı kabul kontrolü.
- Önemli yarış düzeltmesi: daha yeni `show` olayından sonra yayınlanan geç
  `clear`, aynı `source_seq` olsa bile TV altyazısını silemez. Kaynak oturumu
  ve özgün olay sırası Windows EventBus içinde korunur.
- TV `CaptionOrderGuard.resetTo` ile resetten sonra eski kuyruklanmış oturum
  olaylarının yeniden görünmesi önlenir (JVM 16/16 assertion).
- **78/78 Python host testi geçti**; FFmpeg/Tesseract ve SQLite/HTTP gerçek;
  PS5 discovery mock UDP, nöral model henüz gerçek ağırlıkla çalıştırılmadı;
  Windows EXE ve Android APK henüz derlenmedi.

## 0.5.0-dev — 15 Kasım 2026

- `QuietHybridTranslator`: öncelikli, hemen dönen yerel MarianMT çevirisi ile yalnız
  diyalog boşluğunda çalışan Qwen kalite düzenlemesini ayıran yeni kod.
- Düzeltmeler, oyun paketleri ve modele özgü kalite önbelleği arasındaki
  öncelik sırası; geciken Qwen sonucu güncel TV altyazısını hiçbir zaman güncellemez.
- Tek arka plan kalite işçisi, son 8 diyalogdan oluşan bounded kuyruk,
  açık/kapalı yaşam döngüsü; kalite çıktıları için sayı/biçim filtresi.
- Ollama `127.0.0.1` HTTP sınırı; bulut/uzak uç noktalar reddedilir.
- Windows UI'da `hybrid` motor seçeneği; durdururken kalite işçisinin temiz kapatılması.
- **87/87 Python host testi geçti** (önceki 78 + 9 yeni); yerel mock Ollama HTTP
  ve sanal Windows GUI kontrolü başarılı. Gerçek model ağırlığı yok,
  gerçek PS5 akışı, EXE/APK ve fiziksel ONVO testi yok.

## 0.6.0-dev — 15 Kasım 2026

- Ekran yakalama ve OCR ayrı iş parçacıklarına ayrıldı: yakalama artık yavaş
  Tesseract işini beklemiyor; maksimum tek bekleyen kare tutuluyor.
- Zaman aşımına uğrayan kare tanıma sonucunun altyazı olarak gösterilmesi
  engellendi. Yakalama zaman damgası korunuyor.
- Birebir aynı piksellerde OCR sonucu yeniden kullanılıyor; metin stabilizasyonu
  her karede zaman sırasına göre işlemeye devam ediyor.
- Kaybedilen/birleştirilen kareler, OCR işlem sayısı ve tekrar kullanım sayıları
  Windows canlı performans bölümüne eklendi.
- 7 yeni test: zaman aşımı, kuyruk baskısı, durdurma, piksel değişimi,
  kararlı görüntü ve gerçek Tesseract tekrar kullanımı. 94/94 toplam geçti.
- PS5 gerçek bağlantısı, gerçek nöral EN→TR, Windows EXE, Android TV APK hâlâ yok.


## 0.9.0-dev — 15 Kasım 2026

- Windows'ta halihazırda açık, görünür Remote Play penceresi başlığını
  otomatik bulma. Bağımsız PS5 protokol alıcısı **değildir**. Karışık
  birden çok pencere varsa otomatik seçim yapılmaz.
- OCR yakalama: başlangıç 6 FPS → 12 FPS, 6/10/12/15/20 seçenekleri ve
  üst sınır 20 FPS. Yüksek FPS CPU maliyetini artırabilir; gerçek oyun testi yok.
- Yerel EN→TR kurulumunda resmî `model.safetensors` ağırlık biçimi
  tercih edilir; eski `.bin`/pickle indirmesi kaldırıldı. Çevirinin
  gerçekten çalıştığını ilan etmeden önce aynı iki gerçek cümle testi şart.
- Model klasörü ve kullanıcı ayarlarının etkinleştirilmesi tek geri alma
  işlemi hâline getirildi. Ayarlar kaydedilemezse önceki model geri gelir.
- TV altyazı onayı: kimlik doğrulamalı `POST /api/v1/ack`; sınırlı, tek
  kullanımlık olay kaydı; Android'de 8 görevli arka plan onay kuyruğu.
  Windows'ta gerçek TV'den onay geldiğinde istemci alım p95 göstergesi.
  Host Java/HTTP testleri geçti; HDMI gösterim testi **değildir**.
- Gerçek Windows model/SDK, PS5 oturumu ve fiziksel ONVO kabulü hâlâ bekliyor.
