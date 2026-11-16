# CrPlaystationSubs v0.4.0-dev — 4. Aşama kanıt / teslim raporu

Tarih: **15 Kasım 2026**. Önceki v0.3.0-dev tam kaynak tesliminin bütün dosyaları korunmuştur.

## En önemli doğrulanmış değişiklikler

| Üretim değişikliği | Test tipi | Gerçek sınırı |
|---|---|---|
| Bilingual oyun paketi: CSV/TSV/JSON → SQLite `game_packs` → anında Türkçe yayın | gerçek dosya + SQLite + localhost HTTP | kullanıcıdan alınan yapay deneme verisi; oyun metni paketlenmedi |
| İngilizce SRT/VTT/TXT paketi için model destekli ön çeviri CLI | gerçek parser + stub model, ayrı model cache | **gerçek EN→TR nöral model dosyası bulunmadı** |
| Windows 'Video ile dene' canlı FFmpeg/Tesseract OCR | gerçek ffmpeg/mpeg4 ve gerçek Tesseract OCR | 3/3 sentetik video diyalogu, PS5 değil |
| `CaptionEngine` tekrar eden 40 OCR okumasında sıfır ek SQLite lookup | gerçek SQLite ve host engine | gerçek PS5 hız ölçümü değil |
| Windows EventBus aynı kaynağın geç `clear` olayını reddeder | gerçek engine/eventbus sınıfı | host eşzamanlılık testi |
| Windows restart: eski engine session'ı reddedilir | gerçek eventbus sınıfı | host testi |
| Java TV alıcısı, resetten sonra eski gösterim olayını reddeder | gerçek Java `javac`/JVM | 16 assertion, Android/HDMI testi değil |
| Yerel PS5 DDP durumu (UDP 9302) | UDP gerçek socket + test sunucusuyla yanıt | **gerçek PS5 konsolundan yanıt alınmadı; video/oturum YOK** |

## Somut kod dosyaları

- `windows/crps/packs.py`: CSV/TSV/JSON/SRT/VTT/TXT parser, kaynak ve kayıt sınırları.
- `windows/crps/memory.py`: ayrı oyun paketi tablosu; elle düzeltilmiş metinler ve genel düzeltmeler öncelikli; atomik paket yazımı.
- `windows/pack_tool.py`: kullanım hakkı onayı zorunlu, İngilizce-only dosyaları kurulu yerel motorla önceden çevirme; makine çıktısı farklı cache'te.
- `windows/crps/video_replay.py`: kullanıcı videosunu gerçek zamanlı OCR motoruna ve TV olay hattına bağlar; gecikmiş kareyi atlar.
- `windows/crps/ps5_discovery.py`, `windows/ps5_discover.py`: özgün LAN/UDP PS5 DDP keşfi ve CLI, başka uygulamadan kod alınmadı.
- `windows/crps/engine.py`: tekrar karelerinde önbellek sorgusunu atlama, SQLite I/O'yu caption yayınından sonra yapma.
- `windows/crps/lan.py`: kaynak motorunun `event.seq` ve `session` bilgisiyle geç kalan eski clear/show işlemlerini reddetme.
- `windows/crps/gui.py`: oyun paketi yükleme, video ile deneme, PS5 LAN keşfi; büyük içe aktarmayı UI iş parçacığı dışında yürütme.
- `android-tv/.../CaptionOrderGuard.java` ve `OverlayService.java`: TV reset paketinin eski oturum mesajlarına karşı korunması.
- Yeni regresyonlar: `test_game_packs_v04.py`, `test_video_replay_v04.py`, `test_ps5_discovery_v04.py`, `test_duplicate_hotpath_v04.py`, `test_caption_event_order_v04.py`.

## Test kanıtı

- Python `unittest discover -s tests -q`: **78/78 başarılı** (host / Linux).
- Java `CaptionOrderGuardTest`: **16 assertion başarılı** (host JVM; APK değildir).
- Gerçek FFmpeg + Tesseract: **3/3 sentetik İngilizce video diyalogu** kabul edildi, bunların oyun paketi karşılıkları gerçek motor akışına aktarıldı.
- Gerçek SQLite → Python engine → HTTP PIN/token → TV protokolü, oyun paketi çevirisiyle test edildi.
- PS5 ağ keşfi: yalnız **sahte UDP konsolu** yanıt verdi. Gerçek PS5 keşfi, kayıt/oturum/video kabulü yapılmadı.
- Kurulum/derleme: gerçek Windows EXE, Android APK, gerçek PS5 ve gerçek nöral EN→TR çıkarımı **yapılmadı**.

## Geçmiş / güncel modül olgunluğu — tahmin, ürün kabulü değildir

| Modül | v0.3.0 | v0.4.0 | Ölçülebilir değişiklik |
|---|---:|---:|---|
| Windows arayüzü | %54 | %60 | yeni paket / video / konsol denetimleri |
| Diyalog ve sıra yönetimi | %90 | %92 | hatalı clear/show yarışının engellenmesi, OCR yinelenen sorgular |
| Yerel ağ HTTP iletişimi | %85 | %87 | oturum kaynak ve event sıra koruması |
| OCR hattı | %64 | %69 | gerçek video tekrar modu ve video OCR testi |
| Çevrimdışı çeviri altyapısı | %40 | %46 | kullanıcı oyun paketleri ve ön çeviri CLI; gerçek ağırlık YOK |
| Android TV kaynakları | %45 | %48 | reset güvenliği (host JVM) |
| Gerçek PS5 Remote Play video alıcısı | %0 | %0 | keşif kodu var, oturum ve video YOK |
| Windows EXE / Android APK | %0 | %0 | üretilmedi |

Bu yüzdeler yalnız kaynak olgunluğu tahminidir. **Toplam ürün yüzdesi olarak okunmamalıdır.**

## Açık engeller / sonraki gerçek kilometre taşları

1. **Gerçek PS5 Remote Play video oturumu:** ağ keşfi video değildir. Konsol ile kayıt/kimlik doğrulama ve video akışı için bağımsız, lisanslı bir uygulama altyapısı gerekir. Bu ortamda konsol testi yapılamaz.
2. **Gerçek çevrimdışı EN→TR:** MarianMT model ağırlıkları indirilemedi (bu ortamda Hugging Face DNS çözümlenmiyor). Model kurulum betiği gerçekte çalıştırılamadı.
3. **Windows çalıştırılabilir EXE:** bu Linux ortamından Windows PyInstaller EXE üretilemez, Windows üstünde derleme gerekir.
4. **Android TV APK ve HDMI katmanı:** Android SDK/Gradle yok; fiziksel ONVO test erişimi yok. Java kodunun JVM'de geçmesi Android kabulü anlamına gelmez.
5. **Gerçek oyun gecikme ölçümü:** kullanıcıdan izinli video örnekleri alındıktan sonra p50/p95, yanlış sıra, kaçırma ve hız/kalite karşılaştırması gereklidir.

## Telif ve mahremiyet

Herhangi bir başka altyazı uygulamasından kaynak, marka, arayüz, oyun metni veya hazır çeviri paketi alınmadı. Oyun paketlerini yalnız kullanıcı, kullanım hakkına sahip olduğu kaynaklardan içe aktarabilir. Otomatik olarak dışarı gönderilmez; yerel veritabanında saklanır. DDP konsol keşfi yerel ağla sınırlıdır. Program MIT lisanslı orijinal koddur; model ve üçüncü taraf derleyici kütüphanelerinin lisansları ayrıca geçerlidir.
