"""Papan nomor lahan di sudut petak: tiang kayu tertanam, papan bercat berbingkai, dua sekrup, tutup tiang seng. Muka papan menghadap +z; tulisannya dari game."""
import math

from rangka import Model, Rangka

NAMA = "PapanLot"
AREA_LOD = (0.0, 0.0, 0.01)
KAYU = (168, 128, 88)
MIRING = 0.16


def buat():
    m = Model(97)
    m.aus = 0.14
    r = Rangka((0, 0, 0), (1, 0, 0), (0, 1, 0))
    m.kotak(r, (0, 0.52, -0.045), (0.070, 1.24, 0.070), "kayu_lantai", KAYU, b=0.006, serat=1)
    m.kotak(r, (0, 1.147, -0.045), (0.084, 0.012, 0.084), "galvanis", (188, 186, 180), b=0.003)
    p = Rangka((0, 0.86, 0.012), (1, 0, 0), (0, math.cos(MIRING), -math.sin(MIRING)))
    m.kotak(p, (0, 0, 0), (0.520, 0.330, 0.016), "seng_cat", (34, 66, 50), b=0.002)
    for y in (-1, 1):
        m.kotak(p, (0, y * 0.170, 0.002), (0.560, 0.030, 0.028), "kayu_lantai", KAYU, b=0.004, serat=0)
    for x in (-1, 1):
        m.kotak(p, (x * 0.265, 0, 0.002), (0.030, 0.312, 0.028), "kayu_lantai", KAYU, b=0.004, serat=1)
    for y in (-0.06, 0.06):
        m.bubut(Rangka(p((0, y, 0.008)), p.R[:, 0], p.R[:, 2]), [(0.007, 0), (0.006, 0.0022), (0.0005, 0.003)], 10, "galvanis", (170, 164, 150))
    return m


def kotoran(X, n, q):
    import numpy as np
    return 0.75 * np.exp(-np.maximum(X[:, 1], 0) / 0.16) + 0.06
