# CrPlaystationSubs v0.19.0-dev — teknik durum, 15 Kasım 2026

**Teslim türü:** Önceki bütün kaynakları koruyan kaynak ZIP + Python `.pyz` başlatıcısı. **Native Windows EXE veya Android TV APK değil.**

## Bu turdaki somut kazanımlar

1. **Gerçek FFmpeg video kırpma hatası düzeltildi.** Önceki `crop=w:h:x:y` filtresi, YUV420p kaynakların tek sayı koordinat/boyutlarını bazen yuvarladığı için 850×125 kare bekleyen Python ham RGB çözücüsü `truncated frame` hatası verebiliyordu. `crop=w:h:x:y:exact=1` biçimiyle hem 101×55 tek boyut/tek konum hem çift boyut testleri gerçek FFmpeg ile geçti.
2. **Gerçek model içeren video/TV kabul yolu kodlandı.** `windows/crps/real_video_acceptance.py` klip dosyasını gerçek FFmpeg/Tesseract'la okur, `AppSettings` tarafından seçilen gerçek CTranslate2/MarianMT veya yerel Ollama sağlayıcısını yükler, gerçek CaptionEngine'i ve isteğe bağlı PIN'li LanServer'ı kullanır. Test modu hiçbir zaman elle kaydedilmiş SQLite çevirilerini nöral sonuç gibi sunmaz. Çeviri sağlayıcısı enjekte edilmişse raporda `test_adapter_only` işaretlenir.
3. **EXE'nin çalışabilirlik kabul yolu genişletildi.** `windows/start.py --accept-video` grafik arayüz açmadan aynı akışı çalıştıracak, başarılı veya başarısız sonucu otomatik olarak kullanıcı profilinde JSON olarak kaydedecek. Engeller `blocked` olarak raporlanır. Kaynak `RUN_REAL_VIDEO_TEST.cmd` varsa EXE'yi, yoksa model sanal ortamındaki Python'ı çalıştırır; daha önce kalibre edilen OCR bölgesini kullanır.
4. **Ölçümler ayrıştırıldı.** İngilizce OCR satırı sayısı, modelin echo olmayan çıktı sayısı, gerçekten TV `show` olayına dönüşen satırlar, süresi dolmuş/atlanmış kareler, yerel işleme p95 ve TV istemcisinin alım onayı ayrı raporlanır. Bu metrikler Türkçe anlam kalitesini, bütün PS5 konuşmalarının yakalandığını veya fiziksel HDMI katmanını kanıtlamaz.
5. **Veri minimizasyonu.** Kabul raporu oyun klibinin görüntüsünü veya diyaloglarını saklamaz; yalnız dosya adı ve toplam/süre ölçümleri bulunur. İsteğe bağlı LAN sunucusu yalnız yerel ağda eşleştirmeyle açılır.

## Doğrulama

| Denetim | Gerçek sonuç | Sınır |
|---|---|---|
| FFmpeg tek sayı kırpma | 2/2 yeni test, gerçek FFmpeg | Kullanıcı PS5 videosu değil, sentetik YUV420p |
| Gerçek video + Tesseract + üretim motoru | Geçti | Sentetik video, test translator; **nöral model değil** |
| Python LAN PIN + SHOW + ACK | Geçti | Gerçek localhost sunucu, test çeviri sağlayıcısı, TV cihazı değil |
| Native EXE başsız kabul raporu | Hatalı girişte `blocked`, JSON ve çıkış 2 | Python kaynak testi, Windows EXE çalıştırması değil |
| Üretim model dosyaları | Yok / çıkarım doğrulanmadı | Gerçek EN→TR inference **yok** |
| Java host kontrolleri | 104/104 | Android işletim sistemi veya fiziksel ONVO HDMI testi değil |
| Python kaynak regresyonu | Tam rapor `docs/test-output/summary.json` | Gerçek host kodları, karışık stub/sentetik testler |

## Kaynak olgunluğu tahminleri (ürün kabulü değildir)

| Modül | Önceki v0.18 | Şimdi v0.19 |
|---|---:|---:|
| Windows arayüzü ve başlatma | %84 | %85 |
| Diyalog sırası/öncelik | %98 | %98 |
| Windows–TV LAN | %98 | %98 |
| OCR / video yakalama | %95 | %96 |
| Çevrimdışı nöral altyapı | %81 | %83 |
| Android TV kaynakları | %78 | %78 |
| Gerçek bağımsız PS5 video oturumu | %0 | %0 |
| Gerçek nöral EN→TR model kabulü | %0 | %0 |
| Native EXE / APK derleme kabulü | %0 | %0 |

**Bu tahminler çalışan ürünün tamamlanma yüzdeleri değildir.**

## Gerçek ürüne giden halen kapalı olan üç kapı

1. Lisanslı model ağırlıkları indirilip Windows 11'de gerçek CTranslate2/MarianMT EN→TR çıkarımı ve gecikme kabulü yapılmalı. Bu ortamda gerçek ağırlık bulunmadığından başarı iddiası yok.
2. Windows'ta görünür Remote Play penceresinden gerçek PS5 görüntüsünü OCR ile alıp, yakalama/çeviri gecikmesi ve kayıp konuşmalar ölçülmeli. Bağımsız PS5 protokol oturumu henüz yazılmadı.
3. PyInstaller Windows EXE ve Android SDK APK **gerçek derlemesi**, ONVO Android 9'da kurulum/izin ve HDMI katmanı testi yapılmalı. JVM host testleri APK değildir.

Ayrıntılı yönerge: `docs/REAL_VIDEO_ACCEPTANCE_V19.md`. Hiçbir hazır oyun transkripti, üçüncü taraf altyazı uygulaması kodu, logo veya varlığı bu teslim içine alınmadı.
