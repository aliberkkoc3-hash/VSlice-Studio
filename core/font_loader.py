import os
import sys
import ctypes

class FontLoader:
    loaded_family = None

    @staticmethod
    def _resource_path(rel_path):
        if hasattr(sys, "_MEIPASS"):
            return os.path.join(sys._MEIPASS, rel_path)
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_dir, rel_path)

    @classmethod
    def register_custom_font(cls, font_filename="VCR OSD.ttf"):
        font_path = cls._resource_path(font_filename)
        if not os.path.exists(font_path):
            return False

        try:
            if os.name == "nt":
                FR_PRIVATE = 0x10
                added = ctypes.windll.gdi32.AddFontResourceExW(font_path, FR_PRIVATE, 0)
                if added > 0:
                    cls.loaded_family = "VCR OSD Mono"
                    return True
        except Exception:
            pass
        return False

    @classmethod
    def get_font(cls, size=10, bold=False, fallback="Consolas"):
        family = cls.loaded_family if cls.loaded_family else fallback
        if bold:
            return (family, size, "bold")
        return (family, size)
