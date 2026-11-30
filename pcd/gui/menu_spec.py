"""Struktur menu aplikasi dalam bentuk tabel data"""
import webbrowser
from ..config import BIL, GITHUB_URL, YOUTUBE_URL
from ..utils import gray, to_arr, to_img
from ..operations import (
    KERNELS, RES, adaptive, add_noise, arithmetic, boolean, canny, colour_space,
    compass, convolution, cropping, flipping, fourier, freq_filter, geo_correction,
    gradient_edge, highboost, highpass, kmeans, laplacian, log_edge, lowpass,
    median_filter, otsu, pseudo_colour, region_growing, translation, zooming,
)


# Setiap item menu berbentuk (label, spec)

SRC = [("src", "Operan", ["Konstanta", "Citra kedua"]), ("val", "Nilai konstanta", 50.0)]
# Dipakai oleh Basic Ops > Thresholding dan Colouring > Binary.
THR = ([("t", "Nilai threshold (0-255)", 128)], lambda i, t: to_img((gray(i) > t) * 255.0))
# Parameter dialog untuk setiap jenis noise.
NOISE = {"Gaussian Noise": ("gaussian", [("mean", "Mean", 0.0), ("sigma", "Sigma", 25.0)]),
         "Rayleigh Noise": ("rayleigh", [("scale", "Scale (b)", 20.0)]),
         "Erlang (Gamma) Noise": ("erlang", [("k", "Shape k (bulat)", 2), ("scale", "Scale (1/a)", 10.0)]),
         "Exponential Noise": ("exponential", [("scale", "Scale (1/a)", 15.0)]),
         "Uniform Noise": ("uniform", [("low", "Batas bawah", -30.0), ("high", "Batas atas", 30.0)]),
         "Impulse Noise": ("impulse", [("pepper", "Probabilitas pepper (0-1)", 0.02),
                                       ("salt", "Probabilitas salt (0-1)", 0.02)])}


def freq_items(names):
    """names: [(label, kind, high)] -> item menu domain frekuensi."""
    out = []
    for lbl, kind, high in names:
        f = [("d0", "Cut-off D0 (piksel)", 30.0)] + ([("n", "Orde n", 2)] if kind == "butterworth" else []) + ([RES] if high else [])
        out.append((lbl, (f, lambda i, kind=kind, high=high, **p: freq_filter(i, kind, high=high, **p))))
    return out


