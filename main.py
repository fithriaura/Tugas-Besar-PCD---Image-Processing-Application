"""Titik awal aplikasi"""
import sys
import ctypes
import tkinter as tk

from pcd.gui.app import ImageProcessingApp

if __name__ == "__main__":
    if sys.platform == "win32":
        try: ctypes.windll.shcore.SetProcessDpiAwareness(1)  
        except Exception: pass
    root = tk.Tk()
    app = ImageProcessingApp(root)
    root.mainloop()
