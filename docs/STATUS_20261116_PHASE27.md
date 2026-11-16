# CrPlaystationSubs v0.27.0-dev — kaynak teslim / teknik doğrulama

**Tarih:** 16 Kasım 2026. **Temel:** v0.26.0-dev tam ZIP (638 dosya).

## Bu turdaki kod geliştirmeleri

1. **Gerçek alt süreç takılmasını sınırlama:** `windows/crps/video_devices.py`
   içindeki `RawRgbStream`, anonim FFmpeg borusundan ayrı bir işçiyle kare okur.
   OCR capture thread'i artık bloke olabilecek `.read()` çağrısını doğrudan
   yürütmez. Kuyruk **tek kare ile sınırlı**; ağır OCR sırasında bellek sınırsız
   büyümez, son gelen kare önceliklidir. `frame_timeout_s=2.5` (değiştirilebilir),
   `close()` alt süreci sonlandırarak bekleyen okumayı keser.
2. **Görüntü kaynağı yeniden başlatma:** `FFmpegDirectShowSource.reopen()`
   yalnız mevcut kamera/virtual-cam FFmpeg okuyucusunu kapatır; kullanıcı
   `close()` ile durdurduysa kaynak yeniden açılamaz. `OcrMonitor` hata
   sonrasında **en fazla 5 deneme/60 saniye** yapar, hatalı kareleri siler ve
   yeni kaynağın gerçekten görüntü vermesini bekler. Devamlı kopmada durur.
3. **Eski diyaloğun tekrar görünmesini önleme:** Kaynak kesilince boş altyazı
   olayı gönderilir; OCR işçisinin daha önce okuyup hâlâ işlediği karelerin
   `capture_generation` değeri değişince sonuç atılır. `SubtitleDebouncer`
   ve kare önbelleği yeni oturum için sıfırlanır.
4. **Gözlemlenebilirlik:** Windows GUI'de OCR hata ve yeniden bağlantı sayısı
   canlı istatistiklere eklenmiştir.
5. **Doğrulanmış model kurulumu tekrar kullanma:** `windows/prepare_offline_model.py`
   sağlam CT2 dizinine bakar ama **yalnız dosyaları bulmayı başarı saymaz**;
   önce iki özgün İngilizce cümlenin gerçek EN→TR smoke testinden geçmesi
   gerekir. Geçerse indirme, ağırlık dönüşümü ve önceki modelin yerine yazma
   atlanır. Geçmezse güvenli yeniden kurulum yoluna dönülür. `--force` ve
   açık `--source` kullanıcı tercihiyle kurulum atlanmaz.
6. **Windows model kurulum verimliliği:** `setup_model_windows.ps1` var olan
   64-bit Python 3.11/3.12 sanal ortamını korur; runtime içe aktarımı ve
   `pip check` sağlamsa tekrar paket indirmez. `--verify-existing-only`
   ağ erişimi gerektirmez ve gerçek smoke testi geçerse PyTorch/HF Hub
   paketlerini yeniden indirmez. Model yoksa/bozuksa hazırlama bağımlılıkları
   ve resmi model indirmesi ancak o zaman gerekir.

## Test kanıtları ve sınırlar

- Linux ortamında gerçek Python alt süreçlerinde **bilerek kare göndermeme**, 
  **bir kare gönderip aniden bitirme** ve **hızlı gelen kareleri sınırlı bellekle
  tutma** durumları sınanmıştır.
- Yapısal sahte DirectShow kaynaklarında sınırlı `reopen`, sürekli kopma ve
  OCR henüz bitmeden kaynak değişmesi senaryoları test edilmiştir.
- Python model kurulum testlerinde doğrulama geçiyorsa yeniden indirme
  engellenmiştir; smoke girişleri test çiftidir, **gerçek MarianMT EN→TR
  çıkarımı değildir**. Gerçek modelde smoke test hâlâ zorunludur.
- Android Java host regresyonu ayrı raporlanır. Fiziksel ONVO Android 9 veya
  HDMI katmanı denetlenmemiştir.
- Windows PowerShell scriptleri kaynak/test düzeyinde incelenmiştir; bu
  Linux ortamında PowerShell veya Windows EXE oluşturulmadı.

## Geliştirme olgunluğu (ürün tamamlanma oranı değildir)

| Modül | v0.26 | v0.27 |
| --- | ---: | ---: |
| Windows GUI / dağıtım | %94 | %94 |
| Diyalog / sıra yönetimi | %98 | %98 |
| Windows–TV yerel ağ | %98 | %98 |
| OCR / ekran / video kaynakları | %96 | %97 |
| Çevrimdışı model **altyapısı** | %93 | %94 |
| Android TV kaynakları | %78 | %78 |
| Doğrudan bağımsız PS5 oturumu | %0 | %0 |
| Gerçek MarianMT EN→TR kabulü | %0 | %0 |
| Gerçek Windows EXE / Android APK derlemesi | %0 | %0 |

## Kesin ürün engelleri

1. **Doğrudan PS5 alıcısı yok.** Kullanıcı zaten açık/izinli Windows Remote
   Play penceresi veya DirectShow video kaynağı üzerinden OCR yapabilir.
   Bunlar bağımsız PS5 protokol istemcisi değildir; gerçek oyun görüntüsü
   çalıştırılarak doğrulanmadı.
2. **Gerçek nöral model ağırlıkları yok.** Linux ortamında Hugging Face DNS
   çözümlemesi başarısız; CTranslate2 / Transformers burada kurulu değildir.
   Gerçek Türkçe çıkarım testi bu nedenle yapılmadı.
3. **EXE ve APK yok.** Geliştirme Linux ortamında, PyInstaller/Android SDK yok.
   Windows 11 ortamında `BUILD_WINDOWS.cmd` ile gerçek derleme/selftest gerekir.
4. **ONVO HDMI overlay görünürlüğü doğrulanmadı.** Android TV arayüzünde
   bağımsız HDMI testi mevcuttur ama gerçek televizyonda çalıştırılmadı.

Bu sürüm **tam kaynak teslimidir, kurulabilir tamamlanmış ürün değildir**.
Test günlükleri `docs/test-output/`, JVM logu `docs/JAVA_HOST_TESTS_V27.log`
ve bütünlük manifesti `docs/SHA256SUMS.txt` içindedir.

## Nihai host doğrulaması

- **Python 464/464 başarılı**, **110 test modülü, 37 ayrı grup, sıfır atlanan test**. `docs/test-output/summary.json` ve `batch-01.log`–`batch-37.log` incelenebilir.
- İlk tam koşumda hibrit çeviri testinin SQLite geçici klasör temizliği yarış nedeniyle başarısız oldu. Önce asenkron cache yazıcısını kapatan test teardown düzeltildi; başarısız ilk log `docs/test-output/batch-25-first-failure-v27.log` içinde korundu ve son 25. grup başarılı çalıştı.
- **104/104 Java JVM host assertion başarılı** (`docs/JAVA_HOST_TESTS_V27.log`). Ayrıca Android test API sınıflarıyla **48 Java kaynak dosyası derlendi**; bunlar gerçek Android APK/ONVO kabulü değildir.
- `.pyz --selfcheck` güncel 0.27.0 sürümünü bildirdi; Xvfb sanal masaüstü üzerinde `.pyz --gui-smoke` aç/kapat testi başarılı. Windows EXE değildir.
