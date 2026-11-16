"""Original standalone Tk interface, intentionally free of web/Node tooling."""
from __future__ import annotations
from collections import deque
from dataclasses import replace
import queue
import os
import subprocess
import sys
from pathlib import Path
import socket
from threading import Thread
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter import font as tkfont
import time

from . import __version__
from .capture import CaptureRegion, OcrMonitor, WindowScreenSource, list_visible_windows
from .remote_play_window import candidates, sole_strong_match
from .calibration import screenshot_for_calibration
from .calibration_ui import CalibrationDialog
from .diagnostics import evaluate, prove_offline_translation
from .acceptance import run_acceptance
from .model_benchmark import benchmark_selected
from .history import BufferedHistory
from .game_profiles import GameProfileStore
from .win32_dpi import enable_physical_pixel_coordinates
from .video_devices import FFmpegDirectShowSource, list_directshow_video_devices
from .engine import CaptionEngine
from .lan import EventBus, LanServer, PairingGate
from .memory import TranslationMemory
from .packs import read_entries
from .ps5_discovery import find_ps5
from .video_replay import VideoReplayMonitor
from .settings import AppSettings, data_dir, load_settings, save_settings
from .translation import CTranslate2Translator, LocalOllamaTranslator, PrioritizedTranslator, QuietHybridTranslator

BG = "#101928"
PANEL = "#172337"
PANEL2 = "#1e2d44"
FG = "#eff5ff"
MUTED = "#a7b9d0"
BLUE = "#6bb8ff"
TEAL = "#53ddbd"

