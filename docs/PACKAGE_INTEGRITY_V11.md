# CrPlaystationSubs v0.11.0 — Paket ve kaynak bütünlüğü

- Referans: `CrPlaystationSubs_0.10.0-dev_TAM_KAYNAK_20261115.zip` (**191 dosya**).
- Yeni paket: **200 dosya** (8 yeni kaynak/test/belge/log + bu rapor).
- Referans kaynaklardan silinen dosya: **0**.
- Değiştirilen eski girdiler: **40** (README, kaynak kod, test logları, sürüm ayarları, manifest dahil).
- Eski girdilerin değişmeyenleri SHA-256 ile birebir korunmuştur.
- Yeni kaynak ve testler: `LatestCaptionUiBuffer`, Java host testi, resmî PyTorch ağırlıklarının güvenli tensor dönüştürme testi, sıcak SQLite önbelleği testi.
- Python regresyonu: **233/233**, 22 grup, atlanan 0.
- Java host kontrolü: **55/55**; Android OS veya fiziksel HDMI testi değildir.
- `docs/SHA256SUMS.txt` SHA-256 manifesti tüm paket dosyalarını, kendisini hariç tutarak listeler.
- ZIP CRC kontrolü ve SHA-256 manifest doğrulaması paket oluşturulduktan sonra tekrar çalıştırılır.
- **Gerçek PS5 / nöral model / Windows EXE / ONVO APK**: üretilmedi veya doğrulanmadı.
