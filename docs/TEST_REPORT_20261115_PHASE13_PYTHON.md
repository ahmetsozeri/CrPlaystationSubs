# CrPlaystationSubs v0.13.0-dev — Python regresyon çıktıları

23 ayrı çalışma grubunda **257/257 test geçti; 0 skip**. Bu belge `docs/test-output/batch-01.log` ... `batch-23.log` ve `summary.json` kayıtlarından üretildi. Bu testler gerçek konsol veya yapay zekâ model ağırlığı yerine çoğunlukla host/sentetik girdiler kullanır.

| Grup | Test | Geçti |
|---:|---:|---|
| 1 | 8 | Evet |
| 2 | 14 | Evet |
| 3 | 11 | Evet |
| 4 | 12 | Evet |
| 5 | 5 | Evet |
| 6 | 13 | Evet |
| 7 | 17 | Evet |
| 8 | 9 | Evet |
| 9 | 28 | Evet |
| 10 | 8 | Evet |
| 11 | 12 | Evet |
| 12 | 15 | Evet |
| 13 | 18 | Evet |
| 14 | 8 | Evet |
| 15 | 5 | Evet |
| 16 | 12 | Evet |
| 17 | 6 | Evet |
| 18 | 11 | Evet |
| 19 | 11 | Evet |
| 20 | 6 | Evet |
| 21 | 7 | Evet |
| 22 | 12 | Evet |
| 23 | 9 | Evet |

**Gerçek entegrasyon:** `test_python_java_wire_v13.py`, gerçek Python `LanServer` ve gerçek Java `ApiClient` kaynaklarıyla localhost HTTP işlettirdi; Android JSON veri sınıfı test derlemesinde yerel JVM uyarlamasıdır.

**Sınırlamalar:** Yerel MarianMT/Qwen gerçek çıkarımı yapılmadı; bağımsız PS5 stream, gerçek Windows UI, APK ve ONVO HDMI testi yapılmadı.
