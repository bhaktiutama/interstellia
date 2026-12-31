"""Ranjang kayu rumah tani: tiang bubut, papan kepala, kasur, dua bantal, selimut perca, nakas dengan lampu dan jam weker, karpet anyam.

Kepala ranjang di z = -1,08, kaki di z = +1,06. Kasur 1,40 x 2,00 m, muka selimut 0,60 m dari lantai.
"""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka, satuan

NAMA = "Ranjang"
AREA_LOD = (0.0, 0.0, 0.03)
KAYU = (150, 104, 66)
PERCA = [(166, 62, 50), (226, 214, 190), (58, 84, 112), (206, 158, 84), (96, 116, 88), (214, 198, 170), (122, 46, 44), (74, 98, 122)]
LB, TK = 0.70, 0.585                                          # setengah lebar kasur, tinggi muka selimut


def selimut(a, b, r=0.055):
    """a = jarak melintang dari tengah (m), b = jarak memanjang; jatuh melengkung di sisi ranjang."""
    s = np.sign(a)
    t = np.abs(a) - (LB - r + 0.02)
    x = np.where(t < 0, np.abs(a), LB + 0.02 - r + r * np.sin(np.clip(t / r, 0, math.pi / 2)))
    y = np.where(t < 0, TK, TK - r + r * np.cos(np.clip(t / r, 0, math.pi / 2)))
    sisa = np.clip(t - r * math.pi / 2, 0, None)
    lipat = np.sin(b * 9.3 + s * 1.7) * 0.5 + np.sin(b * 17.0 + 0.6) * 0.28
    x = x + sisa * (0.05 + 0.085 * lipat) + 0.004 * np.sin(b * 21) * (t > 0)
    y = y - sisa * 0.985
    y = y + (t < 0) * (0.010 * np.sin(a * 5.2 + b * 3.1) + 0.007 * np.sin(b * 8.0 - a * 4.0) - 0.018 * np.clip(np.abs(a) / LB, 0, 1) ** 4)
    return np.stack([s * x, y, b], -1)


def halus(prof, n=4):
    """Profil bubut dihaluskan (Catmull-Rom) supaya tonjolan membulat."""
    P = np.asarray(prof, float)
    Q = np.concatenate([P[:1], P, P[-1:]])
    r = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            r.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    r.append(P[-1])
    r = np.asarray(r)
    r[:, 0] = np.maximum(r[:, 0], 0)
    return r


def bantal(m, r, w, d, h, warna):
    u = np.linspace(-1, 1, 23)
    v = np.linspace(-1, 1, 17)
    U, V = np.meshgrid(u, v)
    tebal = np.clip(1 - np.abs(U) ** 2.6, 0, 1) ** 0.55 * np.clip(1 - np.abs(V) ** 2.6, 0, 1) ** 0.55
    kerut = 0.007 * np.sin(U * 9 + V * 5) * (np.abs(U * V) ** 0.7) + 0.005 * np.sin(V * 13 - U * 4) * np.abs(U) ** 2
    # tepi membulat: kisi persegi dipetakan ke lengkung bersudut tumpul
    ciut = 1 - 0.055 * (np.abs(V) ** 2 * (1 - np.abs(U) ** 2)) * 1.0
    ciut2 = 1 - 0.075 * (np.abs(U) ** 2 * 0 + (1 - np.abs(V) ** 2) * np.abs(U) ** 3)
    X, Z = U * w / 2 * ciut2 * np.sqrt(1 - 0.22 * V ** 6), V * d / 2 * ciut * np.sqrt(1 - 0.22 * U ** 6)
    atas = np.stack([X, h * 0.62 * tebal + kerut, Z], -1)
    bawah = np.stack([X, -h * 0.38 * tebal, Z], -1)
    m.petak(r(atas[::-1]), "kain", warna, "u", (0, 0, 0, 0))
    m.petak(r(bawah), "kain", warna, "u", (0, 0, 0, 0))


