# CrPlaystationSubs v0.17.0-dev — tamamlanmaya yönelik geliştirme raporu

**Tarih:** 15 Kasım 2026. **Temel:** `CrPlaystationSubs_0.16.0-dev_TAM_KAYNAK_20261115.zip`.

## En kritik sonuç

**Ürün tamamlanmış değildir.** Gerçek PS5 video oturumu, gerçek MarianMT/Qwen ağırlıklarıyla EN→TR çıkarım, Windows'ta native EXE üretimi, Android SDK ile APK üretimi ve ONVO HDMI üzerinde fiziksel kabul bu Linux çalışma ortamında doğrulanmadı. Bunların hiçbirine sahte başarı atanmamalıdır.

Bu turda önceden sürekli manuel kurulum gerektiren **Android SDK kurulum hazırlığı ve tam Windows build yolu** doğrudan uygulanabilir kaynak kod hâline getirildi. Projede değişiklikler mevcut Windows/Android testlerini bozmadı.

## Kod değişiklikleri

### 1. Resmî Android SDK hazırlama (Windows, Android Studio gerektirmeyen yol)

Yeni `scripts/prepare_android_sdk_windows.ps1`:

- Resmî Android komut satırı araçları Windows paketini `https://dl.google.com/android/repository/commandlinetools-win-15859902_latest.zip` adresinden indirir.
- 2026-11-15 tarihinde resmî Android geliştirici sitesinde gösterilen SHA-256 değerini **sabitlenmiş** olarak kontrol eder: `90ae805d20434428bffcb699c290860f19bb5f66a67e6b330067e3de801fb04a`.
- **SHA-256 doğru değilse hiçbir çalıştırılabilir dosya açılmaz/çıkartılmaz.** Eksik bozuk kurulumun üzerine sessizce yazılmaz.
- Komut satırı araçlarını uygun SDK klasörüne çıkarır. `platforms;android-35`, `build-tools;35.0.0`, `platform-tools` paketlerini yalnız resmi `sdkmanager` ile yükler.
- **Android SDK lisansını otomatik kabul etmez.** Gerekirse kullanıcıdan etkileşimli onay ister; reddedilirse hata ile çıkar.
- JDK 17 veya 21 `javac` denetimi yapar; mevcut tam SDK varsa tekrar indirmez; `-Offline` seçeneği eksik dosyada ağa çıkmayı reddeder.

Mevcut `scripts/build_tv_windows.ps1`, SDK dosyaları eksikse hazırlama betiğini otomatik çağırır. Gradle 8.7'yi doğrulayan önceki kurulum davranışı korunur. **Bu kod resmî Android SDK üzerinde gerçek Windows derlemesiyle test edilmedi.**

### 2. Tek komutla gerçek Windows build giriş noktası

Yeni `BUILD_WINDOWS.cmd` ve `scripts/prepare_and_build_windows.ps1`:

1. Python 3.11/3.12 64-bit model kurulum betiğini çalıştırır. Varsayılan durumda gerçek MarianMT iki cümleli smoke testini geçmeden devam etmez. Başta internet ve yasal model kaynağı gerekir.
2. Mevcut gerçek Windows PyInstaller build betiğiyle EXE derlemeyi dener; gerçek `.exe` dosyasının varlığını denetler.
3. Gerçek Android SDK ve Gradle ile APK derlemeyi dener; gerçek `.apk` dosyasının varlığını denetler.
4. Her iki dosya gerçekten üretilirse SHA-256 değerlerini `release/BUILD_REPORT.json` içine yazar. `product_ready:false` ve PS5/ONVO kabul bayrakları **false** kalır.

Bu bir **gerçek Windows build deneme betiğidir**, hazır EXE/APK dosyası değildir. Kullanıcının Windows 11, 64-bit Python 3.11/3.12, JDK 17/21, ilk kurulum interneti ve Android SDK lisans onayı hâlâ gerekir. **Gerçek Windows testini geçmedi.**

### 3. Görünür Remote Play pencere kimliği güvenliği

`windows/crps/capture.py` içindeki `WindowScreenSource` artık Win32 EnumWindows tarafından ilk dönen pencereyi rastgele seçmez:

