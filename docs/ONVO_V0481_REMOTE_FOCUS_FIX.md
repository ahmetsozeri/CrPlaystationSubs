# ONVO v0.48.1 kumanda / HDMI teşhis kabulü

17 Kasım 2026. ONVO üzerinde v0.47 denemesinde kullanıcının gördüğü hiçbir tepki yoktu. v0.48 Android 9 gerçek emülatör koşumu 43970230188: SDK derlemesi başarılı, ancak gerçek DPAD_CENTER tuşuyla `OK algılandı` uyarısı çıkmadı. Bu nedenle TV HDMI sonucunu hâlâ kesinleştiremeyiz.

v0.48.1 değişiklikleri: kumanda testi ScrollView dışına ve sabit üst duruma taşındı; Android pencere odak aldığında ilk test düğmesine focus veriliyor; yalnız seçili test düğmesi veya odağı olmayan başlangıç durumunda DPAD_CENTER/ENTER açık tıklama üretiyor; diğer PIN/izin düğmelerinin işleyişini değiştirmiyor. Emülatör testi gerçek DPAD_CENTER öncesi/sonrası UI hiyerarşisi ve başarısızlıkta PNG kaydeder. Kodun host Java/stub testleri fiziksel TV sonucu değildir.

Android 9 emülatöründe gerçek APK/DPAD/izin/60 saniye katman/LAN kabulü geçmeden yeni USB testi istenmeyecek. HDMI compositor ve PS5 Remote Play eşzamanlılığı ancak fiziksel ONVO/PS5 testinde belirlenebilir. Yeni paket sürümü 0.48.1-dev, versionCode 49. GitHub Actions debug imzaları çalışma ortamına bağlı değişebileceği için kurulu eski APK ile imza uyuşmazlığı halinde öncekini kaldırmak gerekebilir.
