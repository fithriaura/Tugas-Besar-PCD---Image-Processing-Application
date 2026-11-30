"""Edge Detection: Sobel, Prewitt, Robert, Laplacian, LoG, Canny, Compass (Kirsch)."""
import numpy as np
from ..utils import conv, gauss, gray, norm, to_img


SOBEL = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], float)
PREWITT = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]], float)
LAP8 = [[1, 1, 1], [1, -8, 1], [1, 1, 1]]


# Turunan pertama (gradien) Sobel, Prewitt, Robert
def gradient_edge(img, name):
    g = gray(img)
    if name == "Robert": kx, ky = [[1, 0, 0], [0, -1, 0], [0, 0, 0]], [[0, 1, 0], [-1, 0, 0], [0, 0, 0]]
    else: kx = SOBEL if name == "Sobel" else PREWITT; ky = kx.T
    return to_img(norm(np.hypot(conv(g, kx), conv(g, ky))))


# Turunan kedua Laplacian dengan 4 atau 8 tetangga
def laplacian(img, n):
    k = [[0, 1, 0], [1, -4, 1], [0, 1, 0]] if int(n) == 4 else LAP8
    return to_img(norm(np.abs(conv(gray(img), k))))


# Laplacian of Gaussian dihaluskan dengan Gaussian dulu, baru Laplacian
def log_edge(img, sigma):
    return to_img(norm(np.abs(conv(conv(gray(img), gauss(int(6 * sigma) + 1, sigma)), LAP8))))


# Canny: Gaussian, gradien, non-maximum suppression, lalu hysteresis
def canny(img, sigma, low, high):
    g = conv(gray(img), gauss(int(6 * sigma) + 1, sigma))
    gx, gy = conv(g, SOBEL), conv(g, SOBEL.T); mag = np.hypot(gx, gy)
    if mag.max() > 0: mag = mag / mag.max() * 255
    ang = np.rad2deg(np.arctan2(gy, gx)) % 180; H, W = mag.shape; p = np.pad(mag, 1)
    sh = lambda dy, dx: p[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
    m0, m45, m90 = (ang < 22.5) | (ang >= 157.5), (ang >= 22.5) & (ang < 67.5), (ang >= 67.5) & (ang < 112.5)
    n1 = np.where(m0, sh(0, 1), np.where(m45, sh(1, 1), np.where(m90, sh(1, 0), sh(1, -1))))
    n2 = np.where(m0, sh(0, -1), np.where(m45, sh(-1, -1), np.where(m90, sh(-1, 0), sh(-1, 1))))
    nms = np.where((mag >= n1) & (mag >= n2), mag, 0.0)  # non-maximum suppression
    strong = nms >= high; weak = (nms >= low) & ~strong; edges = strong.copy()
    while True:  # hysteresis
        pe = np.pad(edges, 1); near = np.zeros_like(edges)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): near |= pe[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
        new = edges | (weak & near)
        if new.sum() == edges.sum(): break
        edges = new
    return to_img(edges * 255.0)


def compass(img):
    """Kirsch 8 arah, ambil respon maksimum."""
    g = gray(img); base = [5, 5, 5, -3, -3, -3, -3, -3]
    ring = [(0, 0), (0, 1), (0, 2), (1, 2), (2, 2), (2, 1), (2, 0), (1, 0)]
    best = None
    for s in range(8):
        k = np.zeros((3, 3))
        for i, (r, c) in enumerate(ring): k[r, c] = base[(i - s) % 8]
        resp = conv(g, k); best = resp if best is None else np.maximum(best, resp)
    return to_img(norm(best))
