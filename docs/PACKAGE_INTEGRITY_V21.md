# CrPlaystationSubs v0.21.0-dev — kaynak / SHA-256 bütünlüğü

- 0.20.0-dev arşivindeki dosyalar: **313**
- Kaldırılan önceki dosya: **0**
- Güncellenen önceki dosya (kod, belgeler, test logları): **43**
- SHA-256 içeriği birebir korunan önceki dosya: **270**
- Yeni dosya (bu rapor hariç): **183**
- Yeni dosyalar içinde ürün ve test kodları, `test-output-v21` altındaki 100 bağımsız modül logu bulunur.
- ZIP dosyalarının her biri SHA-256 manifestiyle doğrulanır; manifest kendisini kapsamaz.
- **397/397 Python testi**; 100 modül, 0 atlama/timeout/hata. **104/104 Java host** kontrolü, Android Java stubları ile 48 dosyanın sözdizim ve tür denetimi geçti.
- Gerçek MarianMT model ağırlığı, native Windows EXE, Android APK ve fiziksel PS5/ONVO testleri **yoktur**.

## Değişen orijinal dosyalar
- `CHANGELOG.md`
- `README_TR.md`
- `WORK_ICIN_ANA_PROMPT.md`
- `android-tv/app/build.gradle`
- `scripts/build_release_windows.ps1`
- `scripts/prepare_and_build_windows.ps1`
- `windows/crps/__init__.py`
- `windows/crps/engine.py`
- `windows/crps/gui.py`
- `windows/crps/lan.py`
- `windows/crps/translation.py`
- `windows/portable/CrPlaystationSubs.pyz`

## Yeni kaynak ve testler (loglar hariç)
- `VERIFY_RELEASE_WINDOWS.cmd`
- `docs/ANDROID_STUB_COMPILE_V21.log`
- `docs/JAVA_HOST_TESTS_V21.log`
- `docs/STATUS_20261115_PHASE21.md`
- `docs/TEST_REPORT_20261115_PHASE21.txt`
- `docs/test-output/batch-32.log`
- `docs/test-output/batch-33.log`
- `scripts/run_python_verified.py`
- `windows/crps/inference_backoff.py`
- `windows/crps/release_bundle.py`
- `windows/crps/translation_resources.py`
- `windows/tests/test_ct2_thread_budget_v21.py`
- `windows/tests/test_lan_truncated_post_v21.py`
- `windows/tests/test_live_model_install_gui_v21.py`
- `windows/tests/test_neural_recovery_v21.py`
- `windows/tests/test_real_apksigner_gate_v21.py`
- `windows/tests/test_release_integrity_v21.py`
- `windows/tests/test_verified_runner_v21.py`
- `windows/verify_release.py`
