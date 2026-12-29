"""Perabot tepi jalan kedua: bak tanaman, tonggak, papan arah, kios koran, gerobak kopi, halte bus, kafe luar, sepeda. Pengganti balok sederhana dari peta web di titik, arah, dan ukuran luar yang sama.

python -I perabot_tepi.py <folder>      menulis PerabotTepi.glb dan PerabotTepi.blend
Kerangka: x lebar, y atas, muka depan +z, pangkal di tanah. Rancangan sendiri menurut ukuran umum benda jalan; tanpa merek dan tanpa lambang kota mana pun.
"""
import math
import os
import sys

_D = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_D, os.path.join(_D, "..", "monumen")]
import numpy as np

from benda import BAJA, BETON, CAT, KACA, KAIN, KARET, KAYU, KROM, NYALA, TUANG, simpan
from lapak import BUAH, WARNA, Lp, ubah

TP = 2 * math.pi
DAUN = 14
RNG = lambda n: np.random.default_rng(n)
ABU, HITAM, HIJAU = (108, 112, 114), (30, 32, 34), (22, 62, 44)


def lebar(L):
    """Mesh dengan AO yang tidak menggelapkan tingkat jauh."""
    def g(r):
        m = L(r)
        m.geser, m.ao_min = 0.4, 0.0 if r else 0.55
        return m
    g.__name__ = L.__name__
    return g


def dua(m, P, k, N=None):
    m.segi(P, k, None if N is None else np.asarray(N))
    m.segi(P[::-1], k, None if N is None else -np.asarray(N))


# ---------- bak tanaman pusat kota: 1,3 x 1,3 x 0,55 m, perdu setinggi 1,1 m ----------
def daun_perdu(m, g, c, r, n, w, uk):
    """Daun satu per satu di kulit gumpalan c, r: belah ketupat terlipat di tulang tengah, condong ke luar dan ke atas."""
    for _ in range(n):
        a, t = g.uniform(0, TP), math.acos(g.uniform(-0.25, 1))
        d = np.array([math.sin(t) * math.sin(a), math.cos(t), math.sin(t) * math.cos(a)])
        dl = g.uniform(0.78, 1.10)
        p = np.asarray(c) + d * np.asarray(r) * dl
        if p[1] < 0.50:
            continue
        s = d + g.normal(0, 0.55, 3) + [0, 0.35, 0]                 # arah ujung daun
        s /= np.linalg.norm(s)
        e = np.cross(s, d + g.normal(0, 0.3, 3))
        e /= np.linalg.norm(e) + 1e-9
        nn = np.cross(e, s)
        nn *= 1 if nn @ d > 0 else -1
        L, W = uk * g.uniform(0.75, 1.35), uk * g.uniform(0.28, 0.40)
        gl = 0.62 + 0.38 * np.clip((dl - 0.78) / 0.25, 0, 1)
        m.warna = tuple(int(q * gl) for q in ubah(g, w, 18))
        A, B, C, D = p, p + s * L * 0.45 + e * W + nn * W * 0.35, p + s * L - nn * L * 0.12, p + s * L * 0.45 - e * W + nn * W * 0.35
        N = np.array([d * 0.6 + nn * 0.5] * 4)
        N /= np.linalg.norm(N[0])
        m.segi([A, B, C, D] if np.cross(B - A, C - A) @ nn > 0 else [D, C, B, A], BUAH, N)
        Q = [A, B, C, D] if np.cross(B - A, C - A) @ nn < 0 else [D, C, B, A]
        m.segi(Q, BUAH, N)


def bunga(m, g, p, d, r, w, n=5):
    """Sekuntum bunga menghadap d: n kelopak dan putik."""
    d = d / np.linalg.norm(d)
    u = np.cross(d, [0.3, 0.1, 1.0])
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    for i in range(n):
        a = TP * i / n + g.uniform(-0.15, 0.15)
        x, y = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
        m.warna = ubah(g, w, 16)
        P = [p, p + x * r * 0.6 - y * r * 0.42 + d * r * 0.20, p + x * r + d * r * 0.12, p + x * r * 0.6 + y * r * 0.42 + d * r * 0.20]
        m.segi(P, BUAH, d)
        m.segi(P[::-1], BUAH, -d)
    m.bola(p + d * r * 0.10, r * 0.22, (232, 184, 60), BUAH, 5, 3)


def bak_tanaman(r):
    m, g = Lp("bak_tanaman", r), RNG(21)
    m.warna = (178, 174, 164)
    if r:
        m.kotak(-0.60, 0.60, 0.0, 0.05, -0.60, 0.60, BETON, 0, "yY")                       # kaki mundur: garis bayangan di lantai
        for sx, sz in ((1, 0), (-1, 0), (0, 1), (0, -1)):                                   # empat dinding dengan panel masuk
            yaw = math.atan2(sx, sz)
            m.di(yaw=yaw)
            m.kotak(-0.65, 0.65, 0.05, 0.13, 0.55, 0.65, BETON, 0.012, "zxX")
            m.kotak(-0.65, 0.65, 0.42, 0.55, 0.55, 0.65, BETON, 0.012, "zxX")
            for x in (-0.65, 0.53):
                m.kotak(x, x + 0.12, 0.13, 0.42, 0.55, 0.65, BETON, 0.0, "zyYxX")
            m.kotak(-0.53, 0.53, 0.13, 0.42, 0.52, 0.622, BETON, 0, "zyYxX")
            for x0, x1, y0, y1, n in ((-0.53, 0.53, 0.13, 0.13, 1), (-0.53, 0.53, 0.42, 0.42, -1)):
                P = [(x0, y0, 0.65), (x1, y0, 0.65), (x1, y0, 0.622), (x0, y0, 0.622)]
                m.segi(P if n > 0 else P[::-1], BETON)
            for x, n in ((-0.53, 1), (0.53, -1)):
                P = [(x, 0.13, 0.65), (x, 0.13, 0.622), (x, 0.42, 0.622), (x, 0.42, 0.65)]
                m.segi(P if n > 0 else P[::-1], BETON)
            m.kotak(-0.55, 0.55, 0.44, 0.55, 0.535, 0.55, BETON, 0, "ZxXyY")                # sisi dalam bibir
            P = [(0.55, 0.40, 0.55), (-0.55, 0.40, 0.55), (-0.55, 0.55, 0.55), (0.55, 0.55, 0.55)]
            m.segi(P, BETON)
        m.di()
        m.warna = (52, 38, 27)
        G = np.array([[(-0.55 + 1.1 * i / 8, 0.485 + 0.03 * g.random(), 0.55 - 1.1 * j / 8) for i in range(9)] for j in range(9)])
        m.grid(G, BUAH)
        for i in range(70):                                                                 # serpih kulit kayu
            x, z = g.uniform(-0.52, 0.52, 2)
            m.warna = ubah(g, (92, 62, 40), 22)
            m.di((x, 0.512, z), yaw=g.uniform(0, TP), pitch=g.normal(0, 0.2), roll=g.normal(0, 0.2))
            m.kotak(-0.03, 0.03, -0.004, 0.004, -0.011, 0.011, KAYU, 0, "y")
        m.di()
    else:
        m.kotak(-0.65, 0.65, 0, 0.55, -0.65, 0.65, BETON, 0, "y")
    HB = [(104, 146, 72), (124, 160, 78), (94, 136, 74), (138, 164, 88)]
    # satu perdu tengah, empat gumpal sudut, dan juntai di bibir bak
    GP = [((0.02, 0.72, -0.02), (0.34, 0.40, 0.34), HB[0], 560, 0.062)]
    for i, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        GP.append(((sx * 0.31, 0.60, sz * 0.31), (0.25, 0.22 + 0.03 * (i % 2), 0.25), HB[(i + 1) % 4], 330, 0.050))
    for c, q, w, n, uk in GP:
        if r:
            m.bola(c, np.array(q) * 0.80, tuple(int(x * 0.42) for x in w), DAUN, 10, 7)
            daun_perdu(m, g, c, q, n, w, uk)
        else:
            m.bola(c, np.array(q) * 0.86, tuple(int(x * 0.50) for x in w), DAUN, 7, 4)       # dari jauh pun perdu, bukan bola hijau: inti gelap di balik daun lebar
            daun_perdu(m, g, c, q, 44 if n > 400 else 26, w, uk * 2.7)
    WB = [(214, 78, 118), (240, 214, 96), (236, 232, 226), (150, 92, 184)]
    if not r:
        for i in range(12):
            c, q, *_ = GP[i % 5]
            a, t = g.uniform(0, TP), g.uniform(0.2, 1.2)
            d = np.array([math.sin(t) * math.sin(a), math.cos(t), math.sin(t) * math.cos(a)])
            m.bola(np.array(c) + d * np.array(q) * 1.08, 0.034, WB[i % 4], BUAH, 4, 2)
    if r:
        for i in range(74):
            c, q, *_ = GP[1 + i % 4] if i % 5 else GP[0]
            a, t = g.uniform(0, TP), g.uniform(0.0, 1.15)
            d = np.array([math.sin(t) * math.sin(a), math.cos(t), math.sin(t) * math.cos(a)])
            p = np.array(c) + d * np.array(q) * 1.10
            bunga(m, g, p, d + g.normal(0, 0.25, 3), g.uniform(0.026, 0.038), WB[i % 4 if i % 5 else 2])
        for i in range(26):                                                                 # daun panjang menjuntai lewat bibir
            a = g.uniform(0, TP)
            q = min(0.60 / max(abs(math.cos(a)), abs(math.sin(a))), 0.80)
            b, o = np.array([math.cos(a), 0, math.sin(a)]), g.uniform(-0.3, 0.3)
            t = np.linspace(0, 1, 5)
            J = np.stack([(q * 0.80 + 0.17 * s) * b + np.array([0, 0.53 + 0.13 * s - 0.30 * s * s, 0]) + o * s * 0.2 * np.array([-b[2], 0, b[0]]) for s in t])
            e = np.array([-b[2], 0, b[0]]) * 0.011
            m.warna = ubah(g, (104, 134, 70), 18)
            P = np.stack([J - e * (1 - t[:, None] ** 3), J + e * (1 - t[:, None] ** 3)], 1)
            m.grid(P, BUAH, np.broadcast_to(b * 0.5 + [0, 0.85, 0], P.shape))
            m.grid(P, BUAH, np.broadcast_to(b * 0.5 + [0, 0.85, 0], P.shape), balik=True)
    return m


