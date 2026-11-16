# CrPlaystationSubs v0.18.0-dev — ZIP kaynak bütünlüğü

Referans: `CrPlaystationSubs_0.17.0-dev_TAM_KAYNAK_20261115.zip`.

- Eski paket: **279** dosya
- Önceki dosyalardan kaybolan: **0**
- Eski dosyalardan kaynak/rapor içeriği değişen (SHA manifesti hariç): **42**
- SHA manifesti hariç eski dosyalardan birebir korunan: **236**
- Yeni dosya (bu rapor hariç): **12**
- Python regresyon: **324/324**, 87 modül, 29 test grubu, 0 skipped
- Java host: **104/104** onay; gerçek Android SDK/APK testi değildir
- Gerçek nöral EN→TR, bağımsız PS5 video ve fiziksel ONVO HDMI: **doğrulanmadı**

Yeni dosyalar/ölçümler:
- `docs/BASELINE_LIVE_CAPTURE_V17_1.json`
- `docs/BASELINE_LIVE_CAPTURE_V17_2.json`
- `docs/BASELINE_LIVE_CAPTURE_V17_3.json`
- `docs/LIVE_CAPTURE_V18_1.json`
- `docs/LIVE_CAPTURE_V18_2.json`
- `docs/LIVE_CAPTURE_V18_3.json`
- `docs/STATUS_20261115_PHASE18.md`
- `docs/TEST_REPORT_20261115_PHASE18.txt`
- `windows/benchmark_live_capture.py`
- `windows/crps/binary_selftest.py`
- `windows/tests/test_binary_postbuild_v18.py`
- `windows/tests/test_burst_ocr_v18.py`

Tam ZIP oluşturulduktan sonra bütün üyeler SHA-256 ile tek tek kontrol edildi;
CRC doğrulaması da çalıştırıldı. `docs/SHA256SUMS.txt` kendisi hariç tüm
ZIP üyelerini kapsıyor. Bu yalnız dosya bütünlüğü kanıtıdır; fiziksel
cihazda çalışabilirlik kanıtı değildir.