- Tam başlık eşleşmesini genel kısmi eşleşmeye tercih eder.
- İki veya daha fazla aynı başlıklı ya da belirsiz kısmi eşleşme varsa hata gösterir.
- Boş/yanlış başlık ve Unicode başlıklar için kontrollü davranır.

Bu, yanlış Windows penceresini OCR'a okuma riskini azaltır. **Gerçek PS5 veya Windows'un korumalı görüntüsü bu kodla doğrulanmamıştır.**

## Gerçekten çalıştırılan host testleri

| Denetim | Sonuç | Sınırı |
|---|---|---|
| Python genel regresyon | **309 / 309**, 85 modül, 29 grup, **0 atlama** | Gerçek Python üretim kodu, SQLite/HTTP ve sentetik testler; PS5 değil |
| Java host kontrolü | **104 / 104** | JVM; Android OS/HDMI değil |
| Android kaynak Java derlemesi | **48 kaynak dosyası host stub ile geçti** | Android SDK/APK değil |
| Windows pencere seçim sözleşmesi | **7 yeni test geçti** | Linux üzerinde mantık/başlık verisi, gerçek Win32 görüntü testi değil |
| Windows build betikleri kaynak sözleşmesi | **5 yeni test geçti** | PowerShell'in gerçek Windows'ta çalıştırıldığının kanıtı değil |
| Python zipapp `--selfcheck` ve sanal GUI | **Geçti** | Python kaynak başlatıcısı; Windows EXE değil |
| MarianMT gerçek nöral EN→TR | **YAPILMADI** | Model ağırlığı erişimi yok |
| Gerçek Windows EXE / Android APK | **ÜRETİLMEDİ** | Toolchain/donanım eksik |
| Gerçek PS5 / ONVO HDMI fiziksel test | **YAPILMADI** | Fiziksel cihaz erişimi yok |

`docs/test-output/summary.json`, `docs/test-output/batch-01.log`…`batch-29.log`, `docs/JAVA_HOST_TESTS_V17.log` ve `docs/PACKAGE_INTEGRITY_V17.md` kanıt dosyalarıdır.

## Önceki ve güncel tahmini modül olgunluğu

Kaynak hazırlık yüzdeleri çalışan ürün yüzdesi **değildir**.

| Modül | v0.16 | v0.17 |
|---|---:|---:|
| Windows arayüzü | %84 | %84 |
| Diyalog / öncelik yönetimi | %98 | %98 |
| Windows–TV LAN | %98 | %98 |
| OCR ve görünür pencere kaynağı | %92 | %93 |
| Çevrimdışı EN→TR kaynak altyapısı | %81 | %81 |
| Android TV kaynakları | %78 | %78 |
| Gerçek bağımsız PS5 oturumu | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Gerçek EXE/APK üretim ve cihaz kabulü | %0 | %0 |

### Kalan gerçek kabul eşikleri

1. Gerçek Windows bilgisayarında iki/çoklu cümle üzerinde offline MarianMT kurulumu ve çalışır Türkçe inference.
2. Aynı Windows üzerinde gerçek PyInstaller EXE ve gerçek Gradle APK üretimi; hash raporlarının ve kullanıcı dizinlerinde ayarların doğrulanması.
3. PS5'in gerçekten açık Windows Remote Play penceresinde OCR kaynağı olarak okunması; siyah/kopya pencere durumlarının kullanıcıda sınanması. Bağımsız PS5 protokol alıcısı halen **yok**.
4. ONVO Android 9'da 60 saniyelik HDMI katman görünürlüğü testi ve kullanıcı gözlemi, ardından gerçek Windows–TV ağ iletimi ve gecikme testi.
5. 30–60 dakika gerçek oyun üzerinde kaçırılan konuşmalar, eski yazı ve p95 end-to-end gecikmenin ölçülmesi.

**Proje hiçbir üçüncü taraf altyazı uygulamasının kaynak kodunu, markasını veya oyun metinlerini kullanmaz.** Uygulama koduna ait MIT lisansı ve üçüncü taraf model/lisans uyumluluğu ikili dağıtımdan önce ayrıca gözden geçirilmelidir.
