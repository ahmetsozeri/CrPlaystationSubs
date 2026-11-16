# CrPlaystationSubs — 18. aşama doğrulanmış teknik rapor

**Tarih:** 15 Kasım 2026. **Sürüm:** `0.18.0-dev`.
**Teslim türü:** tam kaynak + Python `.pyz`. Native Windows EXE veya Android APK **değildir**.

## Önemli gerçek değişiklikler

1. **Canlı OCR kısa konuşma kuyruğu** (`windows/crps/capture.py`): önceki
   tek bekleyen kare yerine en çok üç ayrı kare tutuyor. Byte-identical
   pikselli kareler tekleştiriliyor ve kaç tekrar görüldüğü saklanıyor;
   düşük güvenli OCR beklerken yeniden gözlem bilgisini kaybetmiyoruz.
   Eşsiz kare kuyruğu dolduğunda en eskiyi atıyor; süresi dolmuş metni
   yayımlamıyor. Uzun video birikimi veya yeni sınırsız worker eklenmedi.
2. **Uyarlanabilir OCR**: ROI yeterince büyükse Tesseract önce 1x görüntüde
   çalışıyor, sonuç güvensizse 2x büyütülmüş resimle yeniden deniyor.
   Deneme farklı font ve arka planlarda genel performans garantisi değil;
   ilk host örnekleri 600x85 bölgede yaklaşık 140–150 ms (1x) ve yaklaşık
   220 ms (2x) gösterdi.
3. **Virtual camera 20 FPS**: Windows DirectShow girişindeki üst FPS sınırı
   arayüzde desteklenen değerle eşitlendi.
4. **Windows EXE'nin gerçek çalışabilirlik kanıtı**:
   `windows/crps/binary_selftest.py` ile `windows/start.py --selfcheck-out`
   başsız, yerel ve dosyaya raporlayan test. Oluşan EXE artık yalnız adında
   `.exe` bulunduğu için derleme başarılı sayılmıyor: Tesseract sürümünü,
   gerçek sentetik İngilizce OCR, Python paketleri ve yerel eng.traineddata
   doğrulamasını denemek zorunda. `scripts/build_release_windows.ps1` GUI
   EXE'yi `Start-Process -Wait -PassThru` ile bekliyor ve JSON kontrolü
   geçmeden build'i başarılı göstermiyor. Gerçek Windows build ortamında
   bu akış çalıştırılmadı; host testleri şimdilik beklenen kaynak sözleşmesi
   ve Python raporlamasını doğruluyor.

## Testler ve kanıt

- **Python: 324/324**, **87 test modülü**, **29 bağımsız batch**, **0 skipped**.
  `docs/test-output/batch-*.log`, `docs/test-output/summary.json`.
- **Java host: 104/104** test onayı ve **48 Java dosyasının** Android API
  test stub'larıyla derlenmesi. Gerçek Android SDK/APK değildir.
- **Gerçek FFmpeg+Tesseract + gerçek Windows OCR işçilerinin kaynak kodu**
  üzerinde 250ms aralıklarla on özgün İngilizce cümle ve SQLite'da hazır
  Türkçe karşılık kullanan üç koşumda yeni sürüm 30/30 konuşma kaydetti.
  Aynı senaryoda v0.17 de 30/30 kaydetti. Önceki bekleyen-kare ezilme
  sayıları 35/37/37, yeni sayılar 8/2/0. Yani **başarı oranında artış
  kanıtlanmadı**; bu host senaryosunda daha az bekleyen kare ezildi.
  Sonuçlar `docs/LIVE_CAPTURE_V18_*.json` ve
  `docs/BASELINE_LIVE_CAPTURE_V17_*.json` içinde. Bunlar oyun, nöral
  çeviri veya HDMI testi değildir.
- **Kaynak başlatıcı** sanal Linux masaüstünde GUI açılış testinden geçti.
  Kaynak CLI `windows/start.py --selfcheck-out` host ortamında eksik
  CTranslate2/transformers/sacremoses nedeniyle doğru biçimde `blocked`
  raporladı; model varmış gibi gösterilmedi.

## Önceki ve güncel kaynak olgunluğu (tahmini, ürün kabulü değil)

| Modül | v0.17 | v0.18 |
|---|---:|---:|
| Windows arayüzü | %84 | %84 |
| Diyalog/sıra/öncelik | %98 | %98 |
| Windows–TV iletişimi | %98 | %98 |
| OCR ve görüntü yakalama | %93 | **%95** |
| Çevrimdışı çeviri altyapısı | %81 | %81 |
| Android TV kaynakları | %78 | %78 |
| Native bağımsız PS5 oturumu | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Windows EXE / Android APK kabulü | %0 | %0 |

**Dikkat:** Kaynak olgunluğu yüzde puanları gerçek ürün tamamlanma
oranları değildir; ölçülmüş performans artışı veya garanti sayılmaz.

## Kalan ürün kabul kapıları

1. Gerçek Windows'ta ve gerçek lisanslı MarianMT ağırlıklarıyla EN→TR
   inference, anlam kalite ve latency testi.
2. Açık PS5 Remote Play video penceresinden gerçek oyun OCR kaynağı; native
   PS5 video bağlantısı yazılmadı.
3. PyInstaller EXE ve Android SDK/Gradle APK gerçek derlemesi, EXE'nin
   `BINARY_SELFTEST.json` dosyasının geçmesi ve Android APK imza/doğrulaması.
4. Fiziksel ONVO Android 9 TV üzerinde HDMI katmanı, ağ bağlantısı ve
   yarım saatlik oyun sırası/gecikme gözlemi.

Üçüncü taraf altyazı uygulamasının kaynak kodu, grafikleri, oyun
transkriptleri veya markası bu pakete aktarılmadı.
