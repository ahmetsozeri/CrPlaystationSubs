# CrPlaystationSubs v0.34.0-dev — 16 Kasım 2026

**Durum: Tam kaynak teslimi; çalışır son ürün değil.** 0.33.0-dev tabanını koruyan sürüm.

## Bu turda gerçek kod değişiklikleri

- **Android TV yeniden eşleştirme hatası:** Kullanıcı başka bir Windows IP/portu veya PIN token'ına geçtiğinde eski aktif dinleyicinin devam etmesi düzeltildi. `NetworkListenerSupervisor.startForConnection()` aynı bağlantıda fazladan thread açmıyor, değişince eskiyi iptal edip yenisini açıyor. Bir önceki PC'nin geç gelen HTTP, SHOW, RESET ve yetki hatası cevapları yeni bağlantının oturumunu ya da erişim anahtarını değiştiremiyor.
- **Ekran güvenilirliği:** Geç kalan eski altyazılar ile eski ACK kuyruğu temizleniyor. Her yeni worker kendi **bağımsız UI kuyruğunu** beraberinde alıyor. Eski PC için sırada bekleyen ekran görevi, başka bir bağlantı değişikliğinin hemen sonrasında bile yeni PC'nin ilk altyazısını alıp düşüremiyor. PIN yeniden eşleştirme zamanlamasındaki dar yarışta ikinci overlay penceresi eklenmesi önleniyor.
- **HTTP dayanıklılığı:** Eşleştirme, alım onayı, geçmiş için 5 saniyelik ağ timeout; uzun altyazı poll için 23 saniye korunuyor. Android cevap okuyucusu bilinmeyen Content-Length ve chunked yanıtları 4K karakterlik bloklarla, toplam 512Ki karakter üst sınırıyla okuyor; aşırı büyük veri tümüyle belleğe çekilmeden reddediliyor.
- **Testler:** Yeni `ConnectionReplacementTest.java`, `PairedHostSwitchWireTest.java`, `ConnectionQueueGenerationTest.java`, `test_tv_repair_switch_v34.py` ile fiziksel TV gerektirmeyen gerçek JVM, thread ve localhost HTTP kanıtları. Eski kaynak entegrasyon testlerinin artık değişen servis koduna göre güncellenmesi.

## Test kanıtının sınırları

- Python regresyonu **529/529, 124 modül, 42 grup, 0 atlama**, tüm gruplar başarılı. Kaynak: `docs/test-output/summary.json` ve `batch-01.log`–`batch-42.log`. İlk koşumda eski Java kaynak metnine bağlı iki statik test hata vermiş, beklentiler güncellendikten sonraki tam koşum sıfır başarısızlıkla geçmiştir; önceki hata kaydı `docs/INITIAL_FAILURE_V34.log` içindedir.
- JVM host: 141/141; yeni gerçek HTTP iki sunucu üzerinden eski yanıtın reddi dahildir.
- Android Java kaynak dosyaları: 49 dosya **test Android API sınıflarıyla** derlenir; Android SDK ile APK derlemesi olarak sayılmaz.
- Python `.pyz` başlatıcı v0.34.0-dev ve Xvfb GUI smoke testi geçti. Bu native Windows EXE değildir.
- Pretrained MarianMT nöral EN→TR çıkarımı bu ortamda doğrulanmadı; gerçek ağırlıklar ve CT2 paketi yok.
- Windows EXE ve Android APK üretilmedi; gerçek PS5 ve ONVO HDMI fiziksel testi yapılmadı.

## Modül tahmini: v0.33 → v0.34 (kaynak olgunluğu; bitmiş ürün oranı değil)

| Modül | v0.33 | v0.34 |
|---|---:|---:|
| Windows arayüzü/dağıtım | %97 | %97 |
| Diyalog yönetimi | %99 | %99 |
| Windows–TV LAN protokolü | %99 | %99 |
| OCR/görüntü yakalama | %99 | %99 |
| Çevrimdışı çeviri altyapısı | %95 | %95 |
| Android TV kaynakları / yeniden eşleştirme | %82 | %85 |
| Gerçek bağımsız PS5 video bağlantısı | %0 | %0 |
| Gerçek nöral MarianMT çıkarımı | %0 | %0 |
| Gerçek native EXE/APK kabulü | %0 | %0 |

## Ürün tamamlanmadan gereken gerçek kabul aşamaları

1. Sabit revizyonlu gerçek Helsinki-NLP MarianMT modelini indirmek/dönüştürmek ve gerçek Türkçe çıktıyı Windows 11 üzerinde kanıtlamak.
2. Windows EXE ve gerçek Android SDK ile APK derlemek, farklı bilgisayarda/offline doğrulamak.
3. Gerçek PS5 görüntüsünü görünür Remote Play penceresinden okuyup OCR / model / LAN hattını uçtan uca ölçmek. Mevcut kodda bağımsız bir PS5 Remote Play video alıcısı **yoktur**.
4. ONVO Android 9 üzerinde sistem ekranı ile dış HDMI girişi arasında Android `TYPE_APPLICATION_OVERLAY` katmanının gerçekten göründüğünü gözlemlemek. Android üretici yazılımı HDMI üstüne overlay izni vermeyebilir.

Özet: Bu sürümde gerçek kullanıcı yeniden eşleştirme senaryosu düzeltildi. Yukarıdaki donanım/kütüphane kabulü yapılamadan ürün %100 tamamlandı veya cihazla çalışıyor denemez.
