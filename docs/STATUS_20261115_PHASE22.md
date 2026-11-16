# CrPlaystationSubs v0.22.0-dev — gerçek paketlenebilir nöral model çalışması

**Tarih:** 15 Kasım 2026 · **Temel:** önceki v0.21.0-dev tam kaynak
(0.19 dahil önceki değişiklikleri korur).

## Giderilen somut ürün engeli

Önceki derleme zinciri gerçek MarianMT'yi kullanıcının Windows
`%LOCALAPPDATA%/CrPlaystationSubs` dizinine kuruyor ve EXE'yi aynı
bilgisayarda model ile test ediyordu. Fakat onedir EXE ile **model
klasörünü birlikte dağıtmıyordu**. Dolayısıyla EXE başka Windows
bilgisayarında çalışsa da offline EN→TR çeviri kaynağını bulamayabilirdi.
Bu sorunu gideren kodlar:

- `windows/crps/model_bundle.py`: asıl CT2 `model.bin`, CT2 `config.json`,
  `source_config.json`, `source/target.spm`, tokenizer/vocab, model köken
  kaydı ve CC BY 4.0 lisans/atıf bildirimini **streaming dosya kopyasıyla**
  EXE yanına alır. Dosyaları SHA-256 ile karşılaştırır, tek klasörde
  hazırlar; var olan sağlam modeli başarısız hazırlıkta korur.
- `windows/bundle_model_windows.py`: kullanıcı ayarlarının belirttiği veya
  açıkça seçilen yerel, dönüştürülmüş modelden release kopyasını üretir.
- `scripts/build_release_windows.ps1`: gerçek Windows EXE derlendikten ve OCR
  selftest'i geçtikten sonra model klasörünü
  `release/CrPlaystationSubs/models/marian-ct2` dizinine paketler.
  Ardından EXE'yi `--model-selfcheck-out ... --require-bundled-model` ile
  başlatır. Eski `LOCALAPPDATA` modelini testten geçirerek release kabulü
  elde etmek artık mümkün değildir. Nöral model olmadan sadece
  `-SkipNeuralAcceptance` geliştirme derlemesi yapılabilir.
- `windows/crps/binary_selftest.py`: gerçek frozen EXE nöral testi yalnız
  paketlenmiş, hash doğrulaması geçen modelden iki anlam kontrolü olan
  EN→TR çıktı üretince `packaged_model_verified=true` yazabilir.
  Test-double inject edilen testler **asla** frozen Windows model kanıtı
  sayılmaz.
- `windows/crps/settings.py`: temiz profil + doğrulanmış model dosyası
  paketlenmişse kullanıcıdan ilk kullanımda yeniden indirme istemez;
  başka PC'den kopyalanmış geçersiz yol paket modeline dönebilir, açıkça
  seçilmiş memory modu korunur.
- `windows/crps/release_bundle.py`: ürün dağıtımında gerçek nöral kanıt
  ile `MODEL_SHA256.json`, `MODEL_NOTICE.txt`, model ağırlığı ve diğer
  bütün EXE/APK dosyaları bütünlük kontrolünden geçmeden üretim raporu
  oluşturulmaz.

## Doğrulama düzeyi

- Gerçek dosya kopyalama, SHA-256 tahrifat tespiti, lisans atfı, eski
  modelin hatalı hazırlıkta korunması, Windows dizin değişimi, ilk
  kullanım model seçimi ve sahte modelin başarı raporu üretememesi gerçek
  Python testleriyle sınandı.
- Python genel regresyon **101 ayrı modül, 409/409 test**, 0 atlanan,
  0 hatalı, 0 zaman aşımı; Java gerçek JVM **104/104**, Android Java
  kaynakları test API stublarıyla **48 dosya** derlendi. `pyz --selfcheck`
  ve Xvfb sanal arayüz aç/kapat başarılı. Bunlar gerçek native EXE/APK,
  resmî model ağırlığı veya fiziksel PS5/ONVO kanıtı değildir.
- Kanıt logları: `docs/test-output-v22/summary.json`,
  `docs/JAVA_HOST_TESTS_V22.log`, `docs/ANDROID_STUB_COMPILE_V22.log`.
- Önceki host testleri onaylıdır ancak nöral makine testlerindeki sentetik
  `model.bin` dosyaları sadece **yapısal sınama** içindir. Bu geliştirme
  gerçek Türkçe nöral çıkarım yapmadı.

## Halen eksik kritik gerçek kabul koşulları

1. 470 MB resmî, sabitlenmiş SafeTensors modeli gerçek Windows ortamında
   indirilip CTranslate2 INT8'e dönüştürülmeli, **gerçek** Türkçe iki
   cümleli kurulum smoke testi geçmelidir. Bu Linux ortamında model
   ağırlığı yok ve Hugging Face DNS erişilemiyor.
2. Windows 11'de PyInstaller gerçek EXE oluşturmalı; EXE kendi içinde
   **paketlenmiş** MarianMT ile nöral selftest'i geçmelidir. Burada Windows
   PyInstaller/native EXE üretimi gerçekleştirilmedi.
3. Resmî Android SDK ile APK oluşturulmalı, APK imzası doğrulanmalı;
   fiziksel ONVO Android 9 HDMI üzerine 60 saniyelik test katmanını
   gerçekten gösterebilmelidir.
4. PS5 Remote Play açık Windows penceresinin gerçek piksel verisiyle OCR,
   minimum 30–60 dakika oyun/çok hızlı diyalog testi ve TV gösterim gecikmesi
   ayrı ayrı ölçülmelidir. Doğrudan PS5 protokol alıcısı henüz yok.

**Sonuç:** Kaynakta EXE'yi başka PC'ye taşıyınca eksik model yüzünden
çalışmama riski çözüldü. Bu **kaynak kod + host testi teslimidir**;
bitmiş Windows EXE, Android APK, PS5 oturumu veya ONVO kabulü değildir.

## Kaynak olgunluğu — önceki / güncel (yüzdeler yalnız tahmin)

| Modül | v0.21 | v0.22 |
| --- | ---: | ---: |
| Windows GUI, ilk kullanım ve paketleme | %88 | **%89** |
| Diyalog/sıralama | %98 | %98 |
| Windows–TV LAN | %98 | %98 |
| OCR/görüntü yakalama | %96 | %96 |
| Çevrimdışı nöral **altyapı** | %89 | **%91** |
| Android TV kaynakları | %78 | %78 |
| Doğrulanmış bağımsız PS5 oturumu | %0 | %0 |
| Gerçek nöral EN→TR çıkarım | %0 | %0 |
| Native EXE/APK gerçek derleme kabulü | %0 | %0 |

Bu yüzdeler toplanıp ürünün tamamlanma oranı olarak gösterilemez.
