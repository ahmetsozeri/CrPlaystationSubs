# CrPlaystationSubs v0.26.0-dev — teslim / dürüst tamamlanma durumu

**Tarih: 15 Kasım 2026. Taban: v0.25.0-dev, 631 dosya.**

**Kritik sonuç: Uygulamanın tamamlandığı iddia edilmemektedir.** Bu oturumda
Windows EXE, Android TV APK, gerçek MarianMT nöral EN→TR çıktısı, PS5
Remote Play görüntüsü ve ONVO HDMI üst katmanı fiziksel kabulü üretilemedi.

## Bu turda tamamlanan ve doğrulanan gerçek kod değişiklikleri

1. **Sürüm tutarlılığı — Windows derleme raporundaki gerçek hata:**
   `scripts/prepare_and_build_windows.ps1` ve `windows/crps/release_bundle.py`
   v0.24.0-dev sürümünü sabit yazıyordu. v0.25 kodundan derlenen paket bile
   eskimiş sürümle işaretleniyordu. Artık sürüm derlenen Python paketindeki
   `crps.__version__` değerinden alınır ve SHA-256 dağıtım manifesti doğrularken
   sürüm uyuşmazlığı reddedilir.
2. **Kullanıcı onaylı Tesseract hazırlığı:** Temiz Windows bilgisayarında
   İngilizce OCR motoru kurulu değilse tek-komutluk derleme kullanıcıya
   WinGet üzerinden `UB-Mannheim.TesseractOCR` yüklemesini **etkileşimli**
   olarak önerir. Paket/Windows anlaşmaları, yükseltme ve yükleme kararı
   kullanıcıda kalır. Kurulum sonrası gerçek `tesseract.exe` ve
   `eng.traineddata` bulunmadan devam etmez. Windows EXE derleyicisi
   standart program dizini, x86 dizini, kullanıcı program dizini ve PATH
   üzerinden doğru Tesseract kurulumunu arar.
3. **Taşınabilir modelin bütünlük doğrulaması:** Yalnız zorunlu model dosyaları
   değil, lisans/README gibi manifestte listelenen isteğe bağlı dosyalar
   da sembolik bağlantı/eksik dosya kontrolünden geçer. Böylece başka
   dizinlere yönlenen model dosyaları manifest doğrulamasından geçemez.
4. Python/Android geliştirici sürümleri `0.26.0-dev` olarak eşitlendi;
   Python `.pyz` kaynak başlatıcısı tekrar üretildi. `.pyz` Windows EXE değildir.

## Host test kanıtı

- **Python: 444/444 geçti**, 108 kaynak/test modülü, 36 sınırlı grup, 0 atlama, 0 başarısız grup.
- **Java: 104/104 JVM host kontrolü geçti.** Fiziksel Android işletim sistemi değil.
- **Android kaynak derleme: 48 Java dosyası test API sınıflarıyla derlendi.** Resmî Android SDK ile APK üretimi değil.
- Taşınabilir Python kaynak başlatıcısı `--selfcheck` ile çalıştı.
- WinGet ve PowerShell kurulum betiği yalnız kaynak düzeyinde denetlendi;
  gerçek Windows 11 üzerinde **çalıştırılmadı**.

## Asıl ürün kabulü (gerçekten eksik)

| Son ürün özelliği | Şimdiki kanıt | Durum |
| --- | --- | --- |
| Bağımsız native PS5 Remote Play alıcısı | Uygulanmadı; görünür harici Remote Play penceresi kaynak seçeneği var | **Eksik** |
| Gerçek PS5 görüntüsünden OCR | Sadece özgün/sentetik video ve pencere kodu sınandı | **Fiziksel test yok** |
| Gerçek MarianMT çevrimdışı Türkçe | Yerel ağırlık ve CT2 runtime yok | **Çıkarım yok** |
| Windows 11 EXE | Windows/PyInstaller ortamı bu oturumda yok | **Üretilmedi** |
| ONVO Android 9 APK | Android SDK yok | **Üretilmedi** |
| HDMI üzerindeki TV overlay | ONVO fiziksel cihaz erişimi yok | **Doğrulanmadı** |
| Hızlı konuşma p50/p95 uçtan uca | FFmpeg/Tesseract sentetik video testleri var | **Gerçek PS5 ölçümü yok** |

## Geliştirme olgunluğu (ürünün % tamamlanması DEĞİL)

| Modül | v0.25 | v0.26 |
| --- | ---: | ---: |
| Windows arayüzü / dağıtım kaynakları | %93 | %94 |
| Diyalog yönetimi | %98 | %98 |
| Windows–TV iletişimi | %98 | %98 |
| OCR / görüntü yakalama | %96 | %96 |
| Çevrimdışı çeviri altyapısı | %93 | %93 |
| Android TV kaynakları | %78 | %78 |
| Gerçek bağımsız PS5 alıcısı | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Yerel EXE / APK derleme kabulü | %0 | %0 |

## Önümüzdeki gerçek engel

Windows 11 bilgisayarında `BUILD_WINDOWS.cmd` gerçek model ağırlıklarını indirmeyi,
gerçek nöral smoke testini, PyInstaller EXE derlemesini ve Android SDK ile
Gradle APK derlemesini dener. Bu komutun bu ortamda başarıyla çalıştırıldığı
iddia **edilmemektedir**. Windows üzerinde internet, Python 3.11/3.12,
JDK 17/21, Android SDK lisans onayı ve uygun Tesseract dağıtım lisansları
gereklidir. Bunlardan biri yoksa derleme açık hata ile durmalıdır.

Derleme başarılı olsa dahi PS5 penceresinin gerçekte okunması ve HDMI üst
katmanının ONVO TV'de görünmesi ayrıca ölçülmelidir. Android'in HDMI girişini
çizerken üçüncü taraf Android katmanını engelleme ihtimali, kaynak testleriyle
ortadan kaldırılamaz.

En net durum kanıtı `docs/EXECUTION_ENVIRONMENT_V26.json` dosyasıdır.
Tek bir log veya mock sonucuyla %100 ürün kabulü ilan edilmeyecektir.
