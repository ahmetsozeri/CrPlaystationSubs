# CrPlaystationSubs — 9. aşama gerçek geliştirme ve kabul raporu

**Tarih:** 2026-11-15  
**Sürüm:** `0.9.0-dev` — **TAM KAYNAK, ÇALIŞIR SON ÜRÜN DEĞİL**

## Aşama kararı

Bu turda gerçek üretim kaynaklarına uygulanan düzeltmeler ve çalıştırılmış host testleri teslim edildi. Kullanıcı hedefi olan **PS5 görüntüsü → İngilizce OCR → gerçek çevrimdışı nöral EN→TR → ONVO HDMI üstü Türkçe altyazı** zincirinin tamamı kanıtlanmadı. Kullanılabilir Windows EXE ve Android APK üretilmedi. Gerçek PS5 oturumu/ONVO erişimi bulunmuyor; gerçek MarianMT/Qwen ağırlıkları bu çalışma ortamında indirilemedi (DNS/erişim engeli). Dolayısıyla **tamamlandı, %100, çalışır ürün** iddiası yoktur.

## Somut kod değişiklikleri

1. `windows/prepare_offline_model.py`: resmî MarianMT ağırlıkları için SafeTensors tercih edildi; pickle checkpoint varsayılan indirmede reddedildi. Dosyanın SafeTensors başlığı ve model/tokenizer gereksinimleri kontrol edilir. Gerçek EN→TR smoke-test başarılı olmadıkça yeni model etkinleştirilmez. Model aktivasyonu sırasında ayarların kaydı başarısız olursa önceki sağlam sürüm geri yüklenir; çözülmemiş önceki yedek sessizce silinmez.
2. `windows/crps/capture.py`, `windows/crps/gui.py`, `windows/crps/settings.py`: görüntü örnekleme varsayılanı 6'dan 12 FPS'e yükseltildi; 6/10/12/15/20 FPS seçimi eklendi. Daha yüksek FPS CPU yükünü artırabilir; oyun üzerinde kıyas ölçümü yapılmadı.
3. `windows/crps/remote_play_window.py` ve Windows arayüzü: **zaten açık ve görünür** Windows Remote Play penceresini bulmak ve OCR kaynağı seçmek için yardımcı yol. Bu, PS5'in natif protokolüyle oturum açmaz, Sony uygulamasını otomatik kurmaz, korunan/siyah görüntüyü aşmaz. Gerçek Windows/PS5 ile çalıştırılmadı.
4. `windows/crps/lan.py`, `android-tv/.../ApiClient.java`, `OverlayService.java`: yalnız tanılama amaçlı, isteğe bağlı kimlik doğrulamalı `/api/v1/ack` alım onayı. Oturum ve olay kimliği doğrulanıyor; sınırlı kuyruk ve arka plan gönderimi var. TV yanıtı altyazıyı bekletmiyor. Ölçülen süre TV istemcisinin **altyazıyı kabul etmesi** süresidir, HDMI kare sunum gecikmesi değil.
5. `scripts/run_python_bounded.py`: uzun OCR/video testlerinde dış araç süre sınırına takılmayı açıkça raporlayan bölünmüş tüm-test çalıştırıcısı. Geçmeyen veya zaman aşımına uğrayan grup 'başarılı' sayılmaz; ayrıntılar `docs/test-output/` altındadır.
6. Windows ZIPAPP sürümü güncellendi (`windows/portable/CrPlaystationSubs.pyz`). Bu **EXE değildir**; Python ve OCR bağımlılıklarının varlığı gerekir.

## Otomatik testler

