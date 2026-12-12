import tkinter as tk
from tkinter import ttk

class MinimapCanvas(ttk.Frame):
    def __init__(self, parent, theme_manager, on_seek_callback=None):
        super().__init__(parent, width=68)
        self.pack_propagate(False)
        self.theme_manager = theme_manager
        self.on_seek_callback = on_seek_callback
        self.max_time = 1000.0
        self.playhead_id = None
        self.cached_notes = []

        self.canvas = tk.Canvas(self, width=64, highlightthickness=1, cursor="hand2")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<B1-Motion>", self._on_click)
        self.canvas.bind("<Configure>", lambda e: self.render(self.cached_notes, self.max_time))

    def _on_click(self, event):
        if not self.on_seek_callback or self.max_time <= 0:
            return
        h = max(1, self.canvas.winfo_height())
        ratio = max(0.0, min(1.0, event.y / h))
        self.on_seek_callback(ratio * self.max_time)

    def render(self, notes, max_time_ms=None):
        self.cached_notes = notes
        theme = self.theme_manager.get_theme()
        self.canvas.configure(bg=theme["canvas_bg"], highlightbackground=theme["grid_line"])
        self.canvas.delete("all")
        self.playhead_id = None
        w = max(60, self.canvas.winfo_width())
        h = max(200, self.canvas.winfo_height())
        if not notes:
            self.canvas.create_text(w // 2, h // 2, text="HARITA", angle=90, fill=theme["fg_muted"], font=("VCR OSD Mono", 8))
            return

        self.max_time = max_time_ms or (max((note.get("t", 0) + note.get("l", 0)) for note in notes) + 2000)
        if self.max_time <= 0:
            self.max_time = 1000.0

        sec_bins = int(self.max_time // 1000) + 1
        counts = [0] * sec_bins
        for n in notes:
            counts[min(sec_bins - 1, int(n.get("t", 0) // 1000))] += 1
        peak_nps = max(1, max(counts))

        for s_idx, cnt in enumerate(counts):
            if cnt == 0:
                continue
            y1 = (s_idx * 1000 / self.max_time) * h
            y2 = ((s_idx + 1) * 1000 / self.max_time) * h
            bar_w = int((cnt / peak_nps) * 14)
            col = theme["opponent_label"] if (cnt / peak_nps) > 0.75 else theme["accent"]
            self.canvas.create_rectangle(2, y1, 2 + bar_w, max(y1 + 2, y2), fill=col, outline="")

        lane_area_x = 18
        lane_step = (w - 22) / 8.0
        note_colors = theme["notes"]
        for n in notes:
            d = n.get("d", 0)
            t = n.get("t", 0)
            visual_col = (d - 4) if d >= 4 else (d + 4)
            x = lane_area_x + visual_col * lane_step
            y = (t / self.max_time) * h
            self.canvas.create_rectangle(x, y, x + max(3, lane_step - 1), y + 2, fill=note_colors[d % 4], outline="")

    def update_playhead(self, current_ms):
        theme = self.theme_manager.get_theme()
        w = max(60, self.canvas.winfo_width())
        h = max(200, self.canvas.winfo_height())
        if self.playhead_id:
            self.canvas.delete(self.playhead_id)
        if self.max_time > 0:
            y = (current_ms / self.max_time) * h
            self.playhead_id = self.canvas.create_line(0, y, w, y, fill=theme["playhead"], width=2)
