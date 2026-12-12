"""Lightweight, precomputed audio envelope for UI-reactive effects."""
import array
import math
import sys


class AudioVisualizer:
    def __init__(self, sample_rate=44100, window_ms=40):
        self.sample_rate = sample_rate
        self.window_ms = window_ms
        self.envelopes = {}

    def build(self, tracks):
        self.envelopes.clear()
        for name, sound in tracks.items():
            try:
                raw = sound.get_raw()
                samples = array.array("h")
                samples.frombytes(raw)
                if sys.byteorder != "little":
                    samples.byteswap()
                # Mixer is initialized as stereo. Sample sparsely to keep loading cheap.
                samples_per_window = max(1, int(self.sample_rate * self.window_ms / 1000) * 2)
                envelope = []
                for start in range(0, len(samples), samples_per_window):
                    block = samples[start:start + samples_per_window]
                    if not block:
                        continue
                    total = 0.0
                    count = 0
                    for value in block[::8]:
                        normalized = value / 32768.0
                        total += normalized * normalized
                        count += 1
                    envelope.append(math.sqrt(total / max(1, count)))
                peak = max(envelope, default=0.0)
                if peak > 0:
                    envelope = [min(1.0, value / peak) for value in envelope]
                self.envelopes[name] = envelope
            except Exception:
                self.envelopes[name] = []

    def level_at(self, position_ms):
        index = max(0, int(position_ms / self.window_ms))
        # Instrument is the best default source; vocals add presence when available.
        inst = self.envelopes.get("inst", [])
        voices = self.envelopes.get("voices", [])
        bf = self.envelopes.get("bf", [])
        opp = self.envelopes.get("opp", [])
        values = []
        if inst and index < len(inst):
            values.append(inst[index] * 0.85)
        for env in (voices, bf, opp):
            if env and index < len(env):
                values.append(env[index] * 0.55)
        if not values:
            return 0.0
        return min(1.0, max(values))