# Susunan menu 
def build_menu_spec(app):
    link = lambda u: (lambda: webbrowser.open(u))
    return [
        ("File", [("Open...", app.open_file), ("Save", app.save_file), ("Save As", app.save_as),
                  None, ("Exit", app.root.destroy)]),
        ("Basic Ops", [
            ("Negative", ([], lambda i: to_img(255 - to_arr(i)))),
            ("Arithmetic", [(l, (SRC, lambda i, src, val, o=o: arithmetic(i, o, src, val)))
                            for l, o in [("Add (+)", "add"), ("Substract (-)", "sub"),
                                         ("Multiply (*)", "mul"), ("Divide (/)", "div")]]),
            ("Boolean", [(o, ([], lambda i, o=o: boolean(i, o))) for o in ("NOT", "AND", "OR", "XOR")]),
            ("Geometrics", [
                ("Translation", ([("tx", "Geser horizontal (px, + = kanan)", 50), ("ty", "Geser vertikal (px, + = bawah)", 50)], translation)),
                ("Rotation", ([("a", "Sudut (derajat, + = berlawanan jarum jam)", 45.0)], lambda i, a: i.rotate(a, resample=BIL, expand=True))),
                ("Zooming", ([("f", "Faktor zoom (0.5 = kecil, 2 = besar)", 2.0)], zooming)),
                ("Flipping", ([("m", "Arah", ["Horizontal", "Vertical", "Horizontal + Vertical"])], flipping)),
                ("Cropping", (lambda i: [("x1", "x kiri", 0), ("y1", "y atas", 0), ("x2", "x kanan", i.width), ("y2", "y bawah", i.height)], cropping))]),
            ("Thresholding", THR),
            ("Convolution", ([("preset", "Kernel", list(KERNELS)), ("custom", "Custom (baris dipisah ';')", "0,-1,0; -1,5,-1; 0,-1,0")], convolution)),
            ("Fourier Transform", ([], fourier)),
            ("Colouring", [("Binary", THR), ("Grayscale", ([], lambda i: i.convert("L")))] +
             [(s, ([("view", f"Tampilan (kanal: {', '.join(s)})", ["Komposit", *s])], lambda i, view, s=s: colour_space(i, s, view)))
              for s in ("RGB", "HSV", "CMY", "YUV", "YIQ")] + [("Pseudo", ([], pseudo_colour))])]),
        ("Enhancement", [
            ("Brightness", ([("b", "Tambah kecerahan (-255 s/d 255)", 40.0)], lambda i, b: to_img(to_arr(i) + b))),
            ("Contrast", ([("a", "Faktor kontras (>1 naik, <1 turun)", 1.5)], lambda i, a: to_img((to_arr(i) - 128) * a + 128))),
            ("Hist. Equalization", app.m_hist_eq),
            ("Smoothing", [
                ("Spatial Domain", [
                    ("Lowpass Filtering", ([("kind", "Jenis", ["Mean (Box)", "Gaussian"]), ("size", "Ukuran kernel (ganjil)", 5), ("sigma", "Sigma (Gaussian)", 1.5)], lowpass)),
                    ("Median Filtering", ([("size", "Ukuran window (ganjil)", 3)], median_filter))]),
                ("Frequency Domain", freq_items([("ILPF", "ideal", False), ("BLPF", "butterworth", False)]))]),
            ("Sharpening", [
                ("Spatial Domain", [
                    ("Highpass Filtering", ([RES], highpass)),
                    ("Highboost Filtering", ([("A", "Faktor A (>= 1)", 1.8), ("size", "Ukuran kernel blur (ganjil)", 5), ("sigma", "Sigma blur", 1.5)], highboost))]),
                ("Frequency Domain", freq_items([("IHPF", "ideal", True), ("BHPF", "butterworth", True)]))]),
            ("Geometrics correction", ([("mode", "Jenis koreksi", ["Radial (barrel/pincushion)", "Shear X", "Shear Y"]), ("value", "Nilai (mis. -0.2 .. 0.2)", 0.1)], geo_correction))]),
        ("Noise", [(l, (f, lambda i, kind=k, **p: add_noise(i, kind, **p))) for l, (k, f) in NOISE.items()]),
        ("Edge Detection", [
            ("1'st Differential Gradient", [(n, ([], lambda i, n=n: gradient_edge(i, n))) for n in ("Sobel", "Prewitt", "Robert")]),
            ("2'nd Differential Gradient", [
                ("Laplacian", ([("n", "Tetangga", ["4", "8"])], laplacian)),
                ("Laplacian of Gaussian (LoG)", ([("sigma", "Sigma", 1.4)], log_edge)),
                ("Canny", ([("sigma", "Sigma", 1.4), ("low", "Threshold rendah", 30.0), ("high", "Threshold tinggi", 90.0)], canny))]),
            ("Compass", ([], compass))]),

        ("Segmentation", [
            ("Otsu Thresholding", ([], otsu)),
            ("Adaptive Thresholding", ([("size", "Ukuran blok (ganjil)", 15), ("c", "Konstanta C", 5.0)], adaptive)),
            ("K-Means Clustering", ([("k", "Jumlah cluster K", 3)], kmeans)),
            ("Region Growing", (lambda i: [("x", "Seed x", i.width // 2), ("y", "Seed y", i.height // 2), ("tol", "Toleransi intensitas", 20)], region_growing))]),
        ("About", [("Info Tim developer", app.show_about), None, ("Tutorial :", "disabled"),
                   ("\u2713  Link Github", link(GITHUB_URL)), ("\u2713  Link Youtube", link(YOUTUBE_URL))])]
