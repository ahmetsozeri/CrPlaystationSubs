# CrPlaystationSubs 0.35.0-dev — 16 Kasım 2026

**Durum: Tam kaynak paketi, bitmiş ürün DEĞİL.** Önceki v0.34.0-dev paketindeki
tüm dosyalar ve kararlar korunmuştur. WSL/Ubuntu veya bir abonelik gerektiren
yeni teknoloji eklenmemiştir. Masaüstü Windows 11 + ONVO Android 9 mimarisi
aynı kalır. Harici bir altyazı uygulamasının kodu/görseli/markası
kullanılmamıştır.

## Bu turda yapılan somut çalışma

- Android TV otomatik Windows keşfi ve PIN eşleştirme istekleri için **nesil
  numarasıyla yarış kontrolü** eklendi. En son geçerli isteğin sonucu dışında
  hiçbir gecikmiş ağ sonucu kurulum ekranına veya ayarlara yazılmaz.
- IP/port/PIN değişiklikleri önceki geç kalmış istekleri iptal eder.
  İki bilgisayar art arda eşleştirildiğinde gecikmiş ilk bilgisayarın
  başarılı HTTP cevabı ikinci bilgisayarın anahtarını ezemez.
- Anahtar yazma yalnız Android ana UI iş parçacığında, alanlar ve istek
  kuşağı doğrulandıktan sonra yapılır. Kullanılmış PIN alanı temizlenir.
- TV altyazı katmanı zaten çalışıyorsa yeni bilgisayarla başarılı PIN
  eşleştirmesi dinleyiciyi otomatik yeni IP/token'a geçirir; katman kapalıysa
  kullanıcı izni olmadan açılmaz. v0.34'teki eski yanıt/ACK/kuyruk güvenliği
  korunur.
- `MainActivity` kapanınca bekleyen tüm kurulum istekleri geçersizleşir.

## Host doğrulama

| Kontrol | Gerçek sonuç | Önemli sınır |
|---|---|---|
| Python regresyonu | **532/532**, 125 modül, 42 grup, sıfır atlama | Python üretim kodu + host test/fixture |
| Java host testleri | **160/160** | Gerçek JVM; Android işletim sistemi değil |
| Android kaynak derleme | **52 Java dosyası** | Test Android API sınıfları; gerçek APK değil |
| Yeni iki-PC HTTP PIN yarışı | **6/6**, localhost TCP | Gerçek ağ I/O ve Java thread, fiziksel ONVO değil |
| Yeni kurulum isteği durum kontrolleri | **13/13** Java + 3 Python | Ekran/niyet eşleşmesini doğrular |
| Python `.pyz` başlatıcı | 0.35.0-dev selfcheck + Xvfb GUI smoke | Native Windows EXE değil |

Detaylar: `docs/TV_PAIRING_REQUEST_GUARD_V35.md`,
`docs/JAVA_HOST_TESTS_V35.log`, `docs/ANDROID_STUB_COMPILE_V35.log`,
`docs/test-output/summary.json`, `docs/test-output/batch-01.log`–`batch-42.log`.

## Kaynak modüllerinin önceki / şimdiki öznel tahmini

| Modül | v0.34 | v0.35 |
|---|---:|---:|
| Windows UI / paketleme | %97 | %97 |
| Diyalog sıralama ve zamanlama | %99 | %99 |
| Windows–TV LAN | %99 | %99 |
| OCR / görüntü yakalama | %99 | %99 |
| Çevrimdışı model entegrasyon altyapısı | %95 | %95 |
| Android TV kaynakları / eşleştirme | %85 | **%87** |
| Gerçek bağımsız PS5 bağlantısı | %0 | %0 |
| Gerçek pretrained MarianMT EN→TR kabulü | %0 | %0 |
| Gerçek native Windows EXE / Android APK kabulü | %0 | %0 |

Bunlar **kaynak kod olgunluğu tahminidir, bitmiş ürün yüzdesi değildir**.

## Ürün tamamlanmadan kapanması gereken gerçek engeller

1. İndirilen lisanslı ve sabit revizyonlu MarianMT ağırlıklarıyla gerçek
   İngilizce→Türkçe çıkarım; bu ortamda `ctranslate2` ve ağırlıklar yoktur.
2. Windows 11 üzerinde gerçek, paketli modeli yükleyen PyInstaller EXE;
   Windows build / EXE semantic + LAN selftest sonuçları bu ortamda yoktur.
3. Android SDK ile gerçek APK üretimi, ONVO Android 9 cihazında kurulum.
4. TV'nin **HDMI girişinde** Android overlay'i gerçekten gösterebildiğinin
   fiziksel gözlemle doğrulanması. Bazı TV yazılımları HDMI üstünde bu tür
   Android katmanlarını engelleyebilir.
5. PS5 görüntüsünü görünür Remote Play penceresinden gerçek oyun sırasında
   alma, OCR→MarianMT→LAN→TV gecikme ölçümü. Projede bağımsız native PS5
   Remote Play video alıcısı henüz yoktur.

Windows `BUILD_WINDOWS.cmd` gerçek bağımlılıkları edinip Windows/Android
native derleme adımlarını başlatmak üzere hazırlanmıştır, fakat bu oturumda
Windows ortamında çalıştırılmamıştır. Bu kaynak ZIP içinde **EXE, APK veya
pretrained model ağırlığı bulunmaz**. Ürünün bittiği iddia edilmemelidir.
