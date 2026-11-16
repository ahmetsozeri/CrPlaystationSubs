# CrPlaystationSubs 0.47.0-dev — doğrulama durum çizelgesi

Kaynak tarafında yeni bir kapı kuruldu: gerçek Windows masaüstü HWND yakalama → Tesseract → paketli MarianMT → CaptionEngine ve yabancı pencere kapatılması testi. Yerel Linux host testleri **native Windows kanıtı değildir**. Gerçek sonucu `.github/workflows/native-release.yml` koşumunda `WINDOW_CAPTURE_BINARY_SELFTEST.json` belirler.

## Önceki doğrulanmış özellikler
- v0.46: Gerçek pretrained MarianMT CPU/EXE ve Android 9 debug APK derlendi, SHA-256 doğrulandı.
- v0.46: Android 9 emülatöründe ana ekran üzerinde yazı ve gerçek LAN altyazısı görüldü.
- Haricî ONVO HDMI ekranında veya PS5'in eşzamanlı HDMI/Remote Play sırasında çalışması **test edilmedi**.

## v0.47 yeni kabul şartı
- Yeni Windows EXE'de görünür Win32 pikselleri ve iki gerçek OCR cümlesi.
- İki kaynak cümle 1600ms üst sınırı içinde MarianMT ile Türkçe SHOW olaylarına çevrilmeli.
- Başka pencere OCR alanını örterse capture reddedilmeli.
- Native selftest çalışmadan v0.47 resmî birleşik dağıtım raporu oluşturulamaz.
- Fiziksel PS5/ONVO kabulü hâlâ sıfırdır.

**Kullanıcıdan istenecek ilk test:** ONVO'da 60 saniyelik HDMI katman provası; Windows veya PS5 Remote Play kurulumuna başlanmadan önce sonucu görmek gerekir. TV girişindeki yazı görünmüyorsa mevcut mimarinin çalışacağı vaat edilemez.
