# Aplikasi Pengolahan Citra Digital

Aplikasi pengolahan citra berbasis GUI desktop yang dibuat dengan Python (Tkinter dan Pillow, dibantu NumPy).
Seluruh teknik yang dipelajari pada mata kuliah Pengolahan Citra Digital ditulis sebagai fungsi Python
dan dapat dipanggil dari menu aplikasi.

Tugas Besar Pengolahan Citra Digital
1. Asma Elhasna Hamid
2. Fithri Aura
3. Selvia Ramadani

Video tutorial: https://youtu.be/r2ydqbVuLKM?si=HMte1115xxCwk28m

## Fitur

| Menu | Isi |
|---|---|
| File | Open, Save, Save As, Exit |
| Basic Ops | Negative, Arithmetic, Boolean, Geometrics (Translation, Rotation, Zooming, Flipping, Cropping), Thresholding, Convolution, Fourier Transform, Colouring (Binary, Grayscale, RGB, HSV, CMY, YUV, YIQ, Pseudo) |
| Enhancement | Brightness, Contrast, Hist. Equalization, Smoothing (Lowpass, Median, ILPF, BLPF), Sharpening (Highpass, Highboost, IHPF, BHPF), Geometrics correction |
| Noise | Gaussian, Rayleigh, Erlang (Gamma), Exponential, Uniform, Impulse |
| Edge Detection | Sobel, Prewitt, Robert, Laplacian, Laplacian of Gaussian, Canny, Compass |
| Segmentation | Otsu, Adaptive Thresholding, K-Means, Region Growing |
| About | Info pembuat, link GitHub dan YouTube |

Operasi dikerjakan pada hasil terakhir sehingga dapat dilakukan berurutan. Tersedia juga Undo (Ctrl+Z)
dan Reset ke citra asli.

## Cara menjalankan

Python 3.9 atau lebih baru diperlukan (Tkinter sudah termasuk dalam instalasi Python).

```
pip install pillow numpy
python main.py
```

Pada Windows, gunakan `py` apabila perintah `python` tidak dikenali.
Gambar untuk uji coba tersedia di folder `samples`.

## Struktur proyek

```
main.py                  titik awal aplikasi
pcd/
    config.py            identitas pembuat, link, font, dan warna
    utils.py             fungsi pembantu (konversi gambar, konvolusi, kernel Gaussian)
    operations/          fungsi operasi pengolahan citra
        basic_ops.py
        enhancement.py
        noise.py
        edge_detection.py
        segmentation.py
    gui/
        app.py           class ImageProcessingApp
        menu_spec.py     tabel struktur menu
        widgets.py       dialog parameter, tooltip, dan komponen tampilan
samples/                 gambar contoh
```

Fungsi operasi dipisahkan dari tampilan. Setiap operasi berbentuk `fungsi(citra, parameter)` dan
mengembalikan citra baru. Struktur menu disimpan sebagai tabel di `pcd/gui/menu_spec.py`, lalu
`app.py` membangun menu dari tabel tersebut.

Untuk menambah operasi baru, tulis fungsinya di `pcd/operations/`, daftarkan di `pcd/operations/__init__.py`,
kemudian tambahkan satu baris di `pcd/gui/menu_spec.py`.
