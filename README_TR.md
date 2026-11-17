> **ONVO TV v0.48.4-dev — fiziksel test öncesi kumanda düzeltmesi (17 Kasım 2026):** Gerçek Android 9 kumanda testinde önceki sürümün IP alanında odak takılması saptandı; HDMI/izin kontrolleri üst bölüme sabitlendi. Ayrı "SON İŞLEM" alanı, izin düğmesi ardından HDMI düğmesine odak devri ve izin ayarından geri gelince odak yenilemesi eklendi. Emulator HDMI/uzaktan kumanda kabulü ile PIN/LAN form kabulü ayrı CI işleri olarak izleniyor; başarısız LAN kontrolü HDMI başarısı diye sunulmuyor. Fiziksel ONVO harici HDMI kanıtı hâlâ yok. Test sırası: önce OK algılandı, sonra izin durumu, sonra Android katmanı AÇILDI, en son gerçek HDMI yazısı. Kaynak: docs/ONVO_V0483_PERSISTENT_REMOTE_ACTION.md.

> **ONVO TV 0.48.2-dev — kumanda odak zinciri düzeltmesi (17 Kasım 2026):** İlk fiziksel ONVO denemesinde HDMI yazısı görünmedi ve düğmeler tepki vermedi. Gerçek Android 9 emülatöründe kumanda testini geçmesine rağmen eski uzun formda DPAD_DOWN'un IP alanında takıldığı **gösterildi**. v0.48.2, kumanda testini, katman iznini ve HDMI testini PIN/IP formunun **üstüne sabitliyor**, açık DOWN/UP odak sırasını kullanıyor. En güncel Android 9 kabulü dokunma yerine yalnız uzaktan kumanda DPAD_DOWN / DPAD_CENTER ile başlatmayı zorunlu tutuyor. **ONVO'nun harici HDMI görüntü katmanında başarı henüz kanıtlanmadı.** Tek fiziksel test için [ONVO v0.48.2 kabul kılavuzu](docs/ONVO_V0482_TEK_FIZIKSEL_KABUL.md).

> **17 Kasım 2026: ONVO v0.48.1 odak onarımı.** v0.48 Android 9 emülatöründe gerçek DPAD_CENTER kabulü başarısız oldu; v0.48.1 test düğmesini üste sabitleyerek pencere odağı ve güvenli OK/Enter işleme düzeltmesi içerir. Gerçek ONVO HDMI desteği hâlâ doğrulanmamıştır. Bkz. `docs/ONVO_V0481_REMOTE_FOCUS_FIX.md`.

> **v0.47.0-dev — Windows gerçek pencere yakalama kabulü eklendi.** Tam kaynak regresyonu 634/634 başarılı (145 modül); bu sonuç native Windows kabulü değildir. EXE artık görünür HWND piksellerini Tesseract ile okuma, paketli MarianMT çevirisi, 1600ms CaptionEngine ve yabancı pencere örtme (CaptureOccluded) testini geçmeden release alamaz. Detay: docs/WINDOWS_REAL_WINDOW_CAPTURE_ACCEPTANCE_V47.md. Fiziksel ONVO HDMI ve PS5 HDMI+Remote Play testi henüz yapılmadı. Kullanıcı tek test yaptığında HDMI testinde yazıyı GÖRDÜM/GÖRMEDİM bildirecek.\n\n
> **16 Kasım 2026 Android 9 gerçek piksel kabulü:** GitHub Actions
> [43956782456](https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43956782456)
> başarılı. APK'nın HDMI deneme katmanı Android HOME üstünde gerçekten
> görüntülendi, gerçek LAN/PIN/ACK üzerinden gelen Türkçe altyazı yine HOME
> üstünde görüntülendi (iki gerçek screenshot OCR 3/3). **Bu ONVO'nun fiziksel
> HDMI girişini veya PS5 eşzamanlılığını ispatlamaz.**
> Ayrıntı: `docs/ANDROID_EMULATOR_VISIBLE_OVERLAY_PROOF.md`.

> **TESLİM DOSYASI BÜTÜNLÜĞÜ (16.11.2026):** Sohbetten indirilen eski ~288 MB v0.46 native ZIP eksik indi; **kullanmayın**. Tam paket **392557435 bayt**, SHA-256 `bb330b03a865581cd28a9dc6973c4cf0cbad65cd5813f251a10bbbf6f41c1288`. [GitHub doğrulanmış tam binary artifact](https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43945725935/artifacts/14263569414) kullanılmalı. [8 parçalı doğrulanmış aktarım](https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43951341326) da hazır. Fiziksel ONVO HDMI/PS5 kabulü yapılmadı. Ayrıntı: [docs/NATIVE_DELIVERY_TRANSPORT_SHA256_V47.md](docs/NATIVE_DELIVERY_TRANSPORT_SHA256_V47.md).

## v0.46.0-dev — İlk gerçek frozen Windows video + MarianMT kabulü

Windows CI üzerinde paketli gerçek EXE'ye 9 saniyelik özgün MP4 verildi:
71 FFmpeg karesi, 3 gerçek Tesseract OCR satırı, 3/3 yerel MarianMT
çevirisi, p95 468 ms, üretim son tarihi 1600 ms.
Kanıt: GitHub Actions 43944949539; testte PS5 ya da ONVO HDMI kullanılmadı.
0.46 kaynaklarında model replay'den önce ısınıyor; yeni native EXE ayrıca
yeniden derlenip doğrulanacak. Detay: docs/PRE_DEVICE_ACCEPTANCE_PHASE46.md.
---

## Güncel kaynak v0.45.0-dev — gerçek cihazsız kabul testleri

Video prova yolu üretimdeki CaptionEngine ile **aynı 1600 ms** zaman sınırını
kullanır. Android 9 emülatör kabulü, özel servisin dışarıdan başlatılmasını
reddeder, katmanı uygulamanın kendi düğmesiyle başlatır ve 60 saniye sonunda
otomatik kaldırılmasını sınar. GitHub kabul iş akışı başarılı native EXE/APK
derlemesinin **aynı commit'e** ait dosyalarını kullanır. Android SDK 35'in
minSdkVersion biçimi artık Windows derleyicilerde desteklenir.

**Henüz fiziksel kanıt yok:** ONVO Android 9'un harici HDMI görüntüsü üzerine
overlay çizmesi ve PS5 HDMI oyunu ile Windows Remote Play'in eşzamanlılığı.
Bkz. [v0.45 kabul notları](docs/PRE_DEVICE_ACCEPTANCE_PHASE45.md).

---

## Güncel gerçek kabul — 16 Kasım 2026

v0.44.0-dev kaynaklarından **gerçek Windows EXE + Android APK** artık GitHub
Actions üzerinde derlendi. Birleşik native ZIP CRC/SHA-256 denetimini geçti;
Windows EXE gerçek MarianMT, Tesseract, PIN'li LAN ve arayüz başlatma
testlerini geçti. Android 9 emülatöründe gerçek APK açıldı ve
`TYPE_APPLICATION_OVERLAY` penceresi çizildi. MarianMT üç cümleyi
üretimdeki 1600 ms zaman sınırına 141/203/156 ms ile yetiştirdi.

**Bunlar ONVO HDMI ve PS5 oynanış kabulü değildir.** Aşağıdaki eski geliştirme
notları tarihî kaynak durumudur. Güncel teknik kanıt:
[Gerçek native/cihazsız kabul raporu](docs/PRE_DEVICE_NATIVE_ACCEPTANCE_20261116.md).

---

## v0.44.0-dev — Native APK kimliği, sınırlandırılmış EXE kabulü

Windows/native teslim zincirine SDK `aapt2` ile ikinci kez APK paket/sürüm/Android 9
kimliği doğrulama eklendi. EXE öz testlerine zaman aşımı ve süreç ağacı temizliği
kondu; gerçek zamanlı raporu eksik olan dağıtımlar artık reddediliyor. Frozen
MarianTokenizer'ın paketlenmeyen PyTorch/TF/Flax bağımlılıklarını açması engellendi.
**Bu sürüm de yalnız kaynak teslimidir; gerçek EXE/APK, pretrained MarianMT
çıkarımı ve ONVO HDMI kabulü yoktur.** Güncel ayrıntı:
`docs/STATUS_20261116_PHASE44.md`, `docs/NATIVE_ACCEPTANCE_V44.md`.

---

## 0.43.0-dev: Gerçek binary derleme / tek teslim otomasyonu

Artık kaynakta iki **gerçek** derleme yolu var. Windows 11 üzerinde `BUILD_WINDOWS.cmd`
resmî MarianMT'yi indirip SHA-256 ile doğrular, CT2'ye dönüştürür, iki gerçek
Türkçe çeviri testi ve gerçek PyInstaller EXE + Android SDK debug APK üretimini
dener. Hem EXE'nin model/OCR/LAN kabulü hem APK imzası başarıyla geçerse
`CrPlaystationSubs_NATIVE_0.43.0-dev.zip` adlı **tek binary ZIP** üretir.
Daha önce EXE/APK oluşturulmamışsa yalnız kaynak ZIP indirmek oyunu çevirmeye
başlamaz.

Windows derleme ortamı yoksa `.github/workflows/native-release.yml` isteğe bağlı
Windows tabanlı GitHub Actions yoludur. Buradaki `android-apk` ve `windows-exe`
işleri bağımsızdır; her ikisi de gerçek başarı göstermeden `assemble` işi
tek native teslimi üretmez. GitHub hesabı/repo yalnız bu alternatif **derleme**
yolu içindir, oyun oynama/çeviri sırasında herhangi bir bulut hizmeti veya
abonelik gerekmez. İş akışı bu teslimde çalıştırılmamıştır; gerçek binary veya
başarılı canlı CI iddiası yoktur. Ayrıntı: `docs/NATIVE_BUILD_AUTOMATION_V43.md`.

**Asıl mimari risk:** ONVO Android 9 HDMI portu üzerindeki görüntüye uygulama
overlay'inin çizilip çizilmediği ve PS5'in HDMI oyunuyla Remote Play'in eş
zamanlı davranışı yalnız gerçek cihazda belirlenebilir. Derleme başarısı bunu
doğrulamaz.

---

> **Son kaynak sürüm: v0.42.0-dev.** ONVO TV uygulamasına servis isteği ile gerçek Android pencere oluşturmayı, Windows LAN yanıtını ve Android altyazı güncellemesini ayrı gösteren tanılama eklendi. Yeni Windows bilgisayarına geçildiğinde eski bilgisayarın son diyalogları gecikmiş HTTP yanıtıyla gösterilemez. **Bu, HDMI üzerinde görünürlük kanıtı değildir.** Gerçek MarianMT pretrained çıkarımı, Windows EXE, Android APK, PS5/ONVO cihaz kabulü hâlâ açık. Bkz. `docs/STATUS_20261116_PHASE42.md`.

> **Son kaynak sürüm: v0.41.0-dev.** Motorun ilk yerel çıkarımı Windows GUI'nin arka plan model yüklemesinde yapılır. Native EXE kabul raporu ayrıca üç cümlenin uygulamanın 1600ms son tarihine yetişip yetişmediğini ölçer; ilk 16s işlevsel smoke başarılı olsa da gerçek zamanlı yeterlilik otomatik kabul edilmez. Bu özellikler Linux üzerinde host fixture ile test edildi; gerçek pretrained MarianMT, Windows EXE, Android APK, PS5 ve ONVO HDMI testleri hâlâ tamamlanmadı. Bkz. `docs/STATUS_20261116_PHASE41.md`.

> **Güncel kaynak: v0.40.0-dev (16 Kasım 2026).** Windows Python/JDK ilk kurulum yolu, Remote Play OCR kısmi örtüşme koruması ve yeni HDMI testinde önceki gözlemin geçersiz kılınması geliştirildi. Kaynak/test raporu: `docs/STATUS_20261116_PHASE40.md`. Gerçek pretrained MarianMT EN→TR, Windows EXE, Android APK ve fiziksel ONVO HDMI kabulü **henüz başarıyla tamamlanmadı**. Önceki durum kayıtları tarihsel arşivdir.

