# CrPlaystationSubs — 0.12.0-dev / teknik çalışma raporu

Tarih: 15 Kasım 2026. Kaynak tabanı: `CrPlaystationSubs_0.11.0-dev_TAM_KAYNAK_20261115.zip`.

## Gerçekten değiştirilen çalışma kodu

1. `windows/crps/ocr_layout.py`: Tesseract `block_num / par_num / line_num / left / top` alanları kullanılarak iki veya çok satırlı metnin okuma sırası yeniden kuruluyor. Yalnız **her satırda açık konuşmacı işareti** varsa (`- ...`, `John: ...`) ` / ` sınırı oluşturuluyor. Normal satır kaydırmaları birleştiriliyor. Tesseract yetersiz/bozuk geometri döndürürse eski kelime sırası korunuyor. `NaN` ve geçersiz güven puanları reddediliyor. Algılanmayan karakterler uydurulmuyor.
2. `windows/crps/capture.py`: gerçek RegionOcr artık düzenleyiciyi çağırıyor; `last_layout` içinde OCR satır tanılaması saklanıyor, dışarıya önceki `(text, confidence)` arayüzünü sunuyor.
3. `windows/crps/model_benchmark.py`: **gerçek model kurulu olduğunda** 15 özgün İngilizce örneği çeviren, her cümlenin işlem süresini ve p50/p95 değerlerini raporlayan çevrimdışı deneme. Hatalar, boş yanıtlar ve İngilizcenin aynen dönmesi başarılı sayılmaz. Bu ölçüm anlam doğruluğunu veya PS5–TV toplam gecikmesini kanıtlamaz.
4. `windows/crps/gui.py`: aynı 15 cümlelik benchmarkı GUI içinden ayrı iş parçacığında başlatan kontrol eklendi. Model yoksa engel gösterir, örnek Türkçe yanıt üretmez.
5. `windows/benchmark_model.py`: Windows komut satırından yalnız kurulu gerçek model için benchmark; model yoksa başarısız çıkış kodu 2 verir, otomatik rapor oluşturmaz.
6. `scripts/build_portable_pyz.py`: mevcut `.pyz` başlatıcısına `--model-benchmark` seçeneği eklendi, kaynak başlatıcı yeniden üretildi. `.pyz` **yerel EXE değildir**, OCR / Python / model ağırlıklarını içermez.
7. `android-tv/app/build.gradle` ve `windows/crps/__init__.py`: geliştirme sürümü 0.12.0 olarak güncellendi; Android APK hâlâ derlenmedi.

## Başarıyla çalıştırılan testler

| Kanıt | Sonuç | Sınırlama |
|---|---|---|
| Python testleri | **249/249**, 22 batch, 0 skipped | Gerçek test kodları; bazı çevrim/PS5 kısımları sahte, video/ses üretimi sentetik |
| Bağımsız Java testleri | **55/55** JVM host assertion | Android runtime / ONVO test edilmedi |
| Gerçek Tesseract iki satırlı OCR | **Geçti** | Kendi ürettiğimiz metin görselleri |
| İki konuşmacı işareti | **Geçti** | Yapısal metin testi; gerçek nöral kalite testi değil |
| Yerel model benchmark engeli | **Doğru reddetti, çıkış 2** | Model yok; gerçek EN→TR çıkarımı yok |
| `.pyz --selfcheck` | **Geçti** | Kaynak/Python aracı, EXE değil |
| `.pyz --gui-smoke` | **Geçti** | Linux sanal masaüstü, Windows gerçek testi değil |
| Gerçek PS5 Remote Play video | **YAPILMADI** | Konsol / native görüntü akışı erişimi yok |
| Gerçek MarianMT / Qwen çıkarımı | **YAPILMADI** | Gerçek model ağırlıkları mevcut değil |
| Windows native EXE / Android APK | **ÜRETİLMEDİ** | Windows / Android SDK derlemesi yok |
| HDMI üzerinde ONVO kabulü | **YAPILMADI** | Fiziksel cihaz bağlantısı yok |

### Yüzdelik gelişme (kaynak olgunluğu tahmini, ürün testi değil)

| Modül | Önceki | Güncel |
|---|---:|---:|
| Windows arayüzü | 79% | 81% |
| Diyalog sırası ve önceliği | 97% | 97% |
| Windows–TV protokolü | 94% | 94% |
| OCR / görüntü yakalama | 90% | 92% |
| Çevrimdışı çeviri altyapısı | 78% | 80% |
| Android TV kaynakları | 68% | 68% |
| Gerçek PS5 oturumu | 0% | 0% |
| Gerçek nöral EN→TR kabulü | 0% | 0% |
| Native Windows EXE / Android APK | 0% | 0% |

Bu sayılar çalışan ürünün toplam tamamlanma yüzdesi değildir. Gerçek modelin işleyişini veya ONVO performansını artırmış gibi yorumlanmamalı.

## Yapılamayan kritik işler ve net sonraki eşikler

- Bağımsız PS5 alıcısı kaynakta henüz yok. Var olan **görünür Windows Remote Play penceresinden OCR** seçeneği bağımsız PS5 bağlantısı değildir ve gerçek Windows/PS5 kabulü bekler.
- Model indirme adresleri çalışma ortamında çözümlenemiyor. Ücretsiz/nöral model dosyaları olmadan gerçek çeviri kanıtlanamaz. Windows'ta model kurulduktan sonra `python benchmark_model.py` veya `.pyz --model-benchmark` çağrısı gerçek çıktı ve gecikme raporu verir.
- Android SDK ve gerçek ONVO cihazı olmadan overlay servisi APK olarak doğrulanamaz. Windows yerel ağ/HTTP testleri Android HDMI overlay testinin yerini tutmaz.
- Çok satırlı konuşmacı sınırının gerçek MarianMT/Qwen kalitesini iyileştirdiği henüz ölçülmedi; veri setiyle karşılaştırma gerektirir.

## Tekrarlanabilir komutlar

```text
cd windows
python benchmark_model.py
python portable/CrPlaystationSubs.pyz --selfcheck
python portable/CrPlaystationSubs.pyz --model-benchmark
```

Geliştirici Linux host testleri (uygun ortamda): `PYTHONPATH=windows python -m unittest discover -s windows/tests -q`, `bash scripts/run_java_host_checks.sh`.

Üçüncü taraf uygulama kodu, görseli veya oyun metni bu sürümde kullanılmadı. Kullanılan kitaplık ve model dağıtımı için ilgili lisanslar ayrıca değerlendirilmelidir.
