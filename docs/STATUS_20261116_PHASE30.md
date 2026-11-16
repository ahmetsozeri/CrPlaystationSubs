# CrPlaystationSubs v0.30.0-dev — gerçek çalışma kodu raporu

**Tarih:** 16 Kasım 2026. **Kaynak temeli:** v0.29.0-dev tam ZIP (662 üye).

**Durum:** Tam kaynak ve Python başlatıcısı; **bitmiş Windows EXE, Android APK, gerçek MarianMT model ağırlıkları veya donanım kabulü DEĞİL**.

## Somut ürün hatası ve onarımı

### Soğuk düzeltme belleği sonrasında gereksiz nöral çıkarım

v0.29'da OCR yakalama thread'inin SQLite yüzünden bloke olması çözülmüştü,
fakat **çeviri işçisi** SQLite'da soğuk düzeltme aradıktan sonra cümle
artık eski/iptal/son süresi geçmiş olsa bile pahalı MarianMT/Ollama modelini
çalıştırabiliyordu. Sonuç ekrana gönderilmese de tek/iki worker'dan biri
boş yere meşgul kalıyordu; sonraki konuşmanın gecikme riski artıyordu.

**Yeni kod:**

- `windows/crps/engine.py::CaptionEngine._obsolete_before_inference` soğuk
  SQL sonrasında, **gerçek model çağrısından önce** `src.seq`, son gösterilmekte
  olan cümle ve gerçek monoton teslim son süresini denetliyor. Eski iş
  `superseded` veya `expired` olarak kaydedilip **model hiç çağrılmadan**
  atlanıyor. Henüz başlamış ağır nöral işlemi kesmek mümkün değil;
  düzeltme yalnız **henüz başlamamış** gereksiz işin önüne geçer.
- Önceliklendirilmiş **varsayılan** çeviri yolunun `find_cached` SQLite
  sorgusu da artık yalnız translation worker içinde bir kez yürütülüyor.
  Eski iş atıldıktan sonra varsayılan `translate()` içine girilip tekrar
  soğuk SQLite araması yapılmıyor.
- `PrioritizedTranslator.translate_uncached` yalnız **önce** `find_cached`
  ve tazelik kontrolü tamamlanmış canlı işçiler için çalışıyor. Diğer
  API kullanıcıları doğrudan `translate()` çağırarak önce manuel/oyun paketi
  ve makine önbelleklerini denetleme davranışını koruyor.
- Soğuk SQLite çökerse doğrudan çalışan çeviri modeline devam edilebiliyor.
  Sıcak Türkçe düzeltmeler anında gösteriliyor. Eski cümle yeni cümleyi
  örtmüyor.

## Gerçek kodla tekrarlanabilir önce/sonra ölçümü

| Aynı yerel test | v0.29 | v0.30 |
|---|---:|---:|
| Gerçek SQLite sorgusuna yapay bekleme | 280 ms | 280 ms |
| Altyazı için geçerlilik sınırı | 150 ms | 150 ms |
| Geçersizleşmiş cümle için test-modeli çağrısı | **1** | **0** |

Kaynaklar: `windows/benchmark_inference_waste_v30.py`,
`docs/INFERENCE_WASTE_V29_BASELINE.json`, `docs/INFERENCE_WASTE_V30.json`.
Test gerçek `CaptionEngine`, `PrioritizedTranslator`, `TranslationMemory`
ve SQLite ile yürütüldü. Translation adapter'ı **sayılabilir TEST çiftidir**.
Gerçek MarianMT kullanım hızı, oyun konuşması kaçırma oranı veya ONVO
HDMI gecikmesi ölçülmemiştir.

## Doğrulanan host testleri

- **Python: 487/487**; **115 test modülü**, **39 sınırlandırılmış grup**,
  **0 başarısız grup, 0 atlanan test**. `docs/test-output/summary.json`
  ve `batch-01.log`–`batch-39.log`.
- **Android JVM host: 104/104**.
  `docs/JAVA_HOST_TESTS_V30.log`. Android işletim sistemi değil.
- **48 Android Java kaynağı host test API sınıflarıyla derlendi.**
  `docs/ANDROID_HOST_SOURCE_V30.log`; bu gerçek Android SDK/APK değil.
- `windows/portable/CrPlaystationSubs.pyz --selfcheck`: **0.30.0-dev**.
  `--gui-smoke`: sanal Xvfb ortamında açılıp kapandı.
- **10 yeni test** iki modülde: doğrudan backend ve varsayılan
  PrioritizedTranslator için geçersiz eski cümlede model çağrılmaması,
  son satırın gösterilmesi, kayıtlı kullanıcı düzeltmesinin üstünlüğü,
  önbelleğin tek kez sorgulanması ve SQLite arızasında modelin çalışması.

## Kaynak olgunluğu ve gerçek kabul ayrımı

| Modül | v0.29 | v0.30 |
|---|---:|---:|
| Windows GUI ve dağıtım kaynakları | %95 | %95 |
| Diyalog sıralama ve zamanlama | %98 | **%99** |
| Windows–TV LAN | %98 | %98 |
| OCR görüntü yakalama | %99 | %99 |
| Çevrimdışı nöral entegrasyon altyapısı | %94 | %94 |
| Android TV kaynakları | %78 | %78 |
| **Bağımsız native PS5 oturumu** | **%0** | **%0** |
| **Gerçek MarianMT EN→TR çıkarım kabulü** | **%0** | **%0** |
| **Gerçek Windows EXE / Android APK derleme kabulü** | **%0** | **%0** |

Yüzdeler **kaynak olgunluğu tahminleridir; çalışan ürünün yüzde olarak
bitmiş olması anlamına gelmez**.

## Bitmiş ürün için hâlâ açık kritik kabul kapıları

1. Resmî MarianMT model ağırlıkları ve CTranslate2 Windows ortamında edinilmeli,
   gerçek Türkçe çıktıları ve gecikme ölçülmeli. Bu Linux konteynerinde
   gerçek model ağırlıkları ve CTranslate2 bulunmuyor, Hugging Face DNS
   erişimi başarısız. **Nöral çıkarım yapılmadı**.
2. Windows 11'de gerçek PyInstaller EXE ve Android SDK/Gradle APK derlemesi,
   gerçek dosya imzası ve model paketinin EXE içinden Türkçe çıkarımı
   doğrulanmalı. **Bu çalışma ortamında ikisi de üretilmedi**.
3. Fiziksel PS5'in Remote Play görüntüsü Windows yakalama arayüzünde
   gerçekte sınanmalı. Bağımsız PS5 protokol alıcısı bulunmuyor.
4. ONVO Android 9'da TV'nin HDMI giriş katmanının üzerinde Android
   `TYPE_APPLICATION_OVERLAY` yazısının **gerçekten görünüp görünmediği**
   fiziksel HDMI testiyle saptanmalı. TV üreticisinin HDMI compositor
   sınırlaması bunu engelliyorsa yazılımsal üst katman garantisi verilemez.

**Sonuç:** Gerçek zamanlı iş yönetiminde ölçülmüş, doğrulanmış bir kaynak
hatası düzeltildi. Sadece host testlerine bakılarak ürün tamamlandı
sayılmamalı, EXE/APK veya çevrimdışı model varmış gibi sunulmamalıdır.