> **Güncel kaynak sürümü: v0.39.0-dev (16 Kasım 2026).** Native EXE için OCR→MarianMT→CaptionEngine→LAN zincirine zorunlu kabul adımı eklendi; Windows model/build Python ortamı tekrar kullanılıyor ve eski doğrulanmamış model manifesti reddediliyor. Gerçek model, EXE, APK ve PS5/ONVO HDMI fiziksel kabulü henüz yok. `docs/STATUS_20261116_PHASE39.md` güncel durumdur.
>
> Resmî ağırlık SHA-256 doğrulaması artık **portable EXE dağıtımı için zorunlu**. Önceki v0.37 kaynağından kurulmuş fakat kaynağı belirsiz CT2 klasörü, `BUILD_WINDOWS.cmd` tarafından yeniden doğrulanıp dönüştürülmelidir; bu lisans/provenance güvenliği içindir.

> **Son geliştirme kaynağı: v0.37.0-dev.** 16 Kasım 2026 itibarıyla
> Windows EXE, Android APK ve gerçek MarianMT/ONVO HDMI kabulü henüz yoktur.
> Kesilen resmî model indirmesi/dönüşümü için SHA-256 denetimli kalıcı kaynak
> önbelleği, HDMI testinden sonra aktif altyazı dinleyicisinin korunması ve
> bilgisayar değişimi oturum sıralaması düzeltmeleri dahil edilmiştir.
> Gerçek test/kapsam için `docs/STATUS_20261116_PHASE37.md` belgesine bakın.

> **Son kaynak: v0.36.0-dev (16 Kasım 2026).** Güncel kabul ve engel raporu:
> `docs/STATUS_20261116_PHASE36.md`. Gerçek Windows EXE/Android APK,
> pretrained MarianMT ve PS5/ONVO HDMI donanım kabulü henüz yoktur.

# CrPlaystationSubs

**Özgün Windows + Android TV, PS5 oyunları için çevrimdışı Türkçe altyazı projesi**

> **Durum: v0.35.0-dev / kaynak ve testler. Kullanılabilir Windows EXE veya Android APK henüz üretilmedi.**
> Gerçek PS5 Remote Play bağlantısı ve gerçek nöral EN→TR model çıkarımı henüz tamamlanmadı. Bu paket tamamlanmış ürün değildir.

## En güncel çalışma — v0.35.0-dev (16 Kasım 2026)

ONVO kurulum ekranında **birden fazla eşzamanlı PIN eşleştirmesi** ve **eski
Windows keşif cevabının manuel IP'yi değiştirmesi** önlendi. Her istek ayrı bir
kuşak numarasıyla kaydedilir, manuel IP/port/PIN düzenlemesi bekleyen eski
sonuçları geçersizleştirir. Gecikmiş eski başarılı HTTP PIN cevabı yeni
Windows erişim anahtarını ezemez. Başarılı eşleştirmede 6 haneli PIN alanı
silinir. Altyazı servisi zaten çalışıyorsa yeni bilgisayara otomatik geçilir;
yeniden elle Başlat'a basmak gerekmez.

İki ayrı localhost HTTP sunucusu üzerinden yeni PIN yanıtının, önceki
bilgisayarın bilerek geciktirilen yanıtından önce geldiği gerçek Java ağ
testi eklendi. **Bu Android SDK veya fiziksel ONVO/HDMI testi değildir.**
Gerçek Windows EXE, Android APK, MarianMT çıkarımı ve PS5 görüntüsü henüz
yoktur. Teknik rapor: `docs/STATUS_20261116_PHASE35.md`.

## Önceki çalışma — v0.34.0-dev (16 Kasım 2026)

**ONVO'da başka Windows bilgisayarına yeniden PIN eşleştirmede** önceki
bilgisayarın dinleyicisinin canlı kalıp eski altyazıları göstermesi düzeltildi.
Android servis artık host/port/token değişince dinleyiciyi yeniden oluşturur;
gecikmiş eski HTTP cevabı ve yetki hataları yeni cihaz bağlantısını etkilemez.
Eski ACK kuyruğu temizlenir. Her yeni bağlantıda ayrı UI kuyruğu oluşturulduğu
  için eski UI görevi yeni PC'nin ilk konuşmasını tüketemez. Hızlı yeniden başlatmada ikinci altyazı penceresi
oluşturulmaz. Android HTTP istemcisi eşleştirme/ACK/geçmişte 5 saniye,
altyazı uzun isteğinde 23 saniye okuma süresi kullanır; büyük JSON cevapları
okunurken sınırlandırır.

**Doğrulama:** 529/529 Python (124 modül / 42 grup, sıfır skip),
141/141 Java host JVM testi. Gerçek iki ayrı localhost HTTP sunucusu ve
Android Java API istemcisiyle eski yanıtın reddedildiği doğrulandı.
49 Android Java kaynağı test API sınıflarıyla derlendi.
**Native EXE, APK, gerçek MarianMT, PS5 görüntüsü, ONVO HDMI kabulü yoktur.**
Teknik ayrıntılar: `docs/STATUS_20261116_PHASE34.md`.

## Önceki çalışma — v0.33.0-dev (16 Kasım 2026)

**ONVO TV'de Windows IP adresini elle girme zorunluluğunu azaltan gerçek LAN
keşfi eklendi.** Android uygulamasında **“Windows bilgisayarını otomatik bul”**
düğmesi var. Bu düğme, aynı yerel ağdaki Windows sunucusuna IPv4 UDP 8788
üzerinden süreli istek gönderiyor. Windows, yalnız `CRPS_HERE_V1` + 16 haneli
rastgele istek numarası + **TCP portunu** geri döndürüyor. TV, IP adresini
cevabın *gönderici adresinden* alıyor. PIN ve eşleştirme anahtarı keşif
paketinde **hiçbir zaman gönderilmiyor**; PIN ile eşleştirme hâlâ zorunlu.

Windows `LanServer` keşif UDP işçisini başlatıp/durduruyor. UDP portu dolu
veya yönlendirici broadcast'i engelliyorsa **normal TCP altyazı ve elle IP
ile PIN bağlantısı bozulmuyor**. Televizyonda arama sonucu yoksa manuel IP
alanı kullanılabilir. Windows `TV_LAN_SETUP.cmd` kullanıcı onayıyla artık
**8787/TCP (veya ayarlı TCP portu) + 8788/UDP** için yalnız Private/yerel
IPv4 alt ağını kapsayan, geri alınabilir iki güvenlik duvarı kuralı ekler.
Bu ayar otomatik uygulanmaz ve internet üzerinden erişim açmaz.

**Test sonucu:** 525/525 Python (123 modül, 41 grup, 0 skip),
113/113 Java JVM host kontrolü, 49 Android Java dosyasının test API
sınıflarıyla derlenmesi, gerçek Java ↔ Python UDP localhost testi.
Kayıtlı iki test başlangıç/temizleme kararsızlığı düzeltilmiş; eski
başarısızlık günlükleri pakette saklanmıştır. Gerçek EXE/APK, ONVO/PS5
ve pretrained model kabulü yapılmamıştır.

**Test sınırı:** Gerçek Python UDP sunucusuyla gerçek Java UDP istemcisi
localhost üzerinden iletişim kurdu; Android 9 işletim sistemi veya ONVO TV
üzerinde çalıştırılmadı. Çevirinin asıl gerçek MarianMT ağırlıkları, EXE,
APK ve HDMI kabulü hâlâ doğrulanmadı. Teknik rapor:
`docs/STATUS_20261116_PHASE33.md`.

## En güncel çalışma — v0.32.0-dev (16 Kasım 2026)

**LAN geç teslim onayları düzeltildi.** Yeni SHOW veya CLEAR ile geçersiz
olan eski altyazının TV alım onayı, 2.3 saniyelik gösterim süresi henüz
bitmemiş olsa bile kabul edilmiyor. Windows gerçek yerel HTTP sunucusunda
PIN ile eşleşip gösterilen güncel altyazı ise onaylanabiliyor. Bu, uygulama
seviyesinde teslim ölçümüdür; TV'nin HDMI görüntüsünü kanıtlamaz.

**Üretim derleme zinciri için birleşik sinir ağı/LAN kabulü:** Yeni
`windows/crps/native_pipeline_selftest.py` ve `start.py --pipeline-selfcheck-out`
gerçek Windows EXE *içinde*, paketli/doğrulanmış MarianMT modelini yükleyerek
iki kaynak konuşmayı `CaptionEngine` üzerinden çevirmeyi, gerçek
`127.0.0.1` HTTP sunucusuna göndermeyi, PIN ile eşleştirmeyi, long-poll
ile almayı ve canlı SHOW olayları için iki başarılı onayı zorunlu kılar.
Derleme bu JSON kanıtı olmadan üretim raporu oluşturamaz. Önceki tekil
OCR ve semantik model testleri de korunuyor. Günlük kullanıcı veritabanı,
oyun metni veya ekrandan içerik bu kabul testine alınmıyor.

**Host testlerinde taklit çevirici kullanıldı ve rapor `host_fixture_only`
olarak işaretlendi.** Gerçek MarianMT ağırlıkları, Windows EXE, Android APK,
PS5 veya ONVO donanımı bu ortamda bulunmadığı için başarılı native kabul
iddiası yok. 517/517 Python test (121 modül, 41 grup), 104/104 Java host,
48 Android Java kaynak host derlemesi. Ayrıntılar:
`docs/STATUS_20261116_PHASE32.md` ve
`docs/LAN_LATEST_RECEIPTS_AND_NATIVE_PIPELINE_V32.md`.

## En güncel çalışma — v0.31.0-dev (16 Kasım 2026)

**Görünür Remote Play penceresi karışması giderildi.** Windows pencere
yakalama, normal masaüstü pikselleriyle çalıştığı için seçilen oyun
penceresinin üstünde başka uygulama varsa o uygulamanın metnini yanlışlıkla
OCR olarak okuyabiliyordu. v0.31, Win32 `WindowFromPoint` ve
`GetAncestor(GA_ROOT)` ile altyazı bölgesinin hedef pencerede olduğunu
**görüntüyü almadan önce ve aldıktan sonra** kontrol eder. Hedef başka
pencereyle örtüldüyse görüntü OCR/çeviri hattına verilmez, son altyazı
kaldırılır ve görüntü tekrar görünür olduğunda OCR **otomatik devam eder**.

**Görüntü penceresini doğrula** komutu, uygulamanın kendi Tk penceresini
geçici olarak küçülterek Remote Play görüntüsünün yanlışlıkla CrPlaystationSubs
arayüzü ile karıştırılmasını engeller; hata/başarıdan sonra arayüz geri gelir.
Kalibrasyon da başka pencereyi almadan önce ve sonra hedef kimliğini
kontrol eder. Çok monitörde negatif pencere koordinatları için `all_screens`
kullanılır. Windows üzerinde fiziksel test **yapılmadı**; Win32 imza ve
OCR zamanlama davranışı host simülasyonlarıyla sınandı.

Python host regresyonu **504/504**, 118 modül/40 grup, sıfır atlanan.
JVM **104/104**. Ayrıntı: `docs/STATUS_20261116_PHASE31.md`,
`docs/VISIBLE_WINDOW_CAPTURE_V31.md`.

**Önemli:** Bağımsız PS5 alıcısı, gerçek neural EN→TR çıkarım, gerçek
Windows EXE, Android APK ve ONVO HDMI testi **henüz yok**.

## En güncel çalışma — v0.30.0-dev (16 Kasım 2026)

