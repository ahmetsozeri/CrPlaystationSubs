# CrPlaystationSubs v0.29.0-dev — doğrulanmış kaynak geliştirme durumu

**Tarih:** 16 Kasım 2026 · **Temel:** v0.28.0-dev / 654 kaynak-rapor girdisi. 
**Teslim:** tam kaynak ZIP ve kaynak Python `.pyz`; **Windows EXE, Android APK veya eğitimli MarianMT ağırlığı değildir**.

## Bu turdaki gerçek çalışma hatası ve düzeltme

**Hata:** `windows/crps/engine.py::CaptionEngine.on_text()` doğrudan kullanılan
`CTranslate2Translator`, özel translator veya `MemoryTranslator` gibi
`find_hot` metodu olmayan sağlayıcılarda son çare olarak
`self.memory.find()` çağırıyordu. Bu yöntem SQLite bağlantısı açar ve
özellikle disk kilitliyse **OCR çağıran capture thread'ini bloke eder**.
Bu, 250 ms kadar kısa görünür İngilizce altyazıların yakalanamamasına yol
açabilecek bir gerçek zamanlı hata; önceki kodun “disk-free hot path”
açıklaması da bu durum için doğru değildi.

**Düzeltme:** OCR thread'i yalnız `translator.find_hot()` veya
`memory.find_hot()` kullanır. Bunlar RAM içinde arama yapar; bilinmeyen
satır için hemen çeviri işçisine görev verir. Doğrudan (öncelik
sarmalayıcısız) çeviri motorlarında soğuk SQLite okuması işçi
içinde yapılır. Böylece kullanıcı düzeltmeleri ve oyun paketleri
**nöral çeviriden önce** kontrol edilir, fakat gerçek zamanlı OCR thread'i
soğuk veritabanı beklemez. Disk sorgusu hata verirse doğrudan çeviri
motoru çalışmaya devam edebilir; kullanıcı için hata kaydı tutulur.

**Önemli:** Bir disk okuması çok uzarsa o satırın çeviri işlemi zaman aşımına
girebilir; başta konmuş tazelik sınırı kaldırılmadı. Eski sözün geç de
olsa ekrana gönderilmesi engellenir. Normal `PrioritizedTranslator`
çalışması ve sıcak manuel düzeltmelerin hızlı yolu korunmuştur.

## Önce / sonra aynı kodla ölçüm (yapay disk kilidi)

| Ölçüm | v0.28.0 | v0.29.0 |
| --- | ---: | ---: |
| `CaptionEngine.on_text` çağrı süresi | **281.22 ms** | **0.07 ms** |
| 280 ms soğuk DB sorgusunu yapan | `MainThread` | `crps-translation-2` |
| Gerçek gösterim olayı | Evet | Evet |

Karşılaştırmada gerçek `CaptionEngine`, bellek veritabanı ve EventBus
kodları kullanıldı. **280 ms gecikme sabit `sleep` ile simüle edildi;**
Tesseract, PS5 videosu, MarianMT inference veya Android TV HDMI katmanı
bu ölçüme dahil değildir. Gerçek PS5 gecikmesinde 0.07
ms sonucu verileceği iddia edilmez. Tekrarlanabilir kaynak:
`windows/benchmark_ocr_disk_boundary_v29.py`.

## Testler ve ayrım

- **Python regresyonu: 476/476 başarılı**,
  **113 test modülü**, **38 sınırlı grup**, **0 skipped**.
  `docs/test-output/summary.json` ve tüm `batch-*.log`.
- **Java host: 104/104**; 48 Android Java kaynak dosyası geçici API test
  sınıflarıyla derlendi. Resmî Android SDK veya gerçek APK değildir.
- Yeni `test_cold_ocr_cache_boundary_v29.py`: 6 regresyon testi:
  OCR thread'inde 280 ms disk beklememe, soğuk kullanıcı düzeltmesinin
  nöral taslaktan önce gelmesi, süresi dolmuş geç Türkçe metnin
  yayımlanmaması, eski `find_cached` çağrısının OCR thread'ine
  sızmaması ve veritabanı arızasında çeviriye devam edilmesi. Anında
  sıcak düzeltme de korunmuştur.
- `windows/portable/CrPlaystationSubs.pyz --selfcheck`: sürüm `0.29.0-dev`.
  `--gui-smoke` Linux Xvfb üzerinde açılıp kapandı.
- ZIP üyeleri v0.28 arşivine göre korunacak, CRC ve dosya bazında SHA-256
  manifestiyle doğrulanacak. Son doğrulama `docs/PACKAGE_INTEGRITY_V29.md`.

## Modül bazında önceki / güncel tahmini kaynak olgunluğu

| Modül | v0.28 | v0.29 |
| --- | ---: | ---: |
| Windows arayüzü ve dağıtım | %95 | %95 |
| Diyalog sıralama / tazelik | %98 | %98 |
| Windows–TV LAN | %98 | %98 |
| OCR girişinin canlı akış güvenilirliği | %98 | **%99** |
| Çevrimdışı EN→TR altyapısı | %94 | %94 |
| Android TV kaynakları | %78 | %78 |
| Bağımsız native PS5 video oturumu | %0 | %0 |
| **Gerçek MarianMT EN→TR kabulü** | **%0** | **%0** |
| **Gerçek Windows EXE / Android APK derlemesi** | **%0** | **%0** |

Bu yüzdeler **kaynak olgunluğu tahminleridir**, gerçek kullanılabilir
ürünün tamamlanma oranı **değildir**.

## Bitmiş ürün için kapanmamış kabul koşulları

1. Resmî sabitlenmiş Helsinki-NLP EN→TR nöral ağırlıkları edinilmeli ve
   **gerçek CTranslate2 Türkçe metin** ürettiği doğrulanmalı. Bu ortamda
   `ctranslate2`, `transformers` ve model ağırlıkları bulunmuyor; `.pyz`
   bunları içermez. Gerçek model testi **yapılmadı**.
2. Windows 11'de PyInstaller native EXE ve gerçek Android SDK/Gradle APK
   derlemesi, EXE'den `BINARY_SELFTEST.json` ve
   `NEURAL_BINARY_SELFTEST.json`, APK imza doğrulaması gereklidir. Bu
   oturumda **Windows EXE ve APK üretilmedi**.
3. PS5 Remote Play görüntüsü açık bir Windows penceresi üzerinden veya
   ileride bağımsız bir istemciyle gerçekten alınmalı; mevcut kaynak
   bağımsız PS5 protokolünü uygulamamıştır.
4. Fiziksel ONVO Android 9 TV'de `TYPE_APPLICATION_OVERLAY` katmanının
   HDMI girişinin üstünde görünmesi, görüntü gecikmesi ve 30–60 dakika
   çalışma kabulü gerekir. Bu durum **donanım olmadan doğrulanamaz**;
   OEM video compositing üçüncü taraf katmanı engelleyebilir.

**Sonuç:** Kaynakta ölçülmüş bir OCR bloke olma hatası kapatıldı. Tam
ürünün kurulabilir/çalışır olduğu iddia edilmemelidir.
