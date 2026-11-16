# ONVO TV — eşleştirme isteği yarışları / v0.35.0-dev

## Üretim kodunda giderilen hata

**Önceki durumda:** `MainActivity.pair()` her düğme basışında bağımsız arka
plan iş parçacığı başlatıp HTTP PIN eşleştirmesi tamamlanınca doğrudan
`SharedPreferences` içine Windows IP/port ve oturum anahtarını yazıyordu.
A bilgisayarının HTTP cevabı gecikmişken B bilgisayarıyla başarılı yeni
bir eşleştirme yapılırsa A'nın sonraki cevabı B'yi ezebiliyordu.
`discoverWindows()` benzer şekilde kullanıcı elle IP seçtikten sonra bile
eski UDP keşfinin sonucuyla alanları değiştirebiliyordu.

## Yeni davranış

1. `SetupRequestGuard` keşif ve PIN eşleştirmesi için bağımsız artan kuşak
   numarası üretir. Yeni PIN denemesi eski keşfi; yeni keşif de eski PIN
   isteğini anında geçersizleştirir.
2. IP/port alanlarını elle düzenlemek hem keşif hem PIN denemelerini,
   altı haneli PIN'i düzenlemek geçerli PIN denemesini geçersizleştirir.
3. İstek geri döndüğünde Android ana UI iş parçacığı, **hem kuşağın güncel
   olduğunu hem IP/port/PIN alanlarının istekle eşleştiğini** denetler.
   Anahtar yalnız bu kontrolden sonra `SharedPreferences` içine kaydedilir.
   Başarılı eşleştirme PIN alanını siler.
4. `onDestroy()` bütün bekleyen istekleri geçersizleştirir. Eski Activity'nin
   yanıtı yeni ekrandaki veriyi değiştiremez.
5. TV altyazı katmanı zaten çalışıyorsa yeni eşleştirme sırasında servis
   yeniden başlatılarak `NetworkListenerSupervisor`'ın daha önceki v0.34'te
   eklenen eski dinleyiciyi emekliye ayırma/kuyruk yenileme yolu kullanılır.
   Katman kapalıysa eşleştirme onu kullanıcıdan habersiz açmaz.

## Gerçek test kanıtı ve sınır

- `SetupRequestGuardTest.java`: **13/13** JVM testi; iptal, elle düzenleme,
  eski isteğin geç dönmesi ve Activity kapanması.
- `PairedRequestRaceWireTest.java`: **6/6** JVM testi; 2 gerçek localhost
  HTTP sunucusundan PIN cevapları kasıtlı olarak ters sırayla alınmıştır,
  yalnız yeni bilgisayarın anahtarı korunmuştur.
- `test_tv_setup_request_v35.py`: 3 Python kaynak entegrasyon testi. Üretim
  `MainActivity` ve `OverlayService` kodunun doğru kontrolü kullandığını doğrular.
- Toplam host regresyonları: **532/532 Python**, **160/160 JVM**; **52 Android
  Java kaynağı** test Android API sınıflarıyla derlenmiştir.

**Sınır:** JVM Android 9 değildir; localhost Windows/ONVO gerçek ağı değildir.
Bu düzeltme bağımsız PS5 görüntü alıcısı, gerçek MarianMT EN→TR, Windows
EXE, Android TV APK veya HDMI üst katmanının fiziksel kabulünü sağlamaz.
