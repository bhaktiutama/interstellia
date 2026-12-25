"""Benda pengisi lahan kosong: pagar, semak, kebun, gudang kecil, taman bermain, lapangan basket, kios, rak sepeda, meja piknik, gazebo, dan lainnya. Ukuran memakai ukuran umum benda aslinya.

python -I isian.py <folder> [nama ...]     isian_<nama>.glb, dua tingkat detail; letaknya dihitung game/ekspor/isian.py, dipasang scripts/isian_kota.gd.
Kerangka: x lebar, y atas, muka depan -z, pangkal di tanah. Bahan mengikuti shaders/perabot.gdshader (12 kain berwarna instans, 13 tumbuhan dan hasil bumi, 14 semak rapat).
"""
import math
import os
import sys

_D = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_D, os.path.join(_D, "..", "monumen")]
import numpy as np
from benda import BAJA, BETON, CAT, GRANIT, KACA, KAIN, KARET, KAYU, KROM, NYALA, TUANG, simpan
from lapak import BUAH, WARNA, Lp, ubah

TP = 2 * math.pi
CEDAR, PUTIH, HITAM, HIJAU = (150, 118, 84), (232, 228, 218), (40, 42, 44), (74, 112, 46)
DAUN = 14                                      # daun rapat: pola daun dari shader, untuk semak terpangkas
RNG = lambda n: np.random.default_rng(n)


def _daun(m, rng, c, r, n, w, uk=0.05):
    """Rumpun daun kecil di permukaan bola pipih c, r."""
    for i in range(n):
        a, b = rng.uniform(0, TP), math.acos(rng.uniform(-0.35, 1))
        d = np.array([math.sin(b) * math.sin(a), math.cos(b), math.sin(b) * math.cos(a)])
        p = np.asarray(c) + d * np.asarray(r) * rng.uniform(0.80, 1.06)
        t = np.cross(d, rng.normal(0, 1, 3))
        t /= np.linalg.norm(t) + 1e-9
        e = np.cross(d, t)
        s = uk * rng.uniform(0.7, 1.35)
        o = d * s * 0.45
        m.warna = ubah(rng, w, 14)
        P = [p - t * s, p + e * s * 0.42 + o * 0.5, p + t * s + o, p - e * s * 0.42 + o * 0.5]
        nn = d * 0.8 + np.array([0, 0.35, 0])
        m.segi(P, BUAH, nn / np.linalg.norm(nn))
        m.segi(P[::-1], BUAH, nn / np.linalg.norm(nn))


def pagar_kayu(r):
    """Panel pagar papan rapat 2,4 x 1,8 m."""
    m, g = Lp("isian_pagar_kayu", r), RNG(1)
    n = 16 if r else 1
    for i in range(n):
        x0, x1 = -1.2 + 2.4 * i / n, -1.2 + 2.4 * (i + 1) / n
        m.warna = ubah(g, CEDAR, 16)
        h = 1.78 + (g.uniform(-0.012, 0.012) if r else 0)
        m.kotak(x0 + (0.004 if r else 0), x1 - (0.004 if r else 0), 0.06, h, -0.010, 0.010, KAYU, 0.003 if r else 0, "")
    m.warna = (132, 104, 74)
    for y in (0.32, 0.95, 1.55) if r else ():
        m.kotak(-1.2, 1.2, y - 0.045, y + 0.045, 0.010, 0.050, KAYU, 0.004)
    m.kotak(-1.25, -1.15, 0, 1.86, -0.05 + 0.03, 0.05 + 0.03, KAYU, 0.006 if r else 0, "y")
    if r:
        m.kotak(-1.27, -1.13, 1.86, 1.885, -0.04, 0.10, KAYU, 0.006)
    return m


def pagar_piket(r):
    """Panel pagar piket putih 2,4 x 1,05 m."""
    m = Lp("isian_pagar_piket", r)
    m.warna = PUTIH
    n = 17 if r else 9
    for i in range(n):
        x = -1.2 + 2.4 * (i + 0.5) / n
        w = 0.036 if r else 0.06
        m.kotak(x - w, x + w, 0.07, 0.94, -0.009, 0.009, CAT, 0.002 if r else 0, "Y")
        for sg in (1, -1):
            P = [(x - w, 0.94, sg * 0.009), (x + w, 0.94, sg * 0.009), (x, 1.02, sg * 0.009)]
            m.segi(P if sg > 0 else P[::-1], CAT)
        if r:
            m.segi([(x - w, 0.94, -0.009), (x - w, 0.94, 0.009), (x, 1.02, 0.009), (x, 1.02, -0.009)], CAT)
            m.segi([(x + w, 0.94, 0.009), (x + w, 0.94, -0.009), (x, 1.02, -0.009), (x, 1.02, 0.009)], CAT)
    for y in (0.28, 0.76):
        m.kotak(-1.2, 1.2, y - 0.04, y + 0.04, 0.009, 0.047, CAT, 0.003 if r else 0)
    m.kotak(-1.25, -1.15, 0, 1.08, -0.03, 0.07, CAT, 0.005 if r else 0, "y")
    if r:
        m.kotak(-1.27, -1.13, 1.08, 1.10, -0.05, 0.09, CAT, 0.004)
        P = [(-1.26, 1.10, 0.08), (-1.14, 1.10, 0.08), (-1.2, 1.16, 0.02)]
        for q in range(4):
            a, b = [(-1.26, 0.08), (-1.14, 0.08), (-1.14, -0.04), (-1.26, -0.04)][q], [(-1.14, 0.08), (-1.14, -0.04), (-1.26, -0.04), (-1.26, 0.08)][q]
            m.segi([(a[0], 1.10, a[1]), (b[0], 1.10, b[1]), (-1.2, 1.16, 0.02)], CAT)
    return m


