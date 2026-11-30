"""Noise: Gaussian, Rayleigh, Erlang (Gamma), Exponential, Uniform, Impulse."""
import numpy as np
from ..utils import to_arr, to_img


# Menambahkan noise sesuai jenis distribusinya
def add_noise(img, kind, **p):
    a = to_arr(img); rng = np.random.default_rng()
    if kind == "impulse":
        out = a.copy(); r = rng.random(a.shape[:2])
        out[r < p["pepper"]] = 0; out[(r >= p["pepper"]) & (r < p["pepper"] + p["salt"])] = 255
        return to_img(out)
    n = {"gaussian": lambda: rng.normal(p["mean"], p["sigma"], a.shape),
         "rayleigh": lambda: rng.rayleigh(p["scale"], a.shape),
         "erlang": lambda: rng.gamma(max(1, p["k"]), p["scale"], a.shape),
         "exponential": lambda: rng.exponential(p["scale"], a.shape),
         "uniform": lambda: rng.uniform(p["low"], p["high"], a.shape)}[kind]()
    return to_img(a + n)
