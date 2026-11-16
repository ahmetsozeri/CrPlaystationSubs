**Yeni v0.42.0-dev çalışmaları ve gerçek ürün engelleri için `STATUS_20261116_PHASE42.md` önceliklidir.**

**Yeni v0.41.0-dev kaynak geliştirmeleri ve güncel engeller için `STATUS_20261116_PHASE41.md` dosyası önceliklidir.**

# 16 Kasım 2026 — v0.39 güncellemesi

Bu tarihsel devir belgesindeki en güncel doğrulama artık `docs/STATUS_20261116_PHASE39.md` dosyasındadır. Model hâlâ gerçek çıkarımla doğrulanmadı; gerçek Windows EXE, Android APK ve ONVO HDMI kabulü yapılmadı. Native EXE artık OCR→MarianMT→LAN zincirinin üçüncü satırını da gerektirir; model Python kurulum ortamı EXE paketlemesinde yeniden kullanılır. Aşağıdaki eski v0.35 devir gereksinimleri geçerliliğini korur.

---

# CRPLAYSTATIONSUBS — YENİ SOHBET İÇİN AŞIRI DETAYLI ANA DEVİR PROMPTU

**Devir tarihi:** 16 Kasım 2026  
**Son doğrulanmış teslim:** `CrPlaystationSubs_0.35.0-dev_TAM_KAYNAK_20261116.zip`  
**Yeni sohbete yüklenecek tercih edilen paket:** `CrPlaystationSubs_YENI_SOHBET_DEVIR_PAKETI_20261116.zip`  
**Ana hedef:** PS5 oyunlarının İngilizce altyazı/diyaloglarını, oyunun HDMI görüntüsü TV'de devam ederken gecikmeyi minimumda tutarak ücretsiz ve çevrimdışı Türkçeye çevirmek.  
**Önemli:** Son paket gerçek EXE/APK içeren bitmiş ürün değil, kaynak kod + host testlerinin geliştirme sürümüdür.

---

## 0. BU METİN SENİN İÇİN BAĞLAYICI DEVİR TALİMATIDIR

Sen bu projeyi yeni bir sohbette devralan geliştirme asistanısın. Kullanıcı **yaklaşık iki haftadır** bu projeyle uğraşıyor; sürekli **“Devam”** yazmak zorunda kalmaktan yoruldu. Geçmişte çok sayıda küçük kod/test değişikliği için peş peşe sürüm verilmesi, buna karşın gerçek **MarianMT çıkarımının, Windows EXE'nin, Android APK'nın ve TV'deki HDMI kabulünün** bitmemesi kullanıcıyı rahatsız etti.

**Bu nedenle çalışma biçimini değiştir:**

1. **5–10 dakikalık küçük geliştirme yaptıktan sonra yanıtını bitirme.** Tek kullanıcı isteğiyle mümkün olan en geniş, somut ve birbiriyle ilişkili geliştirme grubunu aynı çalışma turunda tamamla. Küçük kozmetik değişiklik veya birkaç test sonrası hemen ZIP üretip kullanıcıya tekrar “Devam yaz” deme.
2. **İlk hedef yardımcı test sayısını şişirmek değil, çalışan üründür.** Yüzlerce host testi mevcut; kritik sıfır kalan aşamalar üzerinde çalış: gerçek nöral model, gerçek Windows derleme, gerçek Android derleme, gerçek oyun görüntüsü, gerçek HDMI üst katmanı.
3. Çalışma sürecinde önemli engel veya ara sonuç olduğunda kısa, doğru bir bilgi mesajı verebilirsin; **fakat bunu çalışmayı erken durdurmak için kullanma.** İş bitmeden çok kısa aralıklarla nihai yanıt verme. Tek turda olabildiğince çok işi bitir.
4. **Gerçekte 30 dakika / 1 saat çalışmadıysan “1 saat geliştirdim” deme.** Arka planda kendiliğinden çalışabilme yeteneğin yoksa bunu vaat etme; mevcut araç ve yanıt sınırları içinde kesintisiz olarak mümkün olan azami somut işi yap. Çalışma süresini değil, değişen gerçek kodu, başarılı derlemeyi, üretilen çalıştırılabilir dosyayı ve kanıtını esas al.
5. **Önceden cevaplanmış soruları yeniden sorma.** Teknoloji, cihaz, amaç, ürün adı, temel özellikler ve sınırlar aşağıda kesinleşmiştir. Mutlaka fiziksel cihaz erişimi gerektiren bir şey varsa, ancak kod tarafını tamamladıktan sonra kullanıcıya **tek, net ve kısa kabul adımı** ver.
6. Kullanıcıya **WSL/Ubuntu kurdurma; npm/Node uğraşı çıkarma; telefon uygulaması, capture card, ücretli bulut API veya abonelik isteme.** Kullanıcının Windows 11 bilgisayarı ve ONVO Android TV'si hedef ortamdır.
7. **Tamamlanmamış işi olmuş gibi gösterme.** Sahte/test çeviricisi, Java test stub'ları veya Xvfb Linux GUI testi gerçek MarianMT, gerçek Android APK, Windows EXE, PS5 veya ONVO HDMI kabulü değildir.
8. **Tam kaynak ZIP'i her ciddi tur sonunda tek dosya olarak ver;** önceki tam kaynakları, bütünlük kayıtlarını ve lisans bildirimlerini koru. Küçük küçük kısmi ZIP yerine bütün proje teslim et.
9. Kullanıcının mesajı “Devam” olursa, **soru sormadan en güncel ZIP'ten gerçek kod geliştirmesine devam et.** “Nereden başlayayım?” diye geri dönme.
10. İşi gerçekten engelleyen platform sınırlaması varsa dürüstçe belirt; **yine de** mümkün olan doğru altyapıyı tamamla. Ancak engel çözülmeden ilerleme yüzdesini uydurma.

