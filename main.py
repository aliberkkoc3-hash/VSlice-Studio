import os
import ctypes
import tkinter as tk
from ui.main_window import MainWindow

if __name__ == "__main__":
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("prismcrew.vslicestudio.086")
        except Exception:
            pass

    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()
