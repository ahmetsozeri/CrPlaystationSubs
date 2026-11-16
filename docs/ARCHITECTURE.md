# CrPlaystationSubs — Özgün mimari taslağı

## İlk sürümde gerçek çalışan hat

1. Ekranda görünür bir Windows bölgesinden ImageGrab ile piksel yakala (deneysel)
2. Tesseract ile İngilizce OCR → tekrarları iki gözlemle ayıkla
3. `CaptionEngine` içinde tekil konuşma kimliği ve yakalama zamanını işle
4. Yeni konuşma geldiği anda eski altyazıya `clear` sinyali gönder
5. SQLite çeviri belleğini sorgula; bulunmazsa sadece yapılandırılmış **yerel** çeviri motorunu dene
6. Çok geç ya da yeni konuşmayla yer değiştirmiş sonuçları `show` haline getirme
7. Aynı kaynak sıra kontrollerini EventBus'a ikinci kez uygula
8. Eşleştirilmiş TV alıcısına yalnızca **en yeni** olayı gönder (HTTP long poll)
9. Android TV kodu kalan görüntüleme süresine göre metni gösterir; süre dolunca kapatır

Windows masaüstü yakalama prototipi, hedeflenen bağımsız PS5 Remote Play alıcısının yerini almamaktadır. Gerçek PS5 protokol modülü ayrı ve henüz geliştirilmemiştir.

## Ana veri sözleşmesi

- `session`: bir Windows başlatma / olay aktarım oturumunun kimliği
- `source_seq`: algılanan konuşmanın zaman sırası; eski `source_seq` sonrakinin üstüne yazamaz
- `seq`: taşıma protokolü olay kimliği
- `kind`: `show` / `clear`
- `remaining_ms`: oynatıcıya ulaştığı anda geriye kalan gösterim süresi
- `hold_ms`: hedef gösterim süresi

## Güvenlik sınırları

- PİN 120 saniye geçerli ve tek kullanımlık; IP başına sınırlı deneme
- Başarılı eşleştirmede `token_urlsafe(32)` ile rastgele alıcı token'ı
- Metin akışı ve eşleştirme sıradan HTTP üzerinden gider; şifreli değildir
- Yalnız özel yerel IP'lerden gelen bağlantılar kabul edilir
- Bu protokol WAN kullanımına veya port yönlendirmesine uygun değildir
- Sunucu başlatılırken üretilen token'lar disk üzerinde tutulmaz; her başlatmada yeniden eşleşme gerekir

## Bilinen mühendislik sınırları

- Tek çeviri worker'ı yeni konuşma gelince eski işlemciyi durduramaz; eski sonucu göstermez ama donanımı kısa süre kullanmaya devam eder
- CTranslate2 yerel motoru gerçek model ile denenmedi
- Ollama kalite motoru 1.8 sn zaman aşımında yanıt vermezse altyazı üretimi başarısız olabilir; gelecekte eşzamanlı fast-path/görev bütçesi eklenecek
- Tesseract için ideal OCR bölgesi ve font ayarı oyuna göre değişir
- HDMI üzerinde overlay görüntülenmesi Android TV firmware'ine bağlı; cihazda test şart
- Windows SDK/TV Android derlemesi ve PS5 gerçek bağlantısı yapılmadı

## v0.4 — bağımsız oyun paketleri ve PS5 keşif tanılaması

- `packs.read_entries`: yalnız kullanıcı tarafından verilen kaynakları işler (CSV/TSV/JSON/SRT/VTT/TXT). Nöral modeli taklit etmez.
- `pack_tool.compile_pack`: kaynak EN–TR çiftlerini `game_packs` tablosuna, önceden çevrilmiş model çıktılarını kimliği belirli ayrı `model_cache` tablosuna kaydeder. Elle yapılan düzeltmeler üstün gelir.
- `VideoReplayMonitor`: gerçek FFmpeg ve Tesseract ile kullanıcı videosunun alt bölgesini gerçek zamanlı oynatır. `CaptionEngine` ve LAN EventBus aynı üretim nesneleridir. Bu mod bir PS5 Remote Play alıcısı **değildir**.
- `ps5_discovery`: kamuya açık DDP durum sorgusu, yalnız IPv4 LAN hedeflerine UDP paket gönderir. PSN oturum açma, kayıt, kontrol veya video taşıma uygulamaz.
- EventBus, kaynak engine'in oturum kimliğiyle `event.seq` değerini kontrol eder. Kaynak sıra numarası eşit olsa bile, SHOW'dan sonra gecikmiş CLEAR artık kabul edilmez.
