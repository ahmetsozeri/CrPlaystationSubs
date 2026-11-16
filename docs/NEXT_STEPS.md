# Bir sonraki gerçek kilometre taşları

1. Bağımsız PS5 Windows görüntü kaynağını entegre et. Yayınlanabilir kod ve gerçek konsol testi gerektirir. Ekran yakalama prototipini PS5 entegrasyonu sayma.
2. EN→TR modeli gerçek lisanslı ağırlıklarıyla başlat ve gerçek 100 cümlelik test setinde doğrula. Model yoksa uydurma çıktı verme.
3. Windows bilgisayarda EXE derlemesini doğrula; Tesseract ve gerekli model varlıklarını paketleme sırasında ekle. Şu anki betik kaynak seviyesindedir.
4. Android SDK ile `android-tv` projesini derle; APK'yı ONVO Android 9 üzerinde kur ve ekran katmanını HDMI modunda doğrula.
5. Aynı 10 dakikalık hızlı diyalog video setinde p50/p95 gecikme, konuşma kaçırma ve yanlış eşleşme sayısını ölç; ölçümsüz hız iddiası verme.
6. Bağlam, oyun profilleri, kullanıcı çeviri düzeltmeleri ve yerel yapay zekâ kalite modu geliştir.

## Son doğrulanmış altyapı

İkinci geliştirmede gerçek FFmpeg video OCR (sentetik MP4), Windows–TV yeniden
başlatma protokolü, cache'e hızlı erişim ve 48 test geçti. Bunlar PS5 ve
ONVO gerçek cihaz doğrulaması değildir. Önce gerçek video alma ve nöral ağırlık
testleri yapılmalı; yeni mock test artışı tek başına ürün başarısı değildir.