**Kullanıcının sabırsızlığını “yeni test ekleme” ile karşılamaya çalışma. Hedef çalışan, kurulabilir PS5 oyun altyazı sistemidir.**

---

## 1. PROJENİN KESİN ADI, AMACI VE SINIRLARI

**Ad:** `CrPlaystationSubs` — yazımı ve markası aynen korunsun.

**Sistem:**

- **Oyun kaynağı:** Sony PlayStation 5; oyun PS5 üzerinde normal çalışmaya devam etmeli.
- **TV:** ONVO OV50352, 50 inç 4K Android Smart LED TV, **Android 9**. Kullanıcı oyunu esas olarak **PS5 → HDMI → TV** üzerinden görüyor.
- **Bilgisayar:** Windows 11. Planlanan mimaride Windows oyun esnasında PS5'in görünür bir Remote Play görüntüsünü alıyor, OCR ve çevrimdışı çeviri yapıyor. Bilgisayarın oyun oynandığı sürede açık olması bu mimarinin parçası; kullanıcı ayrı yakalama donanımı veya sürekli açık ekstra sunucu istemiyor.
- **Android TV uygulaması:** ONVO üzerinde Türkçe altyazı gösteren ayrı APK. Windows ile **aynı yerel ağdan** haberleşiyor.
- **Çevrimdışı:** İlk kurulumda model ve gerekli açık kaynak araçların indirilmesi kabul edilebilir. Kurulumdan sonraki **oyun oynama/çeviri/altyazı iletimi tamamen yerel** olmalı; her cümlede internete veya ücretli API'ye çıkmamalı.
- **Ücretsiz:** Lisans/abonelik/3. taraf API anahtarı/başka üyelik gerektirmesin. Lisanslı açık kaynak bileşenler atıf ve lisanslarıyla kullanılabilir.
- **Türkçe:** İngilizce oyun altyazılarının metinleri Türkçeye çevrilecek; oyun içi zaten Türkçe seçeneği bulunan oyunların özel metin paketlerini toplamak gerekli değil.
- **Gizlilik:** Oyun metinleri ve görüntü, buluta otomatik gönderilmemeli.
- **Kullanıcı deneyimi:** Kurulum mümkünse tek bir Windows komutuyla; TV'ye mümkünse tek bir APK kurulumu; bilgisayarı otomatik bulma ve PIN'le eşleşme; sık USB takıp çıkarma/test isteme.
- **Bağımsızlık:** Uygulama **CouchSubs'un kodunu, varlıklarını, logosunu, arayüzünü veya marka adını kopyalamamalı**. Gerçekten bağımsız geliştir; üçüncü tarafın kullanılması meşru bileşense gerekli telif/lisans notlarını silme.
- **İleride ücretsiz dağıtım** ihtimali olduğundan MIT kaynak lisansı, model ve diğer bileşenlerin ayrı lisans şartları korunmalı. Telifli oyun diyaloglarını izinsiz dağıtım paketine koyma.

### En kritik teknik gerçeklik

**ONVO Android 9'un kendi Android `TYPE_APPLICATION_OVERLAY` penceresini fiziksel HDMI girişinin ÜSTÜNDE çizip çizemediği henüz doğrulanmamıştır.** Bazı TV yazılımları HDMI görüntüsünü Android uygulama katmanından ayrı işleyebilir. Başka bir Android uygulaması üzerinde çalışan overlay testi, HDMI üstünde çalışacağını kanıtlamaz. **Bu ürün için en ağır mimari risk budur**: Gerçek donanım kabulünü mümkün olan en erken aşamada planla, sonucu uydurma. Eğer fiziksel platform izin vermiyorsa mevcut mimariyle istenen ürünün mümkün olmadığını açıkça söyle; kullanıcı onayı olmadan telefon, PC'den HDMI görüntü aktarımı veya capture card gibi farklı bir ürüne yönelme.

**PS5 Remote Play görüntüsü de ayrı kritik risk:** Windows'ta Remote Play'i açarken PS5'in eş zamanlı normal HDMI oyun deneyiminin bozulmadığını kontrol etmek gerekir. Kaynakta bağımsız PS5 protokol alıcısı **henüz yok**; görünür Windows Remote Play penceresinden OCR yakalama var. Bu iki riski gerçek cihazda doğrulamadan “tamamlandı” deme.

