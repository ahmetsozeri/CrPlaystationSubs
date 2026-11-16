# CrPlaystationSubs TV yerel ağ protokolü — v1

## Sunucu

Windows varsayılan `0.0.0.0:8787` adresine bağlanır. Ev ağında kullanılmak üzere tasarlanmıştır.

## Sağlık denetimi

`GET /api/v1/health` → `{ "name":"CrPlaystationSubs", "status":"ready", "v":1 }`

## Eşleştirme

Kullanıcı Windows'ta 120 saniye geçerli tek kullanımlık altı haneli PIN oluşturur.

`POST /api/v1/pair`

```json
{"pin":"123456"}
```

Başarılı yanıt: `{"v":1,"token":"<random-256-bit-token>"}`. Gerçek kod yukarıdakinden farklıdır.

## Altyazı

`GET /api/v1/events?after=0&session=<last-server-session>`

`X-CRPS-Token: <eşleştirmeden-alınan-token>` zorunludur.

```json
{"v":1,"type":"event","event":{"v":1,"seq":3,"session":"xyz","kind":"show","text":"Gitmemiz gerek!","source_seq":2,"hold_ms":2300,"remaining_ms":2051,"created_epoch_ms":1790000000000}}
```

- Aktarım sırası yeniden başlarsa `type=reset` gelir.
- Değişiklik yoksa sunucu en çok 14 saniye bekleyip `heartbeat` döndürür.
- `kind=clear` geldiğinde TV eski altyazıyı kapatır.
- TV, `source_seq` geriye gittiğinde **veya aynı oturumda `seq` tekrarlandığında/geriye gittiğinde** veriyi reddeder.
- `remaining_ms` sıfırsa artık gösterilmez.
- Çok sayıda yeni diyalog gelmişse ara olaylar atlanır; ekrana **güncel diyalog** çıkar.

**Not:** Protokol şifreli değildir. Kendi güvenilir yerel ağınız dışında kullanmayın.

## v0.2 oturum yenileme notu

İstemci ilk bağlanışta `session` parametresini boş bırakır. `event` veya
`heartbeat` yanıtındaki `session` değerini kaydeder ve sonraki long-poll
isteklerinde gönderir. Windows motoru durdurulup başlatılınca yeni oturum
kimliği oluşturulur; *aynı sayısal `seq` değerine denk gelse bile* eski
oturumla gelen isteğe `type=reset` döner. TV istemcisi `after=0` ile yeni
oturumdan okumaya başlar. Aynı Windows program işlemi içinde eşleştirme token'ı
korunur, ama uygulama kapatılıp yeniden açılırsa yeni PIN gerekir. Kullanıcı
TV erişimini Windows arayüzündeki 'Eşleştirmeleri iptal et' ile geri alabilir.

## v0.3 Android sıra denetimi

TV alıcısı `CaptionOrderGuard` ile aynı oturumda `seq` değerinin kesin artmasını,
`source_seq` değerinin geriye gitmemesini ve yeniden bağlanma sonrasında eski
oturumdan gelen paketlerin tekrar gösterilmemesini denetler. Bu sınıf düz
Java ile 11 durum için test edildi; Android firmware üzerinde çalıştırılmadı.

## v0.4 — olay sırası koruması

HTTP JSON tel protokolü değişmedi (`v=1`). Windows EventBus artık üretici motorun kendi `session` ve `seq` değerlerini de özel olarak takip ederek iletim olaylarına kendi sıralı `seq` değerini atar. Böylece çok hızlı çevirilerde `show` sonrasında gelen eski `clear` olayı aynı konuşmanın altyazısını silemez. TV, sunucudan `reset` alınca `CaptionOrderGuard.resetTo(session)` ile önceki oturumun kuyruklanmış olaylarını reddeder. Bu durum kaynak kodunda test edildi; fiziksel Android cihaz testi bekleniyor.

## v0.9 — yalnız tanılama için TV alım onayı

TV istemcisi bir **show** olayını arayüz iş kuyruğunda kabul ettiğinde isteğe bağlı:

`POST /api/v1/ack` — aynı `X-CRPS-Token` başlığı gerekir.

```json
{"session":"0123456789abcdef0123456789abcdef","seq":45}
```

Sunucu yanıtı `{"v":1,"accepted":true}` veya `false` olur. Onay tek kullanımlıktır,
yalnız son oturumdaki var olan **show** olaylarında geçerlidir ve sunucuda
maksimum 128 bekleyen olay tutulur. HTTP yetkisiz erişimi reddeder. TV tarafı
onayı az sayıdaki iş parçacığında, 8 görev sınırıyla gönderir. Onay kaybı
altyazı görüntülenmesini durdurmaz.

Bu, Windows'un altyazı olayını iletmesinden TV uygulamasının `TextView` üzerinde
kabul etmesine kadar olan bir **istemci alım süresi** ölçümüdür; fiziksel HDMI
katmanında gerçekten göründüğünün veya kullanıcının gördüğünün ölçümü değildir.
Yerel ağın güvenilir ve kullanıcıya ait olması hâlâ gereklidir.


## v0.15 — Eşleştirmeden bağımsız HDMI ve LAN tanılama

Yeni **HDMI katman testi**, `OverlayService.ACTION_HDMI_TEST` ile başlatılır
ve ağ sunucusu gerektirmez. Fiziksel TV'de test yazısı 60 saniye boyunca
Android katmanında çizilmeyi *dener* ve otomatik sonlanır. Vendor/HDMI
uyumluluğu henüz doğrulanmamıştır.

Windows tarafındaki **TV bağlantı testi** mevcut HTTP `show`/`clear` olaylarını
kullanır. Yeni ağ endpoint'i veya protokol sürümü yoktur. Test altyazısı
çeviri belleğine kaydedilmez. Sunucunun `source_acknowledged(session, source_seq)`
deneti, doğru kaynak olayına ait onayı kontrol ederek ilgisiz ACK sonuçlarını
elenir. Bu, fiziksel HDMI görüntülenmesi anlamına gelmez.


## v0.16 PIN oturumu ve uzun sorgu sınırları

- `PairingGate`: jetonlar yalnız Windows işleminin RAM'inde, en fazla dört etkin jeton, **eşleştirmeden sonra 24 saat** geçerlilik. Geçen süre veya kullanıcının "eşleştirmeyi iptal et" kararı yeniden PIN gerektirir. Geçici Windows servisi Start/Stop aynı PairingGate nesnesini korur.
- Başarısız PIN girişleri IP başına 60 saniye / 5 denemeyle sınırlandırılır. Bellekte en fazla 128 etkin IP deneme kaydı tutulur; 60 saniye sonra temizlenir.
- `/api/v1/events` için aynı anda en fazla **8** long-poll isteği. Dokuzuncusu `503 {"error":"too_many_poll_clients"}` alır; TV istemcisinin kısa yeniden deneme politikası çalışabilir.
- TV, HTTP 401 durumunda eski jetonu siler ve ekranda yeniden PIN gerektiren durum gösterir. Normal HDMI self-test PIN gerektirmez.
- Bu protokol hâlâ **şifrelenmemiş LAN HTTP** taşır; güvenilir yerel ağ dışında kullanmak için tasarlanmamıştır.