**Gereksiz nöral çeviri çağrısı engellendi.** Çeviri işçisi, yavaş SQLite
önbellek/düzeltme sorgusundan dönünce **modeli çalıştırmadan önce** cümlenin
hâlâ güncel ve geçerli olup olmadığını kontrol ediyor. Aynı iyileştirme
varsayılan `PrioritizedTranslator` için de geçerli; soğuk SQLite okuması
ikinci kez tekrarlanmıyor. Düzeltmeler ve oyun paketleri önce gelmeye
ve sıcak Türkçe çeviriler anında yayınlanmaya devam ediyor.

Gerçek SQLite'lı, **yapay 280ms gecikmeli** aynı host senaryosunda, 150ms
ömürlü eski cümlenin model çağrısı v0.29'da **1**, v0.30'da **0**.
Bu **gerçek MarianMT performans verisi değildir**. Python **487/487**,
Java host **104/104** geçti. İki yeni regresyon modülünde 10 test eklendi.

Bu kaynak ZIP'inde gerçek MarianMT ağırlıkları, Windows EXE veya Android APK
yoktur; PS5/ONVO fiziksel kabulü yapılmamıştır. Ayrıntılar:
`docs/STATUS_20261116_PHASE30.md`.

## En güncel çalışma — v0.29.0-dev (16 Kasım 2026)

**OCR işçisi için disk bekleme engeli giderildi.** Çeviri motoru `find_hot`
sağlamıyorsa önceki kaynak `CaptionEngine.on_text` içinde SQLite
sorgusuna girebiliyordu. Bu nedenle Windows OCR yakalaması 250 ms'lik
konuşma sırasında bile yavaş diski bekleyebiliyordu. Artık canlı OCR
thread'i yalnız RAM'de bakar; soğuk SQL sorgusu bounded çeviri
işçisindedir. Kayıtlı manuel düzeltmelerin önceliği korunur ve veritabanı
hatası doğrudan çalışan çeviri motorunu gereksiz yere durdurmaz.

Özgün sentetik gecikme karşılaştırması: aynı kodda **280 ms taklit disk
beklemesi** ile önceki sürüm OCR çağrısı **281,22 ms**, bu sürüm **0,07 ms**.
Bu bir PS5/MarianMT/ONVO ölçümü değildir. Tekrar üretim ve 476/476 Python,
104/104 JVM host sonucu `docs/STATUS_20261116_PHASE29.md` dosyasındadır.

Bu sürüm **gerçek Windows EXE, Android APK veya kurulu model ağırlıkları
barındırmaz**. Bağımsız native PS5 oturumu ve fiziksel HDMI onayı yoktur.

## En güncel çalışma — v0.28.0-dev (16 Kasım 2026)

Ürün teslimi için iki somut sorun giderildi:

1. **Canlı DirectShow/virtual-cam FFmpeg kırpma**: `crop` filtresi artık
   `exact=1` kullanıyor. Böylece YUV420p video kaynağında tek sayılı OCR
   bölgesi (ör. x=9,y=11,101×55) kaynak boyutunu gizlice küçültmüyor.
2. **Geç gelen görüntü**: FFmpeg pipe işçisi tam kareye zaman damgası
   ekliyor; OCR thread'i 0,9 saniyeden eski kareleri göstermeye çalışmıyor.
   Normal görüntü iletimi devam ederse yenisini bekliyor; kaynak durmuşsa
   mevcut sınırlı video timeout/reconnect akışını kullanıyor.
3. **Windows tek-komut build sürüm hatası**: Android Gradle betiği geçerli
   klasörü `android-tv` yaptıktan sonra `from crps import __version__`
   import'u başarısız olabiliyordu. Build Python'a projenin `windows`
   kaynak klasörü artık açıkça parametre olarak veriliyor.

Gerçek FFmpeg/Python testleri geçti. Genel test, sınırlar ve açık kalan
ürün engelleri: `docs/STATUS_20261116_PHASE28.md`.

**Bu ZIP yalnız tam kaynak ve Python başlatıcısıdır.** Gerçek MarianMT
modeli, Windows EXE, Android APK, gerçek PS5 Remote Play oturumu ve ONVO
HDMI görüntüleme fiziksel kabulü bu geliştirme ortamında bulunmuyor.

## En güncel çalışma — v0.27.0-dev (16 Kasım 2026)

Bu sürümde görüntü yakalama kararlılığı ve tekrar eden model kurulumu somut
olarak geliştirildi:

- `RawRgbStream` artık Windows pipe üzerinde bloke olmak yerine en fazla bir
  bekleyen kareye sahip işçi kullanır. Kare gelmezse **2,5 saniyede** açık
  hata döndürür; uygulama durdurulurken FFmpeg alt süreci sonlandırılır.
- `FFmpegDirectShowSource.reopen()` başarısız yerel video kaynağını kapatıp
  yeni FFmpeg süreci açabilecek şekilde eklendi. `OcrMonitor` **60 saniyede
  en fazla 5 yeniden bağlantı** dener ve eski OCR görüntülerini reddeder.
  Bağlantı kesilince eski altyazıyı temizlemeyi ister. GUI, görüntü hatalarını
  ve yeniden bağlanma sayısını gösterir.
- `prepare_offline_model.py` gerçek iki cümleli nöral smoke testi geçen kurulu
  modeli tekrar kullanabilir. `--verify-existing-only` **hiç indirme yapmaz**;
  `--force` ise yeniden kurar. Windows model kurulum betiği doğrulanmış
  modeli bulursa ağır model hazırlama bağımlılıklarını yeniden yüklemez.
- Yeni testler: gerçek alt süreçte kare takılması ve EOF; OCR sırasında
  yeniden bağlanınca eski sonucun yayınlanmaması; tekrar kullanılabilir
  modelin gerçek smoke kontrolü gerektirmesi. Test ayrımı
  `docs/STATUS_20261116_PHASE27.md` dosyasındadır.

**Önemli:** Bunlar Windows video cihazı yoluna ait kaynak geliştirmeleridir;
PS5 Remote Play protokolü alıcısı henüz uygulanmadı. Gerçek MarianMT ağırlıkları,
Windows EXE ve ONVO APK'sı bu pakette bulunmaz. ONVO HDMI üstü görüntüleme
fiziksel cihazda doğrulanmadı. Tamamlanmış uygulama değildir.

## Önceki çalışma — v0.26.0-dev (15 Kasım 2026)

Son ürün tamamlanmadı; **gerçek EXE, APK, MarianMT ve ONVO kabulü halen yok**.
Bu turda Windows `BUILD_REPORT.json`/`DELIVERY_BUNDLE.json` sürüm uyumsuzluğu
giderildi, temiz Windows kurulumunda Tesseract eksikliği için **kullanıcı onaylı**
WinGet yolu eklendi ve paketli MarianMT modelindeki isteğe bağlı dosyaların
sembolik bağlantı kontrolü güçlendirildi. Kaynak `.pyz` yeniden üretildi.
Host testleri: **444/444 Python**, **104/104 Java**. Gerçek donanım yok.

**İlgili dosya:** `docs/STATUS_20261115_PHASE26.md`. Windows bilgisayarında
teknik derleme için `BUILD_WINDOWS.cmd` gerçek model/EXE/APK adımlarını içerir.
Bu komut burada çalıştırılmadı ve hiçbiri hazır binary olarak sunulmuyor.

## En güncel geliştirme — v0.34.0-dev (16 Kasım 2026)

ONVO uygulaması başka Windows bilgisayarına veya farklı bir erişim anahtarına
yeniden eşleştirildiğinde, **eski altyazı dinleyicisi iptal edilir**; yeni
bağlantı hemen başlar. Eski bağlantının geç kalan HTTP cevabı, altyazıyı,
bağlantı durumunu veya yeni eşleştirme anahtarını değiştiremez. Eski teslim
onayları kuyruktan temizlenir. Çok hızlı yeniden eşleştirme sırasında
**ikinci bir altyazı katmanı** oluşturulması da önlenir.

Normal eşleştirme, geçmiş ve teslim onayı HTTP çağrılarının zaman aşımı
**5 saniye** oldu; yeni altyazıları bekleyen uzun HTTP isteğinin 23 saniyelik
üst sınırı korundu. Android istemci, cevap boyutunu okuma sırasında
512 Ki karakterle sınırlar; Content-Length olmayan büyük cevapları
önce belleğe tamamen almadan reddeder.

Testler: iki ayrı gerçek localhost HTTP sunucusu arasında Android Java
istemcisinin geçişi, kesilmeyen eski bağlantı ve yeni bağlantı önceliği
dahil host testleri. **Gerçek ONVO Android APK, HDMI üzerinde altyazı, Windows
EXE, MarianMT nöral çıkarım ve PS5 görüntüsü henüz doğrulanmadı**.
Teknik durum: `docs/STATUS_20261116_PHASE34.md`.

## Son geliştirme — v0.24.0-dev (15 Kasım 2026)

Taşınabilir Windows EXE, kullanıcının önceki LOCALAPPDATA klasöründe eski
MarianMT modeli bulunsa da **EXE yanındaki dağıtım modelini** tercih ediyor.
Paketteki model bozuk veya eksikse önceki modele sessizce dönerek SHA-256
denetimini atlamıyor. Kullanıcının ayrıca seçtiği özel bir model klasörü ve
bellek modu tercihi korunuyor. Model lisans bildirimi ve manifesti sembolik
bağlantı olamaz. Tam rapor: `docs/STATUS_20261115_PHASE24.md`.

Host regresyonları: **427/427 Python testi (105 modül, 35 batch), 104/104
JVM kontrolü**; gerçek Windows EXE/Android APK veya PS5/ONVO cihaz kabulü yok.

## Önceki geliştirme — v0.23.0-dev (15 Kasım 2026)

Bu sürümde **paketlenmiş MarianMT modelinin gerçek EXE üzerinde kabulü** kişisel
çalışma ayarlarından ayrıldı. `--model-selfcheck-out ... --require-bundled-model`
artık önce modelin SHA-256 manifestini kontrol eder, ardından kullanıcı
önceden `memory`, `ollama` veya `cuda` seçmiş olsa bile *paket içindeki
MarianMT modelini CPU'da* sınar. Günlük kullanım tercihinizi değiştirmez.
Gerçek nöral çıktı üretilmedikçe EXE kabul testi başarılı olamaz.

**Normal oynatmada da** taşınmış EXE içindeki MarianMT modelinin tüm
paket dosyaları açılışta SHA-256 ile doğrulanır. Değiştirilmiş veya eksik
model dosyası sessizce yüklenmez. Denetim konuşma başına değil, model
başlatılırken bir kez yapılır.

**Windows–TV yerel ağ bağlantısı:** Gerçek EXE oluşturulduktan sonra
`CrPlaystationSubs/TV_LAN_SETUP.cmd` isteğe bağlı çalıştırılabilir.
Windows Defender Firewall üzerinde yalnız *Private ağ profili* +
*aynı yerel IPv4 alt ağı* + *TCP 8787* + *CrPlaystationSubs.exe*
için izin ekler. Kullanıcı E/S/K seçimi ve UAC yönetici onayı gerekir;
`S` ile geri alınır. **Derleme, paket açma veya uygulama açılışı** güvenlik
duvarını kendi kendine değiştirmez. Windows ağı Public ise kural etkin
olmaz; şüpheli/açık ağlarda bu izni vermeyin. Bu betik gerçek Windows'ta
henüz çalıştırılmadı.

**Görünür Remote Play pencere kalibrasyonu:** Çeviri motoru çalışırken
altyazı bölgesi yeniden kalibre edildiğinde yeni pencere boyutunun
kullanılması sağlandı; başka pencerenin eski ölçüsü taşınmıyor.

Güncel teknik kanıtlar `docs/STATUS_20261115_PHASE23.md` içinde.

## Son geliştirme — v0.22.0-dev (15 Kasım 2026)

