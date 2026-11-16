# CrPlaystationSubs 0.42.0-dev — 16 Kasım 2026

> **Kaynak geliştirme teslimidir, bitmiş kurulum paketi değildir.** Pretrained MarianMT ile gerçek Türkçe çeviri, Windows 11 EXE, Gradle SDK APK ve fiziksel ONVO HDMI testi bu ortamda başarıyla tamamlanamadı.

## Doğrudan ürün davranışındaki değişiklikler

1. `android-tv/.../TvRuntimeDiagnostics.java` — Başlatma isteğini başarı kabul etmez. Gerçek pencere ekleme, son yetkili Windows HTTP yanıtı ve Android TextView'e gerçekten iletilen altyazı üç farklı aşamadır; 40 s/10 dk geçerlilik pencereleri ile eski veri yeniyi kanıtlamaz. Fiziksel HDMI görünürlüğü bunlardan bağımsızdır.
2. `android-tv/.../OverlayService.java` — `wm.addView` başarılı olduğunda pencere oluşturma kaydı, başarılı gerçek HTTP cevaplarında LAN kaydı, görünür TextView gösteriminden sonra altyazı teslimi kaydı tutulur. Eşleştirme yenilenince eski PC'nin tanı zamanı temizlenir; servis yok edilince pencere kaydı silinir.
3. `android-tv/.../MainActivity.java` — `Gerçek bağlantı durumunu yenile` ekranı, `onResume` ile HDMI gözlemi/durum yenileme ve yanıltıcı `servis çalışıyor` mesajının kaldırılması. Üç ayrı teknik aşama fiziksel HDMI testiyle karıştırılmaz.
4. `android-tv/.../SetupRequestGuard.java` — Eski Windows PC'den yavaş dönen konuşma geçmişi yanıtı, yeni PIN eşleştirmesi, adres düzenleme ve Activity kapanışı sonrası gösterilemez. Güncel SharedPreferences'taki host/port/token tekrar karşılaştırılır.
5. `scripts/run_java_host_checks.sh`, `scripts/compile_tv_android_stubs.py`, `android-tv/tests/jvm/` — Yeni durum ve yarış kontrolleri. Host JVM ve test API sınıflarıyla derleme gerçek Android SDK değildir.

## Gerçek ürün kabulü — devam eden engeller

- **Gerçek pretrained MarianMT CPU EN→TR: %0.** Resmî checkpoint yüklenemedi; ağırlık ve `ctranslate2` ortamda bulunmuyor. HG model sunucusuna erişim DNS engeli veriyor. Sentetik çeviri raporlanmadı.
- **Windows EXE: %0 native kabul.** Ortam Linux; Windows 11 PyInstaller exe test edilmedi.
- **Android APK: %0 native kabul.** SDK Platform 35, Gradle ve apksigner mevcut değil. 53 Java kaynak dosyasının stub compile başarısı bir APK sayılmaz.
- **PS5 + ONVO HDMI: %0 fiziksel kabul.** Donanım yok. TV'nin Android overlay'ini doğrudan HDMI girişinin üstünde gösterdiği kanıtlanamadı. PS5 Remote Play/HDMI eşzamanlılığı da doğrulanmadı.

## Önceki → güncel kaynak olgunluğu (ürünün tamamlanma oranı değildir)

| Modül | 0.41 | 0.42 |
|---|---:|---:|
| Windows UI / derleme kaynakları | %98 | %98 |
| Diyalog sırası / zamanlama | %99 | %99 |
| Windows–TV LAN kaynakları | %99 | %99 |
| OCR / yakalama kaynakları | %99 | %99 |
| MarianMT entegrasyon kaynakları | %98 | %98 |
| Android TV kaynakları | %91 | %92 |
| Gerçek bağımsız PS5 protokol alıcısı | %0 | %0 |
| Gerçek MarianMT çıkarımı | %0 | %0 |
| Gerçek Windows EXE / Android APK native kabulü | %0 | %0 |

## Test türleri

`docs/TEST_REPORT_20261116_PHASE42_*` dosyalarına bak. Java JVM testleri gerçek Java mantığıdır; Android cihaz testi değildir. Python host testleri bağımsızdır; gerçek model ağırlıkları kullanılmadı. HDMI gözlemi yoktur.

## Bu turda yürütülen testlerin sonucu

| Test | Sonuç | Sınır |
|---|---|---|
| Python tam regresyon | 575/575; 138 modül, 46 grup, atlanan 0 | Linux host, pretrained Marian ağırlığı kullanılmadı |
| TV Java JVM kontrolleri | 184/184 assertion | Gerçek Java, Android cihaz değil |
| Android Java kaynak sözdizimi | 53 dosya test stub derlemesi | Android SDK/Gradle/APK değil |
| HDMI / ONVO üzerinde altyazı görünürlüğü | Yapılmadı | Fiziksel test şart |
| Gerçek CPU nöral EN→TR | Yapılmadı | Ağırlık ve CT2 erişimi yok |
| Windows exe / Android apk | Üretilemedi | Native araçlar mevcut değil |

İlk tam regresyon denemesi LAN grubu sırasında test aracının dış zaman sınırı yüzünden durdu. Sorunlu grup ayrıca 11/11 geçti; ikinci tam koşum 46/46 grupla başarılı tamamlandı. Bkz. `docs/test-output/summary.json` ve `TEST_REPORT_20261116_PHASE42_*`.
