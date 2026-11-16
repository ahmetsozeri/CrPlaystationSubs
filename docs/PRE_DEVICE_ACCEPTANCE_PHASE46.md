# CrPlaystationSubs v0.46.0-dev — doğrulanmış cihazsız kabul (16 Kasım 2026)

**Gerçek native v0.46 Windows EXE + Android APK ve birleşik ZIP başarıyla derlendi.**
Doğrulayan GitHub Actions: https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43945725935

- Resmî Helsinki-NLP MarianMT ağırlıkları doğrulandı, Windows'ta CTranslate2 CPU INT8 gerçek EN→TR çıkarımı ve paketli PyInstaller EXE OCR/LAN/ACK öz testleri başarılı.
- Android APK SDK35/Gradle ile imzalı debug olarak derlendi; paket adı `com.crplaystationsubs.tv`, sürüm `0.46.0-dev`, minimum API 26, hedef API 32.
- **Birleşik native ZIP:** 3.833 dosya, 392.557.435 bayt; kaynak native manifestine göre ZIP CRC ve SHA-256 doğrulandı. İç ZIP SHA-256: `bb330b03a865581cd28a9dc6973c4cf0cbad65cd5813f251a10bbbf6f41c1288`. Bu model ve runtime içeren binary teslimidir; fiziksel kurulum kabulü değildir.

**v0.46 paketli Windows EXE ile gerçek MP4 OCR → MarianMT:**
https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43947678923 — gerçek FFmpeg kullanıldı; 9sn tamamen özgün test klibi (72 kare); gerçek Tesseract → gerçek CTranslate2/MarianMT → CaptionEngine gösterimi geçti. Önceki v0.45 aynı testinde 71 işlenen kare, 3/3, p95 468ms kaydedilmişti (https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43944949539). Bunlar PS5 görüntüsü veya gerçek oyuncu donanımı performans sonuçları değildir.

**Aynı v0.46 APK/EXE ile GUI ve Android 9 emülatörü:**
https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43947732017 — hem Windows GUI gerçek açılış/kapanış, hem Android 9 emulator API28 APK kurulum/başlatma, Android TYPE_APPLICATION_OVERLAY penceresi/60sn gizlenmesi, yalnız uygulama izni ile foreground service, eşleştirilmiş Android → Python yerel LAN, sentetik Türkçe gösterim ACK başarılı. Emülatör donanımı ONVO haricî HDMI birleştiricisi değildir.

## Kaynak testleri
v0.46 kaynak Python tam regresyon 614/614 (48 grup), Java JVM 184/184, Android Java stub compile 53/53; bunlar native ve fiziksel donanım testlerinden ayrı tutulur.

## Önceki → güncel kabul (yalnız belirtilen kapsamda)

| Kapı | v0.45 | v0.46 |
|---|---:|---:|
| Windows gerçek EXE, MarianMT + OCR/LAN otomatik kabul | %100 | %100 |
| Android APK derleme ve imza/API doğrulaması | %100 | %100 |
| Windows GUI ve Android 9 emülatör smoke | %100 | %100 |
| Kendi sürümünün gerçek MP4→OCR→MarianMT native kabulü | %0 | %100 |
| PS5 gerçek Remote Play görüntüsü + HDMI eşzamanlı kabulü | %0 | %0 |
| ONVO OV50352 haricî HDMI üzerinde Android overlay | %0 | %0 |

Kaynak olgunluğu tahminleri: Windows UI %98→%98, diyalog sırası %99→%99, LAN %99→%99, OCR/yakalama %99→%99, MarianMT entegrasyonu %98→%98, Android TV kaynakları %92→%92. **Genel ürün hazır yüzdesi atanmadı**; fiziksel iki ağır kabul engeli açık.

## Fiziksel kabulü gerektiren engeller
1. PS5 HDMI TV oyununu sürdürürken Windows Remote Play gerçek video karesi ve kontrolü aynı anda alabiliyor mu?
2. ONVO OV50352'nin gerçek Android 9 firmware'i `TYPE_APPLICATION_OVERLAY` katmanını haricî HDMI video üzerinde çiziyor mu?
3. Kullanıcı PC/oyun/FPS altında p50/p95 toplam gecikme ve uzun süreli stabilite; Windows CI sentetik testleri bunları kanıtlamaz.

**Geliştirme APK'sı debug imzalıdır, ONVO üzerinde henüz fiziksel kurulup kabul edilmedi.** İzinsiz oyun diyalogları, üçüncü taraf bulut/API, telefon veya ek yakalama donanımı kullanılmadı. Kullanıcıdan sık USB testleri istenmemelidir.