**Önemli dağıtım düzeltmesi:** v0.21'de gerçek EXE'nin model kabulü,
geliştirici PC'sinin `%LOCALAPPDATA%` klasöründeki MarianMT modeline
bağımlı kalabiliyordu. Başka Windows bilgisayarına kopyalanınca EXE ve
Tesseract çalışsa da nöral model bulunamayacaktı. Bu, “taşınabilir EXE”
hedefi için gerçek bir engeldi.

v0.22'de `windows/crps/model_bundle.py` ve `windows/bundle_model_windows.py`
kurulu, doğrulanmış *gerçek* CTranslate2 INT8 modelini
`release/CrPlaystationSubs/models/marian-ct2/` içine kopyalamak üzere
eklendi. Modelle birlikte tokenizer, model kaynak bilgisi, CC BY 4.0 atfı
ve **dosya bazında SHA-256** manifesti taşınıyor. EXE içindeki model
selftest **yalnız paketlenmiş modelle** geçebilir; geliştiricinin
`LOCALAPPDATA` klasöründeki modeli kullanarak üretim kabulü alamaz.

Yeni bilgisayardaki ilk çalıştırmada paketlenmiş model bulunursa CT2
seçilebiliyor. Eski bir bilgisayardan taşınmış ama geçersiz model yolu
bulunursa paket içindeki model kullanılabiliyor; kullanıcı tarafından
özellikle seçilmiş **bellek modu** korunuyor.

**Bu kaynak ZIP nöral ağırlık içermiyor; gerçek Windows EXE/APK değildir.**
Yukarıdaki model kopyalama **yalnız Windows'ta gerçek ağırlıklar kurulu ve
smoke test başarılıysa** derleme anında uygulanır. Ekteki örnek ağırlıklar
yalnız test amaçlı sahte byte'lardır, gerçek çeviri yapmaz. Gerçek modeli
olmadan EXE hazır sayılmayacaktır. Test detayları:
`docs/STATUS_20261115_PHASE22.md`, `docs/test-output-v22/summary.json` (**409/409 Python**, 101 modül),
**104/104 JVM host** ve **48 Java kaynak test API derlemesi**.

## Son geliştirme — v0.21.0-dev (15 Kasım 2026)

- Windows EXE **eski JSON test raporuna bakılarak** başarılı sayılmıyor; raporlar gerçek EXE koşumundan önce temizleniyor. EXE, bağımlılıklar ve APK bütünlüğü SHA-256 ile denetleniyor; APK imzası gerçek Android SDK `apksigner`, Android 9 paket/SDK kimliği `aapt2` ile doğrulanmadan teslim kabulü yapılmıyor.
- MarianMT kurulumundan sonra açık Windows arayüzü **kurulan modeli otomatik algılayabiliyor**. Kurulum sürerken ikinci kurulum veya çalışan motorun altında model dosyalarının değiştirilmesi engelleniyor.
- Yerel nöral motor arka arkaya bozulursa kısa gecikmeden sonra **kontrollü yeniden deneme** yapılıyor; manuel ve hazır altyazılar beklemiyor. CPU iplik bütçesi OCR'ye yer bırakıyor.
- **100 Python test modülü**, her biri ayrı süreçte çalıştırıldı: **397/397 geçiş, sıfır atlama/zaman aşımı**. **104/104 Java host** denetimi ve **48 Java kaynak dosyasının test Android API sınıflarıyla derlenmesi** başarılı. Bunlar gerçek model/Android cihaz/PS5 testleri değildir.
- Yeni kanıt: `docs/STATUS_20261115_PHASE21.md`; bağımsız testler: `docs/test-output-v21/summary.json`. Son ürün **henüz tamamlanmadı**.

## Önceki geliştirme — v0.20.0-dev (15 Kasım 2026)

**Kritik gerçek model yolu:** Ana Hugging Face dalının aksine resmî geçmiş
`cba33a6f3befae9c71e6fd87528c0eb3c8a464e6` sürümü **model.safetensors**
içeriyor. Varsayılan kurucu yalnız bu sabit revizyonu ve güvenli dosyaları
indiriyor; yayımlanmış `1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1`
SHA-256 değeri uyuşmazsa devam etmiyor. Bu, ana daldaki `pytorch_model.bin`
dosyası için dönüştürme gerekliliğini kaldırıyor. Kullanıcının elinde eskiden
indirilmiş bir `.bin` klasörü varsa güvenli tensor-only yerel dönüşüm yolu
korunuyor. *Gerçek ağırlıklar bu geliştirme ortamında indirilemedi; gerçek
nöral EN→TR testi yapılmadı.*

**Gerçek Windows EXE çıkışı:** `scripts/build_release_windows.ps1` yalnız OCR
self-check değil, **derlenmiş EXE'nin kendisinde iki semantik Türkçe model testi**
çalıştırmak zorunda. Sonuç `NEURAL_BINARY_SELFTEST.json` dosyasına yazılıyor;
Python kaynakta başarılı olup EXE'de başarısız olan kurulum artık kabul
edilmiyor. Yalnız geliştirme için `-SkipNeuralAcceptance` seçilebilir,
ancak bu başarı kanıtı değildir. Betik gerçek Windows üzerinde henüz
çalıştırılmadı.

Güncel host testleri: **349/349 Python (93 modül / 31 grup / 0 atlama)**,
**104/104 Java** ve Android kaynaklarının test API'leriyle derleme kontrolü.
Fiziksel PS5 / ONVO / native EXE / Android APK / nöral model kabulü **yok**.
Ayrıntılı rapor: `docs/STATUS_20261115_PHASE20.md`.

## v0.13.0 — Gerçek ağ entegrasyonu ve konuşma önceliği düzeltmeleri

- **Önemli öncelik hatası giderildi:** Oyun paketi içe aktarıldıktan veya kullanıcı global bir çeviri düzeltmesi yaptıktan sonra, yazma kuyruğundaki eski nöral karşılık canlı OCR hattında yanlışlıkla öncelik kazanabiliyordu. `TranslationMemory.suppress_machine_hot` ile sıcak bellek çıkışı engelleniyor, gerçek SQLite önceliği çeviri işçisinde doğrulanıyor. Model hâlâ gerçek ağırlıklar olmadan çalıştırılmadı.
- **Gerçek Python ↔ Java yerel ağ testi:** Üretim `ApiClient.java` dosyası gerçek `LanServer`'a PIN ile bağlandı; Türkçe UTF-8 altyazı, teslim onayı, ikinci onayın reddi ve sıra sıfırlama doğrulandı. Test-only `org.json` ayrıştırıcısı, Android çalışma zamanının yerini almıyor.
- **Android UI süre koruması:** TV'nin ağ alıcısı ile ekran iş parçacığı arasında bekleyen altyazının kalan ömrü bu gecikme kadar azaltılıyor. Süresi bitmiş çeviri ekrana gönderilmiyor. Bu özellik yalnız JVM host testinde doğrulandı, fiziksel TV'de değil.
- **Nöral iş yükü sınırı:** 600 karakterden büyük tek OCR çıktısı ve 256 tokenı aşan Marian girdisi, ağır model çıkarımını başlatmadan reddediliyor. Gerekçesi uzun HUD/menü dökümünün hızlı diyalogları bekletmemesi; gerçek model üzerindeki gecikme kazancı henüz ölçülmedi.
- **Test durumu:** 257/257 Python testi (kısa, bağımsız gruplar), 64/64 Java host assertion başarılı. Bunlar gerçek PS5 video, ONVO HDMI ve gerçek Marian/Qwen çıkarımı kanıtı değildir.
- **Paket:** Tam kaynak + güncel `windows/portable/CrPlaystationSubs.pyz` (Python kaynak başlatıcısı; Windows EXE değildir). Gerçek EXE/APK derlenmedi.

## Kullanıcı hedefi

- Windows 11 üzerinde PS5 görüntüsü/altyazı algılama, yerel OCR, çevrimdışı EN→TR çeviri
- ONVO Android 9 TV'de oyun HDMI görüntüsünün üstüne Türkçe altyazı katmanı
- Windows ve Android TV'nin yalnızca yerel ağ üzerinden iletişimi
- Ücretsiz paylaşım için lisans uyumlu, bağımsız ve özgün kaynak kod
- Özellikle hızlı konuşmalarda **eski çevirinin yeni diyaloğun üzerine yazılmaması**
- Yerel yapay zekâ tercihe bağlı; ücretli API veya sürekli internet gerekmeyecek

## Bu sürümde çalışan kaynak modülleri

