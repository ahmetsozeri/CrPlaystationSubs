# CrPlaystationSubs ONVO v0.48.2 — tek fiziksel HDMI kabulü

## Gerekçe

İlk ONVO v0.47 denemesinde kullanıcı **HDMI yazısını görmediğini ve
düğmelere bastığında hiçbir tepki/uyarı alamadığını** bildirdi. Bu, HDMI
görüntü katmanının kesinlikle desteklenmediği kanıtı değildir; testin
çalıştığı da doğrulanamamıştı.

v0.48.1'de işlem durumları üst alana taşındı ve Android TV kumandası
`DPAD_CENTER` için özel başlangıç düğmesi eklendi. Gerçek API 28 emülatörü
üzerinde OK, foreground overlay, 60 saniyelik temizleme, PIN/HTTP LAN
ve Android HOME üstü altyazı pikselleri başarılı oldu (CI
[43975250728](https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43975250728)).

v0.48.2'de **katman izni ve HDMI testi düğmeleri de kaydırılan formun
üstüne, kumanda testinin hemen altına sabitlendi**. `nextFocusDownId`
ile açık D-pad odak sırası var. Kritik HDMI başlatma emülatör testinde
dokunmatik `adb input tap` yerine yalnız `DPAD_DOWN` + `DPAD_CENTER`
kullanılarak kabul edilir.

## Tek fiziksel deneme — sonuç sınıflandırması

1. v0.48.2 APK'yi ONVO Android 9'a kur. **Önceki APK ile imza uyuşmazlığı
   olursa**, önceki CrPlaystationSubs TV uygulamasını kaldırıp yeni APK'yi
   kurmak gerekebilir (GitHub Actions debug imzaları değişken olabilir).
2. Açılışta en üstteki **KUMANDA TESTİ — OK'e bas** seçiliyken kumandanın
   OK tuşuna bas. **`OK algılandı: 1`** yazısını gözlemle.
   Yazı çıkmıyorsa HDMI testine geçme; *kumanda/odak sorunu* olarak kaydet.
3. Kumandanın aşağı tuşuyla hemen altındaki **Altyazı katmanı iznini aç**
   düğmesine git. Ekranın üstünde `KATMAN İZNİ VERİLMEDİ` yazıyorsa bu
   düğmeyi çalıştırıp Android'in sunduğu izin arayüzünü kullan. ONVO izin
   ekranını sunmuyorsa **izin engeli** olarak raporla. Gizli ADB/özel
   menü/ücretli araç ile kullanıcıyı uğraştırma.
4. İzin `VERİLDİ` olduğunda bir aşağıdaki **HDMI katman testi (60 saniye)**
   düğmesini kumandanın OK tuşuyla başlat. Uygulama üstte açıkça
   `Android katmanı AÇILDI` bildiriyorsa Android WindowManager test
   penceresi oluşturuldu. Bu, fiziksel HDMI üstünde çizildiğini **kanıtlamaz**.
5. Test başlatılınca 60 saniyelik süre içinde TV'yi PS5'in HDMI girişine
   geçir. `HDMI KATMAN TESTİ` metnini görüp görmediğini kaydet.
   Testin otomatik kapanması beklenir.

## Sonuç kararı

| Gözlem | Anlamı |
|---|---|
| OK testine tepki yok | Odak/düğme tetikleme sorunu; HDMI hakkında karar yok |
| `KATMAN İZNİ VERİLMEDİ` ve ayar açılamıyor | TV'nin izin arayüzü engeli; HDMI hakkında karar yok |
| Android katmanı oluşturulamıyor | Android WindowManager/izin/servis hatası; günlük gerek |
| Android'de `AÇILDI`, HDMI'da yazı görünmüyor | Muhtemel vendor HDMI bileşim engeli; ek model/firmware testi olmadan kesinleştirme |
| HDMI üstünde test yazısı görünüyor | Haricî HDMI pikselleri için kullanıcı gözlemi; PS5 Remote Play eşzamanlılığı hâlâ ayrı |
| Emülatör testleri geçiyor | Yalnız Android API 28 normal uygulama katmanı; haricî HDMI sonucu **değil** |

TV'de deneme süresince Windows veya Remote Play bağlantısı şart değil;
bu, yerel donanım HDMI kabulünü izole eder. Gerçek başarıdan sonra PS5
HDMI + Windows Remote Play ve oyun gecikmesi ayrıca test edilir.

## Yayın sınırı

Bu sürüm geliştirme APK'sıdır. Google Play/üretim imzası değil.
ONVO gerçek HDMI kabulü tamamlanmadan `product_ready=true` kabul edilemez.
