import tkinter as tk
from tkinter import ttk
from core.font_loader import FontLoader
from core.sprite_loader import SpriteLoader

class ChartCanvas(ttk.Frame):
    def __init__(self, parent, theme_manager, on_seek_callback=None):
        super().__init__(parent)
        self.theme_manager = theme_manager
        self.on_seek_callback = on_seek_callback
        self.zoom = 0.15
        self.total_height = 600
        self.playhead_id = None
        self.playhead_glow_id = None
        self.show_bpm_grid = True
        self.time_changes = [{"t": 0.0, "bpm": 120.0, "n": 4, "d": 4}]
        self.cached_notes = []
        self.current_ms = 0.0

        self.lane_width = 58
        self.gap = 46
        self.total_lanes_w = 8 * self.lane_width + self.gap
        self.arrow_size = 44
        self.hold_width = 24

        self.header_canvas = tk.Canvas(self, height=66, highlightthickness=0)
        self.header_canvas.pack(side=tk.TOP, fill=tk.X)

        body = ttk.Frame(self)
        body.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(body, highlightthickness=1)
        self.v_scroll = ttk.Scrollbar(body, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.v_scroll.set)

        self.v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.canvas.bind("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))
        self.canvas.bind("<Button-1>", self._handle_click)
        self.canvas.bind("<Configure>", self._on_resize)
        self.header_canvas.bind("<Configure>", self._on_resize)

    def _get_centered_start_x(self, widget):
        w = widget.winfo_width()
        if w <= 10:
            w = 720
        return max(42, (w - self.total_lanes_w) // 2)

    def _on_resize(self, event=None):
        self.render(self.cached_notes)
        if self.current_ms > 0:
            self.update_playhead(self.current_ms, auto_scroll=False)

    def _handle_click(self, event):
        if not self.on_seek_callback:
            return
        canvas_y = self.canvas.canvasy(event.y)
        target_ms = max(0.0, (canvas_y - 26) / self.zoom)
        self.on_seek_callback(target_ms)

    def set_zoom(self, zoom_val):
        self.zoom = float(zoom_val)

    def set_time_changes(self, time_changes):
        if time_changes:
            self.time_changes = time_changes

    def _draw_receptor_header(self, theme):
        self.header_canvas.configure(bg=theme["header_bg"])
        self.header_canvas.delete("all")

        start_x = self._get_centered_start_x(self.header_canvas)
        lane_width = self.lane_width
        gap = self.gap
        arrows = ["<", "v", "^", ">"]
        note_colors = theme["notes"]

        opp_center_x = start_x + 2 * lane_width
        plr_center_x = start_x + 4 * lane_width + gap + 2 * lane_width
        mid_x = start_x + 4 * lane_width + gap // 2

        self.header_canvas.create_text(
            opp_center_x, 11, text="OPPONENT (4-7)",
            fill=theme["opponent_label"], font=FontLoader.get_font(9, bold=True)
        )
        self.header_canvas.create_text(
            mid_x, 11, text="VS",
            fill=theme["fg_muted"], font=FontLoader.get_font(8, bold=True)
        )
        self.header_canvas.create_text(
            plr_center_x, 11, text="PLAYER (0-3)",
            fill=theme["player_label"], font=FontLoader.get_font(9, bold=True)
        )

        _, opp_rec = SpriteLoader.get_arrow_sprites("opp", self.arrow_size)
        _, plr_rec = SpriteLoader.get_arrow_sprites("plr", self.arrow_size)

        for i in range(8):
            x = start_x + (i * lane_width) + (gap if i >= 4 else 0)
            cx = x + lane_width // 2
            cy = 42
            col = note_colors[i % 4]

            rec_sprite = None
            if i < 4 and opp_rec:
                rec_sprite = opp_rec[i % 4]
            elif i >= 4 and plr_rec:
                rec_sprite = plr_rec[i % 4]

            if rec_sprite:
                self.header_canvas.create_image(cx, cy, image=rec_sprite, anchor="center")
            else:
                self.header_canvas.create_rectangle(
                    x + 6, 24, x + lane_width - 6, 58,
                    fill=theme["canvas_bg"], outline=col, width=2
                )
                self.header_canvas.create_text(
                    cx, cy, text=arrows[i % 4],
                    fill=col, font=FontLoader.get_font(11, bold=True)
                )

    def update_playhead(self, current_ms, auto_scroll=True):
        self.current_ms = current_ms
        theme = self.theme_manager.get_theme()
        y = current_ms * self.zoom + 26
        start_x = self._get_centered_start_x(self.canvas)
        x1 = start_x - 24
        x2 = start_x + self.total_lanes_w + 16

        if self.playhead_glow_id:
            self.canvas.delete(self.playhead_glow_id)
        if self.playhead_id:
            self.canvas.delete(self.playhead_id)

        self.playhead_glow_id = self.canvas.create_line(
            x1, y, x2, y, fill=theme["accent_alt"], width=5, stipple="gray50"
        )
        self.playhead_id = self.canvas.create_line(
            x1, y, x2, y, fill=theme["playhead"], width=2
        )

        if auto_scroll and self.total_height > 0:
            view_h = self.canvas.winfo_height()
            target_top = max(0.0, (y - view_h * 0.3) / self.total_height)
            self.canvas.yview_moveto(target_top)

    def _draw_bpm_grid(self, max_time, start_x, total_width, theme):
        changes = self.time_changes
        measure_idx = 1
        grid_font = FontLoader.get_font(7, bold=True)

        for idx, tc in enumerate(changes):
            seg_start = tc["t"]
            seg_end = changes[idx + 1]["t"] if idx + 1 < len(changes) else max_time
            bpm = tc["bpm"]
            beats_per_measure = tc.get("n", 4)
            beat_ms = 60000.0 / bpm

            t = seg_start
            beat_in_measure = 0
            while t < seg_end:
                y = t * self.zoom + 26
                if beat_in_measure % beats_per_measure == 0:
                    self.canvas.create_line(
                        start_x, y, start_x + total_width, y,
                        fill=theme["measure_line"], width=1
                    )
                    self.canvas.create_text(
                        start_x - 20, y, text=f"M{measure_idx}",
                        fill=theme["measure_line"], font=grid_font
                    )
                    measure_idx += 1
                else:
                    self.canvas.create_line(
                        start_x, y, start_x + total_width, y,
                        fill=theme["beat_line"], dash=(3, 3)
                    )
                t += beat_ms
                beat_in_measure += 1

    def render(self, notes):
        self.cached_notes = notes
        theme = self.theme_manager.get_theme()
        self._draw_receptor_header(theme)

        self.canvas.configure(bg=theme["canvas_bg"], highlightbackground=theme["card_border"])
        self.canvas.delete("all")
        self.playhead_id = None
        self.playhead_glow_id = None

        lane_width = self.lane_width
        gap = self.gap
        total_lanes_w = self.total_lanes_w
        start_x = self._get_centered_start_x(self.canvas)
        canvas_w = max(self.canvas.winfo_width(), start_x + total_lanes_w + 40)

        if not notes:
            self.total_height = max(600, self.canvas.winfo_height())
            for i in range(8):
                x = start_x + (i * lane_width) + (gap if i >= 4 else 0)
                bg_col = theme["lane_even"] if i % 2 == 0 else theme["lane_odd"]
                self.canvas.create_rectangle(x, 0, x + lane_width, self.total_height, fill=bg_col, outline=theme["grid_line"])

            mid_x = start_x + 4 * lane_width + gap // 2
            self.canvas.create_line(mid_x, 0, mid_x, self.total_height, fill=theme["card_border"], width=2)
            self.canvas.create_text(
                mid_x, 180,
                text="CHART YÜKLEMEK İÇİN SOL ÜSTTEN '.JSON' VEYA '.FNFC' SEÇ",
                fill=theme["fg_muted"], font=FontLoader.get_font(10, bold=True)
            )
            return

        max_time = max((n.get("t", 0) + n.get("l", 0)) for n in notes) + 2000
        self.total_height = int(max_time * self.zoom) + 100
        self.canvas.configure(scrollregion=(0, 0, canvas_w, self.total_height))

        note_colors = theme["notes"]
        note_glows = theme.get("note_glow", note_colors)
        opp_sprites, _ = SpriteLoader.get_arrow_sprites("opp", self.arrow_size)
        plr_sprites, _ = SpriteLoader.get_arrow_sprites("plr", self.arrow_size)

        for i in range(8):
            x = start_x + (i * lane_width) + (gap if i >= 4 else 0)
            bg_col = theme["lane_even"] if i % 2 == 0 else theme["lane_odd"]
            self.canvas.create_rectangle(x, 0, x + lane_width, self.total_height, fill=bg_col, outline=theme["grid_line"])

        mid_x = start_x + 4 * lane_width + gap // 2
        self.canvas.create_line(mid_x, 0, mid_x, self.total_height, fill=theme["card_border"], width=2)

        if self.show_bpm_grid:
            self._draw_bpm_grid(max_time, start_x, total_lanes_w, theme)
        else:
            sec_font = FontLoader.get_font(8)
            for t in range(0, int(max_time), 1000):
                y = t * self.zoom + 26
                self.canvas.create_line(start_x, y, start_x + total_lanes_w, y, fill=theme["grid_line"], dash=(2, 4))
                self.canvas.create_text(start_x - 20, y, text=f"{t // 1000}s", fill=theme["fg_muted"], font=sec_font)

        # 1. Once hold (uzun nota) kuyruklarini ciz (oklarin altinda kalsin)
        for n in notes:
            d = n.get("d", 0)
            t = n.get("t", 0)
            length = n.get("l", 0)
            if length <= 0:
                continue

            visual_col = (d - 4) if d >= 4 else (d + 4)
            side = "opp" if visual_col < 4 else "plr"
            lane_x = start_x + (visual_col * lane_width) + (gap if visual_col >= 4 else 0)
            cx = lane_x + lane_width // 2
            y1 = t * self.zoom + 26
            px_len = length * self.zoom

            hold_sprite = SpriteLoader.get_hold_trail_sprite(side, d % 4, px_len, self.hold_width)
            if hold_sprite:
                self.canvas.create_image(cx, y1, image=hold_sprite, anchor="n")
            else:
                color = note_colors[d % 4]
                glow = note_glows[d % 4]
                x1 = lane_x + 6
                x2 = lane_x + lane_width - 6
                y_end = y1 + px_len
                self.canvas.create_rectangle(x1 + 16, y1, x2 - 16, y_end, fill=color, outline="", stipple="gray50")
                self.canvas.create_rectangle(x1 + 16, y_end - 5, x2 - 16, y_end, fill=glow, outline="")

        # 2. Sonra ok sprite'larini ust katmana ciz
        for n in notes:
            d = n.get("d", 0)
            t = n.get("t", 0)
            visual_col = (d - 4) if d >= 4 else (d + 4)
            lane_x = start_x + (visual_col * lane_width) + (gap if visual_col >= 4 else 0)
            cx = lane_x + lane_width // 2
            cy = t * self.zoom + 26

            sprite = None
            if visual_col < 4 and opp_sprites:
                sprite = opp_sprites[d % 4]
            elif visual_col >= 4 and plr_sprites:
                sprite = plr_sprites[d % 4]

            if sprite:
                self.canvas.create_image(cx, cy, image=sprite, anchor="center")
            else:
                color = note_colors[d % 4]
                glow = note_glows[d % 4]
                x1 = lane_x + 6
                x2 = lane_x + lane_width - 6
                self.canvas.create_rectangle(x1, cy - 6, x2, cy + 7, fill=color, outline=glow, width=1)
