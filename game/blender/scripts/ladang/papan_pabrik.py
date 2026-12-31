"""Papan nama di atas pintu gulung pabrik: lembar seng 6,4 x 1,6 m berbingkai, empat jepitan dinding, tiga lampu leher angsa. Muka menghadap +z, dinding di z = 0, pusat papan di titik asal."""
import math

import numpy as np

from rangka import Model, Rangka

NAMA = "PapanPabrik"
AREA_LOD = (0.0, 0.0, 0.02)
W, H = 6.4, 1.6


def buat():
    m = Model(131)
    m.aus = 0.10
    r = Rangka((0, 0, 0.10), (1, 0, 0), (0, 1, 0))
    m.kotak(r, (0, 0, 0), (W, H, 0.030), "seng_cat", (30, 58, 70), b=0.004)
    for y in (-1, 1):
        m.kotak(r, (0, y * H / 2, 0.004), (W + 0.10, 0.060, 0.070), "galvanis", (150, 150, 146), b=0.006)
    for x in (-1, 1):
        m.kotak(r, (x * W / 2, 0, 0.004), (0.060, H - 0.05, 0.070), "galvanis", (150, 150, 146), b=0.006)
        for y in (-0.55, 0.55):
            m.kotak(Rangka((0, 0, 0), (1, 0, 0), (0, 1, 0)), (x * (W / 2 - 0.35), y, 0.045), (0.12, 0.08, 0.09), "besi", (120, 116, 110), b=0.004)
    for x in (-2.1, 0.0, 2.1):                                                        # lampu: pipa melengkung dari dinding, kap kerucut menghadap papan
        t = np.linspace(0, 1, 18)
        p = np.stack([np.full(18, x), H / 2 + 0.10 + 0.42 * np.sin(t * math.pi * 0.80), 0.02 + 0.86 * t], 1)
        m.sapu(p, 0.017, 10, "seng_cat", (40, 44, 46))
        m.bubut(Rangka((x, H / 2 + 0.10, 0.012), (1, 0, 0), (0, 0, 1)), [(0.055, 0), (0.052, 0.014), (0.018, 0.022)], 16, "seng_cat", (40, 44, 46))
        e = p[-1]
        q = Rangka(e, (1, 0, 0), (0, -0.90, -0.44))
        m.bubut(q, [(0.020, -0.03), (0.034, 0.0), (0.060, 0.03), (0.165, 0.13), (0.170, 0.135), (0.160, 0.135), (0.052, 0.034)], 24, "seng_cat", (40, 44, 46))
        m.bubut(q, [(0.001, 0.060), (0.034, 0.066), (0.044, 0.090), (0.032, 0.118), (0.001, 0.126)], 14, "seng_cat", (250, 236, 205))
    return m


def kotoran(X, n, q):
    return 0.25 * np.clip(0.5 - X[:, 1] / H, 0, 1) + 0.06
