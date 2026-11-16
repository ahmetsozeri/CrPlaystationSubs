# CrPlaystationSubs v0.40.0-dev — 16 Kasım 2026

**Gerçek durum:** Kaynak geliştirme sürümü. Bu Linux ortamında `huggingface.co` ve `dl.google.com` DNS üzerinden çözümlenemedi. Resmî pretrained 469717280 byte MarianMT weights dosyası edinilemedi, `ctranslate2`, Android SDK/Gradle ve Windows PyInstaller native build araçları mevcut değil. Fiziksel PS5/ONVO Android 9'a erişim olmadı. Ürün tamamlandı iddiası yok.

## Gerçek kod değişiklikleri

1. `scripts/ensure_python_windows.ps1` **yeni**: Windows build önce 64-bit Python 3.11/3.12 arar. Yoksa kullanıcı açık onay verirse resmî `Python.Python.3.12` WinGet paketini yüklemeye çalışır; kurulum sonrasında PATH aynı oturumda yenilenir. `scripts/prepare_and_build_windows.ps1`, model setup ve EXE builder tarafından paylaşılır. Lisans kabulü veya kurulum gizlice yapılmaz.
2. `windows/setup_model_windows.ps1`, `scripts/build_release_windows.ps1`, `windows/build_windows.ps1`: `py.exe` bulunmayan Windows sistemlerinde Python 3.11/3.12 (64-bit) doğrudan `python.exe`/sürüm takılı çalıştırıcıdan bulunabilir; uygun sürüm dışında paketleme reddedilir. Yeni kod yalnız Windows üzerinde çalışınca gerçek destek kanıtı oluşur.
3. `scripts/ensure_jdk_windows.ps1` **yeni**: JDK 17/21 `java`+`javac` gerçek sürümünü sınar; `JAVA_HOME` kurar. Bulunmazsa kullanıcı onaylı WinGet `EclipseAdoptium.Temurin.17.JDK` yüklemesi için açıkça sorar; zorla lisans kabulü/otomatik yükseltme yok. `scripts/build_tv_windows.ps1` ve `scripts/prepare_android_sdk_windows.ps1` aynı hazırlığı kullanır. Windows üzerinde native yürütülmedi.
4. `windows/crps/capture.py`: gerçek Windows `WindowFromPoint/GetAncestor` ile görünür Remote Play OCR ROI merkez+4 köşe, **görüntü almadan önce ve sonra** kontrol edilir. Merkez açıkken kenarı başka uygulama kaplamışsa OCR başlamaz. Yazı/özel uygulama sızması ve yanlış çeviri ihtimali düşer; donanım kabulü değildir.
5. `android-tv/.../MainActivity.java`: kullanıcı yeni HDMI overlay denemesi başlatınca eski `hdmi_confirmed_epoch`, `hdmi_saw_caption`, `hdmi_report_model` sonuçlarını sıfırlar ve ekrandaki bilgiyi yeniler. Önceden alınan olumlu cevap, yeni bir başarısız/izin reddedilen deneyin kanıtı olarak gösterilmez.
6. Regresyon: mevcut gerçek Win32 mock test sözleşmeleri değişen çok-nokta kontrolü için yenilendi, *kısmi örtme* ve *görüntü alınırken örtme* yeni testleri ile Windows JDK/HDMI sıfırlama kaynak sözleşmeleri eklendi.

## Bu turda gerçek yürütülen testler

| Test | Sonuç | Sınır |
|---|---|---|
| Python bounded tam regresyon | **567/567**, 136 modül, 46 grup, 0 skip | Linux host/test-fixture; Windows native değil |
| Java host JVM | **166/166** | Android runtime/ONVO değil |
| Android Java API-stub compile | **52 kaynak başarılı** | Gerçek SDK, `.apk` değil |
| Tesseract OCR | **“We must leave now!” 178 ms** | Host sentetik resim, gerçek PS5 kareleri değil |
| Resmî model SHA kaynağı | Sabit revizyon / SHA yayın kaydı doğrulandı | 469717280 byte ağırlık indirilemedi |
| Gerçek pretrained EN→TR çıkarımı | **YAPILMADI** | Ağırlık + CT2 yok |
| Gerçek Windows `.exe` | **ÜRETİLMEDİ** | Windows derleme makinesi yok |
| Gerçek Android `.apk` | **ÜRETİLMEDİ** | Android SDK, Gradle yok |
| PS5 HDMI ile Remote Play / ONVO HDMI overlay | **YAPILMADI** | Fiziksel cihaz erişimi yok |

## Modül ilerlemesi (kaynak olgunluğu; gerçek kabul ayrı)

| Modül | v0.39 | v0.40 |
|---|---:|---:|
| Windows UI / paketleme kaynakları | 98% | 98% |
| Diyalog sıralama / zamanlama | 99% | 99% |
| Windows–TV LAN | 99% | 99% |
| OCR / görüntü yakalama kaynakları | 99% | 99% |
| MarianMT entegrasyon kaynakları | 98% | 98% |
| Android TV kaynakları / hazırlık | 90% | 91% |
| Gerçek bağımsız PS5 oturumu | 0% | 0% |
| Gerçek pretrained MarianMT kabulü | 0% | 0% |
| Gerçek EXE / APK native kabulü | 0% | 0% |

**Nihai ürünün genel tamamlanma yüzdesi kanıtlanamıyor.** Kritik platform riskleri: PS5 HDMI oyunu + Windows Remote Play aynı anda korunabilecek mi; ONVO Android 9 Android `TYPE_APPLICATION_OVERLAY` katmanını fiziksel HDMI girişinin ÜSTÜNDE çizebilecek mi. Bu riskler host testlerinde çözülemez. Önceki mimari kullanıcı onayı olmadan değiştirilmedi.
