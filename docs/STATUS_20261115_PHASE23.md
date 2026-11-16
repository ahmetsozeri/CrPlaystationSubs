# CrPlaystationSubs 0.23.0-dev — gerçek durum / 15 Kasım 2026

**Durum:** SOURCE ONLY. Gerçek Windows EXE ve Android APK, nöral Türkçe model çıkarımı, PS5 Remote Play görüntüsü ve fiziksel ONVO HDMI kabulü **tamamlanmamıştır**.

## Gerçek çalışma kodunda yapılan düzeltmeler

1. **Bağımsız Windows dağıtım kabulü:** `windows/crps/binary_selftest.py` içindeki `run_neural_selftest(require_bundled=True)` eski profil `memory` veya `ollama` tercihinde bile **yalnız** EXE yanındaki modelin `MODEL_SHA256.json` bütünlük denetimini yapar, ardından modeli **CPU** üzerinde gerçek çıkarıma sokar. Bu, RTX/CUDA ayarının dağıtım testini gereksiz bozmasını engeller. Günlük kullanıcı tercihi değiştirilmez. Testler sahte motorla kuralları sınar ama gerçek model/donanım kanıtı olarak sayılmaz.
2. **Normal çalışma zamanı model bütünlüğü:** `windows/crps/translation.py` artık paketlenmiş MarianMT modelini başlatırken dosya manifestiyle SHA-256 doğrular. Değişen tokenizer veya ağırlıkla sessiz başlatma yok. Dosyalar her cümlede değil model ilk açılırken okunur; başlangıç süresini artırabilir.
3. **Canlı OCR kalibrasyonu:** `windows/crps/gui.py` motor başladıktan sonra seçilen en yeni pencere kalibrasyonunu kullanır. Farklı başlıkta pencere seçildiğinde eski geometrik ölçek uygulanmaz. Testlerde gerçek kod yoluna sahte görüntü kaynağı verilmiştir; gerçek Remote Play penceresi yoktu.
4. **İsteğe bağlı güvenli Windows LAN izni:** `TV_LAN_SETUP.cmd`, `scripts/configure_tv_firewall_windows.ps1`. Kullanıcı E/S/K seçip UAC onaylarsa yalnız mevcut EXE'ye, TCP 8787'ye, aynı yerel IPv4 alt ağına ve `Private` ağ profiline izin ekler. `S` ile geri alınır. Kurulum betikleri kendiliğinden güvenlik duvarını değiştirmez. Güncel yapım betiği betikleri EXE dağıtım klasörüne kopyalar. PowerShell gerçek Windows'ta çalıştırılmadı.

## Kaynak kod doğrulaması

- Python regresyonları: **422/422**, **104 test modülü**, **35 sınırlandırılmış grup**, sıfır atlanan test. Kanıt: `docs/test-output/summary.json` ve `batch-01.log`–`batch-35.log`.
- Android JVM host kontrolleri: **104/104**, kanıt: `docs/JAVA_HOST_TESTS_V23.log`.
- Android uygulamasının **48 Java kaynağı** test Android API sınıflarıyla derlendi; gerçek Android SDK veya APK derlemesi değildir.
- Taşınabilir `.pyz --selfcheck`: sürüm **0.23.0-dev**; kaynak başlatıcısı Xvfb sanal ekranda açıldı ve kapandı. Bu Windows EXE değildir.
- Üç yeni test modülü: `test_release_model_validation_v23.py`, `test_private_lan_firewall_v23.py`, `test_active_calibration_v23.py`.
- Kaynak versiyonları, README, taşıma prompt'u ve derleme/bütünlük raporları 0.23.0-dev'e güncellendi.

## Modül bazında önceki / yeni kaynak olgunluğu tahmini

| Modül | 0.22 | 0.23 |
|---|---:|---:|
| Windows arayüzü / paketleme | %89 | %91 |
| Diyalog ve sıra yönetimi | %98 | %98 |
| Windows–TV iletişimi | %98 | %98 |
| OCR / pencere yakalama | %96 | %96 |
| Çevrimdışı çeviri altyapısı | %91 | %92 |
| Android TV kaynakları | %78 | %78 |
| Gerçek bağımsız PS5 video oturumu | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Gerçek EXE/APK üretim kabulü | %0 | %0 |

Bu sayılar kaynak olgunluğunun öznel tahminidir; gerçek ürün tamamlanma oranı değildir.

## Ürün teslimi için kalan kesin aşamalar

- Yerel olarak resmî, SHA-256 değeri doğrulanmış MarianMT SafeTensors ağırlıkları (~470 MB) edinilmesi, gerçek CTranslate2 INT8 dönüşümü ve somut Türkçe çıkarım. Bu ortamın Hugging Face erişimi DNS sorunu nedeniyle kapalıdır; yerelde model ve gerçek `ctranslate2` kütüphanesi yok.
- Windows 11'de gerçek EXE derlenip **kendi içindeki** ağırlıklarla `NEURAL_BINARY_SELFTEST.json` üretmesi; derleme sonrası OCR/FFmpeg/yerel LAN kontrolü.
- Android SDK ile gerçek APK derlenmesi ve Android 9 ONVO üzerinde katman izni, HDMI üst katman çizimi, eşleştirme / onay / gecikme testleri.
- PS5 görüntüsünün yakalanması. Mevcut uygulama görünür bir üçüncü taraf Remote Play penceresini OCR kaynağı olarak kullanabilir; **bağımsız PS5 istemcisi yoktur**. HDMI video yakalamanın TV üzerinde mümkün olduğu iddia edilmez.
- Gerçek oyun oturumunda toplam gecikme ve kaçırılan diyalogların ölçülmesi; 250 ms sentetik örnekler bu kabulün yerine geçmez.

Model güvenliğine ilişkin resmî kaynak: https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr/tree/cba33a6f3befae9c71e6fd87528c0eb3c8a464e6 . Yerel ağ kuralı özellikleri: https://learn.microsoft.com/en-us/powershell/module/netsecurity/new-netfirewallrule .
