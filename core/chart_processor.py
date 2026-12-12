import copy

class ChartProcessor:
    @staticmethod
    def get_stats(note_list):
        p_count = sum(1 for n in note_list if 0 <= n.get("d", -1) <= 3)
        o_count = sum(1 for n in note_list if 4 <= n.get("d", -1) <= 7)
        return {
            "player": p_count,
            "opponent": o_count,
            "total": len(note_list)
        }

    @staticmethod
    def process_notes(note_list, mode):
        processed = []
        for n in note_list:
            note = copy.deepcopy(n)
            d = note.get("d", -1)

            if mode == "player_only":
                if 0 <= d <= 3:
                    processed.append(note)
            elif mode == "opponent_only":
                if 4 <= d <= 7:
                    processed.append(note)
            elif mode == "play_as_opponent":
                if 4 <= d <= 7:
                    note["d"] = d - 4
                    processed.append(note)
            elif mode == "swap_sides":
                if 0 <= d <= 3:
                    note["d"] = d + 4
                    processed.append(note)
                elif 4 <= d <= 7:
                    note["d"] = d - 4
                    processed.append(note)
            else:
                processed.append(note)

        return processed

    @staticmethod
    def build_variant_data(chart_data, mode, target_diffs, keep_events=True):
        out_data = copy.deepcopy(chart_data)
        if not keep_events and "events" in out_data:
            out_data["events"] = []

        for diff in target_diffs:
            if diff in out_data.get("notes", {}):
                out_data["notes"][diff] = ChartProcessor.process_notes(
                    chart_data["notes"][diff], mode
                )
        return out_data

    @staticmethod
    def extract_time_changes(metadata_data, default_bpm=120.0):
        changes = []
        if metadata_data and isinstance(metadata_data.get("timeChanges"), list):
            for tc in metadata_data["timeChanges"]:
                t = float(tc.get("t", 0.0))
                bpm = float(tc.get("bpm", default_bpm))
                n = int(tc.get("n", 4))
                d = int(tc.get("d", 4))
                if bpm > 0:
                    changes.append({"t": t, "bpm": bpm, "n": n, "d": d})
        if not changes:
            changes.append({"t": 0.0, "bpm": float(default_bpm), "n": 4, "d": 4})
        changes.sort(key=lambda x: x["t"])
        return changes
