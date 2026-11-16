# CrPlaystationSubs v0.28.0-dev — Gerçek kaynak geliştirme raporu

**Tarih:** 16 Kasım 2026 · **Başlangıç:** v0.27.0-dev tam kaynak (646 dosya).  
**Teslim türü:** Tam kaynak ZIP ve yeniden oluşturulmuş Python `.pyz`. Windows EXE veya Android TV APK **değildir**.

## Bu turda onarılan gerçek hatalar

### 1. Canlı Windows DirectShow OCR alanında tek sayılı kırpma

Daha eski bir sürümde **video dosyası** okuma için `crop:exact=1` uygulanmıştı; ama canlı Windows DirectShow/virtual-camera yolu (`windows/crps/video_devices.py`) hâlâ `crop=w:h:x:y,fps=n` komutu oluşturuyordu. FFmpeg YUV420p görüntülerde koordinatları ve boyutları çift sayılara yuvarlayabildiği için Python `RawRgbStream` farklı boyutlu kare bekleyip akışta takılabilir veya bozuk ham RGB kare okuyabilirdi.

Yeni kod `crop=w:h:x:y:exact=1,fps=n` oluşturuyor. Gerçek FFmpeg alt sürecinde YUV420p test kaynağından **x=9, y=11, 101×55** bölge çekilip tam 101×55 RGB görüntü alındı. Bu, gerçek PS5 veya Windows DirectShow donanım testi değildir.

### 2. Eski FFmpeg karelerinin yeni diyalog gibi okunması

v0.27, FFmpeg borusunda **en fazla bir kare** tutarak OCR işçisini bloke etmiyordu. Ancak bu son karenin ne zaman geldiği bilinmediğinden, Windows OCR işçisi uzun süre durmuş kaynağın eski piksellerini yeni bir altyazı gibi işleyebilirdi.

Yeni kod her **tam RGB kareye** `time.monotonic()` damgası ekler. `RawRgbStream.read()` varsayılan olarak **0,9 saniyeden eski** kareyi OCR'a vermez; yeni kareyi mevcut sınırlı timeout boyunca bekler. Süresi dolarsa önceki bağlantıyı sıfırlama/reconnect akışının kullanacağı açık hata oluşur. Kuyruk hâlâ **bir kare** ile sınırlıdır. Bu yaklaşım FFmpeg'in kendi iç tamponlarında oluşabilecek her gecikmeyi kesin olarak ölçemez; yalnız Python borusundan tamamlanmış karelerin yaşını doğrular.

Testte gerçek Python alt işlemi tek kare gönderip bekledi: yaşlanmış kare reddedildi, süre dolunca açık hata oluştu. Yeni ve güncel kare ayrı testte başarıyla okundu.

### 3. Windows'ta APK derlemesinden sonra sürüm sorgusunun bozulması

`scripts/build_tv_windows.ps1`, mevcut PowerShell klasörünü `android-tv` yapıyor. Ana Windows derleme zinciri (`scripts/prepare_and_build_windows.ps1`) sonraki adımda `python -c 'from crps import __version__'` çalıştırıyordu. Build Python ortamına kaynak `crps` paketi kurulmamışsa, **gerçek EXE ve APK oluşsa bile** bu son sürüm sorgusu klasör değişimi nedeniyle `ModuleNotFoundError` verebilirdi.

Yeni kod, Python sürüm sorgusuna proje içindeki `windows` kaynak dizinini açıkça `argv[1]` ile geçiriyor. Gerçek Python alt işlemini `android-tv` klasöründen çalıştıran testte doğru `0.28.0-dev` sürümü döndü. PowerShell scripti burada Windows üzerinde çalıştırılmadı.

## Doğrulama kapsamı

- Python: ****471/471 Python testi**, 112 modül, 38 grup, 0 skipped**. Ana rapor `docs/test-output/summary.json` ve gruplar `batch-*.log` içinde.
- JVM host: **104/104** Java kontrolü geçti (`docs/JAVA_HOST_TESTS_V28.log`).
- Android kaynak derlemesi: **48 Java dosyası** Android API test sınıflarıyla derlendi (`docs/ANDROID_SOURCE_STUB_COMPILE_V28.log`); **resmî Android SDK veya APK değil**.
- Python `.pyz --selfcheck`: `0.28.0-dev` doğru tanındı; Xvfb sanal GUI aç/kapat testi geçti. **Windows EXE değil**.
- Gerçek FFmpeg YUV420p tam kırpma ve kare yaşını bekleme: **5 yeni test**, tamamı geçti.
- Klasör bağımsız Windows sürüm sorgusu: **2 yeni test**, tamamı geçti.

## Modül kaynak olgunluğu (öznel, ürün tamamlanma yüzdesi değildir)

| Modül | v0.27 | v0.28 |
| --- | ---: | ---: |
| Windows arayüzü / dağıtım | %94 | %95 |
| Diyalog / sıra yönetimi | %98 | %98 |
| Windows–TV LAN | %98 | %98 |
| OCR / görüntü kaynağı kodu | %97 | %98 |
| Çevrimdışı model altyapısı | %94 | %94 |
| Android TV kaynak kodu | %78 | %78 |
| Doğrulanmış bağımsız PS5 video oturumu | %0 | %0 |
| Gerçek nöral MarianMT EN→TR çıkarım kabulü | %0 | %0 |
| Native Windows EXE + Android APK derleme kabulü | %0 | %0 |

## Hâlâ bitirilmesi gereken gerçek ürün koşulları

1. Sabitlenmiş resmî MarianMT ağırlıklarının edinilip gerçek CTranslate2 INT8 modeline dönüştürülmesi ve **gerçek Türkçe çeviri** çıkarımı. Bu ortamda `ctranslate2`, `transformers` ve model ağırlıkları bulunmuyor.
2. Gerçek Windows 11'de PyInstaller EXE ve resmî Android SDK/Gradle APK üretimi, EXE içindeki OCR/model smoke testleri, APK imzası ve dağıtım SHA-256 raporu.
3. Gerçek PS5 oyun görüntüsünün okunması; mevcut kaynak izinli/görünür bir harici Remote Play penceresine veya DirectShow kaynağına bağlı. **Bağımsız PS5 protokol istemcisi yok.**
4. ONVO Android 9'da `TYPE_APPLICATION_OVERLAY` katmanının **HDMI üstünde gerçekten görünüp görünmediğinin** fiziksel doğrulaması. Android TV cihazı bu oturumda yok; bazı üretici compositor'ları HDMI üstüne üçüncü taraf overlay göstermeyebilir.
5. Gerçek oyun konuşmalarında gecikme, eski altyazı ve kaçırılan diyalog ölçümleri.

**Sonuç:** Canlı video akışında kare boyutu ve bayat görüntü ile ilgili çalışma hataları, ayrıca Windows derleme raporunun klasör bağımlılığı giderildi. Bu bir **kaynak geliştirme ve host testi** sonucudur; kullanılabilir son uygulama teslimi değildir.
