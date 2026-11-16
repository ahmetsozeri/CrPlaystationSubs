# CrPlaystationSubs v0.3.0-dev — doğrulanmış 3. geliştirme raporu

Tarih: 14 Kasım 2026. Önceki v0.2.0-dev kaynakların tamamı korundu.

## Öncelik

Hızlı diyalogların gerisinde kalmama; İngilizce → Türkçe nöral modelinin
Windows üzerinde kurulup doğru token sözleşmesiyle çalıştırılabilmesi;
Android TV'nin geç gelen eski altyazıları reddetmesi.

## Üretim kodundaki gerçek değişiklikler

1. `windows/crps/engine.py`: önceden tek çeviri worker'ı vardı. Artık 1 veya
   2 adet **sınırlı** işçi çalıştırılır; bir işçi eski yavaş diyalogla
   meşgulken diğeri güncel altyazıyı çevirebilir. Pending kuyrukta yalnız
   son kaynak tutulur. Eski sonuç gösterilmez. Bu eşzamanlılık CPU/GPU'da
   performans kazanımı garantilemez; özellikle düşük kaynakta 1 worker önerilir.
2. `windows/crps/translation.py`: CTranslate2/MarianMT artık `AutoTokenizer`
   ile kaynak özel token'larını (EOS dahil) işler ve çıkan token ID'leri
   özgün tokenizer ile çözer. Önceki yalnız `.spm` yolu her modelde güvenli
   değildi. Qwen/Ollama için `think:false` ve kısa token bütçesi gönderilir.
3. `windows/prepare_offline_model.py`, `setup_model_windows.ps1/.bat`:
   resmî Helsinki-NLP model dosyaları ilk kurulumda indirilir; INT8'e
   dönüştürülür, gerçek çıkarım denenir ve **sadece başarılıysa** kaydedilir.
   Hata durumunda önceki model korunur. Windows arayüzüne kurulum düğmesi
   eklendi. Windows EXE build betiği model çalıştırma bağımlılıklarıyla güncellendi.
4. `android-tv/.../CaptionOrderGuard.java` ve `OverlayService.java`:
   TV aynı oturumun tekrarlanan olaylarını, geriye giden konuşmaları ve
   yeniden bağlanma sonrası eski oturum olaylarını reddeder.
5. Modelin kaynak kimliği/lisansı kaynak dosyada tanımlıdır ve model kartı
   arşive alınır; `CC BY 4.0` model atfı korunmalıdır. Bu teslim model
   ağırlığını içermez.

## Test kanıtı

| Kanıt | Sonuç | Gerçeklik sınırı |
|---|---|---|
| Python unittest discover | **60/60** | Host ortamı, bazı çeviri testleri fake backend |
| Gerçek LAN + eşleştirme + iki worker | Geçti | Gerçek HTTP/SQLite, stub çeviri |
| Önceki real FFmpeg/Tesseract video OCR | Geçti | Sentetik video, PS5 görüntüsü değil |
| Marian token/EOS adaptör testi | Geçti | Sahte tokenizer ve translator, kaynak kod gerçek |
| Model kurulum rollback testi | Geçti | Sentetik ağırlıklar / fake smoke |
| Android `CaptionOrderGuard` | **11/11** | Gerçek `javac`/JVM, Android cihaz değil |
| Tk Windows GUI açılışı | Geçti | Linux sanal X ekranı, gerçek Windows değil |
| Gerçek MarianMT EN→TR çıktı | **Yapılamadı** | Model ağırlığı indirilemedi |
| Native PS5 oturumu | **Yapılamadı** | Bağımsız PS5 alıcısı henüz yok |
| Windows EXE | **Yapılamadı** | Windows build çalıştırılmadı |
| Android TV APK | **Yapılamadı** | Android SDK/Gradle kurulu değil |
| ONVO HDMI üst katmanı | **Yapılamadı** | Fiziksel cihaz erişimi yok |

## Mevcut kritik engel

Bu ortamda `huggingface.co`, `raw.githubusercontent.com`, `github.com`,
`pypi.org` DNS çözümü başarısız. Modelin kendisi paket içinde olmadığından
hiçbir test gerçek ağırlıklarla EN→TR cümle üretimini kanıtlamıyor. Yeni
Windows hazırlama betiği henüz gerçek Windows'ta denenmedi; potansiyel
bir **çalışma yolu**, kanıtlanmış kurulum değildir.

## Önceki / güncel tahmini kaynak modül olgunluğu

| Modül | v0.2.0 | v0.3.0 |
|---|---:|---:|
| Windows kontrol arayüzü | 50% | 54% |
| Diyalog sıralama/kuyruk | 86% | 90% |
| Yerel ağ protokolü | 85% | 85% |
| OCR | 64% | 64% |
| Çevrimdışı çeviri altyapısı | 27% | 40% |
| Android TV kaynakları | 38% | 45% |
| Gerçek PS5 alıcısı | 0% | 0% |
| EXE / APK üretim ve cihaz testi | 0% | 0% |

Yüzdeler **yalnız kaynak olgunluğu tahminidir**, ürünün doğrulanmış
çalışma yüzdesi değildir. Model ve PS5 için gerçek başarı iddia edilmiyor.

## Sonraki gerçek kilometre taşları

- Resmî MarianMT modelinin ilk kurulumu ve Windows üzerinde gerçek EN→TR
  çıkarımı, 100 cümlede p50/p95 ölçümü, çeviri dil kalitesinin incelenmesi.
- Ayrı, özgün Windows PS5 Remote Play görüntü alıcısının veya kullanıcının
  açıkça seçtiği görünür görüntü kaynağının gerçek video kabulü.
- Windows EXE ile Android APK gerçek derleme ve ONVO HDMI overlay testi.
- Özgün ve lisanslı oyun metinleriyle hızlı diyalog benchmark'ı.
