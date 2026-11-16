# CrPlaystationSubs — Gerçek Windows EXE ve Android APK için tek teslim yolu (v0.43)

## Amaç ve mimari

Önceki v0.42 kaynakları test altyapısını büyük ölçüde hazırlamıştı; **gerçek EXE/APK üretimi hiç başarılı doğrulanmamıştı**. Bu aşama gerçek Windows ve Android derleme araçlarını gerekli kılar. v0.43'te iki bağımsız gerçek derleme yolu bulunur:

1. **Windows 11 yerel:** Kaynak kökünde `BUILD_WINDOWS.cmd` çalıştırılır. Model kurulumu + doğrulama, Tesseract, PyInstaller, gerçek APK imzası, `DELIVERY_BUNDLE.json` SHA-256 ve son **tek native ZIP** aynı yürütmede üretilir. Eksik paketler ilk kurulumda indirilir; gerektiğinde kullanıcıdan kurulum/lisans onayı istenir. Modelin hazır olması için sahte çıktı kullanılmaz.
2. **İsteğe bağlı GitHub Actions Windows build:** `.github/workflows/native-release.yml`, `workflow_dispatch` ile kullanıcı başlatır. `android-apk`: Windows runner, JDK17, Android SDK 35, Gradle 8.7, Android 9 uyumlu imzalı **debug APK**. `windows-exe`: Windows runner Python 3.12, gerçek Tesseract + İngilizce model, sabit resmî MarianMT checkpoint, gerçek CT2 CPU neural smoke, PyInstaller EXE, OCR ve PIN'li LAN native smoke. `assemble`: İKİ iş gerçekten geçerse ayrı artifact'ları indirir; Android `apksigner` kontrolünü **yeniden** çalıştırır, EXE/OCR/model/LAN raporlarını, bütün dosya SHA-256'larını ve sürümünü yeniden denetler. Sonra tek ZIP ve `.sha256` üretilir.

CI'da oyun oynama bulutta yapılmaz. GitHub seçeneği yalnız ilk EXE/APK derlemesini kolaylaştırır. Kullanım esnasındaki tüm çeviri ve LAN işlemleri çevrimdışıdır. CI kullanımı zorunlu değildir; Windows'ta tek komut yoluyla da yapılabilir. **Bu iş akışı bu Linux geliştirme oturumunda çalıştırılmadı.** GitHub repo ve runner mevcut olmadığı için işin başarı sonucu yoktur.

## Native teslimin gerçek şartları

`package_verified_native.py` **kaynak arşivlemesi değildir**: `release/` klasöründeki gerçek EXE+APK'yi ve ağırlık/model/DLL/lisanslarını toplamaya yarar. Ürün gibi görünmesi için `.exe` veya `.apk` adında boş dosya koymak yetmez.

- `BINARY_SELFTEST.json`: Gerçek frozen Windows EXE ile Tesseract yüklemesi ve örnek görüntü OCR'ı geçti.
- `NEURAL_BINARY_SELFTEST.json`: Gerçek EXE, paketli resmî MarianMT checkpoint ile en az iki Türkçe çeviriyi üretti; kaynak hash ve lisans doğrulandı.
- `PIPELINE_BINARY_SELFTEST.json`: Aynı EXE'de gerçek OCR → CT2 → CaptionEngine → PIN eşleştirme → HTTP → ACK zinciri geçti. Üç cümlelik 1.600 ms denemeleri ayrıca raporlandı. CPU yavaşsa binary derlense bile `realtime_engine_candidate=false` olabilir.
- `CrPlaystationSubs_TV_debug.apk`: Gradle'ın oluşturduğu gerçek APK; apksigner ve kaynak sürüm/minSdk/package kontrolü geçti. Debug anahtarı cihaz veya CI derleme makinesine bağlıdır; farklı debug anahtarlarıyla sonraki APK'yi güncellemek için eski APK'yi kaldırmak gerekebilir.
- `DELIVERY_BUNDLE.json`: Bütün release dosyaları, model ağırlıkları, OCR binary, lisans ve test kanıtlarının SHA-256 manifesti.
- `CrPlaystationSubs_NATIVE_RELEASE.zip` / `CrPlaystationSubs_NATIVE_0.43.0-dev.zip`: Yukarıdaki tüm kontroller geçtikten sonra oluşturulabilir; ZIP CRC + her dosya SHA'sı tekrar kontrol edilir. `product_ready=false` kalır.

## GitHub iş akışında bağımsız hata ayrımı

Android build model internetinden bağımsız çalışır; model indirme sorunları APK üretimini engellemez. Model/EXE işi başarısızsa Android APK ayrı artifact olarak incelenebilir ama **birleşik tam dağıtım paketi yayımlanmaz**. Tam tersi de geçerli. Böylece sürekli model indirme/derleme başarısızlığının hangisi olduğu ölçülebilir. Modelin cache'den alınması hash doğrulamasını kaldırmaz.

Android SDK ve pretrained ağırlıklar ilk build için internet gerektirir. Gerekli izin/lisanslar ve model atfı korunur. İş akışı **başlatılmamışsa** `Actions` dosyasının varlığı gerçek APK veya EXE üretildiğinin kanıtı değildir. Host Linux ortamı bunları derleyemez.

## Fiziksel ürün kabulü — açık iki kırmızı kapı

1. ONVO OV50352 Android 9 firmware, `TYPE_APPLICATION_OVERLAY` penceresini **gerçek PS5 HDMI girişinin üzerinde** gösterebiliyor mu? Uygulama içinde `OverlayService` başarılı olması Android katmanını kanıtlar, HDMI portunun görüntü birleştiricisini değil. TV'de 60 saniyelik testin gerçek HDMI üzerinde gözle görülmesi gerekir.
2. Windows 11 üzerindeki görünür PS Remote Play penceresi altyazı OCR için gerçek PS5 karelerini alırken, HDMI üzerinden esas oyun oynama akışı bozulmadan sürüyor mu? PS5 oturum politikası fiziksel test şarttır.

Gerçek cihazlar olmadan bu iki kabulü yazılımla geçilmiş saymak yanıltıcıdır. İlk fiziksel test başarılıysa ayrı saha kaydı ve gerçek p50/p95 uçtan uca gecikme ölçümü gerekir. Cihazda HDMI üst katman mümkün değilse farklı bir donanım/mimari kullanıcı onayı olmadan uygulanmaz.

## Lisans ve kod sahipliği

CouchSubs'a ait kod/arayüz/varlık kullanılmadı. Ürün kaynak kodu MIT, Helsinki-NLP model CC BY 4.0. Tesseract OCR Apache-2.0; tam lisans metni kaynakta `docs/licenses/APACHE-2.0.txt` dosyasında bulunur, varsa kurulu Tesseract'ın kendi lisans dosyası önceliklidir. Tesseract DLL'lerinin varsa ayrı üçüncü taraf bildirimleri de dağıtıma alınmalıdır; yalnız Apache metni tüm ikili bağımlılıkların lisans yükümlülüğünün karşılandığı anlamına gelmez.
