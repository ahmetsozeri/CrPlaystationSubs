# CrPlaystationSubs 0.16 — Hızlı diyalog güvenilirlik raporu

### Bulgu

Test sahnesi 8 FPS'te 250ms görünür 10 özgün İngilizce konuşma üretiyor. Gerçek FFmpeg çözümleyici ve Tesseract OCR, bellekten Türkçe karşılıklar ve EventBus üzerinden çalışıyor. CPU dalgalanmalarında tek koşumda konuşma kaçırılabildi. Bu **önemli bir gerçek sınırlama**; kaynağı semantik model çevirisi değil OCR/yakalama zamanlaması.

`windows/benchmark_reliability.py --runs 3 --strict` aracı bu riski göstermek için var. Sadece başarılı tek deneyi öne çıkarmak yerine birden fazla ölçümün kaçırılan konuşma sayısını raporlar. Başarısız `--strict` sonucu gizlenmez. Son saklanan örnekte üç kez toplam 30/30 kaydedildi, medyan p95 514ms, en yüksek p95 521ms. Ayrı geniş regresyonda da en az bir başarısız 250ms koşumu görüldü. Cihaz yükü, pencere boyutu, video kalitesi ve gerçek PS5 altyazı fontu büyük ölçüde farklı olacaktır.

### Yorumlama

- 250ms konuşmanın algılanması; Türkçe nöral çeviri, TV alıcısı, HDMI üst katman ve kullanıcının görme gecikmesinin kabul edildiği anlamına gelmez.
- Gerçek model ağırlıkları bulunmadığından gerçek MarianMT/Qwen dönüş süresi burada ölçülmedi.
- Bu koşumlar otomatik nöral model kalitesi veya konuşmanın anlamı için garanti vermez.
- Gerçek Windows 11 + PS5 görüntüsü üzerinde p50/p95 toplam gecikme ve kaçan konuşma sayısı ayrıca ölçülmeden ürün kabulü yapılamaz.