# ---------- tonggak ----------
def tonggak_beton(r):
    m = Lp("tonggak_beton", r)
    m.warna = (176, 172, 162)
    m.bubut([(0.195, 0.0), (0.195, 0.035), (0.182, 0.05), (0.166, 0.56), (0.158, 0.565), (0.158, 0.60)], BETON, 28)
    m.bubut([(0.158, 0.66), (0.158, 0.70), (0.166, 0.705), (0.165, 0.78), (0.155, 0.825), (0.120, 0.848), (0.001, 0.856)], BETON, 28)
    m.warna = (222, 216, 196)
    m.bubut([(0.158, 0.598), (0.163, 0.602), (0.163, 0.658), (0.158, 0.662)], CAT, 28)
    return m


def tonggak_besi(r):
    m = Lp("tonggak_besi", r)
    m.warna = (34, 37, 40)
    m.bubut([(0.115, 0), (0.115, 0.02), (0.100, 0.035), (0.092, 0.05), (0.088, 0.17), (0.099, 0.18), (0.099, 0.215), (0.086, 0.23), (0.074, 0.25), (0.068, 0.74), (0.080, 0.755), (0.088, 0.77), (0.088, 0.795),
             (0.078, 0.81), (0.060, 0.83), (0.052, 0.865), (0.062, 0.885), (0.080, 0.925), (0.085, 0.965), (0.076, 1.015), (0.050, 1.048), (0.001, 1.062)], TUANG, 24)
    if r:
        for i in range(10):                                                                 # rusuk tegak di badan
            a = TP * i / 10
            m.batang((0.071 * math.cos(a), 0.27, 0.071 * math.sin(a)), (0.066 * math.cos(a), 0.73, 0.066 * math.sin(a)), 0.006, TUANG, 5)
        for i in range(4):
            a = TP * (i + 0.5) / 4
            m.bubut([(0.010, 0.018), (0.010, 0.028), (0.001, 0.031)], BAJA, 6, (0.102 * math.cos(a), 0, 0.102 * math.sin(a)))
    return m


# ---------- papan arah berlengan ----------
def _papan(nama, r, lengan):
    m = Lp(nama, r)
    m.warna = HIJAU
    m.bubut([(0.125, 0), (0.125, 0.018), (0.105, 0.03), (0.088, 0.06), (0.085, 0.26), (0.095, 0.275), (0.095, 0.30), (0.070, 0.33), (0.056, 0.36), (0.050, 2.72), (0.062, 2.735), (0.062, 2.76), (0.045, 2.78), (0.040, 2.86)], CAT, 20)
    m.warna = (196, 158, 74)
    m.bubut([(0.044, 2.855), (0.050, 2.87), (0.034, 2.885), (0.050, 2.91), (0.066, 2.95), (0.060, 2.985), (0.036, 3.015), (0.012, 3.03), (0.001, 3.06)], KROM, 16)
    for a, y in lengan:
        m.di((0, y, 0), yaw=a)
        m.warna = HIJAU
        m.bubut([(0.052, -0.115), (0.066, -0.108), (0.066, 0.108), (0.052, 0.115)], CAT, 16)
        # bilah 2,2 cm berujung panah, tepi serong
        S = [(0.06, -0.092), (0.93, -0.092), (1.055, 0.0), (0.93, 0.092), (0.06, 0.092)]
        for z, sg in ((0.011, 1), (-0.011, -1)):
            P = [(x, yy, z) for x, yy in S]
            m.segi([P[0], P[1], P[3], P[4]][::sg], CAT)
            m.segi([P[1], P[2], P[3]][::sg], CAT)
        for i in range(5):
            (x0, y0), (x1, y1) = S[i], S[(i + 1) % 5]
            m.segi([(x0, y0, 0.011), (x0, y0, -0.011), (x1, y1, -0.011), (x1, y1, 0.011)], CAT)
        if r:
            m.warna = (230, 226, 206)
            for z, sg in ((0.0122, 1), (-0.0122, -1)):                                      # garis tepi putih, dan baris putih di tempat tulisannya
                T = [(0.085, -0.078), (0.922, -0.078), (1.030, 0.0), (0.922, 0.078), (0.085, 0.078)]
                c = np.array([0.52, 0.0])
                for i in range(5):
                    p, q = np.array(T[i]), np.array(T[(i + 1) % 5])
                    d = (q - p) / np.linalg.norm(q - p)
                    n = np.array([-d[1], d[0]]) * 0.007
                    Q = [(*p, z), (*q, z), (*(q + n), z), (*(p + n), z)]
                    m.segi(Q[::sg], CAT)
                for x0, x1, yy, h in ((0.17, 0.83, 0.030, 0.011), (0.17, 0.63, -0.034, 0.009)):
                    m.segi([(x0, yy - h, z), (x1, yy - h, z), (x1, yy + h, z), (x0, yy + h, z)][::sg], CAT)
            for x in (0.075,):
                for yy in (-0.06, 0.06):
                    m.warna = (150, 150, 146)
                    for sg in (1, -1):
                        m.bubut([(0.008, 0.011), (0.008, 0.016), (0.001, 0.018)] if sg > 0 else [(0.001, -0.018), (0.008, -0.016), (0.008, -0.011)], BAJA, 6, (x, yy, 0), "z")
    m.di()
    return m


def papan_arah_a(r):
    return _papan("papan_arah_a", r, [(0, 2.55), (math.pi / 2, 2.30), (math.pi, 2.05)])


def papan_arah_b(r):
    return _papan("papan_arah_b", r, [(0.3, 2.50), (-math.pi * 0.6, 2.22)])