def tiang(m, x, z, h, r0=0.036):
    q = Rangka((x, 0, z))
    m.kotak(q, (0, 0.30, 0), (0.082, 0.26, 0.082), "kayu_lantai", KAYU, b=0.006, serat=1)
    m.bubut(q, halus([(0.020, 0.0), (0.024, 0.02), (0.022, 0.05), (0.034, 0.09), (0.038, 0.13), (0.030, 0.17)]), 24, "kayu_lantai", KAYU)
    a = 0.43
    p = [(0.036, a), (0.040, a + 0.012), (0.030, a + 0.028), (0.026, a + 0.045), (r0, a + 0.12), (r0 * 0.94, h - 0.20), (0.026, h - 0.12), (0.038, h - 0.105), (0.028, h - 0.088), (0.022, h - 0.075), (0.040, h - 0.045), (0.042, h - 0.028), (0.032, h - 0.008), (0.012, h), (0.0, h + 0.002)]
    m.bubut(q, halus(p), 24, "kayu_lantai", KAYU)


def lampu(m, r):
    m.aus = 0.05
    m.bubut(r, halus([(0.070, 0.0), (0.070, 0.010), (0.034, 0.024), (0.022, 0.05), (0.048, 0.10), (0.058, 0.14), (0.046, 0.185), (0.018, 0.215), (0.011, 0.23), (0.010, 0.285)]), 28, "seng_cat", (66, 96, 104))
    m.bubut(r, [(0.135, 0.245), (0.128, 0.275), (0.092, 0.395), (0.088, 0.40)], 26, "kain", (232, 214, 176))
    m.bubut(r, [(0.086, 0.399), (0.126, 0.274), (0.132, 0.246)], 26, "kain", (246, 226, 184))
    m.bubut(r, [(0.002, 0.28), (0.022, 0.295), (0.028, 0.32), (0.016, 0.355), (0.004, 0.362)], 12, "nyala", (255, 206, 140))


def weker(m, r):
    m.aus = 0.15
    k = Rangka(r((0, 0.058, 0)), r.R[:, 0], r.R[:, 2] * -1)                                      # sumbu putar menghadap +z kerangka
    k = Rangka(r((0, 0.058, -0.02)), r.R[:, 0], r.R[:, 2])
    m.bubut(k, [(0.002, 0.0), (0.040, 0.002), (0.047, 0.010), (0.047, 0.040), (0.044, 0.046), (0.041, 0.043)], 26, "seng_cat", (150, 40, 34))
    m.bubut(k, [(0.041, 0.041), (0.002, 0.0412)], 26, "kertas", (250, 246, 232))
    for i in range(12):
        a = i * math.pi / 6
        t = Rangka(k((math.sin(a) * 0.034, 0.0416, -math.cos(a) * 0.034)), k.R @ np.array([math.cos(a), 0, math.sin(a)]), k.R[:, 1])
        m.kotak(t, (0, 0, 0), (0.0022, 0.0006, 0.006 if i % 3 else 0.009), "besi", (70, 66, 60), b=0, tanpa="y")
    for a, l, w in ((-2.62, 0.022, 0.0032), (0.0, 0.032, 0.0022)):                                 # pukul tujuh
        t = Rangka(k((0, 0.0424, 0)), k.R @ np.array([math.cos(a), 0, math.sin(a)]), k.R[:, 1])
        m.kotak(t, (0, 0, -l / 2 + 0.003), (w, 0.0008, l), "besi", (52, 48, 44), b=0, tanpa="y")
    for s in (-1, 1):
        q = Rangka(r((s * 0.026, 0.104, -0.002)), satuan(r.R @ np.array([1.0, -0.45 * s, 0])), satuan(r.R @ np.array([0.45 * s, 1.0, 0])))
        m.bubut(q, [(0.021, 0.0), (0.020, 0.008), (0.012, 0.016), (0.002, 0.019)], 16, "galvanis", (226, 184, 110))
        m.sapu([r((s * 0.030, 0.018, 0.0)), r((s * 0.040, 0.0, 0.004))], 0.004, 7, "galvanis", (226, 184, 110), tutup=True)
    m.sapu([r((-0.020, 0.114, -0.002)), r((-0.012, 0.134, -0.002)), r((0.012, 0.134, -0.002)), r((0.020, 0.114, -0.002))], 0.0025, 7, "galvanis", (226, 184, 110))


