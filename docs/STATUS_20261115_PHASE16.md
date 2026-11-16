# CrPlaystationSubs 0.16.0-dev — somut kaynak geliştirme ve kabul raporu

**Tarih:** 15 Kasım 2026. **Temel:** `CrPlaystationSubs_0.15.0-dev_TAM_KAYNAK_20261115.zip`.

**Ürün teslim durumu:** Tam kaynak kodu geliştirme sürümü. Windows native EXE, Android TV APK, gerçek PS5 Remote Play oturumu, gerçek MarianMT/Qwen EN→TR çıkarımı veya fiziksel ONVO HDMI overlay kabulü bu ortamda **yapılmadı**. Android/JVM testlerini donanım testi diye sunma.

## Gerçek kaynak kod değişiklikleri

1. **`windows/crps/lan.py`:** LAN eşleştirmesi artık 4 aktif token'la sınırlıdır. Eşleştirmeden sonraki 24 saatte token sonlanır; eski token'lar ve 60 saniyelik eski PIN deneme kaydı temizlenir. Giriş sınırlama belleği en fazla 128 IP tutar. Gerçek loopback HTTP'de token süresi dolunca HTTP 401 doğrulandı. 8 eşzamanlı long-poll sonrası dokuzuncu istek hemen HTTP 503 döner; gerçek dokuz HTTP isteğiyle doğrulandı. Önceden eşleştirilmiş TV, aynı Windows işlemi içinde Stop/Start sonrasında süresi dolmamış token'ı kullanabilir.
2. **`android-tv/.../NetworkListenerSupervisor.java` + `OverlayService.java`:** TV'nin LAN thread'i terminal hatayla çıkarsa eski Thread nesnesinin yeni Başlat'ı engellemesi düzeltildi. Aynı anda bir okuyucu, doğru durdurma/yeniden başlatma davranışı. **15 JVM kontrolü** geçirildi; gerçek Android 9 servis yaşam döngüsü doğrulanmadı.
3. **`MainActivity.java`, `OverlayService.java`:** Android TV, token iptal edilirse veya süresi dolarsa tekrar PIN istemesinin nedenini gösterebiliyor; yeni PIN kaydı bu uyarıyı kaldırıyor.
4. **`HdmiEvidence.java` + `MainActivity.java`:** 60 saniyelik HDMI testinden sonra kullanıcı TV'den açıkça **GÖRDÜM / GÖRMEDİM** sonucunu saklayabilir. Başlatılmamış veya 10 dakikadan eski test için sonuç kabul edilmez. Gözlem 90 gün geçtiğinde veya farklı TV modelinde otomatik geçerli sayılmaz. **11 JVM kontrolü** geçti. **Bu ekranın gerçek HDMI testini otomatik olarak yaptığını iddia etmiyoruz.**
5. **`scripts/deploy_tv_windows.ps1`:** Resmî Android SDK ile **gerçekten üretilmiş** bir debug APK'nın yalnız yetkili ve açıkça seçilen ADB hedefe kurulması için Windows betiği. APK yoksa başlamaz; birden çok cihazdan keyfî seçim yapmaz; root veya overlay iznini atlatmaz. **Gerçek Windows/ADB ortamında çalıştırılamadı.**
6. **`scripts/build_tv_windows.ps1`:** Android Gradle Plugin 8.6.1 için gerekli Gradle 8.7'yi, Android SDK ve JDK mevcutsa resmî HTTPS kaynağından tek seferlik indirip **resmî SHA-256 değerini karşılaştırdıktan sonra** çıkaran Windows bootstrap eklendi. Kullanıcı artık Gradle'ı elle kurmak zorunda kalmayacak. Betik bu Linux ortamında **çalıştırılmadı**; Android SDK + JDK 17 hâlâ gerekli ve lisansları kullanıcı kabul etmeli.
7. **`windows/benchmark_reliability.py`:** 250ms görünürlükte gerçek FFmpeg/Tesseract + sentetik altyazı tekrarlarını 1–10 defa ölçen, her bir koşumda kaçırılan satırları ve p95 gecikmeyi raporlayan araç. İlk geniş suite koşumunda gerçek 250ms örnek testi **bir defa başarısız olmuştu**; tek koşumun 10/10 çıkması garantili başarı değildir. Araç üç ayrı koşumda 30/30 doğru satır (p95 medyan 514ms, maksimum 521ms) ölçtü, ancak CPU yüküne göre tekrarlanması gerekebilir. `--strict` seçeneği herhangi bir koşum tam değilse başarısız çıkar. **Nöral çıkarım ve PS5 değildir.**
8. Güncel `docs/HARDWARE_ACCEPTANCE_TV.md`, `docs/PROTOCOL.md` ve kaynak teslim belgeleri güncellendi.

