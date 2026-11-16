# CrPlaystationSubs v0.31.0-dev — Paket bütünlük kanıtı

- Temel ZIP: `CrPlaystationSubs_0.30.0-dev_TAM_KAYNAK_20261116.zip`
- Önceki ZIP üyeleri: **673**
- Eksilen eski üye: **0**
- Değişen eski üye (ön güncelleme, manifest dahil): **50**
- Yeni dosya (bu rapor hariç): **8**
- Python regresyonu: **504/504**, 118 modül, 40 batch, 0 skipped.
- JVM host regresyonu: **104/104**. Android'in 48 Java kaynağı test API sınıflarıyla derlendi.
- Native Windows EXE, Android SDK APK, gerçek MarianMT ve fiziksel PS5/ONVO kabulü: **yapılmadı**.

## Eklenen dosyalar (rapor hariç)

- `docs/ANDROID_HOST_SOURCE_V31.log`
- `docs/JAVA_HOST_TESTS_V31.log`
- `docs/STATUS_20261116_PHASE31.md`
- `docs/VISIBLE_WINDOW_CAPTURE_V31.md`
- `docs/test-output/batch-40.log`
- `windows/tests/test_occlusion_recovery_v31.py`
- `windows/tests/test_visible_calibration_v31.py`
- `windows/tests/test_window_occlusion_v31.py`

## Doğrulama yöntemi

ZIP CRC'de hata olmaması; her ZIP üyesinin açılıp özgün kaynak dosyasının SHA-256
özetiyle karşılaştırılması; `docs/SHA256SUMS.txt` içindeki tüm özetlerin ZIP
içinden yeniden kontrol edilmesi; önceki **673 üyenin adının korunması**.
Manifest dosyası kendisini hashlemez.
