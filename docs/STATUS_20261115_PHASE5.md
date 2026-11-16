# CrPlaystationSubs v0.5.0-dev — 15 Kasım 2026

## Gerçek geliştirme özeti

Önceki v0.4.0 ZIP'indeki 77 dosyanın **tamamı korundu**. Bu sürümde
Windows `translation.py`, `engine.py`, `gui.py`, `settings.py` güncellendi.
Yeni `test_quiet_hybrid_v05.py`, `test_local_ollama_http_v05.py` ve bu rapor eklendi.
Önceki projenin hiçbir üçüncü taraf altyazı uygulaması kodu kullanılmadı.

### Değişiklikler

1. `QuietHybridTranslator`: ilk çeviri MarianMT ile yapılır ve anında döner.
   Yerel Ollama/Qwen yalnız en az 2 saniye konuşma gelmediğinde metni yeniden
   düzenlemeye çalışır. Geç sonuçlar **anlık altyazıya asla geri gönderilmez**.
   Sonuç model kimliğine göre ayrı SQLite otomatik belleğine yazılır; sonraki
   aynı satırda kullanılabilir. İnsan düzeltmesi ve yetkili oyun paketi
   **her zaman daha önceliklidir**.
2. Hibrit arka plan sistemi, 1 kalite işçisi ve maksimum 8 bekleyen iş kullanır;
   işlerin önceliği yeni diyaloğa göre sıralanır. Sınır aşıldığında eski kalite
   görevleri iptal edilerek ana çeviri yolunun tıkanması önlenir.
3. `valid_refinement` sayıları, aşırı uzun metni, çok satırlı yanıtlarda
   yapılan ek açıklamaları reddeder. **Modelin anlamı değiştirmediğini kanıtlamaz.**
   Kalite kullanımı seçime bağlıdır.
4. Yerel Ollama sağlayıcısında yalnız `http://127.0.0.1:<port>/api/generate`
   adresi desteklenir; buluta sessiz fallback yoktur. Ağ yanıtları için süre
   bütçesi korunur.
5. Windows arayüzünde `hybrid` motoru seçilebilir. Uygulama durdurulunca
   arka plan işçisi durdurulur; kullanıcı eski seçeneğe dönebilir.

## Test ayrımı

| Test | Sonuç | Gerçeklik |
|---|---|---|
| Eski 78 Python testi | GEÇTİ | Tesseract/FFmpeg/SQLite/HTTP gerçek; bir kısmı sentetik/stub |
| Yeni 7 hibrit testi | GEÇTİ | Gerçek üretim pipeline; çeviri yanıtları stub |
| Yeni 2 yerel Ollama HTTP testi | GEÇTİ | Gerçek localhost HTTP istek/yanıtı; dil modeli stub |
| Windows GUI test açılışı | GEÇTİ | Gerçek Tk + SQLite + EventBus; sanal X ekran |
| Gerçek MarianMT EN→TR ağırlıkları | YAPILAMADI | Ortamda yok; HF/PyPI DNS erişimi yok |
| Gerçek Qwen yanıtları | YAPILAMADI | Model/servis kurulu değil |
| Gerçek PS5 Remote Play görüntüsü | YAPILAMADI | DDP keşfi video aktarımı değildir |
| Windows .exe + Android TV .apk | YAPILAMADI | Windows derleme ortamı ve Android SDK yok |
| ONVO HDMI testleri | YAPILAMADI | Fiziksel cihaza erişim yok |

Komut: `cd windows && python -m unittest discover -s tests -v`.
Tam sonuçlar `docs/TEST_REPORT_20261115_PHASE5.txt` dosyasında.

## Önceki → güncel (kaynak kod olgunluğu tahmini)

| Modül | v0.4.0 | v0.5.0 |
|---|---:|---:|
| Windows arayüzü | %60 | %62 |
| Diyalog sıralama | %92 | %93 |
| Windows–TV LAN | %87 | %87 |
| OCR | %69 | %69 |
| Çevrimdışı çeviri altyapısı | %46 | %55 |
| Android TV kaynakları | %48 | %48 |
| **Gerçek PS5 video bağlantısı** | **%0** | **%0** |
| **Gerçek nöral çeviri kabulü** | **%0** | **%0** |
| **EXE / APK üretimi** | **%0** | **%0** |

Bu oranlar kullanıcı deneyiminde doğrulanmış tamamlanma yüzdesi değildir;
baseline v0.4.0 tahminleriyle karşılaştırma içindir.

## Yeni risk ve sıradaki işler

- Tek bilgisayarda GPU iş yükünün önemi: Ollama kalite işlemi o anda başlayan
  yeni MarianMT çevirisiyle kaynak yarıştırabilir. 2 saniyelik boşluk bunu
  azaltabilir ama önlemez. RTX 3060 gerçek ölçümü yapılmadan kalite/hız
  üstünlüğü iddia edilmez.
- Gerçek yerel MarianMT ağırlıkları ve Ollama modeli gerekli.
- Bağımsız PS5 Remote Play alıcısı, Windows EXE ve Android APK derlemeleri
  hâlâ **en kritik engeller**. Daha fazla simülasyon bunları tamamlamaz.
- Model ve kütüphane lisansları ile sonraki dağıtım yükümlülükleri
  model seçimi yapıldığında yeniden doğrulanacak.