def semak(r):
    """Pagar semak terpangkas 2,4 x 0,8 x 1,2 m."""
    m, g = Lp("isian_semak", r), RNG(3)
    nu, nv = (18, 8) if r else (8, 4)
    for sg in (1, -1):
        G = np.zeros((nv + 1, nu + 1, 3))
        for j in range(nv + 1):
            for i in range(nu + 1):
                x, y = -1.22 + 2.44 * i / nu, 1.14 * j / nv
                z = 0.36 - 0.10 * (j / nv) ** 3 + 0.030 * math.sin(i * 2.1 + j * 1.3) + 0.022 * math.sin(i * 4.7 + j * 2.9)
                G[j, i] = (x, y, z * sg)
        m.warna = (44, 72, 28)
        m.grid(G, DAUN, balik=sg < 0)
    m.warna = (62, 96, 36)
    m.grid(np.array([[(-1.22 + 2.44 * i / nu, 1.14 + 0.03 * math.sin(math.pi * j / 3), 0.26 - 0.52 * j / 3) for i in range(nu + 1)] for j in range(4)]), DAUN)
    for sx in (-1, 1):
        P = [(sx * 1.22, 0, -0.34), (sx * 1.22, 0, 0.34), (sx * 1.22, 1.14, 0.26), (sx * 1.22, 1.14, -0.26)]
        m.warna = (44, 72, 28)
        m.segi(P if sx < 0 else P[::-1], DAUN)
    N = 1700 if r else 260
    uk = 0.030 if r else 0.075
    for i in range(N):
        f = g.random()
        x = g.uniform(-1.22, 1.22)
        if f < 0.78:
            sg = 1 if g.random() < 0.5 else -1
            y = g.uniform(0.02, 1.15)
            p, d = np.array([x, y, sg * (0.37 - 0.10 * (y / 1.14) ** 3)]), np.array([0, 0.25, sg])
        else:
            p, d = np.array([x, 1.16, g.uniform(-0.27, 0.27)]), np.array([0, 1.0, 0])
        d = d / np.linalg.norm(d)
        t = np.cross(d, g.normal(0, 1, 3))
        t /= np.linalg.norm(t)
        e = np.cross(d, t)
        s = uk * g.uniform(0.7, 1.4)
        o = d * s * g.uniform(0.2, 0.9)
        m.warna = ubah(g, (84, 126, 48) if p[1] > 0.8 else (66, 104, 40), 16)
        m.segi([p - t * s, p + e * s * 0.45 + o * 0.6, p + t * s + o, p - e * s * 0.45 + o * 0.6], DAUN, d)
    return m


def kebun(r):
    """Petak kebun angkat 2,4 x 1,2 m berisi sayuran, tomat berpenyangga, dan label."""
    m, g = Lp("isian_kebun", r), RNG(4)
    m.warna = (146, 108, 70)
    for y in (0.0, 0.19):
        for z in (-0.6, 0.56):
            m.warna = ubah(g, (146, 108, 70))
            m.kotak(-1.2, 1.2, y, y + 0.185, z, z + 0.04, KAYU, 0.004 if r else 0, "")
        for x in (-1.2, 1.16):
            m.kotak(x, x + 0.04, y, y + 0.185, -0.56, 0.56, KAYU, 0.004 if r else 0, "")
    n = (14, 7) if r else (4, 2)
    m.warna = (62, 46, 34)
    m.grid(np.array([[(-1.16 + 2.32 * i / n[0], 0.33 + 0.018 * math.sin(i * 1.9 + j * 2.7), 0.56 - 1.12 * j / n[1]) for i in range(n[0] + 1)] for j in range(n[1] + 1)]), BUAH)
    for i in range(6):                                        # selada dan kubis
        for z in (-0.36, -0.02):
            c = (-1.0 + 0.24 * i, 0.38, z)
            w = (120, 160, 62) if (i + (z > -0.2)) % 2 else (96, 70, 92)
            if r:
                for lp in range(3):
                    for q in range(7):
                        a = TP * (q + 0.5 * lp) / 7 + g.uniform(-0.1, 0.1)
                        R = 0.115 - 0.032 * lp
                        m.di((c[0], 0.33, z), a)
                        m.warna = ubah(g, w)
                        P = np.array([[((u - 1.5) * R * 0.42 * math.sin(math.pi * (0.2 + 0.7 * v / 3)), 0.02 + (0.03 + 0.05 * lp) * v / 3 + 0.015 * math.sin(math.pi * v / 3), R * v / 3) for u in range(4)] for v in range(4)])
                        m.grid(P, BUAH, balik=True)
                        m.grid(P - [0, 0.002, 0], BUAH)
                m.di()
            else:
                m.bola(c, (0.11, 0.07, 0.11), w)
    for i in range(3):                                        # tomat di tonggak
        x = 0.62 + 0.22 * i
        m.warna = (150, 126, 88)
        m.pipa([(x, 0.3, 0.30), (x, 1.35, 0.30)], 0.011, KAYU, 6)
        if r:
            _daun(m, g, (x, 0.80, 0.30), (0.13, 0.42, 0.13), 150, (70, 108, 42), 0.040)
            for q in range(8):
                m.bola((x + g.uniform(-0.1, 0.1), g.uniform(0.5, 1.0), 0.30 + g.uniform(-0.1, 0.1)), 0.026, (190, 40, 24) if q % 3 else (120, 150, 40), BUAH, 8, 5)
        else:
            m.bola((x, 0.80, 0.30), (0.13, 0.42, 0.13), (70, 108, 42))
    for i in range(12 if r else 3):                            # daun bawang
        x = -1.05 + 0.13 * i if r else -1 + 0.6 * i
        for q in range(5 if r else 1):
            m.warna = ubah(g, (86, 130, 56))
            a = g.uniform(0, TP)
            m.pipa([(x, 0.33, 0.36), (x + 0.015 * math.cos(a), 0.47, 0.36 + 0.015 * math.sin(a)), (x + 0.06 * math.cos(a), 0.60, 0.36 + 0.06 * math.sin(a))], [0.004, 0.0035, 0.001], BUAH, 4, False)
    return m


