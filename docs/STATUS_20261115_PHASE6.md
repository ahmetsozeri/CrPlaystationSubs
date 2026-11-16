# CrPlaystationSubs v0.6.0-dev — 15 Kasım 2026

## Somut kaynak geliştirmesi

Bu sürüm v0.5.0-dev (81 arşiv girdisi) üzerine kuruludur. Önceki bütün
dosyalar korunmuştur; değişen kaynak: `windows/crps/capture.py`,
`windows/crps/gui.py`. İki yeni test dosyası vardır.

1. **İki aşamalı gerçek zamanlı OCR:** bir iş parçacığı ekran görüntüsü toplar,
   öteki Tesseract'ı çalıştırır. Artık OCR yavaşlasa da ekran görüntüsü alımı
   durmaz. En fazla bir görüntü bekler; yoğunlukta eskisi bırakılır.
2. **Gecikme koruması:** kare alımının başındaki monotonik zaman korunur.
   OCR işi bu andan itibaren 700 ms'yi aşmışsa sonuç atılır. Bu varsayılan
   eşiğin kullanıcının gerçek FPS/CPU testleriyle ayarlanması gerekebilir.
3. **Piksel-birebir OCR önbelleği:** SHA-like hızlı BLAKE2b özeti kullanılır.
   Yalnız aynı boyut/mod/piksel içeriğinde sonuç tekrar kullanılır; başka
   kelimeleri karıştırabilecek yaklaşık görüntü karşılaştırması yoktur.
   3 MiB üzeri karelerde bellek sınırı nedeniyle önbellek devre dışıdır.
   Sabit görüntüde dahi iki kare kabul/blank mantığı işlemeye devam eder.
4. **Canlı iş yükü:** Windows'ta gerçek OCR işlemi, yakalama sayısı,
   bekleme sırasında üstüne yazılan kareler, çok geç gelen kareler görülebilir.
5. **Durdurma güvenliği:** Stop sonrası geç tamamlanan OCR callback üretmez.

## Test edilenler

| Test | Sonuç | Gerçek / sentetik ayrımı |
|---|---|---|
| Tüm Python regresyonları | 94/94 GEÇTİ | Öncekiler karma (gerçek SQLite/HTTP/FFmpeg/Tesseract; mock modeller) |
| Yeni çok işçikli OCR testleri | 6/6 GEÇTİ | Gerçek üretim `OcrMonitor` kodu, sentetik PIL görüntüleri ve yapay OCR gecikmesi |
| Gerçek Tesseract tekrar kullanımı | 1/1 GEÇTİ | Gerçek Tesseract, üretilmiş İngilizce görüntü; fiziksel oyun değil |
| Windows Tk açılışı | GEÇTİ | Gerçek Tk, Linux sanal ekran; gerçek Windows EXE değil |
| Fiziksel ONVO / HDMI | TEST EDİLMEDİ | Cihaza erişim yok |
| Gerçek MarianMT / Qwen çıkarımı | YAPILAMADI | Model ağırlıkları ortamda yok; Hugging Face erişimi DNS hatası |
| Gerçek PS5 video oturumu | YAPILAMADI | DDP keşif protokolü video akışı değil |
| Windows EXE / Android APK | ÜRETİLMEDİ | Windows derleme ortamı/Android SDK yok |

Bu testler OCR yönteminin veri sırasını ve CPU açısından önbellek kullanımını
doğrular; gerçek PS5 diyaloğu kaçırma oranını veya uçtan uca gecikmeyi ölçmez.

## Önceki / güncel modül tahminleri

| Modül | v0.5.0 | v0.6.0 |
|---|---:|---:|
| Windows arayüzü | %62 | %63 |
| Diyalog yönetimi | %93 | %93 |
| Windows–TV LAN | %87 | %87 |
| OCR | %69 | %76 |
| Çevrimdışı çeviri altyapısı | %55 | %55 |
| Android TV kaynakları | %48 | %48 |
| **Gerçek PS5 video bağlantısı** | **%0** | **%0** |
| **Gerçek nöral EN→TR kabulü** | **%0** | **%0** |
| **EXE / APK üretimi** | **%0** | **%0** |

**Yüzdeler kaynak olgunluğu tahminleridir, gerçek cihaz kabulü değildir.**

## Kalan blocker ve sıradaki teknik aşama

- Hakları uygun gerçek EN→TR MarianMT model dosyalarını edinebilmek,
  kullanıcı Windows donanımında CTranslate2 testini tamamlamak.
- Bağımsız PS5 Remote Play görüntü aktarımını çalıştırmak (mevcut DDP
  keşfi tek başına yetmez). Ekranda zaten görüntü veren bir Windows
  istemcisini yakalamak yalnız ara prototip olabilir.
- Windows EXE ve Android 9 APK'sını gerçek derleme araçlarıyla üretip
  ONVO HDMI üstüne çizim iznini fiziksel cihazda kabul etmek.
- Gerçek PS5 hızlı diyalog kayıtlarında gecikme, kaçırılan diyalog, OCR
  doğruluğu ve FPS ölçümü. Tek kare kuyruğu eski diyaloğu bastırırken
  her hızlı repliği yakalama garantisi vermez.

Başka bir altyazı uygulamasının kodu/oyun metin paketi/markası eklenmemiştir.
