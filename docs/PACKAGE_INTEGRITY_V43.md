# v0.43 tam kaynak ZIP bütünlüğü — 16 Kasım 2026

- Önceki v0.42 arşiv girdileri: **886**; CRC: başarılı.
- Yeni v0.43 kaynak girdileri: **900** (bu kayıt dahil); eski dosya kaybı: **0**.
- Yeni eklenen kaynak/rapor sayısı: **14**.
- `docs/SHA256SUMS.txt`: Bütün kaynak ve rapor dosyalarının SHA-256 değerleri (manifest dosyası hariç) yeniden üretildi.
- Tek ZIP: `CrPlaystationSubs_0.43.0-dev_TAM_KAYNAK_20261116.zip`.
- Gerçek EXE/APK, pretrained Marian ağırlıkları veya TV HDMI fiziksel kabulü **bu ZIP'te bulunmaz**.
- GitHub Actions workflow/yerel Windows builder gerçek binary için hazırlanmış ama burada çalıştırılamamıştır.
- Test: yeni native packager testleri 13/13, seçilmiş 45/45 Python,
  Java 184/184, Android Java stub 53/53, LAN bağımsız 11/11.
  Tam Python v0.43 regresyonu **LAN grubunda takıldığı için tamamlanmamıştır**;
  önceki 575/575 v0.42 raporu tarihsel olarak saklandı.
