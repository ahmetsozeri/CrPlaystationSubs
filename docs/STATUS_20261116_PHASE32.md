# CrPlaystationSubs v0.32.0-dev — 16 Kasım 2026

**Teslim tipi:** Tam kaynak kod + Python kaynak başlatıcısı. Bitmiş EXE,
Android APK, MarianMT ağırlıkları veya fiziksel PS5/ONVO kabulü içermez.

## Bu turda somut üretim kodu değişiklikleri

- Windows–TV `EventBus` artık yeni SHOW/CLEAR sonrası eskimiş SHOW'un
  geç gelen ACK'ini başarı olarak saymıyor. Öncesinde TTL dolmasa bile
  bu sahte teslimat onayı mümkün olabiliyordu. Gerçek loopback HTTP ve
  eşlenmiş istemci testleriyle doğrulandı.
- Yeni `windows/crps/native_pipeline_selftest.py` gerçek paketli MarianMT
  → `CaptionEngine` işçisi → PIN'le eşleştirilmiş localhost HTTP long-poll
  → SHOW alım onayı zincirini aynı native Windows EXE'de sınayacak.
- `windows/start.py` `--pipeline-selfcheck-out` seçeneğini destekliyor.
  `scripts/build_release_windows.ps1` artık eski OCR/nöral testine ek olarak
  EXE'nin bu gerçek testten geçmesini zorunlu tutuyor.
- `windows/crps/release_bundle.py` gerçek üretim paketini doğrularken
  `PIPELINE_BINARY_SELFTEST.json` içinde `model_injected=false`, native EXE,
  paketlenmiş gerçek model, iki SHOW ve iki alım onayı gerektiriyor.
- `scripts/prepare_and_build_windows.ps1`, birleşik kabul sonucunu ayrı
  `native_exe_neural_lan_pipeline_confirmed` bayrağı ile raporlayacak.
- Geliştirme amaçlı bağımsız test çeviricisi `host_fixture_only` sonucu
  verir; herhangi bir sahte model testi gerçek EXE kabulü olarak sayılmaz.

## Host düzeyinde doğrulamalar

| Kontrol | Bu turdaki sonuç | Ne değildir? |
| --- | --- | --- |
| Python tüm regresyon | **517/517**, 121 modül, 41 grup, 0 skipped, tamamlandı | Native Windows kabulü değil |
| Java JVM host | **104/104** | Fiziksel Android 9 değil |
| Android Java kaynak derleme | **48 dosya**, test Android API sınıflarıyla | Gerçek SDK/APK derlemesi değil |
| Native pipeline host senaryosu | Gerçek engine + gerçek localhost HTTP, iki onay | Çevirici test çiftidir; gerçek MarianMT değil |
| CLI gerçek ortam olmadan | Hata kodu 2 ve `status=blocked` raporu | Başarılı EXE raporu değil |
| Taşınabilir Python `.pyz` | v0.32.0-dev `--selfcheck` ve Xvfb GUI smoke başarılı | Windows .exe değil |

Kanıt: `docs/test-output/summary.json`, `docs/JAVA_HOST_TESTS_V32.log`,
`docs/ANDROID_HOST_SOURCE_V32.log`,
`docs/LAN_LATEST_RECEIPTS_AND_NATIVE_PIPELINE_V32.md`.

## Modül tahminleri (gerçek ürün tamamlanma yüzdesi DEĞİL)

| Modül | v0.31 | v0.32 |
| --- | ---: | ---: |
| Windows arayüz / üretim dağıtım kodu | %96 | %97 |
| Diyalog yönetimi | %99 | %99 |
| Windows–TV LAN kaynakları | %98 | %99 |
| OCR / görüntü yakalama kaynakları | %99 | %99 |
| Gerçek nöral çeviri *entegrasyon altyapısı* | %94 | %95 |
| Android TV kaynakları | %78 | %78 |
| Gerçek bağımsız PS5 video oturumu | %0 | %0 |
| Gerçek MarianMT EN→TR çıktı kabulü | %0 | %0 |
| Gerçek Windows EXE / Android APK kabulü | %0 | %0 |

## Ürün kapıları hâlâ açık

- Bu çalışma ortamında resmî MarianMT ağırlığı ve CTranslate2 runtime
  bulunmadığı, Hugging Face DNS erişimi çalışmadığı için **gerçek nöral
  inference yapılmadı**.
- Windows PyInstaller native EXE üretilmedi, Android SDK ile imzalı APK
  oluşturulmadı.
- Gerçek PS5 oturumu veya gerçek Remote Play pencere OCR testi yapılmadı.
  Uygulamada **bağımsız native PS5 video alıcısı henüz yoktur**.
- ONVO Android 9 TV'de HDMI girişinin Android `TYPE_APPLICATION_OVERLAY`
  katmanını üstte gösterip göstermediği fiziksel olarak doğrulanmadı.

Bu nedenle kaynak regresyon başarısı, PS5 üzerinde çalışan ve TV HDMI
üzerinde çeviri sunan **tamamlanmış ürün kanıtı değildir**.