## Host test sonuçları ve kanıt sınırları

| Test | Durum | Gerçeklik |
|---|---|---|
| Python regresyonları | **297/297**, 83 modül / 28 grup / 0 skip (`docs/test-output/summary.json`) | Üretim Python kaynakları, gerçek SQLite/localhost HTTP, sentetik video/OCR ve kontrollü mock senaryoları |
| Java host algoritmaları | **104/104** | JVM; Android SDK veya fiziksel ONVO değildir |
| Android tüm kaynak derlemesi | **Başarılı, 48 Java dosyası (geçici host stubları dahil)** | Geçici Android API stubları; APK değil |
| Eşleştirme token süresi/sınırı | **Gerçek HTTP testleri geçti** | 24h süre için kontrollü monotonic saat |
| Long-poll limit testi | **9 gerçek localhost istek, 503 sınırı doğrulandı** | Ev Wi-Fi veya fiziksel TV değil |
| HDMI kullanıcı gözlem kaydı | **11/11 JVM kural testi geçti** | Donanım/HDMI gözlemi kullanıcı tarafından henüz yapılmadı |
| Python `.pyz` GUI smoke | **Host sanal ekran** | Windows EXE değil |
| Gerçek PS5 video / neural EN→TR | **YAPILMADI** | Donanım ve gerçek model ağırlıkları yok |
| Windows EXE / Android APK | **ÜRETİLMEDİ** | Native build ortamı yok |

## Kaynak modülü tahmini olgunluğu (ürün tamamlanma yüzdesi değildir)

| Modül | v0.15 | v0.16 |
|---|---:|---:|
| Windows arayüzü | %84 | %84 |
| Diyalog/öncelik yönetimi | %98 | %98 |
| Windows–TV LAN | %97 | **%98** |
| OCR/video yakalama | %92 | %92 |
| Çevrimdışı nöral çeviri altyapısı | %81 | %81 |
| Android TV kaynakları | %75 | **%78** |
| Gerçek bağımsız PS5 video oturumu | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Gerçek Windows EXE/Android APK derleme kabulü | %0 | %0 |

## Kalan gerçek ürün eşikleri

- Gerçek PS5 video akışını Windows üzerinde alıp OCR bölgesini test etmek; görünür PS Remote Play penceresi yalnız alternatif kaynak, native video oturumu değil.
- Gerçek MarianMT/Qwen ağırlıklarıyla en az iki İngilizce cümleyi **çevrimdışı** Türkçeye çevirmek ve gecikmeyi ölçmek. Resmî model ağırlıkları bu ortamda mevcut değil.
- Gerçek Windows EXE ve SDK ile Android TV APK derlemesi; aynı ONVO cihazda kurulumu doğrulamak.
- HDMI self-test'in gerçekten HDMI görüntüsü üzerinde çizildiğini, kullanıcı gözlemiyle doğrulamak. Aksi durumda TV-only overlay mimarisi bu cihazda çalışmayabilir.

CrPlaystationSubs özgün kaynakları kullanılmaya devam etti. Üçüncü taraf altyazı uygulamasının kodu, görünümü veya telifli oyun verisi eklenmedi. Bağımlılık/model dağıtım lisansları ikili sürümden önce ayrıca değerlendirilmelidir.
