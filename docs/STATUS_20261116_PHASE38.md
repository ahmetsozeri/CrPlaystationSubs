# CrPlaystationSubs v0.38.0-dev — 16 Kasım 2026

**Bu teslim gerçek Windows EXE, kurulabilir Android APK veya önceden eğitilmiş model ağırlıkları içermez. Kaynak ve host doğrulamasıdır; oyun/HDMI ürünü tamamlanmadı.**

## Bu turdaki gerçek geliştirme

1. `windows/prepare_offline_model.py`: sabit Hugging Face revizyonu, resmi
   SafeTensors ağırlık hash'i ve kullanıcı tarafından verilen `--source`
   arasındaki kimlik ayrımı düzeltildi. **SHA-256 gerçekten eşleşirse**
   `official_weights_sha256_verified` ve doğrulanmış kaynak sözleşmesi
   kaydediliyor. Yerel farklı modelin kullanıcının kendi cihazında yerel
   çalıştırılması engellenmedi; fakat böyle bir model artık yanlışlıkla
   Helsinki-NLP adına CC-BY-4.0 kaynaklı gibi işaretlenmiyor.
2. `windows/bundle_model_windows.py` ve `windows/crps/model_bundle.py`:
   gerçek Windows portable dağıtımı için açık, doğrulanmış resmi kaynak
   kimliği gerekiyor. Kesintiden `.previous` model kurtarılmış olsa bile
   resmi kaynak kanıtı yoksa tekrar indirmeden "hazır" sayılmıyor. v0.37'nin belirsiz resmi/yerel model sözleşmesi artık
   doğru lisanslı dağıtım kanıtı sayılmıyor. Geçerli eski modelin bir kez
   sabit upstream kaynaktan yeniden kurulması gerekebilir; kaynak önbelleği
   varsa ondan yararlanılır. Bu doğrulama tek başına real inference değildir.
3. `scripts/build_tv_windows.ps1`: hazır SDK bulunduğunda da JDK 17/21
   sürümü denetlenir. Gradle `assembleDebug` sonrasında imzalı Android APK
   gerçekten elde edildiği takdirde `apksigner` ve `aapt2` ile imza, paket
   kimliği, `minSdk=26`, `targetSdk=32`, `versionCode` ve `versionName`
   doğrulanmadan `release/` klasörüne aktarılmıyor. Bu ortamda gerçek SDK
   olmadığından betik kaynak kontrolü haricinde çalıştırılamadı.
4. Yeni Python regresyonları ve önceki model reuse test sözleşmesi güncellendi.
   Geçersiz kaynak, eski manifest, yanlış sürüm ve lisans karışıklığı için
   negatif kabul yolları denetlendi.

## Gerçek testlerin kapsamı

| Test | Sonuç | Kapsam |
|---|---|---|
| Tüm Python regresyonu | **555/555 başarılı, 132 modül, 44 batch, 0 skip** | Host fixture, gerçek pretrained neural inference değil |
| Java JVM host testleri | 166/166 geçti | TV Android runtime/HDMI değil |
| Android Java kaynak derleme | 52 Java dosyası başarılı | Android API test stub'ları; APK değil |
| OCR | Tesseract, sentetik İngilizce örnek, **166 ms** | Gerçek PS5 görüntüsü değil |
| Resmi model EN→TR çıkarımı | **Yapılmadı** | Hugging Face DNS başarısız; CTranslate2 eksik |
| Gerçek Windows EXE | **Üretilmedi** | Derleme ortamı Linux, Windows runtime yok |
| Gerçek Android APK | **Üretilmedi** | Android SDK/Gradle yok; Google DNS engeli |
| PS5 Windows/TV eş zamanlılığı | **Yapılmadı** | Fiziksel cihaz yok |
| ONVO HDMI overlay görünürlüğü | **Yapılmadı** | Fiziksel cihaz yok |

Gerçek en-tr model: `Helsinki-NLP/opus-mt-tc-big-en-tr`, sabit
`cba33a6f3befae9c71e6fd87528c0eb3c8a464e6`; model dosyası bu
projeye indirilmedi. Kaynak doğrulama:
https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr/tree/cba33a6f3befae9c71e6fd87528c0eb3c8a464e6

## Modül bazlı kaynak olgunluk tahminleri (ürün bitiş oranı değildir)

| Modül | v0.37 | v0.38 |
|---|---:|---:|
| Windows arayüz/paketleme kaynakları | %97 | %98 |
| Diyalog sıra/zamanlama | %99 | %99 |
| Windows–TV LAN | %99 | %99 |
| OCR/görüntü yakalama kaynakları | %99 | %99 |
| Resmi MarianMT entegrasyon kaynakları | %97 | %98 |
| Android TV uygulama kaynakları | %90 | %90 |
| Gerçek bağımsız PS5 alıcısı | %0 | %0 |
| Gerçek pretrained MarianMT çıkarımı | %0 | %0 |
| Gerçek native Windows EXE/Android APK kabulü | %0 | %0 |

**Genel ürün yüzdesi bilinmiyor.** Native ve fiziksel kabul kapıları açılmadı.
Gerçek oyunda gecikme (p50/p95), Remote Play/HDMI birlikte çalışma ve
Android 9 HDMI compositor üst katman görünürlüğü hâlâ fiziksel kabul bekliyor.
