import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import threading

from core.font_loader import FontLoader
from core.chart_handler import ChartHandler
from core.chart_processor import ChartProcessor
from core.audio_player import AudioPlayer
from core.vocal_splitter import VocalSplitter
from themes.theme_manager import ThemeManager
from ui.chart_canvas import ChartCanvas

class MainWindow:
    def __init__(self, root):
        self.root = root
        FontLoader.register_custom_font("VCR OSD.ttf")

        self.root.title("PRISM CREW STUDIO // FNF V-Slice Chart & Audio Engine v0.8.6")
        icon_path = FontLoader._resource_path("icon.ico")
        if os.path.exists(icon_path):
            self.root.iconbitmap(icon_path)

        self.root.geometry("1180x790")
        self.root.minsize(1060, 710)

        self.handler = ChartHandler()
        self.audio = AudioPlayer()
        self.theme_manager = ThemeManager("Prism Crew (Signature)")
        self.style = ttk.Style()
        self.style.theme_use("clam")

        self.cards = []
        self.loading_overlay = None
        self.loading_anim_step = 0
        self.is_loading = False

        self.build_ui()
        self.apply_theme()
        self.root.bind("<space>", lambda e: self.toggle_play())
        self.update_loop()

    def _draw_prism_strip(self, canvas_widget):
        t = self.theme_manager.get_theme()
        colors = t.get("prism_bar", [t["accent"]])
        canvas_widget.delete("all")
        w = max(1920, canvas_widget.winfo_width())
        step = w / len(colors)
        for idx, col in enumerate(colors):
            canvas_widget.create_rectangle(idx * step, 0, (idx + 1) * step + 1, 5, fill=col, outline="")

    def _draw_prism_logo(self):
        t = self.theme_manager.get_theme()
        c = self.logo_canvas
        c.configure(bg=t["header_bg"])
        c.delete("all")
        c.create_polygon(18, 4, 4, 28, 32, 28, fill=t["card_bg"], outline=t["accent"], width=2)
        c.create_line(0, 18, 12, 16, fill="#ffffff", width=2)
        cols = t.get("prism_bar", [t["accent"]])
        for idx, col in enumerate(cols[:4]):
            c.create_line(24, 14 + idx * 2, 38, 10 + idx * 4, fill=col, width=2)

    def _create_card(self, parent, title_text):
        outer = tk.Frame(parent, bd=1, relief=tk.SOLID)
        outer.pack(fill=tk.X, pady=(0, 10))
        hdr = tk.Label(outer, text=f"  {title_text}", anchor="w", font=FontLoader.get_font(9, bold=True), pady=5)
        hdr.pack(fill=tk.X)
        body = tk.Frame(outer, padx=10, pady=8)
        body.pack(fill=tk.BOTH, expand=True)
        self.cards.append((outer, hdr, body))
        return body

    # --- YÜKLEME EKRANI (LOADING OVERLAY) ---
    def show_loading(self, title="YÜKLENİYOR...", subtitle="Lütfen bekleyin..."):
        t = self.theme_manager.get_theme()
        self.is_loading = True
        self.loading_anim_step = 0

        if self.loading_overlay:
            self.loading_overlay.destroy()

        self.loading_overlay = tk.Frame(self.root, bg=t["bg"])
        self.loading_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        box = tk.Frame(self.loading_overlay, bg=t["card_bg"], bd=2, relief=tk.SOLID, padx=44, pady=30)
        box.place(relx=0.5, rely=0.5, anchor="center")

        self.load_prism_bar = tk.Canvas(box, width=320, height=6, bg=t["canvas_bg"], highlightthickness=0)
        self.load_prism_bar.pack(pady=(0, 16))

        self.load_title_lbl = tk.Label(
            box, text=title, bg=t["card_bg"], fg=t["accent"],
            font=FontLoader.get_font(14, bold=True)
        )
        self.load_title_lbl.pack(pady=(0, 8))

        self.load_sub_lbl = tk.Label(
            box, text=subtitle, bg=t["card_bg"], fg=t["fg_muted"],
            font=FontLoader.get_font(9)
        )
        self.load_sub_lbl.pack(pady=(0, 14))

        self.load_spinner_lbl = tk.Label(
            box, text="[ ■ □ □ □ □ ]", bg=t["card_bg"], fg=t["accent_alt"],
            font=FontLoader.get_font(11, bold=True)
        )
        self.load_spinner_lbl.pack()

        self._animate_loading()

    def _animate_loading(self):
        if not self.is_loading or not self.loading_overlay:
            return
        t = self.theme_manager.get_theme()
        cols = t.get("prism_bar", [t["accent"]])
        self.load_prism_bar.delete("all")
        step = 320 / len(cols)
        for i in range(len(cols)):
            c = cols[(i + self.loading_anim_step) % len(cols)]
            self.load_prism_bar.create_rectangle(i * step, 0, (i + 1) * step + 1, 6, fill=c, outline="")

        frames = [
            "[ ■ □ □ □ □ ]",
            "[ □ ■ □ □ □ ]",
            "[ □ □ ■ □ □ ]",
            "[ □ □ □ ■ □ ]",
            "[ □ □ □ □ ■ ]",
            "[ □ □ □ ■ □ ]",
            "[ □ □ ■ □ □ ]",
            "[ □ ■ □ □ □ ]"
        ]
        self.load_spinner_lbl.config(text=frames[self.loading_anim_step % len(frames)])
        self.loading_anim_step += 1
        self.root.after(90, self._animate_loading)

    def hide_loading(self):
        self.is_loading = False
        if self.loading_overlay:
            self.loading_overlay.destroy()
            self.loading_overlay = None

    def build_ui(self):
        self.top_prism = tk.Canvas(self.root, height=4, highlightthickness=0)
        self.top_prism.pack(fill=tk.X)
        self.top_prism.bind("<Configure>", lambda e: self._draw_prism_strip(self.top_prism))

        self.top_frame = tk.Frame(self.root, padx=14, pady=10)
        self.top_frame.pack(fill=tk.X)

        self.logo_canvas = tk.Canvas(self.top_frame, width=40, height=32, highlightthickness=0)
        self.logo_canvas.pack(side=tk.LEFT, padx=(0, 8))

        title_box = tk.Frame(self.top_frame)
        title_box.pack(side=tk.LEFT, padx=(0, 18))
        self.brand_lbl = tk.Label(title_box, text="PRISM CREW", font=FontLoader.get_font(13, bold=True))
        self.brand_lbl.pack(anchor="w")
        self.sub_brand_lbl = tk.Label(title_box, text="V-SLICE CHART & VOCAL STUDIO", font=FontLoader.get_font(8, bold=True))
        self.sub_brand_lbl.pack(anchor="w")

        ttk.Button(self.top_frame, text="Chart Aç (.json / .fnfc)", command=self.load_file).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(self.top_frame, text="Manuel OGG Yükle", command=self.load_manual_audio).pack(side=tk.LEFT, padx=(0, 12))

        self.file_badge = tk.Label(self.top_frame, text="  DOSYA SEÇİLMEDİ  ", font=FontLoader.get_font(9, bold=True), padx=8, pady=4)
        self.file_badge.pack(side=tk.LEFT, padx=4)

        self.diff_var = tk.StringVar()
        self.diff_combo = ttk.Combobox(self.top_frame, textvariable=self.diff_var, state="readonly", width=12)
        self.diff_combo.pack(side=tk.RIGHT)
        self.diff_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_view())
        self.diff_lbl = tk.Label(self.top_frame, text="ZORLUK:", font=FontLoader.get_font(8, bold=True))
        self.diff_lbl.pack(side=tk.RIGHT, padx=(10, 5))

        self.theme_var = tk.StringVar(value=self.theme_manager.current_name)
        self.theme_combo = ttk.Combobox(
            self.top_frame, textvariable=self.theme_var,
            values=self.theme_manager.get_available_themes(), state="readonly", width=25
        )
        self.theme_combo.pack(side=tk.RIGHT, padx=(0, 10))
        self.theme_combo.bind("<<ComboboxSelected>>", self.on_theme_change)
        self.theme_lbl = tk.Label(self.top_frame, text="TEMA:", font=FontLoader.get_font(8, bold=True))
        self.theme_lbl.pack(side=tk.RIGHT, padx=(10, 5))

        # --- MİKSER & OYNATMA ÇUBUĞU ---
        self.audio_bar = tk.Frame(self.root, padx=14, pady=7)
        self.audio_bar.pack(fill=tk.X)

        self.play_btn = ttk.Button(self.audio_bar, text="Oynat (Space)", command=self.toggle_play, width=15)
        self.play_btn.pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(self.audio_bar, text="Durdur", command=self.stop_audio, width=8).pack(side=tk.LEFT, padx=(0, 10))

        self.time_label = tk.Label(self.audio_bar, text="00:00.0 / 00:00.0", font=FontLoader.get_font(11, bold=True), padx=10, pady=3)
        self.time_label.pack(side=tk.LEFT, padx=(0, 12))

        self.mute_btns = {}
        for key, label in [("inst", "INST"), ("voices", "VOICES"), ("bf", "BF"), ("opp", "OPP")]:
            btn = ttk.Button(self.audio_bar, text=label, width=8, command=lambda k=key: self.toggle_channel_mute(k))
            btn.pack(side=tk.LEFT, padx=2)
            self.mute_btns[key] = btn

        self.hs_lbl = tk.Label(self.audio_bar, text="HITSOUND:", font=FontLoader.get_font(8, bold=True))
        self.hs_lbl.pack(side=tk.LEFT, padx=(14, 4))
        self.hitsound_var = tk.StringVar(value="Kapalı")
        hs_combo = ttk.Combobox(
            self.audio_bar, textvariable=self.hitsound_var,
            values=["Kapalı", "Tüm Notalar", "Sadece Player", "Sadece Opponent"],
            state="readonly", width=15
        )
        hs_combo.pack(side=tk.LEFT, padx=(0, 8))
        hs_combo.bind("<<ComboboxSelected>>", self.on_hitsound_change)

        ttk.Button(
            self.audio_bar, text="Vokal Ayır (BF/Opp)",
            command=self.split_vocals_dialog
        ).pack(side=tk.RIGHT)

        # --- ANA GÖVDE ---
        self.main_frame = tk.Frame(self.root, padx=14, pady=10)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.left_panel = tk.Frame(self.main_frame, width=355)
        self.left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 14))
        self.left_panel.pack_propagate(False)

        c1 = self._create_card(self.left_panel, "01 // CHART AYIRMA MODU")
        self.mode_var = tk.StringVar(value="both_separate")
        modes = [
            ("İki Ayrı Dosya (Player + Opponent)", "both_separate"),
            ("Sadece Player Notaları (0-3)", "player_only"),
            ("Sadece Opponent Notaları (4-7)", "opponent_only"),
            ("Play as Opponent (Rakip -> Sağ Şerit)", "play_as_opponent"),
            ("Tarafları Tamamen Değiştir (Swap)", "swap_sides")
        ]
        for text, val in modes:
            ttk.Radiobutton(
                c1, text=text, variable=self.mode_var,
                value=val, command=self.refresh_view
            ).pack(anchor=tk.W, pady=2)

        c2 = self._create_card(self.left_panel, "02 // IZGARA & MOTOR AYARLARI")
        self.keep_events_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(c2, text="Kamera & Event'leri Koru", variable=self.keep_events_var).pack(anchor=tk.W, pady=1)

        self.all_diffs_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(c2, text="Tüm Zorluklara Uygula", variable=self.all_diffs_var).pack(anchor=tk.W, pady=1)

        self.auto_scroll_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(c2, text="Oynatırken Chartı Takip Et", variable=self.auto_scroll_var).pack(anchor=tk.W, pady=1)

        self.bpm_grid_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(c2, text="BPM / Ölçü Izgarasını Göster", variable=self.bpm_grid_var, command=self.on_bpm_toggle).pack(anchor=tk.W, pady=1)

        bpm_row = tk.Frame(c2)
        bpm_row.pack(fill=tk.X, pady=(6, 0))
        self.bpm_lbl = tk.Label(bpm_row, text="BPM:", font=FontLoader.get_font(9, bold=True))
        self.bpm_lbl.pack(side=tk.LEFT)
        self.bpm_var = tk.StringVar(value="120.0")
        ttk.Entry(bpm_row, textvariable=self.bpm_var, width=8).pack(side=tk.LEFT, padx=6)
        ttk.Button(bpm_row, text="Uygula", width=8, command=self.apply_manual_bpm).pack(side=tk.LEFT)

        c3 = self._create_card(self.left_panel, "03 // TELEMETRİ & GÖRÜNÜM")
        self.stats_label = tk.Label(c3, text="Player: 0 | Opponent: 0 | Toplam: 0", font=FontLoader.get_font(8, bold=True), anchor="w")
        self.stats_label.pack(fill=tk.X, pady=(0, 3))

        self.audio_status_label = tk.Label(c3, text="Ses Kanalları: Bekleniyor...", font=FontLoader.get_font(8), anchor="w")
        self.audio_status_label.pack(fill=tk.X, pady=(0, 6))

        self.zoom_lbl = tk.Label(c3, text="Yakınlaştırma (Zoom):", font=FontLoader.get_font(8, bold=True), anchor="w")
        self.zoom_lbl.pack(fill=tk.X)
        zoom_scale = ttk.Scale(c3, from_=0.05, to=0.5, value=0.15, command=self.on_zoom)
        zoom_scale.pack(fill=tk.X, pady=(2, 0))

        self.export_btn = tk.Button(
            self.left_panel, text="CHART DIŞA AKTAR / KAYDET",
            font=FontLoader.get_font(11, bold=True), relief=tk.FLAT, cursor="hand2", pady=11,
            command=self.export_chart
        )
        self.export_btn.pack(side=tk.BOTTOM, fill=tk.X, pady=(4, 0))

        # Sağ Panel (Ortalanmış Chart Sahnesi)
        self.right_panel = tk.Frame(self.main_frame, bd=1, relief=tk.SOLID)
        self.right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.stage_header = tk.Frame(self.right_panel, pady=5, padx=12)
        self.stage_header.pack(fill=tk.X)
        self.hint_lbl = tk.Label(self.stage_header, text="Sarmak için herhangi bir saniyeye tıkla  |  Space: Oynat / Duraklat", font=FontLoader.get_font(8))
        self.hint_lbl.pack(anchor="center")

        self.chart_canvas = ChartCanvas(self.right_panel, self.theme_manager, on_seek_callback=self.seek_to_ms)
        self.chart_canvas.pack(fill=tk.BOTH, expand=True)

        self.status_bar = tk.Frame(self.root, padx=14, pady=4)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_txt = tk.Label(self.status_bar, text="PRISM CREW ENGINE HAZIR // V-Slice 0.8.6 Uyumlu", font=FontLoader.get_font(8))
        self.status_txt.pack(side=tk.LEFT)
        self.theme_badge = tk.Label(self.status_bar, text="", font=FontLoader.get_font(8, bold=True))
        self.theme_badge.pack(side=tk.RIGHT)

    def apply_theme(self):
        t = self.theme_manager.get_theme()
        ctrl_bg = t["ctrl_bg"]
        ctrl_active = t["ctrl_active"]
        ui_font = FontLoader.get_font(9)
        btn_font = FontLoader.get_font(9, bold=True)

        self.root.configure(bg=t["bg"])
        self._draw_prism_strip(self.top_prism)
        self._draw_prism_logo()

        self.top_frame.configure(bg=t["header_bg"])
        self.brand_lbl.master.configure(bg=t["header_bg"])
        self.brand_lbl.configure(bg=t["header_bg"], fg=t["accent"])
        self.sub_brand_lbl.configure(bg=t["header_bg"], fg=t["fg_muted"])
        self.file_badge.configure(bg=t["card_bg"], fg=t["accent"])
        self.diff_lbl.configure(bg=t["header_bg"], fg=t["fg_muted"])
        self.theme_lbl.configure(bg=t["header_bg"], fg=t["fg_muted"])

        self.audio_bar.configure(bg=t["card_bg"])
        self.time_label.configure(bg=t["canvas_bg"], fg=t["accent"])
        self.hs_lbl.configure(bg=t["card_bg"], fg=t["fg_muted"])

        self.main_frame.configure(bg=t["bg"])
        self.left_panel.configure(bg=t["bg"])

        for outer, hdr, body in self.cards:
            outer.configure(bg=t["card_border"])
            hdr.configure(bg=t["header_bg"], fg=t["accent"])
            body.configure(bg=t["card_bg"])
            for child in body.winfo_children():
                if isinstance(child, tk.Frame):
                    child.configure(bg=t["card_bg"])

        self.bpm_lbl.configure(bg=t["card_bg"], fg=t["fg"])
        self.stats_label.configure(bg=t["card_bg"], fg=t["success"])
        self.audio_status_label.configure(bg=t["card_bg"], fg=t["fg_muted"])
        self.zoom_lbl.configure(bg=t["card_bg"], fg=t["fg_muted"])

        self.right_panel.configure(bg=t["card_border"])
        self.stage_header.configure(bg=t["header_bg"])
        self.hint_lbl.configure(bg=t["header_bg"], fg=t["fg_muted"])

        self.status_bar.configure(bg=t["header_bg"])
        self.status_txt.configure(bg=t["header_bg"], fg=t["fg_muted"])
        self.theme_badge.configure(bg=t["header_bg"], fg=t["accent"], text=f"AKTİF TEMA: {self.theme_manager.current_name.upper()}")

        self.style.configure("TFrame", background=t["card_bg"])
        self.style.configure("TCheckbutton", background=t["card_bg"], foreground=t["fg"], font=ui_font)
        self.style.map("TCheckbutton", background=[("active", t["card_bg"])], foreground=[("active", t["accent"])])

        self.style.configure("TRadiobutton", background=t["card_bg"], foreground=t["fg"], font=ui_font)
        self.style.map("TRadiobutton", background=[("active", t["card_bg"])], foreground=[("active", t["accent"])])

        self.style.configure(
            "TButton", font=btn_font, padding=5,
            background=ctrl_bg, foreground=t["fg"], bordercolor=t["card_border"]
        )
        self.style.map(
            "TButton",
            background=[("active", ctrl_active), ("pressed", t["accent"])],
            foreground=[("pressed", t["btn_fg"])]
        )

        self.style.configure(
            "TCombobox", font=ui_font,
            fieldbackground=ctrl_bg, background=ctrl_bg,
            foreground=t["fg"], arrowcolor=t["accent"], bordercolor=t["card_border"]
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", ctrl_bg)],
            foreground=[("readonly", t["fg"])],
            selectbackground=[("readonly", ctrl_active)],
            selectforeground=[("readonly", t["fg"])]
        )

        self.style.configure(
            "TEntry", font=ui_font,
            fieldbackground=ctrl_bg, foreground=t["fg"],
            insertcolor=t["accent"], bordercolor=t["card_border"]
        )
        self.style.configure("Horizontal.TScale", background=t["card_bg"], troughcolor=ctrl_bg)

        self.export_btn.configure(
            bg=t["btn_bg"], fg=t["btn_fg"],
            activebackground=t.get("btn_hover", t["accent"]), activeforeground=t["btn_fg"]
        )
        self.refresh_view()

    def on_theme_change(self, event=None):
        self.theme_manager.set_theme(self.theme_var.get())
        self.apply_theme()

    def on_zoom(self, val):
        self.chart_canvas.set_zoom(val)
        self.refresh_view()

    def on_bpm_toggle(self):
        self.chart_canvas.show_bpm_grid = self.bpm_grid_var.get()
        self.refresh_view()

    def apply_manual_bpm(self):
        try:
            bpm_val = float(self.bpm_var.get())
            if bpm_val <= 0:
                raise ValueError()
            self.chart_canvas.set_time_changes([{"t": 0.0, "bpm": bpm_val, "n": 4, "d": 4}])
            self.refresh_view()
        except ValueError:
            messagebox.showwarning("Geçersiz BPM", "Lütfen 0'dan büyük geçerli bir BPM sayısı gir (örn: 140).")

    def on_hitsound_change(self, event=None):
        mapping = {
            "Kapalı": "off",
            "Tüm Notalar": "all",
            "Sadece Player": "player",
            "Sadece Opponent": "opponent"
        }
        self.audio.hitsound_mode = mapping.get(self.hitsound_var.get(), "off")

    def load_file(self):
        path = filedialog.askopenfilename(
            title="FNF V-Slice Chart Seç",
            filetypes=[("FNF Chart Dosyaları", "*.json *.fnfc"), ("JSON", "*.json"), ("FNFC", "*.fnfc")]
        )
        if not path:
            return

        self.audio.stop()
        self.show_loading("CHART & SESLER YÜKLENİYOR...", os.path.basename(path))

        def worker():
            try:
                self.handler.load(path)
                diffs = self.handler.get_difficulties()
                if not diffs:
                    raise ValueError("Chart içinde zorluk seviyesi bulunamadı!")
                self.audio.load_tracks(self.handler.audio_tracks)
                self.root.after(0, lambda: self._on_file_loaded(path, diffs))
            except Exception as e:
                err_msg = str(e)
                self.root.after(0, lambda: self._on_load_error(err_msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_file_loaded(self, path, diffs):
        self.diff_combo["values"] = diffs
        self.diff_var.set("hard" if "hard" in diffs else diffs[0])
        self.file_badge.config(text=f"  {os.path.basename(path)}  ")
        self.status_txt.config(text=f"YÜKLENDİ: {path}")

        time_changes = ChartProcessor.extract_time_changes(self.handler.metadata_data, default_bpm=120.0)
        self.bpm_var.set(str(time_changes[0]["bpm"]))
        self.chart_canvas.set_time_changes(time_changes)

        self._update_audio_status_ui()
        self.refresh_view()
        self.hide_loading()

    def _on_load_error(self, err_msg):
        self.hide_loading()
        messagebox.showerror("Hata", err_msg)

    def load_manual_audio(self):
        files = filedialog.askopenfilenames(
            title="Inst.ogg ve/veya Voices.ogg Dosyalarını Seç",
            filetypes=[("OGG Ses Dosyaları", "*.ogg")]
        )
        if not files:
            return

        self.show_loading("SES KANALLARI YÜKLENİYOR...", f"{len(files)} dosya işleniyor")

        def worker():
            try:
                for f in files:
                    self.handler._assign_audio_by_name(os.path.basename(f).lower(), f)
                self.audio.load_tracks(self.handler.audio_tracks)
                self.root.after(0, self._on_manual_audio_done)
            except Exception as e:
                err_msg = str(e)
                self.root.after(0, lambda: self._on_load_error(err_msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_manual_audio_done(self):
        self._update_audio_status_ui()
        self.hide_loading()

    def _update_audio_status_ui(self):
        loaded = [k.upper() for k, v in self.handler.audio_tracks.items() if v]
        txt = f"Ses Kanalları: {', '.join(loaded)}" if loaded else "Ses Kanalları: Bulunamadı"
        self.audio_status_label.config(text=txt)

    def toggle_play(self):
        if not self.audio.tracks or self.is_loading:
            return
        if self.audio.is_playing:
            self.audio.pause()
            self.play_btn.config(text="Oynat (Space)")
        else:
            pos = self.audio.get_position_ms()
            if pos > 0:
                self.seek_to_ms(pos)
            else:
                self.audio.play(0)
                self.play_btn.config(text="Duraklat (Space)")

    def stop_audio(self):
        self.audio.stop()
        self.play_btn.config(text="Oynat (Space)")
        self.chart_canvas.update_playhead(0, auto_scroll=False)

    def seek_to_ms(self, target_ms):
        if not self.audio.tracks or self.is_loading:
            return
        self.show_loading("KONUMA SARILIYOR...", f"Hedef: {self._fmt_ms(target_ms)}")

        def worker():
            try:
                bufs = VocalSplitter.build_seek_buffers(self.handler.audio_tracks, target_ms)
                self.root.after(0, lambda: self._on_seek_ready(target_ms, bufs))
            except Exception as e:
                err_msg = str(e)
                self.root.after(0, lambda: self._on_load_error(err_msg))

        threading.Thread(target=worker, daemon=True).start()

    def _on_seek_ready(self, target_ms, bufs):
        self.audio.seek_and_play(target_ms, bufs)
        self.play_btn.config(text="Duraklat (Space)")
        self.hide_loading()

    def toggle_channel_mute(self, key):
        is_muted = self.audio.toggle_mute(key)
        names = {"inst": "INST", "voices": "VOICES", "bf": "BF", "opp": "OPP"}
        prefix = "X " if is_muted else ""
        self.mute_btns[key].config(text=f"{prefix}{names[key]}")

    def update_loop(self):
        if self.audio.is_playing:
            pos = self.audio.get_position_ms()
            self.audio.check_and_trigger_hitsounds(pos)
            self.chart_canvas.update_playhead(pos, auto_scroll=self.auto_scroll_var.get())
            self.time_label.config(text=f"{self._fmt_ms(pos)} / {self._fmt_ms(self.audio.duration_ms)}")
        elif self.audio.duration_ms > 0:
            self.time_label.config(text=f"{self._fmt_ms(self.audio.offset_ms)} / {self._fmt_ms(self.audio.duration_ms)}")
        self.root.after(15, self.update_loop)

    @staticmethod
    def _fmt_ms(ms):
        sec = ms / 1000.0
        m = int(sec // 60)
        s = sec % 60
        return f"{m:02d}:{s:04.1f}"

    def split_vocals_dialog(self):
        if not self.handler.chart_data:
            messagebox.showwarning("Uyarı", "Önce notaların zamanlaması için bir chart yüklemelisin!")
            return

        voices_path = self.handler.audio_tracks.get("voices")
        if not voices_path or not os.path.exists(voices_path):
            voices_path = filedialog.askopenfilename(title="Parçalanacak Voices.ogg Dosyasını Seç", filetypes=[("OGG", "*.ogg")])
            if not voices_path:
                return

        out_dir = filedialog.askdirectory(title="Voices-bf.ogg ve Voices-opponent.ogg Nereye Kaydedilsin?")
        if not out_dir:
            return

        diff = self.diff_var.get()
        notes = self.handler.chart_data["notes"].get(diff, [])
        bf_out = os.path.join(out_dir, "Voices-bf.ogg")
        opp_out = os.path.join(out_dir, "Voices-opponent.ogg")

        self.show_loading("VOKALLER AYRILIYOR...", "BF ve Opponent ses kanalları oluşturuluyor")
        self.status_txt.config(text="İŞLEM SÜRÜYOR: Akıllı vokal sınırları hesaplanıyor...")

        def worker():
            try:
                VocalSplitter.split_vocals_by_chart(voices_path, notes, bf_out, opp_out, padding_ms=65)
                self.root.after(0, lambda: self._on_split_done(bf_out, opp_out))
            except Exception as e:
                err_lines = ["İşlem başarısız:", str(e)]
                self.root.after(0, lambda: self._on_load_error(chr(10).join(err_lines)))

        threading.Thread(target=worker, daemon=True).start()

    def _on_split_done(self, bf_out, opp_out):
        self.handler.audio_tracks["bf"] = bf_out
        self.handler.audio_tracks["opp"] = opp_out
        self.audio.load_tracks(self.handler.audio_tracks)
        self._update_audio_status_ui()
        self.hide_loading()
        self.status_txt.config(text="TAMAMLANDI: Voices-bf.ogg ve Voices-opponent.ogg oluşturuldu.")
        lines = ["Vokal kanalları akıllı sınırlarla ayrıldı:", "- " + bf_out, "- " + opp_out]
        messagebox.showinfo("Başarılı!", chr(10).join(lines))

    def refresh_view(self):
        if not self.handler.chart_data:
            self.chart_canvas.render([])
            return

        diff = self.diff_var.get()
        raw_notes = self.handler.chart_data["notes"].get(diff, [])
        stats = ChartProcessor.get_stats(raw_notes)
        self.stats_label.config(
            text=f"Player: {stats['player']} | Opponent: {stats['opponent']} | Toplam: {stats['total']}"
        )

        processed = ChartProcessor.process_notes(raw_notes, self.mode_var.get())
        self.audio.set_notes_for_hitsound(processed)
        self.chart_canvas.render(processed)

    def export_chart(self):
        if not self.handler.chart_data:
            messagebox.showwarning("Uyarı", "Önce bir chart dosyası açmalısın!")
            return

        mode = self.mode_var.get()
        target_diffs = self.handler.get_difficulties() if self.all_diffs_var.get() else [self.diff_var.get()]
        keep_events = self.keep_events_var.get()

        if mode == "both_separate":
            folder = filedialog.askdirectory(title="Kayıt Klasörünü Seç")
            if not folder:
                return
            self.show_loading("CHART DIŞA AKTARILIYOR...", "Player & Opponent dosyaları yazılıyor")

            def worker():
                try:
                    base = os.path.splitext(os.path.basename(self.handler.file_path))[0]
                    p_data = ChartProcessor.build_variant_data(self.handler.chart_data, "player_only", target_diffs, keep_events)
                    o_data = ChartProcessor.build_variant_data(self.handler.chart_data, "opponent_only", target_diffs, keep_events)
                    self.handler.save(os.path.join(folder, f"{base}_player.json"), p_data)
                    self.handler.save(os.path.join(folder, f"{base}_opponent.json"), o_data)
                    self.root.after(0, lambda: self._on_export_done(folder))
                except Exception as e:
                    err_msg = str(e)
                    self.root.after(0, lambda: self._on_load_error(err_msg))

            threading.Thread(target=worker, daemon=True).start()
        else:
            default_ext = ".fnfc" if self.handler.is_fnfc else ".json"
            save_path = filedialog.asksaveasfilename(
                title="Yeni Chartı Kaydet",
                defaultextension=default_ext,
                initialfile=f"custom_{mode}{default_ext}",
                filetypes=[("JSON Dosyası", "*.json"), ("FNFC Paketi", "*.fnfc")]
            )
            if not save_path:
                return
            self.show_loading("CHART DIŞA AKTARILIYOR...", os.path.basename(save_path))

            def worker():
                try:
                    mod_data = ChartProcessor.build_variant_data(self.handler.chart_data, mode, target_diffs, keep_events)
                    self.handler.save(save_path, mod_data)
                    self.root.after(0, lambda: self._on_export_done(save_path))
                except Exception as e:
                    err_msg = str(e)
                    self.root.after(0, lambda: self._on_load_error(err_msg))

            threading.Thread(target=worker, daemon=True).start()

    def _on_export_done(self, target):
        self.hide_loading()
        self.status_txt.config(text=f"DIŞA AKTARILDI: {target}")
        lines = ["Dosyalar başarıyla kaydedildi:", target]
        messagebox.showinfo("Başarılı", chr(10).join(lines))
