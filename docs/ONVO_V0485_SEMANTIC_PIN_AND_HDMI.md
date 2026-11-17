# ONVO Android 9 v0.48.5 — gerçek kumanda / LAN test ayrımı

## Önceki koşumun gerçek sonucu

GitHub Actions [43990659713](https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43990659713):
- **Android SDK ile APK derlemesi: BAŞARILI**
- **Android 9 emülatörü, DPAD_DOWN + DPAD_CENTER ile izin ve HDMI deneme katmanı: BAŞARILI**
- WindowManager TYPE_APPLICATION_OVERLAY katmanı HOME uygulamasının üzerinde piksellerle görüldü.
- 60 saniye sonra otomatik kalktı.
- **PIN/LAN kabulü: BAŞARISIZ**. Önceki test, Android klavyesi kaydırma formunu yeniden
  düzenleyince EditText alanlarını yalnız görünür sıradan ve eski ekran koordinatlarından
  bulmaya çalışıyordu. `host_field_entered=false`, `pin_field_filled=false`.

## v0.48.5 değişiklikleri

1. Android TV ana ekranındaki üç alanın ayrı erişilebilirlik adları var:
   `CRPS Windows IP address`, `CRPS Windows port`, `CRPS pairing PIN`.
   PIN değeri etiketlere / erişilebilirlik açıklamalarına yazılmıyor.
2. Emülatör testi, ekran hiyerarşisini *her klavye düzeninden sonra* yeniden okuyor ve
   klavye açıldığında gerçek hedef EditText'in odakta olduğundan emin olmadan veri yazmıyor.
3. Giriş sonrasında ilgili Android widget içeriğinin gerçekten yazıldığını doğruluyor;
   herhangi bir `adb input text` başarı kodu tek başına yeterli değil.
4. Başarısız olduğunda raporda yalnız alanın bulunması, ekran sınırları ve **metin uzunluğu**
   var. Gerçek PIN / token / kişisel host değerleri rapora yazılmıyor.
5. 6 yeni yardımcı regresyon testi eklendi; Android API 28 emülatörde PIN/LAN
   kabulünün gerçek koşması ayrıca zorunlu.

## Kanıt ve sınırlar

Kaynak testleri, Android Java stub derlemesi, gerçek Android APK derlemesi, gerçek
Android 9 HDMI/remote kabulü ve gerçek Android 9 PIN/LAN kabulü **farklı kanıtlardır**.
Hiçbiri fiziksel ONVO TV'nin harici HDMI girişini veya PS5 Remote Play eşzamanlı
oyununu kanıtlamaz.

Gerçek ONVO'ya yeni APK kurdurmak için sürümün hem dokunmasız HDMI/izin testi
hem de LAN form/eşleştirme/emülatör altyazı zincirini geçmesi beklenmelidir.
