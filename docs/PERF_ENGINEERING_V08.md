# CrPlaystationSubs v0.8 — performans ve bağlam güvenliği notları

## Gerçek zamanlı hat

OCR kare zamanı, kare alınmadan önce `monotonic` ile işaretlenir. OCR ve çeviri birer sınırlı kuyrukla çalışır. Elde olmayan geçmiş altyazıların geç gelmesi sıralamayı bozmaz. Cache/memory erişimi hızlı olsa bile gerçek konsol, gerçek 6 GB VRAM kullanımı ve ONVO HDMI overlay ölçülmemiştir.

**Canlı kritik yoldan çıkarılan işlemler:** Tanısal geçmiş SQLite yazımı ve neural model sonucu disk önbelleği yazımı arka plandadır. İki kuyruk da sınırlıdır; cihaz yük altındaysa bazı *tanısal/yeniden kullanım* kayıtları düşebilir. Ekrana gönderilen çevirinin kaybolmasıyla karıştırılmamalı. Manuel çeviri düzeltmeleri SQLite üzerinden kalıcı olarak kaydedilir.

**Bellek önbelleği:** İnsan düzeltmeleri, oyun paketi karşılıkları ve modele özel ham sonuçlar birbirinden ayrı katmanlar. LRU (en fazla 4096 anahtar) tekrarlanan OCR sorgularında SQLite bağlantısı açma masrafını azaltıyor. Yerel ekleme/düzeltme/ithalat sonrası geçersiz kılma var. Başka bir uygulama DB dosyasına müdahale ederse yeniden başlatma gerekir.

**Bağlam duyarlı Qwen:** En fazla altı önceki İngilizce satır yalnız veri olarak Qwen'e gider, güncel İngilizce satır ayrı çevrilir. Dönen kalite düzeltmesinin önbellek kimliği önceki satırların hash'i ile belirlenir. Aynı İngilizce cümle farklı sahnede başka bağlamla gelirse yanlış önbellek doğrudan uygulanmaz. Bu, anlamsal doğruluk garantisi vermez; Qwen yalnız boş zamanlarda sonraki tekrarlar için öneri üretir. Geç cevaplar güncel altyazıya yazılmaz.

**Görünür pencere yakalama:** 64-bit Windows API türleri tanımlandı. Pencere görüntü alanı dışında kalan OCR koordinatları reddedilir. Korumalı video içeriğini veya HDMI girişini doğrudan yakalama özelliği değildir.

## Ölçüm hattı

`python windows/rapid_scene_benchmark.py --json [--frames-per-dialogue 2]`

- FFmpeg 8 FPS ve özgün 10 cümleyle geçici MP4 oluşturur.
- Gerçek Tesseract OCR ile ekranın bilinen bölgesini okur.
- Türkçe karşılıklar yalnız önceden SQLite'a kaydedilmiş **sentetik fixture metinleridir**. MarianMT veya Qwen çalışmaz.
- Gerçek Python motoru/EventBus alıcı tarafında 10/10, sıra ve p95 sonuçlarını raporlar.
- `--frames-per-dialogue 2` her cümlenin yalnız 250ms gösterilmesini taklit eder.
- `--frames-per-dialogue 2 --short-utterances` ayrıca "Run!", "Stop!" gibi kısa sözleri sınar; yüksek güvenli ve noktalaması tamam kısa cümleler artık bir karede kabul edilir. Aynı özgün test kaynaklarıyla 10/10 gözlendi. Belirsiz OCR'ı ilk karede geçirme kuralı değildir. Bu sınırlı font/kontrast örneğinde 10/10 başarı, genel PS5 oyunu garantisi değildir.

## Sınırlar ve test sözleşmesi

Tüm ayarlar ve bağımlılıklar kullanıcı bilgisayarında farklı olabilir. Host testleri ayrıca gerçek RTX 3060 / Windows yakalama, PS5 konsolu, Android TV overlay ve modellerle onaylanmadıkça tamamlandı sayılmayacak.

## 30 konuşmalı tekrarlı host yük deneyi

`--frames-per-dialogue 2 --cycles 3` gerçek FFmpeg/Tesseract ve hazır SQLite karşılıkları üzerinden 30/30 sıralı altyazı verdi.
`--frames-per-dialogue 2 --short-utterances --cycles 3` 30/30 sıralı kısa satır verdi.
Bu hosttaki son saklanan JSON ölçümlerinde p95 sırasıyla 440ms ve 220ms.
Kaynakları `docs/RAPID_SCENE_V08_250MS_30.json` ve `docs/RAPID_SCENE_V08_250MS_SHORT_30.json` içinde bulabilirsin.
**Bunlar nöral çıkarım, RTX3060 performansı, PS5 veya gerçek ONVO HDMI overlay sonuçları değildir.**
