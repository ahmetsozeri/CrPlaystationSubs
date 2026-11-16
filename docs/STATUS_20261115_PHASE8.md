# CrPlaystationSubs v0.8.0-dev — kaynak geliştirme ve doğrulama raporu

**Tarih:** 15 Kasım 2026  
**Teslim tipi:** Bütün kaynaklar + Python zipapp başlatıcısı. **Windows EXE veya Android TV APK değildir.**

## 1. Temel hedef ve dürüst kabul durumu

Kullanıcı, PS5 oyununu ONVO Android 9 TV'ye doğrudan HDMI'dan oynarken Windows 11 bilgisayarının bağımsız bir görüntü kaynağından İngilizce yazıyı yakalamasını, çevrimdışı Türkçeye çevirmesini ve aynı TV'ye yerel ağ üzerinden gecikmeden göndermesini istiyor. Programın kaynak kodu özgündür; başka bir altyazı uygulamasının kaynakları, arayüzü, logoları veya oyun metinleri bu paket içinde yoktur.

**Şu anda kanıtlanan:** Python altyazı motoru, gerçek host SQLite/HTTP, gerçek Tesseract ve FFmpeg ile oluşturulan özgün test videosu, Tk arayüzünün sanal ekranda açılması, Win32 pencere erişimi için kaynak ve host mock sözleşmeleri, Android kaynak modüllerinin bir kısmı için gerçek JDK derlemesi, bağımsız HTTP Java kodunun localhost ağ testi.

**Şu anda kanıtlanmayan:** Gerçek PS5 Remote Play video oturumu, gerçek MarianMT/Qwen ağırlıklarıyla nöral Türkçe çıkarımı, kurulu Windows EXE, Android APK ve fiziksel ONVO TV'nin HDMI üzerine katman basabilmesi.

Windows'ta başka bir uygulamada **zaten görünür** olan oyun/Remote Play penceresini OCR kaynağı olarak seçme seçeneği vardır. Korumalı/siyah ekran üreten pencerelerde bu çalışmayabilir; bu özellik bağımsız PlayStation bağlantısı değildir.

## 2. Bu turdaki somut kaynak değişiklikleri

### Canlı çeviri kritik yolu

- `windows/crps/machine_cache.py`: Modelden yeni gelen çeviriler, diske SQLite yazılmasını beklemeden yayınlanır. Sınırlı sıcak bellek/arka plan yazma kuyruğu (4096 sıcak sonuç; varsayılan 512 bekleyen); dolu kuyruk eski model **önbellek** kayıtlarını düşürebilir, canlı altyazıyı değil. Elle yapılmış düzeltmeler önceki gibi doğrudan, kalıcı SQLite işlemidir.
- `windows/crps/memory.py`: Oyun bazlı insan/paket ve model önbelleği sorguları için boyutu sınırlı olumlu/olumsuz LRU; yerel değişikliklerde açık geçersizleştirme. SQLite WAL ayarı her sorgu yerine veritabanının ilk açılışında yapılır. Başka işlem veritabanını dışarıdan değiştirirse açık programın LRU'su otomatik yenilenmez.
- `windows/crps/translation.py`: Sahne bağlamına göre AI kalite düzeltme önerisi (en fazla altı önceki İngilizce diyalog); kayıtlı/elle düzeltilmiş diyaloglar da sonraki cümlenin bağlamına girer; sahneler arası yanlış yeniden kullanım riskine karşı önbellek anahtarı önceki konuşmaların SHA-256 özetini de içerir. Qwen'in geç gelen sonucu **asla** güncel TV yazısını değiştirmez. Elle düzeltilen karşılıklar her zaman üstündür.
- Ollama'nın yalnız `127.0.0.1` HTTP uç noktasına bağlanması; ortam proxy'sini atlama ve uzak URL'ye HTTP yönlendirmesini reddetme.

### Kullanıcıya dönük Windows akışı

