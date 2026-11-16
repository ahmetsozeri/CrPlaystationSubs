# v0.44 native EXE/APK kabul koşulları

1. Windows 11 `BUILD_WINDOWS.cmd` altında model kurulum scripti gerçek sabit revizyonu indirip `model.safetensors` SHA-256 doğrular; CTranslate2 INT8 modelini dönüştürür ve iki gerçek Türkçe cümle dener.
2. Gerçek PyInstaller `CrPlaystationSubs.exe` çalışmalı; frozen OCR/MarianMT/CT2→CaptionEngine→yerel PIN HTTP/ACK kanıtlarını kendi JSON dosyalarına yazmalıdır. Her selftest sınırlı süreyle çalışır; takılan EXE native başarı değildir.
3. Android Gradle gerçek `app-debug.apk` üretmeli. `apksigner` imzasını doğrulamalı, `aapt2 dump badging` package kimliğini ve Android 9 minSdk 26/targetSdk 32/sürümünü kaynakla eşleştirmelidir. Birleştirme aşaması indirilen APK'yi bağımsız olarak **tekrar** denetlemelidir.
4. `windows/verify_release.py --write` imza aracı ve `aapt2` olmadan kabul manifesti yazmaz; ardından tüm dosyalar SHA-256 ile denetlenir. `package_verified_native.py` tek tam native ZIP üretir. **Buradaki kaynak ortamı bu adımların hiçbirini gerçek binary üzerinde tamamlamadı.**
5. Fiziksel ONVO HDMI overlay ve PS5 Remote Play ile eşzamanlı oynanış ayrıca cihazda doğrulanır. CI kabulü bunu ispatlamaz.
