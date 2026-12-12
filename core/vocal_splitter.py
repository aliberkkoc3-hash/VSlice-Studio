import io
import os
import glob
from pydub import AudioSegment

winget_ffmpeg = glob.glob(
    os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\*FFmpeg*\**\bin\ffmpeg.exe"),
    recursive=True
)
if winget_ffmpeg:
    os.environ["PATH"] += os.pathsep + os.path.dirname(winget_ffmpeg[0])
    AudioSegment.converter = winget_ffmpeg[0]

class VocalSplitter:
    @staticmethod
    def build_seek_buffers(track_paths, start_ms):
        buffers = {}
        for name, path in track_paths.items():
            if not path:
                continue
            audio = AudioSegment.from_file(path)
            sliced = audio[int(start_ms):]
            buf = io.BytesIO()
            sliced.export(buf, format="wav")
            buf.seek(0)
            buffers[name] = buf
        return buffers

    @staticmethod
    def split_vocals_by_chart(voices_path, note_list, out_bf_path, out_opp_path, padding_ms=65):
        vocals = AudioSegment.from_file(voices_path)
        total_len = len(vocals)

        bf_intervals, opp_intervals = VocalSplitter._build_non_overlapping_intervals(
            note_list, padding_ms, total_len
        )

        bf_track = VocalSplitter._render_track(vocals, bf_intervals, total_len)
        opp_track = VocalSplitter._render_track(vocals, opp_intervals, total_len)

        bf_track.export(out_bf_path, format="ogg")
        opp_track.export(out_opp_path, format="ogg")

    @staticmethod
    def _build_non_overlapping_intervals(note_list, padding_ms, max_len):
        bf_raw = []
        opp_raw = []

        for n in note_list:
            d = n.get("d", -1)
            t = int(n.get("t", 0))
            l = int(n.get("l", 0))
            s = max(0, t - padding_ms)
            e = min(max_len, t + l + padding_ms)

            if 0 <= d <= 3:
                bf_raw.append([s, e, t, t + l])
            elif 4 <= d <= 7:
                opp_raw.append([s, e, t, t + l])

        bf_merged = VocalSplitter._merge_same_side(bf_raw)
        opp_merged = VocalSplitter._merge_same_side(opp_raw)

        for b in bf_merged:
            for o in opp_merged:
                if b[3] <= o[2] and b[1] > o[0]:
                    mid = (b[3] + o[2]) // 2
                    b[1] = min(b[1], mid)
                    o[0] = max(o[0], mid)
                elif o[3] <= b[2] and o[1] > b[0]:
                    mid = (o[3] + b[2]) // 2
                    o[1] = min(o[1], mid)
                    b[0] = max(b[0], mid)

        return [(x[0], x[1]) for x in bf_merged if x[1] > x[0]], [(x[0], x[1]) for x in opp_merged if x[1] > x[0]]

    @staticmethod
    def _merge_same_side(raw_list):
        if not raw_list:
            return []
        raw_list.sort(key=lambda x: x[0])
        merged = [raw_list[0]]
        for curr in raw_list[1:]:
            prev = merged[-1]
            if curr[0] <= prev[1]:
                prev[1] = max(prev[1], curr[1])
                prev[3] = max(prev[3], curr[3])
            else:
                merged.append(curr)
        return merged

    @staticmethod
    def _render_track(vocals, intervals, total_len):
        if not intervals:
            return AudioSegment.silent(duration=total_len)

        chunks = []
        cursor = 0
        for start, end in intervals:
            if start > cursor:
                chunks.append(AudioSegment.silent(duration=start - cursor))
            seg = vocals[start:end]
            if len(seg) > 20:
                seg = seg.fade_in(8).fade_out(12)
            chunks.append(seg)
            cursor = end

        if cursor < total_len:
            chunks.append(AudioSegment.silent(duration=total_len - cursor))

        result = chunks[0]
        for c in chunks[1:]:
            result += c
        return result
