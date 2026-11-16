# CrPlaystationSubs v0.31.0-dev — 16 Kasım 2026 durum ve test raporu

**Önceki tam kaynak sürüm:** v0.30.0-dev, ZIP'te 673 dosya.
**Teslim tipi:** Tam kaynak kod + Python `.pyz` kaynak başlatıcısı.
**Ürün kabulü:** Native Windows EXE, Android APK, gerçek MarianMT EN→TR,
bağımsız PS5 bağlantısı ve fiziksel ONVO HDMI gösterimi **henüz kabul edilmedi**.

## Gerçek çalışma kodu geliştirmeleri

**Yanlış pencere OCR'ı:** Görünür Remote Play penceresi bazen başka bir
Windows uygulamasının altında kalır. Masaüstü `ImageGrab` kırpması öndeki
uygulamanın metnini oyun diyaloğu sanabilirdi. `WindowFromPoint` ve
`GetAncestor(GA_ROOT)` ile hedef pencere kimliği yakalama öncesi ve sonrasında
denetleniyor. Bölge örtülüyse görüntü OCR'a hiç girmez.

**Geçici Alt-Tab:** Yeni `CaptureOccluded` hatası `OcrMonitor` içinde özel
olarak ele alınıyor; eski görüntü nesli ve bekleyen kareler atılıyor,
altyazı temizleniyor, pencere görünür olunca **otomatik devam ediliyor**.
Diğer gerçek cihaz arızalarının sınırlı yeniden bağlantı mantığı korunuyor.

**Yanlış pencereden tanılama:** Önceki `Görüntü penceresini doğrula`
çalışırken uygulamanın kendi Tk penceresi oyun penceresinin üstünde
kalabiliyordu. Artık Tk geçici olarak ikon hâline getiriliyor, görüntü
çalışma thread'inde örnekleniyor, arayüz ana thread'den geri yükleniyor.
Kalibrasyon tam pencere merkezini ve alt kısmını screenshot öncesi ve
sonrasında kontrol ediyor. İkinci/sol monitördeki negatif koordinatlar
`all_screens=True` ile okunuyor.

## Host doğrulaması

- **Python 504/504**, **118 test modülü**, **40 sınırlı grup**, sıfır atlama,
  tamamlanan tüm gruplar başarılı. Kayıtlar `docs/test-output/summary.json`
  ve `docs/test-output/batch-01.log`–`batch-40.log`.
- **Android Java host 104/104**, gerçek Java sanal makinesi, ancak Android
  işletim sistemi değil: `docs/JAVA_HOST_TESTS_V31.log`.
- **48 Android Java kaynak dosyası test API sınıflarıyla derlendi**:
  `docs/ANDROID_HOST_SOURCE_V31.log`. Bu APK üretimi değildir.
- Sürüm `0.31.0-dev` olarak Windows/Android dosyalarında eşitlendi.
- Yeni ekran/pencere testleri taklit edilen Win32 API içeriyor; fiziksel
  Windows 11 üzerinde overlay/occlusion davranışı **doğrulanmadı**.

## Kaynak olgunluğu tahminleri (ürün bitiş oranı değil)

| Modül | v0.30 | v0.31 |
|---|---:|---:|
| Windows arayüzü / dağıtım | %95 | %96 |
| Diyalog / sıralama | %99 | %99 |
| Windows–TV LAN | %98 | %98 |
| OCR / görüntü yakalama | %99 | %99 |
| Çevrimdışı nöral altyapı | %94 | %94 |
| Android TV kaynakları | %78 | %78 |
| **Gerçek bağımsız PS5 oturumu** | %0 | %0 |
| **Gerçek MarianMT EN→TR çıkarım** | %0 | %0 |
| **Native Windows EXE / Android APK kabulü** | %0 | %0 |

**%99 OCR kaynak olgunluğu, gerçek oyun kaçırma oranının %1 olduğu veya
çalışan ürünün %99 tamamlandığı anlamına gelmez.**

## Açık olan gerçek ürün kapıları

1. Windows 11'de lisanslı ağırlıkları indirip doğrula; gerçek CTranslate2
   MarianMT EN→TR çıkarım ve gecikme testini gerçek modelle çalıştır.
2. Native EXE'yi Windows 11'de PyInstaller ile oluştur, **paket içindeki**
   gerçek modeli ve Tesseract'ı binary selftest ile kabul et.
3. Android SDK ile imzalı ONVO Android 9 APK'sı üret; uygulamayı TV'de
   kurup aç ve 60 saniyelik HDMI üst katmanını fiziksel gözle doğrula.
4. PS5 Remote Play akışıyla görünür pencere, OCR, Türkçe çeviri ve LAN/TV
   üzerinde hızlı gerçek diyalog testini yap. Görünür pencere kaynağı,
   **bağımsız PS5 video alıcısı değildir**.

Eksikler kapanmadan kurulumun ve HDMI Türkçe altyazısının hazır olduğu
iddia edilmemelidir. Ayrıntı: `docs/VISIBLE_WINDOW_CAPTURE_V31.md`.