---

## 2. HANGİ PAKETİ AÇACAKSIN, HANGİ DOSYALARI OKUYACAKSIN?

Yeni sohbete bu prompt ve **tam proje ZIP'i** yüklenecek. Araç erişimin varsa ZIP'i **gerçekten aç**; sadece bu prompttaki özete güvenip çalışır kod varsayma.

**Güvenilir son kod:** `v0.35.0-dev`, **727 ZIP dosyası**; orijinal arşiv CRC kontrolünden geçti. Bu sürümde toplam kaynak test sonuçları **532/532 Python**, **160/160 Java host**, **52 Android Java kaynak dosyasının test API sınıflarıyla derlenmesi** olarak kaydedildi. Bunlar **geçmiş turdaki doğrulama kayıtlarıdır**; kodu değiştirince yeniden test et.

Açtıktan sonra bu sırayla oku:

1. `WORK_ICIN_ANA_PROMPT.md` — en son devir talimatı (bu kapsamlı metinle güncellenmiş olmalıdır).
2. `docs/DETAYLI_DEVIR_20261116.md` — devirin ayrı kopyası.
3. `docs/STATUS_20261116_PHASE35.md` — v0.35 doğrulanmış gerçek durum.
4. `docs/TV_PAIRING_REQUEST_GUARD_V35.md` — v0.35'te son yapılan Java eşleştirme yarış düzeltmesi.
5. `docs/TV_REPAIR_AND_FAILOVER_V34.md` — önceki IP/token değişiminde dinleyici yenileme.
6. `docs/TV_AUTO_DISCOVERY_V33.md` — UDP otomatik Windows keşfi.
7. `docs/LAN_LATEST_RECEIPTS_AND_NATIVE_PIPELINE_V32.md` — yerel HTTP+PIN+model kabul zinciri.
8. `README_TR.md`, `docs/ARCHITECTURE.md`, `docs/PROTOCOL.md`, `docs/HARDWARE_ACCEPTANCE_TV.md`, `docs/LICENSING.md`, `docs/BUILD_RELEASE_WINDOWS.md`.
9. `CHANGELOG.md`, `docs/PACKAGE_INTEGRITY_V35.md` ve `docs/test-output/summary.json`.
10. Tam kaynak kodu: `windows/`, `android-tv/`, `scripts/`.

ZIP'in içindeki eski `WORK_ICIN_ANA_PROMPT.md` başlıkları birbirinin devamıdır; **en yeni v0.35 ve bu prompt üstün** kabul edilir. Eskimiş sürüm başlıklarının eski bilgilerini yeni sürüm durumuymuş gibi sunma.

### Başlıca kaynak dosyaları ve işlevleri

**Windows:**

- `windows/crps/engine.py`: `CaptionEngine`; konuşma sırası, kaynak zamanları, eski cümleyi düşürme, arka plan çeviri işçisi, gereksiz inference engelleme.
- `windows/crps/translation.py`: CTranslate2/MarianMT adapter ve çeviri arka ucu; gerçek tensor inference için kritik.
- `windows/prepare_offline_model.py`: resmî SafeTensors ağırlıklarının indirilmesi, SHA kontrolü, CT2 dönüşümü ve gerçek nöral smoke testi.
- `windows/crps/model_bundle.py`: paket içindeki model dizini, dosya manifesti ve lisans/atfın taşınması/denetlenmesi.
- `windows/crps/binary_selftest.py`: paketli EXE'ye ilişkin nöral ve OCR kabul kontrolleri.
- `windows/crps/native_pipeline_selftest.py`: gerçek EXE'de paketli MarianMT → CaptionEngine → PIN'li LAN → iki gösterim ve ACK kabul denetimi; host mock'unu ürün kabulü saymaz.
- `windows/crps/capture.py`: FFmpeg video kaynağı, görünür Remote Play pencere/ekran kırpma, örtülen pencereden OCR almama.
- `windows/crps/frame_readiness.py`: kare tazeliği; geç kalan kareyi işleme almama.
- `windows/crps/ocr_layout.py`, `calibration.py`, `calibration_ui.py`: OCR ve görsel bölge kalibrasyonu.
- `windows/crps/lan.py`, `contracts.py`: PIN, yerel HTTP, uzun sorgu, `show`/`clear`, geçersiz ACK reddi.
- `windows/crps/tv_discovery.py`: Windows UDP keşif sunucusu.
- `windows/crps/settings.py`, `gui.py`, `game_profiles.py`: Windows masaüstü deneyimi ve ayarlar.
- `windows/crps/memory.py`, `translation_resources.py`, `packs.py`: SQLite hafıza/düzeltmeler, oyun metin paketlerinin kullanıcı kaynaklarından işlenmesi.
- `windows/crps/release_bundle.py`: gerçek dağıtım kanıtlarının sürümlü manifesti ve hash kontrolü.
- `windows/start.py`: komut satırı ve uygulama giriş noktası; `--selfcheck-out`, `--model-selfcheck-out`, `--pipeline-selfcheck-out` gibi test yolları.
- `windows/tests/`: host/regresyon testleri. Başarı logları gerçekte yürütülen kontrolün türüne göre sınıflandırılmalı.

