"""Local screenshot calibration dialog. Screenshots are never written to disk."""
from __future__ import annotations

from threading import Thread
import tkinter as tk
from tkinter import messagebox

from .calibration import clamp_region, suggested_regions
from .capture import RegionOcr


class CalibrationDialog:
    def __init__(self, parent, image, on_apply, on_status=lambda _: None):
        from PIL import ImageTk
        self.parent, self.image, self.on_apply = parent, image, on_apply
        self.on_status = on_status
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("CrPlaystationSubs · OCR bölgesi seçimi")
        self.dialog.configure(bg="#101928")
        self.dialog.geometry("1020x740")
        self.dialog.minsize(690, 450)
        self.dialog.protocol("WM_DELETE_WINDOW", self.close)
        self._closed = False
        self._drag_start = None
        self._shape = None
        self.region = None
        w, h = image.size
        self.scale = min(960/w, 520/h, 1)
        self.view_w, self.view_h = round(w*self.scale), round(h*self.scale)
        self.photo = ImageTk.PhotoImage(image.resize((self.view_w, self.view_h)))

        info = tk.Label(self.dialog, text="Fareyle altyazı bölgesini seç. ‘Otomatik öner’ sonucu bir öneridir; onaylaman gerekir.",
                        bg="#101928", fg="#e4eeff", font=("Segoe UI", 11))
        info.pack(pady=12)
        frame = tk.Frame(self.dialog, bg="#101928")
        frame.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(frame, width=self.view_w, height=self.view_h,
                                bg="#182333", highlightthickness=0, cursor="crosshair")
        self.canvas.pack(padx=14, pady=4)
        self.canvas.create_image(0, 0, image=self.photo, anchor="nw")
        self.canvas.bind("<ButtonPress-1>", self._down)
        self.canvas.bind("<B1-Motion>", self._drag)
        self.canvas.bind("<ButtonRelease-1>", self._up)
        self.note = tk.StringVar(value="Oyun altyazısının bulunduğu alanı seç.")
        tk.Label(self.dialog, textvariable=self.note, bg="#101928", fg="#89d9fb",
                 wraplength=980, font=("Segoe UI", 10)).pack(pady=7)
        actions = tk.Frame(self.dialog, bg="#101928")
        actions.pack(pady=8)
        for caption, command in (("Otomatik öner", self.auto_suggest),
                                 ("Seçilen bölgeyi OCR ile test et", self.test_ocr),
                                 ("Bu bölgeyi kullan", self.apply),
                                 ("İptal", self.close)):
            tk.Button(actions, text=caption, command=command, bg="#223957", fg="white",
                      relief="flat", padx=12, pady=8).pack(side="left", padx=6)

    def _coord(self, event):
        return (max(0, min(self.view_w, event.x)), max(0, min(self.view_h, event.y)))

    def _down(self, event):
        self._drag_start = self._coord(event)
        self._show_rect((*self._drag_start, *self._drag_start))

    def _drag(self, event):
        if self._drag_start:
            self._show_rect((*self._drag_start, *self._coord(event)))

    def _up(self, event):
        if not self._drag_start:
            return
        ax, ay = self._drag_start
        bx, by = self._coord(event)
        self._drag_start = None
        rect = (round(ax/self.scale), round(ay/self.scale),
                round(bx/self.scale), round(by/self.scale))
        try:
            self.region = clamp_region(self.image.size, rect)
            self.note.set(f"Bölge: {self.region.left},{self.region.top}  "
                          f"{self.region.width}×{self.region.height} px")
        except ValueError as exc:
            self.region = None
            self.note.set(str(exc))

    def _show_rect(self, rect):
        if self._shape:
            self.canvas.delete(self._shape)
        self._shape = self.canvas.create_rectangle(*rect, outline="#53ddbd", width=3)

    def _select(self, region, message):
        self.region = region
        scale = self.scale
        self._show_rect((int(region.left*scale), int(region.top*scale),
                         int((region.left+region.width)*scale),
                         int((region.top+region.height)*scale)))
        self.note.set(message)

    def _run_async(self, task, done):
        def work():
            try:
                result = task()
                self.dialog.after(0, lambda: done(result, None))
            except Exception as exc:
                message = str(exc)
                try: self.dialog.after(0, lambda: done(None, message))
                except RuntimeError: pass
        Thread(target=work, name="crps-calibration", daemon=True).start()

    def auto_suggest(self):
        self.note.set("Görüntünün alt kısmında OCR taranıyor...")
        def done(candidates, error):
            if self._closed: return
            if error:
                self.note.set("Otomatik arama başarısız: " + error[:150])
            elif not candidates:
                self.note.set("Yeterince güvenilir İngilizce yazı bulunamadı. Fareyle seçebilirsin.")
            else:
                best = candidates[0]
                self._select(best.region, f"Öneri (güven {best.confidence:.0%}): {best.english[:115]}")
        self._run_async(lambda: suggested_regions(self.image), done)

    def test_ocr(self):
        if self.region is None:
            self.note.set("Önce alan seçmelisin")
            return
        region = self.region
        self.note.set("Seçilen bölgede gerçek Tesseract OCR çalışıyor...")
        def done(result, error):
            if self._closed: return
            self.note.set("OCR hatası: " + error[:150] if error else
                          f"OCR güveni {result[1]:.0%} · {result[0][:135] or '(metin okunamadı)'}")
        self._run_async(lambda: RegionOcr().read(self.image.crop(region.bbox)), done)

    def apply(self):
        if not self.region:
            messagebox.showwarning("Bölge seçimi", "Önce altyazı bölgesini seçmelisin", parent=self.dialog)
            return
        self.on_apply(self.region)
        self.close()

    def close(self):
        self._closed = True
        self.dialog.destroy()
        self.photo = None
        self.image = None
