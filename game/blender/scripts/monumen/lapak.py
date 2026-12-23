"""Lapak pasar: tenda kain berjuntai di atas rangka baja, meja papan, dan dagangan yang dibuat satu per satu. Tapak 2,4 x 1,1 m, tenda 3,0 x 2,2 m, sama dengan versi web.

python -I lapak.py <folder> [nama ...]     lapak_<jenis>.glb; dipasang monumen.gd lewat perabot_kota.gd. x = searah lorong, y = atas, z = depan belakang.
Bahan mengikuti shaders/perabot.gdshader, ditambah 12 kain berwarna instans dan 13 hasil bumi.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kota"))
import numpy as np
from benda import BAJA, CAT, KACA, KAIN, KARET, KAYU, KROM, NYALA, TUANG, Benda, simpan

WARNA, BUAH = 12, 13
TP = 2 * math.pi
KY, KY2, BESI = (150, 112, 74), (118, 84, 54), (92, 95, 98)


class Lp(Benda):
    def bola(s, c, r, w, k=BUAH, n=8, m=5, yaw=0.0, pitch=0.0, roll=0.0, lekuk=0.0):
        s.warna = w
        if not s.rinci:
            n, m = 6, 3
        R0, o0 = s.R, s.o
        s.di(c, yaw, pitch, roll)
        r = np.broadcast_to(np.asarray(r, float), 3)
        P = np.zeros((m + 1, n + 1, 3))
        for j in range(m + 1):
            a = math.pi * (j / m - 0.5)
            for i in range(n + 1):
                b = TP * i / n
                q = math.cos(a) * (1 + lekuk * math.cos(5 * b))
                y = math.sin(a) * (1 - lekuk * 3 * max(0, math.sin(a)) ** 8)
                P[j, i] = (q * math.sin(b), y, q * math.cos(b))
        N = P / np.maximum(np.linalg.norm(P, axis=2, keepdims=True), 1e-6) / r
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-6)
        for j in range(m):
            for i in range(n):
                q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                if j == 0:
                    q = [q[0], q[2], q[3]]
                elif j == m - 1:
                    q = q[:3]
                s.segi([P[a] * r for a in q], k, np.array([N[a] for a in q]))
        s.R, s.o = R0, o0


def ubah(rng, w, d=14):
    return tuple(int(np.clip(c + rng.normal(0, d) * 0.5 + e, 5, 250)) for c, e in zip(w, np.repeat(rng.normal(0, d), 3)))


def rangka(m, rng, belang):
    r = m.rinci
    X, Z = (-1.3, 1.3), (-0.7, 0.9)
    m.warna = BESI
    for x in X:
        for z in Z:
            m.kotak(x - 0.02, x + 0.02, 0.0, 2.32, z - 0.02, z + 0.02, BAJA, 0.004 if r else 0, "yY")
            if r:
                m.kotak(x - 0.055, x + 0.055, 0, 0.012, z - 0.055, z + 0.055, BAJA, 0, "y")
                m.kotak(x - 0.028, x + 0.028, 1.02, 1.10, z - 0.028, z + 0.028, KARET, 0.004)
    for z in Z:
        m.pipa([(-1.3, 2.28, z), (1.3, 2.28, z)], 0.016, BAJA, 6 if r else 4, False)
        if r:
            for sg in (-1, 1):
                m.pipa([(sg * 1.3, 1.95, z), (sg * 0.95, 2.28, z)], 0.010, BAJA, 6, False)
    for x in X:
        m.pipa([(x, 2.28, -0.7), (x, 2.28, 0.9)], 0.016, BAJA, 6 if r else 4, False)
    # tenda limas 3,0 x 2,2 m, puncak 2,9 m, kain sedikit melendut, juntai bergerigi bulat
    c, a, b, y0, y1 = 0.1, 1.5, 1.1, 2.30, 2.90
    sudut = [(-a, c + b), (a, c + b), (a, c - b), (-a, c - b)]
    nu, nv = (12, 5) if r else (6, 1)
    for i in range(4):
        p, q = np.array(sudut[i]), np.array(sudut[(i + 1) % 4])
        G = np.zeros((nv + 1, nu + 1, 3))
        for v in range(nv + 1):
            f = v / nv
            for u in range(nu + 1):
                g = u / nu
                e = (p + (q - p) * g) * (1 - f) + np.array([0, c]) * f
                lendut = -0.055 * math.sin(math.pi * g) * math.sin(math.pi * min(f * 1.15, 1)) if r else 0
                G[v, u] = (e[0], y0 + (y1 - y0) * f + lendut, e[1])
        for sisi in (1, -1):
            for u in range(nu):
                putih = belang and u % 2
                m.warna = (232, 226, 212) if putih else (255, 255, 255)
                H = G[:, u:u + 2] - np.array([0, 0.006 if sisi < 0 else 0, 0])
                m.grid(H, KAIN if putih else WARNA, balik=sisi < 0)
        d = (q - p) / np.linalg.norm(q - p)
        nn = np.array([d[1], 0, -d[0]]) * (1 if np.dot([d[1], -d[0]], (p + q) / 2 - [0, c]) > 0 else -1)
        L = np.linalg.norm(q - p)
        ng = nu
        for u in range(ng):                                   # juntai
            putih = belang and u % 2
            m.warna = (232, 226, 212) if putih else (255, 255, 255)
            s0, s1 = L * u / ng, L * (u + 1) / ng
            pts = [(s0, 0.0), (s1, 0.0)] + ([(s1 - (s1 - s0) * t, -0.15 - 0.055 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 6)] if r else [(s1, -0.19), (s0, -0.19)])
            goyang = 0.012 * math.sin(u * 1.9 + i)
            P = [np.array([p[0] + d[0] * x, y0 + y, p[1] + d[1] * x]) + nn * (goyang * (-y / 0.15)) for x, y in pts]
            for sisi in (1, -1):
                k = np.cross(P[1] - P[0], P[3] - P[0])
                m.segi(P if np.dot(k, nn) * sisi > 0 else P[::-1], KAIN if putih else WARNA, nn * sisi)
    if r:
        m.warna = BESI
        m.pipa([(0, 2.86, c), (0, 2.28, c)], 0.012, BAJA, 6, False)
        m.pipa([(-1.3, 2.28, c), (1.3, 2.28, c)], 0.014, BAJA, 6, False)
        m.warna = (24, 24, 26)
        m.pipa([(0.35, 2.27, c), (0.35, 2.02, c)], 0.004, KARET, 4, False)
        m.putar([(0.02, 2.02), (0.03, 1.99), (0.13, 1.93), (0.135, 1.92), (0.12, 1.925), (0.02, 1.98)], CAT, (46, 66, 58), 14, (0.35, 0, c)) if hasattr(m, "putar") else None
    m.bola((0.35, 1.93, c), 0.042, (255, 214, 150), NYALA, 8, 5)


def meja(m, rng, y=0.90, x0=-1.2, x1=1.2, z0=-0.55, z1=0.55):
    r = m.rinci
    n = 7 if r else 1
    for i in range(n):
        a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
        m.warna = ubah(rng, KY, 12)
        m.kotak(x0, x1, y - 0.028, y, a + (0.004 if r else 0), b - (0.004 if r else 0), KAYU, 0.003 if r else 0)
    m.warna = KY2
    for x in (x0 + 0.06, x1 - 0.06):
        for z in (z0 + 0.05, z1 - 0.05):
            m.kotak(x - 0.035, x + 0.035, 0, y - 0.028, z - 0.035, z + 0.035, KAYU, 0.004 if r else 0, "yY")
    for z, sg in ((z0 + 0.012, -1), (z1 - 0.012, 1)):        # papan muka, tiga bilah
        for q in range(3 if r else 1):
            m.warna = ubah(rng, KY2, 14)
            h = 0.19 if r else 0.66
            m.kotak(x0 + 0.02, x1 - 0.02, y - 0.05 - 0.235 * q - h, y - 0.05 - 0.235 * q, z - 0.011, z + 0.011, KAYU, 0.003 if r else 0)
    if r:
        for x in (x0 + 0.03, x1 - 0.03):
            m.kotak(x - 0.011, x + 0.011, 0.36, 0.50, z0 + 0.09, z1 - 0.09, KAYU, 0.003)


def peti(m, rng, x, z, w, d, y, h=0.13, miring=0.0, yaw=0.0):
    """Peti kayu terbuka; kembalikan kerangka isi (m.di sudah dipasang)."""
    m.di((x, y, z), yaw, miring)
    if m.rinci:
        for q in range(2):
            m.warna = ubah(rng, (176, 140, 96), 12)
            a, b = h * q * 0.52 + 0.008, h * q * 0.52 + h * 0.44
            m.kotak(-w / 2, w / 2, a, b, d / 2 - 0.009, d / 2, KAYU, 0.002)
            m.kotak(-w / 2, w / 2, a, b, -d / 2, -d / 2 + 0.009, KAYU, 0.002)
            m.kotak(-w / 2, -w / 2 + 0.011, a, b, -d / 2 + 0.009, d / 2 - 0.009, KAYU, 0.002)
            m.kotak(w / 2 - 0.011, w / 2, a, b, -d / 2 + 0.009, d / 2 - 0.009, KAYU, 0.002)
        m.kotak(-w / 2, w / 2, 0, 0.008, -d / 2, d / 2, KAYU, 0, "")
        for sx in (-1, 1):
            for sz in (-1, 1):
                cx, cz = sx * (w / 2 - 0.022), sz * (d / 2 - 0.022)
                m.kotak(cx - 0.012, cx + 0.012, 0.008, h + 0.012, cz - 0.012, cz + 0.012, KAYU, 0)
    else:
        m.warna = (168, 132, 90)
        m.kotak(-w / 2, w / 2, 0, h * 0.8, -d / 2, d / 2, KAYU, 0, "y")


def kartu(m, rng, x, y, z):
    """Kartu harga di penjepit."""
    if not m.rinci:
        return
    R0, o0 = m.R, m.o
    m.di((x, y, z), rng.normal(0, 0.1), -0.25)
    m.warna = (238, 234, 222)
    m.kotak(-0.05, 0.05, 0.05, 0.12, -0.001, 0.001, CAT, 0)
    m.warna = (40, 44, 60)
    for q, (a, b) in enumerate(((-0.038, 0.020), (-0.038, 0.036))):
        m.kotak(a, b, 0.093 - q * 0.026, 0.103 - q * 0.026, 0.001, 0.0018, CAT, 0)
    m.warna = BESI
    m.kotak(-0.002, 0.002, -0.02, 0.05, -0.001, 0.001, BAJA, 0)
    m.R, m.o = R0, o0


def isi(m, rng, w, d, y, r0, warna, lapis=2, bentuk=(1, 0.92, 1), lekuk=0.0, tangkai=None):
    """Penuhi peti dengan buah bulat bersusun; kerangka = peti."""
    if not m.rinci:
        nx, nz = 5, 3
        m.warna = warna
        G = np.array([[(-w / 2 + 0.01 + (w - 0.02) * i / nx, y + r0 * (0.9 + 0.5 * (0 < i < nx and 0 < j < nz)) + 0.012 * ((i + j) % 2), d / 2 - 0.01 - (d - 0.02) * j / nz) for i in range(nx + 1)] for j in range(nz + 1)])
        m.grid(G, BUAH)
        return
    R0, o0 = m.R, m.o
    for l in range(lapis):
        a, b = w / 2 - 0.014 - r0 * (1 + 0.55 * l), d / 2 - 0.014 - r0 * (1 + 0.55 * l)
        nx, nz = max(1, int(round(2 * a / (r0 * 2.02))) + 1), max(1, int(round(2 * b / (r0 * 2.02))) + 1)
        for i in range(nx):
            for j in range(nz):
                p = np.array([-a + 2 * a * i / max(nx - 1, 1) if nx > 1 else 0, y + r0 * (0.9 + 1.45 * l), -b + 2 * b * j / max(nz - 1, 1) if nz > 1 else 0]) + rng.normal(0, r0 * 0.09, 3)
                q = R0 @ p + o0
                m.bola(q, r0 * np.array(bentuk) * rng.uniform(0.90, 1.07), ubah(rng, warna), BUAH, 9 if l == lapis - 1 else 7, 5 if l == lapis - 1 else 4, rng.uniform(0, 6), rng.normal(0, 0.35), rng.normal(0, 0.35), lekuk)
                if tangkai and l == lapis - 1:
                    m.warna = tangkai
                    m.pipa([q + [0, r0 * 0.75, 0], q + [r0 * 0.12, r0 * 1.18, 0.0]], 0.0025, BUAH, 4, False)
    m.R, m.o = R0, o0


def sayur(r):
    m, g = Lp("lapak_sayur", r), np.random.default_rng(1)
    rangka(m, g, True)
    meja(m, g)
    K = [(-0.95, (196, 34, 22), 0.034, 2, (1, 0.86, 1), 0.05, (52, 92, 30)), (-0.48, (62, 118, 38), 0.036, 2, (1, 1.15, 1), 0.10, (60, 96, 36)), (0.0, (206, 150, 26), 0.036, 2, (1, 1.15, 1), 0.10, (60, 96, 36)), (0.48, (58, 24, 62), 0.034, 2, (0.9, 0.9, 1.9), 0.0, None), (0.95, (150, 118, 72), 0.036, 3, (1, 0.8, 1.25), 0.0, None)]
    for x, w, q, l, b, lk, t in K:
        peti(m, g, x, 0.36, 0.44, 0.34, 0.92, 0.12, 0.18)
        isi(m, g, 0.44, 0.34, 0.0, q, w, l, b, lk, t)
        m.di()
        kartu(m, g, x, 1.03, 0.55)
    for i in range(7 if r else 3):                             # kubis dan sawi
        x = -1.0 + i * (0.24 if r else 0.6)
        m.bola((x, 1.0, -0.05), (0.095, 0.085, 0.095), ubah(g, (138, 172, 92)), BUAH, 12, 7, g.uniform(0, 6))
        for q in range(7 if r else 0):
            a = TP * q / 7 + g.uniform(0, 0.4)
            c = np.array([x + 0.075 * math.sin(a), 0.965, -0.05 + 0.075 * math.cos(a)])
            m.di(c, a, -0.75 + g.normal(0, 0.12))
            m.warna = ubah(g, (92, 138, 58))
            P = np.array([[((u - 1.5) * 0.045 * math.sin(math.pi * (0.18 + 0.72 * v / 4)), v * 0.036, 0.030 * math.sin(math.pi * v / 4) - 0.012 * abs(u - 1.5)) for u in range(4)] for v in range(5)])
            m.grid(P, BUAH)
            m.grid(P - [0, 0, 0.002], BUAH, balik=True)
            m.di()
    for i in range(26 if r else 6):                             # wortel berdaun, berjajar
        x = -1.08 + i * (0.045 if r else 0.2)
        o = np.array([x, 0.925 + 0.02 * (i % 2), -0.36])
        m.warna = ubah(g, (222, 104, 24))
        m.pipa([o + [0, 0, 0.11], o + [g.normal(0, 0.006), 0.003, 0.02], o + [g.normal(0, 0.01), 0, -0.10]], [0.017, 0.013, 0.003], BUAH, 7 if r else 4)
        for q in range(3 if r else 0):
            m.warna = ubah(g, (70, 120, 42))
            m.pipa([o + [0, 0.004, 0.11], o + [g.normal(0, 0.02), 0.03, 0.18], o + [g.normal(0, 0.04), 0.02 + g.uniform(0, 0.03), 0.27]], [0.0025, 0.004, 0.0015], BUAH, 4, False)
    for i in range(3 if r else 1):                              # jagung di keranjang
        peti(m, g, 0.45 + i * 0.32, -0.25, 0.30, 0.42, 0.90, 0.13)
        o, R = m.o.copy(), m.R.copy()
        m.di()
        for q in range(9 if r else 2):
            p = o + [(-0.10 + 0.05 * (q % 5)), 0.05 + 0.045 * (q // 5), g.normal(0, 0.02)]
            m.bola(p, (0.024, 0.024, 0.105), ubah(g, (226, 184, 62)), BUAH, 9, 7)
            m.bola(p + [0.004, -0.006, -0.035], (0.027, 0.025, 0.085), ubah(g, (138, 160, 76)), BUAH, 8, 5)
    _timbangan(m, 1.0, 0.06)
    return m


def _timbangan(m, x, z):
    if not m.rinci:
        return
    m.di((x, 0.90, z))
    m.warna = (178, 34, 28)
    m.kotak(-0.12, 0.12, 0.0, 0.10, -0.10, 0.10, CAT, 0.015)
    m.warna = (232, 230, 220)
    m.kotak(-0.07, 0.07, 0.02, 0.08, 0.10, 0.103, CAT, 0)
    m.warna = (200, 202, 204)
    m.putar_([(0.02, 0.10), (0.02, 0.13), (0.10, 0.14), (0.15, 0.17), (0.155, 0.17), (0.105, 0.135), (0.0, 0.128)], KROM, 20)
    m.di()


def _putar(m, prof, k, n=16):
    """Benda putar di kerangka setempat."""
    n = n if m.rinci else 8
    P = np.array([[(r * math.sin(TP * i / n), y, r * math.cos(TP * i / n)) for i in range(n + 1)] for r, y in prof])
    m.grid(P, k)


Lp.putar_ = _putar


def buah(r):
    m, g = Lp("lapak_buah", r), np.random.default_rng(2)
    rangka(m, g, False)
    meja(m, g)
    K = [(-0.95, (178, 26, 24), 0.038, (1, 0.9, 1), 0.03, (70, 52, 30)), (-0.48, (126, 168, 48), 0.038, (1, 0.9, 1), 0.03, (70, 52, 30)), (0.0, (232, 124, 20), 0.039, (1, 0.95, 1), 0.0, None), (0.48, (234, 196, 44), 0.032, (1, 0.9, 1.3), 0.0, None), (0.95, (120, 36, 66), 0.030, (1, 0.95, 1), 0.02, (70, 52, 30))]
    for x, w, q, b, lk, t in K:
        for z, y, mir in ((0.38, 0.92, 0.20), (0.0, 1.00, 0.20)):
            peti(m, g, x, z, 0.44, 0.34, y, 0.12, mir)
            isi(m, g, 0.44, 0.34, 0.0, q, ubah(g, w, 6), 2, b, lk, t)
            m.di()
        kartu(m, g, x, 1.03, 0.57)
    if r:
        m.warna = KY2
        for x in (-1.1, 0.0, 1.1):
            m.kotak(x - 0.02, x + 0.02, 0.90, 0.97, -0.17, 0.17, KAYU, 0.003)
    for i in range(5 if r else 2):                              # semangka dan pisang di belakang
        m.bola((-0.95 + i * 0.27, 1.02, -0.38), (0.115, 0.115, 0.14), ubah(g, (52, 92, 40)), BUAH, 14, 9, g.uniform(0, 6))
    for b in range(4 if r else 2):
        for q in range(6 if r else 2):
            a = -0.5 + 0.2 * q
            o = np.array([0.52 + b * 0.19, 0.93, -0.38])
            m.warna = ubah(g, (230, 190, 46), 8)
            P = [o + [math.sin(a) * 0.02, 0.10, 0.10], o + [math.sin(a) * 0.05, 0.06 + 0.01 * (q % 2), 0.04], o + [math.sin(a) * 0.08, 0.015, -0.03], o + [math.sin(a) * 0.09, 0.02, -0.10]]
            m.pipa(P, [0.006, 0.017, 0.018, 0.006], BUAH, 6 if r else 4)
    _timbangan(m, 1.0, -0.30) if False else None
    return m


def roti(r):
    m, g = Lp("lapak_roti", r), np.random.default_rng(3)
    rangka(m, g, True)
    meja(m, g)
    m.warna = (236, 230, 216)                                    # taplak
    m.kotak(-1.22, 1.22, 0.90, 0.906, -0.56, 0.56, KAIN, 0)
    m.kotak(-1.22, 1.22, 0.66, 0.906, 0.56, 0.566, KAIN, 0)
    for i in range(3):                                           # keranjang rotan roti lonjong
        x = -0.92 + i * 0.44
        m.di((x, 0.906, 0.30))
        m.warna = (166, 122, 74)
        m.putar_([(0.14, 0.0), (0.18, 0.02), (0.20, 0.09), (0.205, 0.10), (0.19, 0.10), (0.17, 0.03), (0.0, 0.025)], KAYU, 20)
        m.di()
        for q in range(8 if r else 3):
            a = TP * q / 8
            rr = 0.10 if q < 6 else 0.03
            m.bola((x + rr * math.sin(a), 0.98 + (0.045 if q >= 6 else 0), 0.30 + rr * math.cos(a)), (0.045, 0.036, 0.075) if i != 1 else (0.048, 0.038, 0.048), ubah(g, (190, 122, 58)), BUAH, 10, 6, g.uniform(0, 6), 0, 0)
        kartu(m, g, x, 0.95, 0.53)
    for q in range(9 if r else 3):                               # baget berdiri di keranjang tinggi
        m.bola((0.36 + 0.055 * (q % 3) + g.normal(0, 0.006), 1.20 + g.uniform(-0.03, 0.03), -0.30 + 0.055 * (q // 3)), (0.027, 0.27, 0.027), ubah(g, (198, 134, 66)), BUAH, 9, 9, 0, g.normal(0, 0.05), g.normal(0, 0.05))
    m.di((0.415, 0.906, -0.245))
    m.warna = (150, 108, 64)
    m.putar_([(0.10, 0.0), (0.13, 0.26), (0.135, 0.27), (0.12, 0.27), (0.09, 0.03), (0.0, 0.03)], KAYU, 18)
    m.di()
    for i in range(5 if r else 2):                               # roti bundar besar
        m.bola((-1.0 + i * 0.27, 0.965, -0.28), (0.125, 0.075, 0.125), ubah(g, (164, 98, 46)), BUAH, 14, 7, g.uniform(0, 6))
    for i, (x, y, q) in enumerate(((0.62, 0.906, 0.13), (0.62, 0.996, 0.12), (0.90, 0.906, 0.14), (0.62, 1.08, 0.10))):   # roda keju
        m.di((x, y, 0.26))
        m.warna = [(226, 178, 74), (206, 88, 44), (232, 206, 130), (214, 170, 90)][i]
        m.putar_([(q * 0.96, 0.0), (q, 0.012), (q, 0.072), (q * 0.96, 0.084), (0.0, 0.085)], BUAH, 26)
        m.di()
    for i in range(10 if r else 0):                               # stoples madu dan selai
        x, z = 0.78 + 0.095 * (i % 4), -0.42 + 0.10 * (i // 4)
        m.di((x, 0.906, z))
        m.warna = [(206, 122, 20), (120, 20, 26), (214, 150, 40)][i % 3]
        m.putar_([(0.032, 0.0), (0.036, 0.005), (0.036, 0.075), (0.028, 0.085), (0.028, 0.09)], KACA, 12)
        m.warna = (212, 186, 120)
        m.putar_([(0.031, 0.088), (0.031, 0.104), (0.0, 0.106)], KROM, 12)
        m.di()
    return m


def bunga(r):
    m, g = Lp("lapak_bunga", r), np.random.default_rng(4)
    rangka(m, g, False)
    meja(m, g)
    W = [(208, 36, 48), (238, 196, 52), (240, 236, 226), (222, 112, 158), (134, 76, 168), (236, 126, 44), (196, 44, 92), (244, 214, 150)]
    pot = [(-1.0 + 0.40 * i, 0.90, 0.33 - 0.0 * i) for i in range(6)] + [(-0.8 + 0.42 * i, 0.90, -0.12) for i in range(5)] + [(-1.0 + 0.48 * i, 0.0, 0.78) for i in range(5)]
    for i, (x, y, z) in enumerate(pot):
        w = W[(i * 3) % 8]
        m.di((x, y, z))
        m.warna = (146, 152, 156) if i % 3 else (62, 88, 80)
        m.putar_([(0.075, 0.0), (0.10, 0.20), (0.107, 0.205), (0.107, 0.215), (0.095, 0.21), (0.09, 0.17), (0.0, 0.17)], KROM if i % 3 else CAT, 18)
        m.di()
        for q in range(16 if r else 5):
            a, rr = g.uniform(0, TP), 0.13 * math.sqrt(g.uniform(0.02, 1))
            t = np.array([x + rr * math.sin(a), y + 0.42 + g.uniform(-0.06, 0.05) - rr * 0.5, z + rr * math.cos(a)])
            if r:
                m.warna = ubah(g, (66, 112, 48))
                m.pipa([(x + rr * 0.3 * math.sin(a), y + 0.17, z + rr * 0.3 * math.cos(a)), t], 0.003, BUAH, 4, False)
                for s in (0.45, 0.65):
                    c = np.array([x, y + 0.17, z]) * (1 - s) + t * s
                    b = a + g.uniform(-1, 1)
                    d, e = np.array([math.sin(b), 0.35, math.cos(b)]) * 0.06, np.array([math.cos(b), 0, -math.sin(b)]) * 0.014
                    for P in ([c, c + d * 0.5 - e, c + d, c + d * 0.5 + e],):
                        m.segi(P, BUAH)
                        m.segi(P[::-1], BUAH)
                n = 7 if i % 2 else 11
                warna = ubah(g, w, 10)
                for lp, (jr, naik) in enumerate(((0.038, 0.35), (0.024, 0.9))):
                    for p in range(n):
                        b = TP * (p + 0.5 * lp) / n
                        d = np.array([math.sin(b), naik, math.cos(b)])
                        e = np.array([math.cos(b), 0, -math.sin(b)]) * jr * 0.36
                        P = [t, t + d * jr * 0.62 + e, t + d * jr, t + d * jr * 0.62 - e]
                        m.warna = warna
                        m.segi(P, BUAH, np.array([d[0] * -0.3, 1, d[2] * -0.3]) / 1.05)
                        m.segi(P[::-1], BUAH, np.array([d[0] * 0.6, -0.6, d[2] * 0.6]) / 1.05)
                m.bola(t + [0, 0.008, 0], 0.010, (226, 176, 60) if i % 2 else warna, BUAH, 6, 4)
            else:
                m.bola(t, (0.05, 0.03, 0.05), w, BUAH)
    return m


def barang(r):
    m, g = Lp("lapak_barang", r), np.random.default_rng(5)
    rangka(m, g, True)
    meja(m, g)
    T = [(176, 96, 58), (62, 104, 128), (222, 212, 190), (96, 122, 86), (70, 62, 58)]
    B = [[(0.05, 0), (0.085, 0.04), (0.10, 0.10), (0.085, 0.16), (0.05, 0.20), (0.045, 0.23), (0.06, 0.25), (0.05, 0.25), (0.035, 0.22), (0.0, 0.20)],
         [(0.04, 0), (0.05, 0.008), (0.09, 0.04), (0.115, 0.085), (0.11, 0.085), (0.08, 0.045), (0.0, 0.02)],
         [(0.045, 0), (0.05, 0.01), (0.05, 0.09), (0.046, 0.095), (0.043, 0.09), (0.042, 0.02), (0.0, 0.015)],
         [(0.06, 0), (0.12, 0.10), (0.13, 0.18), (0.09, 0.27), (0.07, 0.30), (0.085, 0.32), (0.07, 0.32), (0.05, 0.29), (0.0, 0.25)]]
    for i in range(15 if r else 7):                               # gerabah
        x, z = -1.02 + 0.30 * (i % 5), 0.36 - 0.34 * (i // 5)
        q = [0, 1, 2, 3, 1, 2, 0][i % 7]
        m.di((x + g.normal(0, 0.01), 0.90, z + g.normal(0, 0.01)), g.uniform(0, 6))
        m.warna = ubah(g, T[(i * 2) % 5], 8)
        m.putar_(B[q], BUAH, 22)
        if q == 2 and r:
            m.pipa([(0.048, 0.075, 0), (0.078, 0.07, 0), (0.082, 0.045, 0), (0.05, 0.025, 0)], 0.006, BUAH, 6)
        m.di()
    for i in range(4):                                            # tumpukan kain lipat
        x = 0.52 + 0.17 * i
        for q in range(6 if r else 2):
            m.warna = ubah(g, [(170, 52, 44), (44, 74, 110), (208, 170, 96), (72, 100, 72), (226, 218, 200), (120, 66, 92)][(q + i * 2) % 6], 10)
            h = 0.030 if r else 0.09
            for z in (0.30, -0.22):
                m.kotak(x - 0.075 + g.normal(0, 0.003), x + 0.075, 0.90 + q * h, 0.90 + (q + 1) * h - 0.002, z - 0.15, z + 0.15, KAIN, 0.009 if r else 0)
    if r:                                                          # selendang tergantung di palang belakang
        for i in range(5):
            x = -0.95 + i * 0.46
            m.warna = [(168, 58, 46), (206, 166, 82), (52, 92, 104), (150, 84, 110), (92, 112, 66)][i]
            G = np.array([[(x + 0.30 * u / 10, 2.27 - 0.62 * v / 5, -0.70 + 0.025 * math.sin(u * 1.5 + i) * (0.4 + v / 5)) for u in range(11)] for v in range(6)])
            m.grid(G, KAIN)
            m.grid(G - [0, 0, 0.003], KAIN, balik=True)
    return m


SEMUA = [sayur, buah, roti, bunga, barang]
if __name__ == "__main__":
    for f in SEMUA:
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]:
            simpan(sys.argv[1], "lapak_" + f.__name__, [f], 24)
