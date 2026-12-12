import pygame
import time
import os
import io
import wave
import math
import struct

class AudioPlayer:
    def __init__(self):
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        pygame.mixer.set_num_channels(12)

        self.tracks = {}
        self.channels = {}
        self.muted = {"inst": False, "voices": False, "bf": False, "opp": False}

        self.is_playing = False
        self.start_wall_time = 0.0
        self.offset_ms = 0.0
        self.duration_ms = 0.0

        self.hitsound_mode = "off"
        self.hitsound_snd = self._generate_hitsound_wav()
        self.hitsound_ch = pygame.mixer.Channel(10)
        self.hitsound_ch.set_volume(0.65)
        self.active_notes = []
        self.next_note_idx = 0

    @staticmethod
    def _generate_hitsound_wav():
        sample_rate = 44100
        duration_sec = 0.032
        num_samples = int(sample_rate * duration_sec)
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as wf:
            wf.setnchannels(2)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            frames = bytearray()
            for i in range(num_samples):
                t = i / sample_rate
                env = math.exp(-t * 140.0)
                val = int(28000 * env * (0.7 * math.sin(2 * math.pi * 1450 * t) + 0.3 * math.sin(2 * math.pi * 2900 * t)))
                val = max(-32767, min(32767, val))
                frames.extend(struct.pack('<hh', val, val))
            wf.writeframes(bytes(frames))
        buf.seek(0)
        return pygame.mixer.Sound(file=buf)

    def set_notes_for_hitsound(self, notes):
        self.active_notes = sorted(notes, key=lambda n: float(n.get("t", 0)))
        self._sync_note_pointer(self.get_position_ms())

    def _sync_note_pointer(self, current_ms):
        self.next_note_idx = 0
        total = len(self.active_notes)
        while self.next_note_idx < total and float(self.active_notes[self.next_note_idx].get("t", 0)) < current_ms:
            self.next_note_idx += 1

    def check_and_trigger_hitsounds(self, current_ms):
        if not self.is_playing or self.hitsound_mode == "off" or not self.active_notes:
            return
        total = len(self.active_notes)
        triggered = False
        while self.next_note_idx < total:
            note = self.active_notes[self.next_note_idx]
            nt = float(note.get("t", 0))
            if nt <= current_ms:
                d = note.get("d", -1)
                if self.hitsound_mode == "all":
                    triggered = True
                elif self.hitsound_mode == "player" and 0 <= d <= 3:
                    triggered = True
                elif self.hitsound_mode == "opponent" and 4 <= d <= 7:
                    triggered = True
                self.next_note_idx += 1
            else:
                break
        if triggered:
            self.hitsound_ch.play(self.hitsound_snd)

    def load_tracks(self, track_paths):
        self.stop()
        self.tracks.clear()
        self.channels.clear()
        self.duration_ms = 0.0

        for idx, (name, path) in enumerate(track_paths.items()):
            if path and os.path.exists(path):
                snd = pygame.mixer.Sound(path)
                self.tracks[name] = snd
                self.channels[name] = pygame.mixer.Channel(idx)
                self.duration_ms = max(self.duration_ms, snd.get_length() * 1000.0)

    def play(self, from_ms=None):
        if not self.tracks:
            return
        if from_ms is not None:
            self.offset_ms = max(0.0, min(from_ms, self.duration_ms))

        self.stop_channels()
        for name, snd in self.tracks.items():
            ch = self.channels[name]
            ch.play(snd)
            ch.set_volume(0.0 if self.muted.get(name, False) else 1.0)

        self._sync_note_pointer(self.offset_ms)
        self.start_wall_time = time.perf_counter()
        self.is_playing = True

    def seek_and_play(self, target_ms, sliced_buffers=None):
        if not self.tracks:
            return
        self.offset_ms = max(0.0, min(target_ms, self.duration_ms))
        self.stop_channels()

        if sliced_buffers:
            for name, buf in sliced_buffers.items():
                if name in self.channels and buf is not None:
                    snd = pygame.mixer.Sound(file=buf)
                    self.channels[name].play(snd)
                    self.channels[name].set_volume(0.0 if self.muted.get(name, False) else 1.0)
        else:
            self.offset_ms = 0.0
            for name, snd in self.tracks.items():
                self.channels[name].play(snd)
                self.channels[name].set_volume(0.0 if self.muted.get(name, False) else 1.0)

        self._sync_note_pointer(self.offset_ms)
        self.start_wall_time = time.perf_counter()
        self.is_playing = True

    def pause(self):
        if self.is_playing:
            self.offset_ms = self.get_position_ms()
            self.stop_channels()
            self.is_playing = False

    def stop(self):
        self.stop_channels()
        self.is_playing = False
        self.offset_ms = 0.0
        self.next_note_idx = 0

    def stop_channels(self):
        for ch in self.channels.values():
            ch.stop()

    def toggle_mute(self, track_name):
        self.muted[track_name] = not self.muted.get(track_name, False)
        if track_name in self.channels:
            self.channels[track_name].set_volume(0.0 if self.muted[track_name] else 1.0)
        return self.muted[track_name]

    def get_position_ms(self):
        if not self.is_playing:
            return self.offset_ms
        elapsed = (time.perf_counter() - self.start_wall_time) * 1000.0
        pos = self.offset_ms + elapsed
        if self.duration_ms > 0 and pos >= self.duration_ms:
            self.stop()
            return 0.0
        return pos
