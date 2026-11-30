"""Segmentation: Otsu, Adaptive Thresholding, K-Means, Region Growing."""
from collections import deque
import numpy as np
from PIL import Image
from ..utils import conv, gray, odd, to_arr, to_img


# Otsu mencari ambang yang memaksimalkan varians antar-kelas
def otsu(img):
    g = np.asarray(img.convert("L"))
    p = np.bincount(g.ravel(), minlength=256) / g.size; w = np.cumsum(p); mu = np.cumsum(p * np.arange(256))
    t = np.argmax((mu[-1] * w - mu) ** 2 / (w * (1 - w) + 1e-12))
    return to_img((g > t) * 255.0)


# Threshold lokal setiap piksel dibandingkan dengan rata-rata blok di sekitarnya
def adaptive(img, size, c):
    g = gray(img); s = odd(size)
    return to_img((g > conv(g, np.ones((s, s)) / s ** 2) - c) * 255.0)


# K-Means pada warna piksel (RGB)
def kmeans(img, k, iters=15):
    a = to_arr(img.convert("RGB")); X = a.reshape(-1, 3)
    C = X[np.random.default_rng(0).choice(len(X), int(k), replace=False)]
    for _ in range(iters):
        lab = np.stack([((X - c) ** 2).sum(1) for c in C], 1).argmin(1)
        for i in range(len(C)):
            if np.any(lab == i): C[i] = X[lab == i].mean(0)
    return to_img(C[lab].reshape(a.shape))


# Region growing dari titik seed, tetangga (8 arah) digabung bila selisih
# intensitasnya terhadap seed tidak melebihi toleransi
def region_growing(img, x, y, tol):
    g = np.asarray(img.convert("L"), dtype=int); H, W = g.shape
    if not (0 <= x < W and 0 <= y < H): raise ValueError("Titik seed di luar citra.")
    mask = np.zeros((H, W), bool); mask[y, x] = True; q = deque([(y, x)])
    while q:
        cy, cx = q.popleft()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < H and 0 <= nx < W and not mask[ny, nx] and abs(g[ny, nx] - g[y, x]) <= tol:
                    mask[ny, nx] = True; q.append((ny, nx))
    return Image.fromarray((mask * 255).astype(np.uint8))
