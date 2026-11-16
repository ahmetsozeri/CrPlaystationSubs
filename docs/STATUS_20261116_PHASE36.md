# CrPlaystationSubs 0.36.0-dev — 16 Kasım 2026 — Gerçek durum

**Bu bir tam kaynak kod geliştirme paketidir; henüz kurulabilir son ürün değildir.**

## Bu turda gerçek değişen üretim kodu

1. `android-tv/.../MainActivity.java`, `OverlayService.java`: HDMI test isteği
   ile Android WindowManager'ın gerçekten overlay görünür hale getirmesi ayrı
   zaman damgaları oldu; başarısız başlatmanın eski test zamanını kullanarak
   yanlış kullanıcı gözlemi kaydetmesi engellendi. HDMI üstünde görünürlük
   **yalnız fiziksel ONVO gözlemiyle** doğrulanabilir.
2. `windows/prepare_offline_model.py`: elektrik/kesinti sonrası model klasörü
   yokken `.previous` yedeğini indirmeden önce gerçek MarianMT smoke ile kontrol
   ederek kurtarma; ayar yazılamazsa geri alma; iki aynı anda var olan model
   klasörünü sessiz silmeme. Kurulu modelin `--verify-existing-only` yolu da
   aynı kontrolü ve kurtarmayı kullanır.
3. `windows/crps/binary_selftest.py`, `scripts/prepare_and_build_windows.ps1`:
   gerçek native frozen EXE'nin iki örneklik MarianMT model yükleme ve
   inference sürelerini JSON kabul raporuna yazma; eksik kabul ölçümünde
   üretim başarısı bildirmeme. Ölçümler yalnız Windows EXE çalışınca gerçektir.
4. `windows/tests/test_model_recovery_v36.py`,
   `test_tv_hdmi_service_ack_v36.py`, `test_native_inference_timing_v36.py`:
   kaynak/journal state makinesi ve host fixture sınamaları.

## Gerçek yeniden test sonuçları

| Kontrol | Bu oturum sonucu | Gerçeklik sınırı |
|---|---|---|
| Python `scripts/run_python_bounded.py` | **540/540**, 43 batch, 0 atlanan | Tam son kaynak regresyonu; gerçek neural/EXE testi değil |
| JVM `scripts/run_java_host_checks.sh` | **160/160** | Java VM, Android değil |
| `scripts/compile_tv_android_stubs.py` | **52 Java dosyası** | Android API test stub'ları; APK değil |
| Tesseract 5.5.0 synthetic OCR | **confirmed**, **152–204 ms**, iki ayrı ölçüm | Gerçek OCR, yapay çizilmiş resim; PS5 oyunu değil |
| Gerçek CTranslate2 neural pretrained inference | **yapılamadı** | Ne model ağırlığı ne CTranslate2 kurulu |
| Windows 11 gerçek EXE | **yapılamadı** | Linux çalışma ortamı; Windows exe çalıştırıcısı yok |
| Resmî Android SDK ile APK | **yapılamadı** | SDK/Gradle kurulu değil; DNS ağ engeli |
| PS5 HDMI/Remote Play ve ONVO 9 kabulü | **yapılamadı** | Fiziksel cihaza erişim yok |

Bu oturumda `curl` resmî Hugging Face model adresi için
`Could not resolve host: huggingface.co` ile döndü. Resmî
`Helsinki-NLP/opus-mt-tc-big-en-tr` sabit SafeTensors ağırlığı indirilmedi;
SHA-256 gerçek dosya üzerinde yürütülemedi. Model çıktısı uydurulmadı.

## Kaynak olgunluğu (öznel tahmin, ürün tamamlanma oranı değil)

| Modül | v0.35 | v0.36 | Dayanak |
|---|---:|---:|---|
| Windows UI / paketleme | 97 | 97 | Binary kabulü değişmedi |
| Diyalog sırası / zamanlama | 99 | 99 | Mevcut sıralama korundu |
| Windows–TV LAN | 99 | 99 | JVM host kabulü korundu |
| OCR / görüntü yakalama | 99 | 99 | Tesseract OCR host doğrulandı |
| Çevrimdışı model entegrasyon altyapısı | 95 | 96 | Kurulum yedeği kurtarma / native rapor |
| Android TV kaynakları / eşleştirme | 87 | 88 | HDMI hazır olma gözlem kapısı |
| Gerçek bağımsız PS5 bağlantısı | 0 | 0 | Native alıcı hâlâ yok |
| Gerçek MarianMT EN→TR kabulü | 0 | 0 | Pretrained model çalıştırılmadı |
| Gerçek Windows EXE / Android APK kabulü | 0 | 0 | Hiçbiri üretilmedi |

Gerçek bitmiş ürünün tek bir genel yüzdesi kanıtlanmış değildir. Programın
kaynak kod kalitesi yüksek, ürünün üç kritik kabul kapısı hâlâ kapalıdır.

## Bir sonraki zorunlu ürün eşikleri

Gerçek pretrained modelin hash/CPU çıktısı; Windows 11 üzerinde
`BUILD_WINDOWS.cmd` ile EXE ve Android SDK 35/Gradle ile imzalı APK;
`NEURAL_BINARY_SELFTEST.json`, `PIPELINE_BINARY_SELFTEST.json`, imza ve
SHA raporu; ONVO'nun HDMI girişinde 60 saniyelik görünürlük kabulü;
PS5 HDMI + Windows Remote Play eşzamanlılığı ve gerçek OCR/çeviri gecikmesi.
Fiziksel testler yapılmadan bu kapılar başarılı sayılmamalıdır.
