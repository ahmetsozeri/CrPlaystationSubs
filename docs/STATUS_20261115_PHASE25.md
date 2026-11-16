# CrPlaystationSubs — v0.25.0-dev durum / 15 Kasım 2026

**Teslim kapsamı: TAM KAYNAK (source only).** Henüz Windows EXE, Android TV APK, gerçek MarianMT model ağırlıkları veya ONVO/PS5 donanım kabulü bulunmaz.

## Bu turda onarılan çalışma hataları

### 1. Windows EXE taşındığında eksik paket modelinin gizlenmesi

Önceki `crps/model_bundle.py` yalnız **var olan** `models/marian-ct2` klasörünü paket modeli olarak algılıyordu. Klasör tamamen silinmişse, eski `LOCALAPPDATA` modeli seçilip taşınabilir EXE sorunsuzmuş gibi görünebiliyordu. Gerçek üretim uygulamasında EXE yanındaki varsayılan modelin eksikliği başarısızlık olarak görülmeli. Bu nedenle `resolve_model_dir()` artık frozen uygulamanın **beklenen yolunu** klasör yokken de çözüyor; eksik `model.bin` için açılış açıkça hata veriyor. Kaynak modundaki yerel model kurulumu değiştirilmedi.

### 2. Eski kullanıcı ayarı ile bilinçli özel model seçiminin ayrılması

Önceki sürümlerin Windows ayar dosyalarında `model_dir` geliştiricinin başka bilgisayarındaki mutlak yol olabiliyordu. Yeni sürüm `AppSettings.model_path_policy` alanını ekliyor: `auto` eski profillerin ve varsayılan kurulumun yeni taşınabilir modele bağlanmasına izin verir; `custom` kullanıcının bilerek seçtiği farklı dizini korur. Seçim GUI ve oyun profillerinde saklanır. Kullanıcının seçtiği özel model klasörü kaybolursa onun yerine habersizce paket modeli kullanılmaz.

**Not:** Eski sürümlerde özel yolun açıkça işaretlenmesi mümkün değildi. Eski ayarlar geriye uyumluluk için `auto` olarak yorumlanır; önceden seçilmiş özel bir yol varsa, yeni sürümde tekrar seçilip `custom` olarak kaydedilmesi gerekir.

### 3. Süresi geçmiş TV teslim onayının kabul edilmesi

`crps/lan.py` içindeki `EventBus` daha önce `show` olayının gösterim süresinden sonra gelen `ACK` cevabını bile teslim başarısı olarak kaydediyordu. Yeni sürümde gösterim ömrü ile ölçülen gecikme karşılaştırılır, süresi geçmiş teslim kaydı reddedilir. Böylece LAN testinin başarı göstergesi daha anlamlı hâle gelir. Teslim onayı fiziksel HDMI piksel çizim kanıtı değildir.

### 4. Windows GUI sürüm etiketi

Arayüzde kalan eski `v0.21.0` ibaresi sabit metin olmaktan çıkarıldı. Geliştirme sürüm numarası artık `crps.__version__` kaynağından geliyor.

## Test gerçekliği

| Kontrol | Sonuç | Gerçekte neyi doğrular? |
|---|---|---|
| Python tüm regresyon | **439/439**, 107 modül, 36 ayrı grup, 0 skipped; bir test ilk koşumda başarısız, tekrar başarılı | Üretim Python kaynakları, kontrollü FFmpeg/Tesseract ve sahte cihaz/model senaryoları |
| Yeni taşınabilir model seçimi testleri | 8/8 | Önce eski kodda başarısız üç durum, düzeltmeyle doğru seçim; eski ayar ve custom tercih |
| Geç kalan LAN teslim onayı | 4/4 | EventBus monotonic süre sınırı ve eski oturum reddi |
| Java host kontrolleri | 104/104 | Gerçek JVM ile kurallar; Android OS veya cihaz değil |
| Android Java kaynak derleme | 48 kaynak | Test Android API sınıfları, Android SDK ve gerçek APK değil |
| Python `.pyz` | Sürüm selfcheck ve sanal Tk GUI | Python ile başlatılır; Windows EXE değildir |
| Gerçek MarianMT/Türkçe inference | **YAPILMADI** | Model ağırlıkları ve ctranslate2 paketi yok, DNS erişimi yok |
| Gerçek PS5 video/ONVO HDMI | **YAPILMADI** | Fiziksel PS5, Windows 11 ve ONVO cihazı erişimi yok |
| Windows EXE/Android APK | **ÜRETİLMEDİ** | Windows PyInstaller ve Android SDK/Gradle çalışma ortamı bulunmuyor |

**Kaynak olgunluğu tahmini (önceki → güncel):** Windows arayüzü/dağıtım %92 → %93; Diyalog %98 → %98; Windows–TV %98 → %98; OCR %96 → %96; Çevrimdışı çeviri altyapısı %93 → %93; Android TV kaynakları %78 → %78; bağımsız gerçek PS5 oturumu %0; gerçek MarianMT kabulü %0; gerçek EXE/APK kabulü %0. Bunlar tamamlanmış ürün yüzdeleri değildir.

## Eksik ürün kapıları

1. Windows 11 üzerinde lisanslı, doğrulanmış gerçek MarianMT ağırlıklarıyla en az iki anlamlı Türkçe çıkarım.
2. Aynı Windows ortamında gerçek native EXE derleme, paketli modelin `NEURAL_BINARY_SELFTEST.json` kabulü ve bağımsız başka bilgisayara taşınma testi.
3. Android SDK ile gerçek APK derleme ve fiziksel ONVO'da HDMI katmanının görülme kabulü.
4. Görünür gerçek PS5 Remote Play görüntüsünün OCR'a alınması; oyunda p50/p95 uçtan uca gecikme ve kaçırılan konuşma sayısı ölçümü.

Bu maddeler olmadan proje bitmiş kabul edilemez. Uygulama offline çalışmak üzere tasarlanmıştır, oyunların telifli diyalog paketleri projeye eklenmemiştir.

## Test koşumundaki önemli kararsızlık ve kayıtlar

Tam test koşumunun 33. grubunda `test_real_video_replay_subtitles_reach_engine`
ilk denemede `runner.stats.completed == False` verdi. Aynı test tek başına
ve daha sonra grubunun tamamıyla tekrar çalıştırıldığında başarılı oldu.
İlk başarısız deneme `docs/test-output/batch-33.log` ve
`docs/test-output/summary.json` içinde korunmuştur. Tekrar başarıları
`retry-batch-33-v25.log`, `batch-34.log`–`batch-36.log` ile doğrulandı.
36 grubun başarılı en son koşumlarının toplamı **439/439 testtir**;
ancak ilk tam koşum hatasız değildir. Bu kararsızlık fiziksel PS5
250 ms diyalog yakalama garantisini **desteklemez**. Bir test başarısı
hız veya kararlılık garantisi olarak açıklanmayacaktır.

Diğer doğrulamalar: Java host **104/104**, Android Java kaynakları
**48 dosya** test API sınıflarıyla derlendi; `.pyz --selfcheck` ve Xvfb
GUI smoke testleri başarılıdır. Sonuçlar
`docs/test-output/summary-final-v25.json` ve `docs/JAVA_HOST_TESTS_V25.log`
içindedir.
