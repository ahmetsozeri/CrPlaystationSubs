# v0.40.0-dev tam kaynak bütünlük doğrulaması

- Girdi: `CrPlaystationSubs_0.39.0-dev_TAM_KAYNAK_20261116.zip`; **863 arşiv girdisi**, CRC `testzip() = None`.
- Mevcut v0.39 içindeki her yolun yeni ZIP'te kaldığı; her dosyanın güncel SHA-256 manifestinde bulunduğu doğrulanmalıdır. Güncel kaynak değişiklikleri önceki sürümün byte-byte aynı olması gerekmez.
- Yeni dosyalar: `scripts/ensure_jdk_windows.ps1`, `scripts/ensure_python_windows.ps1`, üç Python source-contract testi, `docs/STATUS_20261116_PHASE40.md`, `docs/EXECUTION_EVIDENCE_V40.json` ve bu belge.
- Testler: Python 567/567 (136 modül, 46 grup); Java JVM 166/166; 52 Android Java kaynağı test-stub derleme geçti. Önceki raporlar arşivdedir.
- `docs/SHA256SUMS.txt` paket içindeki tüm diğer dosyaların hash'ini kapsar; manifestin kendisi döngüsel hash'e dahil değildir. ZIP CRC / manifest test edilir.
- Dosyalar **kaynak, doküman ve host test çıktılarıdır**. Bu ZIP gerçek model ağırlığı, Windows EXE, Android APK veya HDMI fiziksel kabul raporu içermez.