def gudang_kebun(r):
    """Gudang kebun kayu 2,4 x 3,0 m."""
    m, g = Lp("isian_gudang_kebun", r), RNG(5)
    W, D, H = 1.2, 1.5, 2.05
    m.warna = (120, 118, 112)
    m.kotak(-W - 0.03, W + 0.03, 0, 0.12, -D - 0.03, D + 0.03, BETON, 0.01, "y")
    n = 16 if r else 1
    for sg in (-1, 1):
        for i in range(n):
            a, b = -W + 2 * W * i / n, -W + 2 * W * (i + 1) / n
            m.warna = ubah(g, (112, 128, 122), 8)
            t = H + 0.75 * (1 - abs((a + b) / 2) / W) if r else H
            m.kotak(a, b - (0.006 if r else 0), 0.12, t, min(sg * D, sg * (D - 0.03)), max(sg * D, sg * (D - 0.03)), KAYU, 0.002 if r else 0, "y")
        for i in range(n + 4 if r else 1):
            k = n + 4 if r else 1
            a, b = -D + 2 * D * i / k, -D + 2 * D * (i + 1) / k
            m.warna = ubah(g, (112, 128, 122), 8)
            m.kotak(min(sg * W, sg * (W - 0.03)), max(sg * W, sg * (W - 0.03)), 0.12, H, a, b - (0.006 if r else 0), KAYU, 0.002 if r else 0, "y")
    if not r:
        for sg in (-1, 1):
            P = [(-W, H, sg * D), (W, H, sg * D), (0, H + 0.75, sg * D)]
            m.segi(P if sg > 0 else P[::-1], KAYU)
    for sg in (-1, 1):                                          # atap sirap
        k = 9 if r else 1
        for i in range(k):
            f0, f1 = i / k, (i + 1) / k
            xa, xb = sg * (W + 0.14) * (1 - f0), sg * (W + 0.14) * (1 - f1)
            ya, yb = H - 0.09 + 0.88 * f0, H - 0.09 + 0.88 * f1
            m.warna = ubah(g, (84, 76, 70), 8)
            P = [(xa, ya + 0.022, -D - 0.12), (xa, ya + 0.022, D + 0.12), (xb, yb + 0.008, D + 0.12), (xb, yb + 0.008, -D - 0.12)]
            m.segi(P if sg < 0 else P[::-1], KAYU)
            m.segi([(xa, ya - 0.01, -D - 0.12), (xa, ya - 0.01, D + 0.12), (xa, ya + 0.022, D + 0.12), (xa, ya + 0.022, -D - 0.12)][::1 if sg < 0 else -1], KAYU)
        m.warna = (190, 184, 170)
        P = [(sg * (W + 0.14), H - 0.10, -D - 0.12), (sg * (W + 0.14), H - 0.10, D + 0.12), (0, H + 0.78, D + 0.12), (0, H + 0.78, -D - 0.12)]
        m.segi(P[::-1] if sg < 0 else P, KAYU)
    m.warna = (214, 208, 194)
    m.kotak(-0.55, 0.55, 0.14, 1.98, -D - 0.035, -D, KAYU, 0.004 if r else 0, "z")
    if r:
        m.warna = (150, 62, 48)
        for x0, x1 in ((-0.47, -0.01), (0.01, 0.47)):
            m.kotak(x0, x1, 0.18, 1.90, -D - 0.055, -D - 0.03, KAYU, 0.004, "")
            m.kotak(x0 + 0.03, x1 - 0.03, 1.0, 1.08, -D - 0.075, -D - 0.05, KAYU, 0.003, "")
        m.warna = HITAM
        for x in (-0.05, 0.05):
            m.pipa([(x, 0.95, -D - 0.06), (x, 0.95, -D - 0.10), (x, 1.13, -D - 0.10), (x, 1.13, -D - 0.06)], 0.008, TUANG, 6)
        m.warna = (60, 72, 80)
        m.kotak(W, W + 0.012, 1.05, 1.65, -0.35, 0.35, KACA, 0, "")
        m.warna = (214, 208, 194)
        for a in ((1.01, 1.05, -0.40, 0.40), (1.65, 1.69, -0.40, 0.40), (1.05, 1.65, -0.40, -0.35), (1.05, 1.65, 0.35, 0.40), (1.05, 1.65, -0.015, 0.015)):
            m.kotak(W, W + 0.03, a[0], a[1], a[2], a[3], KAYU, 0.003, "")
    return m


def meja_piknik(r):
    """Meja piknik kayu 1,8 m dengan bangku menyatu."""
    m, g = Lp("isian_meja_piknik", r), RNG(6)
    for i in range(5):
        z = -0.355 + 0.1775 * i
        m.warna = ubah(g, (156, 120, 82), 10)
        m.kotak(-0.9, 0.9, 0.71, 0.75, z - 0.083, z + 0.083, KAYU, 0.004 if r else 0, "")
    for sg in (-1, 1):
        for q in (0.60, 0.77):
            m.warna = ubah(g, (156, 120, 82), 10)
            m.kotak(-0.9, 0.9, 0.41, 0.45, sg * q - 0.08, sg * q + 0.08, KAYU, 0.004 if r else 0, "")
    m.warna = (136, 102, 68)
    for x in (-0.62, 0.62):
        m.kotak(x - 0.02, x + 0.02, 0.33, 0.41, -0.84, 0.84, KAYU, 0.004 if r else 0, "")
        m.kotak(x - 0.02, x + 0.02, 0.63, 0.71, -0.42, 0.42, KAYU, 0.004 if r else 0, "")
        for sg in (-1, 1):
            m.pipa([(x + 0.03, 0.0, sg * 0.70), (x + 0.03, 0.70, sg * 0.22)], 0.034, KAYU, 4)
    return m


def gazebo(r):
    """Gazebo segi enam, jari-jari 2,4 m."""
    m, g = Lp("isian_gazebo", r), RNG(7)
    m.warna = (170, 164, 152)
    A = [TP * i / 6 for i in range(6)]
    for i in range(6):                                          # lantai papan di atas tapak
        a, b = A[i], A[(i + 1) % 6]
        P = [(0, 0.30, 0), (2.4 * math.sin(a), 0.30, 2.4 * math.cos(a)), (2.4 * math.sin(b), 0.30, 2.4 * math.cos(b))]
        m.warna = (150, 118, 84)
        m.segi(P, KAYU)
        m.warna = PUTIH
        m.segi([(2.4 * math.sin(a), 0, 2.4 * math.cos(a)), (2.4 * math.sin(b), 0, 2.4 * math.cos(b)), (2.4 * math.sin(b), 0.30, 2.4 * math.cos(b)), (2.4 * math.sin(a), 0.30, 2.4 * math.cos(a))], KAYU)
        m.di((2.2 * math.sin(a), 0.30, 2.2 * math.cos(a)), a)
        m.kotak(-0.06, 0.06, 0, 2.45, -0.06, 0.06, CAT, 0.01 if r else 0, "y")
        m.di()
        c = (a + b) / 2 if i < 5 else a + TP / 12
        L = 2.2 * math.sin(TP / 12)
        d = 2.2 * math.cos(TP / 12)
        m.di((d * math.sin(c), 0.30, d * math.cos(c)), c)
        m.kotak(-L, L, 2.30, 2.45, -0.04, 0.04, CAT, 0.006 if r else 0, "xX")
        if r:
            for sg in (-1, 1):
                J = [(sg * L, 1.85, 0), (sg * (L - 0.20), 2.16, 0), (sg * (L - 0.52), 2.30, 0)]
                m.pipa(J, 0.022, CAT, 6)
        if i != 3:
            m.kotak(-L, L, 0.86, 0.92, -0.035, 0.035, CAT, 0.006 if r else 0, "xX")
            m.kotak(-L, L, 0.12, 0.17, -0.025, 0.025, CAT, 0, "xX")
            for q in range(11 if r else 3):
                k = 11 if r else 3
                x = -L + 2 * L * (q + 0.5) / k
                m.kotak(x - 0.018, x + 0.018, 0.17, 0.86, -0.018, 0.018, CAT, 0, "yY")
            m.warna = (150, 118, 84)
            m.kotak(-L + 0.1, L - 0.1, 0.42, 0.46, -0.50, -0.10, KAYU, 0.005 if r else 0, "")
            m.warna = PUTIH
        m.di()
    for i in range(6):                                          # atap berlapis sirap dan kubah kecil
        a, b = A[i], A[i] + TP / 6
        k = 8 if r else 1
        for q in range(k):
            r0, r1 = 2.75 * (1 - q / k) + 0.18, 2.75 * (1 - (q + 1) / k) + 0.18
            y0, y1 = 2.42 + 1.25 * q / k + 0.02, 2.42 + 1.25 * (q + 1) / k
            m.warna = ubah(g, (74, 92, 82), 7)
            m.segi([(r0 * math.sin(a), y0, r0 * math.cos(a)), (r0 * math.sin(b), y0, r0 * math.cos(b)), (r1 * math.sin(b), y1, r1 * math.cos(b)), (r1 * math.sin(a), y1, r1 * math.cos(a))], KAYU)
        m.warna = (206, 200, 186)
        m.segi([(2.93 * math.sin(a), 2.41, 2.93 * math.cos(a)), (0, 3.62, 0), (2.93 * math.sin(b), 2.41, 2.93 * math.cos(b))], KAYU)
    m.warna = (74, 92, 82)
    m.di((0, 3.66, 0))
    m.putar_([(0.20, 0), (0.20, 0.22), (0.27, 0.25), (0.16, 0.42), (0.04, 0.52), (0.035, 0.72), (0.0, 0.74)], CAT, 16)
    m.di()
    return m


