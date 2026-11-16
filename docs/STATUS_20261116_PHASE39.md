# CrPlaystationSubs v0.39.0-dev — 16 Kasım 2026

**Durum:** Tam kaynak geliştirme paketi. Gerçek pretrained MarianMT çıkarımı,
Windows 11 PyInstaller EXE, Android SDK ile APK ve ONVO HDMI donanım
kabulü **bu ortamda yapılmadı**. Gerçek ürün henüz teslim edilebilir değil.

## Bu turdaki somut kod değişiklikleri

1. **Gerçek derleme zincirinin bağımlılık yükü azaltıldı.**
   `scripts/build_release_windows.ps1` artık `windows/setup_model_windows.ps1`
   tarafından hazırlanmış ve gerçek model için sınanmış `.venv` yorumlayıcısını
   yeniden kullanır. Aynı ağır CT2/Transformers bağımlılıklarını ikinci bir
   `.build-venv` içine zorunlu olarak tekrar indirmez. Bağımsız EXE geliştirme
   için `.build-venv` fallback korunur. `scripts/prepare_and_build_windows.ps1`
   gerçek EXE'yi derleyen yorumlayıcının yolunu doğrudan kullanır; eski/yamuk
   venv ile dağıtım denetimi yapılmaz. Bunlar PowerShell kaynak değişiklikleridir;
   Windows üzerinde henüz yürütülmedi.
2. **Native OCR → pretrained MarianMT → CaptionEngine → LAN ACK kabul zinciri.**
   `windows/crps/native_pipeline_selftest.py`, gerçek native Windows EXE'de
   resmî model ve iki önceden verilmiş İngilizce satır yanında üçüncü bir satırı
   *gerçek Tesseract OCR* ile görüntüden okur. OCR sonucu aynı gerçek CT2
   backend ve PIN eşlemeli localhost HTTP protokolü üzerinden iletilip ACK alır.
   `native_ocr_read_confirmed`, `ocr_to_neural_show_events`, `ocr_elapsed_ms`
   alanları olmadan / üç onaylı olay olmadan Windows build release geçemez.
   Sentetik görüntüyle yapılan bu kabul fiziksel PS5/ONVO HDMI kanıtı **değildir**.
   Burada sadece gerçek Tesseract ile sentetik kaynak okuma çalıştırılabildi;
   CT2 model çıkarımı çalıştırılamadı. Fixture ile yapılan 2 satırlık host
   localhost testleri native release kanıtı sayılmaz.
3. **Eski resmî ağırlık beyanı bulunmayan modellere engel.**
   `windows/crps/model_bundle.py` içindeki paketli model SHA doğrulaması,
   kaynağın `source_contract` alanı hiç bulunmadığında bile sabit resmî
   revizyon/ağırlık SHA-256 kimliği aranacak şekilde sıkılaştırıldı. Önceki
   `if source_contract in origin` kontrolünün atladığı legacy manifest açığı
   kapatıldı. Sahte model üretildi veya başarıyla çevrildi denmiyor.
4. **Regresyon:** v0.39 için 5 yeni host denetimi, eski mock fixture
   sözleşmelerinin uyarlanması ve yeni native OCR/LAN kabul alanları için
   negatif yayın testleri.

## Gerçekte yürütülen testler

| Kategori | Sonuç | Fiziksel sınırı |
|---|---|---|
| Python, tam bounded regresyon | **560/560**, 133 modül, 45 grup, 0 skip | Host/test doubles, pretrained model yok |
| Java host mantık ve gerçek localhost iletişim | **166/166** | Android runtime/ONVO değil |
| Android Java kaynaklarının test-stub derlemesi | **52 Java kaynağı geçti** | Gerçek Android SDK/APK değil |
| Gerçek Tesseract OCR | **We must leave now!**, yaklaşık **198 ms** | Üretilmiş görüntü; gerçek PS5 değil |
| Yerel model kaynağı/SDK erişimi | DNS çözümlenemedi | `huggingface.co`, `dl.google.com` |
| Gerçek pretrained MarianMT EN→TR | Yapılamadı | CT2 runtime ve model ağırlıkları yok |
| Gerçek Windows EXE | Derlenmedi | Windows 11 build makinesi yok |
| Gerçek Android APK | Derlenmedi | Android SDK/Gradle yok |
| PS5 Remote Play / ONVO HDMI | Gözlemlenmedi | Fiziksel cihaz erişimi yok |

Tam Python koşumu ilk denemede LAN grubunda zamana takıldı, o grup daha sonra
ayrı **11/11** geçti. İkinci tam koşum **45/45** grubu tamamladı ve
`docs/test-output/summary.json` dosyasına yazıldı. İlk zaman aşımı hiçbir
zaman bir başarı olarak sayılmadı.

## İlerleme — kaynak olgunluğu ile gerçek native kabul ayrı

| Modül | v0.38 | v0.39 |
|---|---:|---:|
| Windows UI / paketleme altyapısı | %98 | %98 |
| Diyalog sıralama / zamanlama | %99 | %99 |
| Windows–TV LAN | %99 | %99 |
| OCR / yakalama kaynakları | %99 | %99 |
| MarianMT entegrasyon altyapısı | %98 | %98 |
| Android TV uygulama kaynakları | %90 | %90 |
| Gerçek bağımsız PS5 alıcısı | %0 | %0 |
| Gerçek pretrained MarianMT çıkarımı | %0 | %0 |
| Gerçek native Windows EXE / Android APK kabulü | %0 | %0 |

Bu değerler öznel kaynak kod olgunluğu tahminidir, ürünün tamamlanma
oranı değildir. Genel ürün yüzdesi kanıtlanamaz. Bütün önceki kaynak
ve tarihsel belgeler tek kaynak ZIP'inde korunmuştur. Ürün kabulünü açacak
iki temel fiziksel risk: Windows'ta PS5 Remote Play ile HDMI oyununun aynı
anda korunması ve ONVO Android 9'un HDMI girişinin üstüne Android overlay
çizebilmesi. Bu riskler kaynak testleriyle çözülemez.
