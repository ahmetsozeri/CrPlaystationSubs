# ONVO TV → Windows otomatik bulma (v0.33.0-dev)

**Yeni gerçek özellik:** ONVO uygulamasına "Windows bilgisayarını otomatik bul" eklendi; PC altyazı API'sinin çalışma zamanı TCP portunu Windows IP adresini elle girmeden tespit eder. Ücretli bir servis, internet hesabı, QR kod veya telefon gerekmez. Aynı özel IPv4 ağ gerekir.

## Çalışma akışı

1. **Windows 11:** Gerçek EXE üretildikten ve çalıştırıldıktan sonra ana pencereden "Başlat" ile Windows–TV servisinin açılması gerekir. Uygulama açıkken TCP 8787 (veya ayarlanan port) ve UDP 8788 keşif dinleyicisi başlar.
2. **Windows Defender:** Gerekliyse dağıtımın yanındaki `TV_LAN_SETUP.cmd` ile **E** seçilerek kullanıcı onayı/UAC altında iki kısıtlı güvenlik duvarı kuralı açılabilir: altyazı API'si için yalnız EXE/TCP 8787 (ayar dosyasındaki farklı port varsa otomatik okunur) ve keşif için yalnız EXE/UDP 8788. İkisi de sadece `Private` + aynı yerel IPv4 alt ağ içindir. `S` ile iki kural geri alınır. Uygulama bu kuralları kendiliğinden değiştirmez.
3. **ONVO Android TV 9:** Uygulamadaki **"Windows bilgisayarını otomatik bul"** düğmesine basılır. Tekrar eden internet veya dış servis yok; ~2,2 saniye yerel UDP cevabı dinlenir. Bulunursa IP ve TCP port alanları otomatik doldurulur.
4. **Mevcut güvenlik:** Windows penceresindeki **altı haneli PIN**, TV üzerinde elle girilerek "Bilgisayarla eşleştir" çalıştırılır. UDP keşif asla eşleştirme, PIN doğrulaması veya LAN token işlemi yapmaz.
5. **Altyazı katmanı:** Android sistem katmanı izni sonrası HDMI testinin yapılması ve HDMI üzerinde gerçekten görülmesinin kullanıcı tarafından gözlenmesi gerekir. LAN keşfi başarılı olsa bile ONVO'nun haricî HDMI üzerine Android katmanı çizebildiği kanıtlanmış değildir.

## Protokol ve güvenlik

- TV, yerel IPv4 arabirimlerinin directed broadcast adreslerine ve son çare `255.255.255.255:8788` adresine `CRPS_FIND_V1 <16 adet küçük harf hex nonce>` gönderir. Gerçek `java.net.DatagramSocket` kullanılır.
- Windows yalnız geçerli RFC1918/yerel IPv4 kaynağına, aynı nonce ve `CRPS_HERE_V1 <nonce> <TCP port>` verir. Yanıt IP adresi içermez; TV bunu paketin **gerçek kaynak IP** adresinden alır.
- Java yanıtı gerçek yerel IPv4'ten gelmeli, port 1–65535 aralığında olmalı ve gönderilen tek kullanımlık nonce birebir eşleşmelidir. Şüpheli/Internet IP veya ilgisiz cevaplar reddedilir.
- Yanıtta oyun, ekran verisi, model veya PIN bulunmaz. Bu paket **kimlik doğrulaması değildir**; aynı ağdaki başka bir cihaz keşif cevabı taklit edebilir. Geçerli Windows PIN'i olmadan altyazı HTTP API'si kullanılmaz.
- Yayın trafiği yalnız yerel ağ için tasarlanmıştır; ağ üzerinden taşıma düz HTTP olup şifreli değildir. Halka açık/konuk Wi-Fi'da bu sistemi kullanmayın.

## Sorun giderme

- TV, Windows'u bulamıyorsa Windows uygulamasının "Başlat" ile çalıştığını, PC ve TV'nin aynı güvenilir ağda olduğunu, Windows ağ profilinin `Private` olduğunu ve UDP 8788 girişine izin verildiğini kontrol edin.
- Konuk Wi-Fi, AP/client isolation, çoklu VLAN veya bazı modemler UDP broadcast'i engelleyebilir. **Manuel IP/port + PIN** daima kullanılabilir.
- Aynı LAN'da birden fazla CrPlaystationSubs Windows PC'si varsa ilk gelen cevap seçilebilir; doğru PC için manuel IP girilebilir, PIN yine aynı PC ile eşleşmek zorundadır.
- Otomatik bulma başarısı, **gerçek ONVO cihazında**, haricî HDMI katmanı üzerinde veya gerçek PS5 akışında doğrulanmış bir sonuç değildir.

## Kaynak testleri

- `windows/tests/test_tv_discovery_v33.py`: gerçek Python UDP soketi, protokol reddi, sunucu aç/kapat ve yerel TCP API.
- `android-tv/tests/jvm/LanDiscoveryTest.java`: gerçek Java UDP datagramları, yanlış nonce reddi, farklı portlar.
- `windows/tests/test_tv_discovery_python_java_v33.py`: **gerçek Python Windows sunucusu → gerçek Java TV istemcisi** yerel UDP paketiyle birlikte çalışabilirlik (JDK host; Android cihaz değil).
- `docs/JAVA_HOST_TESTS_V33.log`, `docs/ANDROID_HOST_SOURCE_V33.log`, `docs/test-output/summary.json`: genel regresyon kayıtları.
