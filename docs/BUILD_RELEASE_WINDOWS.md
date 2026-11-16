# Güncel v0.39 native Windows üretim ve kabul kapısı (önce bunu oku)

Windows 11 üzerinde `BUILD_WINDOWS.cmd` model kurulumu, PyInstaller EXE,
Gradle Android APK, binary self-test ve SHA-256 doğrulamasını *gerçek*
araçlarla dener. `setup_model_windows.ps1` modelleri `.venv` içine kurar;
EXE paketleyici aynı ortamı kullanır (ayrı manuel .build-venv kopyası
zorunlu değildir). Kurulumu `-SkipModel` ile atlamak yalnız geliştirme
amaçlı EXE üretimini mümkün kılar, kabul raporunda neural başarı **false**
kalır. Windows PowerShell betikleri kaynakta incelendi, gerçek Windows üzerinde
henüz çalıştırılmadı.

Native `PIPELINE_BINARY_SELFTEST.json` üç kabul edilmiş HTTP/Türkçe
altyazı olayı gerektirir: iki doğrudan İngilizce girdi ve bir gerçek Tesseract
OCR çıktısı. Yeni zorunlu alanlar: `native_ocr_read_confirmed=true`,
`ocr_to_neural_show_events>=1`. Bu yerel sentetik görüntü kabulüdür; gerçek
PS5 yakalama veya ONVO HDMI katmanını kanıtlamaz.

---

## En güncel 0.20 model ve EXE kabulü (önceki tarihsel bölümlerin yerine geçer)

Resmî EN→TR SafeTensors dosyası, modelin sabitlenmiş
`cba33a6f3befae9c71e6fd87528c0eb3c8a464e6` revizyonunda bulunur;
ana `main` dalında bulunmaz. Varsayılan indirme artık pickle `.bin`
indirmez; yalnız resmî güvenli ağırlığı indirir, resmî SHA-256 ile doğrular.
Hatalı hash, eksik dosya veya gerçek model smoke testi başarısızsa eski
sağlam kurulum korunur. Mevcut kullanıcı `-LocalSource` klasörü ile
kendi eski `.bin` dosyalarını seçerse `weights_only=True` ile dönüşüm yapılır.

Native derleme `scripts/build_release_windows.ps1` artık gerçek EXE'yi
`--model-selfcheck-out <path>` ile çalıştırır ve iki Türkçe smoke testi
geçmeden derleme başarılı sayılmaz. `-SkipNeuralAcceptance` yalnız açık
bir geliştirme atlamasıdır, model kabulünü kanıtlamaz. Başarı raporu
`release/CrPlaystationSubs/NEURAL_BINARY_SELFTEST.json` dosyasına yazılır.
Bu betikler henüz gerçek Windows ortamında çalıştırılmadı.

---

# CrPlaystationSubs — Windows üzerinden EXE / Android TV APK üretim yolu

**Durum:** Bu betikler Linux host ortamında yazıldı. Gerçek Windows EXE
veya ONVO APK derlemesi henüz yapılmadı. Bu belge kurulabilir çıktı
teslim edildiği anlamına gelmez. WSL ve Ubuntu kurulumu gerekli değildir.

## Windows uygulaması

