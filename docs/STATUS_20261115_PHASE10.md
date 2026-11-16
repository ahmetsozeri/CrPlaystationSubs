# CrPlaystationSubs — 10. aşama doğrulanmış durum ve teslim raporu

**Tarih:** 2026-11-15 · **Sürüm:** `0.10.0-dev` · **Durum:** SOURCE_ONLY (EXE / APK yok)

## Esas geliştirme ve nedenleri

1. **Gecikmiş geçmiş kaydının canlı altyazıyı tutmaması:** `windows/crps/engine.py` artık nöral altyazı sonucu hazır olunca önce `publish` eder, ardından geçmişe kaydeder. Bozuk disk/geçmiş işlemi işçi thread'ini öldürmez; durum mesajına geçirilir. Üretim GUI'sinde asenkron `BufferedHistory` korunur.
2. **Kısa OCR yakalama kesintilerine tolerans:** `windows/crps/capture.py` görünür ekran kaynaklarında 5 sınırlı deneme ve artan bekleme uygular. Bu esnada bekleyen eski kare kaldırılır. Bozuk DirectShow/FFmpeg kaynağı tek başına kendini yenileyemez; açık hata ile durur.
3. **Pencere yeniden boyutlandırılınca OCR alanı:** Kalibrasyon anındaki pencere en/boy değerleri oyun profiline yazılır; bölge bu referansa göre güncel pencereye ölçeklenir. Siyah şerit/en-boy oranı değişimini otomatik anlamaz; yeniden kalibrasyon gerekebilir. Eski profillerin sabit koordinatları geriye uyumlu korunur.
4. **Görüntü yolu şeffaflığını artırma:** Yeni `windows/crps/frame_readiness.py` ve GUI düğmesi, pencereden alınan tek karenin siyah/tekdüze olduğunu saptayabilir. Görüntü diske kaydedilmez, çevrimiçi iletilmez. Değişken piksel görüntüsü PS5 akışının veya OCR'ın doğru olduğunu kanıtlamaz.
5. **Profil FPS doğrulaması:** Arayüz 15/20 FPS seçerken oyun profili 12 üzerinde kaydetmiyordu. Sınır 20 FPS olarak hizalandı.

## Test ayrımı

| Denetim | Sonuç | Gerçeklik |
|---|---|---|
| Python genel regresyon | 225/225; 62 modül, 21 batch, 0 skip | Gerçek üretim Python kodları, bazı gerçek FFmpeg/Tesseract + SQLite/HTTP, bazı stub/mock modeller |
| Java host testi | 47/47 | Gerçek Java kaynaklarının Android bağımsız kısımları, gerçek Android runtime değil |
| Yeni beş gerçek-zamanlı hata senaryosu | 5/5 | Üretim engine/capture kodu, kontrollü sahte kaynaklar |
| Pencere OCR ROI ve profil kalibrasyonu | 6/6 | Gerçek geometri/JSON kodu, sentetik pencere boyutları |
| Görünür pencere kare doğrulama | 4/4 | Pillow/sentetik görüntü, gerçek Windows/PS5 görüntüsü değil |
| Windows GUI açılışı | Başarılı (Xvfb) | Tk pencere & yeni düğme, gerçek Windows değildir |
| Gerçek MarianMT / Qwen EN→TR çıkarımı | Yapılmadı | Resmî model ağırlıkları yok, ağ erişimi yok |
| Doğrudan PS5 oturumu / HDMI | Yapılmadı | PS5/ONVO cihaz erişimi yok |
| Windows EXE / Android TV APK derleme | Yapılmadı | Windows derleme ortamı/Android SDK yok |

Test logları: `docs/test-output/` ve `docs/JAVA_HOST_TESTS_V10.log`. Bu dosyalar gerçek Windows, PS5 veya Android kabulünün kanıtı değildir.

## Tahmini kaynak olgunluğu — önceki / güncel

| Modül | 0.9 | 0.10 |
|---|---:|---:|
| Windows arayüzü | %78 | %79 |
| Diyalog/sıralama | %96 | %96 |
| Windows–TV iletişimi | %94 | %94 |
| OCR ve görünür pencere yakalama | %86 | %88 |
| Çevrimdışı çeviri altyapısı | %73 | %73 |
| Android TV kaynakları | %64 | %64 |
| Gerçek bağımsız PS5 akışı | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Gerçek EXE/APK üretimi | %0 | %0 |

Oranlar kaynak hazırlığı için öznel tahmindir; birbiriyle toplanıp ürünün başarı yüzdesi ilan edilemez.

## Kesin teknik engeller

- **Windows'ta görüntü:** Zaten çalışan ve görünür bir Remote Play istemcisinin kareleri kullanılabilir; doğrudan PS5 video oturumu yazılmadı. Bazı korumalı/gizli video pencereleri siyah yakalanabilir. Bunları atlatmaya yönelik bir mekanizma yok.
- **Gerçek çevrimdışı nöral Türkçe:** MarianMT/Qwen ağırlıkları çalışma ortamında bulunmadı; Hugging Face ve indirme alanlarında DNS erişim başarısız. Mevcut modüller model olmadan çeviri uydurmaz. Yerel çeviri belleği ve kullanıcı verisi kullanılabilir.
- **Dağıtım:** EXE derlemesi Windows + PyInstaller, APK derlemesi Android SDK/Gradle gerektirir. Bu ortamda doğrulama yapılmadı. Üretilen `.pyz` sadece Python kaynak başlatıcısıdır.
- **ONVO testi:** Televizyonun HDMI üstü uygulama katmanını gösterebilmesi, izin alma ve uzun oyun oturumu test edilmedi.

**Sonuç:** Kaynak geliştirme ve testler ilerledi; çalışan PS5→nöral Türkçe→HDMI son ürün henüz tamamlanmadı. Başka bir uygulamanın kodu, markası veya oyun paketi projeye eklenmedi.
