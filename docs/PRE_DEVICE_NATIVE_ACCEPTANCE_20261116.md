# CrPlaystationSubs — Native ve cihazsız kabul kayıtları (16.11.2026)

**Kaynak sürüm:** v0.44.0-dev. Bu belge yalnız gerçekten tamamlanan
Windows/Android CI testlerini kaydeder. Fiziksel PS5/ONVO cihaz testlerinin
yerini **almaz**.

## Gerçek native binary teslimi

- Windows 2022'de resmî MarianMT EN→TR modeli CTranslate2 CPU INT8'e
  dönüştürüldü. Gerçek kaynak model çeviri testinde "Where are you going?"
  → "Nereye gidiyorsun?" çıktısı alındı.
- PyInstaller ile **gerçek Windows EXE** derlendi, exe içindeki MarianMT,
  Tesseract OCR ve gerçek yerel LAN/ACK pipeline öz testleri geçti.
- Android SDK / Gradle ile **gerçek Android APK** derlendi; imzası, paket
  kimliği, Android minSdk 26 / targetSdk 32 ve sürüm 0.44.0-dev doğrulandı.
- İki binary birleşik tesliminde SHA-256/ZIP denetimi tamamlandı.
  3.833 dosya, 392.556.994 bayt iç ZIP; SHA-256:
  `62ae52a815098ccaec254f863e4a8ba2309a8cdda435983164fcf5547904407c`.

Kaynak: https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43906683577

## Ek cihazsız testler

**Windows GUI:** Derlenmiş EXE, gerçek Windows 2022 ortamında masaüstü
penceresini açtı; beklenen başlık ve gerçek pencere tutamacı görüldü,
pencere normal kapanışla kapandı. Kullanıcı PS5 kurulumu gerektirmedi.

**Android 9 emülatörü:** Gerçek APK (Pixel 2 / Android API 28) kuruldu;
ana ekran açıldı, HDMI katman test düğmesi seçildi, overlay izni onaylandı;
foreground service başlatıldı. Android WindowManager gerçekten
`ty=APPLICATION_OVERLAY`, `Surface: shown=true`, `isVisible=true`
durumlarını raporladı. Bu katman **normal Android emülatör ekranında**
görünür, harici HDMI compositor kanıtı değildir.

İş kaydı: https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43914008199

**Gerçek CPU gecikme testi:** Paketli MarianMT modeli için üç kısa satır
üretim zaman aşımı (1600 ms) içinde teslim edildi:
`141 ms`, `203 ms`, `156 ms` (3/3).
Kullanıcının gerçek bilgisayarı ve PS5 görüntü zinciri için aynı performans
garanti edilmez.

İş kaydı: https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43915222964

**Gerçek Android ↔ Python LAN entegrasyonu:** Aynı Android 9 emülatöründe
gerçek `MainActivity` üzerinden özel IP, port ve altı haneli PIN girildi.
Üretim `LanServer` sınıfı gerçekten eşleştirme anahtarı verdi, Android
`OverlayService` foreground dinleyicisi çalıştı ve HTTP ile gönderilen
sentetik Türkçe test altyazısı için gerçek **ACK** alındı. Bu kontrol,
Android Java istemcisiyle Python LAN protokolünün birlikte işlediğini gösterir.
Bu adımda nöral çeviri yapılmadı; nöral modelin gerçek testi yukarıdadır.

İş kaydı: https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43914977235

## Fiziksel olmadan kesinleştirilemeyenler

1. PS5'in HDMI oynanışını sürdürürken Windows Remote Play görüntüsünü ve
   kontrol girişini eşzamanlı sağlayabilmesi.
2. ONVO Android 9 TV üreticisinin HDMI harici giriş görüntüsünü Android
   `TYPE_APPLICATION_OVERLAY` katmanıyla birleştirmesi.
3. Gerçek kullanıcı PC'si ve yerel ağda oyun altyazılarının okunabilirliği,
   gecikmesi, ses/metin zamanlaması ve uzun süreli dayanıklılığı.

Bu fiziksel testler yapılana kadar **ürün hazır/bitmiş kabul edilmez**.

## Güvenlik ve lisans

Gerçek model/EXE testi ve imzalı geliştirme APK'sı, cihaz kullanıcı izni
veya PS5 hesabı doğrulaması değildir. LAN iletişimi güvenilir özel ağda
PIN eşleştirmesi kullanır; internet için açılmamalıdır.
