# v0.38 — MarianMT kaynak lisansı ve gerçek APK derleme korumaları

## Gerçek resmi model kanıtı

- Sabit upstream kaynak `Helsinki-NLP/opus-mt-tc-big-en-tr`, revizyon
  `cba33a6f3befae9c71e6fd87528c0eb3c8a464e6`, resmi ağırlık SHA
  `1aef659a05bfdd53982dab02959529b802fdc898af2fcc9080530c05097b75a1`.
- Model kurucu `--source` kullanılırken upstream SHA doğrulanmadan
  `CC-BY-4.0`, `Helsinki-NLP / OPUS-MT` kaynak kimliği yazılmaz. Farklı model
  kullanıcıya ait yerel deneme olarak kalabilir, ancak resmi kaynakmış gibi
  yeniden dağıtım paketine dahil edilemez.
- `.previous` yedeği kesintiden sonra geri getirilir; fakat resmî kaynak
  kanıtı olmayan yedek, üretim paketlemesine geçmek için yeniden doğrulanmalıdır.
- `bundle_model_windows.py` doğrulanmış kaynak meta bilgisini arar; eski v0.37
  belirsiz kayıtları ve resmî olmayan yerel SafeTensors reddedilir.
- Portable EXE tarafındaki model manifesti de eski belirsiz kaynak kaydını
  reddeder. SHA manifestinin tutarlı olması başlı başına orijinal modelin
  kanıtı değildir; kurulum sırasında gerçek upstream SHA kontrolü gereklidir.
- Kurulum sırasında dosya SHA doğrulaması **gerçek cihazda yapıldığında** ve
  modelin gerçek MarianMT çıkarımı başarılı olduğunda üretim kabulü ilerler.
  Bu oturumda hiçbir pretrained model dosyası olmadığından o kabul yapılmadı.

## Native APK kapısı

- Android 9 TV için `minSdk 26`, `targetSdk 32`, `compileSdk 35` korunur.
- Android SDK, Gradle 8.7/AGP 8.6.1 ve JDK 17/21 ile Windows gerçek APK
  derlendiğinde `apksigner verify` başarısı zorunludur.
- `aapt2 dump badging` ile gerçek APK'nın package, SDK ve sürüm bilgisi
  `android-tv/app/build.gradle` ile eşleşmelidir.
- Yanlış imza/kimlik/sürüm olan APK `release` hedef klasörüne kopyalanmaz.
- Bu ortamda Android SDK yoktur. Kaynakta denetim bulunduğu için APK var
  veya ONVO Android 9'a kuruldu denilemez. HDMI üzerine gerçek overlay ancak
  fiziksel ONVO/PS5 denemesiyle doğrulanabilir.
