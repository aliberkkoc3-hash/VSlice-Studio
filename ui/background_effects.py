"""Global, subtle audio-reactive ambience for the Tkinter window."""
import math
import random
import tkinter as tk


def _hex_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _mix(a, b, amount):
    aa, bb = _hex_rgb(a), _hex_rgb(b)
    amount = max(0.0, min(1.0, amount))
    return "#%02x%02x%02x" % tuple(int(x + (y - x) * amount) for x, y in zip(aa, bb))


class BackgroundEffects:
    def __init__(self, root, theme_manager):
        self.root = root
        self.theme_manager = theme_manager
        self.canvas = tk.Canvas(root, highlightthickness=0, bd=0)
        self.canvas.place(x=0, y=0, relwidth=1, relheight=1)
        self.canvas.tk.call("raise", self.canvas._w)
        self.surfaces = []
        self.phase = 0.0
        self.level = 0.0
        self.playing = False
        self.particles = []
        self._create_particles()

    def _create_particles(self):
        for _ in range(30):
            self.particles.append({
                "x": random.random(), "y": random.random(),
                "speed": random.uniform(0.00025, 0.0010),
                "size": random.choice((1, 1, 2, 3)),
                "phase": random.random() * math.tau,
            })

    def set_surfaces(self, surfaces):
        # Entries are (widget, theme-key). Theme colors are looked up every frame.
        self.surfaces = [(widget, key) for widget, key in surfaces if widget is not None]

    def update(self, level=0.0, playing=False):
        self.playing = bool(playing)
        target = max(0.0, min(1.0, float(level))) if self.playing else 0.0
        self.level += (target - self.level) * (0.30 if target > self.level else 0.10)
        self.phase += 0.10 + self.level * 0.12
        theme = self.theme_manager.get_theme()
        accent = theme.get("accent", "#00f5d4")
        alt = theme.get("accent_alt", accent)
        base = theme.get("bg", "#080612")

        # A restrained color wash makes the whole UI breathe without obscuring controls.
        for widget, key in self.surfaces:
            try:
                original = theme.get(key, base)
                tint = min(0.18, self.level * 0.16)
                widget.configure(bg=_mix(original, accent if math.sin(self.phase) > 0 else alt, tint))
            except (tk.TclError, TypeError):
                pass

        self.canvas.configure(bg=base)
        self.canvas.delete("all")
        width = max(1, self.root.winfo_width())
        height = max(1, self.root.winfo_height())
        pulse = self.level
        # Soft radial-style rings, drawn as thin expanding ovals.
        if pulse > 0.10:
            cx, cy = width * 0.50, height * 0.48
            for ring in range(3):
                radius = 90 + ((self.phase * 22 + ring * 95) % 260)
                color = _mix(base, accent, min(0.55, pulse * 0.42))
                self.canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                                        outline=color, width=1)
        for particle in self.particles:
            particle["y"] -= particle["speed"] * (1.0 + pulse * 2.5)
            particle["x"] += math.sin(self.phase + particle["phase"]) * 0.00018
            if particle["y"] < -0.02:
                particle["y"] = 1.02
                particle["x"] = random.random()
            x, y = particle["x"] * width, particle["y"] * height
            size = particle["size"]
            color = _mix(base, accent, min(0.65, 0.18 + pulse * 0.45))
            self.canvas.create_oval(x, y, x + size, y + size, fill=color, outline="")
