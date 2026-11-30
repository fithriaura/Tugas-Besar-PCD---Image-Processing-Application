"""Pengaturan aplikasi: identitas pembuat, link, font, dan warna."""
from PIL import Image

APP_NAME = "Aplikasi Pengolahan Citra Digital"
TEAM_MEMBERS = [("Asma Elhasna Hamid", "Fithri Aura", "Selvia Ramadani")]
GITHUB_URL = "https://github.com/fithriaura/Tugas-Besar-PCD---Image-Processing-Application"
YOUTUBE_URL = "https://youtu.be/r2ydqbVuLKM?si=HMte1115xxCwk28m"
BIL = Image.Resampling.BILINEAR

# font dan warna
SMOOTH = Image.Resampling.LANCZOS  
FONT = "Segoe UI"  
BG, CARD, CANVAS, BORDER = "#f4f6fb", "#ffffff", "#eef1f7", "#dde3ee"
PRIMARY, PRIMARY_DARK, PRIMARY_SOFT = "#2f6fed", "#1f56c4", "#e8f0ff"
HEAD_A, HEAD_B = "#1b3f9e", "#3b82f6" 
TEXT, MUTED, FAINT = "#111827", "#6b7280", "#a3acbd"
BTN, BTN_HOVER, BTN_PRESS, STATUS_BG = "#eef1f8", "#e0e6f4", "#d2dbee", "#e9edf5"
MENU_OPTS = dict(tearoff=0, bg="white", fg=TEXT, activebackground=PRIMARY, activeforeground="white",
                 relief="flat", bd=0, activeborderwidth=0, font=(FONT, 10))
FT = [("Citra", "*.png *.jpg *.jpeg *.bmp *.tif *.tiff *.gif *.webp"), ("Semua file", "*.*")]
