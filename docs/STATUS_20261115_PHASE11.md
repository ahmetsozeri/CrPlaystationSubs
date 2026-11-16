# CrPlaystationSubs — v0.11.0-dev teknik teslim / 15.11.2026

**Durum:** SOURCE_ONLY / bağımsız proje. Windows native EXE, Android TV APK, PS5 oturumu ve gerçek nöral EN→TR çıkarımı **henüz teslim edilmedi**. Hiçbir sentetik test fiziksel ONVO kabulü olarak yorumlanmamalıdır.

## Bu turdaki temel bulgu: Model kurucusunun gerçek dosya hatası

Hedef resmi model: https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr/tree/main

Resmî dosya listesinde `pytorch_model.bin` (yaklaşık 470 MB), `source.spm`, `target.spm`, `vocab.json`, `tokenizer_config.json` vb. var; `model.safetensors` **yok**. Önceki installer sadece `model.safetensors` indirip, yayımlanan `.bin` dosyasını açıkça dışladığından ağ erişimi olsa dahi çalışmayacaktı.

Düzeltme (`windows/prepare_offline_model.py`):

1. Önce resmî `model.safetensors` varlığını kontrol et; varsa önce o güvenli dosyayı kullan.
2. Yayımlanmış orijinalde yoksa resmî `pytorch_model.bin` ağırlığını al.
3. `torch.load(..., map_location='cpu', weights_only=True)` ile **yalnız tensor state_dict** kabul et; genel Python pickle yürütme kipine (`weights_only=False`) asla geçme.
4. Tensor ağırlıklarını ayrı geçici klasörde SafeTensors biçimine yaz; kaynak depo ve resmî `.bin` dosyası değiştirilmez.
5. CTranslate2'ye yalnız SafeTensors ara kaynağı aktar; native `config.json` dosyasını HF `config.json` ile asla ezme.
6. Gerçek iki cümleli Türkçe nöral smoke testi geçmeden model etkinleştirme; ayar aktivasyonunda sorun olursa eski sağlam modeli geri yükle.

**Doğrulama:** PyTorch'un gerçek tensor serileştirme/yükleme koduyla 10 MB'den büyük sentetik checkpoint işlendi; SafeTensors içindeki tensorlar geri okunabildi. Zararlı genel pickle nesneli checkpoint `weights_only=True` tarafından reddedildi. Bu **resmî ağırlıklarla gerçek EN→TR çıkarım** değildir. Güvenlik riski azaltıldı ama modelin kaynağının güvenilirliği ve güncel lisansı ayrıca doğrulanmalı.

## Hızlı diyalog için canlı yol iyileştirmeleri

- `windows/crps/engine.py`: OCR çağrısı yalnız RAM'de kesinleşmiş hazır çevirilere anında bakıyor. Soğuk SQLite araması/disk kilidi OCR yakalama thread'ini bekletmek yerine en fazla iki çeviri worker'ından birine bırakılıyor.
- `windows/crps/memory.py`: 4096 girdilik sınırlı sıcak pozitif önbellek ve kesin oyun kimlikli çözümleme; manuel/global düzeltme yapıldığında ilgili oyun ısıtılmış sonuçları geçersiz oluyor. Küçük oyun paketleri için 128 satıra kadar yükleme sonrasında doğru öncelikle ısıtma yapılıyor; büyük paketler RAM'e topluca alınmıyor.
- `windows/crps/translation.py`: `PrioritizedTranslator.find_hot()` yalnız senkron disk erişimi gerektirmeyen hazır çeviriyi getiriyor. Soğuk model/oyun önbelleği işi worker tarafından işleniyor.
- `android-tv/.../LatestCaptionUiBuffer.java` + `OverlayService.java`: Android ana iş parçacığı meşgulken long-poll'den gelen olaylar sınırsız `Handler` kuyruğunda birikmiyor. Çizilmemiş olaylardan yalnız en günceli bekletiliyor; oturum/konuşma sırası ayrıca `CaptionOrderGuard` ile doğrulanıyor.

## Çalıştırılan testler ve sahte/gerçek ayrımı

| Alan | Sonuç | Ne ispatlıyor? |
| --- | --- | --- |
| Python regresyonu | **233/233**; 64 modül, 22 batch, 0 skipped | Kaynak kontratları, thread yarışları, gerçek SQLite/HTTP, sentetik görüntüyle FFmpeg+Tesseract, sentetik PyTorch/SafeTensors |
| Java host regresyonu | **55/55** kontrol | Gerçek JVM; LAN HTTP, sıra/oturum koruması ve tek bekleyen UI olayı. Android işletim sistemi değil |
| Portatif `.pyz` | selfcheck + Xvfb GUI smoke geçti | Gerçek Python kaynak başlatıcısı açıldı; native Windows EXE değil |
| Gerçek PS5 video bağlantısı | **Test yok** | Ağ keşfi ve açık Windows penceresi yakalama kodu PS5 oturumu sayılmaz |
| Gerçek MarianMT/Qwen nöral çıkarımı | **Test yok** | Gerçek model ağırlıkları indirilemedi/yok; hiçbir Türkçe model sonucu üretilmedi |
| Android APK / ONVO HDMI | **Test yok** | Android SDK ve fiziksel TV kabulü mevcut değil |

Loglar: `docs/test-output/summary.json`, `docs/test-output/batch-*.log`, `docs/JAVA_HOST_TESTS_V11.log`.

## Modül ilerlemeleri (kaynak olgunluğu tahmini, ürün kabulü değil)

| Modül | Önceki | Güncel |
| --- | ---: | ---: |
| Windows arayüzü | %79 | %79 |
| Diyalog/sıralama | %96 | %97 |
| Windows–TV LAN | %94 | %94 |
| OCR/görüntü yakalama | %88 | %90 |
| Çevrimdışı çeviri **altyapısı** | %73 | %78 |
| Android TV **kaynağı** | %64 | %68 |
| Gerçek bağımsız PS5 oturumu | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Native EXE / APK derleme kabulü | %0 | %0 |

## Kalan kapılar (tamamlanmadı)

1. Windows'ta resmî model ağırlığını indir ve **gerçek** `windows/diagnose.py --prove` çıkarımıyla iki/çoklu Türkçe diyalog doğrula; sonra modelin gecikmesini ölç.
2. Kaynak projenin Windows 11 EXE'sini gerçek Windows bilgisayarında derle ve yükle; Tesseract/model bağımlılıklarını kontrol et.
3. Resmî veya kullanıcıya ait açık PS Remote Play penceresinden gerçek oyun görüntüsünü OCR ile al; doğrudan PS5 bağlantı kodunu bu pencere yoluyla karıştırma.
4. Android SDK ile APK üret, ONVO Android 9'da kur, overlay iznini ve HDMI üstüne gerçekten çizildiğini doğrula.
5. 30–60 dk gerçek oyun oturumunda kaçırılan konuşmaları, p50/p95 toplam altyazı gecikmesini ve eski diyalog çakışmalarını say.

Bunlar olmadan "tamamlandı", "%100" veya kullanıcıya hazır APK iddiasında bulunulamaz.
