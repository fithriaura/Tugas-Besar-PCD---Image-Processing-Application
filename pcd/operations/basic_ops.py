"""Basic Ops: Negative, Arithmetic, Boolean, Geometrics, Thresholding, Convolution, Fourier, Colouring."""
import numpy as np
from PIL import Image
from ..config import BIL
from ..utils import conv, gray, norm, pick_image, to_arr, to_img


# Operasi aritmetika operan berupa konstanta atau citra kedua
def arithmetic(img, op, src, val):
    a = to_arr(img); im = src != "Konstanta"
    b = to_arr(pick_image(img.mode).resize(img.size)) if im else val
    if op == "div" and not im and val == 0: raise ValueError("Tidak bisa membagi dengan 0.")
    if op == "add": r = a + b
    elif op == "sub": r = a - b
    elif op == "mul": r = a * b / 255 if im else a * b
    else: r = a / (b + 1) * 128 if im else a / val  # +1 menghindari pembagian nol, x128 agar hasil terlihat
    return to_img(r)


# Operasi logika per bit
def boolean(img, op):
    a = np.asarray(img)
    if op == "NOT": return Image.fromarray(~a)
    b = np.asarray(pick_image(img.mode).resize(img.size))
    return Image.fromarray({"AND": a & b, "OR": a | b, "XOR": a ^ b}[op])


# Operasi geometri 
def translation(img, tx, ty):
    return img.transform(img.size, Image.Transform.AFFINE, (1, 0, -tx, 0, 1, -ty), BIL)


def zooming(img, f):
    if f <= 0: raise ValueError("Faktor zoom harus > 0.")
    return img.resize((max(1, int(img.width * f)), max(1, int(img.height * f))), BIL)


def flipping(img, m):
    T = Image.Transpose
    if m == "Horizontal": return img.transpose(T.FLIP_LEFT_RIGHT)
    if m == "Vertical": return img.transpose(T.FLIP_TOP_BOTTOM)
    return img.transpose(T.ROTATE_180)


def cropping(img, x1, y1, x2, y2):
    if not (0 <= x1 < x2 <= img.width and 0 <= y1 < y2 <= img.height):
        raise ValueError(f"Koordinat tidak valid. Ukuran citra {img.width}x{img.height}.")
    return img.crop((x1, y1, x2, y2))


# Kernel bawaan untuk menu Convolution
KERNELS = {"Identity": [[0, 0, 0], [0, 1, 0], [0, 0, 0]], "Box Blur 3x3": np.ones((3, 3)) / 9,
           "Gaussian 3x3": np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]]) / 16,
           "Sharpen": [[0, -1, 0], [-1, 5, -1], [0, -1, 0]], "Emboss": [[-2, -1, 0], [-1, 1, 1], [0, 1, 2]],
           "Edge (Laplacian 8)": [[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]], "Custom": None}


def convolution(img, preset, custom):
    if preset == "Custom":
        k = np.array([[float(v) for v in r.split(",")] for r in custom.split(";") if r.strip()])
        if k.ndim != 2 or k.shape[0] % 2 == 0 or k.shape[1] % 2 == 0:
            raise ValueError("Kernel harus 2D dengan baris & kolom ganjil (3x3, 5x5, ...).")
    else:
        k = np.array(KERNELS[preset])
    return to_img(conv(to_arr(img), k))


# Spektrum magnitudo hasil FFT memakai skala logaritmik agar mudah dilihat
def fourier(img):
    return to_img(norm(np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(gray(img)))))))


# Konversi ruang warna hasilnya bisa ditampilkan komposit atau per kanal
def colour_space(img, space, view):
    """space: RGB/HSV/CMY/YUV/YIQ. view: 'Komposit' atau salah satu huruf kanal."""
    rgb = to_arr(img.convert("RGB")); R, G, B = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    Y = 0.299 * R + 0.587 * G + 0.114 * B
    arr = {"RGB": lambda: rgb, "HSV": lambda: to_arr(img.convert("RGB").convert("HSV")),
           "CMY": lambda: 255 - rgb,
           "YUV": lambda: np.stack([Y, -0.14713 * R - 0.28886 * G + 0.436 * B + 128,
                                    0.615 * R - 0.51499 * G - 0.10001 * B + 128], -1),
           "YIQ": lambda: np.stack([Y, 0.596 * R - 0.274 * G - 0.322 * B + 128,
                                    0.211 * R - 0.523 * G + 0.312 * B + 128], -1)}[space]()
    return to_img(arr if view == "Komposit" else arr[..., space.index(view)])


# Pewarnaan semu tingkat keabuan dipetakan ke warna
def pseudo_colour(img):
    x = gray(img) / 255.0  # pola warna mirip colormap 'jet'
    return to_img(np.stack([np.clip(1.5 - np.abs(4 * x - m), 0, 1) for m in (3, 2, 1)], -1) * 255)