Windows 11, Python 3.11/3.12, Tesseract İngilizce `eng.traineddata`,
modeller için ağ erişimi (ilk kurulumda) ve gerekli pip bağımlılıkları.
Kaynak kökündeki Windows PowerShell içinde:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\build_release_windows.ps1
```

Başarılı olursa `release/CrPlaystationSubs/CrPlaystationSubs.exe` üretilir.
EXE'nun nöral ağırlıkları otomatik olarak içerdiği **iddia edilmez**.
Model hazırlama araçları `tools/` altında bulunur. Ayrıca Tesseract
ilgili lisans dosyasıyla birlikte kurulmuşsa eklenebilir; diğer durumlarda
Windows bilgisayarında Tesseract ayrı kurulmalıdır.

## Android TV uygulaması

Windows üzerinde Android SDK Platform 35 + Build Tools ve JDK 17 gerekir.
Gradle 8.7, varsa proje wrapper'ından; yoksa resmi HTTPS Gradle dağıtımından
ve **resmi SHA-256 denetiminden sonra** otomatik yerel `.build-tools` klasörüne
kurulacak şekilde betiğe eklendi. İlk kullanımda internet gerekir. Android
Studio SDK kurulumu için kullanılabilir; SDK lisansları kullanıcı onayı ister.

```powershell
.\scripts\build_tv_windows.ps1
```

Başarılı olursa `release/CrPlaystationSubs_TV_debug.apk` oluşturulur.
Bu bir **debug APK** olur; ücretsiz paylaşım için son sürüm imzalama ve
lisans bildirimleri ayrıca kontrol edilmelidir. ONVO Android 9 üzerinde
APK kurulum, eşleştirme, overlay izni ve HDMI testi ayrı kabul şartıdır.

## Birlikte çalıştırma

```powershell
.\scripts\build_all_windows.ps1
```

Herhangi bir aşama başarısızsa betik hata verir. Başarı yalnızca
derleme çıktısının oluştuğunu kanıtlar, PS5 veya nöral çeviri kabulünü
**kanıtlamaz**.

## Gerçek çalışma kabulü

1. Windows'ta `windows/setup_model_windows.ps1` ile resmî modeli edin.
2. `windows/diagnose.py --prove` gerçek EN→TR cümlesini doğrulasın.
3. PS5 görüntüsü Windows'ta görünür biçimde okunabilsin; bağımsız native
   Remote Play alıcısı henüz geliştirilmedi.
4. ONVO TV'de katman izni verilmiş olmalı. TV'ye Windows LAN eşleştirme PIN'i
   girilip gerçek İngilizce oyunda geçerli Türkçe altyazı görülmeli.
5. 30–60 dk hızlı diyalog testi, gecikme, kaynak kullanımı ve eski diyalog
   karışmasının sayısal raporu alınmalı.

Bu testler gerçekleşmeden v0.7 sürümü kullanılabilir ürün kabul edilemez.


## Model dosya biçimi düzeltmesi (v0.11)

Resmî model deposu: https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr/tree/main

Resmî kaynakta `model.safetensors` **yok**; `pytorch_model.bin` var.
Kurulum artık kaynak snapshot'ını indirdikten sonra `torch.load(weights_only=True)`
ile yalnız tensor state_dict'i okur; **asla** `weights_only=False` kullanmaz.
Dönüştürülen güvenli SafeTensors geçici klasörde kalır, sonra CTranslate2
INT8 modele çevrilir. Kaynak ikili ağırlıklar uygulamanın EXE'sine dahil edilmez.
Gereken disk/RAM alanı modelin kendi boyutundan büyüktür; dönüştürme geçici
dosyaları için en az birkaç GB boş disk ve yeterli RAM ayır.

Bu değişiklik **yalnız hazırlama kodu testinden geçti**, gerçek modelin
Windows bilgisayarında indirimi/çıkarımı hâlâ doğrulanmalı.


### 0.16 Windows dağıtımı

Gerçek SDK ile debug APK üretildikten sonra yetkili ve **tek** ADB cihazına
uygulamayı yeniden yüklemek için:

```powershell
.\scripts\deploy_tv_windows.ps1
```

Birden çok cihaz varsa `-Serial` ile açıkça seçim zorunludur. Bu betik
Android izinlerini atlatmaz, APK oluşturmaz, ADB yüklemez; gerçek Windows
üzerinde henüz çalıştırılmadı. APK veya ADB yoksa hata verip durur.


## v0.17: Windows'ta model + EXE + APK tam derleme giriş noktası

Proje klasöründeki **`BUILD_WINDOWS.cmd`** Windows 11 için tek komutla şu gerçek süreçleri dener:

1. Python 3.11/3.12 64-bit ile resmî MarianMT model ağırlıklarını ilk kullanımda indirir; tensor-only güvenli dönüştürme ve **gerçek Türkçe model smoke testi** başarısızsa EXE/APK adımına geçmez.
2. PyInstaller ile `release/CrPlaystationSubs/CrPlaystationSubs.exe` oluşturmaya çalışır.
3. Android Platform 35/build-tools/ADB yoksa Google'ın resmî Windows command-line tools paketini sabit SHA-256 ile doğrulayarak indirir. `sdkmanager` resmi lisansları **etkileşimli** gösterir; kullanıcı onayını otomatik atlamaz.
4. Android Gradle Plugin 8.6.1, Gradle 8.7 ile `release/CrPlaystationSubs_TV_debug.apk` oluşturmayı dener.
5. Gerçek dosyalar üretildiyse `release/BUILD_REPORT.json` içine SHA-256 yazar. Fiziksel PS5 ve ONVO kabulü **false** kalır.

Gerekenler: Windows 11, 64-bit Python 3.11/3.12, JDK 17/21, model ve toolchain'i indirmek için ilk kurulum interneti ve SDK lisansının kullanıcı tarafından kabul edilmesi. Android Studio, WSL, Ubuntu, npm veya ücretli API gerekmez. Scriptler burada **Windows üzerinde çalıştırılmadı**; kaynak sözleşmesi ve hash sırası test edildi.

İleride mevcut, yasal edinilmiş bir model snapshot klasörün varsa `scripts/prepare_and_build_windows.ps1 -LocalModelSource "C:\..."` kullanılabilir. `-SkipModel` yalnız geliştirme derlemesi içindir; model ve ürün kabulü başarılı sayılmaz.

Resmî SDK araçları sayfası: https://developer.android.com/studio#command-line-tools-only
