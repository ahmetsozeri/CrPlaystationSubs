# Görünür Remote Play penceresi — Güvenli OCR ve kalibrasyon

CrPlaystationSubs'un `WindowScreenSource` sınıfı bağımsız PS5 istemcisi
DEĞİLDİR. Windows masaüstünde **zaten açık, görünür ve örtülmemiş** bir video
penceresinin istemci piksellerini `PIL.ImageGrab` ile okur. `ImageGrab`
uygulamaya özel gizli görüntü alıcısı değildir; masaüstünün o koordinatlardaki
**görünür** görüntüsünü okur. Bu nedenle seçilen pencerenin üzerine başka
uygulama gelirse önceki sürümlerde yanlış metinler OCR'a girebilirdi.

## v0.31 davranışı

1. `_client_origin_and_size()` seçilen görünür Remote Play penceresinin
   HWND kimliğini, konumunu, boyutunu bulur. Aynı başlıktan iki pencere varsa
   kaynak zaten hata vererek seçim ister.
2. Seçilmiş altyazı bölgesinin merkez koordinatına `WindowFromPoint(POINT)`
   uygulanır. Görünen HWND hedefin kendisiyse veya `GetAncestor(...,GA_ROOT=2)`
   hedef top-level HWND ise örnek alınır; aksi durumda `CaptureOccluded`.
3. `ImageGrab.grab(...,all_screens=True)` sonrasında **ikinci** hit-test
   yapılır. O anda başka uygulama öne geldiyse ekran görüntüsü OCR'a verilmez.
4. Geçici örtülme sırasında `OcrMonitor` bekleyen görüntüleri siler,
   eski OCR sonucunu geçersizleştirir, ekrandaki eski altyazıyı kaldırır,
   300ms aralıklarla görünürlüğün geri dönmesini bekler. Kullanıcı OCR'ı
   yeniden başlatmak zorunda değildir. Kalıcı harici aygıt arızaları
   önceki sınırlı yeniden başlatma kurallarına tabidir.
5. `Bölgeyi görerek seç` ve `Görüntü penceresini doğrula` kaynakları da
   öndeki pencereyi kontrol eder. Tk arayüzü doğrulama sırasında ikon hâline
   getirilip sonuçtan sonra geri yüklenir. Multi-monitor sisteminde negatif
   ekran koordinatları için `all_screens=True` kullanılır.

**Bu yalnız basit top-level HWND kimliği ve görünürlük kontrolüdür.** Bir
pikselin gerçekten PS5 oyununa ait olduğunu, Remote Play videosunun siyah
olmadığını, DRM/telif korumasını, tam ekran bütün bölgenin örtülmediğini
veya ONVO HDMI üst katmanının fiziksel görüntülendiğini ispatlamaz.

## Teknik dayanak

- Win32 `WindowFromPoint(POINT)` — Microsoft:
  https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-windowfrompoint
- Win32 `GetAncestor(HWND, GA_ROOT=2)` — Microsoft:
  https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getancestor

## Test sınırı

`test_window_occlusion_v31.py`, `test_visible_calibration_v31.py` ve
`test_occlusion_recovery_v31.py` üretim Python kodunu taklit edilen Win32
çağrılarıyla ve gerçek OCR thread döngüsüyle test eder. Host ortamı Linux'tur;
**gerçek Windows 11 / PS5 / ONVO cihaz testi bu raporda yoktur.**
