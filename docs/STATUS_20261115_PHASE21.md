# CrPlaystationSubs 0.21.0-dev — Geliştirme ve doğrulama raporu

**Tarih:** 15 Kasım 2026 · **Kaynak:** doğrulanan 0.20.0-dev ZIP'i üzerine geliştirme.

## Gerçekten uygulanan kod değişiklikleri

1. **Derleme güvenilirliği:** `scripts/build_release_windows.ps1` eski `BINARY_SELFTEST.json` ve `NEURAL_BINARY_SELFTEST.json` dosyalarını gerçek EXE koşumundan önce siliyor. Başsız testte gerçek `Start-Process -Wait` çıkışı, o EXE'nin yeni ürettiği JSON kanıtı ile birlikte aranıyor. Önceki başarılı derleme raporları yeni başarısız derlemeyi başarı saydırmıyor.
2. **EXE ve APK teslim bütünlüğü:** `windows/crps/release_bundle.py`, `windows/verify_release.py` EXE'nin yanındaki DLL, Tesseract veri dosyaları ve tüm paket dosyalarının SHA-256 değerini denetliyor. Android APK ZIP manifest/DEX varlığı, dosya yapısı ve gerçek Android SDK `apksigner verify` çıkışı doğrulanmadan imzalı paket raporu yazılmıyor. Değiştirilmiş/eksik/sonradan eklenmiş dosya reddediliyor. Ürün hazır bayrağı fiziksel PS5/ONVO testi olmadan **daima false**.
3. **Android yapı kimliği:** `scripts/prepare_and_build_windows.ps1` paket adı, `minSdk=26`, `targetSdk=32` değerlerini gerçek `aapt2 dump badging` çıktısından denetliyor. Hata varsa tam derleme başarı raporu oluşturmuyor.
4. **Nöral dayanıklılık:** `windows/crps/inference_backoff.py` yerel nöral işlem üç kez art arda hata verdiğinde kısa süre bekleyip kontrollü deneme yapabiliyor; hazır manuel/oyun paketi çevirileri durmuyor. Gerçek nöral ağırlık bulunmadığından bu davranış kontrollü hata kaynağıyla test edildi.
5. **CPU kullanım bütçesi:** `windows/crps/translation_resources.py` CTranslate2 işçi/ipliklerini CPU sayısına göre düzenleyip OCR'ye pay bırakıyor. Gerçek MarianMT GPU/CPU hız ölçümü yapılmadı.
6. **Windows canlı kurulum:** `windows/crps/gui.py` yeni MarianMT kurulumunu asenkron süreç olarak izliyor, çift kurulum başlatılmasını ve kurulum esnasında motor açılmasını engelliyor. Çıkış kodu başarılı ve model dosyası yerindeyse sadece ilgili model ayarları arayüze yansıtılıyor; diğer kaydedilmemiş ekran ayarları korunuyor.
7. **LAN güvenilirliği:** Kısa veya yanlış `Content-Length` içeren POST istekleri açık HTTP hatasıyla reddediliyor, eşleştirme/health servisi çalışmaya devam ediyor. Geliştirme testlerinde gerçek localhost HTTP kullanıldı.
8. **Regresyon koşucusu:** `scripts/run_python_verified.py` her Python test modülünü ayrı süreçte, süre sınırı ve ayrı logla çalıştırıyor. Atlanan, zaman aşımına uğrayan ve sıfır test koşan modül başarılı sayılmıyor. Birleştirilmiş `summary.json` kaydediliyor.

## Üzerinde test edilen kesin kanıtlar

| Test | Sonuç | Sınır |
|---|---|---|
| Python, **100 bağımsız modül** | **397/397**, sıfır atlama/hata/zaman aşımı | Gerçek SQLite/HTTP/Tesseract/FFmpeg kullanan senaryolar var; PS5 ve model bazıları sahte |
| Java host JVM kontrolü | **104/104** | Android cihaz runtime'ı değil |
| Android kaynakları (test API stublarıyla) | **48 Java dosyası derlendi** | Resmî Android SDK/APK derlemesi değil |
| Python taşınabilir `.pyz --selfcheck` | Geçti | Linux Python çalıştırıcısı; native Windows EXE değil |
| Gerçek MarianMT nöral çıkarımı | **Yapılamadı** | 470 MB ağırlıklar ve CTranslate2 runtime mevcut değil |
| Native Windows EXE / Android APK üretimi | **Yapılamadı** | Windows derleme ortamı ve Android SDK/Gradle yok |
| PS5 Remote Play görüntüsü / ONVO HDMI | **Fiziksel kabul yok** | Gerçek konsol ve TV oturumu bu ortamda yok |

Kanıtlar: `docs/test-output-v21/summary.json`, ilgili **100 ayrı modül logu**, `docs/JAVA_HOST_TESTS_V21.log`, `docs/ANDROID_STUB_COMPILE_V21.log`, ZIP SHA-256 manifesti.

## Kaynak olgunluğu tahmini (önceki → güncel)

| Modül | 0.20 | 0.21 |
|---|---:|---:|
| Windows arayüzü / kurulum / derleme | %87 | %88 |
| Diyalog sıralama ve öncelik | %98 | %98 |
| Windows–TV LAN kaynakları | %98 | %98 |
| OCR ve görüntü okuma kaynakları | %96 | %96 |
| Çevrimdışı nöral çeviri **altyapısı** | %87 | %89 |
| Android TV kaynakları | %78 | %78 |
| Bağımsız, doğrulanmış gerçek PS5 video oturumu | %0 | %0 |
| Gerçek EN→TR nöral çıkarım kabulü | %0 | %0 |
| Gerçek Windows EXE / ONVO APK derleme kabulü | %0 | %0 |

Bu yüzdeler **tamamlanmış ürün yüzdesi değildir**. Gerçek nöral sonuç ve HDMI katmanı olmadan bitmiş sayılmaz.

## Gerçek ürüne ulaşmak için kalan minimum kabul

1. Windows 11 üzerinde `BUILD_WINDOWS.cmd` çalıştır: sabitlenmiş model ağırlığını indir ve gerçek MarianMT EN→TR smoke testini tamamla (ilk kurulumda internet gerekli, daha sonra çevrimdışı).
2. Python kurulumunda değil **üretilen EXE'nin içinde** gerçek Tesseract ve MarianMT kabul raporlarının oluşmasını doğrula. Bunlar başarılı olmadan EXE'ye çalışır ürün deme.
3. Resmî Android SDK ile APK üret; `apksigner` ve `aapt2` kabulünü geç; ONVO Android 9 cihazına kur ve HDMI üzerinden 60 saniyelik test katmanını **gözle doğrula**.
4. Windows'un görünür gerçek PS Remote Play penceresinden video OCR, yerel ağ teslimi, ONVO HDMI üzerinde görüntü, 30–60 dk oyun ölçümü yap. Doğrudan native PS5 protokolü henüz yok; dış video penceresi kullanılıyor.

**Önemli:** Windows SDK ve model dosyaları olmayan bu Linux test ortamında gerçek model, native EXE, APK ve PS5/ONVO donanım kanıtı üretilemedi. Kaynak dosyalarına ait başarı **bitmiş ürün teslimi değildir**.