class Application:
    def __init__(self):
        enable_physical_pixel_coordinates()
        self.root = tk.Tk()
        self.root.title("CrPlaystationSubs · Windows")
        self.root.geometry("1050x720")
        self.root.minsize(860, 600)
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self._fonts = {}
        self.settings = load_settings()
        self.memory = TranslationMemory(data_dir() / "translations.sqlite3")
        self.profiles = GameProfileStore(data_dir() / "profiles")
        self.ui_q: queue.SimpleQueue[str] = queue.SimpleQueue()
        self.ui_actions = queue.SimpleQueue()
        self.bus = EventBus()
        self.gate = PairingGate()
        self.bus.subscribe(self._on_event)
        self.server = None
        self.engine = None
        self.monitor = None
        self.history = None
        self._start_generation = 0
        self._starting = False
        self._model_install_proc = None
        self._model_install_generation = 0
        self.status_var = tk.StringVar(value="Henüz başlatılmadı")
        self.pin_var = tk.StringVar(value="——")
        self.address_var = tk.StringVar(value="—")
        self.source_var = tk.StringVar()
        self.turkish_var = tk.StringVar()
        self.game_var = tk.StringVar(value=self.settings.game)
        self.backend_var = tk.StringVar(value=self.settings.backend)
        self.fps_var = tk.StringVar(value=str(int(self.settings.capture_fps)))
        self.window_title_var = tk.StringVar(value=self.settings.capture_window_title)
        self._window_reference = (self.settings.window_reference_width,
                                  self.settings.window_reference_height)
        self._calibrated_title = self.settings.capture_window_title
        self.video_device_var = tk.StringVar(value=self.settings.video_device_name)
        self.model_var = tk.StringVar(value=self.settings.model_dir)
        self.device_var = tk.StringVar(value=self.settings.translation_device)
        self.ollama_var = tk.StringVar(value=self.settings.ollama_model)
        self.workers_var = tk.StringVar(value=str(self.settings.translation_workers))
        self.region_vars = [tk.StringVar(value=str(v)) for v in
                            (self.settings.region_left, self.settings.region_top,
                             self.settings.region_width, self.settings.region_height)]
        self._render()
        self.root.after(200, self._tick)

    def _font(self, size: int, bold: bool = False):
        key = (size, bold)
        if key not in self._fonts:
            self._fonts[key] = tkfont.Font(family="Segoe UI", size=size, weight="bold" if bold else "normal")
        return self._fonts[key]

    def _label(self, parent, content, fg=FG, size=10, bold=False, **kw):
        return tk.Label(parent, **({"textvariable": content} if isinstance(content, tk.StringVar) else {"text": content}), bg=parent.cget("bg"), fg=fg,
                        font=self._font(size, bold), **kw)

    def _entry(self, parent, value, width=20):
        return tk.Entry(parent, textvariable=value, width=width, bg=PANEL2, fg=FG,
                        insertbackground=FG, relief="flat", bd=0,
                        highlightthickness=1, highlightbackground="#344762", highlightcolor=BLUE)

    def _button(self, parent, label, command, primary=False):
        return tk.Button(parent, text=label, command=command, bg=TEAL if primary else PANEL2,
                         fg="#092234" if primary else FG, relief="flat", padx=14,
                         pady=9, cursor="hand2", activebackground=BLUE, font=self._font(10, True))

    def _card(self, parent, title):
        f = tk.Frame(parent, bg=PANEL, padx=17, pady=14)
        self._label(f, title, size=12, bold=True).pack(anchor="w", pady=(0, 10))
        return f

    def _render(self):
        hero = tk.Frame(self.root, bg=BG, padx=25, pady=16)
        hero.pack(fill="x")
        self._label(hero, "CrPlaystationSubs", size=23, bold=True).pack(side="left")
        self._label(hero, f"  •  WINDOWS / TV  |  v{__version__} GELİŞTİRME", fg=MUTED, size=9).pack(side="left", pady=(12, 0))

        header = tk.Frame(self.root, bg=PANEL2, padx=20, pady=12)
        header.pack(fill="x", padx=25)
        self._label(header, "Durum:", fg=MUTED).pack(side="left")
        self._label(header, self.status_var, fg=TEAL).pack(side="left", padx=8)
        self.stats_var = tk.StringVar(value="OCR — | gösterilen — | p95 —")
        self._label(header, self.stats_var, fg=MUTED, size=9).pack(side="left", padx=10)
        self._button(header, "Motoru başlat", self.start, True).pack(side="right", padx=6)
        self._button(header, "Durdur", self.stop).pack(side="right")

        # The Windows layout can become taller than a 720p screen once the
        # diagnostic/model controls are expanded. Scroll only the content;
        # leave the status strip and Start/Stop buttons always visible.
        body_host = tk.Frame(self.root, bg=BG)
        body_host.pack(fill="both", expand=True)
        content_canvas = tk.Canvas(body_host, bg=BG, bd=0, highlightthickness=0)
        body_scroll = tk.Scrollbar(body_host, orient="vertical", command=content_canvas.yview)
        content_canvas.configure(yscrollcommand=body_scroll.set)
        body_scroll.pack(side="right", fill="y")
        content_canvas.pack(side="left", fill="both", expand=True)
        body = tk.Frame(content_canvas, bg=BG, padx=25, pady=15)
        body_window = content_canvas.create_window((0, 0), anchor="nw", window=body)
        body.bind("<Configure>", lambda _: content_canvas.configure(scrollregion=content_canvas.bbox("all")))
        content_canvas.bind("<Configure>",
                            lambda event: content_canvas.itemconfigure(body_window, width=event.width))
        self.content_canvas = content_canvas
        def on_scroll(event):
            if event.widget.winfo_toplevel() is not self.root:
                return
            if event.delta:
                content_canvas.yview_scroll(-int(event.delta / 120) or (-1 if event.delta > 0 else 1), "units")
        self.root.bind_all("<MouseWheel>", on_scroll, add="+")
        body.grid_columnconfigure(0, weight=2)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(2, weight=1)

        manual = self._card(body, "01  ·  Test ve kişisel çeviri belleği")
        manual.grid(row=0, column=0, sticky="nsew", padx=(0, 12), pady=(0, 12))
        self._label(manual, "İngilizce altyazı", fg=MUTED).pack(anchor="w")
        self._entry(manual, self.source_var, width=64).pack(fill="x", pady=(4, 8), ipady=6)
        self._label(manual, "Türkçe karşılık (kendin girersen çeviri belleğine kaydedilir)", fg=MUTED).pack(anchor="w")
        self._entry(manual, self.turkish_var, width=64).pack(fill="x", pady=(4, 10), ipady=6)
        row = tk.Frame(manual, bg=PANEL)
        row.pack(anchor="w")
        self._button(row, "Çeviriyi kaydet", self.save_translation, True).pack(side="left", padx=(0, 8))
        self._button(row, "Altyazıyı gönder", self.send_manual).pack(side="left")
        self._button(row, "Oyun paketi al", self.import_game_pack).pack(side="left", padx=(8, 0))

        lan = self._card(body, "02  ·  Android TV bağlantısı")
        lan.grid(row=0, column=1, sticky="nsew", pady=(0, 12))
        self._label(lan, "Windows IP / port", fg=MUTED).pack(anchor="w")
        self._label(lan, self.address_var, size=12, bold=True).pack(anchor="w", pady=(2, 10))
        self._label(lan, "Geçici eşleştirme kodu", fg=MUTED).pack(anchor="w")
        self._label(lan, self.pin_var, fg=TEAL, size=22, bold=True).pack(anchor="w")
        self._button(lan, "Yeni kod oluştur", self.new_pairing_code).pack(anchor="w", pady=10)
        self._button(lan, "TV'ye test altyazısı gönder (4,5 sn)", self.send_tv_test).pack(anchor="w", pady=(0, 8))
        self._button(lan, "Eşleştirmeleri iptal et", self.revoke_pairing).pack(anchor="w")
        self._button(lan, "PS5'i ağda bul (durum)", self.discover_ps5).pack(anchor="w", pady=(8,0))
        self._label(lan, "Aynı yerel ağ · HTTP şifreli değil", fg=MUTED, size=9).pack(anchor="w")

        capture = self._card(body, "03  ·  Ekran bölgesi ve OCR")
        capture.grid(row=1, column=0, sticky="nsew", padx=(0, 12), pady=(0, 12))
        cr = tk.Frame(capture, bg=PANEL)
        cr.pack(fill="x")
        for text, var in zip(("Sol", "Üst", "Genişlik", "Yükseklik"), self.region_vars):
            col = tk.Frame(cr, bg=PANEL)
            col.pack(side="left", padx=(0, 12))
            self._label(col, text, fg=MUTED).pack(anchor="w")
            self._entry(col, var, width=9).pack(ipady=5)
        self._label(capture, "Görüntü yakalama hızı (FPS)", fg=MUTED, size=9).pack(anchor="w", pady=(8, 2))
        fps_menu = tk.OptionMenu(capture, self.fps_var, "6", "10", "12", "15", "20")
        fps_menu.configure(bg=PANEL2, fg=FG, highlightthickness=0, relief="flat")
        fps_menu["menu"].configure(bg=PANEL2, fg=FG)
        fps_menu.pack(anchor="w")
        self._label(capture, "Hızlı diyaloglarda 12–15 FPS önerilir; yüksek FPS CPU yükünü artırabilir.",
                    fg=MUTED, size=9).pack(anchor="w", pady=(0, 4))
        self._label(capture, "Opsiyonel görünür pencere başlığı (boş = masaüstü koordinatı)", fg=MUTED, size=9).pack(anchor="w", pady=(8, 2))
        self._entry(capture, self.window_title_var, width=52).pack(fill="x", ipady=4)
        self._button(capture, "Remote Play penceresini bul", self.detect_remote_play_window).pack(anchor="w", pady=(5, 0))
        self._button(capture, "Açık pencerelerden seç", self.choose_window).pack(anchor="w", pady=(5, 0))
        self._label(capture, "Opsiyonel Windows DirectShow / sanal kamera adı (doluysa pencereye öncelikli)",
                    fg=MUTED, size=9).pack(anchor="w", pady=(8, 2))
        self._entry(capture, self.video_device_var, width=52).pack(fill="x", ipady=4)
        capture_row = tk.Frame(capture, bg=PANEL)
        capture_row.pack(anchor="w", pady=(10, 0))
        self._button(capture_row, "OCR izlemeyi aç", self.enable_ocr).pack(side="left", padx=(0,8))
        self._button(capture_row, "Video ile dene", self.replay_video).pack(side="left")
        self._button(capture_row, "Bölgeyi görerek seç", self.calibrate_region).pack(side="left", padx=(8,0))
        self._button(capture, "Görüntü penceresini doğrula", self.probe_game_frame).pack(anchor="w", pady=(6,0))
        self._button(capture, "Windows video aygıtlarını listele", self.list_video_devices).pack(anchor="w", pady=(6,0))
        self._label(capture, "Pencere açık ve görünür olmalı. Kalibrasyonla seçilen alan pencere boyutuyla ölçeklenir.", fg=MUTED, size=9).pack(anchor="w", pady=7)

        options = self._card(body, "04  ·  Çevrimdışı motor")
        options.grid(row=1, column=1, sticky="nsew", pady=(0, 12))
        self._label(options, "Oyun profili", fg=MUTED).pack(anchor="w")
        self._entry(options, self.game_var).pack(fill="x", pady=(0, 6), ipady=4)
        game_row = tk.Frame(options, bg=PANEL)
        game_row.pack(fill="x", pady=(0, 6))
        self._button(game_row, "Profili kaydet", self.save_game_profile).pack(side="left", padx=(0, 6))
        self._button(game_row, "Profil yükle", self.load_game_profile).pack(side="left")
        self._label(options, "Motor", fg=MUTED).pack(anchor="w")
        select = tk.OptionMenu(options, self.backend_var, "memory", "ctranslate2", "ollama", "hybrid")
        select.configure(bg=PANEL2, fg=FG, highlightthickness=0, relief="flat", activebackground=BLUE)
        select["menu"].configure(bg=PANEL2, fg=FG)
        select.pack(fill="x")
        self._label(options, "Yerel model klasörü / Ollama modeli", fg=MUTED, size=9).pack(anchor="w", pady=(5, 2))
        self._entry(options, self.model_var).pack(fill="x", ipady=4)
        self._entry(options, self.ollama_var).pack(fill="x", pady=5, ipady=4)
        self._label(options, "MarianMT donanımı (hibrit modda CPU önerilir)", fg=MUTED, size=9).pack(anchor="w")
        device_menu = tk.OptionMenu(options, self.device_var, "cpu", "cuda")
        device_menu.configure(bg=PANEL2, fg=FG, highlightthickness=0, relief="flat")
        device_menu["menu"].configure(bg=PANEL2, fg=FG)
        device_menu.pack(fill="x")
        self._label(options, "Eşzamanlı çeviri (1 veya 2)", fg=MUTED, size=9).pack(anchor="w")
        self._entry(options, self.workers_var, width=5).pack(anchor="w", ipady=3)
        self._button(options, "Çevrimdışı modeli kur (Windows)", self.install_model).pack(anchor="w", pady=(5,0))
        self._button(options, "Var olan model klasöründen kur", self.install_local_model).pack(anchor="w", pady=(5,0))
        self._button(options, "Sistem ve model denetimi", self.run_diagnostics).pack(anchor="w", pady=(6,0))
        self._button(options, "Gerçek kabul koşullarını kontrol et", self.run_acceptance_checks).pack(anchor="w", pady=(6,0))
        self._button(options, "Gerçek İngilizce → Türkçe testi", self.test_real_translation).pack(anchor="w", pady=(6,0))
        self._button(options, "15 cümleyle gerçek model hızını ölç", self.run_model_benchmark).pack(anchor="w", pady=(6,0))
        self._label(options, "Hibrit: Marian anında; Qwen yalnız sessiz aralıkta sonraki tekrar için.",
                    fg=MUTED, size=9).pack(anchor="w")
        self._label(options, "İlk kurulum için internet gerekir; sonrasında yerel çalışır.",
                    fg=MUTED, size=9).pack(anchor="w")
        self._label(options, "Bellek modu bilinmeyen cümleleri uydurmaz.", fg=MUTED, size=9).pack(anchor="w")

        logs = self._card(body, "05  ·  Olaylar ve zamanlama")
        logs.grid(row=2, column=0, columnspan=2, sticky="nsew")
        self.logbox = tk.Text(logs, bg=PANEL2, fg="#d7e7fc", insertbackground=FG,
                              relief="flat", height=6, wrap="word", state="disabled")
        self.logbox.pack(fill="both", expand=True)
        self._log("Hazır. Yerel çeviri modeli yüklenmediyse yalnız kayıtlı çeviriler gösterilir.")

    def _log(self, message):
        if not hasattr(self, "logbox"): return
        self.logbox.configure(state="normal")
        self.logbox.insert("end", time.strftime("%H:%M:%S") + "  " + str(message) + "\n")
        self.logbox.see("end")
        self.logbox.configure(state="disabled")

    def _tick(self):
        try:
            for _ in range(30): self._log(self.ui_q.get_nowait())
        except queue.Empty: pass
        try:
            for _ in range(10): self.ui_actions.get_nowait()()
        except queue.Empty: pass
        if self.engine:
            stats = self.engine.stats()
            ocr_extra = ""
            if isinstance(self.monitor, OcrMonitor):
                o = self.monitor.stats()
                ocr_extra = (f" | OCR {o.recognized}/{o.captured} | atlanan {o.overwritten + o.stale}"
                             f" | yeniden bağlanma {o.reconnects} | örtülme {o.occlusion_pauses}"
                             f" | görüntü hatası {o.capture_errors}")
            delivery = self.bus.delivery_stats()
            tv_extra = (f" | TV alım p95 {delivery.p95_ms} ms ({delivery.acknowledged})"
                        if delivery.acknowledged else " | TV alım ölçülmedi")
            self.stats_var.set(f"Alınan {stats.source_count} | gösterilen {stats.shown} | "
                               f"anlık {stats.instant_shown} | p95 {stats.p95_latency_ms} ms" +
                               ocr_extra + tv_extra)
        self.root.after(200, self._tick)

    def _settings(self):
        values = [int(v.get()) for v in self.region_vars]
        CaptureRegion(*values)
        chosen_title = self.window_title_var.get().strip()
        reference = (self._window_reference if chosen_title == self._calibrated_title
                     else (0, 0))
        model_selected = self.model_var.get().strip()
        previous = self.settings.model_dir
        # A user typing a different path is an explicit custom selection.
        # The normal installed path and the currently bundled path remain
        # portable auto selections. Old profiles without this field are auto.
        from .model_bundle import packaged_dir
        default_model = data_dir() / 'models' / 'opus-mt-tc-big-en-tr-int8'
        bundled = packaged_dir()
        def same(a, b):
            return b is not None and os.path.normcase(str(Path(a).resolve())) == os.path.normcase(str(Path(b).resolve()))
        policy = self.settings.model_path_policy
        if model_selected != previous:
            policy = ('auto' if (not model_selected or same(model_selected, default_model)
                                 or same(model_selected, bundled)) else 'custom')
        return AppSettings(game=self.game_var.get().strip() or "default",
                           region_left=values[0], region_top=values[1],
                           region_width=values[2], region_height=values[3],
                           backend=self.backend_var.get(), model_dir=model_selected,
                           model_path_policy=policy,
                           ollama_model=self.ollama_var.get(),
                           translation_device=self.device_var.get(), port=self.settings.port,
                           capture_fps=float(self.fps_var.get()),
                           translation_workers=self._read_workers(),
                           capture_window_title=chosen_title,
                           window_reference_width=reference[0],
                           window_reference_height=reference[1],
                           video_device_name=self.video_device_var.get().strip())

    def _read_workers(self) -> int:
        count = int(self.workers_var.get())
        if count not in (1, 2):
            raise ValueError("Eşzamanlı çeviri sayısı yalnızca 1 veya 2 olabilir")
        return count

    @staticmethod
    def _lan_ip():
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
                sock.connect(("192.0.2.1", 1))
                return sock.getsockname()[0]
        except OSError: return "Bilgisayarın yerel IPv4 adresi"

    def _model_setup_script(self):
        if getattr(sys, "frozen", False):
            return Path(sys.executable).resolve().parent / "tools" / "setup_model_windows.ps1"
        return Path(__file__).resolve().parents[1] / "setup_model_windows.ps1"

    def _model_setup_finished(self, generation: int, exit_code: int):
        """Update only model controls after a successful *real installer* exit.

        Do not overwrite unsaved OCR, game or window selections. Never claim
        success merely because a PowerShell window opened.
        """
        if generation != self._model_install_generation:
            return
        self._model_install_proc = None
        if exit_code != 0:
            self._log(f"Yerel model kurulumu başarısız (çıkış kodu {exit_code}); önceki ayarlar korundu")
            self.status_var.set("Model kurulumu başarısız")
            return
        installed = load_settings()
        folder = Path(installed.model_dir).expanduser()
        if installed.backend not in ('ctranslate2','hybrid') or not (folder / 'model.bin').is_file():
            self._log("Model kurulum işlemi bitti fakat çalışan çevrimdışı motor doğrulanamadı; başarı sayılmadı")
            self.status_var.set("Model doğrulanamadı")
            return
        self.backend_var.set('ctranslate2')
        self.model_var.set(str(folder))
        self.device_var.set(installed.translation_device)
        self.status_var.set("MarianMT kuruldu; motoru başlatabilirsin")
        self._log("Yerel MarianMT kurulumunun gerçek çeviri testi geçti; model ayarları arayüze yüklendi")

    def _start_model_setup(self, local_source: str | None = None):
        if self.engine or self._starting:
            messagebox.showinfo("Önce durdur", "Model dosyalarını değiştirmeden önce çalışan çeviri motorunu durdur.")
            return
        process = getattr(self, '_model_install_proc', None)
        if process is not None and process.poll() is None:
            messagebox.showinfo("Kurulum sürüyor", "Bir model kurulumu zaten çalışıyor; ikinci kez başlatılmayacak.")
            return
        if os.name != "nt":
            messagebox.showinfo("Windows gerekli", "Bu kurulum Windows içindir.")
            return
        script = self._model_setup_script()
        if not script.is_file():
            messagebox.showerror("Kurulum dosyası eksik", "Model kurulum betiği bulunamadı")
            return
        if local_source is None:
            description = ("Resmî EN→TR model ağırlıkları ilk defa indirilecek. "
                           "Ücretsizdir ancak internet ve yeterli disk alanı gerekir.")
        else:
            description = ("Seçilen klasördeki EN→TR model dosyaları doğrulanacak. "
                           "Eksik Python bağımlılıkları ilk kurulumda indirilebilir. "
                           "Kaynağın lisans ve doğruluğundan sen sorumlusun.")
        if not messagebox.askyesno("Yerel çeviri modelini kur", description + "\n\nBaşlatılsın mı?"):
            return
        args = ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(script)]
        if local_source is not None:
            args += ["-LocalSource", str(Path(local_source).resolve())]
        try:
            child = subprocess.Popen(args, cwd=str(script.parent),
                                     creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0))
        except OSError as exc:
            messagebox.showerror("Kurulum başlatılamadı", str(exc))
            return
        self._model_install_proc = child
        self._model_install_generation += 1
        generation = self._model_install_generation
        self.status_var.set("Model kurulumu sürüyor…")
        self._log("Model kurulum penceresi açıldı; başarı ancak gerçek model smoke testi geçerse kabul edilecek")

        def watch():
            try:
                exit_code = child.wait()
            except OSError:
                exit_code = -1
            self.ui_actions.put(lambda: self._model_setup_finished(generation, exit_code))
        Thread(target=watch, daemon=True, name="crps-model-install-watcher").start()

    def install_model(self):
        self._start_model_setup()

    def install_local_model(self):
        folder = filedialog.askdirectory(title="Lisanslı İngilizce–Türkçe MarianMT model klasörünü seç")
        if folder:
            self._start_model_setup(folder)

    def test_real_translation(self):
        try:
            settings = self._settings()
        except (ValueError, TypeError) as exc:
            messagebox.showerror("Ayar hatası", str(exc))
            return
        self._log("Gerçek yerel EN→TR çıkarımı deneniyor; sahte model kullanılmayacak")
        def work():
            check = prove_offline_translation(settings)
            if check.status == "inference_confirmed":
                self.ui_q.put(f"[ÇALIŞTI] {check.elapsed_ms}ms · EN: {check.source} · TR: {check.result}")
                self.ui_q.put("Bu yalnız bir gerçek cümle denemesidir; dil kalitesi ve yük testi değildir")
            else:
                self.ui_q.put(f"[ENGEL] Çeviri testi: {check.detail}")
        Thread(target=work, daemon=True, name="crps-real-translation-proof").start()

    def run_model_benchmark(self):
        """Only real local neural inference; independent of the TV/PS5 session."""
        try:
            settings = self._settings()
        except (ValueError, TypeError) as exc:
            messagebox.showerror("Ayar hatası", str(exc))
            return
        self._log("15 özgün İngilizce cümlede gerçek yerel çıkarım ölçümü başlatıldı")
        def work():
            try:
                report = benchmark_selected(settings)
            except Exception as exc:
                self.ui_q.put("[ENGEL] Gerçek model hız testi yapılamadı: " + str(exc)[:200])
                return
            self.ui_q.put(
                f"[MODEL] {report.status} · {report.success_count}/{report.sample_count} "
                f"· p50 {report.p50_ms:.0f} ms · p95 {report.p95_ms:.0f} ms")
            for sample in report.samples:
                if sample.status != "ok":
                    self.ui_q.put(f"[MODEL] {sample.status}: {sample.english[:75]}")
            self.ui_q.put("Bu yalnız yerel model süresidir; PS5+OCR+TV gecikmesi veya dil kalitesi puanı değildir.")
        Thread(target=work, daemon=True, name="crps-model-benchmark").start()

    def run_acceptance_checks(self):
        """Run real local readiness gates without modifying accounts or PS5 state."""
        try:
            settings = self._settings()
        except (ValueError, TypeError) as exc:
            messagebox.showerror("Ayar hatası", str(exc))
            return
        self._log("Gerçek kabul kontrolleri başlıyor: OCR, görünür pencere, nöral EN→TR")
        def work():
            report = run_acceptance(settings)
            for gate in report.gates:
                label = {"confirmed":"DOĞRULANDI", "blocked":"ENGEL",
                         "not_checked":"TEST EDİLMEDİ"}.get(gate.status,gate.status)
                self.ui_q.put(f"[{label}] {gate.name}: {gate.detail[:200]}")
            self.ui_q.put("Fiziksel PS5/ONVO ve APK kabulü yok; bu rapor ürünün bittiği anlamına gelmez.")
        Thread(target=work,daemon=True,name="crps-local-acceptance").start()

    def run_diagnostics(self):
        """Show actual local dependencies; never report untested PS5 as ready."""
        try:
            settings = self._settings()
        except (ValueError, TypeError) as exc:
            messagebox.showerror("Ayar hatası", str(exc))
            return
        self._log("Yerel sistem ve model kontrolü başladı")
        def work():
            checks = evaluate(settings)
            for check in checks:
                self.ui_q.put(f"[{check.status.upper()}] {check.item}: {check.detail}")
                if check.status == 'blocked' and check.action:
                    self.ui_q.put('  Gerekli: ' + check.action)
            self.ui_q.put("Tanılama bitti; model dosyası kontrolü nöral çeviri kanıtı değildir.")
        Thread(target=work, daemon=True, name="crps-local-diagnostics").start()

    @staticmethod
    def _load_backend(settings, memory, on_status):
        """Heavy model creation; run outside the Tk event thread."""
        if settings.backend == "ctranslate2":
            model = CTranslate2Translator(settings.model_dir,
                                          device=settings.translation_device)
            # This function is called by the background model loader, not Tk.
            # Warm the actual CT2 CPU kernels BEFORE accepting game captions.
            model.warm_up()
            return model
        if settings.backend == "ollama":
            return LocalOllamaTranslator(settings.ollama_model)
        if settings.backend == "hybrid":
            fast = CTranslate2Translator(settings.model_dir,
                                         device=settings.translation_device)
            fast.warm_up()
            quality = LocalOllamaTranslator(settings.ollama_model)
            return QuietHybridTranslator(fast, quality, memory, quiet_s=2.0,
                                         on_status=on_status)
        if settings.backend == "memory":
            return None
        raise ValueError("Bilinmeyen çeviri motoru")

    def start(self):
        if self.engine or self._starting:
            return
        process = getattr(self, '_model_install_proc', None)
        if process is not None and process.poll() is None:
            messagebox.showinfo("Model kurulumu sürüyor",
                                "Model kurulurken yeni motor başlatılamaz; kurulumun sonucunu bekle.")
            return
        try:
            settings = self._settings()
            save_settings(settings)
        except Exception as exc:
            messagebox.showerror("Ayar hatası", str(exc))
            return
        self._start_generation += 1
        generation = self._start_generation
        self._starting = True
        self.status_var.set("Yerel çeviri motoru hazırlanıyor…")
        self._log("Çeviri motoru arayüzü dondurmadan arka planda açılıyor")

        def load():
            try:
                fallback = self._load_backend(settings, self.memory, self.ui_q.put)
            except Exception as exc:
                self.ui_actions.put(lambda error=str(exc): self._start_failed(generation, error))
                return
            if generation != self._start_generation:
                closer = getattr(fallback, "close", None)
                if callable(closer): closer()
                return
            self.ui_actions.put(lambda: self._start_ready(generation, settings, fallback))
        Thread(target=load, daemon=True, name="crps-model-warmup").start()

    def _start_failed(self, generation, error):
        if generation != self._start_generation:
            return
        self._starting = False
        self.status_var.set("Model açılamadı")
        self._log("Çeviri motoru başlatılamadı: " + error[:180])
        messagebox.showerror("Model başlatma hatası", error[:500])

    def _start_ready(self, generation, settings, fallback):
        if generation != self._start_generation:
            closer = getattr(fallback, "close", None)
            if callable(closer): closer()
            return
        try:
            self.settings = settings
            server = LanServer(self.bus, port=settings.port, gate=self.gate,
                               history_provider=lambda limit: self.memory.recent(limit))
            server.start()
            self.server = server
            if server.discovery is not None:
                if server.discovery.active:
                    self._log('TV otomatik keşfi hazır: aynı özel ağdaki TV, Windows IP adresini bulabilir (UDP 8788).')
                else:
                    self._log('TV otomatik keşfi kullanılamıyor; IP/port elle girilebilir. '
                              + (server.discovery.error or 'UDP 8788 veya güvenlik duvarını kontrol et.'))
            self.history = BufferedHistory(self.memory, status=self.ui_q.put)
            self.engine = CaptionEngine(PrioritizedTranslator(self.memory, fallback, on_status=self.ui_q.put),
                                        self.memory, self.bus.send, game=settings.game,
                                        on_status=self.ui_q.put,
                                        worker_count=settings.translation_workers,
                                        history=self.history)
            self.bus.reset_session(self.engine.session)
            self.address_var.set(f"{self._lan_ip()}:{settings.port}")
            self.status_var.set("Windows–TV servisi çalışıyor")
            if settings.backend == 'memory':
                self.status_var.set("Bellek/test modu: nöral çeviri yok")
                self._log("UYARI: Bellek modunda yeni İngilizce cümleler çevrilmez. Gerçek MarianMT veya yerel Ollama motoru seç.")
            else:
                self._log("Model hazır, Windows–TV servisi başladı: " + settings.backend)
        except Exception as exc:
            self._log("Servis başlatılamadı: " + str(exc))
            messagebox.showerror("Başlatma hatası", str(exc))
            if self.engine:
                self.engine.close()
                self.engine = None
            else:
                closer = getattr(fallback, "close", None)
                if callable(closer): closer()
            if self.server:
                self.server.stop()
                self.server = None
            if self.history:
                self.history.close()
                self.history = None
            self.status_var.set("Başlatılamadı")
        finally:
            self._starting = False

    def stop(self):
        # Invalidate a warm-up generation so a slow MarianMT initialization
        # cannot unexpectedly restart after the user pressed Stop.
        self._start_generation += 1
        self._starting = False
        if self.monitor: self.monitor.stop(); self.monitor = None
        if self.engine: self.engine.close(); self.engine = None
        # The history writer is a bounded daemon thread; explicitly drain and
        # retire it before releasing the UI/server. Otherwise Stop/Start leaves
        # threads behind and loses the last recorded dialogue on exit.
        if self.history: self.history.close(); self.history = None
        if self.server: self.server.stop(); self.server = None
        self.status_var.set("Durduruldu")
        self.pin_var.set("——")
        self._log("İşlem hattı durduruldu")

    def discover_ps5(self):
        def work():
            try:
                matches = find_ps5(timeout_s=2.0)
                if matches:
                    for item in matches:
                        self.ui_q.put(f"PS5 bulundu: {item.name} · {item.address} · {item.status}")
                else:
                    self.ui_q.put("PS5 keşif yanıtı alınamadı. Bu test video bağlantısı değildir.")
            except (OSError, ValueError) as exc:
                self.ui_q.put("PS5 ağ keşfi başarısız: " + str(exc))
        Thread(target=work, name="crps-ps5-discovery", daemon=True).start()

    def send_tv_test(self):
        """Do not create a false translation or persist test strings to SQLite."""
        if not self.engine or not self.server:
            messagebox.showinfo("Servis kapalı", "Önce Windows–TV motorunu başlat")
            return
        current_session = self.bus.session
        current_generation = self._start_generation
        try:
            seq = self.engine.send_local_test(
                "CrPlaystationSubs • TV bağlantı testi — Türkçe: ğ ü ş ı ö ç",
                hold_ms=4500)
        except Exception as exc:
            self._log("TV bağlantı testi gönderilemedi: " + str(exc)[:160])
            return
        self._log(f"Yerel test altyazısı gönderildi (kaynak sıra {seq}). "
                  "Bu nöral çeviri veya HDMI görüntü testi değildir.")
        def check_ack():
            if (not self.server or not self.engine or
                    current_generation != self._start_generation):
                return
            if self.bus.source_acknowledged(current_session, seq):
                self._log("TV istemcisinden altyazı alım onayı geldi; "
                          "HDMI üzerinde görüntü testi ayrıca yapılmalı")
            else:
                self._log("TV alım onayı alınamadı; eşleştirme ve yerel ağ bağlantısını kontrol et")
        self.root.after(5800, check_ack)

    def new_pairing_code(self):
        if not self.server:
            messagebox.showinfo("Servis kapalı", "Önce motoru başlat")
            return
        self.pin_var.set(self.server.gate.open())
        self._log("120 saniyelik eşleştirme kodu oluşturuldu")

    def revoke_pairing(self):
        self.gate.reset()
        self.pin_var.set("——")
        self._log("TV eşleştirmeleri iptal edildi; yeni PIN ile eşleştirin")

    def save_game_profile(self):
        try:
            path = self.profiles.save(self._settings())
            self._log(f"Oyun profili kaydedildi: {self.game_var.get().strip()}")
        except (ValueError, TypeError, OSError) as exc:
            messagebox.showerror("Profil kaydedilemedi", str(exc))

    def load_game_profile(self):
        if self.engine or self._starting:
            messagebox.showinfo("Önce durdur", "Oyun profilini değiştirmek için çalışan motoru durdur.")
            return
        names = self.profiles.names()
        if not names:
            messagebox.showinfo("Oyun profili", "Henüz kaydedilmiş oyun profili yok")
            return
        pop = tk.Toplevel(self.root)
        pop.title("Oyun profili seç")
        pop.configure(bg=BG)
        pop.geometry("510x320")
        self._label(pop, "Kaydedilmiş OCR ve çevrimdışı çeviri ayarları", size=12).pack(pady=10)
        box = tk.Listbox(pop, bg=PANEL2, fg=FG, selectbackground=BLUE,
                         selectforeground=BG, relief="flat", font=self._font(11))
        box.pack(fill="both", expand=True, padx=12)
        for name in names: box.insert('end', name)
        def use():
            chosen = box.curselection()
            if not chosen: return
            try:
                cfg = self.profiles.load(names[chosen[0]])
                if cfg is None: raise ValueError('Profil bulunamadı')
                self.game_var.set(cfg.game)
                self.backend_var.set(cfg.backend)
                self.model_var.set(cfg.model_dir)
                self.settings.model_path_policy = cfg.model_path_policy
                self.device_var.set(cfg.translation_device)
                self.ollama_var.set(cfg.ollama_model)
                self.workers_var.set(str(cfg.translation_workers))
                self.fps_var.set(str(int(cfg.capture_fps)))
                self.window_title_var.set(cfg.capture_window_title)
                self._window_reference = (cfg.window_reference_width,
                                          cfg.window_reference_height)
                self._calibrated_title = cfg.capture_window_title
                self.video_device_var.set(cfg.video_device_name)
                for field, value in zip(self.region_vars,
                        (cfg.region_left, cfg.region_top, cfg.region_width, cfg.region_height)):
                    field.set(str(value))
                pop.destroy()
                self._log(f"Oyun profili uygulandı: {cfg.game}")
            except (OSError, ValueError, TypeError) as exc:
                messagebox.showerror("Profil açılamadı", str(exc))
        self._button(pop, "Seçilen profili uygula", use, True).pack(pady=8)
        box.bind('<Double-Button-1>', lambda _: use())
        pop.transient(self.root)
        pop.grab_set()

    def save_translation(self):
        try:
            self.memory.add(self.source_var.get(), self.turkish_var.get(), self.game_var.get() or "default")
            self._log("Kişisel çeviri belleğine kaydedildi")
        except ValueError as exc: messagebox.showerror("Hata", str(exc))

    def import_game_pack(self):
        """Import licensed, bilingual source data without blocking Tk's UI."""
        file_name = filedialog.askopenfilename(
            title="Kullanım hakkınız olan EN-TR oyun paketi",
            filetypes=[("English-Turkish files", "*.csv *.tsv *.json"), ("All files", "*.*")])
        if not file_name:
            return
        game = self.game_var.get().strip() or "default"
        if not messagebox.askyesno("Kaynak ve kullanım hakkı",
                "Bu metinleri işlemeye yetkili olduğunu ve oyunun telif koşullarına "
                "uyacağını onaylıyor musun?\n\n"
                "İçe aktarılan paket başka kişilere otomatik dağıtılmaz."):
            return
        def work():
            try:
                # Reading and parsing finish before the DB transaction begins;
                # malformed rows never leave half an imported package.
                rows = [(item.english, item.turkish) for item in read_entries(file_name)]
                if any(not turkish for _, turkish in rows):
                    raise ValueError("Bu ekranda yalnız EN-TR çiftleri aktarılır; "
                                     "salt İngilizce altyazı dosyaları için pack_tool.py kullan.")
                count = self.memory.import_pack(rows, game, Path(file_name).name)
                self.ui_q.put(f"{game}: {count} EN-TR oyun paketi satırı eklendi")
                self.ui_actions.put(lambda: messagebox.showinfo(
                    "Oyun paketi", f"{count} çeviri eklendi; elle yaptığın düzeltmeler korundu."))
            except (OSError, ValueError) as exc:
                reason = str(exc)
                self.ui_actions.put(lambda: messagebox.showerror("Paket okunamadı", reason))
        Thread(target=work, name="crps-pack-import", daemon=True).start()

    def send_manual(self):
        if not self.engine:
            messagebox.showinfo("Servis kapalı", "Önce motoru başlat")
            return
        seq = self.engine.on_text(self.source_var.get())
        self._log(f"Kaynak konuşma: {seq or 'atlanmış'} · {self.source_var.get()}")

    def choose_window(self):
        """Choose an already-open game window; no third-party client bundled."""
        try:
            names = list_visible_windows()
            if not names:
                raise RuntimeError("Açık ve görünür pencere bulunamadı")
            pop = tk.Toplevel(self.root)
            pop.title("OCR için görünür pencere seç")
            pop.geometry("640x380")
            pop.configure(bg=BG)
            self._label(pop, "Görüntüsü okunacak açık pencereyi seç", size=12, bold=True).pack(padx=15, pady=10)
            frame = tk.Frame(pop, bg=BG)
            frame.pack(fill="both", expand=True, padx=15)
            scrollbar = tk.Scrollbar(frame)
            scrollbar.pack(side="right", fill="y")
            entries = tk.Listbox(frame, selectmode="single", yscrollcommand=scrollbar.set,
                                 bg=PANEL2, fg=FG, selectbackground=BLUE,
                                 selectforeground=BG, relief="flat", font=self._font(11))
            entries.pack(side="left", fill="both", expand=True)
            scrollbar.config(command=entries.yview)
            for title in names:
                entries.insert("end", title)
            def select():
                selection = entries.curselection()
                if selection:
                    if self.window_title_var.get() != names[selection[0]]:
                        self._window_reference = (0, 0)
                    self.window_title_var.set(names[selection[0]])
                    self.video_device_var.set("")
                    pop.destroy()
            entries.bind("<Double-Button-1>", lambda _: select())
            self._button(pop, "Seçilen pencereyi kullan", select, True).pack(padx=15, pady=10)
            pop.transient(self.root)
            pop.grab_set()
        except Exception as exc:
            messagebox.showerror("Pencere seçimi başarısız", str(exc))

    def detect_remote_play_window(self):
        """Pick an already opened visible viewer, without installing one."""
        try:
            names = list_visible_windows()
            match = sole_strong_match(names)
            if match is None:
                found = candidates(names)
                if found:
                    self._log("Birden fazla Remote Play penceresi var; lütfen listeden seç")
                    self.choose_window()
                else:
                    messagebox.showinfo("Görüntü bulunamadı",
                        "Açık ve görünür bir Windows Remote Play penceresi bulunamadı. "
                        "Görüntü akışını önce başlat, sonra tekrar dene.")
                return
            if self.window_title_var.get() != match:
                self._window_reference = (0, 0)
            self.window_title_var.set(match)
            self.video_device_var.set("")
            self._log("Görüntü penceresi seçildi: " + match)
            self._log("Bölgeyi görerek seç ile oyun altyazısının bulunduğu alanı belirleyebilirsin")
        except Exception as exc:
            messagebox.showerror("Pencere aranamadı", str(exc))

    def list_video_devices(self):
        def work():
            try:
                devices = list_directshow_video_devices()
                if devices:
                    self.ui_q.put("Windows DirectShow video aygıtları: " + ", ".join(devices))
                else:
                    self.ui_q.put("Görünür DirectShow video aygıtı bulunamadı")
            except Exception as exc:
                self.ui_q.put("Video aygıt listesi alınamadı: " + str(exc)[:160])
        Thread(target=work, name="crps-video-devices", daemon=True).start()

    def calibrate_region(self):
        """Capture once, then let the user calibrate without saving gameplay pixels."""
        if self.video_device_var.get().strip():
            messagebox.showinfo("Aygıt bölgesi", "Video aygıtında OCR bölgesini ekran ölçülerine göre gir; "
                                "bu önizleme masaüstü/pencere kaynağı içindir.")
            return
        title = self.window_title_var.get().strip()
        # Hide the app first so its own UI cannot pollute desktop OCR detection.
        self.root.iconify()
        self.root.after(350, lambda: self._finish_calibration(title))

    def _finish_calibration(self, title):
        try:
            image = screenshot_for_calibration(title)
        except Exception as exc:
            self.root.deiconify()
            messagebox.showerror("Ekran yakalanamadı", str(exc))
            return
        self.root.deiconify()
        def apply(region):
            # The screenshot uses the window's client coordinates; preserve
            # that original size for accurate ROI scaling after window resize.
            self._window_reference = image.size if title else (0, 0)
            self._calibrated_title = title
            for field, value in zip(self.region_vars,
                    (region.left, region.top, region.width, region.height)):
                field.set(str(value))
            self._log(f"OCR bölgesi seçildi: {region}")
        CalibrationDialog(self.root, image, apply, self.ui_q.put)

    def probe_game_frame(self):
        """Check a visible game frame without letting our OWN UI obscure it.

        Unlike an HWND video decoder, ImageGrab reads the composited desktop.
        The old probe ran while the CrPlaystationSubs window was in front;
        it could inspect our own Tk pixels and report a misleading success.
        Hide Tk before capture and restore it on the UI thread in all cases.
        """
        title = self.window_title_var.get().strip()
        if not title:
            messagebox.showinfo("Görüntü kontrolü", "Önce görünür Remote Play/oyun penceresini seç.")
            return
        self.root.iconify()
        self.root.after(350, lambda: self._probe_game_frame_hidden(title))

    def _probe_game_frame_hidden(self, title: str):
        def work():
            try:
                from .calibration import screenshot_for_calibration
                from .frame_readiness import inspect_frame
                result = inspect_frame(screenshot_for_calibration(title))
                self.ui_q.put(f"[{result.status}] Görüntü kontrolü: " + result.detail)
                self.ui_q.put(f"Piksel: parlaklık {result.mean_luma}, sapma "
                              f"{result.luma_stddev}, aralık {result.luma_range}")
            except Exception as exc:
                self.ui_q.put("[ENGEL] Görüntü kontrolü başarısız: " + str(exc)[:160])
            finally:
                # Tk calls belong to main thread, including error recovery.
                self.ui_actions.put(lambda: self.root.deiconify()
                                    if self.root.winfo_exists() else None)
        try:
            Thread(target=work, name="crps-frame-readiness", daemon=True).start()
        except Exception:
            self.root.deiconify()
            raise

    def enable_ocr(self):
        if not self.engine:
            messagebox.showinfo("Servis kapalı", "Önce motoru başlat")
            return
        if self.monitor: self.monitor.stop(); self.monitor = None
        try:
            region = CaptureRegion(*[int(v.get()) for v in self.region_vars])
            title = self.window_title_var.get().strip()
            device = self.video_device_var.get().strip()
            # Calibration may occur AFTER the translation server starts.
            # self.settings is the last saved runtime config, not necessarily
            # the current on-screen ROI. Use the reference of the currently
            # selected/cropped window, otherwise an old resolution will scale
            # today's subtitles into an unrelated location.
            baseline = (self._window_reference if title and title == self._calibrated_title
                        else (0, 0))
            source = (FFmpegDirectShowSource(device, fps=self.settings.capture_fps)
                      if device else (WindowScreenSource(title, baseline if all(baseline) else None)
                                      if title else None))
            self.monitor = OcrMonitor(region, lambda text, stamp: self._on_ocr(text, stamp),
                                      self.engine.on_blank, self.ui_q.put,
                                      source=source, fps=self.settings.capture_fps)
            self.monitor.start()
            self._log("OCR izleme başladı, bölge=" + str(region))
        except Exception as exc:
            messagebox.showerror("OCR başlatılamadı", str(exc))

    def replay_video(self):
        if not self.engine:
            messagebox.showinfo("Servis kapalı", "Önce motoru başlat")
            return
        file_name = filedialog.askopenfilename(
            title="Sana ait gameplay video dosyası",
            filetypes=[("Game video", "*.mp4 *.mkv *.mov *.avi"), ("All files", "*.*")])
        if not file_name:
            return
        try:
            region = CaptureRegion(*[int(v.get()) for v in self.region_vars])
            if self.monitor: self.monitor.stop()
            self.monitor = VideoReplayMonitor(
                file_name, region, self._on_ocr, self.engine.on_blank,
                self.ui_q.put, fps=self.settings.capture_fps)
            self.monitor.start()
            self._log("Gerçek FFmpeg/Tesseract video testi başladı: " + Path(file_name).name)
        except Exception as exc:
            messagebox.showerror("Video testi başlatılamadı", str(exc))

    def _on_event(self, event):
        if event.kind == "show":
            self.ui_q.put(f"Türkçe [konuşma #{event.source_seq}]: {event.text}")

    def _on_ocr(self, english: str, captured: float):
        if self.engine:
            seq = self.engine.on_text(english, captured)
            self.ui_q.put(f"OCR {seq}: {english}")

    def close(self):
        self.stop()
        self.root.destroy()

    def run(self): self.root.mainloop()
