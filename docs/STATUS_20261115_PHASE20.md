# CrPlaystationSubs 0.20.0-dev — doğrulanmış kaynak raporu

Tarih: 15 Kasım 2026. Önceki sürüm: v0.19.0. Teslim türü: **SOURCE_ONLY** (native EXE/APK yok).

## Esas değişiklik 1: resmî, sabit SafeTensors modelin kullanılabilmesi

Model deposunun `main` dalında `model.safetensors` yok; eski resmî
`cba33a6f3befae9c71e6fd87528c0eb3c8a464e6` commit'inde yaklaşık
470 MB `model.safetensors` var. Resmî dosya SHA-256:

`1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1`

Kaynak: https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr/blob/cba33a6f3befae9c71e6fd87528c0eb3c8a464e6/model.safetensors

Güncellenen `windows/prepare_offline_model.py` varsayılan olarak yalnız bu
immutable revizyonu ve gerekli tokenizer/config dosyalarını `snapshot_download`
ile ister. `pytorch_model.bin` indirilmez. Tam ağırlık SHA-256'sı parçalı
okunarak eşleştirilir; eşleşmezse etkinleştirme reddedilir. Kurucunun
önceki modelin kaybolmasını engelleyen atomik yayın/geri alma mantığı korunur.
Kullanıcının yasal edinilmiş eski `.bin` snapshot'ları, yalnız
`torch.load(weights_only=True)` ile yerel olarak dönüştürülebilir; bu
snapshot'lar resmî SHA doğrulandı sayılmaz. Kaynak metadata'sı buna göre
ayrıldı, yanlış resmî kaynak iddiası yazılmaz.

**Gerçeklik:** Buradaki Linux ortamında `huggingface.co` DNS çözümlenmiyor.
Resmî model ağırlıkları indirilmedi, CTranslate2 native inference denenmedi.
Sabit sürümün yükleme kodu ve kontrolü host unit testleriyle doğrulandı.

## Esas değişiklik 2: EXE'nin içinden gerçek EN→TR kabul zorunluluğu

`windows/start.py` yeni `--model-selfcheck-out <json>` başsız girişini
destekliyor. `windows/crps/binary_selftest.py` iki semantik örneğin
**native EXE'nin CTranslate2Translator'ından** geçmesini zorunlu tutuyor.
`Start-Process -Wait -PassThru` ile çalışan PowerShell builder, hem mevcut
`BINARY_SELFTEST.json` OCR raporunu hem yeni `NEURAL_BINARY_SELFTEST.json`
model raporunu denetler. Gerçek model ağırlığı, tokenizer veya native DLL'ler
eksikse üretim derlemesi başarısız sayılır. Geliştirme skip opsiyonu
bildirimsiz kullanılmaz; rapor ve final ürün kabulü false kalır.

**Gerçeklik:** Python testlerine sahte çeviri enjekte edilirse rapor
`host_fixture_only` döner; native Windows kanıtı olamaz. Bu ortamda
PyInstaller/Windows/Android SDK ve cihaz erişimi olmadığından gerçek binary
oluşturulmadı. Başsız gerçek deneme, model ayarı bulunmadığında exit code 2
ve `blocked` JSON raporu verdi.

## Host doğrulaması

| Test | Sonuç | Sınır |
|---|---|---|
| Python tam regresyon | 349/349 (93 modül; 31 grup; 0 skipped) | Gerçek kaynak ve kontrollü mock'lar |
| Java host | 104/104 | Gerçek JVM, Android OS değil |
| Android kaynak javac | 48 Java kaynağı test API sınıflarıyla derlendi | APK/Android SDK değil |
| Yeni sabit model SHA testi | Geçti | 470MB ağırlık bu ortamda bulunmadı |
| Yeni native EXE model kabul testleri | Geçti | Sahte nesneler native kanıt olamıyor |
| Gerçek PS5 video | Yapılmadı | PS5/Windows oturumu yok |
| Gerçek nöral EN→TR | Yapılmadı | Model ağırlıkları yok |
| Windows native EXE / Android APK | Üretilmedi | Platform/SDK erişimi yok |
| Fiziksel ONVO HDMI üst katman | Test edilmedi | Cihaz yok |

Kanıtlar: `docs/test-output/summary.json`, `docs/JAVA_HOST_TESTS_V20.log`,
`docs/ANDROID_SOURCE_HOST_COMPILE_V20.log`.

## Modül ilerleme tahminleri (üretim kabulü değil)

| Modül | v0.19 | v0.20 |
|---|---:|---:|
| Windows arayüz/başlatıcı | %85 | %87 |
| Diyalog/sıralama | %98 | %98 |
| Windows–TV iletişimi | %98 | %98 |
| OCR ve görüntü yakalama | %96 | %96 |
| Çevrimdışı nöral model **kurulum altyapısı** | %83 | %87 |
| Android TV Java kaynakları | %78 | %78 |
| Gerçek bağımsız PS5 video oturumu | %0 | %0 |
| Gerçek EN→TR nöral kabulü | %0 | %0 |
| Native EXE/APK derleme kabulü | %0 | %0 |

Yüzdeler kaynak olgunluğu tahminidir; çalışabilir ürünün tamamlanma
oranı değildir. Ağırlıklar/Windows/PS5/ONVO cihazı olmadan son ürün
iddiasında bulunmak doğru değildir.

## Sonraki kesin kabul kapıları

1. Gerçek Windows 11 cihazda `BUILD_WINDOWS.cmd` ile resmî SafeTensors
   indirmesi, checksum, CTranslate2 dönüştürme ve gerçek Türkçe smoke.
2. Gerçek Windows EXE'nin `NEURAL_BINARY_SELFTEST.json` ile bağımsız
   doğrulanması; gerçek Android SDK ile APK derleme.
3. Görünür gerçek PS5 Remote Play video kaynağından Tesseract OCR.
4. ONVO Android 9'da 60 saniyelik HDMI test katmanı ve gerçek 30–60 dakikalık
   konuşma/düşük gecikme ve senkron kabulü.

Bu koşullar eksikse proje tamamlanmış sayılmamalı. Üçüncü taraf altyazı
uygulamalarının kod, görsel, marka veya oyun paketleri projeye alınmadı.
