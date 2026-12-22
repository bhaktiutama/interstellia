"""Silo Museum Cooper: garis tengah 6,5 m, dinding 16 m, kerucut sampai 20,8 m (sama dengan "silo" versi web). Baja gelombang bercat putih."""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka, satuan

NAMA = "Silo"
CAT = (214, 214, 206)
R, H, T = 3.25, 16.0, 20.8


def buat():
    m = Model(31)
    m.aus = 0.1
    m.bubut(DUNIA, [(3.75, -0.5), (3.75, 0.14), (3.72, 0.17), (3.0, 0.18)], 48, "beton", (255, 255, 255), serat="v")
    n = 48
    ring = 20
    t = (H - 0.18) / ring
    for i in range(ring):
        y0 = 0.18 + i * t
        r = R - 0.03 + (0.004 if i % 2 else 0.0)
        m.aus = 0.05 + 0.10 * m.rng.random() + 0.12 * math.exp(-i / 1.5)
        m.bubut(DUNIA, [(r, y0 - 0.01), (r, y0 + t + 0.01)], n, "gelombang", CAT, serat="u")
        # sambungan lembar tegak dengan baris baut
        for k in range(6):
            a = 2 * math.pi * (k / 6 + (0.5 / 6 if i % 2 else 0))
            q = Rangka((r * math.cos(a), y0, r * math.sin(a)), (math.sin(a), 0, -math.cos(a)))
            m.lod = 0
            m.kotak(q, (0, t / 2, 0.008), (0.10, t, 0.006), "seng_cat", CAT, b=0.002, serat=1, tanpa="zyY")
            for j in range(6):
                m.bubut(Rangka(q((0.024 * (-1) ** j, (j + 0.5) * t / 6, 0.011)), q.R[:, 0], q.R[:, 2]), [(0.011, 0.0), (0.011, 0.005), (0.001, 0.008)], 6, "galvanis", (255, 255, 255))
            m.lod = None
    # tiang penguat tegak
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        q = Rangka((R * math.cos(a), 0, R * math.sin(a)), (math.sin(a), 0, -math.cos(a)))
        m.aus = 0.12
        m.kotak(q, (0, H / 2 + 0.1, 0.018), (0.085, H - 0.2, 0.05), "seng_cat", CAT, b=0.008, serat=1, tanpa="zyY")
    # gelang tritisan, atap kerucut berusuk, tutup puncak
    m.aus = 0.12
    m.bubut(DUNIA, [(R, H - 0.12), (R + 0.10, H - 0.12), (R + 0.13, H - 0.16), (R + 0.13, H - 0.02)], n, "seng_cat", CAT, serat="u")
    kr = 24
    v0, v1 = np.array([R + 0.14, H - 0.05]), np.array([0.42, T - 0.45])
    L = float(np.linalg.norm(v1 - v0))
    for k in range(kr):
        a0, a1 = 2 * math.pi * k / kr, 2 * math.pi * (k + 1) / kr
        P = np.zeros((9, 5, 3))
        for j in range(9):
            rr, y = v0 + (v1 - v0) * j / 8
            for i in range(5):
                a = a1 + (a0 - a1) * i / 4
                P[j, i] = (rr * math.cos(a), y - 0.012 * math.sin(math.pi * i / 4) * (1 - j / 9), rr * math.sin(a))
        m.aus = 0.10 + 0.05 * m.rng.random()
        m.petak(P, "seng_cat", CAT, "v", (0, 0, 1, 0), ragam=0.02)
        d = np.array([math.cos(a0), 0, math.sin(a0)])
        o = d * v0[0] + np.array([0, v0[1], 0])
        ev = d * (v1[0] - v0[0]) + np.array([0, v1[1] - v0[1], 0])
        q = Rangka(o, np.cross(ev, np.array([0, 1.0, 0])) * -1 if False else np.array([math.sin(a0), 0, -math.cos(a0)]), ev)
        m.kotak(q, (0, L / 2, 0.022), (0.030, L, 0.050), "seng_cat", CAT, b=0.006, serat=1, tanpa="z")
    m.bubut(DUNIA, [(0.50, T - 0.62), (0.50, T - 0.42), (0.46, T - 0.38), (0.46, T - 0.30), (0.56, T - 0.28), (0.52, T - 0.20), (0.30, T - 0.06), (0.02, T)], 24, "seng_cat", CAT, serat="u")
    # pintu periksa, corong keluar, tangga bersangkar, kabel
    r0 = Rangka((0, 0, -R), (-1, 0, 0))
    m.aus = 0.16
    m.kotak(r0, (0, 1.10, 0.05), (0.92, 1.30, 0.07), "seng_cat", (190, 192, 186), b=0.012, serat=1)
    m.kotak(r0, (0, 1.10, 0.10), (0.76, 1.12, 0.03), "seng_cat", (190, 192, 186), b=0.010, serat=1, tanpa="z")
    for y in (0.72, 1.48):
        m.kotak(r0, (-0.40, y, 0.12), (0.20, 0.06, 0.02), "besi", (255, 255, 255), b=0.004)
    m.sapu([r0((0.28, 1.0, 0.11)), r0((0.28, 1.0, 0.16)), r0((0.28, 1.22, 0.16)), r0((0.28, 1.22, 0.11))], 0.010, 8, "besi", (255, 255, 255))
    a = math.radians(-50)
    q = Rangka((R * math.cos(a), 0, R * math.sin(a)), (math.sin(a), 0, -math.cos(a)))
    for s_ in (-1, 1):
        m.kotak(q, (s_ * 0.22, H / 2 + 0.75, 0.24), (0.010, H + 0.5, 0.055), "galvanis", (255, 255, 255), b=0.002, serat=1)
    m.lod = 1
    for i in range(54):
        m.sapu([q((-0.22, 0.65 + i * 0.29, 0.24)), q((0.22, 0.65 + i * 0.29, 0.24))], 0.011, 6, "galvanis", (255, 255, 255))
    for i in range(8):
        y = 1.0 + i * 2.05
        for s_ in (-1, 1):
            m.kotak(q, (s_ * 0.22, y, 0.13), (0.008, 0.04, 0.20), "galvanis", (255, 255, 255), b=0.002)
    ar = np.linspace(-0.15, math.pi + 0.15, 13)
    for i in range(14):
        y = 2.6 + i * 1.03
        g = np.stack([0.36 * np.cos(ar), np.full(13, y), 0.24 + 0.42 * np.sin(ar) * 1.25], 1)
        m.sapu(q(g), 1.0, 0, "galvanis", (255, 255, 255), profil=np.array([[-0.003, -0.022], [0.003, -0.022], [0.003, 0.022], [-0.003, 0.022], [-0.003, -0.022]]))
    for j in (1, 3, 6, 9, 11):
        x, z = 0.36 * math.cos(ar[j]), 0.24 + 0.42 * 1.25 * math.sin(ar[j])
        m.kotak(q, (x, 2.6 + 13 * 1.03 / 2, z), (0.022, 13 * 1.03, 0.005), "galvanis", (255, 255, 255), b=0.0015, serat=1)
    m.lod = None
    # pipa isi menanjak ke puncak
    a = math.radians(140)
    d = np.array([math.cos(a), 0, math.sin(a)])
    m.sapu([d * (R + 0.22) + [0, y, 0] for y in np.linspace(0.9, H + 0.1, 9)] + [d * (R - 0.05) + [0, H + 0.62, 0], d * 0.60 + [0, T - 0.55, 0], d * 0.2 + [0, T - 0.30, 0]], 0.10, 14, "galvanis", (255, 255, 255))
    m.kotak(Rangka(d * (R + 0.22) + [0, 0.62, 0], (math.sin(a), 0, -math.cos(a))), (0, 0, 0), (0.42, 0.60, 0.42), "seng_cat", (190, 192, 186), b=0.02)
    return m


def kotoran(X, n, q):
    y = X[:, 1]
    a = np.arctan2(X[:, 2], X[:, 0])
    g = 0.8 * np.exp(-np.maximum(y - 0.15, 0) / 0.5) + 0.08
    if abs(n[1]) < 0.4:
        s = np.clip(np.sin(a * 23) * 0.5 + np.sin(a * 57 + 1.3) * 0.5, 0, 1)
        g = g + 0.55 * s * np.exp(-np.maximum(H - y, 0) / 3.5) + 0.16 * np.clip(np.sin(a * 41 + 0.7), 0, 1)
    else:
        g = g + 0.18
    return g