**Android TV:**

- `android-tv/app/src/main/java/com/crplaystationsubs/tv/MainActivity.java`: kurulum, IP, PIN, otomatik bilgisayar bulma; en son istek kazanır kuralı.
- `OverlayService.java`: Android üst katman, ağ dinleme ve altyazı gösterme yaşam döngüsü; eski bilgisayardan gelen çıktıları reddetme.
- `ApiClient.java`: Windows LAN HTTP eşleştirme/olay okuma/ACK.
- `LanDiscovery.java`: aynı LAN'da UDP üzerinden Windows bilgisayarını bulma.
- `SetupRequestGuard.java`: eşleştirme/keşif isteği kuşak koruması; eski yanıtın yeni ayarları ezmesini önler.
- `NetworkListenerSupervisor.java`: eski ağ dinleyicilerini emekliye ayırma ve yeni bağlantıya kontrollü geçiş.
- `CaptionOrderGuard.java`, `CaptionPresentationClock.java`, `LatestCaptionUiBuffer.java`: olay sırası, zamanlama, yeni kuyruk/eski ekran görevi yarışları.
- `HdmiOverlayProbe.java`, `HdmiEvidence.java`: TV'de ağdan bağımsız 60 saniyelik HDMI görünürlük testi için hazırlık; **host kanıtı fiziksel görüntü kanıtı değildir**.
- `android-tv/app/src/main/AndroidManifest.xml`, `android-tv/app/build.gradle`: Android 9 uyum ve gerçek APK derlemesi için temel yapı; son sürüm `versionCode 35`, `versionName '0.35.0-dev'`, `minSdk 26`, `targetSdk 32`, `compileSdk 35`.

**Derleme ve doğrulama:**

- `BUILD_WINDOWS.cmd`: Windows 11'de gerçek model kurulumunu, Windows EXE'yi ve Android APK'yı derlemeye giriş.
- `scripts/prepare_and_build_windows.ps1`: tek komut derleme, model/inference kabulü, APK imzası ve sürüm/manifest doğrulaması.
- `scripts/build_release_windows.ps1`: Windows EXE/PyInstaller, paketlenmiş model, OCR bileşenleri, binary selftest ve bütünlük denetimi.
- `scripts/build_tv_windows.ps1` + `scripts/prepare_android_sdk_windows.ps1`: Android SDK/Gradle derleme (Windows üzerinden, WSL olmadan).
- `windows/setup_model_windows.ps1`, `windows/setup_model_windows.bat`: resmî model kurulum akışı.
- `TV_LAN_SETUP.cmd`, `scripts/configure_tv_firewall_windows.ps1`: isteğe bağlı Windows Private LAN TCP/UDP güvenlik duvarı izni; otomatik habersiz açılmaz.
- `RUN_REAL_VIDEO_TEST.cmd`: gerçek Windows görüntü yolu kabul hazırlığı.
- `VERIFY_RELEASE_WINDOWS.cmd`, `windows/verify_release.py`: derlenmiş paketin gerçek dosya/kanıt/bütünlük kontrolü.
- `scripts/run_python_bounded.py`: tam Python regresyonu; gruplar ve sonuçlar `docs/test-output` altına yazılır.
- `scripts/run_java_host_checks.sh`, `scripts/compile_tv_android_stubs.py`: Java host testleri ve Android kaynaklarının sahte API sınıflarıyla derlenmesi; **APK değildir**.

---

## 3. GERÇEK ÇALIŞMA MİMARİSİ

**Öngörülen akış:**

`PS5 oynanışı (HDMI TV'de normal çalışır)`  
`→ Windows'ta görünür PS Remote Play oyun görüntüsü`  
`→ FFmpeg/PIL ekran veya pencere kare yakalama`  
`→ Tesseract İngilizce metin OCR`  
`→ Canonical/tekrar kontrolü, konuşma seq/generation ve zaman damgası`  
`→ Öncelik sırasıyla kayıtlı kullanıcı düzeltmesi / yetkili oyun paketi / SQLite hafıza / gerçek yerel MarianMT`  
`→ Windows CaptionEngine latest-only gösterim olayı`  
`→ eşleştirilmiş Android TV'ye özel LAN HTTP (varsayılan TCP 8787)`  
`→ Android TV OverlayService, kalan ömrü kadar Türkçe gösterim`.

**Keşif:** UDP 8788; TV yalnız IP/port öğrenir. PIN/erişim tokeni UDP'de paylaşılmaz. Sonrasında Windows'ta gösterilen **6 haneli tek kullanımlık PIN** ile eşleştirme yapılır. HTTP özel yerel ağ içindir, şifreli değildir; WAN'a/port yönlendirmesine açma. PC/TV aynı güvenilir ev ağı olmalı.

