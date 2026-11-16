> v0.47.0-dev: Windows gerçek HWND görüntü yakalama/MarianMT/occlusion native acceptance eklendi. 634 Python testinden geçen host kaynaklarını gerçek EXE sayma. Yeni CI sonucu + fiziksel ONVO HDMI ve PS5 eşzamanlılık açık. docs/WINDOWS_REAL_WINDOW_CAPTURE_ACCEPTANCE_V47.md.\n\n**EN GÜNCEL 0.46.0-dev.** Gerçek frozen Windows video/FFmpeg/OCR/MarianMT
kanıtı Actions 43944949539 (3/3, p95 468ms), PS5 ve ONVO HDMI değil.
Güncel detay docs/PRE_DEVICE_ACCEPTANCE_PHASE46.md. Önceki kararlar geçerli.
---

**GÜNCEL v0.45.0-dev:** Gerçek kaynak/güvenlik/cihazsız kabul ilerlemesi
`docs/PRE_DEVICE_ACCEPTANCE_PHASE45.md` dosyasında. Önceki v0.44
native EXE/APK başarısı geçerli; bu kaynak sürümünün yeni native iş akışı
ayrıca kanıtlanmalıdır. Android 9 gerçek özel servisi dışardan açmaya
çalışmak güvenlik gereği başarısızdır, owner UI yoluyla açılması gerekir.
Fiziksel ONVO HDMI testi hâlâ yapılmadı.

> **EN GÜNCEL: v0.44.0-dev — gerçek EXE/APK/MarianMT yok.** Önce `docs/STATUS_20261116_PHASE44.md` ve `docs/NATIVE_ACCEPTANCE_V44.md` oku. Önceki belgeler tarihsel kayıt olarak korunuyor.

> EN GÜNCEL TESLİM: **0.43.0-dev**. Önce `docs/STATUS_20261116_PHASE43.md`
> ve `docs/NATIVE_BUILD_AUTOMATION_V43.md` oku. Gerçek EXE/APK henüz
> üretilmedi, CI workflow sadece kaynak olarak hazır. Eski v0.42 yüzdelerini
> ürün kabulü sanma. Sonraki somut iş native buildi gerçek ortamda çalıştırmak
> ve fiziksel HDMI görünürlüğünü doğrulamaktır.

**GÜNCEL v0.42.0-dev:** v0.41'in üzerine gerçek Windows-LAN/Android-TextView/overlay oluşturma aşamalarını ayrı raporlayan TV tanılaması ve eski bilgisayardan gelen geç history yanıtının iptali eklendi. Önce `docs/STATUS_20261116_PHASE42.md` oku. Gerçek EXE, APK, pretrained MarianMT çıkarımı veya ONVO HDMI kanıtı YOK; host testlerini ürün kabulü sanma. Eski devir kararları geçerlidir.

**GÜNCEL v0.41.0-dev:** Bu paket 0.40 yerine 0.41 tam kaynaktır. İlk okunacak durum: `docs/STATUS_20261116_PHASE41.md`; yeni gerçek kod: `windows/crps/translation.py` warm_up, `windows/crps/gui.py`, `windows/crps/native_pipeline_selftest.py`, iki Windows PowerShell build betiği. Gerçek pretrained MarianMT/EXE/APK/PS5/ONVO HDMI kabulü **sıfır**; kaynak testlerini fiziksel kanıt sanma.

# EN GÜNCEL DURUM v0.40.0-dev

Önce `docs/STATUS_20261116_PHASE40.md` ve `docs/EXECUTION_EVIDENCE_V40.json` belgelerini oku; sonra `WORK_ICIN_ANA_PROMPT.md` dosyasına geç. 567/567 Python ve 166/166 JVM host testleri, 52 Java kaynak stub derlemesi; gerçek pretrained model, Windows EXE, Android APK, PS5 ve ONVO HDMI kabulü **yok**. Öncekiler tarihsel kayıttır.

---

# EN GÜNCEL DURUM v0.39.0-dev

`docs/STATUS_20261116_PHASE39.md` önce okunmalı. Tam kaynak testleri 560/560; gerçek EXE/APK, pretrained model ve ONVO HDMI kabulü henüz yok. Eski sürüm bağlantıları geçmiş kayıtlarıdır.

---

**GÜNCEL 16 KASIM DEVİR EKİ:** Bu paket v0.36.0-dev'dir; `docs/STATUS_20261116_PHASE36.md` son kaynak/test durumu, aşağıdaki v0.35 talimatları tarihsel bilgi içerir. Gerçek EXE/APK/model/HDMI hâlâ yoktur.

# CrPlaystationSubs — Yeni sohbete devralma paketi

**Güncel kaynak sürümü:** v0.35.0-dev. **Paket tarihi:** 16 Kasım 2026.

Bu arşiv orijinal v0.35.0 sürümünün **727 dosyasının tamamını** korur.
Uygulama kaynak kodu, Android Java kaynakları ve test kodu değiştirilmemiştir;
yalnız yeni sohbete devir belgeleri eklenmiş, ana prompt ve SHA manifesti
güncellenmiştir.

## Yeni sohbet asistanına

1. **Önce `WORK_ICIN_ANA_PROMPT.md` dosyasının TAMAMINI oku.** Bu,
   kapsamlı yeni sohbet ana promptudur. Aynı içeriğin yedeği
   `docs/DETAYLI_DEVIR_20261116.md` konumundadır.
2. `docs/STATUS_20261116_PHASE35.md`, `docs/TV_PAIRING_REQUEST_GUARD_V35.md`,
   `README_TR.md`, `docs/ARCHITECTURE.md`, `docs/HARDWARE_ACCEPTANCE_TV.md`
   ve gerçek kod/derleme betiklerini aç.
3. **Hemen gerçek geliştirime devam et.** Kullanıcıya konuyu baştan sorma.
   Özellikle küçük 5–10 dakikalık işler sonrası sürekli yanıtı bitirme.
4. v0.35 kaynak raporu 532/532 Python, 160/160 Java host testi kaydeder.
   **Gerçek MarianMT çıkarımı, Windows EXE, Android APK ve ONVO HDMI fiziksel
   kabulü yoktur.** Test sonuçlarını ürünü bitmiş göstermek için kullanma.
5. Öncelik gerçek model ve native derleme, HDMI/PS5 fiziksel kabul kapılarıdır.
   Kullanıcının asıl hedefi küçük test artımları değil **çalışan ürün**.
6. `docs/DEVIR_PAKETI_BUTUNLUK_20261116.md` bütünlük raporunu incele.

**Not:** Bu ZIP'in içinde çalıştırılabilir `CrPlaystationSubs.exe`, Android `.apk`
veya pretrained model ağırlıkları bulunmaz. Tam **kaynak ve devir** paketidir.
