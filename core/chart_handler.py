import json
import zipfile
import os
import tempfile

class ChartHandler:
    def __init__(self):
        self.file_path = None
        self.is_fnfc = False
        self.internal_chart_name = None
        self.chart_data = None
        self.metadata_data = None
        self.temp_dir = tempfile.mkdtemp(prefix="vslice_audio_")
        self.audio_tracks = {"inst": None, "voices": None, "bf": None, "opp": None}

    def load(self, path):
        self.file_path = path
        self.is_fnfc = path.lower().endswith(".fnfc")
        self.internal_chart_name = None
        self.metadata_data = None
        self.audio_tracks = {"inst": None, "voices": None, "bf": None, "opp": None}

        if self.is_fnfc:
            with zipfile.ZipFile(path, 'r') as z:
                names = z.namelist()
                chart_files = [f for f in names if f.endswith("-chart.json")]
                if not chart_files:
                    raise ValueError("FNFC paketi icinde '-chart.json' bulunamadi!")
                self.internal_chart_name = chart_files[0]
                self.chart_data = json.loads(z.read(self.internal_chart_name).decode('utf-8'))

                meta_files = [f for f in names if f.endswith("-metadata.json")]
                if meta_files:
                    self.metadata_data = json.loads(z.read(meta_files[0]).decode('utf-8'))

                for f in names:
                    low = os.path.basename(f).lower()
                    if low.endswith(".ogg"):
                        extracted = z.extract(f, self.temp_dir)
                        self._assign_audio_by_name(low, extracted)
        else:
            with open(path, 'r', encoding='utf-8') as f:
                self.chart_data = json.load(f)

            folder = os.path.dirname(path)
            base_prefix = os.path.basename(path).replace("-chart.json", "")
            meta_candidate = os.path.join(folder, f"{base_prefix}-metadata.json")
            if os.path.exists(meta_candidate):
                with open(meta_candidate, 'r', encoding='utf-8') as mf:
                    self.metadata_data = json.load(mf)
            else:
                for fname in os.listdir(folder):
                    if fname.lower().endswith("-metadata.json"):
                        with open(os.path.join(folder, fname), 'r', encoding='utf-8') as mf:
                            self.metadata_data = json.load(mf)
                        break

            for fname in os.listdir(folder):
                low = fname.lower()
                if low.endswith(".ogg"):
                    self._assign_audio_by_name(low, os.path.join(folder, fname))

        if "notes" not in self.chart_data or not isinstance(self.chart_data["notes"], dict):
            raise ValueError("Gecerli bir V-Slice 'notes' yapisi bulunamadi!")

        return self.chart_data

    def _assign_audio_by_name(self, low_name, full_path):
        if low_name.startswith("inst"):
            self.audio_tracks["inst"] = full_path
        elif "voices-bf" in low_name or "voices-player" in low_name:
            self.audio_tracks["bf"] = full_path
        elif "voices-opp" in low_name or "voices-dad" in low_name:
            self.audio_tracks["opp"] = full_path
        elif low_name.startswith("voices"):
            self.audio_tracks["voices"] = full_path

    def get_difficulties(self):
        if not self.chart_data:
            return []
        return list(self.chart_data["notes"].keys())

    def save(self, out_path, modified_data):
        if out_path.lower().endswith(".fnfc") and self.is_fnfc and self.file_path:
            with zipfile.ZipFile(self.file_path, 'r') as zin:
                with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED) as zout:
                    for item in zin.infolist():
                        if item.filename == self.internal_chart_name:
                            zout.writestr(item.filename, json.dumps(modified_data, indent=2))
                        else:
                            zout.writestr(item, zin.read(item.filename))
        else:
            with open(out_path, 'w', encoding='utf-8') as f:
                json.dump(modified_data, f, indent=2)
