# CrPlaystationSubs 0.43.0-dev — 16 Kasım 2026

> **Kritik:** Kaynak kodu teslimi; gerçek EXE/APK veya pretrained MarianMT çevirisi başarılı çalıştırılmadı. GitHub Actions iş akışı oluşturuldu ama henüz çalıştırılmadı. Kaynak ZIP'i native kurulum dosyası değildir.

## v0.42'ye göre somut geliştirmeler

- `.github/workflows/native-release.yml`: Windows 2022 üzerinde iki bağımsız gerçek APK / EXE işi; başarılıysa üçüncü SHA-256 teslim işi. Modelin indirilmesi ve nöral kabulü EXE işinde zorunlu; APK işi Android SDK ve imza kontrolünü kullanır. **Kod hazır; CI job sonucu yok.**
- `scripts/package_verified_native.py`: Gerçek `DELIVERY_BUNDLE.json` raporu, SHA-256, EXE ve APK mevcudiyeti, model/OCR/LAN native test raporu, gerçek ZIP CRC ve her arşiv girdisi SHA kontrolü olmadan tam binary paketi kabul etmez. `BUILD_REPORT` fiziksel kabul bayrakları da denetlenir.
- `scripts/prepare_and_build_windows.ps1`: Windows'ta tek komutla native testler tamamlanırsa **tek tam binary ZIP** üretimi eklenmiştir; model atlandığında reddedilir.
- `scripts/build_release_windows.ps1`: Runtime'a gerek olmayan PyTorch/TensorFlow/JAX modülleri PyInstaller dışında bırakılır; Tesseract kurulumunda eksik olabilen lisans metni kaynakta Apache-2.0 yedeğiyle sağlanır. Gerçek frozen model testleri zorunluluğu korunur.
- `scripts/run_python_bounded.py`: Çocuk süreçlerin açık bıraktığı stdout PIPE yüzünden süresiz bekleme riskine karşı dosya çıktı ve süreç ağacı kapatma düzeltmesi. Linux hostta LAN test grubu ile sıra ilişkili tam test süiti sorunu devam etti; **tam regresyon geçti denmedi**.
- `windows/tests/test_verified_native_packager_v43.py`: 13 gerçek kaynak testi. Tamamen sahte fixture ile yapılan paket doğrulama testleri native binary kanıtı değildir.

## Modül ilerleme tablosu (kaynak olgunluğu tahminleri)

| Modül | Önceki 0.42 | Yeni 0.43 | Kanıt |
|---|---:|---:|---|
| Windows UI / native paketleme kaynakları | %98 | %98 | Yeni otomasyon kodu + host kontrolleri, Windows üzerinde derleme yok |
| Diyalog sıralama / zamanlama | %99 | %99 | Değişmedi |
| Windows–TV LAN | %99 | %99 | 11/11 host LAN testi |
| OCR / yakalama kaynakları | %99 | %99 | Gerçek Tesseract sentetik örnek, PS5 yok |
| MarianMT entegrasyon kaynakları | %98 | %98 | Derleme otomasyonu, gerçek pretrained inference yok |
| Android TV kaynakları | %92 | %92 | 53 stub kaynak derleme; gerçek APK yok |
| Gerçek bağımsız PS5 alıcısı | %0 | %0 | Eklenmedi |
| Gerçek MarianMT EN→TR kabulü | %0 | %0 | Checkpoint/runtime yok |
| Gerçek EXE/APK native kabulü | %0 | %0 | CI ve yerel native build çalıştırılmadı |

## Gerçek testler ve blokaj

- Java/JVM: **184/184 host assert** başarılı. Fiziksel Android/ONVO testi değildir.
- Android API stub derlemesi: **53 Java dosyası** başarılı; Gradle APK değildir.
- Seçilmiş Python kaynak/derleme/safe-model regresyonları: **45/45** başarılı; 13 yeni paketleme testi de buna dahildir.
- Üretim OCR adaptöründe gerçek Tesseract: `We must leave now!` sentetik örneği **174 ms**; PS5 oyun gecikmesi değildir.
- LAN HTTP entegrasyon grubu bağımsız: **11/11** geçti. Tüm `run_python_bounded.py` süiti 15. grupta tekrarlayan takılmalar nedeniyle sonuna ulaşmadı; eski 575/575 v0.42 sonucunu v0.43 sonucu olarak gösterme.
- Hugging Face, Android SDK ve Gradle URL'leri DNS çözümlenemedi; pretrained model ve Android SDK/Linux native ortam yok. CTranslate2 kurulu değil. Windows/PS5/ONVO cihazları mevcut değil.

**Sonraki asıl kilometre taşı:** Windows ortamında veya hazırlanmış CI workflow üzerinden gerçek model + EXE ve APK derlemesinin başarı raporunu elde etmek, ardından ONVO HDMI fiziksel ekran kanıtını almak. Teslim yalnız kaynak/otomasyon olarak tanımlıdır.
