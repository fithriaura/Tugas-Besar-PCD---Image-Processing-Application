"""konversi PIL<->array, konvolusi, kernel Gaussian"""
from tkinter import filedialog
import numpy as np
from PIL import Image
from .config import FT


class Cancel(Exception):
    """Dilempar saat pengguna membatalkan pemilihan citra kedua."""  # Konversi gambar PIL <-> array NumPy. Hasil dibulatkan dan dibatasi pada rentang 0-255.
def to_arr(img): return np.asarray(img, dtype=float)
def to_img(a): return Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8))
def gray(img): return np.asarray(img.convert("L"), dtype=float)
def norm(a): lo, hi = a.min(), a.max(); return (a - lo) / (hi - lo) * 255 if hi > lo else np.zeros_like(a)
def odd(n): n = max(int(n), 3); return n if n % 2 else n + 1
def chans(a, f): return f(a) if a.ndim == 2 else np.stack([f(a[..., i]) for i in range(a.shape[2])], -1)


# Meminta pengguna memilih citra kedua untuk operasi yang butuh dua operan
def pick_image(mode):
    p = filedialog.askopenfilename(title="Pilih citra kedua", filetypes=FT)
    if not p: raise Cancel
    return Image.open(p).convert(mode)


def conv(a, k):
    """Konvolusi 2D (padding refleksi) untuk citra gray (H,W) atau RGB (H,W,3)."""
    k = np.asarray(k, float)[::-1, ::-1]
    kh, kw = k.shape; ph, pw = kh // 2, kw // 2
    p = np.pad(a, ((ph, ph), (pw, pw)) + ((0, 0),) * (a.ndim - 2), mode="reflect")
    H, W = a.shape[:2]; out = np.zeros(a.shape)
    for i in range(kh):
        for j in range(kw):
            if k[i, j]: out += k[i, j] * p[i:i + H, j:j + W]
    return out


def gauss(size, sigma):
    if sigma <= 0: raise ValueError("Sigma harus > 0.")
    ax = np.arange(odd(size)) - odd(size) // 2
    k = np.exp(-(ax[None, :] ** 2 + ax[:, None] ** 2) / (2.0 * sigma ** 2))
    return k / k.sum()
