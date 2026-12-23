"""Tekstur ubin PBR distrik Rumah Cooper, dihitung dari nol (tanpa foto). Semua bersambung di keempat sisi.

python -I tekstur.py <folder keluaran>

Keluaran: dua lembar 4 x 4 petak (tiap petak satu bahan 1024 x 1024):
  T_Bahan_Dasar.webp  RGB = warna bahan polos (sRGB), A = urutan mengelupas cat 0..1 (kecil = lepas lebih dulu)
  T_Bahan_Rinci.webp  RG = normal, B = kekasaran, A = rongga (1 = menonjol, 0 = celah)
Urutan petak dan ukuran ubin (meter) ada di LAPIS, dipakai juga oleh bangun.py.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

N = 1024
LAPIS = {  # nama: (nomor, ukuran ubin dalam meter)
    "kayu_cat": (0, 1.0), "kayu_tua": (1, 1.0), "seng_cat": (2, 2.0), "bata": (3, 1.26), "batu": (4, 2.0), "kayu_lantai": (5, 1.0),
    "plester": (6, 2.0), "kain": (7, 0.5), "beton": (8, 2.0), "galvanis": (9, 1.0), "besi": (10, 1.0), "kertas": (11, 0.5),
    "karet": (12, 0.5), "kulit_alur": (13, 1.0), "kulit_halus": (14, 1.0), "cat_mobil": (15, 2.0),
}
TURUNAN = {"gelombang": (16, 2.0), "krom": (17, 2.0), "lensa": (18, 2.0), "polietilen": (19, 2.0)}           # tanpa petak sendiri: baja lapis (petak 2) dengan normal bergelombang di shader


# ---------- alat derau bersambung ----------
def spektral(rng, beta=2.0, sx=1.0, sy=1.0, lo=0.0, hi=1e9):
    """Derau pangkat 1/f^beta; sx, sy = regangan (besar = memanjang di sumbu itu); lo, hi = batas frekuensi (putaran per ubin)."""
    f = np.fft.fft2(rng.standard_normal((N, N)))
    ky, kx = np.meshgrid(np.fft.fftfreq(N) * N * sy, np.fft.fftfreq(N) * N * sx, indexing="ij")
    k = np.hypot(kx, ky)
    k[0, 0] = 1
    a = k ** (-beta / 2) * (k >= lo) * (k <= hi)
    a[0, 0] = 0
    x = np.fft.ifft2(f * a).real
    return x / x.std()


def urut(x):
    """Ganti nilai dengan peringkatnya, jadi ambang t menutup tepat bagian t dari luas."""
    r = np.empty(x.size, np.float32)
    r[np.argsort(x, axis=None)] = np.linspace(0, 1, x.size, dtype=np.float32)
    return r.reshape(x.shape)


def halus(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def lihat(img, dx, dy):
    """Ambil img di posisi yang digeser (piksel), bersambung."""
    y, x = np.mgrid[0:N, 0:N]
    return nd.map_coordinates(img, [y + dy, x + dx], order=1, mode="wrap")


def buram(x, s):
    return nd.gaussian_filter(x, s, mode="wrap")


def normal(t, ubin):
    """t = tinggi dalam meter; hasil RG normal (Y+), v gambar menghadap ke bawah."""
    d = ubin / N
    gx = (np.roll(t, -1, 1) - np.roll(t, 1, 1)) / (2 * d)
    gy = (np.roll(t, 1, 0) - np.roll(t, -1, 0)) / (2 * d)
    l = np.sqrt(gx * gx + gy * gy + 1)
    return -gx / l * 0.5 + 0.5, -gy / l * 0.5 + 0.5


def rongga(t, s=8, k=1.0):
    d = buram(t, s) - t
    return np.clip(1 - d / (np.abs(d).max() + 1e-9) * k, 0, 1)


def warna(*c):
    return np.array(c, np.float32)[None, None, :] / 255.0


def campur(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def lem(rng):
    return np.random.default_rng(rng)


# ---------- bahan ----------
def serat(rng, rapat=26, mata=3):
    """Pola kayu gergajian, serat sejajar x. Hasil: kayu akhir (garis gelap) 0..1, serat halus, topeng mata kayu."""
    y, x = np.mgrid[0:N, 0:N] / N
    lengkung = spektral(rng, 5.0, 1.0, 0.30, lo=0.29) * 0.030 + spektral(rng, 3.4, 1.0, 0.12, lo=2) * 0.0016
    m = np.zeros((N, N))
    gy = np.zeros((N, N))
    for _ in range(mata):
        cx, cy = rng.random(2)
        r = rng.uniform(0.009, 0.019)
        dx = (x - cx + 0.5) % 1 - 0.5
        dy = (y - cy + 0.5) % 1 - 0.5
        d = np.hypot(dx / 1.5, dy)
        m = np.maximum(m, 1 - halus(r * 0.75, r * 1.15, d))
        gy += np.sign(dy) * r * 1.5 * np.exp(-(dx / (r * 5.5)) ** 2) * np.exp(-np.abs(dy) / (r * 3.5))
    v = (y + lengkung - gy) * rapat
    ph = v % 1
    akhir = halus(0.45, 0.93, ph) * (1 - halus(0.95, 1.0, ph))
    lebar = 0.55 + 0.45 * halus(-1, 1, spektral(rng, 2.4, 1, 0.1))
    s = spektral(rng, 1.0, 1.0, 0.022, lo=2)
    return akhir * lebar, s, m


def kayu_cat(rng):
    akhir, s, m = serat(rng, 95, 2)
    polos = campur(np.broadcast_to(warna(150, 141, 128), (N, N, 3)), warna(104, 94, 82), np.clip(akhir * 0.7 + s * 0.10 + 0.1, 0, 1))
    polos = campur(polos, warna(70, 56, 44), m * 0.8)
    polos = polos * (1 + 0.10 * spektral(rng, 2.0, 1, 0.3)[..., None])
    # cat lepas mengikuti serat: retak rambut memanjang, lalu serpihan
    retak = np.abs(spektral(rng, 2.0, 1.0, 0.07, lo=3))
    serpih = spektral(rng, 2.1, 1.0, 0.33, lo=2) + 0.75 * spektral(rng, 1.4, 1, 0.45, lo=12)
    f = urut(serpih + 0.7 * halus(0.0, 0.25, retak) - 0.35 * akhir)
    t = -akhir * 0.00011 + s * 0.00005 + spektral(rng, 1.4, 1, 0.05, lo=8) * 0.000035
    nx, ny = normal(t, 1.0)
    ks = np.clip(0.80 + 0.05 * s, 0, 1)
    return polos, f, nx, ny, ks, rongga(t, 6)


def kayu_tua(rng):
    akhir, s, m = serat(rng, 70, 3)
    celah = halus(2.0, 3.0, spektral(rng, 1.7, 1.0, 0.018, lo=2))
    c = campur(np.broadcast_to(warna(142, 136, 127), (N, N, 3)), warna(94, 87, 79), np.clip(akhir * 0.8 + 0.13 * s, 0, 1))
    c = campur(c, warna(118, 92, 66), halus(0.6, 2.2, spektral(rng, 2.6, 1, 0.25)) * 0.5)
    c = campur(c, warna(60, 50, 42), m * 0.8)
    c = campur(c, warna(34, 29, 25), celah * 0.9)
    f = urut(spektral(rng, 2.2, 1, 0.25) - 0.6 * akhir - 1.2 * celah)
    t = -akhir * 0.00035 + s * 0.00012 - celah * 0.0024
    nx, ny = normal(buram(t, 0.6), 1.0)
    return c, f, nx, ny, np.clip(0.86 + 0.04 * s, 0, 1), np.clip(rongga(t, 6) - 0.5 * celah, 0, 1)


def kayu_lantai(rng):
    akhir, s, m = serat(rng, 120, 1)
    pori = halus(1.2, 2.4, spektral(rng, 0.8, 1.0, 0.035, lo=20))
    c = campur(np.broadcast_to(warna(150, 104, 64), (N, N, 3)), warna(96, 60, 34), np.clip(akhir * 0.75 + 0.16 * s, 0, 1))
    c = campur(c, warna(56, 34, 20), np.clip(m * 0.8 + pori * 0.5, 0, 1))
    c = c * (1 + 0.07 * spektral(rng, 2.6, 1, 0.3)[..., None])
    gores = halus(2.0, 3.2, spektral(rng, 1.2, 1.0, 0.03, lo=6))
    f = urut(spektral(rng, 2.4) + 0.6 * spektral(rng, 1.4, 1, 0.2) - gores)
    t = -akhir * 0.00006 - pori * 0.00012 - gores * 0.0001
    nx, ny = normal(t, 1.0)
    return c, f, nx, ny, np.clip(0.42 + 0.10 * spektral(rng, 2.4) * 0.6 + 0.2 * pori, 0.2, 1), rongga(t, 4)


def seng_cat(rng):
    # baja lapis: permukaan sedikit bergelombang, karat keluar dari titik-titik
    karat = 0.5 + 0.22 * spektral(rng, 1.8) + 0.12 * spektral(rng, 1.0, lo=20)
    c = campur(np.broadcast_to(warna(126, 70, 38), (N, N, 3)), warna(70, 38, 26), np.clip(karat, 0, 1))
    c = campur(c, warna(158, 100, 56), halus(0.8, 2.0, spektral(rng, 1.4, lo=8)) * 0.6)
    f = urut(spektral(rng, 1.9, lo=3) + 0.5 * spektral(rng, 1.1, lo=25))
    t = spektral(rng, 3.6, 0.7, 1.0, lo=1, hi=9) * 0.00055 + spektral(rng, 1.2, lo=60) * 0.000010
    nx, ny = normal(t, 2.0)
    return c, f, nx, ny, np.clip(0.82 + 0.06 * spektral(rng, 1.6), 0, 1), np.full((N, N), 1.0)


def bata(rng):
    kol, bar = 6, 16                                      # 6 x 0,21 m dan 16 x 0,079 m per ubin 1,26 m
    y, x = np.mgrid[0:N, 0:N] / N
    goyang = spektral(rng, 3.4, lo=4) * 0.0010
    goyang2 = spektral(rng, 3.4, lo=4) * 0.0010
    by = (y + goyang) * bar
    j = np.floor(by).astype(int) % bar
    bx = (x + goyang2) * kol + 0.5 * (j % 2)
    i = np.floor(bx).astype(int) % kol
    u, v = bx % 1, by % 1
    ex = np.minimum(u, 1 - u) * 0.21
    ey = np.minimum(v, 1 - v) * 0.07875
    acak = rng.random((bar, kol, 4))
    a = acak[j, i]
    d = np.minimum(ex, ey) - 0.0055 - (a[..., 3] - 0.5) * 0.003 + spektral(rng, 2.8, lo=10) * 0.0006
    isi = halus(-0.0005, 0.0028, d)
    kasar = spektral(rng, 1.5, lo=4)
    lubang = halus(1.7, 2.6, spektral(rng, 1.0, lo=30))
    palet = np.array([[150, 72, 52], [134, 60, 44], [164, 88, 62], [118, 54, 42], [142, 78, 60], [104, 58, 50]], np.float32) / 255
    cb = palet[(a[..., 0] * 6).astype(int)] * (0.86 + 0.28 * a[..., 1:2]) * (1 + 0.09 * kasar[..., None])
    cb = campur(cb, warna(74, 42, 34), lubang * 0.6)
    mortar = warna(168, 160, 146) * (1 + 0.08 * spektral(rng, 1.4, lo=8)[..., None])
    c = campur(mortar, cb, isi)
    c = campur(c, warna(196, 188, 176), halus(0.9, 2.2, spektral(rng, 2.3)) * 0.35 * isi)
    t = isi * (0.0055 + (a[..., 2] - 0.5) * 0.0022) + kasar * 0.00028 * (0.4 + 0.6 * isi) - lubang * isi * 0.0012 + spektral(rng, 1.2, lo=30) * 0.00016
    nx, ny = normal(buram(t, 0.7), 1.26)
    return c, urut(spektral(rng, 2.0)), nx, ny, np.clip(0.88 + 0.04 * kasar, 0, 1), np.clip(rongga(t, 10) * (0.45 + 0.55 * isi), 0, 1)


def batu(rng):
    """Fondasi batu lapang: batu tak beraturan dalam baris kasar, spesi cekung."""
    p = []
    for j in range(9):
        x = rng.random() * 0.2
        while x < 1 - 0.05:
            w = rng.uniform(0.10, 0.23)
            p.append((x + w / 2, (j + 0.5) / 9 + rng.uniform(-0.018, 0.018)))
            x += w
    p = np.array(p)
    q = np.concatenate([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    y, x = np.mgrid[0:N, 0:N] / N
    wx = x + spektral(rng, 3.8, lo=2) * 0.007
    wy = y + spektral(rng, 3.8, lo=2) * 0.007
    pk = np.stack([wx * 0.62, wy], -1).reshape(-1, 2)
    d, ii = cKDTree(q * [0.62, 1]).query(pk, k=2)
    id_ = (ii[:, 0] % len(p)).reshape(N, N)
    a, b = q[ii[:, 0]] * [0.62, 1], q[ii[:, 1]] * [0.62, 1]
    tepi = (((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(b - a, axis=1))).reshape(N, N)) * 2.0
    isi = halus(0.012, 0.030, tepi + spektral(rng, 3.0, lo=6) * 0.0025)
    k = rng.random((len(p), 5))[id_]
    kemiringan = ((wx * 7 % 1 - 0.5) * (k[..., 3] - 0.5) + (wy * 9 % 1 - 0.5) * (k[..., 4] - 0.5)) * 0.010
    kasar = spektral(rng, 1.9, lo=3)
    palet = np.array([[140, 135, 125], [118, 114, 108], [156, 144, 124], [128, 118, 104], [106, 106, 108], [150, 136, 118]], np.float32) / 255
    cb = palet[(k[..., 0] * 6).astype(int)] * (0.82 + 0.34 * k[..., 1:2]) * (1 + 0.11 * kasar[..., None])
    cb = campur(cb, warna(120, 124, 96), halus(1.0, 2.2, spektral(rng, 1.8, lo=5)) * 0.45)
    c = campur(warna(150, 142, 128) * (1 + 0.08 * spektral(rng, 1.2, lo=10)[..., None]), cb, isi)
    t = isi * 0.020 + buram(isi, 14) * 0.016 + kemiringan * isi + kasar * 0.0014 * (0.35 + isi) + spektral(rng, 1.3, lo=30) * 0.0004
    nx, ny = normal(buram(t, 0.8), 2.0)
    return c, urut(spektral(rng, 2.0)), nx, ny, np.clip(0.88 + 0.04 * kasar, 0, 1), np.clip(rongga(t, 16) * (0.4 + 0.6 * isi), 0, 1)


def plester(rng):
    a = spektral(rng, 2.8, lo=1)
    sapu = spektral(rng, 2.2, 0.7, 0.25, lo=3) * 0.6 + spektral(rng, 2.2, 0.25, 0.7, lo=3) * 0.4
    c = np.broadcast_to(warna(214, 204, 184), (N, N, 3)) * (1 + 0.025 * a + 0.012 * sapu)[..., None]
    rambut = np.abs(spektral(rng, 2.6, lo=2))
    r = (1 - halus(0.004, 0.016, rambut)) * halus(0.9, 1.6, spektral(rng, 3.0, lo=1))
    c = campur(c, warna(140, 128, 108), r * 0.5)
    t = sapu * 0.00045 + spektral(rng, 1.4, lo=20) * 0.00006 - r * 0.0006
    nx, ny = normal(buram(t, 0.7), 2.0)
    return c, urut(a + sapu * 0.4), nx, ny, np.clip(0.9 + 0.02 * a, 0, 1), rongga(t, 8, 0.6)


def kain(rng):
    y, x = np.mgrid[0:N, 0:N] / N
    w = spektral(rng, 2.0, lo=3) * 0.0006
    n = 160
    a = np.sin((x + w) * n * 2 * np.pi)
    b = np.sin((y + w) * n * 2 * np.pi)
    sel = np.sign(np.sin(x * n * np.pi) * np.sin(y * n * np.pi) + 1e-9)
    t = np.where(sel > 0, np.abs(a), np.abs(b)) * 0.00016
    slub = spektral(rng, 1.4, 1, 0.03, lo=2) * 0.5 + spektral(rng, 1.4, 0.03, 1, lo=2) * 0.5
    c = np.broadcast_to(warna(222, 218, 208), (N, N, 3)) * (0.93 + 0.05 * slub + 0.07 * (t / 0.00016))[..., None]
    nx, ny = normal(t + slub * 0.00004, 0.5)
    return c, urut(slub), nx, ny, np.full((N, N), 0.95), np.clip(0.75 + 0.25 * t / 0.00016, 0, 1)


def beton(rng):
    a = spektral(rng, 2.4, lo=1)
    pori = halus(2.1, 3.0, spektral(rng, 0.6, lo=25, hi=120))
    r = (1 - halus(0.006, 0.022, np.abs(spektral(rng, 2.8, lo=2)))) * halus(0.8, 1.4, spektral(rng, 3.0, lo=1))
    c = np.broadcast_to(warna(146, 142, 134), (N, N, 3)) * (1 + 0.07 * a + 0.04 * spektral(rng, 1.0, lo=30))[..., None]
    c = campur(c, warna(70, 66, 60), np.clip(pori * 0.7 + r * 0.8, 0, 1))
    t = a * 0.0006 + spektral(rng, 1.5, lo=15) * 0.00022 - pori * 0.0014 - r * 0.002
    nx, ny = normal(buram(t, 0.7), 2.0)
    return c, urut(a), nx, ny, np.clip(0.88 + 0.03 * a, 0, 1), np.clip(rongga(t, 8) - 0.4 * r, 0, 1)


def galvanis(rng):
    p = rng.random((900, 2))
    q = np.concatenate([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    y, x = np.mgrid[0:N, 0:N] / N
    w = spektral(rng, 2.2, lo=6) * 0.004
    _, ii = cKDTree(q).query(np.stack([x + w, y - w], -1).reshape(-1, 2))
    k = rng.random((900, 2))[(ii % 900)].reshape(N, N, 2)
    a = spektral(rng, 2.2, lo=1)
    c = np.broadcast_to(warna(158, 160, 160), (N, N, 3)) * (0.86 + 0.20 * k[..., :1]) * (1 + 0.05 * a[..., None])
    c = campur(c, warna(196, 196, 190), halus(0.8, 2.2, spektral(rng, 1.8, lo=3)) * 0.45)
    f = urut(spektral(rng, 1.9, lo=2) + 0.6 * spektral(rng, 1.1, lo=20))
    t = spektral(rng, 3.4, lo=1, hi=8) * 0.0002 + spektral(rng, 1.1, lo=50) * 0.000008
    nx, ny = normal(t, 1.0)
    return c, f, nx, ny, np.clip(0.44 + 0.16 * k[..., 1] + 0.06 * a, 0, 1), np.full((N, N), 1.0)


def besi(rng):
    a = spektral(rng, 1.8, lo=2)
    c = campur(np.broadcast_to(warna(52, 48, 46), (N, N, 3)), warna(98, 60, 40), halus(0.3, 1.8, a + 0.5 * spektral(rng, 1.0, lo=20)))
    t = spektral(rng, 1.5, lo=10) * 0.00010 + a * 0.00012
    nx, ny = normal(t, 1.0)
    return c, urut(a), nx, ny, np.clip(0.62 + 0.08 * a, 0, 1), rongga(t, 5)


def kertas(rng):
    g = spektral(rng, 0.6, 1.0, 0.004, lo=8)
    c = np.broadcast_to(warna(206, 192, 160), (N, N, 3)) * (1 + 0.07 * g + 0.03 * spektral(rng, 2.0))[..., None]
    nx, ny = normal(g * 0.00006, 0.5)
    return c, urut(g), nx, ny, np.full((N, N), 0.9), np.clip(0.8 + 0.12 * g, 0, 1)


def karet(rng):
    a = spektral(rng, 1.8, lo=2)
    c = campur(np.broadcast_to(warna(36, 36, 37), (N, N, 3)), warna(112, 100, 84), halus(0.4, 2.2, a) * 0.5)
    t = spektral(rng, 1.2, lo=20) * 0.00006
    nx, ny = normal(t, 0.5)
    return c, urut(a), nx, ny, np.clip(0.86 + 0.04 * a, 0, 1), np.full((N, N), 1.0)


def kulit_alur(rng):
    """Kulit pohon beralur dalam, alur sejajar y (batang)."""
    y, x = np.mgrid[0:N, 0:N] / N
    w = spektral(rng, 2.6, 0.5, 1.0, lo=2)
    a = np.abs(spektral(rng, 3.6, 0.20, 1.0, lo=1.3))
    b = np.abs(spektral(rng, 3.2, 0.26, 1.0, lo=4.0))
    alur = np.clip(halus(0.0, 0.75, a) * (0.55 + 0.45 * halus(0.0, 0.7, b)), 0, 1)
    potong = halus(0.0, 0.35, np.abs(spektral(rng, 3.4, 1.0, 0.45, lo=4)))
    t = alur * 0.018 * (0.7 + 0.3 * potong) + spektral(rng, 1.7, 0.5, 1, lo=12) * 0.0009
    c = campur(np.broadcast_to(warna(52, 42, 34), (N, N, 3)), warna(142, 126, 108), halus(0.15, 1.0, alur * (0.8 + 0.2 * potong)))
    c = campur(c, warna(120, 126, 92), halus(0.9, 2.2, w) * 0.35)
    c = c * (1 + 0.09 * spektral(rng, 1.3, lo=15)[..., None])
    nx, ny = normal(buram(t, 0.8), 1.0)
    return c, urut(w), nx, ny, np.full((N, N), 0.93), np.clip(0.25 + 0.75 * alur, 0, 1)


def kulit_halus(rng):
    a = spektral(rng, 2.4, 1, 0.4, lo=1)
    garis = halus(1.5, 2.3, spektral(rng, 1.8, 1.0, 0.10, lo=6))
    c = np.broadcast_to(warna(168, 162, 150), (N, N, 3)) * (1 + 0.09 * a)[..., None]
    c = campur(c, warna(66, 58, 50), garis * 0.8)
    t = -garis * 0.0016 + a * 0.0007 + spektral(rng, 1.5, lo=15) * 0.0002
    nx, ny = normal(buram(t, 0.7), 1.0)
    return c, urut(a), nx, ny, np.clip(0.8 + 0.04 * a, 0, 1), np.clip(rongga(t, 6) - 0.3 * garis, 0, 1)


def cat_mobil(rng):
    c, f, nx, ny, ks, ro = seng_cat(rng)
    t = spektral(rng, 3.8, lo=1, hi=6) * 0.00022
    nx, ny = normal(t, 2.0)
    return c, f, nx, ny, ks, ro


def satu(nama):
    k = LAPIS[nama][0]
    c, f, nx, ny, ks, ro = globals()[nama](lem(100 + k))
    q = lambda x: (np.clip(np.asarray(x, np.float32), 0, 1) * 255 + 0.5).astype(np.uint8)
    return k, np.dstack([q(c), q(f)]), np.dstack([q(nx), q(ny), q(ks), q(ro)])


def main(keluar):
    from PIL import Image
    os.makedirs(keluar, exist_ok=True)
    A = np.zeros((4 * N, 4 * N, 4), np.uint8)
    B = np.zeros_like(A)
    with ProcessPoolExecutor(4) as ex:
        for k, a, b in ex.map(satu, LAPIS):
            j, i = divmod(k, 4)
            A[j * N:(j + 1) * N, i * N:(i + 1) * N] = a
            B[j * N:(j + 1) * N, i * N:(i + 1) * N] = b
    Image.fromarray(A).save(os.path.join(keluar, "T_Bahan_Dasar.webp"), quality=95, method=4, exact=True)
    Image.fromarray(B).save(os.path.join(keluar, "T_Bahan_Rinci.webp"), quality=96, method=4, exact=True)
    Image.fromarray(A[..., :3]).resize((1600, 1600), 3).save(os.path.join(keluar, "lihat_dasar.jpg"))
    # pratinjau berbayang: warna x cahaya miring dari normal
    n = B[..., :2] / 127.5 - 1
    s = np.clip(0.62 + 0.9 * n[..., 0] * -0.6 + 0.9 * n[..., 1] * 0.6, 0, 1.6)[..., None] * (B[..., 3:] / 255 * 0.7 + 0.3)
    Image.fromarray(np.clip(A[..., :3] * s * 1.3, 0, 255).astype(np.uint8)).resize((1600, 1600), 3).save(os.path.join(keluar, "lihat_bayang.jpg"), quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
