"""Tangki air polietilen 2.000 liter (garis tengah 1,22 m, tinggi 1,9 m) di atas tapak beton, dengan rangkaian selang tetes:
katup bola, saringan cakram, pengatur tekanan, pengukur, katup solenoid, lalu selang utama. Asal = tengah tapak, +x ke halaman, -z ke petak."""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka

NAMA = "Tangki"
PVC, HITAM, KUNING = (226, 226, 220), (46, 47, 50), (206, 150, 34)
POLI = (222, 226, 214)
R = 0.61


def buat():
    m = Model(61)
    m.aus = 0.10
    m.kotak(DUNIA, (0, 0.03, 0), (1.66, 0.22, 1.66), "beton", (232, 228, 220), b=0.018, tanpa="y")
    y0 = 0.14
    # badan cetak putar: enam gelang rusuk, bahu, kubah
    pr = [(0.0, y0), (R - 0.035, y0), (R - 0.008, y0 + 0.012), (R, y0 + 0.045)]
    for k in range(6):
        a = y0 + 0.10 + k * 0.215
        for t in np.linspace(0, 1, 9):
            pr.append((R - 0.014 * math.sin(math.pi * t) ** 2, a + 0.055 * t))
        pr += [(R, a + 0.09), (R, a + 0.17)]
    yb = y0 + 1.42
    for t in np.linspace(0, 1, 12):
        w = t * math.pi / 2 * 0.90
        pr.append((0.20 + (R - 0.20) * math.cos(w) ** 0.8, yb + 0.30 * math.sin(w)))
    m.aus = 0.0
    m.bubut(DUNIA, pr[1:], 64, "polietilen", POLI, serat="u")
    yt = yb + 0.30 * math.sin(math.pi / 2 * 0.90)
    m.bubut(DUNIA, [(0.255, yt - 0.03), (0.215, yt), (0.205, yt + 0.035)], 48, "polietilen", POLI, serat="u")
    # tutup ulir hitam dengan rusuk pegangan dan lubang napas
    m.bubut(DUNIA, [(0.225, yt + 0.020), (0.228, yt + 0.026), (0.228, yt + 0.070), (0.219, yt + 0.080), (0.17, yt + 0.080), (0.16, yt + 0.072), (0.02, yt + 0.076), (0.0, yt + 0.076)], 48, "karet", (150, 150, 152), serat="u")
    m.lod = 0
    for k in range(24):
        a = 2 * math.pi * k / 24
        m.kotak(Rangka((0.230 * math.cos(a), yt + 0.047, 0.230 * math.sin(a)), (math.sin(a), 0, -math.cos(a))), (0, 0, 0), (0.012, 0.036, 0.008), "karet", (150, 150, 152), b=0.002, serat=1)
    m.lod = None
    m.bubut(Rangka((0.10, yt + 0.074, 0)), [(0.022, 0), (0.022, 0.030), (0.034, 0.036), (0.034, 0.050), (0.004, 0.058)], 16, "karet", (150, 150, 152))
    # skala volume timbul, sisi halaman
    m.lod = 0
    for k in range(10):
        a = math.radians(24)
        q = Rangka((R * math.cos(a), y0 + 0.14 + k * 0.142, R * math.sin(a)), (math.sin(a), 0, -math.cos(a)))
        m.kotak(q, (0, 0, 0.001), (0.090 if k % 2 else 0.055, 0.005, 0.005), "polietilen", (190, 194, 184), b=0.0015, tanpa="z")
    m.lod = None
    # pipa isi dari pipa stasiun: naik di sisi -x, siku di atas kubah
    p = lambda *J, r=0.0243, w=PVC, n=14: m.sapu(np.array(J, float), r, n, "cat_mobil", w, tutup=True)
    siku = lambda a, b, c, r=0.05, n=6: [np.array(a) * (1 - t) ** 2 + 2 * np.array(b) * t * (1 - t) + np.array(c) * t * t for t in np.linspace(0, 1, n)]
    x = -(R + 0.075)
    p((x, 0.0, 0.18), (x, yt - 0.02, 0.18), *siku((x, yt + 0.02, 0.18), (x, yt + 0.09, 0.18), (x + 0.07, yt + 0.09, 0.18))[1:], (-0.30, yt + 0.09, 0.18), *siku((-0.27, yt + 0.09, 0.18), (-0.20, yt + 0.09, 0.18), (-0.20, yt + 0.02, 0.18))[1:], (-0.20, yt - 0.12, 0.18))
    for y in (0.62, 1.30):
        m.kotak(DUNIA, (x + 0.035, y, 0.18), (0.11, 0.03, 0.065), "galvanis", (255, 255, 255), b=0.003)
    # keluaran bawah, searah -z: sambungan sekat, katup bola, saringan cakram, pengatur, solenoid
    yk = y0 + 0.115
    X = 0.30
    zs = -math.sqrt(R * R - X * X)
    r = Rangka((X, yk, zs + 0.02), (1, 0, 0), (0, 0, -1))              # sumbu putar ke -z
    m.bubut(r, [(0.052, 0.0), (0.052, 0.014), (0.046, 0.020), (0.046, 0.034)], 8, "karet", (170, 170, 172), serat="u")
    p((X, yk, zs), (X, yk, zs - 0.52))
    for z in (0.075, 0.135, 0.255, 0.42, 0.50):                           # soket perekat
        m.bubut(r.geser((0, z, 0)), [(0.0243, 0), (0.0305, 0.002), (0.0305, 0.030), (0.0243, 0.032)], 16, "cat_mobil", PVC, serat="u")
    z = zs - 0.10
    m.bubut(r.geser((0, 0.100, 0)), [(0.028, 0), (0.040, 0.008), (0.040, 0.050), (0.028, 0.058)], 18, "cat_mobil", (188, 190, 188), serat="u")
    m.sapu([(X, yk + 0.036, z - 0.01), (X, yk + 0.062, z - 0.01)], 0.010, 10, "cat_mobil", (188, 190, 188))
    m.kotak(DUNIA, (X, yk + 0.068, z - 0.01), (0.022, 0.014, 0.130), "cat_mobil", (188, 40, 26), b=0.005)
    # saringan cakram: badan miring 45 derajat dengan cincin pengunci
    a = math.radians(38)
    s = Rangka((X, yk - 0.01, z - 0.115), (1, 0, 0), (0, -math.sin(a) * 1.0, -math.cos(a)))
    s = Rangka((X, yk - 0.005, z - 0.105), (1, 0, 0), (0, math.sin(a), -math.cos(a)))
    m.bubut(s, [(0.030, -0.02), (0.048, 0.0), (0.052, 0.02), (0.052, 0.055), (0.060, 0.058), (0.060, 0.082), (0.052, 0.086), (0.050, 0.19), (0.042, 0.205), (0.014, 0.21), (0.014, 0.225), (0.0, 0.226)], 24, "karet", (190, 190, 194), serat="u")
    m.lod = 0
    for k in range(12):
        w = 2 * math.pi * k / 12
        m.kotak(Rangka(s((0.061 * math.cos(w), 0.070, 0.061 * math.sin(w))), s.R @ np.array([math.sin(w), 0, -math.cos(w)]), s.R @ np.array([0, 1.0, 0])), (0, 0, 0), (0.008, 0.022, 0.006), "karet", (190, 190, 194), b=0.0015)
    m.lod = None
    # pengatur tekanan dan pengukur
    m.bubut(r.geser((0, 0.300, 0)), [(0.028, 0), (0.036, 0.006), (0.036, 0.030), (0.043, 0.034), (0.043, 0.070), (0.034, 0.076), (0.028, 0.090)], 18, "karet", (160, 160, 164), serat="u")
    zg = zs + 0.02 - 0.41
    m.sapu([(X, yk + 0.02, zg), (X, yk + 0.075, zg)], 0.007, 8, "galvanis", (222, 180, 96))
    g = Rangka((X - 0.0, yk + 0.108, zg), (0, 0, -1), (0, 1, 0))
    g2 = Rangka(g((0, 0, 0)), g.R[:, 0], g.R[:, 2])                       # muka jam menghadap +x (halaman)
    g2 = Rangka((X, yk + 0.108, zg), (0, 0, 1), (1, 0, 0))
    m.bubut(g2, [(0.030, -0.014), (0.034, -0.010), (0.034, 0.012), (0.031, 0.015), (0.029, 0.013)], 24, "krom", (255, 255, 255), serat="u")
    m.bubut(g2, [(0.0295, 0.011), (0.0, 0.0112)], 24, "kertas", (255, 255, 252), serat="u")
    m.kotak(Rangka((X + 0.0118, yk + 0.108, zg), (0, 0, -1), (0, 0.8, -0.6)), (0, 0.007, 0), (0.002, 0.024, 0.0012), "cat_mobil", (150, 24, 18), b=0.0003)
    # katup solenoid: badan globe, tutup membran bersekrup, kumparan, kabel ke kotak kendali
    zv = zs + 0.02 - 0.535
    m.bubut(r.geser((0, 0.480, 0)), [(0.028, 0), (0.038, 0.012), (0.044, 0.03), (0.044, 0.08), (0.038, 0.098), (0.028, 0.11)], 18, "karet", (176, 176, 180), serat="u")
    v = Rangka((X, yk + 0.018, zv))
    m.bubut(v, [(0.040, 0), (0.054, 0.012), (0.054, 0.030), (0.046, 0.036), (0.030, 0.050), (0.022, 0.052)], 20, "karet", (176, 176, 180), serat="u")
    m.bubut(v, [(0.021, 0.050), (0.021, 0.098), (0.016, 0.104), (0.0, 0.105)], 16, "karet", (140, 140, 142), serat="u")
    m.lod = 0
    for k in range(6):
        w = 2 * math.pi * k / 6
        m.bubut(Rangka(v((0.047 * math.cos(w), 0.034, 0.047 * math.sin(w)))), [(0.0045, 0), (0.0045, 0.004), (0.0, 0.0046)], 6, "galvanis", (255, 255, 255))
    m.lod = None
    kb = [v((0.015, 0.085, 0.012)), v((0.05, 0.09, 0.03)), v((0.085, 0.02, 0.05)), v((0.09, -0.10, 0.06)), v((0.12, -0.255, 0.07)), v((0.34, -0.272, 0.04))]
    from scipy.interpolate import PchipInterpolator
    m.sapu(PchipInterpolator(range(len(kb)), np.array(kb))(np.linspace(0, len(kb) - 1, 34)), 0.0042, 6, "karet", (150, 150, 152))
    # siku turun ke selang utama di tanah
    p((X, yk, zs - 0.50), *siku((X, yk, zs - 0.60), (X, yk, zs - 0.70), (X, yk - 0.10, zs - 0.70)), (X, 0.045, zs - 0.70))
    m.bubut(Rangka((X, 0.0, zs - 0.70)), [(0.036, 0.0), (0.036, 0.075), (0.030, 0.085)], 16, "karet", (170, 170, 172), serat="u")
    for y in (0.045, 0.062):
        m.bubut(Rangka((X, y, zs - 0.70)), [(0.0375, 0), (0.0375, 0.008)], 16, "galvanis", (255, 255, 255), serat="u")
    # penyangga pipa
    for zz in (0.24, 0.47):
        m.kotak(DUNIA, (X, (yk + 0.0) / 2 - 0.02, zs + 0.02 - zz), (0.05, yk - 0.03, 0.09), "beton", (222, 218, 210), b=0.006)
    return m


def kotoran(X, n, q):
    y = X[:, 1]
    g = 0.75 * np.exp(-np.maximum(y - 0.02, 0) / 0.16) + 0.05
    if q["k"] == 19:                                                      # lelehan debu dan lumut tipis di kaki tangki
        a = np.arctan2(X[:, 2], X[:, 0])
        g = 0.55 * np.exp(-np.maximum(y - 0.14, 0) / 0.12) + 0.10 + 0.16 * np.clip(np.sin(a * 19) * 0.5 + np.sin(a * 47 + 1) * 0.5, 0, 1) + 0.25 * (n[1] > 0.6)
    return g