- `windows/crps/capture.py`: Win32 HWND/RECT/POINT fonksiyonlarının 64-bit imzaları düzeltildi; görünür pencere başlıkları listelenip kullanıcı tarafından seçilebiliyor. **Gerçek Windows 11 bilgisayarında test edilmedi**; ctypes imzaları test ortamı stub'larıyla incelendi.
- `windows/crps/gui.py`: MarianMT'nin ağır açılışı UI iş parçacığından çıkarıldı; Durdur sırasında geç açılan motorun yeniden başlaması engellendi. Pencere seçici, hakları uygun yerel model klasöründen kurulum seçeneği, oyun bazlı profil kaydet/yükle. Durdur/Başlat ve arka plan geçmiş yazarının kapanış yolu netleştirildi.
- `windows/setup_model_windows.ps1`: Daha önceden **yasal olarak edinilmiş** MarianMT snapshot klasörü `-LocalSource` olarak kabul edilebilir; ağırlıkları tekrar indirmek zorunda değildir. Python paketleri bu bilgisayarda kurulu değilse kurulmaları için internet gerekebilir. Model ancak gerçek iki İngilizce→Türkçe testini geçerse etkinleştirilir. **PowerShell Windows üzerinde çalıştırılmadı**.
- `windows/crps/capture.py`: Çok kısa, yüksek güvenli, ünlem/soru işaretli tek kelimelik konuşma birinci karede kabul edilir; belirsiz okuma ve normal HUD etiketleri için iki kare kontrolü korunur.
- `windows/crps/game_profiles.py`: OCR bölgesi, motor ve ilgili görünüm/performans tercihlerini yalnız yerel güvenli JSON dosyalarında saklar. Paket veri tabanını veya PSN kimlik bilgilerini kopyalamaz.
- `windows/portable/CrPlaystationSubs.pyz` ve `scripts/build_portable_pyz.py`: Tek dosyalık Python kaynak başlatıcısı. `py -3 CrPlaystationSubs.pyz --selfcheck` modeli/PS5'i varmış gibi göstermeden mevcut koşulları yazdırır. Bu bir `.exe` değildir; Python, Pillow/pytesseract, Tesseract ve gerekirse yerel model kullanıcı ortamında hazır olmalıdır.

### Windows–TV ve Android

- `windows/crps/lan.py`: PIN/token gerektiren yerel, salt okunur `/api/v1/history?limit=1..50` yolu, canlı altyazı long-poll kanalından ayrı. Veri kaynağı veya SQLite hatası HTTP 503 olarak temiz döner; yerel dosya yolları dışarı sızmaz.
- `android-tv/MainActivity.java` ve `OverlayService.java`: TV kumandasıyla yazı büyüt/küçült, alt boşluğu değiştir, arka planı aç/kapat, host+port eşleştirme ve ayrı konuşma geçmişini okuma; tercihler cihaz üzerinde tutulur. Android TV'ye özgü izin ve görüntü testi **henüz yapılmadı**.
- `android-tv/ApiClient.java`: Sayısal özel IPv4 LAN adresi dışındaki hedefler reddedilir. HTTP 30x yönlendirmeleri izlenmez; gelen yanıt boyutu sınırlandırılır. Gerçek Java HTTP sunucuları arasında localhost redirect denemesi ve 512 KB yanıt sınırı test edildi; JSON ayrıştırıcısı bu JVM testinde açıkça stub idi.

## 3. Tekrarlanabilir hızlı diyalog ölçümü

`windows/rapid_scene_benchmark.py` FFmpeg ile yalnız **bu projede oluşturulan kısa İngilizce cümlelerden** video hazırlar, gerçek Tesseract OCR yapar ve mevcut SQLite çeviri belleğinden hazırlanmış, bilinçli olarak basit Türkçe karşılıkları geçirir.

- 10 konuşma, her biri **500 ms**, gerçek FFmpeg/Tesseract + gerçek SQLite + gerçek EventBus: 10/10 gösterildi, doğru sıra. Host p95 deneylerinden biri yaklaşık 288 ms. P95 cihazın CPU yüküne göre değişir.
- 10 konuşma, her biri **250 ms**, aynı hat: 10/10 gösterildi, doğru sıra. Host denemesinde p95 yaklaşık 315 ms.
- Ayrıca 10 **tek kelimelik** yüksek güvenli ve ünlemle biten konuşma ("Run!", "Stop!" gibi), her biri **250 ms**: 10/10 gösterildi, doğru sıra, host p95 örnek ~269 ms. Belirsiz OCR okumaları için iki kare koruması sürer. Bu oynanan PS5 oyunu veya gerçek nöral çeviri gecikmesi **değildir**.
- Daha uzun, tekrar eden **30 konuşmalı** iki ayrı 250ms/satır stres denemesi: normal çok kelimeli konuşmalarda **30/30 doğru sıra**, p95 yaklaşık 440 ms; tek kelimelik yüksek güvenli kısa konuşmalarda **30/30 doğru sıra**, p95 yaklaşık 220 ms. Bu ölçümlerin JSON izleri `docs/RAPID_SCENE_V08_250MS_30.json` ve `docs/RAPID_SCENE_V08_250MS_SHORT_30.json` içinde. Bu rakamlar sistem yüküne göre değişebilir.
- Komutlar: `cd windows && python rapid_scene_benchmark.py --json`, `python rapid_scene_benchmark.py --json --frames-per-dialogue 2` ve tekrar denemesi için `--cycles 3` seçeneği.
- Bu ölçüm oyundaki her 250 ms altyazının garantili yakalanacağı anlamına gelmez; gerçek cihaz fontları, ışık, cihaz sürücüleri ve grafik koruması ayrıca test edilmelidir.

