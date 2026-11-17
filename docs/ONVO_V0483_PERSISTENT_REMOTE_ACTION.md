# ONVO Android TV v0.48.3 — görünür kumanda eylemi ve HDMI hazırlığı

## Fiziksel deneme ve gerçek emülatör bulgusu
v0.47 APK'sı kullanıcının ONVO Android 9 TV'sinde açıldı; harici HDMI
girişinde deneme yazısı görünmedi, düğmelerde tepki/uyarı alınamadı.
Bu, HDMI compositor engelini henüz kanıtlamaz: katman testinin
gerçekten çalıştırıldığı gösterilememişti.

v0.48.1 Android 9 emülatöründe gerçek DPAD_DOWN ile navigasyon
IP/EditText alanında takılı kaldı ve HDMI test düğmesine hiç ulaşamadı:
https://github.com/ahmetsozeri/CrPlaystationSubs/actions/runs/43986180821

## v0.48.2 - v0.48.3 düzeltme
- Kumanda testi, katman izni ve HDMI denemesi, kaydırılan IP/PIN formunun
  üstüne taşındı ve açık yukarı/aşağı odak sırası tanımlandı.
- Android API 28 kabulünde HDMI kontrolüne parmak/touch ile tıklanması
  kaldırıldı. Gerçek DPAD_DOWN ve DPAD_CENTER kullanılıyor.
- Odak ipucunun kullanıcı işlem sonucunu silmemesi için v0.48.3'te
  SON İŞLEM: alanı ayrı, sabit bir durum etiketi oldu.
- Android CI, izin düğmesinin uzaktan kumandayla aktivasyonunu ve
  sonucunun ekranda görünmesini ayrıca zorunlu kılıyor.
- Android klavyesi kapatıldığında değişen IP/PIN koordinatları
  LAN testinde yeniden okunuyor. PIN değeri raporlanmıyor.

## Fiziksel ONVO tek deneme
1. Açılışta kumandayla KUMANDA TESTİ seç, OK'e bas.
   Sonuçta OK algılandı sayacı ve SON İŞLEM alanı değişmeli.
2. Bir aşağıdaki Katman izni düğmesini seç. KATMAN İZNİ VERİLDİ
   yazmazsa açılan Android izin ekranında izin ver. İzin UI'si
   hiç açılmazsa bunu ayrıca bildir.
3. Bir aşağıdaki HDMI katman testi düğmesini seç. Test isteğinden
   sonra ekranda Android katmanı AÇILDI görünmeli.
4. Ardından 60 saniye içinde PS5 HDMI girişine geçerek
   HDMI KATMAN TESTİ yazısını kontrol et.

1-3 geçmeden 4 için donanım uyumsuzluğu kararı verilmemeli.
Android 9 emülatörü, harici ONVO HDMI görüntü katmanının yerine
geçmez. Gerçek PS5 Remote Play eşzamanlılığı ayrıca test gerektirir.
