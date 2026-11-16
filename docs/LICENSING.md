# Bağımsızlık, ücretsiz dağıtım ve kaynak hakları

- Bu sürümün uygulama kodu sıfırdan yazıldı ve `LICENSE` altındaki MIT lisansı ile sunuluyor.
- Bu kaynak paketine üçüncü taraf bir uygulamanın kodu, logosu, görselleri veya oyun diyalogları dahil edilmedi.
- İsteğe bağlı Python bağımlılıkları ve özellikle indirilecek tüm yapay zekâ modelleri ayrı lisanslara tabidir. Model paketlerini yeniden dağıtmadan önce her modelin güncel lisansını kontrol edin.
- Oyunların İngilizce veya Türkçe metinlerini hak sahibinin izni olmadan paketleyip başkalarına dağıtmayın.
- Windows EXE/Android APK ileride birleştirilirken kullanılan açık kaynak ikili dosyaların lisans, telif ve atıf belgeleri ilgili dağıtım paketine eklenecek.
- Geliştiricinin kendi oluşturduğu genel çeviri belleği kayıtları ancak hakları uygun materyalden üretilmişse dağıtılabilir.

## v0.4 — kullanıcı oyun paketi verileri

Yeni `pack_tool.py` ve GUI paket içe aktarma özelliği kullanıcıya kaynağın işlenmesine izinli olduğunu teyit ettirir. Genel çevrimdışı çeviri aracının MIT lisansı, oyun diyalogları ve ticari oyun senaryolarının telif haklarını kullanıcıya devretmez. Paketin içine hiçbir gerçek oyunun İngilizce/Türkçe diyalogu veya üçüncü tarafın hazır çeviri verisi eklenmemiştir. Kaynak kullanıcı tarafından yetkili biçimde edinilmeli ve ayrıca paylaşım izni yoksa yeniden dağıtılmamalıdır.


## Marka ve görüntü kaynağı bildirimi (v0.9)

CrPlaystationSubs bağımsız bir topluluk projesidir; Sony Interactive Entertainment
ve PlayStation markalarıyla resmî bağlantısı veya onayı yoktur. Resmî Windows
Remote Play yazılımı bu kaynakta **yer almaz** ve paketimiz tarafından dağıtılmaz.
Uygulama yalnız kullanıcının zaten açık tuttuğu Windows penceresinin görünür
piksel içeriğinden OCR okumayı deneyebilir. Üçüncü tarafların gizli kaynaklarını
veya telif korumalarını atlatan kod içermez.

Yerel EN→TR model kurulumu artık resmî SafeTensors biçimini ister; model
lisansı ve kaynağı, her ikili dağıtım öncesinde ayrıca teyit edilmelidir.


## v0.22 — Taşınabilir Windows EXE ile lisanslı MarianMT modelinin dağıtımı

Model kaynağı: Helsinki-NLP / OPUS-MT, `opus-mt-tc-big-en-tr`.
Lisans: CC BY 4.0. Resmî model deposu:
https://huggingface.co/Helsinki-NLP/opus-mt-tc-big-en-tr
Lisans metni: https://creativecommons.org/licenses/by/4.0/

**Kaynak ZIP'inde model ağırlığı bulunmaz.** Kullanıcı Windows'ta sabitlenmiş
resmî ağırlıkları yasal olarak edinip dönüştürürse, derleme betiği CT2 INT8
modelini EXE ile birlikte dağıtıma ekler. Bu türetilmiş model klasöründe
`MODEL_NOTICE.txt` ve `MODEL_SHA256.json` bulunur. `MODEL_NOTICE.txt`,
yaratıcı atfını, lisans bağlantısını ve INT8 dönüştürme değişikliğini belirtir.
Başka cihazlara yeniden dağıtılırken model klasörü ve atfı korunmalıdır.
Modelin doğrulanmış çevrimdışı çalışması **ayrıca**, gerçek Windows EXE
üzerinden en az iki Türkçe cümleyle sınanmalıdır. Sahte model dosyasının
yapısal bütünlük testini geçmesi gerçek Türkçe çıkarım kanıtı değildir.
