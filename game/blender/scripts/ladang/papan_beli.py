"""Papan lipat di trotoar depan toko: dua daun kayu berbingkai, engsel, rantai. Tulisan kapur di kedua muka = tekstur T_Tani.webp. Muka depan menghadap +z."""
import math

import numpy as np

from rangka import Model, Rangka

NAMA = "PapanBeli"
AREA_LOD = (0.0, 0.0, 0.01)
KAYU = (176, 126, 80)
W, H, A = 0.62, 1.02, 0.20                                                            # lebar, panjang daun, kemiringan (rad)


def buat():
    m = Model(62)
    m.aus = 0.10
    for s in (1, -1):
        r = Rangka((0, 0.012, s * (math.sin(A) * H + 0.012)), (s, 0, 0), (0, math.cos(A), -s * math.sin(A)))
        K = lambda c, u, w=KAYU, **k: m.kotak(r, c, u, "kayu_lantai", w, **k)
        for x in (-1, 1):
            K((x * (W / 2 - 0.024), H / 2, 0), (0.048, H, 0.024), b=0.004, serat=1)
        for y in (0.16, H - 0.028):
            K((0, y, 0), (W - 0.096, 0.052, 0.022), b=0.004, serat=0, tanpa="xX")
        m.kotak(r, (0, (0.186 + H - 0.054) / 2, -0.002), (W - 0.092, H - 0.054 - 0.186, 0.010), "seng_cat", (26, 34, 32), b=0.001)
        for x in (-1, 1):                                                             # engsel
            m.kotak(r, (x * 0.20, H - 0.012, 0.0135), (0.060, 0.034, 0.003), "galvanis", (190, 180, 160), b=0.001)
            for q in (-0.018, 0.018):
                m.bubut(Rangka(r((x * 0.20 + q, H - 0.014, 0.015)), r.R[:, 0], r.R[:, 2]), [(0.004, 0), (0.0036, 0.0012), (0.0005, 0.002)], 8, "galvanis", (150, 142, 128))
    for x in (-1, 1):
        m.bubut(Rangka((x * 0.20, 0.012 + H * math.cos(A) + 0.004, 0), (0, 1, 0), (1, 0, 0)), [(0.006, -0.032), (0.0065, -0.030), (0.0065, 0.030), (0.006, 0.032)], 12, "galvanis", (190, 180, 160))
    t = np.linspace(-1, 1, 25)                                                        # rantai penahan
    z = (math.sin(A) * (H - 0.30)) + 0.004
    for x in (-0.285, 0.285):
        p = np.stack([np.full(25, x), 0.30 + 0.035 * t ** 2 - 0.035, t * z], 1)
        m.sapu(p, 0.0032 * (1 + 0.35 * np.cos(np.arange(25) * math.pi)), 6, "besi", (210, 206, 200))
    return m


def kotoran(X, n, q):
    return 0.55 * np.exp(-X[:, 1] / 0.10) + 0.08