## 4. Gerçek testler ve test dubleleri

- 1.000 gerçek eşzamanlı `EventBus` çağrısının karışık sırayla gelişinde yeni konuşmanın korunması ve eski oturumun reddi testi geçti; bu sentetik sıra stresi gerçek TV oturumu değildir.
- Python `unittest` modül testleri: **son tam koşumun sonucu, ayrı iki grupta 190/190**. Bunların büyük kısmı stub/mock OCR/çeviri veya sentetik görüntülerle yapılan davranış testleridir; ayrıca gerçek SQLite, loopback HTTP, gerçek FFmpeg/Tesseract ve sanal X ekranında Tk denemesi vardır.
- Java host JVM: Android bağımsız algoritmalarda 16 sıra koruması + 9 yeniden deneme + 11 yazı stili; ayrıca `ApiClient` gerçek loopback HTTP ağında 7 kontrol (yalnız `org.json` host stub). **Toplam 43 kontrol**.
- Python portable zipapp oluşturuldu. `--selfcheck` çalıştı; ayrıca `--gui-smoke` seçeneğiyle uygulama **.pyz arşivinin içinden** sanal X ekranında açıldı/kapatıldı. Bu gerçek Windows `.pyz` testi değildir.
- Gerçek PS5 akışı, ONVO HDMI overlay, gerçek nöral inference, Windows EXE ve Android APK: **0 kanıt**.

## 5. Kaynak modülü tahmini ilerleme

Bu yüzdeler test edilmiş ürün tamamlanma oranı **değildir**; kaynak hazırlığının mühendislik tahminleridir.

| Modül | v0.7 önce | v0.8 güncel |
|---|---:|---:|
| Windows arayüzü | %69 | %76 |
| Hızlı diyalog/sıra koruması | %94 | %96 |
| Windows–TV yerel iletişim | %89 | %92 |
| OCR ve görünür görüntü yakalama | %82 | %84 |
| Çevrimdışı çeviri kaynak altyapısı | %63 | %70 |
| Android TV kaynakları | %53 | %61 |
| Gerçek bağımsız PS5 video oturumu | %0 | %0 |
| Gerçek MarianMT/Qwen EN→TR kabulü | %0 | %0 |
| Windows EXE + Android APK gerçek derlemesi | %0 | %0 |

## 6. Kritik blokörler ve zorunlu ürün kabulü

1. **PS5:** Sadece DDP keşif ve görünür Windows penceresi/DirectShow alternatifi var; bağımsız Remote Play video akışı yok. Gerçek konsol ile doğrulanmış uyumlu bir kaynak/uygulama gerekli.
2. **Model:** Gerçek MarianMT/Qwen ağırlıkları bulunmuyor, dış indirmeler ortam DNS kısıtlarına takılıyor. Gerçek EN→TR çıkarımı kanıtlanmadı.
3. **Windows:** Linux hostta native Windows EXE derlemesi ve özellikle RTX3060 üzerinde GPU/CPU performansı yapılmadı.
4. **Android:** Android SDK/Gradle/cihaz yok; APK derlenmedi; ONVO Android 9'da overlay izinleri veya HDMI üst katmanı doğrulanmadı.
5. **Lisans:** Proje kendi kaynakları için MIT lisanslı; bağımlılık ve modellerin dağıtım şartları EXE/APK için ayrıca kontrol edilmeli. Hazır telifli oyun metinleri paketlenmedi.

Bu engeller çözülmeden projeye tamamlandı denilmeyecek. Bir sonraki gerçek kazanım, doğrulanmış model ağırlıklarıyla gerçek EN→TR çıkarımı veya gerçek Windows/PS5 görüntüsü kabulüdür; yeni host regresyonları bu kilometre taşlarının yerini tutmaz.
