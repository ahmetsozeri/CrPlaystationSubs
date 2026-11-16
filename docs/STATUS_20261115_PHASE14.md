# CrPlaystationSubs — v0.14.0-dev teknik devir ve test durumu

**Tarih:** 15 Kasım 2026. **Önceki kaynak:** v0.13.0 tam ZIP (221 dosya). **Durum:** Orijinal kaynak uygulaması; çalışır bitmiş PS5/ONVO ürünü değil.

## Bu turdaki somut değişiklikler

**A. İlk kez aynı testte gerçek video–Java zinciri.** `windows/tests/test_video_to_java_lan_v14.py` ve `android-tv/tests/jvm/VideoToTvWireProbe.java` ile kullanıcı verisi veya oyun içeriği olmaksızın proje içinde hazırlanmış 6 İngilizce cümle geçici MP4'e yazıldı. Gerçek FFmpeg+Tesseract, üretim `VideoReplayMonitor`/`CaptionEngine`/SQLite/`EventBus`/`LanServer` kodlarını kullandı. Java tarafı gerçek üretim `ApiClient.java` sınıfıyla TCP üzerinden PIN aldı, Türkçe UTF-8 alt yazıları doğru ve monoton sırada aldı, kalan gösterim süresini kontrol etti ve sunucuya ACK gönderdi. Test ortamında Android `org.json` için açıkça belirtilen test ayrıştırıcısı kullanıldı. Bu, gerçek PS5 veya ONVO testinin yerine geçmez.

**B. Kullanıcının Windows bilgisayarı için somut kabul denetimi.** `windows/crps/acceptance.py` ve `windows/acceptance_check.py`: gerçek Tesseract ile yerel ve özgün metin görseli OCR, açık Windows penceresindeki tek kareyi (sadece Windows'ta) görüntü değeri açısından kontrol, gerçek seçili model ile (yalnız model kuruluysa) nöral EN→TR çıkarım kontrolü. Rapor `confirmed`, `blocked` veya `not_checked` döndürür. Test sırasında görüntü/hassas bilgi buluta gönderilmez. Bağımsız PS5 alıcısı `blocked`, ONVO HDMI/cihaz kabulü `not_checked` olarak kalır. 

**C. Windows kurulum yolu güvenliği.** `windows/setup_model_windows.ps1`, `windows/build_windows.ps1`, `scripts/build_release_windows.ps1` artık otomatik yanlış Python 3.x yorumlayıcısını seçmek yerine **64-bit 3.12 sonra 3.11** tercih eder. Bu, model/EXE'nin derlendiği anlamına gelmez: PowerShell betikleri fiziksel Windows'ta çalıştırılmadı.

**D. Kullanıcıya dönük seçenekler.** Windows arayüzünde **“Gerçek kabul koşullarını kontrol et”** düğmesi ve Python ZIPAPP'de `--acceptance` komutu. Kaynak başlatıcısı bir EXE değildir.

## Geçen testler

| Test | Sonuç | Sınır |
|---|---|---|
| Python regresyon | **268/268**, 72 modül, 24 grup, atlanan yok | Testlerin çoğu mock/sentetik; bazıları gerçek FFmpeg/Tesseract/SQLite/HTTP |
| Java host testleri | **64/64 assertion** | Android işletim sistemi / SDK ve fiziksel TV değil |
| Gerçek video → gerçek Python LAN → Java alıcı | **Başarılı** | Geçici sentetik video; hazır Türkçe bellek, nöral model yok |
| Gerçek Tesseract OCR hazır mı | **Başarılı** | Kendi ürettiğimiz İngilizce metin görüntüsü |
| Portable Python `--selfcheck` + GUI smoke | **Başarılı** | Linux/Xvfb, Windows EXE değil |
| Gerçek Windows Remote Play görünür kare | **Test edilmedi** | Windows/PS5 yok |
| Gerçek MarianMT/Qwen EN→TR inference | **Test edilmedi** | Model dosyaları/CT2 yok |
| Windows EXE / Android APK | **Derlenmedi** | Windows/Android SDK yok |
| ONVO HDMI üzerinde altyazı | **Test edilmedi** | Gerçek TV yok |

Test izleri `docs/test-output/summary.json` ve 24 adet `batch-NN.log`; Java assertion sonuçları `docs/JAVA_HOST_TESTS_V14.log`.

## Önceki → güncel tahmini modül kaynak olgunluğu

| Modül | v0.13 | v0.14 |
|---|---:|---:|
| Windows arayüzü | %81 | %83 |
| Diyalog ve öncelik yönetimi | %98 | %98 |
| Windows–TV yerel ağ | %95 | %96 |
| OCR / video yakalama | %92 | %92 |
| Çevrimdışı model altyapısı | %81 | %81 |
| Android TV kaynakları | %70 | %70 |
| Gerçek bağımsız PS5 oturumu | %0 | %0 |
| Gerçek nöral EN→TR kabulü | %0 | %0 |
| Gerçek Windows EXE/Android APK kabulü | %0 | %0 |

Bu oranlar **tahmini kaynak hazırlığıdır**, çalışan ürünün tamamlanma oranı değildir.

## Hâlâ kapanmayan kapılar

Gerçek PS5/Windows Remote Play görüntüsü, gerçek EN→TR model ağırlıkları, Windows EXE derlemesi, Android APK ve ONVO HDMI üst katman görüntüsü **doğrulanmadı**. Görünür Windows penceresini OCR ile okumak gerçek bir Remote Play alıcısı geliştirmek demek değildir. Yerel HTTP LAN şifreli değildir; yalnız güvenilen yerel ağda kullanılmalı. Gerçek model kurulumu için ağ/model lisansı ve uygun cihaz gereklidir; sonuçlar performansla birlikte ölçülmeden ``%100`` denilmez.

## Tekrarlanabilir adımlar

`python windows/acceptance_check.py` (yalnız Windows'ta gerçek görünür pencere testi yapabilir), `python windows/portable/CrPlaystationSubs.pyz --acceptance` (Python gerektirir), `PYTHONPATH=windows:windows/tests python -m unittest windows.tests.test_video_to_java_lan_v14 -v`, `bash scripts/run_java_host_checks.sh`.
