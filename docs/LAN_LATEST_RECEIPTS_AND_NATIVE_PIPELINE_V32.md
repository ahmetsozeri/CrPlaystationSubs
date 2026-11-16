# CrPlaystationSubs — v0.32: tazelik onayı ve gerçek Windows/LAN işlem zinciri

## 1. TV'nin kabul ettiği artık geçersiz altyazı (giderilen hata)

Windows `EventBus` önceden gösterim süresi dolmamış her `SHOW` için gelen
`/api/v1/ack` isteğini kabul edebiliyordu. Hâlbuki TV'ye yeni bir SHOW veya
CLEAR gönderildiyse, eski altyazının alım onayı **artık o anın oynatma
başarısı değildir**.

Yeni `EventBus.send`: sıralama filtrelerini geçen her yeni olayda eski bekleyen
SHOW onayları iptal edilir. `EventBus.acknowledge`: yalnız geçerli oturumun
en güncel `SHOW` olayını, gösterim süresi bitmeden ve tek kullanım koşuluyla
kabul eder. Gecikmiş CLEAR/SHOW ve eski oturum filtreleri korunur. Eski
altyazının daha önce gerçekten alınıp kaydedilmiş onayı geriye dönük
silinmez; bu telemetri yalnız **uygulama seviyesinde alımı** gösterir.

- Test: `windows/tests/test_lan_superseded_receipts_v32.py` — gerçek EventBus,
  zorlanmış sıralama/saat senaryoları.
- Test: `windows/tests/test_lan_latest_ack_http_v32.py` — localhost HTTP,
  gerçek PIN eşleştirme, TV istemci gibi GET/POST, yeni SHOW ve CLEAR.

## 2. Üretim Windows EXE için gerçek nöral/LAN zinciri (yeni kabul kapısı)

`windows/crps/native_pipeline_selftest.py`, yalnız paketinde gerçek,
SHA-256 doğrulanmış model bulunan **frozen Windows EXE** içinde pozitif
ürün-öncesi kabul verebilir. Tek testte:

1. `models/marian-ct2` içindeki ağırlıkların manifestini doğrular.
2. Gerçek `CTranslate2Translator` modelini CPU üzerinde açar.
3. Oyun metni içermeyen iki İngilizce test cümlesini gerçek `CaptionEngine`
   işçisine sırayla gönderir; çeviri veritabanını bilerek bypass eder.
4. Windows'un gerçek `LanServer` sınıfıyla **127.0.0.1 üzerinde rastgele yerel
   portta** HTTP sunucusu açar, geçici PIN ile eşleştirir.
5. `/api/v1/events` gerçek long-poll üzerinden Türkçe SHOW olaylarını okur,
   her cümlede geçerli SHOW onayı için `/api/v1/ack` çağırır.
6. İki kaynak cümle için iki SHOW ve iki alım onayı yoksa kabul başarısız olur.
   Hiçbir metin/oyun klibi kabul raporuna yazılmaz.

**Gerçek PS5/ONVO cihazı olmadığından** host testleri `model_factory` ile bir
test çeviricisi kullanır ve `status=host_fixture_only` döndürür. Bu asla
native üretim kanıtı sayılmaz. Gerçek Windows EXE model ağırlığı olmadan
`status=passed` alamaz. Üç ayrı kabul kapısı vardır: OCR binary selftest,
semantik MarianMT binary selftest, ve entegre MarianMT–CaptionEngine–LAN
binary selftest.

Yeni çıkış: `CrPlaystationSubs.exe --pipeline-selfcheck-out <dosya.json>`.
PowerShell üretim derleme zinciri bu komutu EXE üzerinden zorunlu çalıştırır;
`PIPELINE_BINARY_SELFTEST.json` yetersizse durur. `release_bundle.py` kaynak
manifesti üretmeden önce bu raporu OCR/MarianMT raporlarıyla birlikte kontrol
eder. `-SkipNeuralAcceptance` yalnız **geliştirme** paketidir ve eski pozitif
kanıt dosyaları temizlenir.

Bu localhost testinde Android tarafına gerçek paket **kurulmaz** ve fiziksel
HDMI altyazısı **görülmez**. Uzun diyaloglar, oyunun gerçek OCR hataları,
TV compositor, ağ gecikmesi ve PS5 Remote Play/HDMI eşzamanlılığı ayrı donanım
kabulü gerektirir.
