# v0.46 gerçek EXE + APK: taşıma bütünlüğü kontrolü (16 Kasım 2026)

> **Önemli:** GitHub native build geçti; fakat önceki sohbet içi yaklaşık 288 MB
> ZIP indirmesi aslında 392.557.435 bayt olması gereken dosyanın yalnız başlangıcıydı.
> ZIP'in son dizini yoktu. Bu eksik indirme kullanıcıya kurulum paketi olarak
> önerilmemelidir.

Resmî, başarılı native EXE + APK derleme ve SHA-256 doğrulaması:
[GitHub Actions run 43945725935](https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43945725935).

- İç native ZIP: `CrPlaystationSubs_NATIVE_RELEASE.zip`
- **Tam boyut:** `392557435` bayt
- **Tam SHA-256:** `bb330b03a865581cd28a9dc6973c4cf0cbad65cd5813f251a10bbbf6f41c1288`
- ZIP içeriği: 3.833 gerçek dosya, Windows EXE, Android TV debug APK ve
  resmî MarianMT offline modeli.
- Kullanıcı için gereken **fiziksel PS5 + ONVO HDMI kabulü hâlâ yapılmadı**;
  geçerli CI öz testleri böyle bir kabul oluşturmaz.

Kullanılacak tam GitHub artifact'ı:
[CrPlaystationSubs-verified-EXE-APK-release](https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43945725935/artifacts/14263569414).
Doğrudan GitHub dosya aktarımı tamamlanabiliyorsa parçalama gerekmez.

Ayrı taşınabilir parçalar (büyük sohbet indirmesi eksik gelirse):
[GitHub Actions run 43951341326](https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43951341326).

`scripts/split_verified_native.py` resmî tek ZIP'i önce CRC ve SHA-256 ile
doğrular, ardından 48 MiB parçalar üretir. Her parça ayrı SHA-256 değeriyle
`PARTS.json` belgesine eklenir. Geri birleştirme de **önce bütün parçaları,
sonra birleşen ZIP'i** SHA-256 ve CRC ile tekrar doğrular.

Büyük dosyaya yönelik sohbet/istemci sınırı bir EXE/MarianMT kod hatası değildir.
Ancak indirilen dosyanın tamlığını denetlemeden test istemek yanlıştır.

**Kullanım:** Sadece tam ZIP'in SHA-256 değeri yukarıdaki değerle eşleşiyorsa
Windows ve TV üzerinde fiziksel kabul testine geçilebilir. Android debug APK
daha önce farklı imzayla kurulmuşsa güncelleme uygulaması reddedilebilir; bunun
çözümü kullanıcıya açıklanmalıdır.

**Kod sahipliği/lisans:** Offline çalışma mimarisi aynıdır. PS5 HDMI harici
görüntü üzerine Android katmanı firmware'e bağlıdır ve host veya Android
emülatörüyle kanıtlanamaz.
