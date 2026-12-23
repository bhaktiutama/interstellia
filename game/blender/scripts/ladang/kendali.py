"""Kotak kendali irigasi lapangan (terminal upgrade): lemari baja bercat abu 60 x 80 x 25 cm di dua tiang galvanis, pelindung matahari,
layar, tombol, lampu tanda, kunci, antena, dan pipa kabel yang masuk tanah. Muka depan = +z, asal di tanah."""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka

NAMA = "Kendali"
CAT = (176, 178, 174)
LAYAR = (0.0, 1.34, 0.136, 0.235, 0.150)                  # pusat x, y, z, lebar, tinggi (dipakai terminal.gd)


def buat():
    m = Model(71)
    m.aus = 0.10
    m.kotak(DUNIA, (0, 0.0, 0), (0.95, 0.20, 0.55), "beton", (230, 226, 218), b=0.014, tanpa="y")
    # dua tiang siku dengan pelat dasar dan baut jangkar
    for s in (-1, 1):
        m.kotak(DUNIA, (s * 0.24, 0.93, -0.155), (0.041, 1.68, 0.041), "galvanis", (255, 255, 255), b=0.003, serat=1)
        m.kotak(DUNIA, (s * 0.24, 0.104, -0.155), (0.13, 0.008, 0.13), "galvanis", (255, 255, 255), b=0.002)
        for a in (-1, 1):
            for b in (-1, 1):
                m.bubut(Rangka((s * 0.24 + a * 0.048, 0.106, -0.155 + b * 0.048)), [(0.010, 0), (0.010, 0.009), (0.006, 0.010), (0.006, 0.024), (0.0, 0.025)], 6, "galvanis", (240, 240, 240))
        m.kotak(DUNIA, (s * 0.24, 1.777, -0.155), (0.046, 0.012, 0.046), "karet", (160, 160, 162), b=0.003)
    for y in (0.93, 1.61):
        m.kotak(DUNIA, (0, y, -0.128), (0.62, 0.041, 0.021), "galvanis", (255, 255, 255), b=0.002)
    # lemari: badan, bibir talang, pintu dengan tepi terlipat
    y0, h = 1.27, 0.80
    m.kotak(DUNIA, (0, y0, -0.005), (0.60, h, 0.21), "seng_cat", CAT, b=0.007, serat=1)
    m.kotak(DUNIA, (0, y0, 0.108), (0.575, h - 0.025, 0.012), "karet", (150, 150, 152), b=0.002, serat=1)
    r = Rangka((0, y0, 0.122))
    m.kotak(r, (0, 0, 0), (0.60, h, 0.018), "seng_cat", CAT, b=0.006, serat=1, tanpa="z")
    # atap miring pelindung hujan dan matahari
    q = Rangka((0, y0 + h / 2 + 0.035, 0.03), (1, 0, 0), (0, math.cos(0.16), -math.sin(0.16)))
    q = Rangka((0, y0 + h / 2 + 0.045, 0.045), (1, 0, 0), (0, math.cos(0.18), math.sin(0.18)))
    m.kotak(q, (0, 0, 0), (0.68, 0.0045, 0.40), "seng_cat", CAT, b=0.0015)
    m.kotak(q, (0, -0.016, 0.199), (0.68, 0.034, 0.0045), "seng_cat", CAT, b=0.0015)
    for s in (-1, 1):
        m.kotak(q, (s * 0.338, -0.016, 0), (0.0045, 0.034, 0.40), "seng_cat", CAT, b=0.0015, serat=2)
        m.kotak(DUNIA, (s * 0.20, y0 + h / 2 + 0.018, -0.02), (0.03, 0.045, 0.12), "seng_cat", CAT, b=0.003)
    # engsel, kait kunci putar
    for y in (-0.29, 0.0, 0.29):
        m.sapu([(-0.306, y0 + y - 0.035, 0.118), (-0.306, y0 + y + 0.035, 0.118)], 0.0075, 10, "galvanis", (230, 230, 230), tutup=True)
    for y in (-0.27, 0.27):
        k = Rangka((0.255, y0 + y, 0.131), (1, 0, 0), (0, 0, 1))
        m.bubut(k, [(0.0165, 0), (0.0165, 0.005), (0.014, 0.008), (0.0, 0.008)], 20, "krom", (255, 255, 255), serat="u")
        m.kotak(Rangka((0.255, y0 + y, 0.140), (1, 0, 0)), (0, 0, 0), (0.007, 0.022, 0.006), "krom", (255, 255, 255), b=0.0015)
    # pelat depan, bingkai layar menonjol, tudung silau
    m.aus = 0.05
    cx, cy, cz, w, t = LAYAR
    m.kotak(DUNIA, (cx, cy + 0.0, 0.1325), (w + 0.075, t + 0.075, 0.007), "cat_mobil", (38, 40, 43), b=0.003)
    for (px, py, ux, uy) in ((0, (t + 0.022) / 2, w + 0.044, 0.022), (0, -(t + 0.022) / 2, w + 0.044, 0.022), ((w + 0.022) / 2, 0, 0.022, t), (-(w + 0.022) / 2, 0, 0.022, t)):
        m.kotak(DUNIA, (cx + px, cy + py, 0.139), (ux, uy, 0.013), "cat_mobil", (52, 54, 57), b=0.004, tanpa="z")
    m.kotak(Rangka((cx, cy + t / 2 + 0.040, 0.165), (1, 0, 0), (0, math.cos(0.25), math.sin(0.25))), (0, 0, 0), (w + 0.09, 0.003, 0.075), "seng_cat", CAT, b=0.001)
    for s in (-1, 1):
        m.kotak(DUNIA, (cx + s * (w / 2 + 0.045), cy + 0.055, 0.158), (0.003, 0.13, 0.055), "seng_cat", CAT, b=0.001, serat=1)
    # deret tombol dan lampu di pelat aluminium
    m.kotak(DUNIA, (0, 1.105, 0.1325), (0.40, 0.120, 0.004), "galvanis", (255, 255, 255), b=0.0015)
    for i, (warna, jenis) in enumerate([((60, 200, 90), "lampu"), ((230, 170, 40), "lampu"), ((40, 130, 60), "tekan"), ((44, 46, 50), "putar"), ((190, 28, 20), "henti")]):
        x = -0.155 + i * 0.0775
        k = Rangka((x, 1.105, 0.1345), (1, 0, 0), (0, 0, 1))
        m.bubut(k, [(0.0160, 0), (0.0160, 0.006), (0.0135, 0.008)], 24, "krom", (255, 255, 255), serat="u")
        if jenis == "lampu":
            m.bubut(k, [(0.0125, 0.006), (0.0125, 0.015), (0.009, 0.020), (0.0, 0.021)], 20, "lampu", tuple(int(v * (0.9 if i == 0 else 0.35)) for v in warna), serat="u")
        elif jenis == "tekan":
            m.bubut(k, [(0.0125, 0.004), (0.0125, 0.012), (0.0112, 0.0135), (0.0, 0.013)], 20, "cat_mobil", warna, serat="u")
        elif jenis == "putar":
            m.bubut(k, [(0.0125, 0.004), (0.0125, 0.010), (0.0, 0.011)], 20, "cat_mobil", warna, serat="u")
            m.kotak(Rangka((x, 1.105, 0.153), (math.cos(0.7), math.sin(0.7), 0)), (0, 0, 0), (0.007, 0.024, 0.014), "cat_mobil", warna, b=0.002)
        else:
            m.bubut(k, [(0.011, 0.004), (0.011, 0.016), (0.019, 0.019), (0.020, 0.026), (0.016, 0.033), (0.0, 0.035)], 24, "cat_mobil", warna, serat="u")
            m.bubut(k, [(0.028, -0.0005), (0.028, 0.0012), (0.016, 0.0013)], 28, "cat_mobil", (214, 168, 30), serat="u")
    # kisi udara di sisi, pelat data, gembok pipa kabel
    m.lod = 0
    for s in (-1, 1):
        for i in range(7):
            q = Rangka((s * 0.303, 1.00 + i * 0.020, -0.01), (0, 0, -s), (s * 0.5, 0.86, 0))
            m.kotak(q, (0, 0, 0), (0.12, 0.016, 0.0016), "seng_cat", CAT, b=0.0005)
    m.kotak(DUNIA, (0.0, 0.945, 0.1325), (0.115, 0.055, 0.0012), "galvanis", (255, 255, 255), b=0.0004)
    m.lod = None
    for i, x in enumerate((-0.17, -0.09, 0.02)):
        rr = (0.0165, 0.0135, 0.0165)[i]
        m.bubut(Rangka((x, 0.835, -0.02)), [(rr + 0.012, 0.0), (rr + 0.012, 0.018), (rr + 0.004, 0.022), (rr + 0.004, 0.036)], 8, "galvanis", (240, 240, 240), serat="u")
        J = [(x, 0.84, -0.02), (x, 0.40, -0.02), (x + 0.01 * i, 0.30, -0.02), (x + 0.012 * i, 0.05, -0.02)]
        m.sapu(np.array(J), rr, 12, "galvanis" if i < 2 else "karet", (255, 255, 255) if i < 2 else (165, 165, 168))
        m.bubut(Rangka((x + 0.01 * i, 0.34, -0.02)), [(rr + 0.001, 0), (rr + 0.006, 0.004), (rr + 0.006, 0.034), (rr + 0.001, 0.038)], 12, "galvanis", (240, 240, 240), serat="u")
    # antena batang di puncak tiang
    m.bubut(Rangka((0.24, 1.783, -0.155)), [(0.016, 0), (0.016, 0.03), (0.010, 0.036), (0.0075, 0.06), (0.0060, 0.46), (0.0, 0.463)], 10, "karet", (170, 170, 172))
    return m


def kotoran(X, n, q):
    y = X[:, 1]
    g = 0.8 * np.exp(-np.maximum(y - 0.05, 0) / 0.18) + 0.06 + 0.10 * (n[1] > 0.7)
    if abs(n[2]) > 0.7:
        g = g + 0.20 * np.clip(np.sin(X[:, 0] * 71) * np.sin(X[:, 0] * 23 + 1), 0, 1) * np.exp(-np.maximum(1.66 - y, 0) / 0.35)
    return g
