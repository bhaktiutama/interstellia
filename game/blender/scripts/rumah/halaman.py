"""Isi halaman dan hiasan rumah: beranda, kanopi pintu, pergola, teras, batu pijakan, dek, meja, payung, panggangan, ayunan, trampolin,
daun jendela, kotak bunga, talang, pipa turun, dan kotak surat. Ukuran, pangkal, dan arah tiap benda sama dengan versi web (index.html 32k dan 36k).

python -I halaman.py <folder>      Halaman.glb dan Halaman.blend; dipakai scripts/perabot_kota.gd
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kota"))
import numpy as np
from benda import BAJA, BETON, CAT, KACA, KAIN, KARET, KAYU, KROM, NYALA, TUANG, Benda, simpan  # noqa

PUTIH, KAYUT, KAYUG, BETONW, HITAM = (232, 229, 220), (150, 112, 78), (112, 78, 52), (196, 191, 182), (34, 34, 36)


def pilih(rng, w, k=10):
    return tuple(int(np.clip(c + rng.uniform(-k, k), 0, 255)) for c in w)


def papan_x(m, rng, x0, x1, z0, z1, y, n, w, celah=0.005, t=0.028, k=KAYU, b=0.003):
    """Lantai papan sejajar x, tiap papan berwarna sedikit lain."""
    if not m.rinci:
        n = max(2, n // 4)
        celah = 0.0
    lb = (z1 - z0) / n
    for i in range(n):
        m.warna = pilih(rng, w)
        m.kotak(x0, x1, y - t, y, z0 + i * lb + celah / 2, z0 + (i + 1) * lb - celah / 2, k, b, "y")


def beranda(r):
    m = Benda("beranda", r)
    g = np.random.default_rng(1)
    papan_x(m, g, -3.0, 3.0, -1.1, 1.1, 0.10, 16, (142, 120, 98), k=CAT)
    m.warna = (150, 146, 138)
    m.kotak(-2.98, 2.98, 0.0, 0.075, 1.06, 1.09, CAT, 0, "y")
    m.warna = PUTIH
    for x in (-2.9, -1.0, 1.0, 2.9):                               # tiang: alas, badan, lis, kepala
        m.kotak(x - 0.075, x + 0.075, 0.10, 0.92, 0.925, 1.075, CAT, 0.006, "y")
        m.kotak(x - 0.095, x + 0.095, 0.10, 0.22, 0.905, 1.095, CAT, 0.008, "y")
        m.kotak(x - 0.095, x + 0.095, 0.90, 0.945, 0.905, 1.095, CAT, 0.008, "")
        m.bubut([(0.060, 0.945), (0.066, 0.98), (0.052, 1.01), (0.050, 1.08), (0.056, 1.30), (0.054, 1.9), (0.046, 2.42), (0.044, 2.46), (0.058, 2.485), (0.058, 2.51), (0.066, 2.54), (0.066, 2.56)], CAT, 18, (x, 0, 1.0))
        m.kotak(x - 0.080, x + 0.080, 2.56, 2.69, 0.92, 1.08, CAT, 0.006, "")
    for x0, x1 in ((-2.9, -1.0), (1.0, 2.9)):                       # pagar
        a, b = x0 + 0.075, x1 - 0.075
        m.kotak(a, b, 0.925, 0.985, 0.955, 1.045, CAT, 0.014, "xX")
        m.kotak(a, b, 0.865, 0.90, 0.975, 1.025, CAT, 0.004, "xX")
        m.kotak(a, b, 0.17, 0.215, 0.97, 1.03, CAT, 0.006, "xX")
        n = 15 if r else 7
        for i in range(n):
            x = a + (b - a) * (i + 0.5) / n
            if r:
                m.kotak(x - 0.017, x + 0.017, 0.215, 0.30, 0.983, 1.017, CAT, 0, "yY")
                m.bubut([(0.015, 0.30), (0.021, 0.33), (0.013, 0.36), (0.019, 0.50), (0.014, 0.72), (0.021, 0.75), (0.015, 0.78)], CAT, 8, (x, 0, 1.0))
                m.kotak(x - 0.017, x + 0.017, 0.78, 0.865, 0.983, 1.017, CAT, 0, "yY")
            else:
                m.kotak(x - 0.02, x + 0.02, 0.215, 0.865, 0.985, 1.015, CAT, 0, "yY")
    # balok, langit-langit papan, kasau, dan atap miring
    m.kotak(-3.05, 3.05, 2.69, 2.91, 0.93, 1.07, CAT, 0.006, "")
    m.kotak(-3.07, 3.07, 2.885, 2.915, 0.915, 1.085, CAT, 0.004, "")
    m.di((0, 3.0, 0.15), pitch=0.12)
    m.kotak(-3.13, 3.13, -0.072, -0.055, -1.25, 1.20, CAT, 0, "")
    if r:
        for i in range(17):                                        # alur papan langit-langit
            z = -1.2 + i * 0.14
            m.warna = (150, 148, 142)
            m.kotak(-3.1, 3.1, -0.074, -0.0715, z, z + 0.006, CAT, 0, "Y")
    m.warna = PUTIH
    m.kotak(-3.15, 3.15, -0.075, 0.028, 1.20, 1.30, CAT, 0.004, "")
    for sg in (-1, 1):
        m.kotak(min(sg * 3.13, sg * 3.15), max(sg * 3.13, sg * 3.15), -0.075, 0.028, -1.28, 1.20, CAT, 0, "")
    nb = 9 if r else 3
    for i in range(nb):                                            # sirap atap bertindih
        z0, z1 = -1.30 + 2.62 * i / nb, -1.30 + 2.62 * (i + 1) / nb
        nk = 22 if r else 1
        for q in range(nk):
            m.warna = pilih(g, (66, 67, 72), 9 if r else 2)
            of = (i % 2) * 0.5 / nk * 6.3 if r else 0
            x0, x1 = -3.16 + 6.32 * q / nk + of, -3.16 + 6.32 * (q + 1) / nk + of
            x0, x1 = max(x0, -3.16), min(x1, 3.16)
            m.segi([(x0, 0.045, z1), (x1, 0.045, z1), (x1, 0.034, z0), (x0, 0.034, z0)], BETON, (0, 1, 0.02))
            m.segi([(x0, 0.028, z1), (x1, 0.028, z1), (x1, 0.045, z1), (x0, 0.045, z1)], BETON, (0, 0, 1))
    m.di()
    return m


def kanopi(r):
    m = Benda("kanopi", r)
    g = np.random.default_rng(2)
    m.warna = BETONW
    m.kotak(-1.2, 1.2, -0.50, 0.10, -0.7, 0.7, BETON, 0.012, "y")          # menerus ke dalam tanah: undakan beton cor, bukan lempeng melayang
    m.warna = (92, 78, 60)
    m.kotak(-0.42, 0.42, 0.10, 0.116, -0.62, -0.12, KAIN, 0.005, "y")     # keset
    m.di((0, 2.50, -0.22), pitch=0.10)
    m.warna = PUTIH
    m.kotak(-0.95, 0.95, -0.040, 0.02, -0.475, 0.46, CAT, 0.004, "")
    m.kotak(-0.98, 0.98, -0.075, 0.032, 0.45, 0.485, CAT, 0.006, "")
    nb = 5 if r else 2
    for i in range(nb):
        z0, z1 = -0.475 + 0.98 * i / nb, -0.475 + 0.98 * (i + 1) / nb
        nk = 10 if r else 1
        for q in range(nk):
            m.warna = pilih(g, (66, 67, 72), 9 if r else 2)
            of = (i % 2) * 0.5 / nk * 1.98 if r else 0
            x0, x1 = max(-0.99 + 1.98 * q / nk + of, -0.99), min(-0.99 + 1.98 * (q + 1) / nk + of, 0.99)
            m.segi([(x0, 0.046, z1), (x1, 0.046, z1), (x1, 0.034, z0), (x0, 0.034, z0)], BETON, (0, 1, 0.02))
            m.segi([(x0, 0.026, z1), (x1, 0.026, z1), (x1, 0.046, z1), (x0, 0.046, z1)], BETON, (0, 0, 1))
    m.di()
    m.warna = PUTIH
    for x in (-0.85, 0.85):                                         # siku lengkung
        m.kotak(x - 0.03, x + 0.03, 1.90, 2.46, -0.70, -0.645, CAT, 0.005, "z")
        n = 9 if r else 3
        J = [(x, 1.96 + 0.47 * math.sin(t * math.pi / 2) ** 1.0, -0.655 + 0.60 * (1 - math.cos(t * math.pi / 2))) for t in np.linspace(0, 1, n)]
        for p, q in zip(J[:-1], J[1:]):
            a, b = np.array(p), np.array(q)
            d = (b - a) / np.linalg.norm(b - a)
            nn = np.array([0, d[2], -d[1]]) * 0.028
            for sg in (-1, 1):
                P = [a + nn * sg + [-0.022, 0, 0], a + nn * sg + [0.022, 0, 0], b + nn * sg + [0.022, 0, 0], b + nn * sg + [-0.022, 0, 0]]
                m.segi(P if sg < 0 else P[::-1], CAT)
                Q = [a - nn + [0.022 * sg, 0, 0], a + nn + [0.022 * sg, 0, 0], b + nn + [0.022 * sg, 0, 0], b - nn + [0.022 * sg, 0, 0]]
                m.segi(Q if sg < 0 else Q[::-1], CAT, (sg, 0, 0))
    return m


def pergola(r):
    m = Benda("pergola", r)
    g = np.random.default_rng(3)
    m.warna = BETONW
    n = 4 if r else 1
    for i in range(n):
        for j in range(3 if r else 1):
            w, d = 4.5 / n, 2.6 / (3 if r else 1)
            m.warna = pilih(g, BETONW, 6)
            m.kotak(-2.25 + i * w + 0.004, -2.25 + (i + 1) * w - 0.004, 0, 0.10, -1.3 + j * d + 0.004, -1.3 + (j + 1) * d - 0.004, BETON, 0.007, "y")
    for x in (-2.1, 2.1):
        for z in (-1.1, 1.15):
            m.warna = pilih(g, KAYUG, 7)
            m.kotak(x - 0.065, x + 0.065, 0.14, 2.62, z - 0.065, z + 0.065, KAYU, 0.007, "")
            m.warna = HITAM
            m.kotak(x - 0.075, x + 0.075, 0.10, 0.24, z - 0.075, z + 0.075, BAJA, 0.003, "yY")
            for sg in (-1, 1) if r else ():                         # siku 45 derajat
                m.warna = pilih(g, KAYUG, 7)
                m.pipa([(x, 2.18, z), (x - math.copysign(0.44, x), 2.62, z)], 0.038, KAYU, 4)
                break
    for z in (-1.1, 1.15):
        for dz in (-0.075, 0.075):
            m.warna = pilih(g, KAYUG, 7)
            m.kotak(-2.3, 2.3, 2.62, 2.78, z + dz - 0.022, z + dz + 0.022, KAYU, 0.006, "")
    for x in np.arange(-2.0, 2.01, 0.5 if not r else 0.333):
        m.warna = pilih(g, KAYUG, 9)
        m.kotak(x - 0.022, x + 0.022, 2.78, 2.90, -1.38, 1.42, KAYU, 0.006, "")
    if r:
        for z in np.arange(-1.25, 1.3, 0.21):
            m.warna = pilih(g, KAYUG, 9)
            m.kotak(-2.15, 2.15, 2.90, 2.925, z - 0.02, z + 0.02, KAYU, 0.003, "")
        # tanaman rambat di satu tiang sampai atas
        for i in range(420):
            t = g.random() ** 0.8
            if t < 0.55:
                p = np.array([2.1, 0.15 + t / 0.55 * 2.5, 1.15]) + g.normal(0, 0.085, 3)
            else:
                p = np.array([2.2 - (t - 0.55) / 0.45 * 2.4, 2.90 + 0.05 * g.random(), 1.05]) + g.normal(0, 1, 3) * [0.05, 0.05, 0.16]
            daun(m, g, p, 0.05 + 0.03 * g.random(), pilih(g, (62, 96, 40), 14))
    return m


def daun(m, g, p, L, w, tegak=None):
    """Satu helai daun lipat dua (4 segitiga)."""
    m.warna = w
    e = g.normal(0, 1, 3) if tegak is None else np.asarray(tegak, float) + g.normal(0, 0.35, 3)
    e /= np.linalg.norm(e)
    z = np.cross(e, g.normal(0, 1, 3))
    z /= np.linalg.norm(z)
    if z[1] < 0:
        z = -z
    s = np.cross(z, e)
    a, b = p, p + e * L
    c, d = p + e * L * 0.45 + s * L * 0.34 + z * L * 0.08, p + e * L * 0.45 - s * L * 0.34 + z * L * 0.08
    m.segi([a, c, b], KAIN, z)
    m.segi([a, b, d], KAIN, z)
    m.segi([a, b, c], KAIN, -z)
    m.segi([a, d, b], KAIN, -z)


def bunga(m, g, p, r, w, tengah):
    """Bunga lima kelopak menghadap keluar-atas."""
    z = np.array([g.normal(0, 0.45), 0.8, 0.55 + g.normal(0, 0.3)])
    z /= np.linalg.norm(z)
    u = np.cross(z, [1, 0, 0.1])
    u /= np.linalg.norm(u)
    v = np.cross(z, u)
    m.warna = w
    a0 = g.uniform(0, 6)
    for i in range(5):
        a = a0 + i * 1.2566
        f = lambda t, q, h=0.0: p + (u * math.cos(t) + v * math.sin(t)) * r * q + z * r * h
        m.segi([p, f(a - 0.42, 0.72, 0.18), f(a, 1.0, 0.10), f(a + 0.42, 0.72, 0.18)], KAIN, z)
    m.warna = tengah
    q = [p + z * r * 0.14 + (u * math.cos(t) + v * math.sin(t)) * r * 0.2 for t in np.linspace(0, 6.283, 6)[:-1]]
    m.segi(q, KAIN, z)


def teras(r):
    m = Benda("teras", r)
    g = np.random.default_rng(4)
    if r:                                                          # paving 40 x 40 cm bersusun setengah bata
        m.warna = (120, 116, 108)
        m.kotak(-2, 2, -0.40, 0.088, -1.2, 1.2, BETON, 0, "y")
        for j in range(6):
            of = 0.2 * (j % 2)
            for i in range(-1, 10):
                x0, x1 = max(-2 + of + i * 0.4, -2), min(-2 + of + (i + 1) * 0.4, 2)
                if x1 - x0 < 0.05:
                    continue
                m.warna = pilih(g, (184, 176, 162), 14)
                m.kotak(x0 + 0.003, x1 - 0.003, 0.08, 0.10, -1.2 + j * 0.4 + 0.003, -1.2 + (j + 1) * 0.4 - 0.003, BETON, 0.004, "y")
    else:
        m.warna = (178, 170, 156)
        m.kotak(-2, 2, -0.40, 0.10, -1.2, 1.2, BETON, 0, "y")
    return m


def pijakan(r):
    """Batu pijakan alam: lempeng bersudut tak beraturan."""
    m = Benda("pijakan", r)
    g = np.random.default_rng(5)
    n = 11 if r else 6
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1] + g.uniform(-0.12, 0.12, n)
    k = g.uniform(0.88, 1.06, n)
    P = np.stack([0.325 * np.cos(a) * k * (np.abs(np.cos(a)) ** -0.25).clip(0, 1.2), 0.225 * np.sin(a) * k * (np.abs(np.sin(a)) ** -0.25).clip(0, 1.2)], 1)
    m.warna = (158, 152, 142)
    y = lambda q, e: 0.040 + 0.004 * math.sin(q[0] * 9) + 0.003 * math.cos(q[1] * 14) - e
    A = [(q[0] * 0.93, y(q, 0), -q[1] * 0.93) for q in P]
    B = [(q[0], y(q, 0.012), -q[1]) for q in P]
    C = [(q[0] * 1.02, -0.10, -q[1] * 1.02) for q in P]      # separuh tertanam di tanah
    m.segi(A, BETON, (0, 1, 0))
    for i in range(n):
        j = (i + 1) % n
        m.segi([B[i], B[j], A[j], A[i]], BETON, np.array([(q[0], 0.35, -q[1]) / np.linalg.norm((q[0], 0.35, -q[1])) for q in (P[i], P[j], P[j], P[i])]))
        m.segi([C[i], C[j], B[j], B[i]], BETON)
    return m


def dek(r):
    m = Benda("dek", r)
    g = np.random.default_rng(6)
    papan_x(m, g, -2.0, 2.0, -1.75, 1.75, 0.30, 25, (150, 116, 84))
    for z in (-1.735, 1.735):
        m.warna = pilih(g, (138, 104, 74), 6)
        m.kotak(-1.99, 1.99, 0.04, 0.27, z - 0.012, z + 0.012, KAYU, 0.003, "")
    for x in (-1.985, 1.985):
        m.warna = pilih(g, (138, 104, 74), 6)
        m.kotak(x - 0.012, x + 0.012, 0.04, 0.27, -1.74, 1.74, KAYU, 0.003, "")
    m.warna = BETONW
    for x in (-1.8, 0, 1.8):
        for z in (-1.6, 1.6):
            m.kotak(x - 0.1, x + 0.1, 0, 0.05, z - 0.1, z + 0.1, BETON, 0, "y")
    papan_x(m, g, -0.7, 0.7, 1.76, 2.10, 0.15, 3, (146, 112, 80))
    m.warna = (130, 96, 68)
    for x in (-0.66, 0.66):
        m.kotak(x - 0.02, x + 0.02, 0, 0.122, 1.76, 2.08, KAYU, 0, "y")
    return m


def meja(r):
    m = Benda("meja", r)
    g = np.random.default_rng(7)
    m.warna = (222, 218, 208)
    m.bubut([(0.0, 0.715), (0.47, 0.715), (0.495, 0.722), (0.50, 0.738), (0.495, 0.752), (0.48, 0.758), (0.0, 0.758)], CAT, 36)
    m.warna = (60, 60, 62)
    m.bubut([(0.03, 0.03), (0.034, 0.08), (0.028, 0.12), (0.028, 0.64), (0.05, 0.70), (0.10, 0.715)], TUANG, 14)
    for k in range(4):
        a = k * math.pi / 2 + 0.785
        m.pipa([(0.02 * math.cos(a), 0.10, 0.02 * math.sin(a)), (0.16 * math.cos(a), 0.075, 0.16 * math.sin(a)), (0.29 * math.cos(a), 0.018, 0.29 * math.sin(a))], [0.02, 0.016, 0.013], TUANG, 8)
    for k in range(4):                                             # kursi: bangku berlatar bilah
        a = k * math.pi / 2 + 0.4
        m.di((math.sin(a) * 0.85, 0, math.cos(a) * 0.85), yaw=a)
        w = pilih(g, (118, 88, 62), 6)
        for i in range(6 if r else 1):
            n = 6 if r else 1
            m.warna = pilih(g, w, 5)
            m.kotak(-0.22, 0.22, 0.435, 0.455, -0.21 + 0.42 * i / n + 0.004, -0.21 + 0.42 * (i + 1) / n - 0.004, KAYU, 0.004, "")
        m.warna = (44, 44, 46)
        for x in (-0.205, 0.205):
            m.pipa([(x, 0, -0.20), (x, 0.43, -0.19)], 0.012, BAJA, 8)
            m.pipa([(x, 0, 0.235), (x, 0.43, 0.20), (x, 0.70, 0.225), (x, 0.95, 0.275)], 0.012, BAJA, 8)
            m.pipa([(x, 0.425, -0.19), (x, 0.425, 0.20)], 0.010, BAJA, 6)
        for i, y in enumerate((0.60, 0.70, 0.80, 0.90) if r else (0.76,)):
            m.warna = pilih(g, w, 5)
            h = 0.036 if r else 0.18
            z = 0.205 + (y - 0.45) * 0.14
            m.kotak(-0.20, 0.20, y - h, y + h, z, z + 0.016, KAYU, 0.004, "")
    m.di()
    return m


def payung(r):
    m = Benda("payung", r)
    m.warna = (226, 224, 218)
    m.bubut([(0.02, 0.0), (0.02, 2.50), (0.035, 2.51), (0.03, 2.54), (0.0, 2.56)], CAT, 12)
    m.warna = (150, 150, 148)
    m.bubut([(0.24, 0.0), (0.24, 0.035), (0.05, 0.07), (0.035, 0.30), (0.0, 0.30)], BETON, 20)
    n, rk = 8, 6 if r else 2
    R, y0, h = 1.35, 2.075, 0.42
    P = np.zeros((rk + 1, n * 4 + 1, 3))
    for j in range(rk + 1):
        t = 1 - j / rk
        for i in range(n * 4 + 1):
            a = 2 * math.pi * i / (n * 4)
            f = (i % 4) / 4
            ld = 1 - 0.045 * 4 * f * (1 - f) * 4 * 0.25 * 4
            q = R * t * ld
            P[j, i] = (q * math.cos(-a), y0 + h * (1 - t ** 1.18) - 0.03 * t * 4 * f * (1 - f), q * math.sin(-a))
    m.warna = (255, 255, 255)
    aa = -2 * np.pi * np.arange(n * 4 + 1) / (n * 4)
    N = np.broadcast_to(np.stack([0.32 * np.cos(aa), 1 + 0 * aa, 0.32 * np.sin(aa)], 1) / 1.05, P.shape)
    m.grid(P, KAIN, N)
    m.grid(P - [0, 0.006, 0], KAIN, -N, balik=True)
    for i in range(n):                                             # lidah kain dan rusuk
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        A, B = np.array([R * math.cos(-a0), y0, R * math.sin(-a0)]), np.array([R * math.cos(-a1), y0, R * math.sin(-a1)])
        for sg in (1, -1):
            Q = [A + [0, -0.12, 0], B + [0, -0.12, 0], B, A]
            m.segi(Q if sg > 0 else Q[::-1], KAIN)
        if r:
            m.warna = (205, 203, 198)
            m.pipa([(0.02 * math.cos(-a0), 2.44, 0.02 * math.sin(-a0)), (0.66 * math.cos(-a0), 2.30, 0.66 * math.sin(-a0)), (1.33 * math.cos(-a0), 2.06, 1.33 * math.sin(-a0))], 0.007, BAJA, 5)
            m.pipa([(0.03 * math.cos(-a0), 1.78, 0.03 * math.sin(-a0)), (0.66 * math.cos(-a0), 2.29, 0.66 * math.sin(-a0))], 0.006, BAJA, 5)
            m.warna = (255, 255, 255)
    return m


def panggangan(r):
    m = Benda("panggangan", r)
    m.warna = (26, 26, 28)
    th = np.linspace(0, math.pi / 2, 9)
    m.bubut([(0.29 * math.sin(t) + 0.0, 0.86 - 0.25 * math.cos(t)) for t in th], CAT, 32)
    m.bubut([(0.305, 0.855), (0.305, 0.872)] + [(0.29 * math.cos(t), 0.875 + 0.20 * math.sin(t)) for t in th], CAT, 32)
    m.warna = (150, 150, 152)
    m.bubut([(0.298, 0.850), (0.302, 0.856), (0.302, 0.862), (0.296, 0.866)], KROM, 32)
    m.warna = (118, 84, 56)
    m.pipa([(-0.07, 1.13, 0), (0.07, 1.13, 0)], 0.014, KAYU, 10)
    m.pipa([(0.30, 0.80, -0.06), (0.36, 0.80, -0.06), (0.36, 0.80, 0.06), (0.30, 0.80, 0.06)], 0.011, KAYU, 8)
    m.warna = (150, 150, 152)
    for x in (-0.055, 0.055):
        m.pipa([(x, 1.07, 0), (x, 1.13, 0)], 0.005, KROM, 6)
    K = [(math.sin(a), math.cos(a)) for a in (0, 2.1, 4.2)]
    for i, (s, c) in enumerate(K):
        m.pipa([(s * 0.17, 0.66, c * 0.17), (s * 0.29, 0.04 if i else 0.0, c * 0.29)], 0.011, KROM, 8)
        if i:
            m.warna = (30, 30, 30)
            m.di((s * 0.30, 0.075, c * 0.30), yaw=math.atan2(K[2][0] - K[1][0], K[2][1] - K[1][1]) + math.pi / 2)
            m.bubut([(0.02, -0.02), (0.07, -0.02), (0.075, -0.012), (0.075, 0.012), (0.07, 0.02), (0.02, 0.02)], KARET, 20, sumbu="z")
            m.di()
            m.warna = (150, 150, 152)
    y = 0.24
    J = [(s * 0.25, y, c * 0.25) for s, c in K]
    for i in range(3):
        m.pipa([J[i], J[(i + 1) % 3]], 0.005, KROM, 5)
    if r:
        for t in np.linspace(0.15, 0.85, 6):
            a, b, c = map(np.array, J)
            m.pipa([a + (b - a) * t, a + (c - a) * t], 0.0035, KROM, 4)
    return m


def ayunan(r):
    m = Benda("ayunan", r)
    m.warna = (150, 48, 34)
    for x in (-1.3, 1.3):
        for sg in (-1, 1):
            m.pipa([(x, 2.18, sg * 0.02), (x, 0.0, sg * 0.75)], 0.030, CAT, 12)
        m.pipa([(x, 0.62, -0.535), (x, 0.62, 0.535)], 0.022, CAT, 10)
    m.pipa([(-1.35, 2.2, 0), (1.35, 2.2, 0)], 0.036, CAT, 14)
    for x in (-0.6, 0.6):
        m.warna = (32, 62, 128)
        n = 7 if r else 3
        P = np.zeros((2, n, 3))
        for i in range(n):
            t = i / (n - 1) * 2 - 1
            P[:, i] = [(x + 0.225 * t, 0.50 + 0.055 * t * t - 0.02, 0.09), (x + 0.225 * t, 0.50 + 0.055 * t * t - 0.02, -0.09)]
        m.grid(P, KARET)
        m.grid(P - [0, 0.012, 0], KARET, balik=True)
        for sg, z in ((1, 0.09), (-1, -0.09)):
            Q = np.stack([P[0 if sg > 0 else 1] - [0, 0.012, 0], P[0 if sg > 0 else 1]])
            m.grid(Q, KARET, balik=sg < 0)
        m.warna = (150, 150, 152)
        for dx in (-0.225, 0.225):
            top = np.array([x + dx * 0.9, 2.165, 0])
            kaki = np.array([x + dx, 0.535, 0])
            nk = 44 if r else 0
            for i in range(nk):                                      # rantai
                a, b = top + (kaki - top) * i / nk, top + (kaki - top) * (i + 1.25) / nk
                o = np.array([0.0075, 0, 0]) if i % 2 else np.array([0, 0, 0.0075])
                m.pipa([a + o, b + o], 0.0026, KROM, 3, False)
                m.pipa([a - o, b - o], 0.0026, KROM, 3, False)
            if not nk:
                m.pipa([top, kaki], 0.007, BAJA, 4)
    return m


def trampolin(r):
    m = Benda("trampolin", r)
    n = 40 if r else 14
    m.warna = (24, 24, 26)
    a = np.linspace(0, 2 * np.pi, n + 1)
    m.segi([(1.52 * math.cos(-t), 0.875, 1.52 * math.sin(-t)) for t in a[:-1]], KAIN, (0, 1, 0))
    m.segi([(1.52 * math.cos(t), 0.871, 1.52 * math.sin(t)) for t in a[:-1]], KAIN, (0, -1, 0))
    m.warna = (40, 84, 168)                                         # bantalan pegas
    m.bubut([(1.84, 0.872), (1.86, 0.888), (1.84, 0.905), (1.60, 0.912), (1.56, 0.900), (1.56, 0.885)], KARET, n)
    m.bubut([(1.56, 0.884), (1.84, 0.871)][::-1] and [(1.84, 0.871), (1.56, 0.884)], KARET, n)
    m.warna = (150, 150, 152)
    J = [(1.80 * math.cos(t), 0.845, 1.80 * math.sin(t)) for t in a]
    m.pipa(J, 0.021, BAJA, 8, False)
    if r:
        for t in a[:-1]:
            for q in (0, 0.5):
                b = t + q * 2 * math.pi / n
                m.pipa([(1.52 * math.cos(b), 0.873, 1.52 * math.sin(b)), (1.79 * math.cos(b), 0.858, 1.79 * math.sin(b))], 0.006, KROM, 4, False)
    for k in range(4):                                             # kaki W
        b = k * math.pi / 2 + math.pi / 4
        f = lambda q, y, R=1.80: (R * math.cos(b + q), y, R * math.sin(b + q))
        m.pipa([f(-0.36, 0.83), f(-0.33, 0.05), f(-0.30, 0.021), f(0.30, 0.021), f(0.33, 0.05), f(0.36, 0.83)], 0.019, BAJA, 8)
    return m


def daun_jendela(r):
    """Sepasang daun jendela berkisi, lebar 0,60 tinggi 1,50; warna dari instans."""
    m = Benda("daun_jendela", r)
    m.warna = (255, 255, 255)
    for sg in (-1, 1):
        x = sg * 1.0
        for a, b in ((x - 0.30, x - 0.235), (x + 0.235, x + 0.30)):
            m.kotak(a, b, -0.75, 0.75, 0.006, 0.042, CAT, 0.005, "z")
        for y0, y1 in ((-0.75, -0.655), (-0.045, 0.045), (0.67, 0.75)):
            m.kotak(x - 0.235, x + 0.235, y0, y1, 0.006, 0.040, CAT, 0.004, "zxX")
        for y0, y1 in ((-0.655, -0.045), (0.045, 0.67)):
            n = 16 if r else 4
            h = (y1 - y0) / n
            for i in range(n):
                y = y0 + i * h
                m.segi([(x - 0.235, y - h * 0.10, 0.036), (x + 0.235, y - h * 0.10, 0.036), (x + 0.235, y + h * 1.05, 0.013), (x - 0.235, y + h * 1.05, 0.013)], CAT, (0, 0.52, 0.85))
                if r:
                    m.segi([(x - 0.235, y - h * 0.10, 0.013), (x + 0.235, y - h * 0.10, 0.013), (x + 0.235, y - h * 0.10, 0.036), (x - 0.235, y - h * 0.10, 0.036)], CAT, (0, -1, 0))
        if r:
            m.kotak(x - 0.006, x + 0.006, -0.62, 0.62, 0.040, 0.050, CAT, 0.002, "z")
            for y in (-0.55, 0.55):                                  # engsel
                xe = x - sg * 0.30
                m.kotak(min(xe, xe - sg * 0.03), max(xe, xe - sg * 0.03), y - 0.04, y + 0.04, 0.0, 0.046, BAJA, 0.003, "z")
    return m


def _kotak_bunga(nama, r, warna):
    m = Benda(nama, r)
    g = np.random.default_rng(len(nama) + ord(nama[-1]))
    m.warna = (142, 108, 76)
    m.kotak(-0.72, 0.72, 0.0, 0.185, 0.0, 0.215, KAYU, 0.006, "z")
    for i in range(2 if r else 0):
        m.warna = pilih(g, (132, 98, 68), 5)
        m.kotak(-0.725, 0.725, 0.03 + i * 0.075, 0.09 + i * 0.075, 0.215, 0.223, KAYU, 0.003, "z")
    m.warna = (120, 88, 60)
    m.kotak(-0.74, 0.74, 0.185, 0.205, -0.0, 0.24, KAYU, 0.004, "z")
    m.warna = (44, 32, 22)
    m.segi([(-0.70, 0.196, 0.20), (0.70, 0.196, 0.20), (0.70, 0.196, 0.02), (-0.70, 0.196, 0.02)], BETON, (0, 1, 0))
    m.warna = (36, 36, 38)
    for x in (-0.5, 0.5):
        m.kotak(x - 0.012, x + 0.012, -0.10, 0.0, 0.0, 0.012, BAJA, 0, "z")
        m.pipa([(x, -0.09, 0.01), (x, -0.03, 0.12), (x, 0.0, 0.19)], 0.008, BAJA, 5)
    nd, nb = (330, 46) if r else (60, 16)
    for i in range(nd):
        x = g.uniform(-0.70, 0.70)
        t = g.random()
        jt = g.random() < 0.30                                      # sebagian menjuntai di muka kotak
        p = np.array([x, 0.20 + 0.17 * t, 0.12 + g.normal(0, 0.06)]) if not jt else np.array([x, 0.23 - 0.20 * t, 0.235 + 0.02 * g.random()])
        daun(m, g, p, (0.045 + 0.03 * g.random()) * (1 if r else 2.0), pilih(g, (66, 104, 44), 16), (g.normal(0, 0.6), 0.7 if not jt else -0.4, 0.6))
    for i in range(nb):
        x = -0.68 + 1.36 * (i + g.random()) / nb
        jt = g.random() < 0.28
        p = np.array([x, 0.33 + 0.09 * g.random(), 0.13 + g.normal(0, 0.055)]) if not jt else np.array([x, 0.21 - 0.12 * g.random(), 0.262])
        w = warna[g.integers(len(warna))]
        bunga(m, g, p, 0.030 * (1 if r else 1.6), pilih(g, w, 10), (238, 206, 90))
    return m


def kotak_bunga_a(r):
    return _kotak_bunga("kotak_bunga_a", r, [(206, 42, 44), (226, 92, 132), (240, 234, 228)])


def kotak_bunga_b(r):
    return _kotak_bunga("kotak_bunga_b", r, [(240, 196, 46), (150, 98, 190), (242, 240, 236)])


def talang(r):
    """Talang seng profil K sepanjang 1 m (ditarik), dengan dinding dalam."""
    m = Benda("talang", r)
    m.warna = (255, 255, 255)
    p = [(-0.062, 0.0), (-0.062, -0.112), (0.022, -0.115), (0.030, -0.100), (0.030, -0.080), (0.052, -0.055), (0.066, -0.040), (0.066, -0.012), (0.074, -0.004), (0.074, 0.0)] if r else [(-0.062, 0.0), (-0.062, -0.112), (0.025, -0.115), (0.066, -0.040), (0.072, 0.0)]
    for (z0, y0), (z1, y1) in zip(p[:-1], p[1:]):
        for t, sg in ((0.0, 1), (0.0012, -1)):
            Q = [(-0.5, y0, z0), (0.5, y0, z0), (0.5, y1, z1), (-0.5, y1, z1)]
            m.segi(Q if sg > 0 else Q[::-1], CAT)
    for x, sg in ((-0.5, -1), (0.5, 1)):                            # tutup ujung
        q = [(x, y, z) for z, y in p]
        c = (x, -0.05, 0.0)
        for i in range(len(q) - 1):
            for t in (1, -1):
                Q = [c, q[i], q[i + 1]]
                m.segi(Q if t > 0 else Q[::-1], CAT)
    return m


def pipa_turun(r):
    m = Benda("pipa_turun", r)
    m.warna = (255, 255, 255)
    n = 16 if r else 6
    for i in range(n):                                             # penampang persegi membulat bergelombang 6 x 6 cm
        f = lambda t: (0.040 * (1.0 + 0.10 * math.cos(4 * t + math.pi)) * math.cos(t), 0.040 * (1.0 + 0.10 * math.cos(4 * t + math.pi)) * math.sin(t))
        a, b = f(-2 * math.pi * i / n), f(-2 * math.pi * (i + 1) / n)
        m.segi([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], 1, b[1]), (a[0], 1, a[1])], CAT, np.array([(q[0], 0, q[1]) / np.linalg.norm(q) for q in (a, b, b, a)]))
    return m


def siku_talang(r):
    m = Benda("siku_talang", r)
    m.warna = (255, 255, 255)
    m.pipa([(0, 0, 0.0), (0, 0, 1.0)], 0.041, CAT, 14)
    return m


def kotak_surat(r):
    """Kotak surat terowongan di tiang kayu, pintu depan, bendera merah."""
    m = Benda("kotak_surat_rumah", r)
    m.warna = (96, 74, 54)
    m.kotak(-0.045, 0.045, 0, 1.02, -0.045, 0.045, KAYU, 0.006, "y")
    m.kotak(-0.035, 0.035, 0.93, 1.0, -0.17, 0.19, KAYU, 0.005, "")
    m.kotak(-0.10, 0.10, 1.02, 1.04, -0.20, 0.20, KAYU, 0.004, "")
    m.warna = (255, 255, 255)
    n = 12 if r else 5
    q = [(-0.105, 1.04), (-0.105, 1.22)] + [(-0.105 * math.cos(t), 1.22 + 0.105 * math.sin(t)) for t in np.linspace(0, math.pi, n)][1:-1] + [(0.105, 1.22), (0.105, 1.04)]
    for (x0, y0), (x1, y1) in zip(q[:-1], q[1:]):
        nr = lambda x, y: np.array([x, max(y - 1.22, 0.0), 0]) / max(np.linalg.norm([x, max(y - 1.22, 0.0)]), 1e-9)
        m.segi([(x0, y0, 0.21), (x1, y1, 0.21), (x1, y1, -0.21), (x0, y0, -0.21)], CAT, np.array([nr(x0, y0), nr(x1, y1), nr(x1, y1), nr(x0, y0)]))
    F = [(x, y) for x, y in q]
    m.segi([(x, y, 0.21) for x, y in F[::-1]], CAT, (0, 0, 1))
    m.segi([(x, y, -0.21) for x, y in F], CAT, (0, 0, -1))
    G = [(x * 1.05, 1.13 + (y - 1.13) * 1.04) for x, y in F]                # pintu depan
    m.segi([(x, y, 0.222) for x, y in G[::-1]], CAT, (0, 0, 1))
    for (x0, y0), (x1, y1) in zip(G, G[1:] + G[:1]):
        m.segi([(x0, y0, 0.200), (x0, y0, 0.222), (x1, y1, 0.222), (x1, y1, 0.200)], CAT)
    m.warna = (160, 160, 160)
    m.kotak(-0.018, 0.018, 1.285, 1.31, 0.222, 0.240, KROM, 0.004, "z")
    m.warna = (190, 30, 26)
    m.kotak(0.106, 0.112, 1.10, 1.30, -0.05, -0.03, BAJA, 0, "")
    m.kotak(0.106, 0.112, 1.25, 1.30, -0.05, 0.05, BAJA, 0, "")
    return m


DAFTAR = [beranda, kanopi, pergola, teras, pijakan, dek, meja, payung, panggangan, ayunan, trampolin, daun_jendela, kotak_bunga_a, kotak_bunga_b, talang, pipa_turun, siku_talang, kotak_surat]

if __name__ == "__main__":
    simpan(sys.argv[1], "Halaman", DAFTAR, 40)