**Zamanlama ilkesi:** Yeni konuşma geldiğinde eski altyazı temizlenir; daha eski `source_seq` veya `session` sonucu yenisinin üzerine yazamaz. Eskimiş OCR, soğuk SQLite, model çıktısı, LAN ACK, HTTP yanıtı ve TV ekran kuyruğu geçersiz olmalı. Bir testte iki cümlenin 250 ms arayla sunulması, gerçek uçtan uca 250 ms çeviri garantisi anlamına gelmez.

---

## 4. v0.35'E KADAR YAPILMIŞ VE KORUNMASI GEREKEN ÇALIŞMALAR

Önceden çalışan işlevleri söküp yeniden icat etme:

- Windows OCR/capture, FFmpeg video/virtual-cam, görünür Remote Play pencere kimlik denetimi, başka pencere üstüne geldiğinde OCR'ı durdurup geri görünür olunca sürdürme.
- Geciken/stale kareyi reddetme, tek sayılı crop boyutlarına `exact=1`, son kareye zaman damgası, sınırlı video kaynağı yeniden bağlanma.
- CaptionEngine'de yeni konuşmayı önceleyen kuyruk, CPU'nun eski cümle için boşa meşgul edilmemesi, SQLite soğuk okumasının OCR thread'ini engellememesi, eski sorgu dönünce MarianMT çağrısını iptal edebilme.
- Kayıtlı Türkçe kullanıcı düzeltmeleri ve yetkili oyun metin paketlerinin önceliği; sözlük/bellek ve gerçek nöral model ayrımı.
- PIN/HTTP LAN protokolü, son gösterim olayı, reset/heartbeat/CLEAR, token ile yetkilendirme, geç kalan veya artık geçerli olmayan gösterimin ACK'ini reddetme.
- v0.32'de eklenen gerçek EXE için MarianMT→CaptionEngine→localhost LAN kabul geçidi. Fixture ile geçen testi gerçek nöral çıktı saymama.
- v0.33 Windows UDP keşfi ve TV otomatik bulma; gizli tokenı keşif paketine koymama; özel port ve firewall yapılandırmasını gözetme; elle IP fallback.
- v0.34 Android'de yeni Windows host/port/token ile bağlantı değişince eski dinleyici ve ACK'i emekliye ayırma, ekran kuyruğunu yenileme, eski HTTP cevabının yeni altyazıyı bozmaması, iki overlay oluşmasını önleme.
- **v0.35'teki son değişiklik:** Android `SetupRequestGuard` ile otomatik keşif/PIN isteklerinde yalnız son geçerli istek sonuç üretir. Kullanıcı IP/port/PIN düzenleyince eski sonuçlar geçersizdir. Gecikmiş birinci bilgisayar yanıtı ikinci bilgisayarı ezemez; başarılı PIN temizlenir; zaten açık overlay yeni bağlantıya geçer, kapalı overlay kendiliğinden açılmaz.
- Windows model ağırlıklarının sürümü ve SHA-256 denetimi; taşınabilir model manifesti, kullanıcıya ait özel model yolu ile varsayılan modelin ayrımı, kullanıcı tercihi `memory` korunması, build kabulünün kullanıcı profilinden bağımsız yürütülmesi.
- Gerçek test/sahte test ayrımı, MIT ve model/araç lisans bildirimi, orijinal kaynak kod. Önceki ZIP dosyalarının tümünü koru.

---

## 5. GERÇEK ENGELLER — KESİNLİKLE BİTTİ DEME

**v0.35'te aşağıdaki kanıtlar YOK:**

| Ürünün zorunlu parçası | Gerçek durum |
|---|---|
| Resmî pretrained MarianMT'nin gerçek İngilizce→Türkçe çıkarımı | **Başarılı gerçek çalıştırma kanıtı yok**. Model ağırlıkları ve CT2 runtime önceki Linux ortamında yoktu. |
| Windows 11'de gerçek PyInstaller `.exe` | **Derlenmiş ve çalıştırılmış EXE yok**. `.pyz` Python başlatıcısı EXE değildir. |
| Android SDK/Gradle ile kurulabilir `.apk` | **Gerçek APK yok**. Java host stub compile, Android APK build değildir. |
| Windows'ta gerçek PS5 Remote Play oyun kareleri | **Fiziksel kabul yapılmadı**. Görünür pencere OCR yolu var; native bağımsız PS5 video alıcısı yok. |
| ONVO Android 9'da APK kurulumu, overlay izinleri, gerçek altyazı görünürlüğü | **Donanım kabulü yok**. HDMI üstü overlay için fiziksel test şart. |
| PS5 HDMI oynanış + Windows Remote Play eşzamanlı deneyim | **Kanıtlanmadı**. PS5 oturum politikası ve TV HDMI yolu sınanmalı. |
| Gerçek oyunda p50/p95 uçtan uca gecikme ve diyalog kaçırma oranı | **Kanıtlanmadı**. Host sentetik testleri yeterli değil. |

**Bu eksiklerin tamamını sıfırdan başlamış sanma; kaynak altyapısı ve testler mevcut. Fakat son ürün kabul oranlarını 0'dan artırmadan önce gerçek kanıt üret.**

