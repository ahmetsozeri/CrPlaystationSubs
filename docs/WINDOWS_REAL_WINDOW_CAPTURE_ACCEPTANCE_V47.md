# CrPlaystationSubs v0.47 — Gerçek Win32 pencere → OCR → MarianMT kabulü

Bu test *kaydedilmiş MP4* yerine uygulamanın üretim `WindowScreenSource.grab` kodundan gelen **gerçek görünür Windows piksellerini** kullanır.

1. Frozen Windows EXE, kaynak koduna sabitlenmiş **özgün** iki İngilizce cümle içeren Tk penceresi oluşturur.
2. Windows'un gerçek `WindowFromPoint`/ImageGrab yoluyla pencerenin alt OCR alanını yakalar. Tesseract OCR, cümlelerin tam kelime sırasını gerçekten çıkarmalıdır.
3. Paket içindeki doğrulanmış resmî CT2/MarianMT modelini ısıtır ve her OCR cümlesini üretim `CaptionEngine` sınıfıyla Türkçe SHOW olayına dönüştürür; 1.600 ms kaynak yaş sınırı aynen korunur.
4. Farklı top-level HWND taşıyan ikinci bir pencere görüntüyü örter. `CaptureOccluded` hatası üretilmeli ve başka uygulamanın pikselleri asla oyunun konuşması diye OCR edilmemelidir. Örtü kalkınca gerçek pencereye dönüş doğrulanır.
5. Başarılı native testin makine raporu `WINDOW_CAPTURE_BINARY_SELFTEST.json` teslimin SHA-256 manifestine girer. Eski yalnız OCR/model/LAN raporları artık v0.47 kabulüne yetmez.

**Sınır:** Bu test gerçek Windows masaüstünde yapılır ama **PS5 Remote Play ekranı değildir**. TV Android 9 emülatörünün görüntü katmanı da üreticinin haricî HDMI compositor'ü değildir. Gerçek PS5 + ONVO testleri kullanıcı cihazlarında ayrı kabul edilmeli; bu JSON'da `real_ps5_tested=false`, `remote_play_video_verified=false`, `onvo_external_hdmi_tested=false`, `product_ready=false` kalmalıdır.

**Kullanıcının sıradaki tek gerekli fiziksel adımı:** ONVO TV'de uygulama menüsünden **HDMI katman testi (60 saniye)** başlatıp hemen PS5'in gerçek HDMI girişine geçerek TEST yazısının görülüp görülmediğini bildirmesi. Bu test için Windows/Remote Play eşleştirmesi gerekli değildir. Katman görünmezse cihazın sistem compositor sınırlaması netleşir; ek donanım, WSL, ayrı uygulama veya ücretli API kullanıcı onayı olmadan dayatılmaz.
