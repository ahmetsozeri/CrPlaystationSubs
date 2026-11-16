# CrPlaystationSubs v0.26 — gerçek paket bütünlüğü

- Önceki tam kaynak ZIP: `CrPlaystationSubs_0.25.0-dev_TAM_KAYNAK_20261115.zip`
- Referans dosya sayısı: 631
- Eksilen dosya sayısı: **0**
- Eski dosyalardan değişen (SHA256SUMS manifesti dahil): **48**
- Yeni kaynak/test/doküman (bu rapor hariç): **6**
- Önceki ZIP'deki kaynak/test/dokümanların hiçbirisi kaldırılmadı.
- Java host testleri: **104/104** (fiziksel Android değil).
- Python host testi: **444/444** (36 batch, sıfır skip).
- Android kaynak derleme: 48 dosya test Android API sınıflarıyla geçti.
- Model ağırlıkları, native Windows EXE ve Android APK bu ZIP'te mevcut **değil**.

## Eklenen dosyalar
- `docs/ANDROID_SOURCE_HOST_COMPILE_V26.log`
- `docs/EXECUTION_ENVIRONMENT_V26.json`
- `docs/JAVA_HOST_TESTS_V26.log`
- `docs/STATUS_20261115_PHASE26.md`
- `scripts/ensure_tesseract_windows.ps1`
- `windows/tests/test_release_closeout_v26.py`

## Doğrulama

Bu rapordan sonra `docs/SHA256SUMS.txt` manifesti yeniden üretilir. ZIP
CRC ve manifestte listelenen her üyenin SHA-256 değeri ZIP üretimi sonrasında
yeniden okunarak karşılaştırılır. Manifest dosyası kendi kendini hashlemez.