def bermain(r):
    """Menara bermain: panggung 1,5 m beratap, perosotan, jembatan tali, tangga panjat, dan ayunan ban. Tapak 7 x 4 m."""
    m, g = Lp("isian_bermain", r), RNG(8)
    n = 8 if r else 5
    BIRU, KUNING, MERAH = (36, 84, 150), (226, 172, 40), (188, 48, 36)
    m.warna = (178, 148, 104)                                     # serpihan kayu di tanah
    k = 18 if r else 8
    m.grid(np.array([[(3.9 * rr * math.sin(TP * i / k), 0.02 + 0.02 * (1 - rr), 2.7 * rr * math.cos(TP * i / k)) for i in range(k + 1)] for rr in (1.0, 0.6, 0.0)]), KAYU)
    for x in (-1.9, -0.7):
        for z in (-0.6, 0.6):
            m.warna = (150, 108, 68)
            m.kotak(x - 0.05, x + 0.05, 0, 3.0, z - 0.05, z + 0.05, KAYU, 0.008 if r else 0, "y")
    m.warna = (164, 124, 82)
    m.kotak(-1.95, -0.65, 1.45, 1.50, -0.65, 0.65, KAYU, 0.005 if r else 0, "")
    for sg in (-1, 1):
        m.warna = WARNA_ATAP = (255, 255, 255)
        P = [(-2.1, 2.72, sg * 0.85), (-0.5, 2.72, sg * 0.85), (-0.5, 3.42, 0), (-2.1, 3.42, 0)]
        m.segi(P if sg > 0 else P[::-1], WARNA)
        P = [(p[0], p[1] - 0.02, p[2]) for p in P]
        m.segi(P[::-1] if sg > 0 else P, WARNA)
        m.warna = KUNING
        m.kotak(-1.95, -0.65, 2.18, 2.24, sg * 0.6 - 0.03, sg * 0.6 + 0.03, CAT, 0.005 if r else 0, "")
        for q in range(7 if r else 2):
            x = -1.8 + q * (0.167 if r else 1.0)
            m.pipa([(x, 1.5, sg * 0.6), (x, 2.18, sg * 0.6)], 0.014, CAT, 6 if r else 4)
    N = 14 if r else 5                                               # perosotan bergelombang ke +x
    S = [(-0.65 + 2.5 * t, 1.50 - 1.22 * (t ** 1.15) - 0.05 * math.sin(math.pi * 2 * t) * (1 - t)) for t in np.linspace(0, 1, N)] + [(2.35, 0.26)]
    pr = [(-0.30, 0.20), (-0.27, 0.20), (-0.25, 0.03), (-0.12, 0.0), (0.12, 0.0), (0.25, 0.03), (0.27, 0.20), (0.30, 0.20)] if r else [(-0.28, 0.18), (-0.24, 0.0), (0.24, 0.0), (0.28, 0.18)]
    G = np.array([[(x, y + dy, z) for z, dy in pr] for x, y in S])
    m.warna = MERAH
    m.grid(G, KROM if False else CAT)
    m.grid(G - [0, 0.012, 0], CAT, balik=True)
    m.warna = BIRU
    m.pipa([(1.1, 0, -0.3), (1.1, 0.78, -0.3)], 0.025, CAT, n)
    m.pipa([(1.1, 0, 0.3), (1.1, 0.78, 0.3)], 0.025, CAT, n)
    for q in range(6):                                                # dinding panjat di muka -x
        y = 0.25 + 0.22 * q
        m.warna = [MERAH, KUNING, BIRU][q % 3]
        m.pipa([(-1.95 - 0.55 * (1 - y / 1.5), y, -0.45), (-1.95 - 0.55 * (1 - y / 1.5), y, 0.45)], 0.018, CAT, n)
    m.warna = (150, 108, 68)
    for z in (-0.45, 0.45):
        m.pipa([(-2.5, 0, z), (-1.95, 1.5, z)], 0.035, KAYU, n)
    m.warna = BIRU                                                     # rangka ayunan
    for sg in (-1, 1):
        m.pipa([(3.6, 0, sg * 0.9 + 0.0), (3.35, 2.3, 0)], 0.035, CAT, n) if False else None
    m.pipa([(-0.7, 2.3, 1.9), (-3.0, 2.3, 1.9)], 0.04, CAT, n)
    for x in (-0.7, -3.0):
        for z in (1.35, 2.45):
            m.pipa([(x, 0, z), (x, 2.3, 1.9)], 0.032, CAT, n)
    for x in (-1.35, -2.3):
        m.warna = (120, 122, 126)
        for sg in (-1, 1):
            m.pipa([(x + sg * 0.22, 2.28, 1.9), (x + sg * 0.20, 0.52, 1.9)], 0.006, BAJA, 4, False)
        m.warna = HITAM
        m.kotak(x - 0.23, x + 0.23, 0.49, 0.52, 1.81, 1.99, KARET, 0.006 if r else 0, "")
    return m


def basket(r):
    """Tiang ring basket; ring 3,05 m, papan 1,8 x 1,05 m."""
    m = Lp("isian_basket", r)
    n = 12 if r else 5
    m.warna = (70, 74, 80)
    m.pipa([(0, 0, 0), (0, 2.9, 0), (0, 3.35, -0.25), (0, 3.45, -0.95)], 0.055, BAJA, n)
    m.kotak(-0.2, 0.2, 0, 0.03, -0.2, 0.2, BAJA, 0.004, "y")
    m.warna = (238, 238, 234)
    m.kotak(-0.9, 0.9, 2.90, 3.95, -1.02, -0.98, CAT, 0.006 if r else 0, "")
    m.warna = (196, 44, 30)
    for a in ((-0.32, 0.32, 3.15, 3.20), (-0.32, 0.32, 3.57, 3.62), (-0.32, -0.27, 3.20, 3.57), (0.27, 0.32, 3.20, 3.57), (-0.89, 0.89, 2.91, 2.96), (-0.89, 0.89, 3.89, 3.94), (-0.89, -0.84, 2.96, 3.89), (0.84, 0.89, 2.96, 3.89)):
        m.kotak(a[0], a[1], a[2], a[3], -1.024, -1.02, CAT, 0, "")
    k = 20 if r else 10
    m.warna = (214, 78, 24)
    R = [(0.228 * math.sin(TP * i / k), 3.05, -1.40 + 0.228 * math.cos(TP * i / k)) for i in range(k + 1)]
    m.pipa(R, 0.010, CAT, 6 if r else 4, False)
    m.kotak(-0.06, 0.06, 3.0, 3.08, -1.18, -1.02, CAT, 0, "")
    if r:
        m.warna = (236, 234, 228)
        for i in range(12):
            for sg in (-1, 1):
                J = []
                for q in range(5):
                    a, rr = TP * (i + sg * q * 0.5) / 12, 0.224 - 0.024 * q
                    J.append((rr * math.sin(a), 3.045 - 0.10 * q, -1.40 + rr * math.cos(a)))
                m.pipa(J, 0.0028, KAIN, 3, False)
    return m