def buat():
    m = Model(97)
    g = m.rng
    K = lambda r, c, u, w=KAYU, **k: m.kotak(r, c, u, "kayu_lantai", w, **k)
    # rangka
    m.aus = 0.02
    for x in (-0.76, 0.76):
        tiang(m, x, -1.045, 1.16)
        tiang(m, x, 1.045, 0.80)
        K(DUNIA, (x, 0.315, 0), (0.036, 0.17, 2.02), b=0.006, serat=2, tanpa="zZ")
    for z, y0, h in ((-1.045, 0.44, 0.52), (1.045, 0.26, 0.40)):
        n = 9
        for i in range(n):                                                                                   # papan tegak di antara dua palang
            w = 1.44 / n
            K(DUNIA, (-0.72 + (i + 0.5) * w, y0 + h / 2, z), (w - 0.004, h, 0.020), b=0.004, serat=1, ragam=0.10, tanpa="yY")
        K(DUNIA, (0, y0 - 0.005, z), (1.46, 0.072, 0.044), b=0.008, tanpa="xX")
        K(DUNIA, (0, y0 + h + 0.018, z), (1.46, 0.062, 0.048), b=0.010, tanpa="xX")
    t = np.linspace(-0.72, 0.72, 17)                                                                          # lengkung di atas papan kepala
    m.sapu(np.stack([t, 1.02 + 0.085 * np.cos(t / 0.72 * math.pi / 2), np.full(17, -1.045)], 1), 0.021, 10, "kayu_lantai", KAYU)
    for x in (-0.36, 0.0, 0.36):
        y = 1.02 + 0.085 * math.cos(x / 0.72 * math.pi / 2)
        m.bubut(Rangka((x, 0.98, -1.045)), [(0.012, 0), (0.016, (y - 0.98) * 0.5), (0.011, y - 0.98)], 10, "kayu_lantai", KAYU)
    # kasur dan seprai
    m.aus = 0.0
    m.kotak(DUNIA, (0, 0.455, 0), (1.40, 0.21, 2.0), "kain", (232, 226, 212), b=0.03, tanpa="y")
    u, v = np.meshgrid(np.linspace(-0.70, 0.70, 25), np.linspace(-0.99, 0.10, 17))
    P = np.stack([u, 0.564 + 0.005 * np.sin(u * 7 + v * 9) + 0.004 * np.sin(v * 16 - u * 3) - 0.02 * np.abs(u / 0.7) ** 6, v], -1)
    m.petak(P[::-1], "kain", (240, 236, 226), "u", (0, 0, 0, 0))
    bantal(m, Rangka((-0.345, 0.655, -0.76), (1, 0.02, 0.05), (0, 1, 0.30)), 0.64, 0.44, 0.19, (244, 240, 230))
    bantal(m, Rangka((0.345, 0.650, -0.77), (1, -0.03, -0.07), (0, 1, 0.26)), 0.64, 0.44, 0.18, (236, 230, 216))
    # selimut perca: tiap perca menggembung sendiri di antara jahitan
    pc = 0.172
    na, nb = 12, 9
    b0 = -0.36
    for i in range(na):
        for j in range(nb):
            a = (i - na / 2 + np.linspace(0, 1, 11)) * pc
            b = b0 + (j + np.linspace(0, 1, 11)) * pc
            A, B = np.meshgrid(a, b)
            if B.max() > 1.02:                                                                                # ujung kaki diselipkan di balik papan
                B = np.minimum(B, 1.015)
            if np.ptp(B) < 0.02:
                continue
            Q = selimut(A, B)
            du, dv = np.gradient(Q, axis=1), np.gradient(Q, axis=0)
            N = satuan(np.cross(dv, du))
            p, q = np.meshgrid(np.linspace(0, 1, 11), np.linspace(0, 1, 11))
            f = (np.clip(4 * p * (1 - p), 0, 1) * np.clip(4 * q * (1 - q), 0, 1)) ** 0.75
            Q = Q + N * (0.024 * f + 0.003 * np.sin(p * 9 + q * 5 + i * 2 + j) * f)[..., None]
            w = PERCA[(i * 3 + j * 5 + (i * j) % 3) % len(PERCA)]
            m.petak(Q[::-1], "kain", w, "u" if (i + j) % 2 else "v", (1, 1, 1, 1), ragam=0.10)
    # lipatan atas selimut (kain polos)
    a = np.linspace(-1.02, 1.02, 41)
    for (z0, z1, dy, w) in ((-0.36, -0.52, 0.026, (228, 218, 196)),):
        s = np.linspace(0, 1, 9)
        A, S = np.meshgrid(a, s)
        Q = selimut(A, z0 + (z1 - z0) * S)
        Q[..., 1] += dy * np.sin(np.clip(S * 1.04, 0, 1) * math.pi) ** 0.5 * (np.abs(A) < 0.72) + 0.006
        Q[..., 0] += np.sign(A) * 0.012 * (np.abs(A) >= 0.72)
        m.petak(Q, "kain", w, "u", (0, 0, 1, 1))
    # nakas
    m.aus = 0.02
    r = Rangka((1.10, 0, -0.84))
    K(r, (0, 0.555, 0), (0.46, 0.026, 0.40), b=0.006)
    K(r, (0, 0.45, 0), (0.40, 0.16, 0.34), b=0.004, tanpa="Y")
    K(r, (0, 0.455, 0.174), (0.34, 0.116, 0.016), (164, 116, 74), b=0.005, tanpa="z")
    m.bubut(Rangka(r((0, 0.455, 0.182)), (1, 0, 0), (0, 0, 1)), [(0.006, 0), (0.006, 0.010), (0.013, 0.016), (0.012, 0.025), (0.001, 0.029)], 12, "galvanis", (210, 172, 98))
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.bubut(Rangka(r((sx * 0.175, 0, sz * 0.145))), [(0.012, 0), (0.016, 0.03), (0.021, 0.20), (0.024, 0.37)], 18, "kayu_lantai", KAYU)
    K(r, (0, 0.17, 0), (0.36, 0.018, 0.30), b=0.004)
    lampu(m, Rangka(r((-0.09, 0.568, -0.06))))
    weker(m, Rangka(r((0.10, 0.568, 0.07)), (0.95, 0, -0.30)))
    m.kotak(Rangka(r((0.02, 0.187, 0.01)), (0.98, 0, 0.2)), (0, 0, 0), (0.15, 0.028, 0.21), "kain", (70, 92, 84), b=0.002)       # buku di rak bawah
    m.kotak(Rangka(r((0.03, 0.212, 0.0)), (0.99, 0, -0.12)), (0, 0, 0), (0.14, 0.022, 0.20), "kain", (142, 70, 48), b=0.002)
    # karpet anyam lonjong di sisi turun ranjang
    m.aus = 0.1
    warna = [(148, 60, 48), (206, 190, 160), (60, 80, 104), (206, 190, 160), (184, 140, 78), (92, 108, 86)]
    th = np.linspace(0, 2 * math.pi, 57)
    for i in range(11):
        k = 0.05 + i * 0.043
        c = np.stack([1.22 + k * np.cos(th), np.full(57, 0.010), 0.26 + (k + 0.30) * np.sin(th)], 1)
        m.sapu(c, 0.0205, 6, "kain", warna[i % 6], profil=[(1, -0.45), (0.82, 0.12), (0.35, 0.42), (-0.35, 0.42), (-0.82, 0.12), (-1, -0.45)])
    m.petak(np.array([[[1.18, 0.012, -0.02], [1.26, 0.012, -0.02]], [[1.18, 0.012, 0.54], [1.26, 0.012, 0.54]]])[::-1], "kain", (148, 60, 48))
    m.dalam = 0.0
    return m


def kotoran(X, n, q):
    return 0.35 * np.exp(-X[:, 1] / 0.06) + 0.05
