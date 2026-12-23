"""Bahan kota, dihitung dari nol (tanpa foto) dan bersambung di keempat sisi.

python -I tekstur_kota.py <folder>

T_Kota_Dasar.webp   4 x 2 petak 1024: RGB = pengali warna (sRGB 188 = 1,0; warna sebenarnya milik tiap bangunan), A = nat atau celah
T_Kota_Rinci.webp   RG = normal, B = kekasaran, A = rongga
Nomor petak dan ukuran ubin ada di LAPIS (dipakai fasad.gdshaderinc).
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "distrik_cooper"))
from tekstur import N, buram, campur, halus, normal, rongga, spektral, urut, warna  # noqa

# nama: (nomor, lebar ubin, tinggi ubin) dalam meter
LAPIS = {"bata": (0, 2.127, 2.032), "gamping": (1, 2.2, 2.2), "plester": (2, 3.0, 3.0), "logam": (3, 1.0, 1.0),
         "atap": (4, 2.0, 2.0), "trotoar": (5, 3.048, 3.048), "granit": (6, 1.5, 1.5), "terakota": (7, 2.4, 2.4)}
P = 188 / 255.0
XY = np.mgrid[0:N, 0:N] / N


def abu(x):
    return np.repeat(np.clip(x, 0, 2)[..., None], 3, 2) * P


def kisi(rng, kol, bar, W, H, geser=0.5, goyang=0.0008):
    y, x = XY
    by = (y + spektral(rng, 3.4, lo=4) * goyang) * bar
    j = np.floor(by).astype(int) % bar
    bx = (x + spektral(rng, 3.4, lo=4) * goyang) * kol + geser * (j % 2)
    i = np.floor(bx).astype(int) % kol
    u, v = bx % 1, by % 1
    return i, j, np.minimum(u, 1 - u) * W / kol, np.minimum(v, 1 - v) * H / bar, u, v


def bata(rng):
    kol, bar, W, H = 10, 30, 2.127, 2.032                    # bata standar 203 x 57 mm, nat 9,5 mm, 3 lapis = 203 mm
    i, j, ex, ey, u, v = kisi(rng, kol, bar, W, H)
    a = rng.random((bar, kol, 5))[j, i]
    kasar = spektral(rng, 1.5, lo=4)
    halus2 = spektral(rng, 1.1, lo=30)
    d = np.minimum(ex, ey) - 0.0047 - (a[..., 3] - 0.5) * 0.0018 + spektral(rng, 2.6, lo=12) * 0.0005
    isi = halus(-0.0008, 0.0022, d)
    lubang = halus(1.8, 2.7, spektral(rng, 1.0, lo=30))
    gosong = (a[..., 0] < 0.10) * 0.34 * (0.6 + 0.8 * a[..., 1])       # bata tua hasil bakar lebih matang
    nada = 0.94 + 0.20 * (a[..., 1] - 0.5) - gosong + 0.12 * (a[..., 0] > 0.93)
    c = nada * (1 + 0.05 * kasar + 0.03 * halus2) * (1 - 0.35 * lubang)
    rgb = abu(c)
    rgb = rgb * (1 + (a[..., 2:3] - 0.5) * np.array([0.02, 0.10, 0.12]))
    m = 0.92 * (1 + 0.07 * spektral(rng, 1.4, lo=8) + 0.05 * halus2)
    rgb = campur(abu(m), rgb, isi)
    miring = (u - 0.5) * (a[..., 4] - 0.5) * 0.0016 + (v - 0.5) * (a[..., 2] - 0.5) * 0.0010
    t = isi * (0.0042 + (a[..., 2] - 0.5) * 0.0016 + miring) + kasar * 0.00020 * (0.4 + 0.6 * isi) - lubang * isi * 0.0011 + halus2 * 0.00013
    return rgb, 1 - isi, t, W, np.clip(0.87 + 0.04 * kasar + 0.05 * (1 - isi), 0, 1), np.clip(rongga(t, 9) * (0.5 + 0.5 * isi), 0, 1)


def gamping(rng):
    i, j, ex, ey, u, v = kisi(rng, 2, 4, 2.2, 2.2, goyang=0.0002)      # balok 1,10 x 0,55 m
    a = rng.random((4, 2, 4))[j, i]
    d = np.minimum(ex, ey) - 0.0032
    isi = halus(-0.0006, 0.0028, d)
    awan = spektral(rng, 2.6, lo=1)
    lapis = spektral(rng, 1.8, 1.0, 0.16, lo=3)                        # lapisan sedimen mendatar
    pori = halus(1.9, 2.9, spektral(rng, 0.9, 1.0, 0.45, lo=24))
    c = (0.95 + 0.10 * (a[..., 0] - 0.5)) * (1 + 0.030 * awan + 0.022 * lapis + 0.018 * spektral(rng, 0.8, lo=40)) * (1 - 0.30 * pori)
    rgb = abu(c) * (1 + (a[..., 1:2] - 0.5) * np.array([0.0, 0.03, 0.09]))
    rgb = campur(abu(0.70 + 0.05 * awan), rgb, isi)
    alur = np.sin(XY[1] * 2 * np.pi * 300 + 2.0 * spektral(rng, 2.0, lo=3)) * 0.00005 * (a[..., 2] > 0.4)
    t = isi * 0.0050 + lapis * 0.00022 + spektral(rng, 1.5, lo=10) * 0.00016 - pori * 0.0009 + alur
    return rgb, 1 - isi, t, 2.2, np.clip(0.80 + 0.03 * awan + 0.08 * pori, 0, 1), np.clip(rongga(t, 9) * (0.45 + 0.55 * isi), 0, 1)


def plester(rng):
    awan = spektral(rng, 2.8, lo=1)
    butir = spektral(rng, 0.9, lo=60)
    r = (1 - halus(0.003, 0.010, np.abs(spektral(rng, 2.6, lo=2)))) * halus(1.0, 1.7, spektral(rng, 3.0, lo=1))
    rgb = abu((0.97 + 0.035 * awan + 0.035 * butir) * (1 - 0.45 * r))
    t = spektral(rng, 2.4, lo=3) * 0.0004 + butir * 0.00026 - r * 0.0012
    return rgb, r, t, 3.0, np.clip(0.88 + 0.03 * butir, 0, 1), np.clip(rongga(t, 6) - 0.3 * r, 0, 1)


def logam(rng):
    awan = spektral(rng, 2.2, lo=1)
    kelupas = urut(spektral(rng, 1.9, lo=3) + 0.5 * spektral(rng, 1.1, lo=25))
    rgb = abu(0.97 + 0.03 * awan + 0.02 * spektral(rng, 0.9, lo=40))
    t = spektral(rng, 3.6, lo=1, hi=8) * 0.00016 + spektral(rng, 1.4, 1, 0.12, lo=20) * 0.000022
    return rgb, kelupas, t, 1.0, np.clip(0.44 + 0.06 * awan, 0, 1), np.full((N, N), 1.0)


def atap(rng):
    from scipy.spatial import cKDTree
    n = 9000
    p = rng.random((n, 2))
    q = np.concatenate([p + [a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)])
    y, x = XY
    d, ii = cKDTree(q).query(np.stack([x, y], -1).reshape(-1, 2))
    k = rng.random((n, 3))[ii % n].reshape(N, N, 3)
    r = (0.0034 + 0.0040 * k[..., 0])
    t = np.sqrt(np.clip(1 - (d.reshape(N, N) / r) ** 2, 0, 1)) * r * 2.0
    ada = k[..., 1] < 0.86
    t = t * ada
    awan = spektral(rng, 2.4, lo=1)
    rgb = abu(np.where(t > 0, 0.62 + 0.55 * k[..., 2], 0.30) * (1 + 0.10 * awan))
    return rgb, (t <= 0) * 1.0, buram(t, 0.6) * 0.6, 2.0, np.clip(0.93 + 0.02 * awan, 0, 1), np.clip(0.45 + 0.75 * t / 0.012, 0, 1)


def trotoar(rng):
    i, j, ex, ey, u, v = kisi(rng, 2, 2, 3.048, 3.048, geser=0.0, goyang=0.0003)  # lempeng 5 kaki (1,524 m)
    a = rng.random((2, 2, 4))[j, i]
    d = np.minimum(ex, ey)
    isi = halus(0.0035, 0.0075, d)
    bingkai = halus(0.050, 0.056, d)                                   # tepi licin bekas sendok nat
    awan = spektral(rng, 2.5, lo=1)
    butir = spektral(rng, 0.8, lo=70)
    sapu = np.where(a[..., 0] > 0.5, spektral(rng, 1.2, 1.0, 0.02, lo=8), spektral(rng, 1.2, 0.02, 1.0, lo=8))
    permen = np.zeros((N, N))
    y, x = XY
    for _ in range(46):                                                # bekas permen karet terinjak
        cx, cy = rng.random(2)
        rr = rng.uniform(0.0035, 0.0085)
        dx, dy = (x - cx + 0.5) % 1 - 0.5, (y - cy + 0.5) % 1 - 0.5
        permen = np.maximum(permen, (1 - halus(rr * 0.8, rr * 1.1, np.hypot(dx * rng.uniform(0.8, 1.2), dy) + 0.0006 * awan)) * rng.uniform(0.35, 1.0))
    r = (1 - halus(0.002, 0.008, np.abs(spektral(rng, 2.7, lo=1.5)))) * halus(1.1, 1.7, spektral(rng, 3.2, lo=1))
    kerikil = halus(1.7, 2.6, spektral(rng, 0.9, lo=45))
    c = (0.90 + 0.12 * (a[..., 1] - 0.5)) * (1 + 0.055 * awan + 0.035 * butir + 0.012 * sapu * bingkai)
    c = c * (1 - 0.18 * kerikil) * (1 - 0.42 * permen) * (1 - 0.6 * r) * (1 + 0.05 * (1 - bingkai))
    rgb = campur(abu(0.30 + 0.03 * awan), abu(c), isi)
    t = isi * 0.006 + sapu * 0.00016 * bingkai + butir * 0.00016 - r * 0.0022 - kerikil * 0.0005 + permen * 0.0010
    ks = np.clip(0.86 + 0.03 * butir - 0.10 * (1 - bingkai) - 0.16 * permen, 0, 1)
    return rgb, 1 - isi, t, 3.048, ks, np.clip(rongga(t, 8) * (0.35 + 0.65 * isi) - 0.3 * r, 0, 1)


def granit(rng):
    s = [spektral(rng, 1.0, lo=lo) for lo in (45, 60, 80)]
    gelap = halus(0.9, 1.5, s[0])
    terang = halus(0.7, 1.5, s[1])
    awan = spektral(rng, 2.4, lo=1)
    c = 0.86 * (1 + 0.05 * awan) * (1 - 0.55 * gelap) * (1 + 0.22 * terang)
    rgb = abu(c) * (1 + terang[..., None] * np.array([0.05, 0.01, -0.02]))
    t = spektral(rng, 1.9, lo=3) * 0.0010 + s[2] * 0.00012
    return rgb, gelap, t, 1.5, np.clip(0.74 - 0.12 * gelap, 0, 1), rongga(t, 6)


def terakota(rng):
    i, j, ex, ey, u, v = kisi(rng, 4, 8, 2.4, 2.4, geser=0.0, goyang=0.0002)  # ubin terakota 60 x 30 cm
    a = rng.random((8, 4, 4))[j, i]
    d = np.minimum(ex, ey) - 0.0025
    isi = halus(-0.0004, 0.0022, d)
    awan = spektral(rng, 2.4, lo=2)
    bintik = halus(1.6, 2.6, spektral(rng, 0.9, lo=50))
    rgb = abu((0.97 + 0.08 * (a[..., 0] - 0.5)) * (1 + 0.025 * awan) * (1 - 0.22 * bintik))
    rgb = campur(abu(0.62 + 0.04 * awan), rgb, isi)
    t = isi * (0.004 + (a[..., 1] - 0.5) * 0.001) + spektral(rng, 2.8, lo=4) * 0.0002
    return rgb, 1 - isi, t, 2.4, np.clip(0.50 + 0.05 * awan + 0.35 * (1 - isi), 0, 1), np.clip(rongga(t, 8) * (0.5 + 0.5 * isi), 0, 1)


def kerja(q):
    nama, no = q
    rgb, a, t, W, ks, ro = globals()[nama](np.random.default_rng(700 + no))
    nx, ny = normal(buram(t, 0.6), W)
    g = lambda z: (np.clip(z, 0, 1) * 255 + 0.5).astype(np.uint8)
    # nilai pengali disimpan sebagai sRGB langsung: P = 188 (linear 0,503) berarti 1,0
    return no, np.dstack([g(rgb), g(a)]), np.dstack([g(nx), g(ny), g(ks), g(ro)])


if __name__ == "__main__":
    out = sys.argv[1]
    A = np.zeros((2 * N, 4 * N, 4), np.uint8)
    B = A.copy()
    with ProcessPoolExecutor(4) as ex:
        for no, a, b in ex.map(kerja, [(k, v[0]) for k, v in LAPIS.items()]):
            y, x = no // 4 * N, no % 4 * N
            A[y:y + N, x:x + N], B[y:y + N, x:x + N] = a, b
    for n, im in (("Dasar", A), ("Rinci", B)):
        Image.fromarray(im).save(os.path.join(out, f"T_Kota_{n}.webp"), lossless=False, quality=95, alpha_quality=95, exact=True)
    s = A[..., :3].copy()
    Image.fromarray(np.vstack([s, B[..., :3]])).resize((2048, 2048), Image.LANCZOS).save("/tmp/ko/_tek.png")
