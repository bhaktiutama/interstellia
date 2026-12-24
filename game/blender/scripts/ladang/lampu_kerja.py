"""Lampu kerja ladang: kaki tiga galvanis 2,2 m dengan dua kepala LED, kabel, dan kotak saklar. Muka = +z, asal di tanah."""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka

NAMA = "LampuKerja"
AREA_LOD = (0.0, 0.00002, 0.0008)


def buat():
    m = Model(95)
    m.aus = 0.05
    m.sapu([(0, 0.62, 0), (0, 1.40, 0)], 0.019, 16, "galvanis", (240, 240, 240), tutup=True)
    m.sapu([(0, 1.30, 0), (0, 2.12, 0)], 0.014, 14, "galvanis", (240, 240, 240), tutup=True)
    for y in (0.66, 1.06, 1.385):
        m.bubut(Rangka((0, y, 0)), [(0.020, 0), (0.032, 0.004), (0.032, 0.040), (0.020, 0.044)], 18, "karet", (62, 62, 65), serat="u")
        m.bubut(Rangka((0.032, y + 0.022, 0), (0, 1, 0), (1, 0, 0)), [(0.006, 0), (0.006, 0.016), (0.015, 0.018), (0.015, 0.030), (0.0, 0.032)], 12, "karet", (200, 90, 26), serat="u")
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.3
        u = np.array([math.cos(a), 0, math.sin(a)])
        m.sapu([u * 0.030 + np.array([0, 1.08, 0]), u * 0.62 + np.array([0, 0.015, 0])], 0.012, 12, "galvanis", (235, 235, 235), tutup=True)
        m.sapu([u * 0.030 + np.array([0, 0.68, 0]), u * 0.325 + np.array([0, 0.565, 0])], 0.007, 10, "galvanis", (235, 235, 235))
        m.bubut(Rangka(u * 0.62), [(0.0, 0), (0.024, 0), (0.024, 0.030), (0.014, 0.040)], 14, "karet", (60, 60, 62), serat="u")
    m.kotak(DUNIA, (0, 2.12, 0), (0.62, 0.030, 0.030), "seng_cat", (40, 42, 45), b=0.004, serat=0)
    for s in (-1, 1):
        q = Rangka((s * 0.20, 2.205, 0.035), (math.cos(s * 0.16), 0, -math.sin(s * 0.16)), (0, math.cos(0.32), math.sin(0.32)))
        m.kotak(q, (0, 0, 0), (0.26, 0.20, 0.036), "cat_mobil", (212, 150, 26), b=0.010)
        m.kotak(q, (0, 0, 0.0185), (0.225, 0.165, 0.004), "krom", (190, 190, 195), b=0.001)
        for i in range(6):
            for j in range(4):
                m.kotak(q, (-0.0915 + 0.0366 * i, -0.0585 + 0.039 * j, 0.0215), (0.027, 0.028, 0.004), "lampu", (255, 246, 222), b=0.0012)
        for i in range(9):                                  # sirip pendingin
            m.kotak(q, (-0.10 + 0.025 * i, 0, -0.027), (0.004, 0.17, 0.020), "cat_mobil", (40, 42, 45), b=0.001, serat=1)
        for t in (-1, 1):
            m.kotak(DUNIA, (s * 0.20 + t * 0.138, 2.17, 0.02), (0.006, 0.12, 0.030), "seng_cat", (40, 42, 45), b=0.002, serat=1)
    t = np.linspace(0, 1, 24)
    m.sapu(np.stack([0.024 + 0.012 * np.sin(t * 19), 2.10 - 1.35 * t, -0.022 + 0.008 * np.cos(t * 23)], 1), 0.0050, 8, "karet", (70, 70, 72))
    m.kotak(DUNIA, (0, 0.80, -0.045), (0.085, 0.13, 0.055), "karet", (66, 66, 70), b=0.008, serat=1)
    m.kotak(DUNIA, (0, 0.82, -0.075), (0.030, 0.040, 0.010), "cat_mobil", (190, 28, 20), b=0.003)
    x = np.linspace(0, 1, 26)
    m.sapu(np.stack([0.05 + 1.25 * x, 0.72 * (1 - x) ** 5 + 0.008, -0.05 + 0.22 * np.sin(x * 7) * x], 1), 0.0060, 8, "karet", (190, 92, 30))
    return m


def kotoran(X, n, q):
    return 0.7 * np.exp(-np.maximum(X[:, 1] - 0.05, 0) / 0.2) + 0.06