# ---------- kios koran 2,2 x 1,4 x 2,1 m ----------
def tenda_miring(m, r, x0, x1, y0, z0, y1, z1, juntai, warna, n):
    """Kain miring bergaris dari (y0, z0) di dinding ke (y1, z1) di depan, dengan juntai bergerigi bulat."""
    for i in range(n):
        a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        m.warna = warna[i % len(warna)]
        k = 3 if r else 1
        G = np.array([[(x, y0 + (y1 - y0) * j / k - 0.02 * math.sin(math.pi * j / k), z0 + (z1 - z0) * j / k) for x in (a, b)] for j in range(k + 1)])
        m.grid(G[::-1], KAIN)
        m.grid(G[::-1] - [0, 0.006, 0], KAIN, balik=True)
        q = 6 if r else 1
        t = np.linspace(0, 1, q + 1)
        J = np.array([[(a + (b - a) * s, y1, z1) for s in t], [(a + (b - a) * s, y1 - juntai * ((0.55 + 0.45 * math.sin(math.pi * s)) if r else 0.85), z1 + 0.004) for s in t]])
        m.grid(J[::-1], KAIN)
        m.grid(J[::-1] - [0, 0, 0.004], KAIN, balik=True)


def majalah(m, g, x, y, z, w, h, miring=0.0):
    """Sampul majalah: bidang warna, pita judul, dan satu bidang gambar."""
    c = [(196, 52, 44), (38, 84, 150), (226, 190, 62), (232, 230, 222), (44, 118, 92), (120, 62, 128), (226, 126, 52), (34, 36, 42)]
    a = c[g.integers(len(c))]
    m.di((x, y, z), pitch=miring)
    m.warna = a
    m.kotak(-w / 2, w / 2, 0, h, -0.004, 0.004, KAIN, 0, "zy")
    m.warna = (236, 234, 228) if sum(a) < 420 else (32, 34, 40)
    m.segi([(-w * 0.42, h * 0.80, 0.005), (w * 0.42, h * 0.80, 0.005), (w * 0.42, h * 0.93, 0.005), (-w * 0.42, h * 0.93, 0.005)], KAIN)
    m.warna = ubah(g, c[g.integers(len(c))], 30)
    m.segi([(-w * 0.36, h * 0.12, 0.005), (w * 0.36, h * 0.12, 0.005), (w * 0.36, h * 0.70, 0.005), (-w * 0.36, h * 0.70, 0.005)], KAIN)
    m.di()


def kios_koran(r):
    m, g = Lp("kios_koran", r), RNG(5)
    H, X, Z = 2.10, 1.10, 0.70
    HJ, HT = (34, 88, 62), (24, 64, 46)
    b = 0.012 if r else 0
    m.warna = HT
    m.kotak(-X - 0.02, X + 0.02, 0.0, 0.10, -Z - 0.02, Z + 0.02, CAT, b, "y")
    m.warna = HJ
    for x in (-X, X - 0.09):
        for z in (-Z, Z - 0.09):
            m.kotak(x, x + 0.09, 0.10, H, z, z + 0.09, CAT, b, "yY")
    # dinding belakang dan samping: panel berbingkai
    m.kotak(-X + 0.05, X - 0.05, 0.10, H, -Z + 0.015, -Z + 0.035, CAT, 0, "yY")
    for x0, x1 in ((-X + 0.015, -X + 0.035), (X - 0.035, X - 0.015)):
        m.kotak(x0, x1, 0.10, H, -Z + 0.05, Z - 0.05, CAT, 0, "yY")
    if r:
        for y in (0.10, 0.98, H - 0.12):
            m.kotak(-X + 0.09, X - 0.09, y, y + 0.10, -Z, -Z + 0.03, CAT, b, "Z")
            for sg in (-1, 1):
                x = sg * (X - 0.015)
                m.kotak(min(x, x + sg * 0.015), max(x, x + sg * 0.015), y, y + 0.10, -Z + 0.09, Z - 0.09, CAT, 0, "")
        for x in (-0.37, 0.27):
            m.kotak(x, x + 0.10, 0.20, H - 0.12, -Z, -Z + 0.03, CAT, b, "Z")
        for sg in (-1, 1):                                                                  # poster di dinding samping
            m.warna = [(222, 214, 190), (52, 92, 128)][sg > 0]
            x = sg * (X - 0.008)
            P = [(x, 1.18, 0.36), (x, 1.18, -0.36), (x, 1.92, -0.36), (x, 1.92, 0.36)]
            m.segi(P if sg > 0 else P[::-1], KAIN)
            m.warna = [(186, 66, 48), (236, 198, 92)][sg > 0]
            P = [(x + sg * 0.002, 1.42, 0.24), (x + sg * 0.002, 1.42, -0.24), (x + sg * 0.002, 1.80, -0.24), (x + sg * 0.002, 1.80, 0.24)]
            m.segi(P if sg > 0 else P[::-1], KAIN)
    # muka depan: bawah papan rak, atas bukaan sedalam 0,9 m
    m.warna = HJ
    m.kotak(-X + 0.09, X - 0.09, 0.10, 0.90, Z - 0.05, Z - 0.02, CAT, 0, "yY")
    m.kotak(-X + 0.09, X - 0.09, 1.80, H, Z - 0.05, Z - 0.01, CAT, b, "Y")
    m.warna = (150, 104, 66)
    m.kotak(-1.0, 1.0, 0.895, 0.945, 0.50, 1.035, KAYU, b, "")
    if r:
        for x in (-0.85, 0.0, 0.85):
            m.warna = HT
            m.pipa([(x, 0.62, Z - 0.02), (x, 0.70, 0.86), (x, 0.89, 0.98)], 0.011, CAT, 6)
        m.warna = (58, 48, 38)                                                              # ruang dalam: lantai, plafon, rak bertingkat penuh majalah
        m.segi([(-X + 0.04, 0.90, 0.50), (X - 0.04, 0.90, 0.50), (X - 0.04, 0.90, -Z + 0.04), (-X + 0.04, 0.90, -Z + 0.04)], KAYU)
        m.warna = (150, 146, 134)
        m.segi([(-X + 0.04, H - 0.02, -Z + 0.04), (X - 0.04, H - 0.02, -Z + 0.04), (X - 0.04, H - 0.02, Z - 0.05), (-X + 0.04, H - 0.02, Z - 0.05)], CAT)
        m.warna = (86, 74, 58)
        m.segi([(-X + 0.04, 0.90, -0.42), (X - 0.04, 0.90, -0.42), (X - 0.04, H, -0.42), (-X + 0.04, H, -0.42)], KAYU)
        for x, sg in ((-X + 0.04, 1), (X - 0.04, -1)):
            P = [(x, 0.90, Z - 0.05), (x, 0.90, -0.42), (x, H, -0.42), (x, H, Z - 0.05)]
            m.segi(P if sg > 0 else P[::-1], KAYU)
        for b_ in range(3):
            y = 1.00 + 0.33 * b_
            m.warna = (120, 84, 54)
            m.kotak(-X + 0.06, X - 0.06, y - 0.02, y, -0.42, -0.34, KAYU, 0, "zxX")
            x = -X + 0.18
            while x < X - 0.14:
                majalah(m, g, x, y, -0.345, 0.17, 0.235 + 0.02 * g.random(), -0.10)
                x += 0.195
        for i in range(8):                                                                  # tumpukan koran di meja
            x, h = -0.84 + 0.235 * i, int(g.integers(3, 9))
            for q in range(h):
                m.warna = ubah(g, (212, 206, 190), 12)
                m.di((x + g.normal(0, 0.004), 0.945 + q * 0.011, 0.80 + g.normal(0, 0.004)), yaw=g.normal(0, 0.03))
                m.kotak(-0.095, 0.095, 0, 0.0105, -0.14, 0.14, KAIN, 0, "y")
            m.warna = (40, 42, 46)
            y = 0.945 + h * 0.011 + 0.001
            for z0, z1, w in ((0.688, 0.706, 0.075), (0.735, 0.740, 0.080), (0.750, 0.755, 0.080), (0.765, 0.770, 0.080)):
                m.di()
                m.segi([(x - w, y, z1), (x + w, y, z1), (x + w, y, z0), (x - w, y, z0)], KAIN)
        m.di()
        m.warna = (255, 226, 176)
        m.kotak(-0.75, 0.75, H - 0.075, H - 0.045, 0.30, 0.34, NYALA, 0, "Y")
    else:
        m.warna = (44, 40, 36)
        m.segi([(-X + 0.09, 0.90, Z - 0.06), (X - 0.09, 0.90, Z - 0.06), (X - 0.09, 1.80, Z - 0.06), (-X + 0.09, 1.80, Z - 0.06)], KAYU)
    for i in range(9):                                                                      # rak depan di bawah meja
        x = -0.80 + 0.20 * i
        if r or i % 2 == 0:
            majalah(m, g, x, 0.36, 0.722, 0.165 if r else 0.24, 0.24, -0.12)
    if r:
        m.warna = (40, 42, 42)
        m.kotak(-0.92, 0.92, 0.335, 0.350, 0.685, 0.755, BAJA, 0, "z")
        for y in (0.42, 0.50):
            m.batang((-0.92, y, 0.752), (0.92, y, 0.752), 0.004, BAJA, 5)
    # atap: pelat dengan lis bertingkat dan bubungan rendah
    m.warna = HT
    m.kotak(-1.18, 1.18, H, H + 0.05, -0.80, 0.90, CAT, b, "")
    m.kotak(-1.30, 1.30, H + 0.05, H + 0.16, -0.85, 1.05, CAT, b * 1.5, "")
    m.warna = (30, 74, 54)
    P, q = [(-1.26, H + 0.16, 1.01), (1.26, H + 0.16, 1.01), (1.26, H + 0.16, -0.81), (-1.26, H + 0.16, -0.81)], [(-0.7, H + 0.30, 0.1), (0.7, H + 0.30, 0.1)]
    m.segi([P[0], P[1], q[1], q[0]], CAT)
    m.segi([P[2], P[3], q[0], q[1]], CAT)
    m.segi([P[1], P[2], q[1]], CAT)
    m.segi([P[3], P[0], q[0]], CAT)
    tenda_miring(m, r, -1.2, 1.2, 2.06, 0.70, 1.83, 1.42, 0.13, [(172, 48, 38), (228, 220, 202)], 12 if r else 6)
    if r:
        for x in (-1.17, 1.17):
            m.warna = HITAM
            m.pipa([(x, 1.60, 0.66), (x, 1.82, 1.40)], 0.010, BAJA, 6)
    return m


