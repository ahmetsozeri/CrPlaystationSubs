# CrPlaystationSubs — İkinci geliştirme aşaması (14.11.2026)

**Sürüm:** `0.2.0-dev` — kaynak / doğrulama. **PS5 bağlantısı, gerçek nöral EN→TR çeviri ve dağıtılabilir EXE/APK henüz yoktur.**

## Bu aşamada çözülen gerçek sorunlar

1. **Hızlı OCR kabulü:** Güveni >= %90 olan en az iki kelimelik 9+ karakterli OCR satırı tek okumayla kabul edilebilir. Kısa/güveni düşük satır hâlâ iki tutarlı okuma gerektirir. Bir karelik OCR kaybı ekranı temizlemez; boşluk en az iki okuma ve 300 ms geçince kabul edilir. İlk görülme zamanı korunur.
2. **Yavaş yapay zekâ bekletirken hazır çeviriyi göster:** Yeni konuşmanın el ile düzeltilmiş / aynı modelle önbelleğe alınmış çevirisi varsa, bloklanmış nöral worker'ın sonlanmasını beklemeden güncel Türkçe gösterilir. Geç biten eski worker sonuca müdahale edemez. Test, bilinçli olarak bekletilen çeviri sürerken yeni konuşmanın yayınlandığını doğruladı.
3. **Nöral çıktı için ayrı veritabanı önbelleği:** `model_cache` tablosu oyun + model kimliğine göre ayrıdır; manuel düzeltmeleri asla geçersiz kılamaz. Aynı cümleyi tekrar çevirmek yerine hazır sonucu kullanma yoludur. Gerçek model ağırlığı bu teslimde yoktur.
4. **Durdur/Başlat TV oturum protokolü:** Eski kaynak sıra numarası yeni oturumu bloke ediyordu. Sunucu oturumunu sıfırlar, TV istemcisi `session` parametresini gönderir; aynı olay sıra numarasına rağmen farklı oturum `reset` üretir. Aynı Windows uygulama işlemi içinde TV eşleştirme token'ı korunur; 'Eşleştirmeleri iptal et' ile iptal edilir. Windows programı tamamen kapatılıp açıldığında yeniden eşleştirme gerekir.
5. **Kaynak yönetimi:** SQLite bağlantıları explicit close ile kapatılır. Eski testler geçmeye devam etti.
6. **Bağımsız görünür Windows pencere OCR seçeneği:** Başlığı belirtilen görünür Windows penceresinin *içeriğine göre* OCR koordinatları kullanılabilir. Bu yol Windows'ta açık ve görünür bir video penceresi gerektirir; doğrudan PS5 Remote Play alıcısı veya HDMI yakalayıcı değildir. Windows'ta fiziksel cihaz testi yapılmadı.
7. **Gerçek video OCR kıyaslama aracı:** `python -m crps.video_benchmark` yerel bir MP4/MKV dosyasını FFmpeg ile karelere ayırır, gerçek Tesseract ve aynı `SubtitleDebouncer` kodunu çalıştırır; kabul zamanlarını ve ortalama OCR süresini JSON raporlar. Sentetik üç diyaloglu H.264/MPEG-4 video testinde 3 konuşma da doğru sırada yakalandı. Bu sonuç gerçek oyun verisine genellenemez.
8. **GUI:** Geçerli gösterim sayısı, hazır çeviri sayısı, p95 gecikme; pencere başlığı, eşleştirme sıfırlama seçenekleri.

## Gerçekten çalıştırılan testler

`cd windows && python -m unittest discover -s tests -v`: **48 / 48 başarılı**.

| Test konusu | Kanıt tipi | Sonuç |
| --- | --- | --- |
| Mevcut 32 test | Gerçek Python/SQLite/yerel HTTP ve kontrollü sahte çeviri; bazı statik Android kontrolleri | Geçti |
| Hızlı OCR tek kare / düşük güven / bir kare boşluk | Gerçek stabilizer sınıfı, sentetik girdi | Geçti |
| Hazır çevirinin yavaş worker'ı geçmesi | Gerçek işleyici + SQLite + EventBus, yavaş AI mock | Geçti |
| Model önbelleği / manuel önceliği | Gerçek SQLite + yapay çeviri sağlayıcı | Geçti |
| Yeniden başlatma / aynı sıra numarası / oturum kimliği | Gerçek loopback HTTP + PIN token ve sunucu restart | Geçti |
| MP4 video → FFmpeg → Tesseract → OCR geçişleri | Gerçek FFmpeg ve Tesseract, **üretilmiş sentetik video** | Geçti, 3/3 |
| Windows GUI açılışı ve servis | Xvfb sanal grafik ekranı + gerçek yerel HTTP | Açıldı / çalıştı |
| Android Java derleme ve TV'de HDMI üst katman | YOK | Test edilmedi |
| Gerçek PS5 görüntü bağlantısı | YOK | Test edilmedi |
| Gerçek MarianMT/CTranslate2, Ollama/Qwen EN→TR | YOK | Model olmadığı için test edilmedi |
| Windows EXE / Android APK | YOK | Derlenmedi |

**Not:** Windows pencere başlığıyla yakalama kodu yalnız Windows'ta çalışabilir; bu ortam Linux olduğu için gerçek Win32/GPU pencere yakalama testi yok. Android kaynaklarındaki `session` takip değişimi statik olarak incelendi; Java/Android derlemesi ve gerçek Android 9 testi yok.

## Modül tahminleri: önceki → bu sürüm

Bu yüzdeler yalnızca geliştirilen **kaynak ve host test kapsamına ilişkin öznel olgunluk tahminidir**, kullanıcıda çalışan ürün yüzdesi değildir.

| Modül | Önceki | Güncel | Sınır |
| --- | ---: | ---: | --- |
| Windows kontrol arayüzü | %45 | %50 | Fiziksel Windows testi yok |
| Diyalog/yaş/öncelik motoru | %80 | %86 | Gerçek oyun hızlı konuşma testi yok |
| Windows–TV yerel ağ | %75 | %85 | Android gerçek TV testi yok |
| OCR / video testi | %55 | %64 | Hızlı sentetik videoda 3/3; oyun görüntüsü yok |
| Çevrimdışı çeviri altyapısı | %20 | %27 | Model ağırlığı yok; nöral çeviri %0 doğrulandı |
| Android TV alıcı kaynakları | %35 | %38 | APK/JVM derlemesi yok |
| Gerçek PS5 Remote Play | %0 | %0 | Video bağlantısı yok |
| Windows EXE / Android APK | %0 | %0 | Paketler üretilmedi |
| Fiziksel ONVO kabulü | %0 | %0 | Test edilmedi |

## Gerçek kabul için kalan işler

1. Hakları uygun bağımsız Remote Play/PS5 video alım yolu + gerçek konsol testi.
2. Gerçek lisanslı EN→TR model dosyası ve çevrimdışı 100 cümle kalite/hız testi.
3. Windows'ta kendi EXE kurulum paketi, Tesseract ve model varlıklarıyla çalışma testi.
4. Android SDK ile APK üretimi, ONVO'da HDMI overlay ve eşleştirme testi.
5. Gerçek 10 dakikalık hızlı diyalog kaydında OCR kaçırma, gecikme dağılımları (p50/p95) ve yanlış konuşma ilişkisini ölçme.

**Dış indirme durumu:** Hugging Face ve GitHub üzerinden bu ortamda dosya indirme denemeleri DNS hatası verdi. FFmpeg ve Tesseract bu çalışma ortamında mevcuttu. Android SDK/NDK ve Windows PyInstaller bu ortamda yoktu.
