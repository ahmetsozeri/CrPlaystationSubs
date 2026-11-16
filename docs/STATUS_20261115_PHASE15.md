# CrPlaystationSubs 0.15.0-dev — kaynak teslim ve gerçek kabul raporu

**Tarih:** 15 Kasım 2026. Referans: `CrPlaystationSubs_0.14.0-dev_TAM_KAYNAK_20261115.zip`.

**Durum:** Bağımsız Windows + Android TV kaynakları geliştirilmiştir. Native
Windows EXE, derlenmiş Android TV APK, doğrudan PS5 video oturumu, gerçek
MarianMT/Qwen EN→TR çıkarımı ve ONVO HDMI kabulü hâlâ **yapılmadı**.

## Bu turda gerçek kodda yapılanlar

1. **HDMI kompozitör engelini izole etme:** Android TV'ye ayrı **HDMI katman
   testi (60 saniye)** eklendi. PIN, Windows, PS5, OCR ve model olmadan
   örnek Türkçe yazı gösterir. Bir dakikalık monotonic geri sayım bittiğinde
   servisi durdurur. Normal altyazı dinleme moduna geçildiğinde test iptal
   edilir. `HdmiOverlayProbe.java` ve `MainActivity`/`OverlayService` kaynakları
   değiştirildi. Kaynak testleri geçti, gerçek ONVO donanımında denenmedi.
2. **Yerel Windows–TV tanılama yolu:** `CaptionEngine.send_local_test` ve
   Windows arayüzündeki **TV'ye test altyazısı gönder (4,5 sn)** seçeneği;
   Türkçe `ğ ü ş ı ö ç` işaretli örnek satırı gerçek EventBus/LAN kanalından
   gönderir. Yavaş eski nöral sonuçları geçersiz kılar. SQLite'ya test
   çevirisi veya sahte nöral sonuç kaydetmez.
3. **Doğru onay ilişkilendirmesi:** `EventBus.source_acknowledged` 128 kayıtla
   sınırlı, oturuma ve kaynak sıra numarasına bağlı alım işaretini izler.
   Başka diyalogdan gelen ACK, testin başarılı olduğu şeklinde raporlanmaz.
   `POST /api/v1/ack` protokolü değişmedi.
4. **Gerçek Python HTTP ↔ Java istemci testi:** `DiagnosticTvWireProbe.java`
   ve `test_diagnostic_java_wire_v15.py`, üretim Python sunucusu ile gerçek
   Java ApiClient kaynaklarını localhost üzerinde PIN ile eşleştirerek aynı
   Türkçe test mesajını ve tekrarlanan ACK reddini doğrular.
5. **Android servis derleme kontrolü:** `scripts/compile_tv_android_stubs.py`
   Android SDK olmadan geçici/stub Android API sınıflarıyla **MainActivity ve
   OverlayService dahil bütün Java kaynaklarını** host `javac` ile derler.
   Bu gerçek Gradle/Android SDK derlemesi veya APK üretimi **değildir**.
6. Başarılı testler nedeniyle kaynak ZIP'in tüm eski dosyaları korunmuş ve
   hash manifesti/CRC kontrolleriyle yeni paket hazırlanmıştır.

## Kanıt ve sınırlar

| Alan | Sonuç | Gerçek / sahte sınırı |
|---|---|---|
| Python regresyonu | **278/278**, 76 modül, 26 batch, 0 skipped | Gerçek Python + SQLite/HTTP/FFmpeg/Tesseract ve kontrollü/sentetik video |
| Java host kontrolleri | **78/78** | Gerçek JDK, Android OS değil; yeni HDMI test zamanlayıcısı 14 kontrol |
| Bütün Android Java kaynak derlemesi | **Geçti**, 46 Java dosyası | **Geçici Android API stubları**, SDK veya APK değil |
| Türkçe test cümlesi Python → Java LAN | **Geçti** | Gerçek localhost TCP/üretim Java ApiClient; Android fiziksel cihazı değil |
| `.pyz --selfcheck`, sanal GUI aç/kapat | **Geçti** | Linux + Xvfb; Windows EXE değil |
| Gerçek PS5 görüntüsü | **Yok / doğrulanmadı** | Haricî Remote Play penceresi yöntemi ayrı |
| Gerçek EN→TR nöral çıkarım | **Yok / doğrulanmadı** | Gerçek ağırlıklar indirilemedi |
| Windows EXE ve Android APK | **Üretilmedi** | Windows/Android derleme ortamı mevcut değil |
| ONVO HDMI üzerinde test yazısı | **Cihaz testi yapılmadı** | Fiziksel HDMI kompozitörü gerektirir |

Loglar: `docs/test-output/summary.json`, `docs/JAVA_HOST_TESTS_V15.log`,
`docs/ANDROID_SOURCE_HOST_COMPILE_V15.log`. Kullanıcı için tek gerçek donanım
kabul akışı: `docs/HARDWARE_ACCEPTANCE_TV.md`.

## Önceki → güncel kaynak olgunluğu (ürün tamamlanma oranı değildir)

| Modül | v0.14 | v0.15 |
|---|---:|---:|
| Windows arayüzü | %83 | %84 |
| Diyalog ve öncelik yönetimi | %98 | %98 |
| Windows–TV LAN | %96 | %97 |
| OCR/video yakalama | %92 | %92 |
| Çevrimdışı nöral çeviri altyapısı | %81 | %81 |
| Android TV kaynakları | %70 | %75 |
| Gerçek bağımsız PS5 video alıcısı | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Native Windows EXE / Android APK | %0 | %0 |

Bu sayılar kaynak hazırlığı için öznel tahminlerdir. Bu yüzden v0.15
çalışır ürünün %75 olduğu veya kalan kritik engellerin çözüldüğü anlamına
**gelmez**. Fiziksel ONVO üzerinde HDMI overlay testinin başarısız olması,
TV-only mimarinin cihazda çalışmayabileceğini gösterir. Üçüncü taraf kodu
kopyalanmadı; telifli oyun metni veya PlayStation anahtarları eklenmedi.