| Alan | Sonuç | Neyi kanıtlar? | Neyi kanıtlamaz? |
|---|---|---|---|
| Python testleri | **210/210, 0 skipped**, 59 test modülü, 20 grup | Üretim Python algoritmaları, gerçek SQLite, gerçek localhost HTTP, gerçek FFmpeg/Tesseract kullanılan testler ve regresyonlar | PS5 donanım oturumu, gerçek MarianMT/Qwen inference, ONVO üzerindeki sonuç |
| Java host testleri | **47 kontrol başarılı** | Android'den bağımsız sıra/yeniden deneme/ağ istemcisi kodu, localhost HTTP protokolü | Android SDK derlemesi, overlay ve TV fiziksel kabulü |
| Windows arayüzü | Sanal ekran smoke testi geçti | Tk arayüzünün host koşullarda açılması/kapanması | Windows 11 gerçek masaüstü, gerçek Remote Play pencere görüntüsü |
| Taşınabilir Python başlatıcı | `--selfcheck` ve sanal GUI smoke geçti | Kaynaktan Python ZIPAPP'nin çalışması | Windows EXE, bütün bağımlılıklar pakete gömülü dağıtım |
| Model SafeTensors/rollback | Sentetik testler geçti | Dosya doğrulama, yedek/ayar koruma mantığı | Gerçek modelden Türkçe cümle üretimi |
| TV alım onayı | Loopback + Java stub geçti | Kimlik doğrulama / sıra yönetimi | HDMI üzerinde gerçekten gösterim süresi |

Test toplamı ve loglar: `docs/test-output/summary.json` ve 20 adet `batch-XX.log`. Android için: `bash scripts/run_java_host_checks.sh`.

## Modül bazında önceki / güncel tahmini kaynak olgunluğu

| Modül | v0.8 | v0.9 |
|---|---:|---:|
| Windows arayüzü | %76 | **%78** |
| Diyalog / sıra yönetimi | %96 | **%96** |
| Windows–TV yerel ağ iletişimi | %92 | **%94** |
| OCR / görüntü yakalama | %84 | **%86** |
| Çevrimdışı çeviri altyapısı | %70 | **%73** |
| Android TV kaynakları | %61 | **%64** |
| Gerçek bağımsız PS5 video oturumu | %0 | **%0** |
| Gerçek nöral EN→TR kabulü | %0 | **%0** |
| Windows EXE / Android APK derlemesi | %0 | **%0** |

**Uyarı:** Bunlar ölçülmüş ürün tamamlanma yüzdesi değil, kaynak altyapısı için iç tahminlerdir; modül yüzdeleri ortalanarak genel başarı oranı çıkarılamaz.

## Kritik ürün kabul blokajları

- **PS5 görüntüsü:** Yerel ağda DDP keşif kodu var ama yerel PS5 video oturumu yok. Görünür resmî Windows Remote Play penceresi üzerinden OCR seçimi bir alternatif ama gerçek Windows ortamında sınanmamış.
- **Çeviri:** Model hazırlayıcı var ama bu ortamda gerçek resmî MarianMT SafeTensors ağırlıkları bulunmuyor; Hugging Face'e DNS erişimi başarısız. Çalışan Türkçe nöral çıkarım kanıtı yok.
- **Dağıtım:** Windows üzerinde oluşturulmuş EXE ve SDK ile derlenmiş Android TV APK yok. Betikler var ama gerçek Windows/Android SDK üzerinde doğrulanmadı.
- **Fiziksel cihaz:** ONVO TV ve PS5'e uzaktan erişim yok; Android 9 overlay izni, HDMI katmanı, uzun oturum kararlılığı, gerçek oyun gecikmesi bilinmiyor.
- **Telif ve lisans:** CrPlaystationSubs uygulama kodları özgün MIT kaynaklar. Gerçek üçüncü taraf kütüphaneler ve model ağırlıkları eklenmeden önce lisans / gerekli bildirimler kontrol edilmeli. Başka uygulamanın kaynak, varlık veya paketleri dahil edilmedi.

## Sonraki gerçek kabul eşikleri

1. Resmî MarianMT model ağırlıklarının gerçek model smoke-test'ini geçmesi ve Türkçe cümle üretilmesi.
2. Windows 11'de görünür gerçek PS Remote Play akışı üzerinde OCR ve ölçülen hızlı konuşma başarısı.
3. Windows EXE ve Android TV APK'nın gerçek derlenmesi ve kurulması.
4. TV'de HDMI üst katmanı ve baştan sona gerçek oyun gecikmesinin ölçülmesi.

Bu koşullar olmadan “proje tamamlandı” iddiası kurulamaz.