### Sabit resmî model kaynağı

`Helsinki-NLP/opus-mt-tc-big-en-tr`, sabit revizyon:
`cba33a6f3befae9c71e6fd87528c0eb3c8a464e6`.

Kaynakta `windows/prepare_offline_model.py` sabit `model.safetensors` SHA-256 değerini tanımlar:
`1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1`.

Tahmini kaynak ağırlık boyutu ~470 MB; indirme/dönüşüm ilk kurulumda yapılır. **İnternetten modelin adı bulmak veya gerçek olmayan model dosyası üretmek, nöral EN→TR başarı kanıtı değildir.** Gerçek safetensors dosyasını sabit revizyondan indir, SHA doğrula, CTranslate2'ye dönüştür, gerçek İngilizce iki cümleyi Türkçeye çevirip sonuçları ve yükleme süresini ölç. Lisans bildirimi CC-BY-4.0 için doğru kaynağı koru. Gerçek ağırlık/model yokken yüzdeyi artırma veya sahte inference gösterme.

### Harici fiziksel riskler

- Android/ONVO firmware HDMI girişinde overlay'i engelliyorsa kaynak kodla bu sınır aşılamayabilir.
- Windows Remote Play penceresi PS5 HDMI oyununun eşzamanlı akışına gerçekten izin vermeyebilir.
- Bu iki engeli **ürün mimarisinin kırmızı kabul kapıları** say. Kullanıcıyı günlerce kozmetik düzenlemelerle oyalayıp en sonda fark etme.

---

## 6. SON KAYITLI MODÜL DURUMU VE YÜZDELİKLER

**Bunlar v0.35 teslim raporundaki öznel _kaynak olgunluğu_ tahminleridir; ürünün bitme yüzdeleri değildir.**

| Modül | v0.34 | v0.35 |
|---|---:|---:|
| Windows UI / paketleme | %97 | **%97** |
| Diyalog sıralama / zamanlama | %99 | **%99** |
| Windows–TV LAN | %99 | **%99** |
| OCR / görüntü yakalama | %99 | **%99** |
| Çevrimdışı model entegrasyon altyapısı | %95 | **%95** |
| Android TV kaynakları / eşleştirme | %85 | **%87** |
| Gerçek bağımsız PS5 oturumu | %0 | **%0** |
| Gerçek MarianMT EN→TR kabulü | %0 | **%0** |
| Gerçek Windows EXE / Android APK kabulü | %0 | **%0** |

Kaynak kod olgunluğu %99 olsa bile gerçek çalıştırma başarısı %0 kalabilir. Yeni sohbette bu ayrımı koru. Sadece test sayısı artınca yüzde yükseltme. Her güncellemede **önceki ve yeni oranları**, hangi gerçek kabulün açıldığını veya neden kapalı kaldığını yaz. Genel ürün yüzdesi için anlamlı kanıt yoksa toplam oran uydurma.

---

## 7. YENİ SOHBETTE İLK YAPILACAK İŞLER — GERÇEK ÜRÜN ÖNCELİĞİ

**A. Hızlı baz kontrol (yeniden başlama değil):** ZIP'i aç, 727 giriş ve `__version__ = '0.35.0-dev'` doğrula; SHA manifestini kontrol et. İlgili raporları oku; testin tamamını gerektiğinde tekrar koş. Araç ve derleyici envanterini çıkar: Windows/Python, gerçek `ctranslate2`, `transformers`, `torch`, `tesseract`, FFmpeg, JDK, Android SDK/Gradle, gerçek model dosyası var mı? **Mevcut araçları kontrol etmeden bunlar kesinlikle yok/var deme.**

**B. Önce en kritik fiziksel/üretim kabulü planla:** Windows ve ONVO cihaz erişimi varsa ONVO 60 saniyelik HDMI overlay probe'u gerçek HDMI girişinde **erken** doğrula; Remote Play ile PS5 HDMI oyununun birlikte çalışıp çalışmadığını gözlemle. Cihaza erişimin yoksa yapılmadı olarak raporla; ancak araçlarla çözülebilen derleme ve model adımlarından vazgeçme. Kullanıcının cihazını sürekli USB tak-çıkar denemeleriyle yorma.

**C. Gerçek MarianMT'yi bitir:** `windows/prepare_offline_model.py`, `windows/crps/translation.py`, `windows/crps/model_bundle.py` dosyalarında gerçek kaynak, tokenizasyon ve CT2 bağımlılık yolunu denetle. Modeli indirilebiliyorsa gerçekten indir (ağırlık SHA doğrulaması); int8 dönüştür; iki cümleli gerçek smoke; başka PC'ye taşınabilir pakette gerçek inference. CPU'da çalışabilir olması temel kabul; CUDA şart koşma. İndirme mümkün değilse yalnız DNS/paket engelini söyle, sahte ağırlık üretme.