# ---------- gerobak kopi 1,8 x 0,9 m ----------
def gerobak_kopi(r):
    m, g = Lp("gerobak_kopi", r), RNG(9)
    KR, HJ = (226, 216, 192), (44, 78, 66)
    b = 0.010 if r else 0
    m.warna = HJ
    m.kotak(-0.90, 0.90, 0.175, 0.24, -0.45, 0.45, CAT, b, "")
    m.warna = KR
    m.kotak(-0.88, 0.88, 0.24, 1.00, -0.43, 0.43, CAT, b, "yY")
    if r:                                                                                   # panel berbingkai di keempat sisi
        for sg in (1, -1):
            for i in range(3):
                x = -0.58 + 0.58 * i
                m.di(yaw=0 if sg > 0 else math.pi)
                m.warna = (206, 194, 166)
                for q in ((x - 0.25, x + 0.25, 0.32, 0.345), (x - 0.25, x + 0.25, 0.895, 0.92), (x - 0.25, x - 0.225, 0.345, 0.895), (x + 0.225, x + 0.25, 0.345, 0.895)):
                    m.kotak(*q, 0.43, 0.442, CAT, 0.004, "z")
                m.warna = (188, 172, 140)
                for j in range(6):
                    xx = x - 0.215 + 0.0717 * (j + 0.5)
                    m.kotak(xx - 0.033, xx + 0.033, 0.350, 0.890, 0.430, 0.436, KAYU, 0.002, "zyY")
        m.di()
    m.warna = (142, 94, 58)
    m.kotak(-0.95, 0.95, 1.00, 1.045, -0.50, 0.50, KAYU, b, "")
    # dua roda berjari-jari, as, dan kaki depan
    for sg in (-1, 1):
        x = sg * 0.945
        a = np.linspace(0, TP, 33 if r else 11)
        m.warna = (26, 26, 28)
        m.pipa(np.stack([0 * a + x, 0.24 + 0.222 * np.sin(a), 0.222 * np.cos(a)], 1), 0.018, KARET, 8, False)
        m.warna = (150, 58, 40)
        m.pipa(np.stack([0 * a + x, 0.24 + 0.196 * np.sin(a), 0.196 * np.cos(a)], 1), 0.013, CAT, 6, False)
        for i in range(10 if r else 4):
            q = TP * i / (10 if r else 4)
            m.batang((x, 0.24, 0), (x, 0.24 + 0.19 * math.sin(q), 0.19 * math.cos(q)), 0.008, CAT, 5)
        m.pipa([(x - 0.045, 0.24, 0), (x + 0.045, 0.24, 0)], 0.034, KROM, 12)
    if r:
        m.warna = HITAM
        m.pipa([(-0.90, 0.24, 0), (0.90, 0.24, 0)], 0.015, BAJA, 6)
        for x in (-0.7, 0.7):
            m.batang((x, 0.0, 0.36), (x, 0.18, 0.36), 0.014, BAJA, 6)
            m.bubut([(0.032, 0), (0.032, 0.012), (0.014, 0.018)], KARET, 10, (x, 0, 0.36))
        m.pipa([(0.90, 0.80, -0.30), (1.08, 0.86, -0.30), (1.08, 0.86, 0.30), (0.90, 0.80, 0.30)], 0.015, KROM, 8)     # gagang dorong
    # mesin espreso
    m.warna = (176, 178, 180)
    m.kotak(-0.72, -0.18, 1.075, 1.30, -0.34, 0.02, KROM, 0.018 if r else 0, "")
    m.kotak(-0.72, -0.18, 1.30, 1.47, -0.34, 0.10, KROM, 0.022 if r else 0, "")
    if r:
        m.warna = (34, 34, 36)
        for x in (-0.66, -0.24):
            for z in (-0.28, -0.02):
                m.bubut([(0.022, 1.045), (0.018, 1.08)], KARET, 10, (x, 0, z))
        m.kotak(-0.70, -0.20, 1.085, 1.10, 0.02, 0.15, BAJA, 0.004, "")                      # baki tetes
        for x in (-0.58, -0.32):                                                            # kepala seduh dan gagang saringan
            m.warna = (170, 172, 174)
            m.bubut([(0.036, 1.225), (0.040, 1.235), (0.040, 1.30)], KROM, 16, (x, 0, 0.075))
            m.warna = (48, 32, 24)
            m.pipa([(x, 1.245, 0.10), (x, 1.235, 0.225)], [0.010, 0.014], KAYU, 8)
            m.warna = (240, 238, 232)
            m.bubut([(0.020, 1.10), (0.030, 1.115), (0.036, 1.155), (0.033, 1.155), (0.026, 1.118), (0.001, 1.112)], CAT, 14, (x, 0, 0.085))
        m.warna = (170, 172, 174)
        m.pipa([(-0.20, 1.30, 0.09), (-0.165, 1.28, 0.13), (-0.160, 1.14, 0.15)], 0.006, KROM, 6)
        for i in range(10):                                                                 # cangkir terbalik di atas mesin
            m.warna = (238, 236, 230)
            c = (-0.66 + 0.105 * (i % 5), 1.47, -0.26 + 0.13 * (i // 5))
            m.bubut([(0.038, 0.0), (0.036, 0.02), (0.026, 0.055), (0.020, 0.062), (0.001, 0.062)], CAT, 12, c)
        m.warna = (40, 40, 42)                                                              # penggiling biji
        m.bubut([(0.075, 1.045), (0.075, 1.07), (0.058, 1.08), (0.058, 1.26), (0.070, 1.27), (0.070, 1.30)], CAT, 18, (0.02, 0, -0.18))
        m.warna = (92, 60, 40)
        m.bubut([(0.055, 1.30), (0.088, 1.42), (0.001, 1.425)], BUAH, 18, (0.02, 0, -0.18))
        for i, (x, z, w) in enumerate(((0.26, -0.24, (108, 66, 40)), (0.41, -0.24, (150, 96, 56)), (0.56, -0.24, (196, 164, 116)))):     # stoples bertutup
            m.warna = w
            m.bubut([(0.054, 1.045), (0.058, 1.06), (0.058, 1.19), (0.048, 1.205)], BUAH, 16, (x, 0, z))
            m.warna = (150, 152, 154)
            m.bubut([(0.052, 1.203), (0.052, 1.225), (0.010, 1.232), (0.014, 1.250), (0.001, 1.258)], KROM, 14, (x, 0, z))
        for i in range(3):                                                                  # menara cangkir kertas
            for q in range(6 - i):
                m.warna = [(236, 232, 222), (226, 220, 206)][q % 2]
                y = 1.045 + 0.030 * q
                m.bubut([(0.040, y), (0.034, y + 0.034)] if q < 5 - i else [(0.040, y), (0.028, y + 0.10), (0.001, y + 0.10)], KAIN, 14, (0.32 + 0.11 * i, 0, 0.30))
        m.warna = (212, 214, 214)                                                           # etalase kue
        m.kotak(0.56, 0.86, 1.045, 1.062, 0.02, 0.36, CAT, 0.003, "")
        for i in range(6):
            m.bola((0.63 + 0.085 * (i % 3), 1.082, 0.10 + 0.16 * (i // 3)), (0.036, 0.024, 0.048), ubah(g, (186, 122, 62), 16), BUAH, 9, 6, yaw=0.4 * i)
        m.warna = (34, 38, 40)                                                              # papan menu berkaki di sisi depan
        m.di((-0.02, 1.045, 0.40), pitch=-0.22)
        m.kotak(-0.14, 0.14, 0.0, 0.24, -0.006, 0.006, KAYU, 0.003, "y")
        m.warna = (224, 220, 208)
        for i, w in enumerate((0.09, 0.10, 0.07, 0.10, 0.08)):
            y = 0.20 - 0.037 * i
            m.segi([(-0.11, y - 0.005, 0.0075), (-0.11 + w, y - 0.005, 0.0075), (-0.11 + w, y + 0.005, 0.0075), (-0.11, y + 0.005, 0.0075)], KAIN)
            m.segi([(0.07, y - 0.005, 0.0075), (0.11, y - 0.005, 0.0075), (0.11, y + 0.005, 0.0075), (0.07, y + 0.005, 0.0075)], KAIN)
        m.di()
    else:
        m.warna = (60, 48, 40)
        m.kotak(0.22, 0.60, 1.045, 1.22, -0.30, -0.18, CAT, 0, "y")
    # tiang dan kanopi lengkung bergaris
    m.warna = HITAM
    for x in (-0.85, 0.85):
        for z in ((-0.40, 0.40) if r else (-0.40,)):
            m.batang((x, 1.045, z), (x, 2.27, z), 0.014, CAT, 8)
    n, nv = 10 if r else 5, 8 if r else 2
    W2 = [(158, 48, 38), (232, 226, 210)]
    for i in range(n):
        a0, a1 = -1.0 + 2.0 * i / n, -1.0 + 2.0 * (i + 1) / n
        m.warna = W2[i % 2]
        t = np.linspace(-1, 1, nv + 1)
        G = np.array([[(x, 2.27 + 0.13 * math.cos(s * 1.35) - 0.03, 0.60 * s) for x in (a0, a1)] for s in t])
        m.grid(G[::-1], KAIN)
        m.grid(G[::-1] - [0, 0.006, 0], KAIN, balik=True)
        for sg in (1, -1):
            q = 6 if r else 1
            s = np.linspace(0, 1, q + 1)
            y = G[-1 if sg > 0 else 0][0][1]
            J = np.array([[(a0 + (a1 - a0) * u, y - 0.12 * ((0.55 + 0.45 * math.sin(math.pi * u)) if r else 0.85), sg * 0.602) for u in s], [(a0 + (a1 - a0) * u, y, sg * 0.60) for u in s]])
            m.grid(J, KAIN)
            m.grid(J, KAIN, balik=True)
    if r:
        for z in (-0.40, 0.40):
            m.warna = HITAM
            m.batang((-1.0, 2.285, z), (1.0, 2.285, z), 0.010, BAJA, 6)
        m.warna = (255, 214, 150)
        for i in range(9):                                                                  # untaian bohlam kecil di tepi depan
            m.bola((-0.92 + 0.23 * i, 2.165 - 0.02 * (i % 2), 0.575), 0.017, (255, 214, 150), NYALA, 8, 5)
    return m


# ---------- halte bus 5,4 x 1,8 m ----------
PX, PZ = 3.2, 0.65


def halte(r):
    m, g = Lp("halte", r), RNG(3)
    b = 0.008 if r else 0
    for x in (-2.45, 0.0, 2.45):
        m.warna = ABU
        m.kotak(x - 0.04, x + 0.04, 0.0, 2.50, -0.76, -0.68, BAJA, b, "yY")
        if r:
            m.kotak(x - 0.09, x + 0.09, 0, 0.012, -0.81, -0.63, BAJA, 0.003, "y")
            for sx in (-1, 1):
                for sz in (-1, 1):
                    m.bubut([(0.009, 0.012), (0.009, 0.022), (0.001, 0.025)], BAJA, 6, (x + sx * 0.068, 0, -0.72 + sz * 0.068))
            t = np.linspace(0, 1, 7)                                                        # konsol lengkung penahan atap
            m.pipa(np.stack([0 * t + x, 2.12 + 0.36 * np.sin(t * math.pi / 2), -0.68 + 1.38 * (1 - np.cos(t * math.pi / 2))], 1), 0.022, BAJA, 8)
    m.warna = ABU
    for y in (0.12, 2.42):
        m.kotak(-2.45, 2.45, y - 0.03, y + 0.03, -0.75, -0.69, BAJA, b, "xX")
    if r:
        for x in (-2.45, 2.45):                                                             # bingkai kaca samping
            for y in (0.17, 2.40):
                m.kotak(x - 0.02, x + 0.02, y - 0.02, y + 0.02, -0.68, 0.26, BAJA, 0.004, "z")
            m.kotak(x - 0.022, x + 0.022, 0.0, 2.44, 0.24, 0.285, BAJA, 0.006, "yY")
        for x in np.linspace(-2.2, 2.2, 10):                                                # jepit kaca
            for y in (0.17, 2.37):
                m.warna = (150, 152, 154)
                m.kotak(x - 0.03, x + 0.03, y - 0.02, y + 0.02, -0.700, -0.672, KROM, 0.004, "")
    # atap tipis dengan tepi menurun, talang belakang, plafon berlampu
    m.warna = (206, 208, 206)
    m.kotak(-2.70, 2.70, 2.53, 2.60, -0.95, 0.85, CAT, 0.022 if r else 0, "")
    if r:
        m.warna = (150, 154, 154)
        m.kotak(-2.62, 2.62, 2.60, 2.625, -0.86, 0.76, CAT, 0.010, "y")
        for x in np.linspace(-2.1, 2.1, 7):                                                 # rusuk lembar atap
            m.kotak(x - 0.014, x + 0.014, 2.625, 2.648, -0.84, 0.74, CAT, 0.004, "y")
        m.warna = ABU
        m.kotak(-2.60, 2.60, 2.47, 2.53, -0.93, -0.83, BAJA, 0.006, "Y")
        m.pipa([(-2.56, 2.48, -0.88), (-2.56, 2.30, -0.80), (-2.53, 2.10, -0.74), (-2.53, 0.06, -0.74)], 0.022, BAJA, 8)
        m.warna = (244, 248, 255)
        for x in (-1.25, 1.25):
            m.kotak(x - 0.62, x + 0.62, 2.512, 2.531, -0.10, -0.02, NYALA, 0, "Y")
    # bangku bilah kayu dengan sandaran lengan
    for i, z in enumerate((-0.60, -0.525, -0.45, -0.375, -0.30) if r else (-0.45,)):
        m.warna = [(148, 102, 62), (140, 95, 57), (152, 106, 66), (144, 98, 60), (150, 104, 64)][i]
        w = 0.032 if r else 0.19
        m.kotak(-1.5, 1.5, 0.440, 0.478, z - w, z + w, KAYU, 0.006 if r else 0, "")
    m.warna = (70, 74, 76)
    for x in (-1.3, 0.0, 1.3) if r else (-1.3, 1.3):
        if r:
            m.pipa([(x, 0.012, -0.30), (x, 0.30, -0.34), (x, 0.42, -0.45), (x, 0.42, -0.60), (x, 0.42, -0.30)], 0.017, TUANG, 8)
            m.pipa([(x, 0.012, -0.60), (x, 0.30, -0.56), (x, 0.42, -0.50)], 0.017, TUANG, 8)
            m.pipa([(x, 0.44, -0.31), (x, 0.60, -0.30), (x, 0.655, -0.35), (x, 0.655, -0.55), (x, 0.60, -0.60), (x, 0.44, -0.595)], 0.013, TUANG, 8)
        else:
            m.kotak(x - 0.03, x + 0.03, 0, 0.44, -0.60, -0.30, TUANG, 0, "yY")
    # kotak peta jalur di dinding belakang
    if r:
        m.warna = (58, 62, 64)
        m.kotak(1.50, 2.24, 0.78, 1.98, -0.70, -0.645, CAT, 0.010, "z")
        m.warna = (232, 232, 226)
        m.segi([(1.55, 0.83, -0.643), (2.19, 0.83, -0.643), (2.19, 1.93, -0.643), (1.55, 1.93, -0.643)], KAIN)
        W = [(196, 52, 44), (42, 98, 168), (226, 160, 46), (52, 132, 88)]
        for i in range(4):                                                                  # garis jalur dan titik haltenya
            J = [(1.60, 1.72 - 0.17 * i), (1.78 + 0.05 * i, 1.72 - 0.17 * i), (1.96, 1.50 - 0.13 * i), (2.14, 1.50 - 0.13 * i)]
            for (x0, y0), (x1, y1) in zip(J[:-1], J[1:]):
                d = np.array([x1 - x0, y1 - y0])
                d = d / np.linalg.norm(d)
                n = np.array([-d[1], d[0]]) * 0.009
                m.warna = W[i]
                m.segi([(x0 - n[0], y0 - n[1], -0.641), (x1 - n[0], y1 - n[1], -0.641), (x1 + n[0], y1 + n[1], -0.641), (x0 + n[0], y0 + n[1], -0.641)], KAIN)
            for x0, y0 in J:
                m.warna = (30, 32, 34)
                m.segi([(x0 - 0.012, y0 - 0.012, -0.639), (x0 + 0.012, y0 - 0.012, -0.639), (x0 + 0.012, y0 + 0.012, -0.639), (x0 - 0.012, y0 + 0.012, -0.639)], KAIN)
        m.warna = (60, 62, 66)
        for i in range(5):
            m.segi([(1.60, 0.90 + 0.025 * i, -0.641), (2.10 - 0.05 * (i % 3), 0.90 + 0.025 * i, -0.641), (2.10 - 0.05 * (i % 3), 0.910 + 0.025 * i, -0.641), (1.60, 0.910 + 0.025 * i, -0.641)], KAIN)
    # layar kedatangan bergantung (gambarnya p_busStopS)
    m.warna = (26, 28, 30)
    m.kotak(-2.035, -1.965, 1.98, 2.38, -0.20, 0.80, CAT, 0.012 if r else 0, "")
    m.warna = ABU
    for z in (-0.05, 0.65):
        m.batang((-2.0, 2.37, z), (-2.0, 2.54, z), 0.011, BAJA, 6)
    # tiang tanda halte
    m.warna = (88, 92, 94)
    m.bubut([(0.13, 0), (0.13, 0.015), (0.075, 0.03), (0.062, 0.06), (0.052, 0.10), (0.050, 2.86), (0.056, 2.87), (0.050, 2.90), (0.001, 2.915)], CAT, 18, (PX, 0, PZ))
    if r:
        m.warna = (150, 152, 154)
        for y in (2.36, 2.74):
            m.bubut([(0.056, y - 0.018), (0.056, y + 0.018)], KROM, 16, (PX, 0, PZ))
    # piktogram bus putih di kedua muka papan
    m.warna = (238, 238, 234)
    for sg in (1, -1) if r else ():
        def P(z0, z1, y0, y1, w=None, d=0.0305):
            if w:
                m.warna = w
            x = PX + sg * d
            q = [(x, y0, PZ - z0 * sg), (x, y0, PZ - z1 * sg), (x, y1, PZ - z1 * sg), (x, y1, PZ - z0 * sg)]
            m.segi(q, KAIN)
        P(-0.15, 0.15, 2.40, 2.70, (238, 238, 234))
        P(-0.125, 0.125, 2.52, 2.625, (40, 46, 52), 0.0315)
        P(-0.09, 0.09, 2.645, 2.675, (40, 46, 52), 0.0315)
        P(-0.125, -0.085, 2.435, 2.465, (40, 46, 52), 0.0315)
        P(0.085, 0.125, 2.435, 2.465, (40, 46, 52), 0.0315)
        P(-0.12, -0.07, 2.362, 2.40, (238, 238, 234))
        P(0.07, 0.12, 2.362, 2.40, (238, 238, 234))
    return m


def halte_warna(r):
    """Bagian berwarna jalur: papan tanda dan lis atap (warna instans)."""
    m = Lp("halte_warna", r)
    m.warna = (255, 255, 255)
    m.kotak(-2.70, 2.70, 2.38, 2.58, 0.842, 0.882, WARNA, 0.010 if r else 0, "")
    n = 7 if r else 1                                                                       # papan tanda bersudut bulat 62 cm
    h, q = 0.31, 0.055
    S = []
    for cx, cy, a0 in ((h - q, h - q, 0), (-h + q, h - q, 1), (-h + q, -h + q, 2), (h - q, -h + q, 3)):
        for i in range(n):
            a = (a0 + (i / max(n - 1, 1) if n > 1 else 0.5)) * math.pi / 2
            S.append((cx + q * math.cos(a), cy + q * math.sin(a)))
    for sg in (1, -1):
        c = (PX + sg * 0.028, 2.55, PZ)
        for i in range(len(S)):
            p, w = S[i], S[(i + 1) % len(S)]
            T = [c, (c[0], 2.55 + p[1], PZ - sg * p[0]), (c[0], 2.55 + w[1], PZ - sg * w[0])]
            m.segi(T, WARNA)
    for i in range(len(S)):
        p, w = S[i], S[(i + 1) % len(S)]
        m.segi([(PX + 0.028, 2.55 + p[1], PZ - p[0]), (PX - 0.028, 2.55 + p[1], PZ - p[0]), (PX - 0.028, 2.55 + w[1], PZ - w[0]), (PX + 0.028, 2.55 + w[1], PZ - w[0])], WARNA)
    return m


# ---------- kafe luar ----------
def meja_kafe(r):
    m = Lp("meja_kafe", r)
    m.warna = (214, 208, 196)
    m.bubut([(0.001, 0.722), (0.405, 0.722), (0.416, 0.728), (0.420, 0.740), (0.416, 0.754), (0.405, 0.760), (0.001, 0.760)], 11, 32)
    m.warna = (150, 118, 66)
    m.bubut([(0.4215, 0.730), (0.4235, 0.733), (0.4235, 0.749), (0.4215, 0.752)], KROM, 32)
    m.warna = HITAM
    m.bubut([(0.055, 0.05), (0.036, 0.09), (0.028, 0.14), (0.036, 0.17), (0.026, 0.20), (0.022, 0.60), (0.034, 0.64), (0.10, 0.705), (0.16, 0.722)], TUANG, 16)
    for i in range(4 if r else 3):
        a = TP * i / (4 if r else 3) + 0.4
        c, s = math.cos(a), math.sin(a)
        m.pipa([(0.03 * c, 0.10, 0.03 * s), (0.13 * c, 0.085, 0.13 * s), (0.22 * c, 0.035, 0.22 * s), (0.27 * c, 0.014, 0.27 * s)], [0.020, 0.018, 0.015, 0.013], TUANG, 8)
    return m


def kursi_kafe(r):
    """Kursi bistro: rangka baja lengkung, dudukan dan sandaran bilah kayu, menghadap +z."""
    m = Lp("kursi_kafe", r)
    m.warna = HITAM
    for sg in (-1, 1):
        m.pipa([(sg * 0.185, 0.0, 0.20), (sg * 0.185, 0.24, 0.185), (sg * 0.185, 0.43, 0.175)], 0.011, BAJA, 8)
        m.pipa([(sg * 0.185, 0.0, -0.235), (sg * 0.185, 0.25, -0.185), (sg * 0.185, 0.45, -0.175), (sg * 0.182, 0.68, -0.205), (sg * 0.170, 0.86, -0.245)], 0.011, BAJA, 8)
        m.pipa([(sg * 0.185, 0.432, -0.18), (sg * 0.185, 0.432, 0.18)], 0.010, BAJA, 6)
        if r:
            for z in (0.20, -0.235):
                m.bubut([(0.014, 0), (0.014, 0.018), (0.011, 0.02)], KARET, 8, (sg * 0.185, 0, z))
    if r:
        m.pipa([(-0.185, 0.17, 0.19), (0.185, 0.17, 0.19)], 0.007, BAJA, 6)
        m.pipa([(-0.185, 0.17, -0.20), (0.185, 0.17, -0.20)], 0.007, BAJA, 6)
        t = np.linspace(0, math.pi, 9)
        m.pipa(np.stack([-0.170 * np.cos(t), 0.86 + 0.045 * np.sin(t), 0 * t - 0.245 - 0.012 * np.sin(t)], 1), 0.011, BAJA, 8)
    for i, z in enumerate(np.linspace(-0.165, 0.175, 6) if r else (0.0,)):
        m.warna = [(150, 102, 62), (142, 96, 58), (154, 108, 68)][i % 3]
        w = 0.025 if r else 0.20
        m.kotak(-0.205, 0.205, 0.442, 0.460, z - w, z + w, KAYU, 0.004 if r else 0, "")
    for i, (y, z) in enumerate(((0.62, -0.190), (0.715, -0.207), (0.81, -0.230)) if r else ((0.715, -0.207),)):
        m.warna = [(148, 100, 60), (154, 106, 66), (144, 98, 60)][i]
        h = 0.030 if r else 0.13
        m.di((0, y, z), pitch=-0.20)
        m.kotak(-0.182, 0.182, -h, h, -0.004, 0.012, KAYU, 0.004 if r else 0, "")
    m.di()
    return m


def lampu_kafe(r):
    """Bohlam sangkar kecil yang bergantung di bawah payung, pusat 2,05 m."""
    m = Lp("lampu_kafe", r)
    m.bola((0, 2.05, 0), (0.042, 0.050, 0.042), (255, 214, 150), NYALA, 12, 8)
    if r:
        m.warna = HITAM
        m.bubut([(0.020, 2.092), (0.022, 2.10), (0.020, 2.135), (0.006, 2.145), (0.004, 2.24)], CAT, 12)
        for i in range(6):
            a = TP * i / 6
            t = np.linspace(-1.35, 1.1, 7)
            m.pipa(np.stack([0.058 * np.cos(t) * math.cos(a), 2.05 + 0.066 * np.sin(t), 0.058 * np.cos(t) * math.sin(a)], 1), 0.002, BAJA, 3, False)
    return m


def _payung(nama, r, w):
    """Payung kafe 2,3 m bertiang: kain delapan bidang dengan lidah, rusuk, dan penopang."""
    m = Lp(nama, r)
    m.warna = (206, 204, 198)
    m.bubut([(0.025, 0.0), (0.025, 2.56), (0.034, 2.565), (0.030, 2.60), (0.001, 2.64)], CAT, 12)
    m.warna = (120, 120, 118)
    n, rk = 8, 5 if r else 2
    R, y0, h = 1.15, 2.14, 0.43
    q = 4 if r else 1
    P = np.zeros((rk + 1, n * q + 1, 3))
    for j in range(rk + 1):
        t = 1 - j / rk
        for i in range(n * q + 1):
            a, f = TP * i / (n * q), (i % q) / q
            e = R * t * (1 - 0.18 * f * (1 - f))
            P[j, i] = (e * math.cos(-a), y0 + h * (1 - t ** 1.15) - 0.10 * t * f * (1 - f), e * math.sin(-a))
    aa = -TP * np.arange(n * q + 1) / (n * q)
    N = np.broadcast_to(np.stack([0.36 * np.cos(aa), 1 + 0 * aa, 0.36 * np.sin(aa)], 1) / 1.063, P.shape)
    m.warna = w
    m.grid(P, KAIN, N)
    m.grid(P - [0, 0.006, 0], KAIN, -N, balik=True)
    B = P[0]
    L = B.copy()
    for i in range(n * q + 1):
        f = (i % q) / q
        L[i, 1] -= 0.10 + 0.05 * math.sin(math.pi * f) if q > 1 else 0.13
    ke_luar = np.stack([np.cos(aa), 0 * aa, np.sin(aa)], 1)
    m.warna = tuple(int(x * 0.92) for x in w)
    m.grid(np.array([L, B]), KAIN, np.array([ke_luar] * 2))
    m.grid(np.array([L, B]) - ke_luar * 0.004, KAIN, -np.array([ke_luar] * 2), balik=True)
    if r:
        for i in range(n):
            a = -TP * i / n
            c, s = math.cos(a), math.sin(a)
            m.warna = (196, 194, 188)
            m.pipa([(0.03 * c, 2.52, 0.03 * s), (0.58 * c, 2.335, 0.58 * s), (1.13 * c, 2.125, 1.13 * s)], 0.006, BAJA, 5)
            m.pipa([(0.035 * c, 1.88, 0.035 * s), (0.58 * c, 2.325, 0.58 * s)], 0.005, BAJA, 5)
        m.bubut([(0.040, 1.85), (0.044, 1.87), (0.040, 1.91)], BAJA, 12)
    return m


def payung_merah(r):
    return _payung("payung_merah", r, (176, 48, 42))


def payung_biru(r):
    return _payung("payung_biru", r, (44, 92, 138))


def payung_kuning(r):
    return _payung("payung_kuning", r, (222, 164, 58))


def payung_hijau(r):
    return _payung("payung_hijau", r, (56, 112, 76))


# ---------- sepeda ----------
def sepeda(r):
    """Sepeda kota: rangka berlian, roda 28 inci berjari-jari, sepatbor, boncengan, rantai. Depan = +z."""
    m = Lp("sepeda", r)
    BR, RB, y0 = (42, 84, 140), 0.335, 0.345
    a = np.linspace(0, TP, 41 if r else 13)
    for z in (-0.52, 0.52):
        m.warna = (24, 24, 25)
        m.pipa(np.stack([0 * a, y0 + RB * np.sin(a), z + RB * np.cos(a)], 1), 0.017 if r else 0.022, KARET, 8, False)
        if not r:
            continue
        m.warna = (176, 178, 180)
        m.pipa(np.stack([0 * a, y0 + (RB - 0.020) * np.sin(a), z + (RB - 0.020) * np.cos(a)], 1), 0.010, KROM, 6, False)
        m.pipa([(-0.045, y0, z), (0.045, y0, z)], 0.019, KROM, 10)
        for i in range(28):
            q, sg = TP * i / 28, (-1) ** i
            m.pipa([(sg * 0.026, y0 + 0.018 * math.sin(q + 0.9 * sg), z + 0.018 * math.cos(q + 0.9 * sg)), (0, y0 + (RB - 0.024) * math.sin(q), z + (RB - 0.024) * math.cos(q))], 0.0016, KROM, 3, False)
        t = np.linspace(0.10 * math.pi, 0.95 * math.pi, 13) if z < 0 else np.linspace(0.22 * math.pi, 0.95 * math.pi, 13)      # sepatbor
        t = t if z < 0 else t - 0.08 * math.pi
        P = np.stack([np.stack([0 * t + x, y0 + (RB + 0.030 - 0.010 * abs(x) / 0.026) * np.sin(math.pi - t), z + (RB + 0.030 - 0.010 * abs(x) / 0.026) * np.cos(math.pi - t)], 1) for x in (-0.026, 0.0, 0.026)])
        m.warna = BR
        m.grid(P, CAT)
        m.grid(P, CAT, balik=True)
    SB, ST, HT0, HT1, RA, FA = (0, 0.29, -0.09), (0, 0.80, -0.235), (0, 0.66, 0.335), (0, 0.80, 0.295), (0, y0, -0.52), (0, y0, 0.52)
    m.warna = BR
    m.batang(SB, ST, 0.016, CAT, 10)
    m.batang(SB, HT0, 0.018, CAT, 10)
    m.batang((0, 0.745, -0.220), HT1, 0.015, CAT, 10)
    m.batang(HT0, HT1, 0.020, CAT, 10)
    for sg in (-1, 1):
        m.pipa([(sg * 0.012, 0.29, -0.11), (sg * 0.045, 0.31, -0.24), (sg * 0.050, y0, -0.52)], 0.009, CAT, 6)
        m.pipa([(sg * 0.010, 0.755, -0.225), (sg * 0.046, 0.60, -0.33), (sg * 0.050, y0, -0.52)], 0.007, CAT, 6)
        m.pipa([(sg * 0.012, 0.655, 0.337), (sg * 0.046, 0.62, 0.350), (sg * 0.050, 0.48, 0.42), (sg * 0.050, y0, 0.52)], 0.010, CAT, 6)
    m.warna = (60, 60, 62)
    m.batang(ST, (0, 0.88, -0.258), 0.0125, KROM, 8)
    if r:
        m.pipa([(0, 0.80, 0.295), (0, 0.93, 0.262), (0, 0.955, 0.30), (0, 0.96, 0.335)], 0.012, KROM, 8)
        J = [(-0.29, 0.965, 0.19), (-0.27, 0.975, 0.26), (-0.17, 0.985, 0.325), (0, 0.965, 0.335), (0.17, 0.985, 0.325), (0.27, 0.975, 0.26), (0.29, 0.965, 0.19)]
        m.pipa(J, 0.011, KROM, 8)
        for sg in (-1, 1):
            m.warna = (72, 46, 30)
            m.pipa([(sg * 0.296, 0.962, 0.165), (sg * 0.276, 0.972, 0.245)], 0.016, KARET, 8)
            m.warna = (150, 152, 154)
            m.pipa([(sg * 0.235, 0.975, 0.30), (sg * 0.262, 0.955, 0.285), (sg * 0.285, 0.940, 0.215)], 0.005, KROM, 5)
    else:
        m.batang((0, 0.80, 0.295), (0, 0.97, 0.26), 0.014, KROM, 4)
        m.kotak(-0.28, 0.28, 0.955, 0.985, 0.22, 0.26, KROM, 0, "")
    m.warna = (62, 40, 28)                                                                  # sadel kulit
    G = []
    for z, w, y in ((-0.385, 0.045, 0.905), (-0.36, 0.080, 0.918), (-0.31, 0.085, 0.915), (-0.25, 0.055, 0.905), (-0.18, 0.024, 0.905), (-0.13, 0.016, 0.898)):
        G.append([(w * math.cos(q), y + 0.018 * math.sin(q) - 0.02 * abs(math.cos(q)) ** 2, z) for q in np.linspace(0, math.pi, 9 if r else 4)])
    m.grid(np.array(G), KARET, balik=True)
    m.grid(np.array(G) - [0, 0.012, 0], KARET, balik=False)
    if r:
        m.warna = (170, 172, 174)                                                           # engkol, gir, rantai, pedal
        m.pipa([(-0.065, 0.29, -0.09), (0.065, 0.29, -0.09)], 0.020, KROM, 10)
        q = np.linspace(0, TP, 25)
        m.pipa(np.stack([0 * q + 0.048, 0.29 + 0.088 * np.sin(q), -0.09 + 0.088 * np.cos(q)], 1), 0.005, KROM, 5, False)
        for i in range(5):
            m.batang((0.048, 0.29, -0.09), (0.048, 0.29 + 0.086 * math.sin(TP * i / 5), -0.09 + 0.086 * math.cos(TP * i / 5)), 0.006, KROM, 5)
        for sg in (-1, 1):
            e = np.array([sg * 0.075, 0.29 - sg * 0.10, -0.09 + sg * 0.135])
            m.batang((sg * 0.062, 0.29, -0.09), e, 0.009, KROM, 6)
            m.warna = (30, 30, 32)
            m.kotak(min(e[0], e[0] + sg * 0.095), max(e[0], e[0] + sg * 0.095), e[1] - 0.012, e[1] + 0.012, e[2] - 0.035, e[2] + 0.035, KARET, 0.005, "")
            m.warna = (170, 172, 174)
        m.warna = (84, 78, 70)
        m.batang((0.048, 0.378, -0.09), (0.048, y0 + 0.036, -0.52), 0.004, BAJA, 4)
        m.batang((0.048, 0.202, -0.09), (0.048, y0 - 0.036, -0.52), 0.004, BAJA, 4)
        m.warna = (34, 35, 37)                                                              # boncengan
        for x in (-0.055, 0.0, 0.055):
            m.pipa([(x, 0.728, -0.30), (x, 0.730, -0.74)], 0.006, BAJA, 6)
        for z in (-0.33, -0.52, -0.73):
            m.batang((-0.058, 0.729, z), (0.058, 0.729, z), 0.005, BAJA, 5)
        for sg in (-1, 1):
            m.pipa([(sg * 0.055, 0.725, -0.62), (sg * 0.056, y0 + 0.01, -0.525)], 0.005, BAJA, 5)
        m.warna = (190, 30, 24)
        m.kotak(-0.028, 0.028, 0.665, 0.700, -0.758, -0.742, CAT, 0.005, "Z")
        m.warna = (190, 192, 194)
        m.bubut([(0.001, 0.36), (0.022, 0.365), (0.034, 0.385), (0.036, 0.405), (0.001, 0.408)], KROM, 14, (0, 0.80, 0), "z")
        m.warna = (60, 62, 64)
        m.pipa([(-0.045, y0 + 0.01, -0.50), (-0.13, 0.02, -0.40)], 0.007, BAJA, 6)            # standar samping
    return m


def rak_sepeda_kota(r):
    """Empat lengkung baja di x -1,2 .. 1,2 dengan alas berbaut, jari-jari 35 cm."""
    m = Lp("rak_sepeda_kota", r)
    m.warna = (168, 172, 174)
    a = np.linspace(0, math.pi, 19 if r else 8)
    for x in (-1.2, -0.4, 0.4, 1.2):
        J = np.stack([x + 0.35 * np.cos(a), 0.06 + 0.32 * np.sin(a), 0 * a], 1)
        m.pipa(np.concatenate([[(x + 0.35, 0, 0)], J, [(x - 0.35, 0, 0)]]), 0.024, KROM, 12)
        if r:
            for sg in (-1, 1):
                m.bubut([(0.062, 0), (0.062, 0.008), (0.056, 0.011), (0.026, 0.012)], BAJA, 18, (x + sg * 0.35, 0, 0))
                for i in range(3):
                    q = TP * i / 3 + 0.5
                    m.bubut([(0.008, 0.010), (0.008, 0.018), (0.001, 0.020)], BAJA, 6, (x + sg * 0.35 + 0.045 * math.cos(q), 0, 0.045 * math.sin(q)))
    return m


DAFTAR = [bak_tanaman, tonggak_beton, tonggak_besi, papan_arah_a, papan_arah_b, kios_koran, gerobak_kopi, halte, halte_warna, meja_kafe, kursi_kafe, payung_merah, payung_biru, payung_kuning, payung_hijau, sepeda, rak_sepeda_kota, lampu_kafe]
if __name__ == "__main__":
    simpan(sys.argv[1], "PerabotTepi", [lebar(f) for f in DAFTAR if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]], 40)
