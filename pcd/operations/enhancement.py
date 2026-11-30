"""Enhancement: Hist. Equalization, Smoothing, Sharpening (spasial & frekuensi), Geometrics correction."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view
from PIL import Image
from ..config import BIL
from ..utils import chans, conv, gauss, odd, to_arr, to_img


# Equalisasi histogram untuk satu kanal
def _eq(c):
    cdf = np.bincount(c.ravel(), minlength=256).cumsum(); mn = cdf[cdf > 0].min()
    if cdf[-1] == mn: return c
    return np.round((cdf - mn) / (cdf[-1] - mn) * 255).astype(np.uint8)[c]


# Citra berwarna hanya diequalisasi pada kanal V (HSV) supaya warnanya tidak berubah
def hist_eq(img):
    if img.mode == "L": return Image.fromarray(_eq(np.asarray(img)))
    h, s, v = img.convert("HSV").split()
    return Image.merge("HSV", (h, s, Image.fromarray(_eq(np.asarray(v))))).convert("RGB")


# Smoothing spasial dengan filter rata-rata atau Gaussian
def lowpass(img, kind, size, sigma):
    size = odd(size)
    return to_img(conv(to_arr(img), gauss(size, sigma) if kind == "Gaussian" else np.ones((size, size)) / size ** 2))


# Median filter, efektif untuk noise salt & pepper
def median_filter(img, size):
    size = odd(size); p = size // 2
    f = lambda c: np.median(sliding_window_view(np.pad(c, p, mode="reflect"), (size, size))
                            .reshape(c.shape[0], c.shape[1], -1), axis=-1)
    return to_img(chans(np.asarray(img), f))


# Pilihan hasil sharpening citra + detail, atau detail saja
RES = ("res", "Hasil", ["Sharpened (citra + detail)", "Detail saja"])


def _hp_result(a, hp, res): return to_img(a + hp) if res.startswith("Sharpened") else to_img(hp + 128)


# Sharpening spasial highpass
def highpass(img, res):
    a = to_arr(img)
    return _hp_result(a, conv(a, [[-1, -1, -1], [-1, 8, -1], [-1, -1, -1]]), res)


def highboost(img, A, size, sigma):
    a = to_arr(img)
    return to_img(A * a - conv(a, gauss(size, sigma)))  # g = A*f - lowpass(f), A >= 1


def freq_filter(img, kind, d0, n=2, high=False, res=RES[2][0]):
    """ILPF/BLPF/IHPF/BHPF dengan zero-padding 2M x 2N. kind: 'ideal' | 'butterworth'."""
    if d0 <= 0: raise ValueError("D0 harus > 0.")
    a = to_arr(img); M, N = a.shape[:2]; P, Q = 2 * M, 2 * N
    D = np.hypot((np.arange(P) - P / 2)[:, None], (np.arange(Q) - Q / 2)[None, :])
    H = (D <= d0).astype(float) if kind == "ideal" else 1 / (1 + (D / d0) ** (2 * n))
    if high: H = 1 - H

    def one(c):
        pad = np.zeros((P, Q)); pad[:M, :N] = c
        return np.real(np.fft.ifft2(np.fft.ifftshift(np.fft.fftshift(np.fft.fft2(pad)) * H)))[:M, :N]
    g = chans(a, one)
    return _hp_result(a, g, res) if high else to_img(g)


# Koreksi geometri distorsi radial atau shear
def geo_correction(img, mode, value):
    if mode.startswith("Radial"):
        a = np.asarray(img); H, W = a.shape[:2]
        y, x = np.mgrid[0:H, 0:W].astype(float); cx, cy = (W - 1) / 2, (H - 1) / 2
        f = 1 + value * ((x - cx) ** 2 + (y - cy) ** 2) / (cx ** 2 + cy ** 2)
        xs = np.clip(np.rint(cx + (x - cx) * f), 0, W - 1).astype(int)
        ys = np.clip(np.rint(cy + (y - cy) * f), 0, H - 1).astype(int)
        return Image.fromarray(a[ys, xs])
    par = (1, value, -value * img.height / 2, 0, 1, 0) if mode == "Shear X" else (1, 0, 0, value, 1, -value * img.width / 2)
    return img.transform(img.size, Image.Transform.AFFINE, par, BIL)
