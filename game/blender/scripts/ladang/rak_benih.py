"""Rak benih di meja kasir: kotak kayu bertingkat tiga berisi bungkus kertas, papan kepala untuk tulisan. Muka depan menghadap +z.

Gambar bungkus dan tulisannya tekstur sendiri (T_Tani.webp, tulisan_tani.py) di bidang yang dipasang hari_tani.gd; letaknya sama dengan BUNGKUS.
"""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka

NAMA = "RakBenih"
AREA_LOD = (0.0, 0.0, 0.004)
KAYU = (206, 170, 124)
LB = 0.46


def letak_bungkus():
    """(x, y, z, miring) tengah muka bungkus terdepan di tiap lajur; tiga tingkat, empat lajur."""
    return [(-0.165 + 0.11 * i, 0.088 + 0.118 * j, 0.128 - 0.082 * j, -0.20) for j in range(3) for i in range(4)]


def buat():
    m = Model(61)
    m.aus = 0.03
    K = lambda c, u, w=KAYU, **k: m.kotak(DUNIA, c, u, "kayu_lantai", w, **k)
    for s in (-1, 1):                                                                 # sisi bertingkat
        for j in range(3):
            K((s * (LB / 2 - 0.006), 0.050 + 0.118 * j * 0.5 + 0.01, 0.110 - 0.082 * j), (0.012, 0.10 + 0.118 * j + 0.02, 0.082), b=0.003, serat=1)
    for j in range(3):
        y, z = 0.012 + 0.118 * j, 0.110 - 0.082 * j
        K((0, y, z), (LB - 0.024, 0.010, 0.084), b=0.002, serat=0)
        K((0, y + 0.018, z + 0.040), (LB - 0.012, 0.046, 0.009), b=0.003, serat=0)
    K((0, 0.215, -0.096), (LB, 0.43, 0.012), b=0.004, serat=1)
    K((0, 0.468, -0.090), (LB + 0.02, 0.105, 0.016), (92, 116, 82), b=0.005, serat=0)
    # bungkus kertas, beberapa lembar di belakang yang terdepan
    m.aus = 0.0
    g = m.rng
    for (x, y, z, a) in letak_bungkus():
        n = int(g.integers(3, 6))
        for k in range(n):
            d = k * 0.0085 + (0.0 if k == 0 else g.uniform(0, 0.002))
            r = Rangka((x + (g.normal(0, 0.0015) if k else 0), y + (g.uniform(0, 0.006) if k else 0), z - 0.002 - d), (1, 0, 0), (0, math.cos(a), math.sin(a)))
            m.kotak(r, (0, 0, -0.002), (0.088, 0.122, 0.0042), "kertas", (238, 230, 208), b=0.0016, serat=1)
    return m


def kotoran(X, n, q):
    return np.full(len(X), 0.05)
