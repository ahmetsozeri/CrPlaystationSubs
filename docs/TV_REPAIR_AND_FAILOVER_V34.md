# ONVO TV — yeni Windows eşleştirmesinde canlı bağlantının değiştirilmesi (v0.34)

**Gerçek kod:** `android-tv/app/src/main/java/com/crplaystationsubs/tv/NetworkListenerSupervisor.java`, `OverlayService.java` ve `ApiClient.java`.

## v0.33'teki hata

Bir TV, Windows bilgisayarı A'ya PIN ile eşleştirilmiş, altyazı katmanı ve uzun HTTP bekleyen dinleyici çalışıyor olsun. Kullanıcı TV'den Windows bilgisayarı B'yi keşfedip yeni PIN girerek eşleştirir ve tekrar **Katmanı Başlat** seçer. v0.33, çalışan Java dinleyici Thread'ini yalnızca `listener.isActive()` ile kontrol edip canlıysa yeniden oluşturmuyordu. Sonuç: yeni IP/token kaydedilse de B yerine A'dan altyazı gelmeye devam edebilirdi. A gecikmiş 401 cevabı verirse B'nin yeni token'ı da silinebilirdi.

## Yeni çalışma davranışı

1. Her normal başlatma, kaydedilmiş **host + port + token** birleşimiyle mevcut dinleyicinin kimliğini karşılaştırır. Aynı bağlantı hâlen aktifse ikinci dinleyici oluşturmaz; başka bir PC, port veya yeni PIN token'ı varsa yeni dinleyiciyi başlatıp eskiyi emekli eder.
2. Ağın eski uzun HTTP isteği Android Thread.interrupt() çağrısına hemen cevap vermeyebilir. Bu nedenle eski thread dönüşte `isCurrent(owner)` kontrolünü tekrar yapar. Eski PC'den gecikmiş SHOW/RESET/401, bağlantı durumu ve TV pikselleri artık yeni oturumu etkileyemez.
3. Her yeni bağlantı kendi `LatestCaptionUiBuffer` kuyruğunu alır. Eski UI Runnable, yalnız eski kuyruğunu tüketebilir ve yeni PC'den gelen **ilk konuşmayı** düşüremez. Kuyruktaki isteğe bağlı eski ACK telemetrisi de atılır. Hızlı yeniden eşleştirmede var olan altyazı katmanı ikinci kez açılmaz.
4. Normal HTTP eşleştirme, ACK ve geçmiş çağrılarında 5 saniye okuma timeout; altyazı uzun bekleme çağrısında 23 saniye timeout korunur. Bu süreler gerçek TV Wi-Fi ağında ölçülmedi.
5. JSON yanıtları, HTTP `Content-Length` olsa da olmasa da en fazla 524288 karakter olacak şekilde **okuma sırasında** sınırlandırılır. `readLine()` ile ilk başta sınırsız uzunlukta satır oluşturulması önlenir.

## Doğrulanan testler / sınırları

- Gerçek `NetworkListenerSupervisor` ile **13/13 JVM kontrolü**: eski iş parçacığı kesme sinyalini görmezden gelse bile yeni bağlantı eskisini emekli ediyor.
- **8/8 gerçek localhost HTTP/JVM kontrolü**: iki ayrı yerel HTTP sunucusuna istek atılıyor. A geç cevap verdiğinde B'den kabul edilmiş metin değişmiyor.
- `ConnectionQueueGenerationTest` **6/6 JVM kontrolü**: eski bir UI ekran görevi ile yeni bilgisayarın ilk konuşmasının ayrı kuyruklarda kalması. Üretim servisi, kuyruğu worker başlarken sabitleyerek bu geçişin yarış durumunu da önlüyor.
- `ApiClientLocalNetworkTest` gerçek HTTP sunucusunda boyutu belirlenmemiş, chunked büyük yanıtı sınayıp reddediyor; bununla birlikte **12/12 JVM kontrolü** geçiyor.
- `test_tv_repair_switch_v34.py` ve eski HDMI eşleştirme kaynak denetimleri, geliştirilen mekanizmanın üretim `OverlayService` koduna bağlandığını sınar. Host Android API sınıflarıyla kaynak derlemesi ayrı raporlanır.
- **Bu doğrulamalar gerçek ONVO Android 9, ağ kartı, HDMI compositor veya resmî Android SDK ile APK derlemesi DEĞİLDİR.**

## Kritik ürün engelleri (aynı)

Gerçek nöral MarianMT EN→TR modeli/çıkarımı, bağımsız PS5 video oturumu, gerçek Windows EXE, Android APK ve ONVO'nun dış HDMI üzerinde başka uygulamanın pencere katmanını gösterebildiği fiziksel test eksiktir. Bu eksikler kapanmadan ürün hazır değildir.
