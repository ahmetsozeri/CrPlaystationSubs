# CrPlaystationSubs 0.7.0-dev — 15 Kasım 2026 aşama raporu

## Kapsam ve kullanıcı amacı

Windows 11 PC + ONVO Android 9 TV. PS5 HDMI'dan oynamaya devam edilir;
Windows PC'de yerel OCR/EN→TR, TV'de üst katman. Ücretsiz, açık kaynak
paylaşılabilir, başka altyazı uygulamasının kod ve tasarımlarını almaz.

## Üretim kaynak kodunda bu turda değişenler

- `windows/crps/calibration.py`, `calibration_ui.py`: ekran görüntüsü
  üzerinde elle seçilebilir OCR ROI, alt yazı olası bölgelerinin gerçek
  OCR ile adaylandırılması, alanın gerçek Tesseract ile denenmesi.
- `windows/crps/diagnostics.py`, `windows/diagnose.py`: model, OCR,
  FFmpeg/DirectShow, yerel Qwen ve PS5/API eksiklerini birbirinden ayıran
  tanılama; model gerçekten hazırsa ayrı gerçek çeviri deneme düğmesi.
- `windows/crps/capture.py`: Tesseract için 2 saniyelik subprocess timeout
  (tek bozuk kareden sonra yeni karelerle devam), anlık OCR metin titreşimini bastırma ve
  fiziksel DPI koordinatı; canlı kaynakları dururken kapatma.
- `windows/crps/history.py`: şifreli olmayan, sadece yerel SQLite
  geçmişini bounded bir kuyrukta asenkron yazma; aşırı yükte kayıp sayacı.
  Hatalı çevirileri/saved kullanıcı düzeltmelerini değiştirmez.
- `windows/crps/video_devices.py`: isteğe bağlı Windows DirectShow video
  aygıtı / sanal kamera FFmpeg RGB kare akışı. Gerçek PS5 istemcisi değildir.
- `windows/crps/runtime.py`, `win32_dpi.py`: paket içi ikili aracı bulma
  ve Windows görüntü ölçeklendirmesinde fiziksel piksel koordinatları.
- `windows/crps/gui.py`: yeni OCR görsel seçici, tanılama paneli, model
  durum kontrolü, DirectShow isimleri, CPU/CUDA seçimi, 720p çözünürlükte
  kaydırılabilir kartlar, sabit Başlat/Durdur satırı.
- Android `ConnectionRetryPolicy.java`, `OverlayService.java`,
  `ApiClient.java`: kesintide sınırlı retry, iptal edilmiş eşleştirmede
  tekrar PIN isteme, gecikmiş hide/reset olaylarının TV ekranını bozmaması.
- **Kritik düzeltme** `windows/prepare_offline_model.py`: CTranslate2
  `config.json` artık HF `config.json` tarafından ezilmiyor. Orijinal HF
  metadata `source_config.json` olarak ayrı saklanıyor. `MarianTokenizer`
  doğrudan ve çevrimdışı yükleniyor; model etkinleştirilmeden önce iki
  anlamı açık EN→TR cümlesi çevrilip kontrol ediliyor.
- `scripts/build_*_windows.ps1`: Windows EXE ve Android debug APK için
  başarısızlığı açıkça bildiren, **henüz gerçek ortamda çalıştırılmamış**
  derleme tarifleri.

## Çalıştırılmış testler

- Python `unittest discover`: **142/142 geçti** (mevcut Linux host).
- 60 hızlı diyalog + bir yavaş çeviri kontrollü stres denemesinde
  son çevirinin önceki gecikmiş sonuca karşı korunduğu doğrulandı (fake model, gerçek SQLite/EventBus).
- Gerçek `ffmpeg` ham RGB kare okuma ve **gerçek Tesseract** OCR; kendi
  hazırladığımız test videosundan 3 hızlı İngilizce diyalog algılandı.
- Windows→TV aktarımı gerçek localhost HTTP ve SQLite üzerinden
  test edildi; model yerine kaydedilmiş Türkçe karşılıklar kullanıldı.
- Android network/order testleri gerçek JVM/Javac üzerinde çalıştırıldı,
  Android framework mock/stub veya sunucu testleriyle desteklendi.
- Windows Tk arayüzü sanal X ekranında açıldı; görünür alan ve OCR
  kalibrasyon ekranları smoke testten geçti.
- Config çakışması/semantik kabul testlerinde **sahte** CTranslate2
  dönüştürücü ve **sahte** model yanıtları vardır. Bunlar nöral kabul değildir.

## Gerçek test edilemeyenler ve engeller

- Gerçek Helsinki-NLP ağırlıkları bu ortamda bulunmuyor; indirme için
  dış DNS/bağlantı başarısız. MarianMT ve Qwen ile **gerçek EN→TR yok**.
- Bağımsız PS5 Remote Play oturum/görüntü alıcısı **yok**; DDP keşif
  yalnız konsolun LAN durumunu sorgular. Windows'ta açık/görünür haricî
  pencere ya da yerel video aygıtını OCR edebilir.
- Windows EXE **yok**; Windows build çalıştırılmadı. Android SDK/Gradle
  yok, debug APK **yok**, ONVO HDMI katman testi **yapılmadı**.
- Yeni model dosyası/sözlük çakışmasının gerçekten onarıldığı ancak
  resmî model dönüştürülüp yürütülünce kanıtlanabilir.

## Modül kaynak olgunluğu (çalışan ürün yüzdesi değil)

| Modül | Önceki 0.6 | Güncel 0.7 |
|---|---:|---:|
| Windows arayüzü | 63 | 69 |
| Diyalog yönetimi | 93 | 94 |
| Windows–TV iletişimi | 87 | 89 |
| OCR | 76 | 82 |
| Çevrimdışı çeviri altyapısı | 55 | 63 |
| Android TV kaynakları | 48 | 53 |
| Gerçek PS5 video bağlantısı | 0 | 0 |
| Gerçek nöral çeviri kabulü | 0 | 0 |
| Gerçek EXE / APK üretimi | 0 | 0 |

## En önemli sonraki kilometre taşı

Resmî model ağırlığına ve Windows build ortamına erişip, **gerçek**
EN→TR model çıkarımını ve kaynak→EXE derlemesini ölçmek. Ardından
PS5 görüntüsü elde edip fiziksel ONVO üzerinde deney yapmak. Çalışmayan
veya doğrulanamayan testleri başarı diye göstermemek.