- **Orijinal Windows uygulaması:** `windows/crps/gui.py` — Tk kontrol paneli, eşleştirme, OCR bölgesi, oyun profili, manuel çeviri belleği, yerel motor seçimi.
- **Konuşma zamanlayıcısı:** `windows/crps/engine.py` — monotonik zaman, eski sonuç iptali, yavaş nöral çıkarımı beklemeden hazır çeviri yayınlama, canlı ölçümler.
- **Yerel HTTP taşıma:** `windows/crps/lan.py` — tek kullanımlık PIN, oturum kimlikli long-poll, yeniden başlatmada aynı sıra numarası çakışmasını çözme, program açıkken TV eşleştirmesini koruma.
- **Ekran OCR:** `windows/crps/capture.py` — görünen masaüstü veya (yalnız Windows'ta) başlığı seçilen görünür pencerenin bir bölgesini okuyabilir. Güvenilir kısa diyalogları tek karede kabul eder, boş kare titreşimlerini bastırır. Doğrudan HDMI yakalama ya da PS5 protokolü değildir.
- **Video OCR kıyaslaması:** `windows/crps/video_benchmark.py` — yerel video dosyasını FFmpeg/Tesseract ile işleterek hızlı sahne geçişlerini ve OCR süresini raporlar.
- **Çeviri belleği:** `windows/crps/memory.py` — oyun profiline özel elle düzeltilmiş karşılıklar, model kimliğine göre ayrı otomatik çeviri önbelleği ve işlem geçmişi.
- **Çevrimdışı sağlayıcı arabirimi:** `windows/crps/translation.py` — çeviri belleği, isteğe bağlı CTranslate2 + Marian tokenizer, yalnız localhost Ollama ve yeni **akıllı hibrit** modu. Gerçek model ağırlıkları bu teslimde mevcut değil; gerçek nöral EN→TR doğrulanmadı. Model yoksa çeviri uydurulmaz.
- **Android TV kaynakları:** `android-tv` — bağımsız kurulum ekranı, eşleştirme, foreground servis, şeffaf overlay, zaman damgasına göre eski altyazıyı reddetme. APK derlemesi / ONVO testi **yapılmadı**.

## Proje klasörleri

```text
CrPlaystationSubs/
  README_TR.md             Bu belgedir
  LICENSE                  Özgün yazılımın MIT lisansı
  docs/                    Mimari, protokol, test ve durum belgeleri
  windows/
    start.py               Windows grafik arayüzü
    start_windows.bat       Kaynaktan Windows başlatıcı
    crps/                  Windows gerçek kaynak modülleri
    tests/                 Otomatik doğrulama testleri
    crps/video_benchmark.py Yerel video / OCR kalite analizi
    requirements-ocr.txt   Deneysel gerçek OCR bağımlılıkları
    requirements-model.txt Opsiyonel yerel sinir ağı bağımlılıkları
    build_windows.ps1      Windows EXE oluşturma taslağı (çalıştırılmadı)
  android-tv/
    app/                   Android TV uygulaması (Java, Android 8+)
  scripts/
    run_tests.sh           Host testleri
```

## Geliştirici hızlı başlangıç

Windows'ta Python 3.11/3.12 kuruluysa (`py -3`) kaynak arayüz açılabilir:

```powershell
cd windows
py -3 -m pip install -r requirements-ocr.txt
py -3 start.py
```

Ekran OCR'ı için ayrıca Tesseract OCR + İngilizce dil dosyası gerekir. İlk kaynak sürüm bunları **otomatik kurmaz**. `memory` modunda yalnızca önceden kaydedilmiş Türkçe karşılıklar gösterilir.

Orijinal hızlı nöral motor için `requirements-model.txt` ve kullanma hakkı doğrulanmış CTranslate2 `model.bin` + `source.spm`/`target.spm` veya `shared.spm` gereklidir. Bunlar ZIP'e eklenmemiştir. `ollama` modu da yerelde kurulu, model indirilmiş Ollama ister; API yalnız `127.0.0.1` adresine istek yapar.

Android TV kaynağının Gradle projesi `android-tv` içindedir. Android SDK, Gradle 8.7+ ve Android Gradle Plugin 8.6.1 gerekir. Bu ortamda SDK bulunmadığından derleme doğrulanmamıştır. Android TV üst katman izni televizyon yazılımına göre ayrıca doğrulanmalıdır.

## Testler (2026-11-15)

**Güncel 10. aşama: 225 / 225 Python host testi başarılı (62 modül / 21 batch / 0 skipped); 47/47 Java host kontrolü başarılı.** Önceki 8. aşama 190/190 idi. Linux host ortamında Python + gerçek Tesseract OCR testi, gerçek SQLite ve gerçek loopback HTTP iletişimi yapıldı; mock ve sentetik kaynak kullanılan testler `docs/STATUS_20261114.md` içinde ayrılmıştır.

`cd windows && python -m unittest discover -s tests -v`

Ayrıca Windows Tk grafik arayüzü sanal X sunucusunda açıldı ve kayıtlı Türkçe altyazıyı alıcıya yayımladı. Bu **fiziksel Windows veya ONVO** testi değildir.

## Lisans ve bağımsızlık

Bu teslimde başka uygulamalardan kopyalanmış kaynak, logo, tasarım ve hazır oyun diyalog paketi bulunmuyor. Orijinal kaynak MIT lisansındadır. Kullanıcı ileride ücretsiz paylaşabilir. Bağımlılıklar ve modele ait lisanslar bağımsızdır; her dağıtım öncesinde doğrulanacaktır. Bu sürümde üçüncü taraf uygulama kodu ve model ağırlığı dağıtılmıyor.

**Kesin ürün kabulü için:** gerçek PS5 video yakalama, gerçek model çevirisi, Windows EXE ve Android TV APK'sı derlemesi, ONVO HDMI üst katman testi ve hızlı diyalog gecikme ölçümleri gerekir.

## İkinci geliştirme sürümünün yenilikleri

Detaylı rapor: `docs/STATUS_20261114_PHASE2.md`. Bu sürümde hızlı OCR, anlık hazır çeviri, model önbelleği, Windows–TV oturum kimliği, Stop/Start eşleştirme sürekliliği, p95 ölçümleri ve gerçek FFmpeg videosuyla OCR testi eklendi.

Örnek yerel video kıyaslama (görüntüdeki altyazı bölgesine uygun koordinatları gir):

```powershell
cd windows
py -3 -m crps.video_benchmark "C:\Videos\test.mp4" --left 300 --top 700 --width 1280 --height 150 --fps 8 --json-out "C:\Videos\ocr-report.json"
```

Windows'ta çalışan bir oyun/Remote Play penceresi zaten açık ve görünürse OCR kartındaki pencere başlığı alanına pencerenin adından bir bölüm girilebilir. Girilen OCR koordinatları pencerenin **iç alanına göre** hesaplanır. Bu yöntem kendi başına Remote Play bağlantısı kurmaz ve küçültülmüş pencereyi okuyamaz.


## Üçüncü geliştirme — hızlı konuşma ve gerçek model hazırlama

**Yeni kaynak sürümü: v0.3.0-dev.** Test raporu `docs/STATUS_20261114_PHASE3.md`.

- OCR'dan gelen yeni ve henüz önbellekte olmayan altyazı, eski yavaş yerel
  modelin arkasında zorunlu olarak beklemez. `CaptionEngine` en fazla iki
  eşzamanlı worker kullanır ve yalnız en güncel kaynağı TV'ye aktarır.
- `windows/crps/translation.py` içindeki CTranslate2 MarianMT entegrasyonu
  tam tokenizasyonu ve `</s>` özel token'ını kullanır. Önceki ham
  SentencePiece yolu gerçek modellerde yanlış token sözleşmesi riski taşıyordu.
- **Windows'ta ilk sefer için:** `windows/setup_model_windows.bat` dosyasını
  çalıştır veya kaynak arayüzdeki "Çevrimdışı modeli kur" düğmesini kullan.
  Kurulum Python sanal ortamını hazırlar, resmî
  `Helsinki-NLP/opus-mt-tc-big-en-tr` dosyalarını internetten indirir,
  CTranslate2 INT8 biçimine dönüştürür ve ancak **gerçek bir yerel İngilizce →
  Türkçe çıkarım başarılıysa** aktif model olarak kaydeder. Büyük bir indirme
  ve ilk kurulumda Python/PyTorch bağımlılıkları gerekir. Sonrasında anlık
  çeviri yerel çalışacak biçimde tasarlanmıştır.
- Bu modelin lisansı **CC BY 4.0**, model katkı sahiplerine atıf ve lisans
  bilgisi her yeniden dağıtımda korunmalıdır. Model ağırlıkları bu ZIP'e
  dahil değildir. Yasal dağıtım modelin güncel lisansına bağlıdır.
- Android TV'de aynı konuşmanın veya eski oturumun geciken olaylarının
  tekrar gösterimini engelleyen bağımsız `CaptionOrderGuard` eklendi; düz
  Java derlenip test edildi ama **Android APK derlemesi yapılmadı**.

**Dürüst kabul durumu:** Güncel ortam Hugging Face/GitHub/PyPI alan adlarını
DNS nedeniyle çözemedi. Bu nedenle gerçek EN→TR model dosyaları indirilemedi,
nöral Türkçe çıkarım test edilmedi, EXE/APK üretilmedi, PS5 ile bağlantı
açılmadı, fiziksel ONVO testi yapılmadı. 60 Python testinin bir kısmında
çeviri modeli sentetik/stub; başarılı testler gerçek cihaz kabulü değildir.

## Dördüncü geliştirme — v0.4.0-dev (15 Kasım 2026)

Detaylı rapor: `docs/STATUS_20261115_PHASE4.md`.

**Kullanıcı için yeni yetenekler**

- Haklarını kullanmaya yetkili olduğun, İngilizce–Türkçe çiftleri içeren CSV,
  TSV veya JSON dosyasını Windows arayüzünde **Oyun paketi al** ile içe
  aktarabilirsin. Oyun profili ayrı tutulur. Elle düzelttiğin metinlerin üstüne
  yazılmaz; paketler hiçbir uzak sunucuya gönderilmez.
- Yalnız İngilizce `.srt`, `.vtt`, `.txt` ve EN–TR dosyaları için ayrıca
  `windows/pack_tool.py` komutu bulunur. Bilingual veri doğrudan eklenir;
  İngilizce-only dosyaları çevirmek için *önceden kurulmuş* çevrimdışı model
  seçilmelidir. Yalnız İngilizce metni Türkçe gibi göstermeyiz.
- **Video ile dene**: sahip olduğun bir `.mp4/.mkv` dosyasını FFmpeg ile oku,
  İngilizce altyazısını gerçek Tesseract OCR'dan geçir, oyun profiline ait
  kayıtlı çevrileri aynı Windows → TV aktarımına gönder. Bu gerçek PS5 oturumu
  değil, baştan sona gerçek veri hattı için yerel test modudur.
- **PS5'i ağda bul (durum)**: aynı yerel ağda konsolun cevap verip vermediğini
  kamuya açık DDP durum isteğiyle sorgular. Bu işlem oturum/eşleştirme açmaz.

Örnek özel altyazı paketi (kullanıcı tarafından hazırlanır; projeye oyun metni
veya üçüncü taraf çeviri paketleri dahil değildir):

```csv
english,turkish
"We must go!","Gitmeliyiz!"
"Wait for me!","Beni bekle!"
```

```powershell
cd windows
py -3 pack_tool.py "C:\\KendiBelgelerim\\altyazi.csv" --game "oyun-profili" --rights-confirmed
# Yalnız İngilizce SRT/VTT dosyası: çevrimdışı model kuruluysa önceden çevir
py -3 pack_tool.py "C:\\KendiBelgelerim\\altyazi.srt" --game "oyun-profili" --rights-confirmed --translate-missing --model-dir "C:\\Users\\Ben\\AppData\\Local\\CrPlaystationSubs\\models\\opus-mt-tc-big-en-tr-int8"
# Sadece konsol keşif bilgisi; PS5 görüntü akışı değil:
py -3 ps5_discover.py
```

**Testler:** `cd windows && py -3 -m unittest discover -s tests -v`.
Linux host ortamında 78/78 geçti, Java guard ayrıca 16 assertion geçti;
Windows arayüzü sanal X ortamında kontrol edildi. Cihaz ve gerçek nöral model
kabulü bu testlerle kanıtlanmış sayılmaz.

**Kesin eksikler:** model dosyası bu çalışma ortamında yok; gerçek PS5 video
bağlantısı/eşleştirme geliştirilmedi; Windows EXE ve ONVO APK üretilmedi.
Yeni çekirdek, tek başına kullanılabilir son ürün değildir.


## v0.5.0-dev — Yerel akıllı hibrit çeviri (15 Kasım 2026)

Yeni motor seçeneği: **`hybrid`**. Yalnız yerelde kurulu bir CTranslate2 MarianMT
modeli ve ayrıca bilgisayarda çalışan bir Ollama/Qwen modeli ile kullanılır.
İnternet API'si veya bulut kullanılmaz; Ollama uç noktası yalnız `127.0.0.1`
adresine izin verir.

- Oyun sırasında **hızlı MarianMT sonucu derhal TV'ye** gönderilir. Qwen'in
  cevabı bu yayını hiçbir zaman bekletmez.
- En az **2 saniyelik diyalog sessizliğinde** Qwen temel Türkçe çeviriyi
  düzenlemeye çalışabilir. Bu arka plan işlemi yayınlanmış altyazıyı değiştirmez.
  Onaylanan sonuç yalnız **sonraki tekrar** için, modele özgü yerel önbelleğe
  kaydedilir; kullanıcı tarafından düzeltilmiş metin ve içe aktarılan oyun paketi
  her zaman önceliklidir.
- Tek kalite işçisi ve 8 öğelik son-gelen öncelikli kuyruk kullanılır. Sayıların
  kaybolduğu, açıklama içeren veya aşırı uzun öneriler reddedilir. Bu filtre
  **anlam doğruluğunu garanti etmez**. Daha kaliteli görünmek otomatik daha iyi
  çeviri anlamına gelmez.
- Kalite motoru yanıt verirken yeni konuşma başlarsa eski sonuç TV'ye gönderilmez.
  Donanım yükü için Qwen'in aynı anda çalışması tamamen önlenemez; gerçek RTX 3060
  üzerinde gecikme ölçümü henüz gereklidir.

**Testler:** 87/87 Python testi geçti. Yeni testler gerçek yerel HTTP isteğiyle
sahte bir Ollama sunucusunu, gerçek SQLite/HTTP olay yolunu ve sahtesi açıkça
belirtilmiş Marian/Qwen cevaplarını kapsar. Sanal ekranda Windows UI başlatıldı.
Gerçek PS5 video, gerçek MarianMT/Qwen ağırlıkları, Windows EXE ve Android APK
**bu sürümde de test edilmedi/üretilmedi.** Ayrıntılar:
`docs/STATUS_20261115_PHASE5.md`.


## Altıncı geliştirme — v0.6.0-dev (15 Kasım 2026)

**Hızlı diyaloglar için OCR yakalama ayrıştırması:** `windows/crps/capture.py` artık görüntüyü
ayrı bir iş parçacığında topluyor, Tesseract tanımayı ikinci bir iş parçacığı
yapıyor. Birikmiş video kuyruğu yok: en fazla **1 bekleyen kare** tutuluyor,
yeni kare gelince eski bekleyen kare bırakılıyor. Tanımanın çok geç bitmesi
durumunda eski kare altyazıya gönderilmiyor; gerçek yakalama zamanı korunuyor.
Bu, yeni konuşma yerine gecikmiş konuşmanın ekrana gelme riskini azaltır,
**her diyaloğun yakalanacağını garanti etmez**.

Görselin piksel verisi birebir değişmemişse yeniden OCR çalıştırılmıyor;
önceki sonuç stabilizasyon algoritmasına yeni zaman bilgisiyle veriliyor.
Bu, çoğunlukla sabit kalan altyazı bölgelerindeki gereksiz CPU yükünü
azaltır. Bir piksel bile değişince yeniden OCR çalışır; bulanık/fuzzy
karşılaştırma kullanılmaz. Windows arayüzü OCR yapılan/okunan kareleri ve
atlanmış kare sayısını gösterir.

**94/94 Python testleri geçti.** Yeni 7 testin 1'i gerçek Tesseract OCR,
6'sı üretim çok-işçikli OCR kodunda sentetik görüntü ve kontrollü
gecikmeyle çalışır. GUI sanal ekran testi geçti. Ayrıntılar
`docs/STATUS_20261115_PHASE6.md` ve `docs/TEST_REPORT_20261115_PHASE6.txt`.
Gerçek PS5 Remote Play, fiziksel ONVO, nöral model çıkarımı ve EXE/APK henüz
doğrulanmadı. 


## Yedinci geliştirme — v0.7.0-dev (15 Kasım 2026)

- Görünür Windows pencere veya masaüstü görüntüsünden **fareyle OCR bölgesi seçimi**,
  gerçek Tesseract ile anında deneme ve otomatik aday bölge önerisi. Bu, bir
  PS5 Remote Play istemcisi değildir ve ayrı bir istemci gerekiyorsa yerini almaz.
- **Sistem ve model tanılaması:** Python, FFmpeg, Tesseract, seçili model,
  yerel Ollama ve PS5 video eksikliği açıkça gösterilir. Model varsa ayrı bir
  işlemle **gerçek EN→TR çıkarımı** sınanabilir. Model olmadan başarılı sayılmaz.
- **Hızlı altyazı güvenilirliği:** Tesseract subprocess zaman aşımıyla blokajı engelleme, kısa OCR titreşimini filtreleme, asenkron
  SQLite geçmişi, farklı oturumlarda gecikmiş TV olaylarını reddetme, sınırlı
  Wi-Fi yeniden bağlantı denemeleri ve yeni oturumdan sonra eski gizleme
  komutunun yeni altyazıyı kapatmaması.
- **Görüntü kaynakları:** görünür pencere/masaüstü ve yerel video dosyalarına
  ek olarak isteğe bağlı Windows DirectShow/sanal kamera girdisi. Başka bir
  uygulamanın sunduğu görüntüyü okuyabilir; PS5 bağlantısı kendi başına yok.
- **Model dönüştürme kritik onarımı:** Hugging Face kaynağının `config.json`
  dosyası, CTranslate2 dönüştürücüsünün kendi `config.json` dosyasını **ezmez**.
  Orijinal yapı `source_config.json` adıyla saklanır. Sözlük doğrudan
  `MarianTokenizer` ile çevrimdışı yüklenir. Gerçek model etkinleştirilmeden
  önce iki İngilizce cümlede gerçek Türkçe çıktı ve anlam göstergeleri aranır.
  Bu kabul denetiminin gerçek ağırlıklarla çalışması henüz mümkün olmadı.
- **Windows paketleme yolu:** `scripts/build_all_windows.ps1`,
  `scripts/build_release_windows.ps1`, `scripts/build_tv_windows.ps1`
  dosyaları eklendi. Bunlar **kaynak düzeyinde derleme yönergeleri**dir;
  Linux hostta çalıştırılamadı ve EXE/APK teslim edilmiş sayılmaz.

Gerçek testler: **142/142 Python** testi, bağımsız Java yeniden bağlanma
kontrolleri ve sanal ekran açılışı; FFmpeg ve Tesseract ile oluşturulmuş test
videosunda görüntü/altyazı algılama. Çeviri modelleri testlerde fake/stub;
**gerçek PS5 oturumu, gerçek MarianMT/Qwen çıkarımı, Windows EXE, Android TV APK
ve fiziksel ONVO testi tamamlanmadı.** Ayrıntılar
`docs/STATUS_20261115_PHASE7.md` ve `docs/BUILD_RELEASE_WINDOWS.md`.


## Sekizinci geliştirme — v0.8.0-dev (15 Kasım 2026)

**DURUM:** Bağımsız kaynak kod ve host testleri var; gerçek PS5 oturumu,
MarianMT/Qwen ağırlıklarına dayanan gerçek Türkçe inference, kurulu Windows EXE,
ONVO üzerinde Android APK ve HDMI katmanı **henüz yok**.

Bu sürümde canlı çeviri motorunun SQLite model önbelleği yazımı arka plana
alındı; elle doğrulanan çeviriler ise kalıcı olarak öncelikli. SQLite sorguları
için boyutu sınırlı LRU, açık geçersizleştirme ve WAL ilk kurulum ayarı var.
Windows GUI'de görünür pencere seçimi, ağır model açılışında donmama, oyun
profili kaydet/yükle, hakları uygun *yerel* model klasöründen kurulum ve
Durdur/Başlat temizliği geliştirildi. Yerel Qwen kalite önerisi artık
**önceki konuşma bağlamına göre** saklanıyor; farklı sahnedeki aynı İngilizce
cümleye yanlış çeviri önbelleği uygulanmasını azaltıyor.

Android TV kaynağında kumandayla altyazı yazı boyutu, alt konumu, arka plan
seçimi ve ayrı yerel konuşma geçmişi bulunuyor. Windows geçmiş yolu eşleştirme
token'ı gerektiriyor; TV istemcisi başka HTTP hedeflerine yönlendirme takip
etmiyor. **Bunların Android cihazda çalıştığı henüz doğrulanmadı.**

### İsteğe bağlı Python tek-dosya başlatıcı (EXE değildir)

`windows/portable/CrPlaystationSubs.pyz` hazır kaynak başlatıcısıdır:

```powershell
py -3 .\windows\portable\CrPlaystationSubs.pyz --selfcheck
py -3 .\windows\portable\CrPlaystationSubs.pyz
```

- Python 3 ile çalışır. Python, Pillow/pytesseract, Tesseract OCR ve
  seçilirse gerçek nöral model/kütüphaneler bu arşive **gömülü değildir**.
- Kaynak kodunu tek Python dosyasında açmayı kolaylaştırır, Windows EXE değildir.
- `--gui-smoke` geliştirici denetimiyle bu dosyanın içinden Tk arayüzü sanal X ekranında açılıp kapatıldı; Windows bilgisayarında henüz denenmedi.
- `scripts/build_portable_pyz.py` ile ağ erişimi olmadan yeniden oluşturulabilir.
- Model bulunmayan bilgisayarda yalnız önceden kaydedilmiş Türkçe karşılıklar
  gösterilir. Uydurma çeviri üretmez.

### Hızlı diyalog karşılaştırması

```powershell
cd windows
py -3 rapid_scene_benchmark.py --json
py -3 rapid_scene_benchmark.py --json --frames-per-dialogue 2
```

Ek hızlı tek kelime testi: `py -3 rapid_scene_benchmark.py --json --frames-per-dialogue 2 --short-utterances`.
Bu test için FFmpeg, Tesseract, Pillow ve İngilizce font gerekir. Bu ortamda
**10 x 500ms** ve **10 x 250ms** özgün/sentetik konuşma doğru sırayla
10/10 okundu ve hazır Türkçe karşılıkları gönderildi. Ek `--cycles 3` denemeleri 250ms hızında 30/30 çok sözcüklü ve
30/30 tek kelimelik sentetik konuşmayı doğru sırada gösterdi.
Ölçüm JSON dosyaları `docs/RAPID_SCENE_V08_250MS*.json` içindedir.
Bu sonuç gerçek PS5 veya yerel nöral model performansı değildir. Aynı test her donanımda aynı
gecikmeyle geçecek diye bir garanti yoktur.

### Test ve belgeler

- **185 Python unittest testi** iki grupta başarılı; gerçek HTTP/SQLite,
  gerçek host FFmpeg/Tesseract ve sentetik kaynak + birçok stub/mock testi.
- **43 Java host JVM kontrolü**: sıra 16, retry 9, stil 11, gerçek localhost
  HTTP 7. Java HTTP testinin `org.json` kullanımı yalnızca host stub'ıdır.
- `docs/STATUS_20261115_PHASE8.md` — somut kaynak ve gerçek/host ayrımı.
- `docs/PERF_ENGINEERING_V08.md` — performans ve bağlam-özel kalite açıklaması.
- `docs/TEST_REPORT_20261115_PHASE8.txt` — test izi.

Ücretsiz dağıtım hedefleniyor. Projede hazır oyun metni, orijinal PS5
firmware/protokol anahtarı veya üçüncü taraf uygulama kaynakları yoktur.
Kütüphane ve model lisansları gelecekteki ikili dağıtım öncesi ayrı denetlenmelidir.


## Dokuzuncu geliştirme — v0.9.0-dev (15 Kasım 2026)

- Windows'ta zaten çalışan, **görünür** `PS Remote Play` veya benzer
  ad taşıyan bir görüntü penceresini otomatik bulmak için
  **Remote Play penceresini bul** düğmesi eklendi. Bu, başka programın
  kaynak kodunu kullanmaz; konsola bağlanmayı veya pencereyi açmayı sağlamaz.
  Resmî istemci kaynak pakete dahil edilmez. Görüntünün siyah/korumalı
  olmaması ve pencerede gerçek PS5 görüntüsü olması kullanıcı ortamında
  doğrulanmalıdır.
- OCR yakalama hızı artık yeni profillerde 12 FPS (önceki 6 FPS);
  Windows arayüzünden 6–20 FPS seçilebilir. Daha yüksek FPS gerçek
  oyundaki başarımı **garanti etmez** ve CPU yükünü artırabilir.
- **Tarihsel v0.9 davranışı (v0.11'de düzeltildi):** O sürümde `model.safetensors`
  zorunlu tutuluyordu. Resmî `opus-mt-tc-big-en-tr` deposu yalnız
  `pytorch_model.bin` yayımladığı için model kurulumu başarısız olacaktı.
  v0.11 artık yayımlanan gerçek ağırlıkları `torch.load(weights_only=True)` ile
  yalnız tensor olarak yükleyip geçici SafeTensors'a dönüştürüyor. Genel pickle
  deserialization (`weights_only=False`) kesinlikle kullanılmıyor. Önceki sağlam
  model yalnız gerçek nöral smoke testi geçerse değiştiriliyor.
  Bu ortamda resmî model ağırlıkları bulunmadığından gerçek çıkarım yapılmadı.
- Windows–TV protokolüne sadece **istemcinin altyazıyı kabul etme** hızını
  ölçen isteğe bağlı ACK yolu eklendi. HDMI üzerinde çizim kanıtı değildir;
  bağlantı kesilse bile altyazı canlı hattı bu ölçümü beklemez.
- Geliştirme/test raporu: `docs/STATUS_20261115_PHASE9.md`.
  Windows EXE, Android APK, gerçek PS5 akışı veya gerçek MarianMT/Qwen
  çalıştırması **henüz teslim edilmedi**. Sonraki sürüm yalnız bunlar
  fiziksel ortamda doğrulandığında kullanıma hazır sayılacaktır.


## Dokuzuncu geliştirme — v0.9.0-dev (15 Kasım 2026)

Ayrıntılar: `docs/STATUS_20261115_PHASE9.md` ve `docs/TEST_REPORT_20261115_PHASE9.txt`.

- Model hazırlama: gerçek SafeTensors ağırlıkları, eski sağlam modelin atomik geri yüklemesi, dosya bütünlüğü ve aktivasyon kontrolü. Model dosyası pakete eklenmemiştir; gerçek nöral çeviri hâlâ doğrulanmadı.
- OCR hızı: 6/10/12/15/20 FPS seçenekleri; varsayılan 12 FPS. Bu daha iyi oyun performansının garantisi değildir.
- Windows Remote Play: **zaten açık ve görünür** haricî pencereyi bulup OCR kaynağı olarak seçmeye yardımcı arayüz; PS5 bağlantısını açmaz.
- TV istemci alım onayı: kimlik doğrulamalı isteğe bağlı `/api/v1/ack`; yalnızca istemci kabul süresi, HDMI ekrana basma süresi değil.
- Host regresyonları: 210/210 Python ve 47/47 Java kontrolleri; fiziksel PS5 ve ONVO henüz test edilmedi.
- `windows/portable/CrPlaystationSubs.pyz` kaynak paket başlatıcısıdır, gerçek EXE değildir.

**Son ürün durumu:** Windows EXE ve Android APK yok, gerçek PS5 video oturumu yok, gerçek EN→TR nöral çıkarım kanıtı yok. Proje henüz tamamlanmadı.


## Onuncu geliştirme — v0.10.0-dev (15 Kasım 2026)

Detaylı rapor: `docs/STATUS_20261115_PHASE10.md`.

- Windows Remote Play penceresinin kalibrasyonla belirlenen OCR dikdörtgeni artık pencerenin **kalibrasyon anındaki boyutuna göre** kaydediliyor. Kullanıcı pencereyi büyütüp küçülttüğünde ROI orantılı ölçeklenebiliyor. Farklı en-boy oranındaki siyah şeritler veya resim içeriği değişimi otomatik düzeltilmez.
- Görünür oyun penceresini doğrula düğmesi, yalnız bir ekran karesinin tek renk/siyah olup olmadığını **yerel olarak** inceleyebilir. Akış, PS5 veya gerçek altyazı başarısını tek başına kanıtlamaz.
- Masaüstü/pencere yakalama, kısa kesintilerde **5 denemeyle sınırlı** yeniden deneme yapar. DirectShow/FFmpeg kaynağı bozulursa otomatik sonsuz yeniden başlatma yapılmaz.
- Gerçek Türkçe altyazı, geçmiş kayıt işlemi başarısız olsa bile öncelikle Windows–TV hattına gönderilir.
- Oyun profilleri arayüzde sunulan 20 FPS'e kadar değerleri kaydedebiliyor.
- Python host testi **225/225**, Java host kontrolleri **47/47**. Gerçek PS5 oturumu, nöral model çıkarımı, Windows EXE, Android APK ve fiziksel ONVO testleri **henüz yok**.


## On birinci geliştirme — v0.11.0-dev (15 Kasım 2026)

**Gerçek model dosya yapısı düzeltildi:** Helsinki-NLP model deposunda
`model.safetensors` bulunmuyor; `pytorch_model.bin` bulunuyor.
`windows/prepare_offline_model.py` artık ilk kurulumda yayımlanan PyTorch
ağırlıklarını indirir, güvenli sınırlı `weights_only=True` ile tensor
state_dict olarak açar ve geçici SafeTensors'a dönüştürür. Ardından mevcut
CTranslate2 INT8 dönüştürme, iki gerçek cümleli smoke test ve atomik
geri alma mekanizmaları çalışır. Tensor-only dönüşüm gerçek PyTorch ile
sentetik büyük bir checkpoint üzerinde test edildi; resmî modelin kendisi
bu ortamda indirilemediği için gerçek EN→TR çıkarımı **doğrulanmadı**.

**Hızlı diyalog:** OCR thread'i artık soğuk SQLite araması beklemez. Manuel
düzeltmeler ve küçük oyun paketleri RAM'den anında sunulabilir; soğuk kayıtları
çeviri worker'ı bulur. Manuel düzeltme önceliği ve sınırlı 4096 kayıtlık
RAM kullanımı korunur. Android TV alıcısı, yoğun UI sırasında bekleyen
eski altyazıları biriktirmek yerine yalnız en güncel alınmamış olayı işler.
Bu olay birleştirme algoritması gerçek JVM üzerinde test edildi, fiziksel
ONVO/HDMI testinden geçmedi.

**Regresyon:** 233/233 Python testi (22 bağımsız batch; sıfır atlama),
55/55 Java host kontrolü. Bunlar gerçek PS5 oturumu, gerçek nöral
Türkçe çıkarım veya EXE/APK derlemesi değildir. Ayrıntılar
`docs/STATUS_20261115_PHASE11.md` içindedir.


## On ikinci geliştirme — v0.12.0-dev (15 Kasım 2026)

- Tesseract OCR kelimeleri geometrik okuma sırasına göre topluyor. Ayrı işaretlenmiş iki konuşmacı algılanırsa sınır korunuyor. Birden fazla satıra taşan tek cümle gereksiz yere bölünmüyor.
- Model gerçekten kurulduğunda hızını ölçmek için GUI'deki **“15 cümleyle gerçek model hızını ölç”** düğmesini veya `cd windows && python benchmark_model.py` komutunu kullan. Çıktı p50, p95, boş/başarısız yanıt sayılarını içerir; örnekler özgündür, oyun metni içermez. **Gerçek nöral model kurulu değilse başarısızlık raporlar.**
- Taşınabilir Python başlatıcısı `python windows/portable/CrPlaystationSubs.pyz --model-benchmark` komutunu kabul eder. Bu dosya native Windows EXE değildir.
- Testler: **249/249 Python (22 batch, 0 skipped)** ve **55/55 bağımsız Java host kontrolü**. Gerçek Tesseract ile iki satırlı sentetik görüntü OCR'ı başarıyla çalıştı. Gerçek PS5 oturumu, gerçek EN→TR nöral çıkarımı, EXE, APK ve ONVO HDMI kabulü **yapılmadı**.
- Ayrıntılı rapor: `docs/STATUS_20261115_PHASE12.md`.


## v0.14.0-dev — 15 Kasım 2026

- Gerçek FFmpeg/Tesseract kullanarak geçici özgün oynanış videosundan İngilizce OCR, yerel SQLite karşılıkları, üretim Windows Python LAN sunucusu ve Android Java istemcisi **aynı testte** çalıştırıldı. Türkçe altyazının sırası, kalan süresi ve ACK doğrulandı. PS5, nöral model, Android OS ya da ONVO testi değildir.
- `windows/crps/acceptance.py`, `windows/acceptance_check.py`: Windows'ta gerçek Tesseract, görünür pencere ve model çıkarımı için bağımsız `confirmed/blocked/not_checked` kontrolleri. GUI'de **Gerçek kabul koşullarını kontrol et** düğmesi, Python `.pyz` içinde `--acceptance`.
- Kurulum ve EXE derleme betikleri açıkça 64-bit Python 3.12 ya da 3.11'i seçiyor; yanlış Python 3.x otomatik seçilmiyor. PowerShell Windows'ta doğrulanmadı.
- 268/268 Python testi, 72 modül, 24 batch, atlanan 0; 64/64 Java host kontrolü. Model/PS5/Android SDK bulunmadığından gerçek nöral çıkarım ve APK/EXE yok.

Ayrıntılar: `docs/STATUS_20261115_PHASE14.md` ve `docs/test-output/summary.json`.


## On beşinci geliştirme — v0.15.0-dev (15 Kasım 2026)

**En önemli ekleme:** Android TV'de **HDMI katman testi (60 saniye)**. Eşleşme
kodu/Windows/PS5/çeviri modeli olmadan TV'ye örnek yazı gönderme seçeneği
hazırlandı. Android'in normal uygulama üstü katmanlarının **ONVO HDMI
üzerine çizilip çizilemeyeceği yalnız fiziksel cihazda doğrulanabilir**;
Android TV'de bu özellik üretici görüntü hattına bağlıdır. Ayrıntılı tek
oturumluk kabul adımları: `docs/HARDWARE_ACCEPTANCE_TV.md`.

**Windows–TV LAN tanılaması:** Windows ekranındaki **“TV'ye test altyazısı
gönder (4,5 sn)”** düğmesi üretim EventBus ile Türkçe karakterli örnek yazı
yayınlar, gerçek alıcıdan gelen ACK'i **yalnız ilgili kaynak konuşmanın
kimliğiyle** doğrular. Bu test nöral çeviri veya veritabanına kaydedilmiş
oyun metni üretmez. Üretim Python LAN sunucusu ile gerçek Java ApiClient
kaynakları localhost üzerinde başarılı şekilde test edildi.

**Host derleme/test:** 278/278 Python testi, 78/78 Java host kontrolü ve
Android MainActivity + OverlayService dahil Java kaynakları için 46 dosyalık
**geçici test-stub derlemesi** başarılı. **Hiçbiri resmî Android SDK/APK veya
fiziksel TV testi değildir.** `scripts/compile_tv_android_stubs.py` bağımsız
host kaynak kontrolüdür.

**Ürünün kalan zorunlu parçaları:** gerçek PS5 görüntüsü, gerçek EN→TR nöral
çıkarım, Windows EXE, Android APK ve ONVO HDMI kabulü. Bu parçalar hâlâ
**doğrulanmadı / üretilmedi**. Kaynak sürümü bitmiş uygulama değildir.


## On altıncı geliştirme — v0.16.0-dev (15 Kasım 2026)

**TV bağlantısı daha dayanıklı:** Windows PIN eşleştirmeleri bellekte saklanır, **en fazla 4 aktif jeton** tutulur ve her jeton eşleştirmeden **24 saat sonra** geçersizleşir. Aynı Windows oturumunda geçici Durdur/Başlat token'ı silmez; Windows uygulamasının kapanması ve jetonun süresinin dolması yeniden PIN gerektirir. Bir uygulamada sürekli yetkili oturumun sonsuz geçerli kalması artık söz konusu değil. Yeni TV bağlantılarındaki çok uzun HTTP isteklerini sınırlayan **8 eşzamanlı long-poll** sınırı eklendi; fazlasına HTTP 503 döner.

**Android bağlantısının yeniden başlatılması:** Daha önceki dinleyici beklenmedik biçimde sonlandığında, kullanıcı gösterimi yeniden başlatırsa ölü thread engel olmaz. Yeni `NetworkListenerSupervisor` gerçek üretim servisi tarafından kullanılır. `PairingExpired` durumunda TV içinde **yeniden PIN eşleştirme** uyarısı kaydedilir. Bu kod **host JVM'de test edildi**, Android 9 / ONVO üzerinde henüz çalıştırılmadı.

**Bir kere yapılan gerçek HDMI gözlemi:** 60 saniyelik HDMI testini tamamlayan kullanıcı TV'den **GÖRDÜM / GÖRMEDİM** seçip sonucu yalnız cihaz içinde saklayabilir. Başlatılmamış veya 10 dakikadan eski bir denemede "gördüm" kaydı alınmaz. Sonuç otomatik test değil, **kullanıcının fiziksel gözlemidir**; 90 gün sonra veya TV modeli değişince eski kayıt kesin başarı sayılmaz. `docs/HARDWARE_ACCEPTANCE_TV.md` güncellendi.

**Kurulum yardımcısı:** `scripts/deploy_tv_windows.ps1`, **APK gerçek SDK ile derlendikten sonra** bağlı ve yetkili tek Android/ONVO cihazına ADB üzerinden tekrar kurulum yapılmasına yardım eder. Birden çok cihazı kendiliğinden seçmez, hiçbir sistem iznini atlatmaz. Betik bu Linux ortamında PowerShell olarak çalıştırılamadı.

**Sürüm 0.16 testleri:** `docs/STATUS_20261115_PHASE16.md` ve `docs/TEST_REPORT_20261115_PHASE16.txt` dosyalarına bak. Bunlar gerçek PS5/nöral model/Android APK/ONVO HDMI kabulü **değildir**.


**Gradle kurulumu (v0.16):** `scripts/build_tv_windows.ps1` artık Android SDK Platform 35 ve JDK hazırsa Gradle 8.7'yi ilk derlemede resmî HTTPS adresinden indirip ayrı bir HTTPS SHA-256 ile doğrular. Gradle sistem genelinde kurulmak zorunda değildir. Betik gerçek Windows'ta denenmedi; SDK/Java lisansları ve gerçek APK/TV kabulü hâlâ kullanıcı ortamında doğrulanmalıdır.

**Son host regresyonu:** 297/297 Python testi, 83 modül, 28 batch; 104/104 Java host kontrolü ve geçici Android API sınıflarıyla 48 Java kaynağının sözdizimi/tür kontrolü. Bu native APK üretimi değildir.


**Hızlı diyalog güvenilirlik ölçümü:** `cd windows && python benchmark_reliability.py --runs 3 --strict`. Bu, gerçek FFmpeg/Tesseract ile yalnız proje tarafından üretilmiş 250ms İngilizce videolar ve önceden kaydedilmiş Türkçe test karşılıklarıdır. Bir geniş regresyonda kısa diyalogların tamamı yakalanmadı; bağımsız üç koşumda 30/30 görüldü. Sonuçlar `docs/RAPID_DIALOGUE_RELIABILITY_V16.json` içindedir. Bu **gerçek oyunlarda %100 konuşma yakalama garantisi değildir**; performans/süre kullanıcı cihazında ayrıca ölçülmelidir.


## On yedinci geliştirme — v0.17.0-dev (15 Kasım 2026)

**Odak: çalışan ürün için gerçek Windows model/EXE/APK derleme yolu.**

- Ana klasörde `BUILD_WINDOWS.cmd` eklendi. Windows 11'de gerekli Python/JDK mevcutsa, önce gerçek MarianMT smoke testini, sonra gerçek EXE ve APK derlemesini sırayla denemek üzere hazırlandı.
- Yeni `scripts/prepare_android_sdk_windows.ps1`, Google'ın resmi Windows Android komut satırı araçlarını SHA-256 sabitlemesiyle indirmeyi ve Android Studio gerekmeden Android Platform 35 / Build Tools / ADB kurulumunu hedefler. **Kullanıcının SDK lisans onayını atlamaz**; ilk indirmeler için internet gerekir.
- `scripts/build_tv_windows.ps1` SDK dosyaları eksikse yeni hazırlama yolunu kullanır. Gradle 8.7 hazırlama mekanizması korunur.
- Win32 `WindowScreenSource` yanlış/ambiguous Remote Play başlıklarını rastgele ilk HWND'ye bağlamayı bıraktı. Tam eşleşme öncelikli; çoklu belirsiz başlıklarda açık hata verir.
- Host sonuçları: **309/309 Python**, 85 modül, 29 grup, 0 atlama; **104/104 Java**; Android 48 Java dosyası geçici test API ile derlendi; kaynak `CrPlaystationSubs.pyz` sanal ekranda açıldı.
- **Önemli:** Bu ortam Windows değil; APK/EXE üretilmedi, gerçek MarianMT ağırlığı/PS5/ONVO testi yapılmadı. Hazırlanan betikler gerçek Windows üzerinde henüz doğrulanmadı. Detaylar: `docs/STATUS_20261115_PHASE17.md`.


## On sekizinci geliştirme — v0.18.0-dev (15 Kasım 2026)

**Kısa konuşmaların kaybolmasını azaltma:** Canlı Windows OCR hattındaki
tek-karelik bekleme yeri, **en çok üç FARKLI karelik** sınırlı kuyruğa
çevrildi. Pikseli aynı kareler tek bekleyen kayıt ve tekrar sayısında
tutuluyor; CPU yük altında olsa bile kısa süreli iki farklı konuşma bir
sonraki kare tarafından hemen ezilmiyor. Kuyruk dolduğunda en eski bekleyen
kare atılıyor. OCR sonuçları 700 ms'den eskiyse yine ekrana gönderilmiyor.
Bu, hiçbir konuşmanın kaçmayacağı garantisi değildir.

**Daha hızlı gerçek OCR:** Görünür, büyük altyazı alanları önce normal
piksel boyutunda Tesseract'a veriliyor. Güven puanı düşükse eski 2x
büyütme yoluna geri dönülüyor. Örneğin 600×85 sentetik altyazıdaki ilk
ölçümlerde 1x için yaklaşık 140–150 ms, 2x için yaklaşık 220 ms görüldü;
her bilgisayarda aynı sonuç beklenmez.

**Gerçek OCR + canlı motor karşılaştırması:** 250 ms'lik özgün sentetik
FFmpeg videosuyla önceki v0.17 ve yeni v0.18 kaynakları ayrı ayrı üçer
kez çalıştırıldı. **Her ikisi de 30/30 konuşmayı doğru sırada işledi.**
Önceki sürümde üzerine yazılan kare sayıları 35/37/37; yeni sürümde
8/2/0 idi. Bu yalnız bu hostta canlı OCR kuyruğu yükünü ölçüyor;
gerçek PS5, MarianMT ve ONVO performansı değildir.

**Windows EXE için gerçek derleme sonrası denetim:**
`windows/start.py --selfcheck-out <dosya>` artık grafik arayüz açmadan
Python modülleri, gerçek Tesseract sürümü, gerçek sentetik İngilizce OCR ve
paketlenmiş İngilizce dil verisini sınayarak JSON raporu üretiyor.
`scripts/build_release_windows.ps1` derlenmiş EXE'yi bu denetimden
geçirmeden başarılı saymıyor. Eksik Tesseract dağıtımı varsayılan olarak
build hatasıdır. **Bu ortamda gerçek Windows EXE derlenmedi.**

**Test:** **324/324** Python, **104/104** JVM kontrolü; Android kaynakları
test API sınıflarıyla derlendi. Gerçek PS5 oturumu / model inference /
Android APK / ONVO HDMI kabulü yoktur. Tam rapor
`docs/STATUS_20261115_PHASE18.md` içindedir.


## 19. aşama: Gerçek video + nöral model kabul zinciri (15 Kasım 2026)

- FFmpeg'in **tek piksel/tek koordinatlı (odd)** YUV420p kırpma alanlarını sessizce küçültmesi düzeltildi: `crop=...:exact=1`. Önce bozuk kare ile sonlanan gerçek video testi artık başarıyla tamamlanıyor.
- Yeni `windows/crps/real_video_acceptance.py`: kullanıcıya ait yerel video kaydından gerçek FFmpeg/Tesseract OCR -> seçili gerçek MarianMT/Ollama -> Windows EventBus ve isteğe bağlı token'lı TV LAN teslim zinciri. **Hazır SQLite çevirileri bu testte kullanılmaz.** Rapor varsayılan olarak kullanıcı oyun konuşmalarını içermez; yalnız sayaçlar, gecikme ve engelleri verir.
- `windows/start.py --accept-video` ile aynı gerçek kabul yolu **derlenmiş Windows EXE** tarafından da başlatılabilecek. EXE `--windowed` olduğu için sonuç otomatik olarak `LOCALAPPDATA\CrPlaystationSubs\REAL_VIDEO_ACCEPTANCE.json` dosyasına yazılır; model veya video yoksa açıkça `blocked` ve çıkış kodu 2 bildirilir.
- Windows'ta yalnızca bir video dosyası belirterek çalıştırmak için `RUN_REAL_VIDEO_TEST.cmd "C:\Videolar\klip.mp4"` eklendi. Bu işlem daha önce kullanıcı tarafından arayüzde seçilmiş OCR bölgesini ve kurulu model ayarlarını kullanır. **Kullanıcıdan gerçek test istenmeden mevcut cihazın doğrulandığı iddia edilmez.**
- Sentetik videoda gerçek FFmpeg/Tesseract ve gerçek LAN Python HTTP hattı, açıkça sahte işaretlenmiş bir test çeviricisiyle birlikte sınandı. Bu **gerçek nöral EN→TR**, PlayStation oturumu veya Android HDMI görünürlüğü değildir.
- Detay ve test ayrımı: `docs/STATUS_20261115_PHASE19.md`, `docs/REAL_VIDEO_ACCEPTANCE_V19.md`.

**Kritik kabul engelleri değişmedi:** gerçek lisanslı model ağırlıkları, gerçek Windows/PS5 görüntüsü, native EXE ve Android APK fiziksel kabulü ve ONVO HDMI katmanı. Test programı model bulunmadığında sonucu uydurmaz.


## Yirmi dördüncü geliştirme — v0.24.0-dev (15 Kasım 2026)

Windows EXE başka bilgisayara taşındığında makinedeki önceki **varsayılan**
MarianMT kurulum klasörü hâlâ mevcutsa, v0.23 yanlışlıkla bu yerel modeli
EXE ile birlikte dağıtılan modelden önce kullanabiliyordu. Bu durumda
paketli modelin SHA-256 bütünlük kontrolü atlanabiliyordu.

**Düzeltme:** EXE yanında paketli model varsa ve ayarlardaki konum uygulamanın
standart model kurulum yoluysa, paket içindeki CT2 modeli seçiliyor. Paket
bozuk/eksikse eski yerel modelle sessizce devam edilmiyor; açık hata veriliyor.
Kullanıcının özellikle seçtiği başka klasördeki kendi modeli ve `memory`
tercihi korunuyor. Paketin model manifesti/lisans bildirimi sembolik link
olamaz. Kayıp veya değiştirilmiş dosya doğrulanmadan nöral motor başlamaz.

**Gerçeklik:** 427/427 Python testi (105 modül, 35 batch, 0 skipped),
104/104 JVM host kontrolü. Bunlar gerçek MarianMT EN→TR çıkarımı, Windows
EXE derlemesi, PS5 oturumu veya fiziksel ONVO HDMI testi **değildir**.
Ayrıntılar: `docs/STATUS_20261115_PHASE24.md`.


## v0.25.0-dev — taşınabilir model ve TV alım onayı düzeltmeleri (15.11.2026)

- Frozen Windows EXE içinde varsayılan MarianMT modeli daima **EXE yanında beklenen**
  `models/marian-ct2` klasöründen açılır. Klasörün tamamı silinmişse bile eski
  kullanıcı profili modeline **sessizce düşmez**; gerçek model açılışında hata gösterir.
- Eski kullanıcı ayarlarından taşınan model yolu `model_path_policy=auto` ile yeni
  EXE'nin kendi modeline taşınır. Kullanıcı farklı bir yol belirlediğinde bu seçim
  `custom` olarak kaydedilir; klasör eksik olsa bile başka modele değiştirilmez.
  Eski ayarlar bu alanı içermiyorsa geriye uyum amacıyla `auto` kabul edilir.
- Windows–TV `ack` protokolünde süresi geçmiş altyazı alım onayı artık başarı
  sayılmaz. Bu **yalnız ağ üzerinden uygulama tarafından alınma ölçümüdür**,
  HDMI katmanının gerçekten göründüğünün kanıtı değildir.
- Windows GUI sürüm etiketi artık sabit eski metin değil, gerçek paket sürümü.
- Python **439/439** başarılı son grup koşumu (107 modül / 36 grup),
  Java host **104/104**, Android Java kaynak derleme **48 dosya**. Python
  ilk tam koşumda bir video testi başarısız oldu; tekrar geçse de bu
  kararsızlık rapordan çıkarılmadı. Ayrıntılar
  `docs/STATUS_20261115_PHASE25.md` raporunda. Gerçek PS5 oturumu, fiziksel
  ONVO HDMI testi, gerçek MarianMT çıkarımı, Windows EXE ve Android APK
  **bu ortamda tamamlanmadı**.
