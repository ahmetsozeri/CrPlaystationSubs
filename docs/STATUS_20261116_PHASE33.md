# CrPlaystationSubs v0.33.0-dev — 16 Kasım 2026

**Teslim tipi:** Tam kaynak ZIP. Ürün henüz bitmiş değildir. Gerçek Windows EXE, gerçek Android APK, MarianMT pretrained model ağırlıkları ve PS5/ONVO fiziksel kabulü bu çalışmada bulunmamaktadır.

## Bu turda yapılan üretim kodu işi

1. **Gerçek LAN servis keşfi (`windows/crps/tv_discovery.py`)**: Windows altyazı HTTP sunucusuna bağlanan, sınırlı ve kimlik bilgisi içermeyen UDP 8788 yanıtlayıcısı. Yayın sadece yerel IPv4 kaynağından gelen doğru biçimli, nonce'lu istekler için verilir. IP cevabın kendisinde değil UDP gönderen adresinde taşınır.
2. **Gerçek `LanServer` yaşam döngüsü:** 0.0.0.0 üzerinde normal Windows sunucusu başlatılınca UDP keşif işçisi başlar, Stop ile kapanır. Port dolu/yasaksa esas altyazı HTTP sunucusu çalışmayı sürdürür; elle IP girişi alternatifi korunur. GUI keşif durumu hakkında bilgi verir.
3. **Android 9 TV (`LanDiscovery.java` + `MainActivity.java`)**: Artık kullanıcı TV'de "Windows bilgisayarını otomatik bul" düğmesine basabilir. Uygulama aynı ağın IPv4 broadcast adreslerine nonce gönderir, gerçek yerel IP kaynaklı cevaplardan IP/port alanlarını otomatik doldurur. Var olan 6 haneli PIN ve token doğrulama akışı aynen korunur. İstek kullanıcının açık eylemiyle tetiklenir.
4. **Güvenlik duvarı:** `TV_LAN_SETUP.cmd` içindeki kullanıcı E/S seçimi, özel ağdaki uygulama EXE'sine özgü TCP altyazı ve UDP 8788 keşif kurallarını birlikte açar/kaldırır. Public/Internet izni eklenmez. Bu betik gerçek Windows üzerinde çalıştırılmamıştır.
5. **Gerçek ağ testi:** Python'un UDP soketiyle Java'nın datagram istemcisi aynı localhost ağ protokolünü gerçek veri paketiyle geçti. Bu, salt taklit HTTP/Java testi değildir; fakat gerçek Android OS veya ONVO değildir.

Açıklamalar: `docs/TV_AUTO_DISCOVERY_V33.md`.

## Doğrulamanın sınırı

- Python regresyonu: **525/525**, **123 test modülü**, **41 grup**, **0 atlama**. Kanıt: `docs/test-output/summary.json`, 41 grup günlük dosyası.
- Java JVM host testi: Yeni LAN keşfi dahil **113/113 kontrol başarılı**; `docs/JAVA_HOST_TESTS_V33.log`.
- Android Java host derleme: 49 kaynak dosya test Android API sınıflarıyla; gerçek Android SDK/Gradle/APK değil.
- Python `.pyz`: sürüm 0.33.0-dev, `--selfcheck` ve Xvfb sanal GUI başarıyla çalıştırıldı; Windows native EXE değil.
- **Gerçek MarianMT İngilizce→Türkçe model çıkarımı:** Yapılmadı. Ortamda pretrained ağırlıklar/ctranslate2 yok, dışa DNS erişimi kapalı.
- **Gerçek Windows EXE, Android TV APK:** Üretilmedi. Windows/Android SDK derleme ortamı bulunmuyor.
- **Gerçek PS5 oturumu / ONVO Android 9 HDMI katmanının görünmesi:** Fiziksel test yok. Bağımsız PS5 akış alıcısı uygulanmadı.

## Modül kaynak olgunluğu tahminleri (ürün tamamlanması değildir)

| Modül | v0.32 | v0.33 |
| --- | ---: | ---: |
| Windows arayüzü / paketleme | %97 | %97 |
| Diyalog yönetimi | %99 | %99 |
| Windows–TV LAN / keşif | %99 | %99 |
| OCR / görüntü yakalama | %99 | %99 |
| Çevrimdışı çeviri altyapısı | %95 | %95 |
| Android TV kaynakları / bağlantı ergonomisi | %78 | **%82** |
| Bağımsız gerçek PS5 video oturumu | %0 | %0 |
| Gerçek pretrained MarianMT EN→TR kabulü | %0 | %0 |
| Gerçek EXE/APK/native cihaz kabulü | %0 | %0 |

Buradaki yüzde değerlendirmeleri kaynak olgunluğu hakkında öznel tahmindir; çalışan ürünün yüzde tamamlanması değildir.

## Açık gerçek ürün kabul kapıları

- Gerçek MarianMT ağırlıklarıyla Windows'ta 2 cümle çeviri ve latency ölçümü.
- Gerçek Windows EXE ve Android APK imzalı native derlemesi; dosya paket kontrolü.
- ONVO Android TV 9 uygulama kurulumu, yerel ağ keşfi/PIN testi ve haricî HDMI kaynağı üzerinde Android overlay piksellerinin fiziksel gözlenmesi.
- PS5 video kaynağı/Remote Play görüntüsü ve Türkçe altyazının gerçek oyun oturumunda zamanında gelmesi; bağımsız PS5 istemcisi ile OEM HDMI compositor kısıtları ayrı kritik engellerdir.

## Test koşumlarının kayıtlı sınırlamaları

İlk tam regresyon **524/524** başarılıdır; daha sonra özel TCP portu
kuralı testi eklendiği için toplam **525** oldu. Sonraki iki koşumda
eski testlerde iki kararsızlık saptandı: `test_directshow_frame_freshness_v28`
ilk kare için gerçekte garanti edilmeyen 1 saniyelik Windows alt işlem
başlangıç süresini zorunlu tutuyordu; kaynak davranışını değiştirmeden
başlangıç toleransı 3 saniyeye çıkarıldı. `test_cold_ocr_cache_boundary_v29`
ise testin geçici SQLite klasörünü çeviri işçisi tamamen kapanmadan
silebiliyordu; test temizleme sırası düzeltilerek işçi kapanışı önce alındı.
Başarısızlık günlükleri silinmedi:
`docs/test-output/first-frame-spawn-delay-failure-v33.log`,
`docs/test-output/cleanup-race-failure-v33.log`.

Son tam koşum 525/525 Python testten başarıyla geçmiştir. Bu kaydın varlığı
gerçek PlayStation OCR/HDMI ve nöral model doğrulaması anlamına gelmez.
