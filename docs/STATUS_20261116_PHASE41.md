# CrPlaystationSubs v0.41.0-dev — 16 Kasım 2026

> **GELİŞTİRME / SON ÜRÜN DEĞİL.** Bu ortamda resmî pretrained MarianMT ağırlıkları ve CTranslate2 yoktur. Windows 11 native EXE, Android SDK ile APK, PS5 HDMI eşzamanlılığı ve ONVO HDMI üst katmanı gerçek cihazlarda doğrulanmadı. Eski kaynaklar ve kararlar aynen korunur.

## Bu turdaki ürün kodu

- `windows/crps/translation.py`: `CTranslate2Translator.warm_up()` artık kısa bir cümleyi gerçek yerel CT2 ile çevirerek kernel/ilk çıkarım maliyetini karşılar; fixture/hatırlanmış Türkçe sabit cevap kullanmaz.
- `windows/crps/gui.py`: Windows başlatma sırasında mevcut arka plan model hazırlayıcısı, canlı OCR ve LAN açılmadan önce CT2'yi ısıtır; iki motorlu hibrit akışta da CT2 ısınır. Model hata verirse hazır sayılmaz.
- `windows/crps/native_pipeline_selftest.py`: 16 saniyelik *işlevsel* native kabul ile canlı uygulamanın **1600 ms** kaynak yaş sınırını ayırır. Gerçek EXE'deki aynı CT2 backend + CaptionEngine ile 3 yeni sentetik İngilizce satır için deadline ölçer; geç sonucu kabul etmez. Bu gerçek PS5 karesi veya TV HDMI kabulü değildir.
- `scripts/build_release_windows.ps1` ve `scripts/prepare_and_build_windows.ps1`: gerçek EXE'de bu üretim-son-tarih ölçümlerini zorunlu rapor alanlarına bağlar; yetişmeyen model için ayrı uyarı verir. İleri sürüm için dosya/doğrulama kontrolü; gerçek Windows derlemesi burada yapılmadı.
- Yeni `test_real_time_native_gate_v41.py` ve `test_native_warmup_v41.py`: hızlı/geç model, soğuk başlangıç ve GUI arka plan sözleşmeleri. Bunlar **host fixture** testleridir, pretrained MarianMT kanıtı değildir.

## Fiziksel kabul için kalan zorunluluk

1. Sabit resmî `Helsinki-NLP/opus-mt-tc-big-en-tr` SafeTensors ağırlığını indirip SHA-256 doğrulamak, gerçek CTranslate2 int8 dönüşümü ve CPU EN→TR testi.
2. Windows 11'de gerçek `CrPlaystationSubs.exe` üretip `BINARY_SELFTEST.json`, `NEURAL_BINARY_SELFTEST.json`, `PIPELINE_BINARY_SELFTEST.json` raporlarını doğrulamak. `realtime_engine_candidate` alanı ancak bu gerçek EXE'de anlamlı olur.
3. Resmî Android SDK 35 ile imzalı Android 9 uyumlu `.apk` üretmek ve ONVO'ya kurmak.
4. Gerçek PS5 HDMI + Remote Play eşzamanlı oyun akışını ve ONVO HDMI üzerinde Android `TYPE_APPLICATION_OVERLAY` görünürlüğünü cihaz üzerinde gözlemek.


## Bu turda yürütülen doğrulama

| Kontrol | Sonuç | Kanıt türü |
|---|---|---|
| Python tam regresyon | **575/575**, 138 modül, 46 grup, 0 atlanan | Linux/host; `docs/test-output/summary.json` |
| Java JVM mantık testleri | **166/166** | Gerçek JVM, Android cihazı değil |
| Android Java kaynakları | **52/52 stub compile başarılı** | Resmî Android SDK/APK değil |
| Tesseract OCR | Gerçek sistem Tesseract ile sentetik görüntü okundu | Linux OCR motoru, PS5 karesi değil; `TEST_REPORT_20261116_PHASE41_ENVIRONMENT.json` |
| Windows kaynak sürümü / release kontrolü | Seçilmiş 33 test başarılı | Mock/test kaynak sözleşmeleri |
| Gerçek MarianMT SafeTensors + CT2 | **YAPILAMADI** | Resmî ağırlık indirilmedi, `ctranslate2` yok |
| Windows 11 native EXE | **ÜRETİLEMEDİ** | Bu makine Linux, Windows/native araçları yok |
| Android SDK/Gradle APK | **ÜRETİLEMEDİ** | Gerçek SDK/Gradle kurulumu yok |
| PS5 Remote Play + ONVO HDMI overlay | **YAPILAMADI** | Fiziksel cihaz erişimi yok |

## Önceki → Güncel modül durumu

Bunlar **kaynak olgunluğu tahminleridir**, çalışır ürün yüzdesi değildir. Yeni gerçek donanım/standalone çıkarım kabulü olmadan otomatik yüzde yükseltilmedi.

| Modül | v0.40 | v0.41 |
|---|---:|---:|
| Windows UI / paketleme kaynakları | %98 | %98 |
| Diyalog sıralaması / zamanlama | %99 | %99 |
| Windows–TV LAN | %99 | %99 |
| OCR / yakalama kaynakları | %99 | %99 |
| MarianMT entegrasyon kaynakları | %98 | %98 |
| Android TV kaynakları | %91 | %91 |
| Gerçek bağımsız PS5 alıcısı | %0 | %0 |
| Gerçek MarianMT EN→TR kabulü | %0 | %0 |
| Gerçek Windows EXE / Android APK kabulü | %0 | %0 |

**Önemli performans dürüstlüğü:** `realtime_engine_candidate` yalnız gerçek Windows EXE + gerçek model üzerinde ölçüldüğünde anlamlı. Bu oturumda üretilmiş ölçüm yalnız kaynak/fixture sözleşmesidir ve hiçbir `BUILD_REPORT.json` gerçek native başarı raporu oluşturulmamıştır.
