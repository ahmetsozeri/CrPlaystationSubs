# CrPlaystationSubs v0.44.0-dev — 16 Kasım 2026

**Yalnız tam kaynak teslimi.** Bu pakette gerçek MarianMT ağırlığı, Windows 11 `.exe`, Android SDK ile üretilmiş `.apk`, fiziksel PS5 veya ONVO HDMI kabul kanıtı bulunmuyor. Kaynakta değişiklik ve host testlerinin başarıları ile gerçek ürün kabulü karıştırılmamalıdır.

## Değişen gerçek kaynak

- `windows/verify_release.py`: Birleştirilmiş Windows/Android artefaktı için SDK `aapt2 dump badging` ile gerçek APK'nin `applicationId`, `minSdk=26`, `targetSdk=32`, `versionCode`, `versionName` değerleri Android Gradle kaynak sürümüyle **tekrar** karşılaştırılıyor. Resmî `apksigner` imzası **ve** bu kontrol geçmeden native dağıtım manifesti yazılmıyor.
- `windows/crps/release_bundle.py`: `source_identity_verified` bayrağı ve gerçek-zamanlı 1600 ms / 3 deneme metriklerini gerektiren native rapor denetimi. Eski/eksik/çelişkili raporlar üretim dağıtımı sayılamıyor. Yavaş CPU sonucunu başarısız performans olarak ayrı tutuyor; işlevsel çeviri kanıtıyla karıştırmıyor.
- `scripts/prepare_and_build_windows.ps1` ve `.github/workflows/native-release.yml`: Yeni `--aapt2` zorunlu kanıt zinciri hem kullanıcı Windows derlemesinde hem iki bağımsız GitHub Actions artefaktının birleştirildiği işte çalıştırılacak. İş akışı **yazıldı, GitHub üzerinde çalıştırılmadı**.
- `scripts/build_release_windows.ps1`: PyInstaller Windows EXE için OCR, MarianMT ve uçtan-uca pipeline çalıştırma testlerine ayrı **120 / 240 / 240 saniye zaman sınırı** ve süreç ağacını sonlandırma eklendi. Önceki sınırsız `Start-Process -Wait` beklemesi yerine açık bir hata üretiyor.
- `windows/crps/translation.py`: Gerçek frozen EXE'de yalnız CT2 + MarianTokenizer kullanılırken paketlenmeyen PyTorch/TF/Flax'in Transformers tarafından otomatik yüklenmesi önleniyor. Normal kaynak model dönüştürmesi etkilenmiyor. **Bu davranışın Windows EXE kabulü henüz yok**.
- `windows/tests/test_native_artifact_qa_v44.py`: Yeni rapor, APK kimliği, sahte başarılı hız bildirimi, frozen runtime bağımlılıkları ve Windows derleme regresyonları. Bunlar **sahte APK/EXE fixture testleridir**.

## 0.43 → 0.44 kaynak olgunluğu tahminleri

| Modül | v0.43 | v0.44 | Fiziksel / native kanıt |
|---|---:|---:|---|
| Windows UI ve paketleme kaynakları | %98 | %98 | Gerçek Windows EXE yok |
| Diyalog sıralama / zamanlama | %99 | %99 | Gerçek PS5 gecikme yok |
| Windows–TV LAN | %99 | %99 | Yalnız host LAN |
| OCR / görünür Remote Play yakalama | %99 | %99 | Gerçek PS5 kareleri yok |
| MarianMT entegrasyonu | %98 | %98 | Pretrained çıkarım yok |
| Android TV / eşleştirme kaynakları | %92 | %92 | Android SDK APK ve ONVO yok |
| Bağımsız PS5 protokol alıcısı | %0 | %0 | Yapılmadı |
| Gerçek pretrained MarianMT EN→TR | %0 | %0 | Yapılmadı |
| Gerçek Windows EXE / Android APK kabulü | %0 | %0 | Yapılmadı |

**Ürün genel bitiş oranı**: gerçek cihaz/motor kabul kapıları kapalıyken güvenilir biçimde yüzdelendirilemez. Kaynak olgunluğu yüzdeleri ürünün kullanılabildiği anlamına gelmez.

## Bu ortamın doğrulanmış engelleri

- Python 3.13/Linux; Java/JVM mevcut, Tesseract/FFmpeg mevcut; resmî model ağırlıkları ve `ctranslate2` yüklü değil.
- Android SDK, `sdkmanager`, `aapt2`, `apksigner`, Gradle ve Windows üzerinde gerçek PyInstaller/frozen EXE çalıştırma ortamı yok.
- `huggingface.co` indirmesi DNS çözümleme hatası veriyor. Resmî pretrained modelin gerçek nöral çıkarımı yapılmadı.
- PS5 ve ONVO Android 9 / HDMI girişine erişim yok. Aynı anda PS5 HDMI ve Windows Remote Play kullanımının fiziksel doğrulaması yok.

## Sonuç

v0.44 daha güvenilir Windows native derlemesi ve EXE/APK paket kabulü kaynak kodu içerir; ancak **kurulabilir uygulama teslimi değildir**. Bir sonraki ana kilometre taşı gerçek model indirme + CPU MarianMT çıkarımı + gerçek EXE/APK derlemesi; ardından HDMI üstü katmanın fiziksel kabulüdür. Bu kabul sağlanmadan kullanıcıya tamamlandı denmez.