**D. Gerçek Windows EXE'yi oluştur ve doğrula:** Windows 11 erişimin varsa tek ana giriş `BUILD_WINDOWS.cmd`. Kurulumda Python 3.11/3.12, JDK 17/21, FFmpeg, Tesseract İngilizce modeli, SDK ve lisansları göz önünde bulundur; WSL/Ubuntu yok. `scripts/prepare_and_build_windows.ps1` ile gerçek EXE ve APK kapılarını denetle. `CrPlaystationSubs.exe` dosyası ve `NEURAL_BINARY_SELFTEST.json`/`PIPELINE_BINARY_SELFTEST.json`/SHA çıktısı gerçek fiziksel dosyalar olarak bulunmadan native başarı yazma. Klasik derleme veya `pyz` smoke yeterli değil.

**E. Gerçek Android APK:** Android SDK 35 + build-tools 35, Java 17 ile `scripts/build_tv_windows.ps1`; gerçek `apksigner`/manifest/minSdk/package kimliği denetimi. ONVO Android 9'a kurulabilir imzalı APK. Android TV izin istekleri uygulama içinden yapılmalı; ONVO menülerinde “Özel uygulama erişimi / Gelişmiş” bulunmayabilir. Onay ve overlay katmanı fiziksel ekranda görülmeli.

**F. Bütün zinciri oyunda doğrula:** PS5 oynanırken Remote Play görüntüsünü Windows'ta yakala; gerçek Tesseract OCR + gerçek MarianMT + LAN + ONVO overlay; birkaç kısa ve art arda gelen cümlede “eski altyazı üstüne yazma / kaybolma / gecikme” sınaması yap; p50/p95 gecikme ve kaçırma sayısını ölç. “LAN ACK” tek başına fiziksel HDMI görüntüsü değildir.

**G. Kaynak iyileştirmesi gerekiyorsa, doğrudan bu hedefleri engelleyenler:** gerçek HTTP/overlay yaşam döngüsü, model bağımlılığı, Windows kurulum yolu, Android UI, performans darboğazları. Alakasız 5 test ve 3 doküman güncelleyerek başlı başına bir sürüm üretme.

---

## 8. TEST VE TESLİM EŞİKLERİ

En azından şu kanıt türlerini birbirinden ayrı tut:

**Kod/host testleri (bugüne kadar var):**

- Python: `python scripts/run_python_bounded.py`. Son v0.35 logunda **532/532, 125 modül, 42 grup, sıfır skipped**.
- Java host: `bash scripts/run_java_host_checks.sh`. Son logda **160/160**; gerçek JVM mantık kontrolleri.
- Android kaynak derleme: `python scripts/compile_tv_android_stubs.py`. Son sürümde **52 Java kaynak dosyası**; test Android API sınıfları, gerçek APK değil.
- Python portable `.pyz --selfcheck` ve Linux/Xvfb GUI: **Windows native EXE değildir**.
- Windows Python/Java localhost TCP/UDP gerçek soket kabulü: **Android fiziksel cihaz değildir**.

**Ürün kabulü için ek olarak GEREKENLER:**

- Ağırlık hash'i doğrulanmış pretrained MarianMT ile gerçek İngilizce→Türkçe örnekleri; sahte factory/fixture yok.
- Gerçek Windows 11 build makinesinde `CrPlaystationSubs.exe` dosyası, CPU tabanlı model smoke, görüntü/OCR/yerel HTTP testleri, paket manifesti, lisans dosyaları.
- İmzalı Android TV `.apk`, Android 9 kurulum/çalıştırma ve izin isteği.
- Gerçek PS5 kareleri, gerçek oyun OCR ve HDMI üstünde TV altyazısının **gözle görüldüğü** kabul.
- Yeniden başlatma, LAN kopması, ilk eşleştirme, tekrar eşleştirme, çok hızlı diyalog, düşük gecikme, model bulunamaması ve kullanıcıya açıklayıcı hata senaryoları.

**Teslim ilkesi:** ZIP içindeki her önceki dosyanın korunmasını doğrula. Kaynak `docs/SHA256SUMS.txt` manifestini yeniden üret; arşiv `testzip()` CRC ve tüm dosyaların SHA değerlerini gerçekten denetle. Çalıştırılabilir dosya üretildiğinde ayrı `CrPlaystationSubs.exe` ve `.apk` ya da onların bulunduğu **tek gerçek release paketi** ver. Üretilmemiş dosya için link uydurma.

---

## 9. KULLANICIYLA YAZIŞMA KURALLARI — ÇOK ÖNEMLİ

Kullanıcı uzun zamandır “Devam” yazmak zorunda kaldı. Yeni sohbette buna saygı göster:

