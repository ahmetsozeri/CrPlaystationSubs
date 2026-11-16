# CrPlaystationSubs — ONVO Android TV üzerinde gerçek HDMI kabul adımları

Bu dosya kullanıcıdan tekrar tekrar USB kurup sökmesini istemek için değil,
**bir kez gerçek APK üretildiğinde** üç kritik riski tek oturumda ayrıştırmak
amacıyla hazırlanmıştır. Şu anda APK üretilmemiştir; burada cihaz testi yapıldığı
iddiası bulunmaz.

## A) HDMI üst katmanı gerçekten destekleniyor mu? (Windows/PS5 gerekmez)

1. Android TV'ye gerçek APK kurulduktan sonra CrPlaystationSubs TV uygulamasını aç.
2. Uygulamadan **Altyazı katmanı iznini aç** seçeneğini kullan. Android 9'un
   üretici arayüzünde ilgili ekran yoksa cihaz izni ayrıca doğrulanmalıdır;
   uygulama izinleri atlatmaz.
3. **HDMI katman testi (60 saniye)** düğmesine bas. Eşleştirme kodu veya
   bilgisayar bağlantısı gerektirmez. Ekranda açıkça TEST yazılı örnek
   altyazı ve saniye sayacı belirir. v0.36'da uygulama yalnız test isteği
   göndermeyi katmanın hazır olması saymaz: servis WindowManager overlay
   penceresini ekledikten sonra gerçekten görünür duruma getirip başlama
   zamanını kaydeder. Başlatma başarısızsa 'GÖRDÜM' cevabı kabul edilemez.
4. TV'yi PS5'in bağlı olduğu HDMI girişine geçir. PS5 oyun görüntüsünün
   üstünde TEST yazısı duruyor mu? 60 saniye dolunca katman otomatik kapanır.
5. HDMI girişinde gözlem yaptıktan sonra Android TV uygulamasına geri dön; testi başlattıktan sonraki **10 dakika içinde** **"HDMI'da TEST yazısını GÖRDÜM"** veya **"GÖRMEDİM"** düğmesine bas. Bu yalnızca *kullanıcının beyanı* olarak TV'ye kaydedilir; uygulama cihazın HDMI kompozitörünü otomatik doğrulamaz. Yanlışlıkla eski bir sonuç başarı sayılmaz (TV model değişiminde/90 gün sonra tekrar doğrulamak gerekir).
6. **Görünüyorsa:** yalnız Android overlay'in HDMI üzerinde çizilebildiği
   kanıtlanır; nöral çeviri veya LAN kalitesi kanıtlanmaz.
7. **Görünmüyorsa:** televizyonun HDMI görüntü yolu Android'in normal
   `TYPE_APPLICATION_OVERLAY` katmanını göstermiyor olabilir. Aynı koşullarda
   tekrar tekrar çeviri/PS5 kodunu düzenlemek bu cihaz engelini gidermez.
   Donanım/firmware üzerinde destek bulunmadan TV-only HDMI üstüne çizim
   vaadi verilmemelidir. Bu test sonucu modeli kesin sınıflandırmak için
   gerçek cihaz gözlemi gerektirir.

## B) Windows → TV ağı ve Türkçe karakterler gerçekten ulaşıyor mu?

1. Windows uygulamasında **Motoru başlat** (kaydedilmiş çeviri modunda da
   çalışır) ve TV için altı haneli eşleştirme kodunu oluştur.
2. Android TV uygulamasındaki Windows IP/port/PIN alanlarıyla eşleştir ve
   **Altyazı gösterimini başlat** seçeneğini kullan.
3. Windows'tan **TV'ye test altyazısı gönder (4,5 sn)** düğmesine bas.
   `CrPlaystationSubs • TV bağlantı testi — Türkçe: ğ ü ş ı ö ç` yazısının TV'de
   görüntülenip görüntülenmediğini kontrol et.
4. Windows yalnız aynı kaynak sıra kimliğindeki test altyazısının alım onayını
   başarı olarak raporlar. Onay, Android istemcisinin metni kabul ettiğini
   gösterir; **HDMI'da piksellerin gerçekten çizildiğini ispatlamaz**.
5. Bu test **OCR, gerçek PS5 akışı, MarianMT/Qwen veya kayıtlı oyun metni
   gerektirmez**. Test cümlesi çeviri veritabanına kaydedilmez.

## C) Gerçek oyun görüntüsü, nöral çeviri ve toplam gecikme

A ve B geçmeden C'ye başlanmamalıdır. Windows'ta gerçek açık Remote Play
penceresinin piksel okunabilirliği, gerçek OCR bölgesi, gerçek model EN→TR
çıkarımı ve 30–60 dakikalık oyunda kaçırılan/eski diyalog oranı ayrı ölçülmelidir.
Hazır test videosundaki 250 ms başarıları PS5 oyun kabulü sayılmaz.

## Teknik sınırlar

- Android kaynakları bu sürümde **sadece JVM host derlemesi** ve sentetik
  Android API sınıflarıyla sözdizimi kontrolünden geçmiştir. Resmî Android
  SDK/Gradle ile üretilmiş APK henüz yoktur.
- Android TV'de HDMI görüntü işleme OEM/üretici firmaya göre farklı olabilir.
  Android TV Input Framework, TV'nin harici HDMI yüzeyi ile Android
  uygulama katmanlarını genel bir üçüncü taraf API garantisiyle birleştirmez.
- Kaynaklar, gizli üretici API'si veya yetkisiz HDMI görüntü alımı kullanmaz.
- Proje kendi kaynaklarını taşır; başka bir altyazı uygulamasının kodu,
  arayüzü veya telifli oyun metinleri bulunmaz.

Resmî mimari kaynağı:
https://source.android.com/docs/devices/tv

## Tekrar tekrar USB ile APK taşıma yerine opsiyonel Windows ADB yüklemesi

Gerçek Android SDK ile `release/CrPlaystationSubs_TV_debug.apk` üretildikten sonra, **zaten yetki verilmiş** tek ADB cihazı için:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\deploy_tv_windows.ps1
```

Birden fazla yetkili cihaz görünüyorsa `-Serial <adb devices üzerinden görülen seri>` kullan. Betik APK'yı oluşturmaz, ADB'yi yüklemez, Android overlay iznini atlatmaz; ONVO'nun Android 9 arayüzünde ADB erişimi zaten destekleniyor ve kullanıcı tarafından yetkilendirilmiş olmalı. USB'siz kullanım için önceden açılmış ADB-over-network bağlantısı gerekir; her TV üreticisinde bu yetenek varsayılamaz. Yanlış hedefe gizlice kurulum yapılmaz.
