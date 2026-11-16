# CrPlaystationSubs 0.37.0-dev — 16 Kasım 2026 — doğrulanmış kaynak durumu

**Ürün tamamlanmadı. Bu sürüm, tam kaynak kod ve host testleri teslimidir; EXE/APK değildir.**

## Gerçek kod değişiklikleri

1. `windows/prepare_offline_model.py`: resmi sabitlenmiş MarianMT `model.safetensors`
   dosyasını dönüştürme staging dizininden ayırıp `.crps-official-source-cache/`
   klasöründe muhafaza. Her tekrar kullanımda gerçek SHA-256 kontrolü. Eksik
   veya bozuk cache ağırlığı tekrar sabit revizyondan indirilir; `--source`
   kullanıcı dizinlerine asla müdahale edilmez. Cache symlink'leri reddedilir.
   **Gerçek pretrained model ağırlıkları bu ortamda edinilemedi.**
2. `android-tv/.../OverlayService.java`: HDMI 60 saniyelik gösterimi tek başına
   başlatıldıysa süresi sonunda servis kapatılır; önceden çalışan PIN'li Windows
   altyazı dinleyicisi varsa bu dinleyici açık kalır.
3. `android-tv/.../OverlayService.java`: yeni Windows host/port/token bağlantısı
   gerçekten yeni dinleyici başlatınca CaptionOrderGuard yenilenir; başka PC
   oturumları retired-session defterine yanlış takılmaz. Eski worker callback
   ve ACK reddi korunur. Cihazdaki HDMI gerçek görünürlüğü hâlâ doğrulanmamıştır.
4. Android host oturum testi ve Python resmî-cache regresyonu eklendi.
   Eski HDMI source sözleşmesi yeni semantiğe güncellendi.

## Bu oturumda gerçekten çalıştırılan sınamalar

| Kontrol | Sonuç | Sınır |
|---|---|---|
| Python `scripts/run_python_bounded.py` | 546/546, 130 modül, 44 batch, 0 skip | Linux host; neural/pretrained model yok |
| Java `scripts/run_java_host_checks.sh` | 166/166 JVM assertion | Gerçek Android değil |
| Android Java kaynak `scripts/compile_tv_android_stubs.py` | 52 kaynak derlendi | Android SDK APK değil |
| `crps.acceptance.synthetic_ocr_gate` | Tesseract başarılı, 131 ms | Yapay çizilmiş örnek, PS5 karesi değil |
| Sabit pretrained MarianMT EN→TR | **Yapılmadı** | huggingface.co DNS çözümleme yok, CT2/transformers yok |
| Windows 11 PyInstaller EXE | **Yapılmadı** | Linux çalıştırma ortamı, Windows Python/PyInstaller yok |
| Android SDK 35 Gradle APK | **Yapılmadı** | SDK/Gradle yok, dl.google.com DNS çözümleme yok |
| ONVO HDMI / PS5 Remote Play | **Yapılmadı** | Fiziksel cihaz erişimi yok |

İlk tam Python koşumu, dış süreç 180 saniyelik araç zaman aşımıyla batch 15
sırasında sonlandı (test başarısızlığı değil). Bağımsız batch 15 kontrolü
11/11 geçti. Yeniden başlayan ikinci tam koşum 44/44 batch ve 546/546 testle
sıfır hata/skip olarak bitti. Nihai kanıt:
`docs/test-output/summary.json`, `docs/FULL_PYTHON_TESTS_V37.log`.

Resmî Android CLI Windows araç URL + SHA-256 kodda zaten doğruydu;
Google Android Developers sayfasındaki güncel checksum ile doğrulandı.
Kaynak: https://developer.android.com/studio
Resmî pretrained model kaynak revizyonu model ağacında mevcut; doğrulanan
kaynak: https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr/tree/cba33a6f3befae9c71e6fd87528c0eb3c8a464e6

## Kaynak olgunluğu — öznel, tamamlanmış ürün oranı değil

| Modül | v0.36 | v0.37 | Bu turun gerçek ilerlemesi |
|---|---:|---:|---|
| Windows UI / paketleme kaynakları | %97 | %97 | Native EXE yolu kabul edilmedi |
| Diyalog sırası / zamanlama | %99 | %99 | Windows motoru değişmedi |
| Windows–TV LAN | %99 | %99 | JVM regressions korundu |
| OCR / yakalama | %99 | %99 | Gerçek Tesseract host OCR çalıştı |
| Çevrimdışı MarianMT entegrasyon altyapısı | %96 | %97 | Tekrar model indirme sorunu çözüldü |
| Android TV kaynakları / eşleştirme | %88 | %90 | HDMI preview ve PC switch yaşam döngüsü |
| Gerçek bağımsız PS5 alıcısı | %0 | %0 | Yok |
| Gerçek pretrained MarianMT EN→TR kabulü | %0 | %0 | Ağırlık ve CT2 yok |
| Gerçek native EXE/APK kabulü | %0 | %0 | Binary üretilmedi |

Genel ürün yüzdesi kanıtlanmadı. Bu oranları gerçek ürün başarısı gibi yorumlama.

## En büyük kalan blokajlar

1. Resmî ve hash doğrulanmış 470 MB modelin edinilip CT2 INT8'e çevrilmesi,
   Windows 11 CPU üzerinde gerçek iki cümlenin Türkçeye çevrilmesi.
2. Windows 11'de gerçek `.exe`, Android SDK ile imzalı `.apk`, binary
   selftest/manifest/imza doğrulamaları.
3. ONVO Android 9'da HDMI 60s overlay görünürlüğü, PS5 HDMI oynanış
   sırasında Windows Remote Play görüntüsü ve gerçek OCR→çeviri gecikmesi.

Ürün kabulü açılmadan %0 alanları artırılmayacak. Önceki tüm kaynak
ve test kayıtları bu tam ZIP içinde muhafaza edilmiştir.
