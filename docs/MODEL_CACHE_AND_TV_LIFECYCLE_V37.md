# v0.37 üretim hedefli değişiklikler — koşul ve sınırlar

## MarianMT sabit resmî kaynak ağırlığı

`windows/prepare_offline_model.py` yalnız `Helsinki-NLP/opus-mt-tc-big-en-tr`
modelinin `cba33a6f3befae9c71e6fd87528c0eb3c8a464e6` revizyonunu kabul
eder. `model.safetensors` için resmî kaynak SHA-256 değeri kodda sabittir.
Varsayılan indirme artık şu kalıcı kullanıcı dizinindedir:

`<model-out-parent>/.crps-official-source-cache/opus-mt-tc-big-en-tr-cba33a6f3bef`

- Başarılı indirme SHA kontrolü sonrası çevrimdışı yeniden kullanılabilir.
- Dönüştürme, bağımlılık veya disk hatasında cache korunur; yalnız geçici
  CT2 dönüştürme dizini temizlenir.
- Kesik/bozuk model ağırlığı, sadece installer'ın kendi cache dosyasıysa
  silinir; aynı sabit revizyondan indirilir. **İndirilen hiçbir model
  doğru SHA olmadan kullanılmaz.** Sahte ağırlık/çeviri kabul edilmez.
- `--source` ile gösterilen kullanıcı kaynaklarına dokunulmaz. Symlinkli
  resmî cache dosyaları, kullanıcı kökeni belirsiz yazmayı engellemek için
  reddedilir.
- Kalıcı kaynak (~470 MB) ile INT8 çıktı ayrıca disk tüketir; tekrar
  indirmenin maliyetini azaltmak için kullanıcı onayı olmadan silinmez.

**Bu oturum:** dış ağ DNS hatası; gerçek resmî model bulunmadı/çalıştırılmadı.
Sentetik test dosyaları gerçek ağırlık değildir.

## Android TV overlay / LAN oturum yaşam döngüsü

- HDMI 60 saniyelik prob tek başına açılmışsa süresi dolduğunda overlay
  kapatılır ve foreground service durdurulur.
- Windows'a eşleştirilmiş altyazı dinleyicisi çalışıyorsa prob süresi
  bittiğinde yalnız test metni temizlenir, aynı dinleyici kalır;
  sonraki altyazılar gösterilebilir.
- Host/port/token değişip yeni dinleyici doğduğunda, eski Windows bilgisayarının
  retired-session defteri kullanılmaz. Olay yaşlandırma ve ACK worker-identity
  kontrolleri korunur. Aynı bağlantıyı sadece Start ile yeniden açmak
  mevcut sıra guard'ını sıfırlamaz.
- Kısmen uygulanmış Android view oluşturma ve `SharedPreferences` kanıtı
  **HDMI üzerinde katman görülmesini ispatlamaz**. Fiziksel ONVO kabulü gerekli.

## Test ayrımı

`windows/tests/test_model_official_cache_v37.py`: küçük sentetik dosyalar
ve gerçek hashlib SHA hesapları; gerçek pretrained model testi değildir.
`android-tv/tests/jvm/HostSwitchCaptionSessionTest.java`: JVM oturum guard'ı.
`windows/tests/test_tv_hdmi_connection_lifecycle_v37.py`: Android kaynak
sözleşmesi; Android framework veya fiziksel HDMI kabulü değildir.
