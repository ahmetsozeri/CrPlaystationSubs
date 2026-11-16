# Gerçek video + çevrimdışı nöral çeviri kabul yolu — v0.19

Bu testin amacı **aynı oturumda** `yerel video -> gerçek FFmpeg -> gerçek Tesseract -> *kurulu* CTranslate2/MarianMT veya yerel Ollama -> Windows altyazı motoru` zincirini çalıştırmaktır. İstenirse aynı altyazılar yalnız özel LAN üzerindeki PIN ile eşleştirilmiş Android TV istemcisine de gönderilir.

**Önemli:** Test, PS5 Remote Play protokolüne bağlanmaz; konsol görüntüsü yerine **kullanıcının bilgisayarındaki yerel video kaydını** işler. Android TV'nin HDMI üzerine gerçekten yazı çizdiğini kanıtlamaz. Model ağırlıkları, üçüncü taraf uygulama kodu ve oyun konuşmaları bu kaynak ZIP'ine konulmamıştır.

## En kolay Windows yolu

1. Gerçek MarianMT'yi kurduktan sonra Windows arayüzünde OCR bölgesini belirle/kaydet. Resmî model ağırlıkları mevcut değilse kurulum ve test başarısız olabilir; bunun yerine sahte çeviri kullanılmaz.
2. `RUN_REAL_VIDEO_TEST.cmd "C:\Videolarim\kendi-klibim.mp4"` komutunu çalıştır. Daha önce oluşturulmuş native `release\CrPlaystationSubs\CrPlaystationSubs.exe` varsa onu, yoksa model kurucusunun oluşturduğu `windows\.venv\Scripts\python.exe` ortamını kullanır.
3. Sonuç yerel kullanıcı klasöründe `%LOCALAPPDATA%\CrPlaystationSubs\REAL_VIDEO_ACCEPTANCE.json` dosyasında oluşur. Başarısızlıklar `blocked` olarak kaydedilir.

Uygulamanın native EXE'si üretildiğinde aynı iş doğrudan şu komutla da yürütülebilir:

```powershell
.\CrPlaystationSubs.exe --accept-video "C:\Videolarim\kendi-klibim.mp4"
```

OCR koordinatları profilinizde saklanmış değerlerden alınır. Farklı çözünürlüklü bir kayıt için komut satırında `--left`, `--top`, `--width`, `--height` değerleri ayrıca verilebilir.

## Geliştirici / gerçek TV teslim zinciri

```powershell
cd windows
.\.venv\Scripts\python.exe real_video_acceptance.py "C:\Videolarim\kendi-klibim.mp4" `
  --left 300 --top 700 --width 1250 --height 170 --fps 8 `
  --serve-tv --report "C:\Videolarim\benim-kabul-raporum.json"
```

Bu kullanıcı tarafından seçilen portta LAN sunucusu açar, ekrana geçici eşleştirme PIN'i yazar ve video boyunca TV'ye çeviri olayları göndermeyi dener. TV'de PIN kullanılmazsa alım onayı ölçülmez. HTTP iletimindeki bir ACK, HDMI üzerinde gerçekten çizildiği anlamına gelmez.

## Kabul raporunun anlamı

- `replay_completed`: videonun analiz döngüsü süre sınırına takılmadan bittiği.
- `capture_frames`: gerçek FFmpeg karelerinin OCR tarafından ele alındığı sayı.
- `replay_accepted_lines`: güven eşiğinden geçen *İngilizce* OCR geçiş sayısı.
- `translated_show_events`: altyazı motorunun gösterim olayına dönüştürdüğü sonuçlar.
- `non_echo_outputs`: İngilizce girişle tamamen aynı olmayan model çıktıları. Türkçe dil/anlam kalitesini tek başına kanıtlamaz.
- `expired_or_skipped`: süresi dolduğu için atılan kare/konuşma ölçüsü; gerçek oyunda kayıplar olabilir.
- `p95_caption_pipeline_ms`: hostta OCR/çeviri motorunun kaydedebildiği gösterim gecikmesi; **TV compositor p95 değildir**.
- `tv_acks`: varsa yalnız Android istemcisinin kabul onayı; fiziksel görüntüleme değil.
- `status=neural_non_echo_output_observed`: *gerçek* nöral sağlayıcı yüklenmiş, video tamamlanmış ve bir veya daha fazla gecikmemiş/echo olmayan olay kaydedilmiş. Çeviri kalitesi, tüm konuşmaları yakalama, PS5 video bağlantısı ve HDMI kabulü **doğrulanmış sayılmaz**.
- `status=blocked`, `no_accepted_neural_captions`, `test_adapter_only`: gerçek nöral başarı olarak kabul edilemez.

Rapor varsayılan olarak oyuna ait konuşmaları veya kare görüntülerini saklamaz. `video_file` yalnız giriş dosyasının adını içerir. Kullanıcı seçmedikçe kimseye yüklenmez.

## Bu teslimde dürüst test sınırı

Gerçek `FFmpeg + Tesseract + Python HTTP server + PIN/ACK` testi özgün sentetik video ve test çeviri sağlayıcısıyla çalıştırıldı. Bunun rapor durumu **`test_adapter_only`**, nöral model kanıtı değil. Resmî MarianMT ağırlıkları bu Linux çalışma ortamında bulunmuyor, bu nedenle gerçek model + gerçek klip sonucu üretilmedi. Native Windows EXE / Android APK ve ONVO HDMI cihaz testi yapılmadı.

## Düzeltme: Tek piksel FFmpeg kırpma

FFmpeg'in varsayılan `crop=w:h:x:y` filtresi bazı YUV420p kaynaklarda tek boyutları ve koordinatları chroma örneklemesine göre çift sayıya yuvarlayabiliyor. Python ham video okuyucusu ise `width*height*3` tam RGB byte bekliyor. Bu, `truncated frame` hatasına ve sessiz altyazı eksilmesine neden oluyordu. `crop=w:h:x:y:exact=1` ile sınırlar tam korundu. 101×55 piksel / x=9,y=11 gerçek FFmpeg testi ve 850×125 videodan gerçek Tesseract okuma testi geçmiştir.
