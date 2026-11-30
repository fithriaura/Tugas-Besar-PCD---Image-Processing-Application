"""Semua fungsi operasi PCD. Pola umum: fungsi(citra, parameter) -> citra baru."""
from .basic_ops import (
    KERNELS, arithmetic, boolean, colour_space, convolution, cropping, flipping,
    fourier, pseudo_colour, translation, zooming,
)
from .enhancement import (
    RES, freq_filter, geo_correction, highboost, highpass, hist_eq, lowpass,
    median_filter,
)
from .noise import add_noise
from .edge_detection import canny, compass, gradient_edge, laplacian, log_edge
from .segmentation import adaptive, kmeans, otsu, region_growing