def lapangan(r):
    """Setengah lapangan basket 14 x 15 m: lantai aspal bercat dengan garis."""
    m = Lp("isian_lapangan", r)
    m.warna = (62, 92, 88)
    n = 7 if r else 1
    m.grid(np.array([[(-7.5 + 15 * i / n, 0.035, 7.0 - 14 * j / n) for i in range(n + 1)] for j in range(n + 1)]), BETON)
    m.warna = (120, 120, 116)
    for a in ((-7.6, 7.6, -7.1, -7.0), (-7.6, 7.6, 7.0, 7.1), (-7.6, -7.5, -7.0, 7.0), (7.5, 7.6, -7.0, 7.0)):
        m.kotak(a[0], a[1], -0.02, 0.05, a[2], a[3], BETON, 0, "y")
    m.warna = (150, 66, 46)
    m.kotak(-2.45, 2.45, 0.035, 0.037, 1.2, 7.0, BETON, 0, "yxXzZ")
    m.warna = (236, 234, 226)
    g = lambda a, b, c, d: m.kotak(a, b, 0.037, 0.040, c, d, CAT, 0, "yxXzZ")
    for a in ((-7.45, 7.45, -6.98, -6.93), (-7.45, 7.45, 6.93, 6.98), (-7.45, -7.40, -6.93, 6.93), (7.40, 7.45, -6.93, 6.93), (-2.45, 2.45, 1.17, 1.22), (-2.45, -2.40, 1.22, 6.93), (2.40, 2.45, 1.22, 6.93)):
        g(*a)
    def busur(cx, cz, R, a0, a1, k):
        for i in range(k):
            a, b = a0 + (a1 - a0) * i / k, a0 + (a1 - a0) * (i + 1) / k
            m.segi([(cx + (R + 0.025) * math.sin(a), 0.040, cz + (R + 0.025) * math.cos(a)), (cx + (R + 0.025) * math.sin(b), 0.040, cz + (R + 0.025) * math.cos(b)), (cx + (R - 0.025) * math.sin(b), 0.040, cz + (R - 0.025) * math.cos(b)), (cx + (R - 0.025) * math.sin(a), 0.040, cz + (R - 0.025) * math.cos(a))], CAT)
    k = 28 if r else 12
    busur(0, 1.2, 1.8, 0, TP, k)
    busur(0, 5.4, 6.75, math.pi / 2 + 0.13, 1.5 * math.pi - 0.13, k * 2)
    busur(0, -7.0 + 0.0, 1.8, -math.pi / 2, math.pi / 2, k // 2)
    return m


def parkir(r):
    """Petak parkir 2,6 x 5,4 m: aspal, garis putih, dan bantalan roda."""
    m = Lp("isian_parkir", r)
    m.warna = (74, 74, 76)
    m.grid(np.array([[(-1.3 + 2.6 * i, 0.03, 2.7 - 5.4 * j) for i in range(2)] for j in range(2)]), BETON)
    m.warna = (228, 226, 218)
    for x in (-1.3, 1.24):
        m.kotak(x, x + 0.06, 0.03, 0.033, -2.4, 2.7, CAT, 0, "yxXzZ")
    m.warna = (176, 172, 162)
    m.kotak(-0.85, 0.85, 0.03, 0.13, 2.12, 2.27, BETON, 0.03 if r else 0.0, "y")
    return m


def aspal(r):
    """Ubin aspal lorong parkir 2,6 x 6 m."""
    m = Lp("isian_aspal", r)
    m.warna = (74, 74, 76)
    m.grid(np.array([[(-1.3 + 2.6 * i, 0.03, 3.0 - 6.0 * j) for i in range(2)] for j in range(2)]), BETON)
    return m


def jalur(r):
    """Ubin jalan setapak 2 x 2 m: sembilan lempeng batu yang menyambung ke modul sebelahnya, nat pasir 1,2 cm."""
    m, g = Lp("isian_jalur", r), RNG(12)
    m.ao_tetap = 1.0
    m.warna = (168, 158, 138)
    m.kotak(-1.0, 1.0, -0.02, 0.026, -1.0, 1.0, BETON, 0, "y")
    k = 3 if r else 1
    for i in range(k):
        for j in range(k):
            a = 2.0 / k
            x, z = -1.0 + a * i, -1.0 + a * j
            m.warna = ubah(g, (178, 170, 154), 8)
            m.kotak(x + 0.006, x + a - 0.006, 0.0, 0.035, z + 0.006, z + a - 0.006, GRANIT, 0.004 if r else 0, "y")
    return m


def rak_sepeda(r):
    """Rak lima lengkung dengan tiga sepeda terparkir."""
    m, g = Lp("isian_rak_sepeda", r), RNG(13)
    n = 8 if r else 4
    m.warna = (150, 154, 158)
    for i in range(5):
        x = -1.6 + 0.8 * i
        A = [(x, 0, -0.36), (x, 0.55, -0.36)] + [(x, 0.55 + 0.27 * math.sin(t), -0.36 * math.cos(t)) for t in np.linspace(0.3, math.pi - 0.3, 7 if r else 3)] + [(x, 0.55, 0.36), (x, 0, 0.36)]
        m.pipa(A, 0.024, BAJA, n)
    for q, (x, w) in enumerate(((-1.42, (30, 86, 118)), (0.18, (160, 40, 34)), (0.98, (56, 62, 66)))):
        sg = 1 if q % 2 else -1
        f = lambda z, y: (x, y, sg * z)
        for z in (-0.50, 0.53):                                       # roda 28 inci
            k = 28 if r else 12
            R = [f(z + 0.335 * math.cos(TP * i / k), 0.345 + 0.335 * math.sin(TP * i / k)) for i in range(k + 1)]
            m.warna = (28, 28, 30)
            m.pipa(R, 0.016, KARET, 6 if r else 4, False)
            m.warna = (170, 172, 176)
            if r:
                m.pipa([f(z + 0.312 * math.cos(TP * i / k), 0.345 + 0.312 * math.sin(TP * i / k)) for i in range(k + 1)], 0.009, KROM, 5, False)
                for i in range(16):
                    a = TP * i / 16
                    m.pipa([(x + (0.02 if i % 2 else -0.02), 0.345, sg * z), f(z + 0.31 * math.cos(a), 0.345 + 0.31 * math.sin(a))], 0.0012, KROM, 3, False)
                m.pipa([(x - 0.05, 0.345, sg * z), (x + 0.05, 0.345, sg * z)], 0.018, KROM, 8)
        m.warna = w
        BB, ST, HT, RD, FD = f(-0.07, 0.29), f(-0.23, 0.80), f(0.36, 0.84), f(-0.50, 0.345), f(0.53, 0.345)
        for a, b, rr in ((BB, ST, 0.015), (BB, HT, 0.018), (ST, HT, 0.015), (BB, RD, 0.010), (ST, RD, 0.008), (HT, FD, 0.013)):
            m.pipa([a, b], rr, CAT, n, False)
        m.warna = (40, 40, 42)
        m.pipa([ST, f(-0.26, 0.93)], 0.013, KROM, n)
        m.kotak(x - 0.07, x + 0.07, 0.93, 0.985, min(sg * -0.40, sg * -0.13), max(sg * -0.40, sg * -0.13), KARET, 0.02 if r else 0, "")
        m.pipa([HT, f(0.38, 0.98)], 0.014, KROM, n)
        m.pipa([(x - 0.29, 1.0, sg * 0.28), (x - 0.22, 1.02, sg * 0.40), (x + 0.22, 1.02, sg * 0.40), (x + 0.29, 1.0, sg * 0.28)], 0.012, KARET, n)
        if r:
            m.warna = (120, 122, 126)
            m.pipa([f(-0.07 + 0.095 * math.cos(TP * i / 20), 0.29 + 0.095 * math.sin(TP * i / 20)) for i in range(21)], 0.006, KROM, 4, False)
            for s2 in (-1, 1):
                m.pipa([(x + s2 * 0.04, 0.29, sg * -0.07), (x + s2 * 0.07, 0.29 - s2 * 0.17, sg * -0.07), (x + s2 * 0.15, 0.29 - s2 * 0.17, sg * -0.07)], 0.009, KROM, 5)
    return m


def kios(r):
    """Kios kopi 3,2 x 2,4 m: jendela layan, tenda, papan menu, dan lampu."""
    m, g = Lp("isian_kios", r), RNG(14)
    W, D, H = 1.6, 1.2, 2.5
    m.warna = (52, 74, 70)
    m.kotak(-W, W, 0.08, 1.02, -D, D, KAYU, 0.01 if r else 0, "y")
    m.kotak(-W, W, 2.12, H, -D, D, KAYU, 0.01 if r else 0, "")
    m.kotak(-W, W, 1.02, 2.12, D - 0.06, D, KAYU, 0, "")
    for x in (-W, W - 0.12):
        m.kotak(x, x + 0.12, 1.02, 2.12, -D, D - 0.06, KAYU, 0.005 if r else 0, "yY")
    m.warna = (176, 172, 160)
    m.kotak(-W - 0.05, W + 0.05, 0, 0.08, -D - 0.05, D + 0.05, BETON, 0.008, "y")
    m.warna = (168, 126, 80)
    m.kotak(-W - 0.04, W + 0.04, 1.02, 1.07, -D - 0.28, -D + 0.45, KAYU, 0.008 if r else 0, "")
    m.warna = (214, 206, 190)
    m.kotak(-W - 0.12, W + 0.12, H, H + 0.10, -D - 0.12, D + 0.12, CAT, 0.012 if r else 0, "")
    k = 12 if r else 4
    for i in range(k):                                              # tenda belang
        x0, x1 = -W + 2 * W * i / k, -W + 2 * W * (i + 1) / k
        ka, m.warna = (WARNA, (255, 255, 255)) if i % 2 else (KAIN, (234, 228, 214))
        P = [(x0, 2.42, -D), (x1, 2.42, -D), (x1, 2.05, -D - 0.95), (x0, 2.05, -D - 0.95)]
        m.segi(P[::-1], ka)
        m.segi([(p[0], p[1] - 0.01, p[2]) for p in P], ka)
        m.segi([(x0, 2.05, -D - 0.95), (x0, 1.88, -D - 0.95), (x1, 1.88, -D - 0.95), (x1, 2.05, -D - 0.95)][::-1], ka, (0, 0, -1))
        m.segi([(x0, 2.05, -D - 0.945), (x0, 1.88, -D - 0.945), (x1, 1.88, -D - 0.945), (x1, 2.05, -D - 0.945)], ka, (0, 0, 1))
    if r:
        for x in np.arange(-W + 0.1, W, 0.2):                        # bilah papan muka
            m.warna = ubah(g, (52, 74, 70), 5)
            m.kotak(x - 0.095, x + 0.095, 0.12, 0.98, -D - 0.018, -D, KAYU, 0.004, "")
        m.warna = (190, 192, 196)                                     # mesin kopi, gelas, stoples
        m.kotak(-0.95, -0.25, 1.07, 1.48, -0.75, -0.25, KROM, 0.03, "y")
        m.warna = HITAM
        m.kotak(-0.88, -0.32, 1.13, 1.30, -0.80, -0.74, KARET, 0.01, "")
        for i in range(6):
            m.di((0.05 + 0.11 * i, 1.07, -0.85))
            m.warna = (238, 234, 226)
            m.putar_([(0.028, 0), (0.040, 0.10), (0.042, 0.105), (0.036, 0.10), (0.0, 0.095)], CAT, 12)
        m.di()
        for i in range(4):
            m.di((0.85 + 0.17 * (i % 3), 1.07 + 0.0, -0.95 + 0.18 * (i // 3)))
            m.warna = [(120, 72, 36), (206, 160, 96), (84, 48, 30), (190, 128, 70)][i]
            m.putar_([(0.05, 0), (0.06, 0.01), (0.06, 0.15), (0.045, 0.17)], KACA, 12)
            m.warna = (190, 160, 110)
            m.putar_([(0.05, 0.165), (0.05, 0.19), (0.0, 0.195)], KAYU, 12)
        m.di()
        m.warna = (32, 36, 34)                                       # papan menu kapur di dinding belakang
        m.kotak(-1.2, 1.2, 1.45, 2.05, D - 0.10, D - 0.06, KAYU, 0.004, "")
        m.warna = (226, 222, 210)
        for q in range(5):
            for c in (-1.05, 0.15):
                m.kotak(c, c + 0.45 + 0.1 * ((q * 3) % 4), 1.94 - 0.10 * q, 1.965 - 0.10 * q, D - 0.104, D - 0.10, CAT, 0, "")
        for x in (-1.0, 0.0, 1.0):
            m.warna = HITAM
            m.pipa([(x, 2.12, -0.6), (x, 1.98, -0.6)], 0.005, KARET, 4, False)
            m.bola((x, 1.94, -0.6), 0.045, (255, 206, 140), NYALA, 8, 5)
        for sg in (-1, 1):
            m.warna = (92, 95, 98)
            m.pipa([(sg * (W - 0.03), 2.38, -D), (sg * (W - 0.03), 2.06, -D - 0.93)], 0.010, BAJA, 6, False)
    else:
        m.bola((0, 1.94, -0.6), 0.07, (255, 206, 140), NYALA)
    return m


def bak_bunga(r):
    """Bak bunga beton 1,6 x 0,6 m dengan perdu dan bunga."""
    m, g = Lp("isian_bak_bunga", r), RNG(15)
    m.warna = (170, 166, 156)
    m.kotak(-0.8, 0.8, 0, 0.45, -0.3, 0.3, BETON, 0.02 if r else 0, "y")
    m.warna = (58, 44, 32)
    m.kotak(-0.74, 0.74, 0.45, 0.455, -0.24, 0.24, BUAH, 0, "yxXzZ")
    for i in range(4):
        x = -0.55 + 0.37 * i
        w = [(74, 112, 46), (96, 128, 60), (62, 98, 52), (110, 130, 70)][i]
        if r:
            _daun(m, g, (x, 0.62, 0), (0.20, 0.22, 0.20), 170, w, 0.034)
            for q in range(14):
                a = g.uniform(0, TP)
                rr = 0.17 * math.sqrt(g.random())
                m.bola((x + rr * math.sin(a), 0.80 - rr * 0.35, rr * math.cos(a)), (0.022, 0.014, 0.022), ubah(g, [(214, 60, 88), (240, 196, 60), (236, 232, 224), (150, 84, 176)][(i + q % 2) % 4]), BUAH, 7, 4)
        else:
            m.bola((x, 0.60, 0), (0.20, 0.23, 0.20), w)
    return m


def wadah_sampah(r):
    """Kontainer sampah baja 1,9 x 1,3 m dengan tutup."""
    m = Lp("isian_wadah_sampah", r)
    m.warna = (46, 82, 62)
    P0, P1 = [(-0.95, 0.14, -0.50), (0.95, 0.14, -0.50), (0.95, 0.14, 0.60), (-0.95, 0.14, 0.60)], [(-0.95, 1.10, -0.68), (0.95, 1.10, -0.68), (0.95, 1.38, 0.65), (-0.95, 1.38, 0.65)]
    for i in range(4):
        j = (i + 1) % 4
        m.segi([P0[j], P0[i], P1[i], P1[j]], CAT)
    m.warna = (34, 36, 36)
    m.segi([P1[3], P1[2], P1[1], P1[0]][::1], KARET)
    m.kotak(-0.98, 0.98, 1.36, 1.40, 0.60, 0.68, KARET, 0.004 if r else 0, "")
    if r:
        m.warna = (40, 72, 54)
        for x in np.linspace(-0.8, 0.8, 5):
            m.pipa([(x, 0.16, -0.51), (x, 1.08, -0.685)], 0.022, CAT, 4)
        for sg in (-1, 1):
            m.pipa([(sg * 0.95, 0.85, -0.35), (sg * 1.05, 0.85, -0.35), (sg * 1.05, 0.95, 0.35), (sg * 0.95, 0.95, 0.35)], 0.028, CAT, 8)
        m.warna = HITAM
        for x in (-0.75, 0.75):
            for z in (-0.35, 0.45):
                m.pipa([(x - 0.03, 0.07, z), (x + 0.03, 0.07, z)], 0.07, KARET, 12)
    return m


def kontainer(r):
    """Peti kemas 6,06 x 2,44 x 2,59 m, dinding bergelombang, berwarna instans."""
    m = Lp("isian_kontainer", r)
    X, Z, H = 1.22, 3.03, 2.59
    m.warna = (255, 255, 255)
    def gelombang(titik, L, n):
        J = []
        for i in range(n):
            a = L * i / n
            b = L / n
            J += [(a, 0.0), (a + b * 0.30, 0.0), (a + b * 0.45, 0.036), (a + b * 0.80, 0.036), (a + b * 0.95, 0.0)]
        J.append((L, 0.0))
        for (s0, d0), (s1, d1) in zip(J[:-1], J[1:]):
            m.segi([titik(s0, d0, 0.16), titik(s1, d1, 0.16), titik(s1, d1, H - 0.12), titik(s0, d0, H - 0.12)], WARNA2)
    WARNA2 = 10 if False else WARNA
    n = 21 if r else 1
    if r:
        gelombang(lambda s, d, y: (X - 0.03 - d, y, Z - 0.1 - s), 2 * Z - 0.2, n)
        gelombang(lambda s, d, y: (-X + 0.03 + d, y, -Z + 0.1 + s), 2 * Z - 0.2, n)
        gelombang(lambda s, d, y: (X - 0.1 - s, y, -Z + 0.03 + d), 2 * X - 0.2, 8)
        gelombang(lambda s, d, y: (-X + 0.1 + s, y, Z - 0.03 - d), 2 * X - 0.2, 8)
    else:
        m.kotak(-X + 0.03, X - 0.03, 0.12, H - 0.05, -Z + 0.03, Z - 0.03, WARNA, 0, "yY")
    m.segi([(-X, H - 0.03, Z), (X, H - 0.03, Z), (X, H - 0.03, -Z), (-X, H - 0.03, -Z)], WARNA)
    for x in (-X, X - 0.12):
        for z in (-Z, Z - 0.12):
            m.kotak(x, x + 0.12, 0, H, z, z + 0.12, WARNA, 0.008 if r else 0, "")
        for y in (0, H - 0.12):
            m.kotak(x, x + 0.12, y, y + 0.14, -Z + 0.12, Z - 0.12, WARNA, 0, "zZ")
    for z in (-Z, Z - 0.12):
        for y in (0, H - 0.12):
            m.kotak(-X + 0.12, X - 0.12, y, y + 0.14, z, z + 0.12, WARNA, 0, "xX")
    if r:
        m.warna = (176, 178, 180)
        for x in (-0.85, -0.35, 0.35, 0.85):
            m.pipa([(x, 0.16, -Z - 0.02), (x, H - 0.14, -Z - 0.02)], 0.017, BAJA, 8)
            m.kotak(x - 0.03, x + 0.22 if x < 0.5 else x + 0.03, 1.02, 1.07, -Z - 0.045, -Z - 0.01, BAJA, 0.004, "")
        m.warna = (66, 68, 70)
        for x in (-X, X - 0.17):
            for y in (0, H - 0.11):
                for z in (-Z, Z - 0.17):
                    m.kotak(x - 0.004, x + 0.174, y - 0.0, y + 0.115, z - 0.004, z + 0.174, BAJA, 0.006, "")
    return m


def jemuran(r):
    """Tiang jemuran T dengan tali dan pakaian, 5 m."""
    m, g = Lp("isian_jemuran", r), RNG(18)
    m.warna = (156, 160, 162)
    for x in (-2.5, 2.5):
        m.pipa([(x, 0, 0), (x, 2.0, 0)], 0.03, BAJA, 8 if r else 4)
        m.pipa([(x, 1.95, -0.5), (x, 1.95, 0.5)], 0.024, BAJA, 8 if r else 4)
    W = [(226, 222, 212), (62, 92, 128), (176, 66, 54), (222, 190, 110), (98, 122, 92), (236, 232, 226), (120, 96, 130)]
    for k, z in enumerate((-0.42, 0.42)):
        f = lambda x: 1.95 - 0.10 * (1 - (x / 2.5) ** 2)
        m.warna = (214, 210, 200)
        m.pipa([(x, f(x), z) for x in np.linspace(-2.5, 2.5, 9 if r else 3)], 0.004, KAIN, 4, False)
        for i in range(5):
            x0 = -2.1 + 0.86 * i + 0.1 * k
            w, h = 0.62, (0.75, 0.62, 0.95, 0.55, 0.80)[(i + k) % 5]
            n, v = (8, 5) if r else (2, 1)
            G = np.array([[(x0 + w * a / n, f(x0 + w * a / n) - h * b / v, z + 0.05 * (b / v) * math.sin(a * 1.4 + i * 2)) for a in range(n + 1)] for b in range(v + 1)])
            m.warna = W[(i * 2 + k * 3) % 7]
            m.grid(G, KAIN)
            m.grid(G - [0, 0, 0.004], KAIN, balik=True)
    return m


def rumah_kaca(r):
    """Rumah kaca kebun 2,4 x 3,6 m, rangka aluminium dengan rak tanaman."""
    m, g = Lp("isian_rumah_kaca", r), RNG(19)
    W, D, H, P = 1.2, 1.8, 1.7, 2.45
    m.warna = (150, 146, 136)
    for a in ((-W, W, -D, -D + 0.12), (-W, W, D - 0.12, D), (-W, -W + 0.12, -D + 0.12, D - 0.12), (W - 0.12, W, -D + 0.12, D - 0.12)):
        m.kotak(a[0], a[1], 0, 0.30, a[2], a[3], 5 if False else BETON, 0.008 if r else 0, "y")
    AL = (222, 226, 224)
    t = 0.016
    zs = np.linspace(-D + 0.03, D - 0.03, 7 if r else 4)
    m.warna = AL
    for z in zs:
        for sg in (-1, 1):
            m.pipa([(sg * (W - 0.03), 0.30, z), (sg * (W - 0.03), H, z), (0, P, z)], t, BAJA, 4, False)
    for y, x in ((H, W - 0.03), (0.30, W - 0.03), (1.0, W - 0.03)):
        for sg in (-1, 1):
            m.pipa([(sg * x, y, -D + 0.03), (sg * x, y, D - 0.03)], t, BAJA, 4, False)
    m.pipa([(0, P, -D), (0, P, D)], 0.022, BAJA, 4)
    m.warna = (176, 196, 190)
    for sg in (-1, 1):                                              # kaca: dari luar saja
        Q = [(sg * (W - 0.02), 0.30, -D), (sg * (W - 0.02), 0.30, D), (sg * (W - 0.02), H, D), (sg * (W - 0.02), H, -D)]
        m.segi((Q if sg < 0 else Q[::-1]) if False else (Q[::-1] if sg > 0 else Q), KACA)
        Q = [(sg * (W + 0.04), H - 0.03, -D - 0.04), (sg * (W + 0.04), H - 0.03, D + 0.04), (0, P + 0.02, D + 0.04), (0, P + 0.02, -D - 0.04)]
        m.segi(Q[::-1] if sg > 0 else Q, KACA)
        Q = [(-W, 0.30, sg * (D - 0.01)), (W, 0.30, sg * (D - 0.01)), (W, H, sg * (D - 0.01)), (0, P, sg * (D - 0.01)), (-W, H, sg * (D - 0.01))]
        m.segi(Q if sg > 0 else Q[::-1], KACA)
    return m


def tong_hujan(r):
    """Tong penampung air hujan dan tumpukan kayu bakar."""
    m, g = Lp("isian_tong_hujan", r), RNG(20)
    m.warna = (92, 66, 44)
    m.di((-0.45, 0.10, 0))
    m.putar_([(0.24, 0), (0.29, 0.25), (0.30, 0.45), (0.29, 0.65), (0.245, 0.90), (0.225, 0.90), (0.22, 0.87), (0.0, 0.87)], KAYU, 20)
    m.warna = (60, 62, 64)
    for y, q in ((0.10, 0.262), (0.33, 0.300), (0.60, 0.298), (0.82, 0.264)):
        m.putar_([(q + 0.004, y - 0.018), (q + 0.008, y), (q + 0.004, y + 0.018)], BAJA, 20)
    m.di()
    m.warna = (130, 126, 118)
    m.kotak(-0.73, -0.17, 0, 0.10, -0.28, 0.28, BETON, 0.01, "y")
    for j in range(5 if r else 2):
        for i in range(6 if r else 3):
            q = 0.075 if r else 0.15
            c = (0.12 + q * 2 * i + (q if j % 2 else 0), q + j * q * 1.75, 0)
            m.warna = ubah(g, (112, 86, 62), 14)
            m.pipa([(c[0], c[1], -0.2 + g.normal(0, 0.012)), (c[0], c[1], 0.2 + g.normal(0, 0.012))], q * g.uniform(0.88, 1.0), KAYU, 7 if r else 5)
    return m


def patung(r):
    """Karya seni alun-alun: tiga cincin baja saling menyilang di atas alas granit, tinggi 3,4 m."""
    m = Lp("isian_patung", r)
    m.warna = (150, 146, 140)
    m.di((0, 0, 0))
    m.putar_([(1.5, 0), (1.5, 0.22), (1.46, 0.25), (1.15, 0.25), (1.15, 0.52), (1.11, 0.55), (0.0, 0.55)], GRANIT, 36 if r else 14)
    k = 48 if r else 18
    for i, (R, a, b, w) in enumerate(((1.30, 0.0, 0.35, (196, 150, 84)), (1.05, 1.05, -0.5, (206, 208, 210)), (0.80, 2.1, 0.9, (150, 96, 62)))):
        m.di((0, 1.92, 0), a, b, 0.3 * i)
        m.warna = w
        m.pipa([(R * math.cos(TP * q / k), R * math.sin(TP * q / k), 0) for q in range(k + 1)], 0.055, KROM, 12 if r else 5, False)
    m.di()
    m.warna = (90, 92, 96)
    m.pipa([(0, 0.55, 0), (0, 0.72, 0)], 0.10, BAJA, 14 if r else 6)
    return m


SEMUA = [pagar_kayu, pagar_piket, semak, kebun, gudang_kebun, meja_piknik, gazebo, bermain, basket, lapangan, parkir, aspal, jalur, rak_sepeda, kios, bak_bunga, wadah_sampah, kontainer, jemuran, rumah_kaca, tong_hujan, patung]
def lembut(f):
    """Titik cuplik bayangan ditarik ke tengah muka; tingkat jauh tidak boleh lebih gelap dari 0,6 karena mukanya besar."""
    def g(r):
        m = f(r)
        m.geser, m.ao_min = 0.5, 0.0 if r else 0.6
        return m
    return g


if __name__ == "__main__":
    for f in SEMUA:
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]:
            simpan(sys.argv[1], "isian_" + f.__name__, [lembut(f)], 20)
