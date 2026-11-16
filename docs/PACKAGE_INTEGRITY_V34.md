# CrPlaystationSubs v0.34.0-dev — Kaynak paket bütünlük raporu

- Kaynak referansı: `CrPlaystationSubs_0.33.0-dev_TAM_KAYNAK_20261116.zip` — **706 dosya**
- Kaldırılan önceki dosya: **0**
- Değişen eski dosya: **57** (SHA manifesti dahil)
- Yeni dosya (bu rapor ve son manifest yenilemesi hariç): **12**
- Python son tam regresyon: **529/529**, 124 modül, 42 grup, 0 atlanan
- Android Java host: **141/141** kontrol; **49** üretim Java dosyası test API sınıflarıyla derlendi
- Başlatıcı Python .pyz sürüm/selfcheck ve Linux sanal GUI açılış testi başarılı. Native Windows EXE DEĞİL
- Model, PS5, ONVO gerçek HDMI, APK veya Windows EXE kabulü YAPILMADI

## Yeni dosyalar (rapordan önce)

- `android-tv/tests/jvm/ConnectionQueueGenerationTest.java`
- `android-tv/tests/jvm/ConnectionReplacementTest.java`
- `android-tv/tests/jvm/PairedHostSwitchWireTest.java`
- `docs/ANDROID_HOST_COMPILE_V34.log`
- `docs/INITIAL_FAILURE_V34.log`
- `docs/JAVA_HOST_TESTS_V34.log`
- `docs/PACKAGE_INTEGRITY_V34.md`
- `docs/PYTHON_REGRESSION_V34.log`
- `docs/STATUS_20261116_PHASE34.md`
- `docs/TV_REPAIR_AND_FAILOVER_V34.md`
- `docs/test-output/batch-42.log`
- `windows/tests/test_tv_repair_switch_v34.py`

## Doğrulama

ZIP üretiminden sonra tüm üyeler CRC ile; manifestte listelenen her üye ise ZIP içinden tekrar alınan SHA-256 ile doğrulanır. Eski sürümdeki bütün üyeler dosya adıyla korunur. SHA manifesti kendi kendisini hashlemez.
