# CrPlaystationSubs 0.45.0-dev — cihazsız kabul raporu (16.11.2026)

Bu kaynak sürümü gerçek cihaz desteğini otomatik olarak kanıtlamaz. Önceki
v0.44 Windows EXE+MarianMT ve Android 9 APK/ACK sonuçları
[gerçek native raporda](PRE_DEVICE_NATIVE_ACCEPTANCE_20261116.md) kayıtlıdır.

## Somut düzeltmeler

1. v0.44 sonrası başarısız ek emülatör koşumu (43915178734) APK çökmesi
   değildir: test kabuğu `exported=false` özel foreground servisine dışarıdan
   erişmeye çalışmış; Android 9 güvenli biçimde reddetmiştir. v0.45 smoke,
   bu reddi doğrular ve HDMI testini yalnız uygulamanın kendi düğmesiyle açar.
2. Test katmanının WindowManager üzerinden gerçekten görünmesi ve 60 saniye
   dolunca otomatik kalkması doğrulanır. Kalıcı test yazısı başarı sayılmaz.
3. Android 9 gerçek PIN eşleştirme ve altyazı ACK'i aynı emülatör oturumunda
   denenir; Windows gerçek GUI ile aynı native build'in artefaktı kullanılır.
4. Video dosyası oynatma kabulünde önceki 1900 ms yerine canlı 1600 ms
   CaptionEngine deadline uygulanır; `live_caption_deadline_ms` raporlanır.
5. Android SDK 35'te `sdkVersion` veya `minSdkVersion` adları desteklenir;
   minSdk 26 ve targetSdk 32 doğrulaması kesinlikle gevşetilmez.

## Gerçek test ve engeller

- Yerel Python tam regresyonu: **610/610**, 48 test grubu, hata 0.
- Java/JVM mantık testleri: **184/184**.
- Android Java API stub derlemesi: **53/53 kaynak**.
- Bu testlerin hiçbiri doğrudan ONVO HDMI görüntüsü veya gerçek PS5 oturumu değildir.
- Native v0.45 derleme/Android emülatör 60 saniye kapanma testi GitHub CI
  sonucuyla ayrıca doğrulanmalıdır. Çalıştırılmadan başarı raporlanmamalıdır.

## Önceki → güncel kaynak olgunluğu (ürün tamamlanma yüzdesi değildir)

| Modül | v0.44 | v0.45 |
|---|---:|---:|
| Windows UI/paketleme kaynakları | %98 | %98 |
| Diyalog sıralama/zamanlama | %99 | %99 |
| Windows–TV LAN kaynakları | %99 | %99 |
| OCR/capture kaynakları | %99 | %99 |
| MarianMT kaynak entegrasyonu | %98 | %98 |
| Android TV kaynakları | %92 | %93 |
| Gerçek pretrained MarianMT Windows CI | kabul edildi | değişmedi |
| Gerçek EXE/APK native CI | kabul edildi | yeni derleme bekleniyor |
| ONVO HDMI harici giriş / PS5 eşzamanlılığı | %0 | %0 |

Fiziksel ONVO OV50352 HDMI girişinin Android uygulama katmanıyla gerçekten
birleşmesi ve PS5 HDMI oynanışı sırasında Remote Play kullanımı hâlâ
donanım testine ihtiyaç duyar. Model ve Windows/Android CI başarıları bunu
garanti etmez. Sık USB takma/çıkarma veya yeni donanım istenmez.