- **Yanıtı ufak parçalara bölme:** Her 5–10 dakikada bir “biraz daha ilerledim, devam de” yaklaşımını kullanma. Karmaşık işte aynı tur içinde olabildiğince fazla gerçek kod/derleme/test bitir. Ara durum vermen gerekiyorsa kısa bilgi verip çalışmayı sürdür.
- **İş teslim edilmeden kendiliğinden bitirmiş gibi konuşma.** Teknik olarak bir sohbet yanıtı bittikten sonra kendiliğinden gelecekte devam edemiyorsan bunu gizleme; arka planda çalıştığını iddia etme. İçeride yapabildiğin azami bütünlüklü geliştirmeyi tamamla.
- Yeni sohbetin ilk mesajı bu prompt + ZIP ise **yeniden proje tanımı isteme**. ZIP'i inceleyip doğrudan çalışmaya başla.
- Kullanıcıya “Wsl kur, Ubuntu aç, kendi APK'nı derle” diyerek işi baştan ona yıkma; gerçekten yapabildiğin tüm geliştirme ve derlemeleri kendi araç ortamında yap. Fiziksel cihaz kabulü için gereken kullanıcı adımını en sona ve minimuma indir.
- **Puan ve yüzdeleri kaynak/test/gerçek kabul diye ayrı göster**. Gerçek model inference sıfırsa buna %100 deme; gerçekleşmemiş Windows EXE'ye %99 yazma.
- Her geliştirme tesliminde kısa ama somut bir **ilerleme tablosu** ver: eski oran → güncel oran; bu turda gerçekten hangi dosya değişti; testler, nerede koştu, mock/host/native ayrımı; kalan kritik engeller; indirilebilir tek tam ZIP.
- “Yaklaşık bir saat çalıştım” gibi saatli iddiaları ancak gerçekten ölçtüğün ve tamamladığın iş destekliyorsa kullan. Kullanıcının derdi süre sözünden ziyade sürekli kısa yanıtlar ve sıfır ilerleme.
- Kullanıcının istemediği paid API/abonelik/başka altyazı uygulaması ve başka donanım ekleme. Ürün hedefi teknik olarak imkânsız görünüyorsa kısıtı saklama, alternatifleri onay almadan uygulama.
- Olumlu sonuçla yanıltma: “Test geçti” ifadesinin tam yanında **hangi gerçek cihaz ve bağımlılığın kullanılmadığını** açıkça söyle.
- Birden fazla ayrı sürüm yerine **anlamlı geliştirme kümeleri + tek paket** tercih et.

### Her turun sonunda örnek rapor biçimi

```text
CrPlaystationSubs — v0.XX
Somut teslim: [asıl değişiklikler, gerçek binary üretildiyse dosya adı]

Modül                        Önceki  Güncel  Gerçek doğrulama
Windows kaynakları            %97      ...   ...
Diyalog sırası                 %99      ...   ...
Windows–TV LAN                 %99      ...   ...
OCR/yakalama                   %99      ...   ...
Offline model entegrasyonu     %95      ...   ...
Android TV kaynakları          %87      ...   ...
Gerçek PS5 görüntü kabulü      %0      ...   cihaz sonucu olmadan artırma
Gerçek MarianMT EN→TR         %0      ...   gerçek pretrained model olmadan artırma
Gerçek EXE/APK native kabulü   %0      ...   binary kanıtı olmadan artırma

Yapılan gerçek kod: ...
Host testleri: ...
Gerçek model inference: başarılı / başarısız / yapılmadı
Gerçek EXE: dosya yolu + smoke kanıtı / yapılmadı
Gerçek APK: dosya yolu + imza/kurulum kanıtı / yapılmadı
PS5 & ONVO HDMI: geçti / geçmedi / yapılmadı
Kalan engel: ...
Tam kaynak ZIP: ...
```

---

## 10. İLK YANITTA YAPMAN GEREKENLER

1. Yüklenen **en güncel tam kaynak ZIP'ini aç**, `README_TR.md`, `docs/STATUS_20261116_PHASE35.md`, Android v0.35 eşleştirme raporunu, kaynak kodun gerçek yöntemlerini ve build betiklerini incele.
2. Önceki yapılmış geliştirmeleri koruyarak **gerçek teslimi engelleyen en yüksek öncelikli işi seç**. Mümkünse gerçek pretrained MarianMT çıkarımını veya native EXE/APK derlemesini o turda tamamla. Ortamda araç eksikse edinme/kurulum imkânlarını dene; elde edilemiyorsa nedenini somut hata ile göster ve sıradaki gerçek engeli işle.
3. Kullanıcının bu mesaja ek olarak “Başla”, “Devam” vb. yazmasını bekleme. Sorulmuş tercihleri yeniden sorma.
4. **Kısa kısa yanıtla bırakma;** mümkün olan kapsamlı işi bu turda yap. Yeni sürüm ancak gerçek bir geliştirme ve doğrulama kümesini içeriyorsa oluştur.
5. İşi teslim ederken gerçek test/derleme başarılarını ve fiziksel cihazda henüz yapılamayanları dürüstçe ayır, tam proje ZIP'ini sun, yüzde tablosunu göster.

**SON HATIRLATMA: Kullanıcı iki haftadır aynı proje için sürekli “Devam” yazmak zorunda kaldı. Yeni sohbetin görevi bu döngüyü tekrarlamak değil, elindeki zamanı ve araçları mümkün olan en yüksek değerli gerçek üretim adımlarına kullanmaktır.**
