# CrPlaystationSubs v0.24.0-dev — kaynağı doğrulanmış çalışma raporu

**Tarih:** 15 Kasım 2026. **Önceki tam kaynak:** `CrPlaystationSubs_0.23.0-dev_TAM_KAYNAK_20261115.zip`. **Mevcut durum: SOURCE ONLY.** Bu rapor gerçek nöral EN→TR, PS5 oturumu, Windows EXE, Android APK ya da ONVO HDMI üzerinde çalışıldığını iddia etmez.

## Bu turda giderilen somut ürün hatası

**Önceki çalışma kodu:** `windows/crps/model_bundle.py::resolve_model_dir`, Windows kullanıcısının mevcut model dizininde `model.bin` bulunduğu sürece bu klasörü **paketli modelden önce** seçiyordu. Örneğin kullanıcı önce standart `LOCALAPPDATA/CrPlaystationSubs/models/opus-mt-tc-big-en-tr-int8` modelini kurup daha sonra taşınabilir EXE'yi yüklerse EXE yanındaki `models/marian-ct2` modelini **hiç açmayabiliyordu**. `CTranslate2Translator` yalnız gerçekten seçilen paketli modeli manifestiyle doğruladığı için bu durum dağıtımın model bütünlük kabulünü çalışma zamanında atlama olasılığı oluşturuyordu.

**Yeni çalışma kodu:** Frozen EXE yanındaki model dizini varsa ve kullanıcının ayarlarında standart model kurulum klasörü kayıtlıysa paket modeli tercih edilir. Paket dizininin `model.bin` dosyası eksik olsa bile normal profile sessiz geri dönüş yapılmaz; `CTranslate2Translator` bunu başlatma hatası olarak bildirir. Bu kural kullanıcının özellikle seçtiği **başka klasördeki** özel modele uygulanmaz. Ayrıca `memory` modunda kalma tercihi değiştirilmez.

**Ek paket bütünlüğü:** `MODEL_SHA256.json` manifesti veya `MODEL_NOTICE.txt` lisans bildirimi sembolik link ise artık reddedilir; bu dosyalar doğrulama öncesinde gerçek dosya olmalıdır. Dosya SHA-256 karşılaştırması, kasıtlı olarak değiştirilmiş manifestin kriptografik imzası değildir; yanlışlıkla hasar ve yetkisiz değişim belirtilerini tespit etmeye yöneliktir.

### Önce/sonra test kanıtı

- İki yeni test, v0.23.0 kaynak kodunda **başarısız oldu**: standart yerel model hâlâ var olsa da taşınabilir EXE modelini seçme; paket modeli eksikse profil modeline sessizce düşmeme.
- Kod düzeltmesinden sonra yeni `test_frozen_model_resolution_v24.py` içindeki **5/5** test geçti.
- Önceki sürümün 18 model paketi / dağıtım kabul regresyonu da geçti. Diğer modüllerle bütünlük ayrıca 35 izole grupta sınandı.

## Doğrulamalar: Gerçek ile kontrollü test arasındaki fark

| Kontrol | Bu turdaki sonuç | Sınır |
|---|---|---|
| Python regresyonu | **427/427**, 105 modül, 35 batch, 0 skipped | Python üretim kodu; bazı cihaz/model katmanları test doubles |
| Java host testleri | **104/104** | Gerçek JVM; Android runtime değil |
| Android Java kaynak derleme | **48 kaynak** host Android API sınıflarıyla geçti | Resmî Android SDK/APK üretimi değil |
| Taşınabilir Python `.pyz` | Selfcheck sürüm 0.24.0-dev ve Xvfb GUI smoke geçti | Windows native EXE değil |
| Resmî MarianMT kaynak/SHA | Sabit Hugging Face revizyonunda `model.safetensors` ve yayımlanmış SHA doğrulandı | 470 MB ağırlık indirilemedi; çıkarım yapılamadı |
| Gerçek model EN→TR | **Yapılmadı** | Gerçek ağırlıklar / ctranslate2 kütüphanesi bu ortamda yok |
| Bağımsız PS5 video oturumu | **Yapılmadı** | Doğrudan PS5 protokol alıcısı yazılmış değil |
| Windows EXE / Android APK | **Üretilmedi** | Windows build toolchain, Android SDK bu ortamda yok |
| ONVO Android 9 HDMI overlay | **Yapılmadı** | Fiziksel TV kabulü gerekli |

Web'den doğrulanan resmî sabit model: `Helsinki-NLP/opus-mt-tc-big-en-tr`, revizyon `cba33a6f3befae9c71e6fd87528c0eb3c8a464e6`, `model.safetensors` LFS SHA-256 `1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1`. CTranslate2'nin resmî Transformers kılavuzu, MarianMT için `tokenizer.encode` → `convert_ids_to_tokens` → `translate_batch` → `convert_tokens_to_ids` yaklaşımını destekliyor. Kaynak URL'ler `windows/prepare_offline_model.py` ve önceki `docs/STATUS_20261115_PHASE23.md` raporunda korunmuştur.

## Modül bazında önceki / güncel tahmini **kaynak** olgunluğu

| Modül | v0.23 | v0.24 |
|---|---:|---:|
| Windows arayüzü / paketleme | %91 | %92 |
| Diyalog yönetimi | %98 | %98 |
| Windows–TV iletişimi | %98 | %98 |
| OCR / görüntü yakalama | %96 | %96 |
| Çevrimdışı çeviri altyapısı | %92 | %93 |
| Android TV kaynakları | %78 | %78 |
| Gerçek bağımsız PS5 oturumu | %0 | %0 |
| Gerçek nöral EN→TR cihaz kabulü | %0 | %0 |
| Gerçek EXE/APK derleme kabulü | %0 | %0 |

Bu oranlar çalışan uygulamanın tamamlanma yüzdeleri değildir; modül kaynaklarının öznel tahmini olgunluğudur.

## Ürün hazır denmesi için kalan gerçek kabul kapıları

1. Resmî 470 MB model ağırlığını gerçek Windows 11 bilgisayarda doğrulanmış SHA ile edin; CTranslate2 INT8 dönüştür ve **en az iki anlamı kontrol edilen Türkçe nöral çıktı** üret.
2. Gerçek Windows 11'de native EXE derle; `BINARY_SELFTEST.json`, paket modeliyle `NEURAL_BINARY_SELFTEST.json` ve `DELIVERY_BUNDLE.json` kontrollerini kaynak değil **EXE içinden** gerçekleştir.
3. Android SDK 35 ile gerçek `CrPlaystationSubs_TV_debug.apk` oluştur; imzasını, paket kimliğini ve ONVO Android 9 kurulumunu doğrula.
4. ONVO'nun HDMI kaynak üzerinde Android overlay görüntüleyebildiğini fiziksel 60 saniyelik testle doğrula.
5. Görünür Remote Play uygulamasından gerçek PS5 oyunu görüntüsü alınmasını, konuşmaların OCR/EN→TR/TV aktarımını ve toplam gecikmeleri ölç. Görünür pencere yakalama **bağımsız PS5 video alıcısı değildir**.

Bu kabul kapıları kapanmadan proje kullanıcıya hazır sayılmaz. Her şey kullanıcıya özel yerel/offline kullanım içindir; başka bir altyazı uygulamasının kod, görsel veya markası projeye alınmamıştır.
