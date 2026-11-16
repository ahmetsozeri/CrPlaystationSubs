# CrPlaystationSubs — v0.13.0-dev doğrulanmış geliştirme raporu

**Tarih:** 15 Kasım 2026  
**Önceki kaynak:** `CrPlaystationSubs_0.12.0-dev_TAM_KAYNAK_20261115.zip` (209 ZIP girdisi)

## Değişen gerçek çalışma kodu

1. `windows/crps/memory.py` + `translation.py`: Önceki durumda gerçek SQLite/AI cache testiyle tekrar üretildi: Yapay zekâ `Run!` için `AI eski` sonucunu döndürdükten sonra kullanıcı global `Koş!` düzeltmesini girince `find_hot('Run!','game')` hâlâ `AI eski` verebiliyordu. Aynı risk büyük yetkili oyun paketi içe aktarmalarında vardı. Yeni *disk-free* bariyer `suppress_machine_hot`, manuel değişiklik veya oyun paketi güncellemesinden sonra eski nöral sıcak yanıtı reddediyor. Doğru kaynak sıra kontrolü çeviri işçisinde SQLite ile yapılıyor, sonucunu RAM'e alıyor. Böylece OCR yakalama iş parçacığında disk beklemesi yaratılmıyor. Yeni regresyonlar gerçek SQLite + gerçek yazma kuyruğu kullanıyor, nöral model sonucu mock.
2. `windows/crps/contracts.py`, `engine.py` + `translation.py`: OCR'ın menü/HUD karışıklığıyla 600 karakterden uzun metin üretmesi, pahalı çeviri çalıştırmadan geri çevriliyor; `EngineStats.oversized` takip ediliyor. Marian tokenizasyonu 256 tokenı aşarsa çıkarım başlamıyor. Olağan altyazılara dokunulmuyor. Gerçek model performans kazancı ölçülmedi.
3. `android-tv/app/src/main/java/.../CaptionPresentationClock.java` + `OverlayService.java`: Android uzun ağ/UI kuyruğunda geciken altyazıya server TTL'sini tam süre olarak yeniden vermiyor. `SystemClock.elapsedRealtime()` ile yerel UI beklemesi düşülüyor; zaman aşımındaki olay görüntülenmiyor veya onaylanmıyor. Hesap salt JVM tarafında 9 senaryoda doğrulandı. Paket, gerçek Android SDK ile derlenmedi.
4. `android-tv/tests/jvm/PythonServerWireProbe.java` + test JSON stub + `windows/tests/test_python_java_wire_v13.py`: **Gerçek Windows Python `LanServer` ↔ Android'in kaynak Java `ApiClient` iletişimi** yerel TCP üzerinden doğrulandı. PIN eşleştirme, Türkçe UTF-8 show alma, ACK, duplicate-ACK engelleme, reset yanıtı geçti. Android SDK, ONVO veya HDMI overlay bu testin kapsamı dışında.
5. Yeni regresyonlar: `test_hot_priority_v13.py` (3), `test_ocr_input_limit_v13.py` (4), `test_python_java_wire_v13.py` (1); 9 yeni Java sunum süresi assertion'ı.

## Doğrulamalar (gerçek / mock ayrımı)

| Kontrol | Sonuç | Kapsam |
|---|---|---|
| Python regresyonları | **257/257**, atlama yok | 1–14 ve 15–23 test grupları ayrı ayrı çalıştırıldı |
| Java JVM kontrolü | **64/64** | 16 sıra + 9 tekrar deneme + 11 stil + 11 gerçek Java HTTP + 8 UI kuyruğu + 9 sunum saati |
| Python ↔ Java canlı iletişim | **Geçti** | Gerçek localhost HTTP, gerçek üretim istemci/sunucu kodu; sadece Android JSON host stub |
| Öncelik regülasyonu | **Geçti** | Gerçek SQLite / RAM buffer / game pack, sahte makine çeviri metni |
| Çevrimdışı EN→TR nöral çıkarım | **Yapılmadı** | Gerçek model dosyaları ve CTranslate2 bağımlılığı yok |
| Gerçek PS5 Remote Play oturumu | **Yapılmadı** | Gerçek PS5 / görüntü istemcisi yok; görünür Windows penceresi OCR alternatifi ayrı |
| Windows EXE / Android TV APK | **Üretilmedi** | Windows & Android SDK ortamı eksik |
| Fiziksel ONVO HDMI kabulü | **Yapılmadı** | TV erişimi yok |

**Ağ sınırı:** Python sunucusu–Java istemcisi yerel TCP deneyidir; Android işletim sisteminde overlay çizildiğini kanıtlamaz. 64 Java assertion sayısı gerçek Android/cihaz testi olarak sunulmamalıdır.

## Önceki → güncel modül tahminleri

| Modül | Önceki | Güncel | Açıklama |
|---|---:|---:|---|
| Windows arayüzü | %81 | %81 | UI değişmedi |
| Diyalog / öncelik yönetimi | %97 | %98 | Manuel/paket çevirisi önceliği düzeltildi |
| Windows–TV protokolü | %94 | %95 | Gerçek Python-Java TCP alışverişi doğrulandı |
| OCR ve görüntü yakalama | %92 | %92 | OCR tanıma aynı, ağır girdi filtresi eklendi |
| Çevrimdışı çeviri altyapısı | %80 | %81 | Girdi sınırı, kullanıcı override güvenliği |
| Android TV kaynakları | %68 | %70 | UI bekleme süresi koruması |
| Gerçek bağımsız PS5 oturumu | %0 | %0 | Yok |
| Gerçek nöral EN→TR kabulü | %0 | %0 | Yok |
| Native Windows EXE / Android APK | %0 | %0 | Üretilmedi |

Bu oranlar tahmini **kaynak olgunluğu** göstergeleridir, kullanılır ürünün yüzdesi değildir. Yalnızca gerçek Windows/PS5/ONVO testleriyle ürün tamamlandı denebilir.

## Süregelen engeller

Bu ortamda model ağırlığı bulunamadı. Hugging Face ve Maven indirme denemeleri DNS hatası verdi. Android SDK/NDK, Windows EXE builder ortamı ve fiziksel ONVO yok. Bu nedenle en kritik ürün kabulü sağlanamadı. Çözüm için Windows 11'de model kurulumunun gerçek ağırlıklarla çalıştırılması, görünür PS Remote Play akışından gerçek OCR kareleri, Android SDK ile APK ve fiziksel TV overlay testleri gerekir. Bunları sahte verilerle başarı saymayın.

## Tekrarlama komutları

```bash
PYTHONPATH=windows:windows/tests python -m unittest windows.tests.test_hot_priority_v13 windows.tests.test_ocr_input_limit_v13 windows.tests.test_python_java_wire_v13 -q
bash scripts/run_java_host_checks.sh
python scripts/build_portable_pyz.py
python windows/portable/CrPlaystationSubs.pyz --selfcheck
```

Tüm önceki kaynaklar korundu. Üçüncü taraf bir altyazı uygulamasının kaynak kodu/görseli veya telifli oyun diyaloğu kopyalanmadı. Yeni kod, MIT lisanslı bağımsız projenin parçasıdır.
