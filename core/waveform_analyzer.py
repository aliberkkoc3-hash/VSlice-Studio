from pydub import AudioSegment

class WaveformAnalyzer:
    @staticmethod
    def extract_peaks(audio_path, bucket_ms=25):
        if not audio_path:
            return [], bucket_ms
        try:
            audio = AudioSegment.from_file(audio_path).set_channels(1).set_frame_rate(11025)
            samples = audio.get_array_of_samples()
            step = max(1, int(11025 * (bucket_ms / 1000.0)))
            peaks = []
            max_val = 1
            for i in range(0, len(samples), step):
                chunk = samples[i:i + step]
                if not chunk:
                    break
                peak = max(abs(min(chunk)), max(chunk))
                peaks.append(peak)
                if peak > max_val:
                    max_val = peak
            norm_peaks = [p / max_val for p in peaks]
            return norm_peaks, bucket_ms
        except Exception:
            return [], bucket_ms
