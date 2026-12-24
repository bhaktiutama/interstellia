"""Angkutan umum stasiun: trem, bus kota, kereta Ekspres Skyway, dan kapsul Lingkar Nol-G, luar dan dalam. Ukuran sama dengan versi web (docs/app/inventaris/copper3.md, copper7.md).

python -I angkutan.py <folder> trem|bus|kereta|kereta_tengah|kapsul|palang|kabin [...]     Angkutan_<nama>.glb: SM_badan (rinci), SM_jauh (ringan), SM_kaca, SM_pintu_a, SM_pintu_b, SM_roda.
Kerangka: x = sisi pintu (+), y = atas dari tanah atau rel, z = maju. COLOR = (akar warna linear, bahan x 16 / 255), UV = (AO, keterbukaan). Shader: angkutan.gdshader.
"""
import math
import os
import sys

_D = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [_D, os.path.join(_D, "..", "monumen")]
import bpy  # noqa
import numpy as np
from lapak import Lp
from modul import bl
from sinar import Sinar

CAT, CATI, HITAM, PLASTIK, KARET, LANTAI, PANEL, KURSI, TIANG, BAJA, LOGAM, LKABIN, LUJUNG, LREM, LAYAR, BAN = range(16)
PI = math.pi


class Kd(Lp):
    pass


def jaring(m, P, sel, g=None, balik=False):
    """Kulit dari petak titik P (baris, kolom, 3). sel(j, i, tengah) -> (bahan, warna), None = kosong, 'kaca' = masuk mesh kaca g."""
    P = np.asarray(P, float)
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    if balik:
        N = -N
    for j in range(P.shape[0] - 1):
        for i in range(P.shape[1] - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            if balik:
                q = q[::-1]
            p = np.array([P[a] for a in q])
            if np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[1])) < 1e-9:
                continue
            r = sel(j, i, p.mean(0))
            if r is None:
                continue
            t = g if r == "kaca" else m
            if r == "kaca":
                t.warna, k = (150, 165, 172), 0
            else:
                k, t.warna = r
            t.segi(p, k, np.array([N[a] for a in q]))


class Badan:
    """Badan kendaraan dari penampang (x, y) dan daftar bukaan di sisi (sisi, z0, z1, y0, y1, jenis)."""

    def __init__(s, nama, prof, r, warna):
        s.m, s.g, s.r = Kd("badan" if r else "jauh", r), Kd("kaca", r), r
        s.prof = np.asarray(prof, float)
        n = int(np.argmax(s.prof[:, 1] > 1e9)) or len(s.prof)
        s.sisi = s.prof[:n]
        s.warna = warna                                    # fungsi (y, z, atap) -> (bahan, warna)
        s.bukaan = []

    def X(s, y):
        i = int(np.argmax(s.sisi[:, 0] < s.sisi[:, 0].max() - 0.25))
        q = s.sisi[: i if i > 2 else len(s.sisi)]
        q = q[q[:, 0] > s.sisi[:, 0].max() - 0.25]
        return np.interp(y, q[:, 1], q[:, 0])

    def baris(s, y0=-9.0, y1=99.0):
        """Titik penampang ditambah tepi bukaan."""
        ys = sorted({q for b in s.bukaan for q in (b[3], b[4])})
        P = [tuple(p) for p in s.prof]
        for y in ys:
            if not any(abs(p[1] - y) < 1e-4 for p in P[:-3]):
                i = next(i for i, p in enumerate(P) if p[1] > y)
                P.insert(i, (float(s.X(y)), y))
        return np.array([p for p in P if y0 - 1e-6 <= p[1] <= y1 + 1e-6])

    def dinding(s, z0, z1, dalam=None, lap=0.055, lantai=0.36, atap=2.93, dz=1.2):
        z = {z0, z1}
        for b in s.bukaan:
            z |= {b[1], b[2]}
        z = sorted(q for q in z if z0 <= q <= z1)
        Z = [z[0]]
        for a in z[1:]:
            n = max(1, int(round((a - Z[-1]) / dz))) if s.r else 1
            Z += list(np.linspace(Z[-1], a, n + 1)[1:])
        Z = np.array(Z)

        def isi(sg, c):
            return any(b[0] in (0, sg) and b[1] < c[2] < b[2] and b[3] < c[1] < b[4] and abs(c[0]) > 0.9 for b in s.bukaan)
        for sg in (1, -1):
            A = s.baris()
            P = np.stack([np.stack([np.full(len(Z), sg * x), np.full(len(Z), y), Z], -1) for x, y in A])
            jaring(s.m, P, lambda j, i, c, sg=sg: None if isi(sg, c) else s.warna(c[1], c[2], abs(c[0])), s.g, balik=sg > 0)
            if dalam and s.r:
                A = s.baris(lantai, atap)
                A = A[A[:, 1] < atap - 0.02]
                P = np.stack([np.stack([np.full(len(Z), sg * (x - lap)), np.full(len(Z), y), Z], -1) for x, y in A])
                jaring(s.m, P, lambda j, i, c, sg=sg: None if isi(sg, c) else dalam(c[1], c[2]), s.g, balik=sg < 0)
        for b in s.bukaan:
            for sg in (1, -1):
                if b[0] in (0, sg):
                    s.bingkai(sg, *b[1:])

    def bingkai(s, sg, z0, z1, y0, y1, jenis):
        """Karet jendela bersudut bulat, tebal dinding, dan kacanya. jenis: jendela, pintu (tanpa kaca), roda (lengkung roda)."""
        m, n = s.m, 6 if s.r else 2
        ra, rb = {"jendela": (0.09, 0.09), "pintu": (0.02, 0.0), "roda": ((z1 - z0) * 0.42, 0.0), "panorama": (0.18, 0.18)}[jenis]
        t = {"jendela": 0.028, "pintu": 0.035, "roda": 0.03, "panorama": 0.03}[jenis] if s.r else 0.03
        K, L = [], []
        for cz, cy, a0, r, pj in ((z1, y1, 0, ra, (z1, y1)), (z0, y1, 1, ra, (z0, y1)), (z0, y0, 2, rb, (z0, y0)), (z1, y0, 3, rb, (z1, y0))):
            sz, sy = (1 if cz == z1 else -1), (1 if cy == y1 else -1)
            for i in range(n + 1):
                a = PI / 2 * (a0 + i / n)
                K.append((cz - sz * (r + t) + r * math.cos(a), cy - sy * (r + t) + r * math.sin(a)))
                L.append(pj)
        K, L = np.array(K), np.array(L)
        titik = lambda q, o: np.array([sg * (s.X(q[1]) + o), q[1], q[0]])
        m.warna = (22, 23, 25)
        nx = np.array([sg, 0, 0.0])
        for i in range(len(K)):
            j = (i + 1) % len(K)
            for o, f in ((0.006, 1), (-0.06, -1)):
                Q = [titik(K[i], o), titik(L[i], o), titik(L[j], o), titik(K[j], o)]
                if np.linalg.norm(L[i] - L[j]) < 1e-6:
                    Q = [Q[0], Q[1], Q[3]]
                if (sg > 0) == (f > 0):
                    Q = Q[::-1]
                e = np.cross(Q[1] - Q[0], Q[2] - Q[0])
                if np.linalg.norm(e) > 1e-9:
                    if e @ nx * f < 0:
                        Q = Q[::-1]
                    m.segi(Q, KARET, nx * f)
            d = K[j] - K[i]
            nn = np.array([0, d[0], -d[1]]) * -1.0
            c = np.array([0, (y0 + y1) / 2, (z0 + z1) / 2]) - np.array([0, K[i][1], K[i][0]])
            nn = nn if nn @ c > 0 else -nn
            nn /= max(np.linalg.norm(nn), 1e-9)
            Q = [titik(K[i], 0.006), titik(K[j], 0.006), titik(K[j], -0.06), titik(K[i], -0.06)]
            if np.cross(Q[1] - Q[0], Q[2] - Q[0]) @ nn < 0:
                Q = Q[::-1]
            m.segi(Q, KARET, nn)
        if jenis in ("jendela", "panorama"):
            s.kaca_isi(sg, K, titik, y0, y1, jenis)

    def kaca_isi(s, sg, K, titik, y0, y1, jenis):
        z0, z1 = K[:, 0].min(), K[:, 0].max()
        ys = np.linspace(K[:, 1].min(), K[:, 1].max(), 5 if s.r else 2)
        P = np.stack([np.stack([titik((z, y), -0.022) for z in (z0, z1)]) for y in ys])
        jaring(s.m, P, lambda j, i, c: "kaca", s.g, balik=sg > 0)

    def moncong(s, zn, L, sg, jendela, dalam=None, pangkat=3.2, n=36, lap=0.05, pilar=None):
        """Ujung membulat dari penampang di zn; L(y) = panjang moncong; jendela = (y0, y1, a0) kaca depan (a0 = sudut tepi, bagian dari pi)."""
        n = n if s.r else 12
        A = s.baris() if s.r else s.baris()[::1]
        xm = s.prof[:, 0].max()
        a = np.linspace(0, PI, n + 1)
        if jendela:
            a0 = jendela[2] * PI
            a = np.concatenate([np.linspace(0, a0, 6 if s.r else 3)[:-1], np.linspace(a0, PI - a0, n - 9 if s.r else 7), np.linspace(PI - a0, PI, 6 if s.r else 3)[1:]])
            for y in jendela[:2]:
                if not any(abs(p[1] - y) < 1e-4 for p in A):
                    i = next(i for i, p in enumerate(A) if p[1] > y)
                    A = np.insert(A, i, (float(s.X(y)), y), 0)
        c, d = np.cos(a), np.sin(a)
        ux, uz = np.sign(c) * np.abs(c) ** (2 / pangkat), np.abs(d) ** (2 / pangkat)

        def titik(o):
            P = []
            for x, y in A:
                k = min(1.0, x / (xm - 0.12))
                P.append(np.stack([(max(x - o, 0)) * ux, np.full(len(a), y - o * (1 - k)), sg * (zn + (L(y) * k - o * k) * uz)], -1))
            return np.array(P)
        dl = lambda j: jendela and jendela[0] < (A[j, 1] + A[j + 1, 1]) / 2 < jendela[1] and A[j, 0] > 0.8

        def sel(j, i, q):
            if dl(j) and jendela[2] * PI < (a[i] + a[i + 1]) / 2 < PI - jendela[2] * PI:
                return "kaca"
            if pilar and dl(j):
                return pilar
            return s.warna(q[1], q[2], abs(q[0]) if q[1] > 2.4 else 9.0)
        jaring(s.m, titik(0.0), sel, s.g, balik=sg > 0)
        if dalam and s.r:
            jaring(s.m, titik(lap), lambda j, i, q: None if q[1] < 0.4 or q[1] > 2.9 or sel(j, i, q) == "kaca" else dalam(q[1], q[2]), s.g, balik=sg < 0)
        return lambda u, y, o=0.0: np.array([u * s.X(y), y, sg * (zn + L(y) * (1 - abs(u) ** pangkat) ** (1 / pangkat) + o)])


# ---------- bagian kecil ----------
def kursi(m, x, y, z, hadap, w, warna, rinci=True, kaki=True, tinggi=0.66):
    """Kursi angkutan: cangkang plastik melengkung berlapis kain."""
    J = np.array([(0.235, 0.405), (0.225, 0.435), (0.15, 0.450), (0.0, 0.432), (-0.13, 0.425), (-0.185, 0.455), (-0.215, 0.55), (-0.235, 0.72), (-0.255, 0.90), (-0.268, 0.40 + tinggi), (-0.285, 0.415 + tinggi)])
    if not rinci:
        J = J[[0, 3, 5, 9]]
    u = np.linspace(-1, 1, 8 if rinci else 2)
    T = np.gradient(J, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    NN = np.stack([T[:, 1], -T[:, 0]], 1) * -1
    NN = np.where((NN @ np.array([0.5, 0.8]))[:, None] < 0, -NN, NN)
    for lap, (k, c) in enumerate(((KURSI, warna), (PLASTIK, (58, 60, 64)))):
        P = []
        for (jz, jy), (nz, ny) in zip(J, NN):
            o = 0.028 * np.abs(u) ** 3 - lap * 0.035
            P.append(np.stack([x + u * w / 2 * (1 if lap == 0 else 1.03), y + jy + ny * o, z + hadap * (jz + nz * o)], -1))
        P = np.array(P)
        jaring(m, P, lambda j, i, q: (k, c), balik=(hadap > 0) != (lap == 0))
    if rinci:
        m.warna = (74, 77, 82)
        for i in (0, 1):                                           # tepi cangkang
            e = -1 if i == 0 else 1
            m.pipa([(x + e * w / 2, y + jy, z + hadap * jz) for jz, jy in J], 0.014, PLASTIK, 5, False)
        if kaki:
            m.warna = (150, 153, 156)
            m.kotak(x - 0.03, x + 0.03, y, y + 0.41, z - 0.05, z + 0.05, LOGAM, 0.008, "y")
            m.kotak(x - w * 0.42, x + w * 0.42, y + 0.375, y + 0.405, z - 0.12, z + 0.12, LOGAM, 0.006, "")
        m.warna = (222, 178, 40)
        m.pipa([(x - w * 0.36, y + 0.36 + tinggi, z - hadap * 0.285), (x - w * 0.34, y + 0.445 + tinggi, z - hadap * 0.30), (x + w * 0.34, y + 0.445 + tinggi, z - hadap * 0.30), (x + w * 0.36, y + 0.36 + tinggi, z - hadap * 0.285)], 0.013, TIANG, 6)


def tiang(m, x, z, y0, y1, r=0.0175):
    m.warna = (226, 180, 40)
    m.pipa([(x, y0, z), (x, y1, z)], r, TIANG, 9, False)
    m.warna = (70, 72, 76)
    for y, sg in ((y0, 1), (y1, -1)):
        m.bubut([(0.045, 0), (0.045, 0.012), (0.022, 0.03)] if sg > 0 else [(0.022, -0.03), (0.045, -0.012), (0.045, 0)], LOGAM, 12, (x, y, z))


def gantungan(m, x, y, z):
    m.warna = (40, 42, 46)
    m.pipa([(x, y, z), (x, y - 0.15, z)], 0.009, KARET, 5, False)
    a = np.linspace(0, 2 * PI, 13)
    m.warna = (226, 180, 40)
    m.pipa(np.stack([np.full(13, x), y - 0.225 + 0.075 * np.cos(a), z + 0.068 * np.sin(a)], -1), 0.010, TIANG, 6, False)


def bogie(m, z, lebar=0.72, r=0.33, wb=0.8, roda=True):
    m.warna = (46, 48, 52)
    for sx in (-1, 1):
        m.kotak(sx * 0.95 - 0.06, sx * 0.95 + 0.06, 0.26, 0.44, z - 1.2, z + 1.2, LOGAM, 0.02, "")
        for dz in (-wb, wb):
            m.kotak(sx * 0.95 - 0.10, sx * 0.95 + 0.10, 0.22, 0.42, z + dz - 0.14, z + dz + 0.14, LOGAM, 0.03, "")
            m.warna = (96, 88, 40)
            m.pipa([(sx * 0.95, 0.42 + 0.015 * i, z + dz + 0.05 * math.cos(i * PI / 3)) for i in range(2)], 0.05, LOGAM, 8)
            m.warna = (46, 48, 52)
    m.kotak(-0.95, 0.95, 0.30, 0.42, z - 0.22, z + 0.22, LOGAM, 0.02, "")
    if roda:
        for sx in (-1, 1):
            for dz in (-wb, wb):
                roda_rel(m, (sx * lebar, r, z + dz), sx, r)


def roda_rel(m, c, sx, r):
    m.warna = (128, 122, 114)
    p = [(0.0, 0.075), (0.09, 0.075), (0.10, 0.045), (r - 0.07, 0.03), (r - 0.05, 0.065), (r - 0.004, 0.065), (r, 0.055), (r + 0.002, -0.045), (r + 0.028, -0.055), (r + 0.026, -0.08), (r - 0.05, -0.085), (0.0, -0.06)]
    P = [(a, b * sx) for a, b in p]
    m.bubut(P[::-1] if sx > 0 else P, BAJA, 32, c, "x")


def kisi(m, x0, x1, y, z0, z1, n, tinggi=0.02):
    for i in range(n):
        z = z0 + (z1 - z0) * (i + 0.5) / n
        w = (z1 - z0) / n * 0.32
        m.segi([(x0, y, z + w), (x1, y, z + w), (x1, y + tinggi, z - w), (x0, y + tinggi, z - w)], LOGAM)


def unit_atap(m, x0, x1, y, z0, z1, h, kipas=2):
    m.warna = (178, 181, 184)
    m.kotak(x0, x1, y, y + h, z0, z1, LOGAM, 0.045, "y")
    if not m.rinci:
        return
    m.warna = (60, 62, 66)
    for i in range(kipas):
        z = z0 + (z1 - z0) * (i + 0.5) / kipas
        r = min(0.30, (z1 - z0) / kipas * 0.38)
        m.bubut([(r + 0.03, 0.0), (r + 0.03, 0.03), (r, 0.03), (r, 0.004), (0, 0.004)], LOGAM, 24, ((x0 + x1) / 2, y + h, z))
        for q in np.linspace(0.25, 1, 4):
            a = np.linspace(0, 2 * PI, 21)
            m.pipa(np.stack([(x0 + x1) / 2 + r * q * np.cos(a), np.full(21, y + h + 0.03), z + r * q * np.sin(a)], -1), 0.004, LOGAM, 4, False)
    m.warna = (120, 122, 126)
    for sx in (x0 - 0.001, x1 + 0.001):
        sg = -1 if sx < (x0 + x1) / 2 else 1
        for i in range(8):
            yy = y + h * (0.22 + 0.075 * i)
            m.kotak(min(sx, sx + sg * 0.012), max(sx, sx + sg * 0.012), yy, yy + 0.012, z0 + 0.15, z1 - 0.15, LOGAM, 0, "")


def lampu(m, f, u, y, sg, w=0.30, h=0.11, k=LUJUNG):
    """Lampu yang mengikuti lengkung moncong f(u, y)."""
    P = lambda a, b, o: f(u + a * w / 2 / 1.3, y + b * h / 2, o)
    m.warna = (16, 17, 19)
    n = 8
    for lap, (o, sk, kk, c) in enumerate(((0.012, 1.25, HITAM, (16, 17, 19)), (0.020, 0.92, k, (255, 250, 240)))):
        a = np.linspace(0, 2 * PI, 4 * n + 1)
        e = 3.5
        q = [(np.sign(math.cos(t)) * abs(math.cos(t)) ** (2 / e) * sk, np.sign(math.sin(t)) * abs(math.sin(t)) ** (2 / e) * (sk if lap else 1.35)) for t in a[:-1]]
        T = [P(x, yy, o) for x, yy in q]
        n0 = np.array([0, 0, sg], float)
        c0 = np.mean(T, 0)
        m.warna = c
        for i in range(len(T)):
            Q = [c0, T[i], T[(i + 1) % len(T)]]
            if np.cross(Q[1] - Q[0], Q[2] - Q[0]) @ n0 < 0:
                Q = Q[::-1]
            m.segi(Q, kk, np.cross(np.subtract(P(0.4, 0, 0), P(-0.4, 0, 0)), [0, 1, 0]) / -0.0001 if False else n0 + 0 * n0)


def wiper(m, f, u, y, sg, arah):
    m.warna = (18, 19, 20)
    p, q = f(u, y, 0.03), f(u + arah * 0.42, y + 0.10, 0.03)
    m.pipa([p, (p + q) / 2 + [0, 0, sg * 0.03], q], 0.010, PLASTIK, 6)
    r0, r1 = f(u + arah * 0.10, y + 0.07, 0.022), f(u + arah * 0.62, y + 0.16, 0.022)
    m.pipa([r0, (r0 + r1) / 2 + [0, 0, sg * 0.006], r1], 0.007, KARET, 5)


def daun_pintu(nama, B, lebar, y0, y1, warna, sg, bawah=1.02):
    """Daun pintu geser; pusatnya di tepi engsel z = 0, membentang ke +z sejauh lebar. Hasil: (mesh, kaca)."""
    m, g = Kd(nama, True), Kd(nama + "_kaca", True)
    X = B.X
    ys = np.unique(np.concatenate([np.linspace(y0, y1, 9), [y0 + 0.22, y1 - 0.12]]))
    x0 = X(1.0)
    zs = np.array([0.012, 0.075, lebar - 0.075, lebar - 0.012])
    for o, bl_ in ((0.0, True), (-0.035, False)):
        P = np.stack([np.stack([np.full(4, X(y) - x0 + o), np.full(4, y), zs], -1) for y in ys])
        jaring(m, P, lambda j, i, c: None if i == 1 and y0 + 0.22 < c[1] < y1 - 0.12 else (CAT if o == 0 else PANEL, warna if o == 0 else (196, 198, 200)), g, balik=bl_)
        P = np.stack([np.stack([np.full(2, X(y) - x0 - 0.012), np.full(2, y), zs[1:3]], -1) for y in ys if y0 + 0.21 < y < y1 - 0.11])
        if o == 0:
            jaring(m, P, lambda j, i, c: "kaca", g, balik=True)
    m.warna = (20, 21, 23)
    for a, b in ((0.0, 0.02), (lebar - 0.02, lebar)):
        m.kotak(-0.036, 0.004, y0, y1, a, b, KARET, 0.004, "")
    for y in (y0, y1 - 0.03):
        m.kotak(-0.034, 0.002, y, y + 0.03, 0.02, lebar - 0.02, KARET, 0.004, "")
    for z in (0.075, lebar - 0.085):
        m.kotak(-0.030, 0.003, y0 + 0.21, y1 - 0.11, z, z + 0.01, KARET, 0.0, "")
    m.warna = (226, 180, 40)
    z = 0.12 if sg > 0 else lebar - 0.12
    m.pipa([(-0.05, 0.85, z), (-0.08, 0.90, z), (-0.08, 1.45, z), (-0.05, 1.50, z)], 0.011, TIANG, 7)
    return m, g


# ---------- trem ----------
KREM, EMAS, ABU, GELAP = (233, 231, 226), (216, 162, 74), (185, 188, 192), (38, 40, 44)


def trem(r):
    prof = [(1.17, 0.155), (1.26, 0.165), (1.30, 0.21), (1.318, 0.32), (1.325, 0.50), (1.325, 0.91), (1.325, 1.03), (1.322, 1.7), (1.312, 2.40), (1.30, 2.58), (1.272, 2.70), (1.21, 2.82), (1.10, 2.92), (0.95, 2.985), (0.6, 3.02), (0.0, 3.03)]

    def w(y, z, x):
        if x < 1.05:
            return LOGAM, ABU
        if y < 0.32:
            return PLASTIK, GELAP
        if 0.91 < y < 1.03:
            return CAT, EMAS
        return CAT, KREM
    B = Badan("trem", prof, r, w)
    m = B.m
    P = (-3.8, 3.8)
    lb = 0.65
    for sg in (1, -1):
        for d in P:
            B.bukaan.append((sg, d - lb, d + lb, 0.335, 2.45, "pintu"))
    for a, b, n in ((-8.05, -4.62, 2), (-2.98, 2.98, 3), (4.62, 8.05, 2)):
        for i in range(n):
            q = (b - a) / n
            B.bukaan.append((0, a + q * i + 0.05, a + q * (i + 1) - 0.05, 1.10, 2.45, "jendela"))
    for bz in (-5.8, 5.8):
        B.bukaan.append((0, bz - 1.35, bz + 1.35, 0.155, 0.50, "roda"))
    dl = lambda y, z: (PANEL, (217, 218, 219) if y > 0.55 else (120, 124, 130))
    B.dinding(-8.15, 8.15, dl)
    L = lambda y: float(np.interp(y, [0.15, 0.45, 1.05, 1.8, 2.45, 2.75, 3.03], [1.02, 1.22, 1.25, 1.10, 0.86, 0.74, 0.60]))
    hitam = (HITAM, (14, 15, 17))
    for sg in (1, -1):
        f = B.moncong(8.15, L, sg, (1.14, 2.42, 0.16), lambda y, z: (PLASTIK, (52, 54, 58)), pilar=hitam)
        for u in (-0.72, 0.72):
            lampu(m, f, u, 0.78, sg, 0.34, 0.085)
        if r:
            for e in (-1, 1):
                wiper(m, f, 0.06 * e, 1.18, sg, e)
            # papan tujuan di balik kaca atas, meja pengemudi, dan kursinya
            m.warna = (12, 12, 13)
            m.kotak(-0.95, 0.95, 2.16, 2.42, min(sg * 8.60, sg * 8.72), max(sg * 8.60, sg * 8.72), LAYAR, 0.01, "")
            m.warna = (44, 46, 50)
            Q = [(-1.05, 0.40), (-1.05, 1.02), (-0.75, 1.12), (0.75, 1.12), (1.05, 1.02), (1.05, 0.40)]
            m.kotak(-1.08, 1.08, 0.36, 1.04, min(sg * 8.55, sg * 9.05), max(sg * 8.55, sg * 9.05), PLASTIK, 0.06, "")
            m.di((0, 1.05, sg * 8.62), 0 if sg > 0 else PI, -0.35)
            m.warna = (30, 32, 35)
            m.kotak(-0.70, 0.70, -0.02, 0.06, -0.20, 0.22, PLASTIK, 0.03, "")
            for x in (-0.42, 0.0, 0.42):
                m.warna = (20, 60, 84)
                m.kotak(x - 0.16, x + 0.16, 0.055, 0.07, -0.02, 0.18, LAYAR, 0.004, "")
            for x in np.linspace(-0.55, 0.55, 9):
                m.warna = (190, 40, 30) if abs(x) < 0.05 else (206, 206, 200)
                m.bubut([(0.016, 0.0), (0.016, 0.022), (0.0, 0.026)], PLASTIK, 8, (x, 0.06, -0.12))
            m.di()
            kursi(m, 0.0, 0.36, sg * 8.02, sg, 0.50, (52, 54, 60), tinggi=0.78)
            m.warna = (217, 218, 219)                               # sekat kabin pengemudi
            for x0, x1 in ((-1.24, -0.42), (0.42, 1.24)):
                m.kotak(x0, x1, 0.36, 1.05, sg * 7.68 - 0.02, sg * 7.68 + 0.02, PANEL, 0.008, "")
                P1 = [[(x0, 1.05, sg * 7.68), (x1, 1.05, sg * 7.68)], [(x0, 2.2, sg * 7.68), (x1, 2.2, sg * 7.68)]]
                jaring(m, P1, lambda j, i, c: "kaca", B.g)
            for x in (-0.42, 0.42):
                tiang(m, x, sg * 7.68, 0.36, 2.90)
    # lantai, plafon, atap
    m.warna = (62, 66, 72)
    m.kotak(-1.27, 1.27, 0.325, 0.36, -8.4, 8.4, LANTAI, 0, "")
    m.warna = (30, 32, 35)
    for a, b in ((-4.3, 4.3), (-8.9, -7.1), (7.1, 8.9)):
        m.kotak(-1.16, 1.16, 0.16, 0.325, a, b, PLASTIK, 0.02, "")
    if r:
        for bz in (-5.8, 5.8):
            bogie(m, bz, roda=False)
        m.warna = (232, 232, 230)
        for x0, x1 in ((-1.12, -0.66), (-0.44, 0.44), (0.66, 1.12)):
            m.kotak(x0, x1, 2.84, 2.87, -7.6, 7.6, PANEL, 0.006, "")
        m.warna = (150, 153, 156)
        m.kotak(-1.2, 1.2, 2.875, 2.885, -7.66, 7.66, PANEL, 0, "")
        for sx in (-0.55, 0.55):
            m.warna = (255, 244, 224)
            m.kotak(sx - 0.09, sx + 0.09, 2.846, 2.862, -7.55, 7.55, LKABIN, 0.006, "")
        m.warna = (90, 93, 98)
        for z in np.arange(-6.6, 6.7, 1.65):
            kisi(m, -0.30, 0.30, 2.832, z - 0.22, z + 0.22, 9, 0.006)
        ada = lambda z: any(abs(z - d) < 1.25 for d in P)
        n = 0
        for i in range(19):
            z = -7.9 + 0.9 * i
            if z > 8.0 or ada(z) or abs(z) > 7.45:
                continue
            h = 1 if z < 0 else -1
            for sx in (-1, 1):
                kursi(m, sx * 1.02, 0.36, z, h, 0.43, (38, 70, 110))
                kursi(m, sx * 0.575, 0.36, z, h, 0.43, (38, 70, 110))
        for d in P:
            for dz in (-0.9, 0.9):
                for x in (0.0, 0.62 * (1 if dz > 0 else -1)):
                    tiang(m, x, d + dz, 0.36, 2.84)
            for sx in (-1, 1):                                      # sekat angin di samping pintu
                for dz in (-0.80, 0.80):
                    jaring(m, [[(sx * 0.80, 0.55, d + dz), (sx * 1.24, 0.55, d + dz)], [(sx * 0.80, 1.75, d + dz), (sx * 1.24, 1.75, d + dz)]], lambda j, i, c: "kaca", B.g)
                    m.warna = (226, 180, 40)
                    m.pipa([(sx * 0.80, 0.36, d + dz), (sx * 0.80, 1.78, d + dz), (sx * 1.25, 1.78, d + dz)], 0.015, TIANG, 7)
            m.warna = (222, 178, 40)
            for sx in (-1, 1):
                m.kotak(min(sx * 1.20, sx * 1.30), max(sx * 1.20, sx * 1.30), 0.355, 0.366, d - 0.64, d + 0.64, LOGAM, 0.002, "")
        for sx in (-0.45, 0.45):
            m.warna = (226, 180, 40)
            m.pipa([(sx, 2.52, -7.5), (sx, 2.52, 7.5)], 0.016, TIANG, 8)
            for z in np.arange(-7.2, 7.3, 1.2):
                m.pipa([(sx, 2.52, z), (sx, 2.845, z)], 0.010, TIANG, 6, False)
            for z in np.arange(-6.9, 7.0, 0.6):
                if abs(z % 1.2 - 0.6) > 0.05:
                    gantungan(m, sx, 2.505, z)
        for z in (-1.9, 1.9):                                       # layar rute di plafon
            m.warna = (24, 26, 29)
            m.kotak(-0.42, 0.42, 2.50, 2.78, z - 0.035, z + 0.035, PLASTIK, 0.012, "")
            m.warna = (16, 46, 66)
            for e in (-1, 1):
                m.kotak(-0.39, 0.39, 2.525, 2.755, min(z + e * 0.036, z + e * 0.040), max(z + e * 0.036, z + e * 0.040), LAYAR, 0, "")
            m.warna = (120, 122, 126)
            m.pipa([(0, 2.78, z), (0, 2.85, z)], 0.02, LOGAM, 8, False)
        m.warna = (60, 62, 66)                                      # sambungan panel atap dan talang
        for z in np.arange(-7.5, 7.6, 1.5):
            m.kotak(-1.0, 1.0, 3.016, 3.024, z - 0.012, z + 0.012, KARET, 0, "")
    unit_atap(m, -0.80, 0.80, 3.0, -4.1, -0.9, 0.34, 3)
    unit_atap(m, -0.80, 0.80, 3.0, 2.4, 4.6, 0.34, 2)
    unit_atap(m, -0.50, 0.50, 3.0, -7.6, -6.0, 0.20, 0)
    if r:
        m.warna = (28, 30, 33)
        m.segi([(-0.02, 3.02, 6.95), (-0.02, 3.20, 6.72), (-0.02, 3.20, 6.62), (-0.02, 3.02, 6.60)], PLASTIK)
        m.segi([(0.02, 3.02, 6.60), (0.02, 3.20, 6.62), (0.02, 3.20, 6.72), (0.02, 3.02, 6.95)], PLASTIK)
        for sg in (1, -1):                                          # kopler lipat dan kamera samping pengganti spion
            m.warna = (30, 32, 35)
            for sx in (-1, 1):
                m.pipa([(sx * 1.30, 2.30, sg * 8.35), (sx * 1.46, 2.30, sg * 8.42)], [0.035, 0.022], PLASTIK, 8)
                m.kotak(sx * 1.46 - 0.05, sx * 1.46 + 0.05, 2.24, 2.36, sg * 8.42 - 0.09, sg * 8.42 + 0.09, PLASTIK, 0.025, "")
    rd = Kd("roda", True)
    for sx in (-1, 1):
        roda_rel(rd, (sx * 0.72, 0, 0), sx, 0.33)
    rd.warna = (100, 98, 94)
    rd.pipa([(-0.72, 0, 0), (0.72, 0, 0)], 0.07, BAJA, 12)
    pa = daun_pintu("pintu_a", B, 0.63, 0.36, 2.43, KREM, 1)
    pb = daun_pintu("pintu_b", B, 0.63, 0.36, 2.43, KREM, -1)
    return B, rd, pa, pb


# ---------- bus ----------
def bus(r):
    prof = [(1.16, 0.20), (1.225, 0.215), (1.255, 0.27), (1.268, 0.42), (1.27, 0.70), (1.27, 1.02), (1.265, 1.7), (1.25, 2.32), (1.235, 2.55), (1.20, 2.74), (1.12, 2.88), (0.98, 2.965), (0.6, 3.01), (0.0, 3.03)]
    PUTIH = (232, 233, 232)

    def w(y, z, x):
        if x < 1.05:
            return LOGAM, (206, 208, 208)
        if y < 0.27:
            return PLASTIK, GELAP
        return (CATI, (255, 255, 255)) if y < 1.02 or y > 2.6 else (CAT, PUTIH)
    B = Badan("bus", prof, r, w)
    m = B.m
    B.bukaan += [(1, 4.75 - 0.62, 4.75 + 0.62, 0.34, 2.36, "pintu"), (1, -0.5 - 0.66, -0.5 + 0.66, 0.34, 2.36, "pintu")]
    for a, b, n, sg in ((-5.35, -1.25, 3, 1), (0.25, 4.05, 3, 1), (-5.35, 5.30, 7, -1)):
        q = (b - a) / n
        B.bukaan += [(sg, a + q * i + 0.035, a + q * (i + 1) - 0.035, 1.06, 2.32, "jendela") for i in range(n)]
    for z in (3.3, -2.6):
        B.bukaan.append((0, z - 0.62, z + 0.62, 0.20, 1.02, "roda"))
    dl = lambda y, z: (PANEL, (206, 208, 210) if y > 0.95 else (96, 100, 108))
    B.dinding(-5.55, 5.45, dl)
    hitam = (HITAM, (14, 15, 17))
    Ld = lambda y: float(np.interp(y, [0.2, 0.5, 1.0, 2.3, 2.75, 3.03], [0.50, 0.55, 0.55, 0.42, 0.34, 0.26]))
    f = B.moncong(5.45, Ld, 1, (0.92, 2.72, 0.13), lambda y, z: (PLASTIK, (44, 46, 50)), 4.2, pilar=hitam)
    Lb = lambda y: float(np.interp(y, [0.2, 0.6, 2.3, 3.03], [0.44, 0.45, 0.40, 0.28]))
    fb = B.moncong(5.55, Lb, -1, (1.35, 2.35, 0.20), lambda y, z: (PLASTIK, (60, 62, 66)), 5.0, pilar=hitam)
    for u in (-0.74, 0.74):
        lampu(m, f, u, 0.66, 1, 0.36, 0.12)
        lampu(m, fb, u, 0.80, -1, 0.14, 0.42, LREM)
        lampu(m, fb, u * 0.9, 2.72, -1, 0.20, 0.06, LREM)
    m.warna = (62, 64, 68)
    m.kotak(-1.22, 1.22, 0.325, 0.36, -5.6, 5.5, LANTAI, 0, "")
    m.warna = (28, 30, 33)
    m.kotak(-1.12, 1.12, 0.21, 0.325, -1.9, 2.6, PLASTIK, 0.02, "")
    m.kotak(-0.70, 0.70, 0.21, 0.325, -5.5, 5.5, PLASTIK, 0.02, "")
    if r:
        for e, u in ((-1, 0.0), (1, 0.05)):
            wiper(m, f, u, 0.96, 1, e)
        m.warna = (12, 12, 13)
        m.kotak(-0.92, 0.92, 2.40, 2.70, 5.50, 5.58, LAYAR, 0.01, "")
        m.warna = (12, 12, 13)
        m.kotak(1.10, 1.16, 2.06, 2.30, 3.0, 4.0, LAYAR, 0.006, "")
        for z in (3.3, -2.6):                                       # rumah roda di dalam kabin
            for sg in (-1, 1):
                m.warna = (88, 92, 100)
                m.kotak(min(sg * 0.74, sg * 1.21), max(sg * 0.74, sg * 1.21), 0.36, 1.06, z - 0.72, z + 0.72, PANEL, 0.08, "y")
                m.warna = (18, 19, 21)
                m.kotak(min(sg * 0.72, sg * 1.20), max(sg * 0.72, sg * 1.20), 0.20, 1.02, z - 0.64, z + 0.64, KARET, 0.0, "Xx" if sg == 0 else ("X" if sg > 0 else "x"))
        # pengemudi: setir di sisi kiri kendaraan (x negatif = tengah jalan), dasbor, sekat
        m.warna = (40, 42, 46)
        m.kotak(-1.12, 1.12, 0.36, 0.92, 5.42, 5.80, PLASTIK, 0.06, "")
        m.di((-0.62, 0.98, 5.30), PI, 0.45)
        m.warna = (34, 36, 40)
        m.kotak(-0.46, 0.46, -0.05, 0.05, -0.18, 0.20, PLASTIK, 0.03, "")
        m.warna = (18, 52, 72)
        for x in (-0.24, 0.08):
            m.kotak(x, x + 0.24, 0.045, 0.06, -0.02, 0.15, LAYAR, 0.004, "")
        m.di((-0.62, 1.05, 4.98), 0, -0.85)
        a = np.linspace(0, 2 * PI, 33)
        m.warna = (24, 25, 27)
        m.pipa(np.stack([0.215 * np.cos(a), 0 * a, 0.215 * np.sin(a)], -1), 0.016, KARET, 8, False)
        for q in (0.3, PI - 0.3, 1.5 * PI):
            m.pipa([(0, -0.02, 0), (0.205 * math.cos(q), 0, 0.205 * math.sin(q))], 0.012, PLASTIK, 6)
        m.bubut([(0.0, -0.30), (0.03, -0.30), (0.03, -0.03), (0.055, -0.01), (0.05, 0.02), (0, 0.025)], PLASTIK, 14)
        m.di()
        kursi(m, -0.62, 0.42, 4.42, 1, 0.52, (44, 46, 52), tinggi=0.80)
        m.warna = (206, 208, 210)
        m.kotak(-1.22, -0.18, 0.36, 1.35, 4.03, 4.07, PANEL, 0.01, "")
        jaring(m, [[(-1.2, 1.35, 4.05), (-0.18, 1.35, 4.05)], [(-1.18, 2.35, 4.05), (-0.18, 2.35, 4.05)]], lambda j, i, c: "kaca", B.g)
        tiang(m, -0.18, 4.05, 0.36, 2.80)
        biru = (44, 78, 128)
        for z, sx, h, tg in [(z, -1, 1, 0) for z in (1.9, 1.1, 0.3, -0.5, -1.3)] + [(z, 1, 1, 0) for z in (2.2, 1.4)] + [(3.3, -1, 1, 0.70), (3.3, 1, 1, 0.70), (-2.6, -1, 1, 0.70), (-2.6, 1, 1, 0.70)] + [(z, sx, 1, 0.22) for z in (-3.75, -4.55) for sx in (-1, 1)]:
            for x in (0.98, 0.55):
                kursi(m, sx * x, 0.36 + tg * (1 if tg < 0.5 else 0.55), z, h, 0.42, biru, kaki=tg < 0.5)
        for x in (-0.98, -0.49, 0.0, 0.49, 0.98):
            kursi(m, x, 0.58, -5.28, 1, 0.45, biru)
        m.warna = (62, 64, 68)
        m.kotak(-1.22, 1.22, 0.36, 0.58, -5.6, -3.35, LANTAI, 0.0, "")
        m.warna = (232, 232, 230)
        m.kotak(-1.05, 1.05, 2.83, 2.86, -5.4, 5.1, PANEL, 0.006, "")
        for sx in (-0.62, 0.62):
            m.warna = (255, 244, 224)
            m.kotak(sx - 0.08, sx + 0.08, 2.81, 2.832, -5.2, 4.9, LKABIN, 0.006, "")
            m.warna = (226, 180, 40)
            m.pipa([(sx * 0.62, 2.45, -5.2), (sx * 0.62, 2.45, 3.9)], 0.016, TIANG, 8)
            for z in np.arange(-5.0, 4.0, 1.25):
                m.pipa([(sx * 0.62, 2.45, z), (sx * 0.62, 2.83, z)], 0.010, TIANG, 6, False)
                gantungan(m, sx * 0.62, 2.435, z + 0.4)
        for z, x in ((-1.32, 0.35), (0.34, 0.35), (0.34, -0.33), (-1.7, -0.33), (2.6, 0.33), (4.0, 0.95), (-3.4, 0.33), (-3.4, -0.33)):
            tiang(m, x, z, 0.36, 2.83)
        for z, sx in ((5.70, 1), (5.70, -1)):                         # spion lengan
            m.warna = (26, 28, 31)
            m.pipa([(sx * 1.18, 2.70, 5.45), (sx * 1.34, 2.72, 5.72), (sx * 1.40, 2.52, 5.80)], 0.022, PLASTIK, 8)
            m.kotak(sx * 1.40 - 0.10, sx * 1.40 + 0.10, 2.04, 2.52, 5.76, 5.86, PLASTIK, 0.03, "")
            m.warna = (150, 160, 166)
            m.kotak(sx * 1.40 - 0.085, sx * 1.40 + 0.085, 2.06, 2.50, 5.752, 5.758, BAJA, 0, "")
    unit_atap(m, -0.78, 0.78, 3.0, -4.6, -2.0, 0.22, 3)
    unit_atap(m, -0.70, 0.70, 3.0, 0.8, 2.6, 0.18, 2)
    rd = Kd("roda", True)
    ban = [(0.0, -0.12), (0.22, -0.12), (0.275, -0.10), (0.29, -0.135), (0.40, -0.145), (0.455, -0.135), (0.478, -0.11), (0.48, -0.06), (0.474, -0.05), (0.48, -0.04), (0.48, 0.04), (0.474, 0.05), (0.48, 0.06), (0.478, 0.11), (0.455, 0.135), (0.40, 0.145), (0.29, 0.135), (0.0, 0.12)]
    rd.warna = (24, 24, 25)
    rd.bubut([(a, b) for a, b in ban[2:-1]][::-1], BAN, 40, (0, 0, 0), "x")
    rd.warna = (170, 173, 176)
    for sg in (1, -1):
        q = [(0.285, 0.128 * sg), (0.262, 0.10 * sg), (0.235, 0.02 * sg), (0.14, -0.005 * sg), (0.135, 0.03 * sg), (0.10, 0.045 * sg), (0.095, 0.10 * sg), (0.0, 0.112 * sg)]
        rd.bubut(q[::-1] if sg < 0 else q[::1][::-1][::-1] if False else (q if sg < 0 else q[::-1]), BAJA, 32, (0, 0, 0), "x")
        for i in range(10):
            a = 2 * PI * i / 10
            c = (0.02 * sg, 0.185 * math.cos(a), 0.185 * math.sin(a))
            rd.pipa([c, (0.05 * sg, c[1], c[2])], 0.016, BAJA, 6)
    pa = daun_pintu("pintu_a", B, 0.62, 0.36, 2.34, (52, 54, 58), 1)
    pb = daun_pintu("pintu_b", B, 0.62, 0.36, 2.34, (52, 54, 58), -1)
    return B, rd, pa, pb


# ---------- kereta Ekspres Skyway (satu gerbong tengah dan satu gerbong ujung) ----------
PERAK, TOSKA = (237, 240, 243), (20, 145, 143)


KURSI_IKUT = False                                              # kursi putar dipasang terpisah (kursi_kereta) dan diputar rel.gd menurut arah gerak


def _gerbong(r, ujung):
    prof = [(1.28, 0.02), (1.39, 0.09), (1.46, 0.30), (1.482, 0.52), (1.49, 0.70), (1.49, 0.78), (1.49, 1.05), (1.49, 1.20), (1.475, 1.6), (1.45, 2.0), (1.41, 2.40), (1.34, 2.62), (1.2, 2.8), (0.95, 2.95), (0.6, 3.03), (0.3, 3.07), (0.0, 3.08)]

    def w(y, z, x):
        if y < 0.09:
            return PLASTIK, GELAP
        if 0.70 < y < 0.78:
            return CAT, TOSKA
        return CAT, PERAK
    B = Badan("kereta", prof, r, w)
    m = B.m
    for d in (-6, 6):
        B.bukaan.append((1, d - 0.85, d + 0.85, 0.30, 2.36, "pintu"))
    z1 = 11.9 if ujung else 12.45
    for sg, bagi in ((1, ((-12.2, -7.05), (-4.95, 4.95), (7.05, z1 - 0.15))), (-1, ((-12.2, z1 - 0.15),))):
        for a, b in bagi:
            n = max(1, round((b - a) / 2.45))
            q = (b - a) / n
            B.bukaan += [(sg, a + q * i + 0.06, a + q * (i + 1) - 0.06, 1.05, 2.36, "panorama") for i in range(n)]
    dl = lambda y, z: (PANEL, (226, 228, 230) if y > 0.95 else (70, 78, 88))
    B.dinding(-12.45, z1, dl, lantai=0.31, atap=2.98)
    hitam = (HITAM, (14, 15, 17))
    if ujung:
        L = lambda y: float(np.interp(y, [0.02, 0.5, 1.0, 1.2, 2.4, 2.8, 3.08], [1.7, 2.25, 2.35, 2.30, 1.35, 0.95, 0.6]))
        f = B.moncong(z1, L, 1, (1.0, 2.62, 0.09), lambda y, z: (PLASTIK, (60, 64, 70)), 2.5, 44, pilar=hitam)
        for u in (-0.74, 0.74):
            lampu(m, f, u, 0.60, 1, 0.42, 0.07)
    else:
        m.warna = (40, 42, 46)
    for z in ((-12.45,) if ujung else (-12.45, 12.45)):            # muka ujung datar dengan lorong sambungan
        sg = 1 if z > 0 else -1
        A = B.baris()
        P = np.stack([np.stack([np.linspace(-x, x, 9), np.full(9, y), np.full(9, z)], -1) for x, y in A])
        jaring(m, P, lambda j, i, c: None if abs(c[0]) < 0.72 and 0.3 < c[1] < 2.4 else (PLASTIK, GELAP), B.g, balik=sg < 0)
        if r:
            for q in range(7):                                      # harmonika karet
                zz = z + sg * (0.05 + 0.075 * q)
                a = [(-0.80, 0.24), (-0.80, 2.42), (0.80, 2.42), (0.80, 0.24)]
                m.warna = (34, 35, 38)
                o = 0.05 if q % 2 else 0.0
                m.pipa([(x * (1 + o), y + (o if y > 1 else 0), zz) for x, y in a], 0.045, KARET, 5)
    m.warna = (66, 72, 80)
    m.kotak(-1.42, 1.42, 0.28, 0.31, -12.4, z1 + (1.2 if ujung else 0), LANTAI, 0, "")
    m.warna = (30, 32, 35)                                          # sepatu maglev memeluk balok
    for sx in (-1, 1):
        m.kotak(min(sx * 0.66, sx * 1.02), max(sx * 0.66, sx * 1.02), -0.42, 0.10, -12.0, z1 - 0.2, LOGAM, 0.05, "")
    if r:
        kr = (38, 58, 74)
        for c in (4.6, 7.6, 9.6, 11.4) if False else ():
            pass
        for z in (-11.4, -9.6, -7.6, -4.6, 4.6, 7.6, 9.6, 11.4):
            if ujung and z > 11:
                z = 11.2
            for sx in (-0.82, 0.82):
                if KURSI_IKUT:
                    kursi(m, sx, 0.31, z, 1 if z < 0 else -1, 0.56, kr, tinggi=0.82)
        m.warna = (238, 239, 238)
        for x0, x1 in ((-1.30, -0.78), (-0.60, 0.60), (0.78, 1.30)):
            m.kotak(x0, x1, 2.72 if abs(x0) > 0.7 and abs(x1) > 0.7 else 2.86, (2.72 if abs(x0) > 0.7 and abs(x1) > 0.7 else 2.86) + 0.02, -12.3, z1, PANEL, 0.006, "")
        for sx in (-0.69, 0.69):
            m.warna = (255, 246, 230)
            m.kotak(sx - 0.05, sx + 0.05, 2.79, 2.81, -12.2, z1 - 0.1, LKABIN, 0.004, "")
            m.warna = (150, 155, 160)                               # rak bagasi
            for q in (0.0, 0.10, 0.20):
                m.pipa([((1.02 + q) * np.sign(sx), 2.12 + 0.03 * q, -12.0), ((1.02 + q) * np.sign(sx), 2.12 + 0.03 * q, z1 - 0.3)], 0.010, BAJA, 6)
        for z in (-6.95, -5.05, 5.05, 6.95):
            tiang(m, 0.55, z, 0.31, 2.86)
        for z in (-10.5, 0.0, 9.0):
            m.warna = (24, 26, 29)
            m.kotak(-0.40, 0.40, 2.52, 2.78, z - 0.03, z + 0.03, PLASTIK, 0.012, "")
            m.warna = (16, 56, 72)
            for e in (-1, 1):
                m.kotak(-0.37, 0.37, 2.545, 2.755, min(z + e * 0.031, z + e * 0.035), max(z + e * 0.031, z + e * 0.035), LAYAR, 0, "")
    return B


def kereta(r):
    return _gerbong(r, True), None, *_pintu_kereta()


def kereta_tengah(r):
    return _gerbong(r, False), None, None, None


def kursi_kereta():
    """Satu kursi putar menghadap +z, dipanggang di dalam gerbong lalu digeser ke pangkal."""
    global KURSI_IKUT
    KURSI_IKUT = True
    G = _gerbong(True, False).m
    KURSI_IKUT = False
    for a, nama, rinci in ((Kd("kursi", True), "kursi", True), (Kd("kursi_jauh", False), "kursi_jauh", False)):
        kursi(a, 0.82, 0.31, -9.6, 1, 0.56, (38, 58, 74), rinci=rinci, tinggi=0.82)
        if rinci:                                               # piringan putar di lantai
            a.warna = (92, 95, 99)
            a.kotak(0.82 - 0.15, 0.82 + 0.15, 0.31, 0.325, -9.75, -9.45, LOGAM, 0.007, "y")
        a.halangan = G
        a.geser = np.array([0.82, 0.31, -9.6])
        yield nama, a


def _pintu_kereta():
    B = _gerbong(False, False)
    return daun_pintu("pintu_a", B, 0.82, 0.32, 2.34, PERAK, 1), daun_pintu("pintu_b", B, 0.82, 0.32, 2.34, PERAK, -1)


# ---------- kapsul Lingkar Nol-G (satu gerbong 8 m; maju = -x di web, di sini z = maju) ----------
def kapsul(r):
    prof = [(1.42, -0.05), (1.55, 0.05), (1.60, 0.25), (1.605, 0.55), (1.605, 0.68), (1.60, 0.90), (1.59, 1.5), (1.57, 2.1), (1.53, 2.30), (1.40, 2.44), (1.10, 2.53), (0.6, 2.555), (0.0, 2.56)]
    JG = (217, 122, 43)

    def w(y, z, x):
        if y < 0.05:
            return PLASTIK, GELAP
        return (CAT, JG) if 0.55 < y < 0.68 else (CAT, (241, 242, 240))
    B = Badan("kapsul", prof, r, w)
    m = B.m
    B.bukaan += [(1, -0.8, 0.8, 0.34, 2.08, "pintu"), (-1, -3.2, -0.03, 0.80, 2.10, "panorama"), (-1, 0.03, 3.2, 0.80, 2.10, "panorama"), (1, -3.2, -0.95, 0.80, 2.10, "panorama"), (1, 0.95, 3.2, 0.80, 2.10, "panorama")]
    B.dinding(-3.3, 3.3, lambda y, z: (PANEL, (230, 230, 226) if y > 0.75 else (84, 80, 78)), lantai=0.36, atap=2.5)
    for sg in (1, -1):
        f = B.moncong(3.3, lambda y: float(np.interp(y, [-0.05, 0.5, 1.0, 2.1, 2.56], [0.50, 0.70, 0.70, 0.55, 0.35])), sg, (0.80, 2.12, 0.12), lambda y, z: (PLASTIK, (70, 70, 72)), 3.0, pilar=(HITAM, (14, 15, 17)))
        for u in (-0.7, 0.7):
            lampu(m, f, u, 0.40, sg, 0.30, 0.06)
    m.warna = (70, 70, 74)
    m.kotak(-1.52, 1.52, 0.33, 0.36, -3.5, 3.5, LANTAI, 0, "")
    m.warna = (30, 32, 35)
    for sx in (-1, 1):
        m.kotak(min(sx * 0.62, sx * 0.95), max(sx * 0.62, sx * 0.95), -0.45, 0.05, -3.1, 3.1, LOGAM, 0.05, "")
    if r:
        for z in (-2.4, -0.8, 0.8, 2.4):
            m.di((0.30, 0, z), -PI / 2)                          # menghadap kaca cap (-x), punggung ke pintu, seperti di web
            kursi(m, 0.0, 0.36, 0.0, 1, 0.60, (107, 47, 47), tinggi=0.80)
            m.di()
        m.warna = (238, 238, 234)
        m.kotak(-1.2, 1.2, 2.40, 2.42, -3.3, 3.3, PANEL, 0.006, "")
        m.warna = (255, 240, 214)
        for sx in (-0.95, 0.95):
            m.kotak(sx - 0.05, sx + 0.05, 2.385, 2.402, -3.2, 3.2, LKABIN, 0.004, "")
        m.warna = (226, 180, 40)
        m.pipa([(-0.75, 2.05, -3.1), (-0.75, 2.05, 3.1)], 0.016, TIANG, 8)
        for z in (-3.05, 3.05):
            tiang(m, -0.75, z, 0.36, 2.40)
    pa = daun_pintu("pintu_a", B, 0.78, 0.37, 2.06, (241, 242, 240), 1)
    pb = daun_pintu("pintu_b", B, 0.78, 0.37, 2.06, (241, 242, 240), -1)
    return B, None, pa, pb


# ---------- kabin lift sumbu: 3,1 x 3,1 x 2,6 m, dinding kaca, pintu di +z ----------
def kabin():
    B = Badan("kabin", [(1.5, 0.0), (1.55, 0.06), (1.55, 0.95), (1.55, 2.45), (1.45, 2.6), (0, 2.6)], True, lambda y, z, x: (CAT, (228, 230, 232)))
    m, g = B.m, B.g
    m.warna = (222, 225, 228)
    m.kotak(-1.55, 1.55, -0.16, 0.0, -1.55, 1.55, CAT, 0.04, "")
    m.kotak(-1.55, 1.55, 2.50, 2.70, -1.55, 1.55, CAT, 0.06, "")
    m.warna = (74, 78, 84)
    m.kotak(-1.46, 1.46, 0.0, 0.015, -1.46, 1.46, LANTAI, 0, "y")
    m.warna = (236, 236, 234)
    m.kotak(-1.40, 1.40, 2.475, 2.50, -1.40, 1.40, PANEL, 0.004, "Y")
    m.warna = (255, 246, 230)
    for x in (-0.9, 0.9):
        m.kotak(x - 0.06, x + 0.06, 2.462, 2.476, -1.2, 1.2, LKABIN, 0.004, "")
    m.warna = (196, 200, 204)
    for x in (-1.5, 1.5):
        for z in (-1.5, 1.5):
            m.kotak(x - 0.05, x + 0.05, 0, 2.5, z - 0.05, z + 0.05, CAT, 0.02, "")
    def dinding(p, q, rel=True):
        P = np.stack([np.linspace(p, q, 3) + [0, y, 0] for y in (0.10, 1.2, 2.44)])
        jaring(m, P, lambda j, i, c: "kaca", g)
        d = np.subtract(q, p) / np.linalg.norm(np.subtract(q, p))
        m.warna = (150, 154, 160)
        for y in (0.02, 2.42):
            a, b = np.array(p) + [0, y, 0], np.array(q) + [0, y + 0.07, 0]
            m.kotak(min(a[0], b[0]) - 0.02, max(a[0], b[0]) + 0.02, y, y + 0.07, min(a[2], b[2]) - 0.02, max(a[2], b[2]) + 0.02, BAJA, 0.006, "")
        if rel:
            n = np.array([-d[2], 0, d[0]])
            c = (np.array(p) + q) / 2
            n = n if n @ c < 0 else -n
            a, b = np.array(p) + n * 0.12 + d * 0.2 + [0, 0.95, 0], np.array(q) + n * 0.12 - d * 0.2 + [0, 0.95, 0]
            m.warna = (178, 182, 186)
            m.pipa([a, b], 0.022, BAJA, 10)
            for t in (0.05, 0.5, 0.95):
                e = a + (b - a) * t
                m.pipa([e, e - n * 0.10], 0.012, BAJA, 6, False)
    dinding((-1.5, 0, -1.45), (-1.5, 0, 1.45))
    dinding((1.5, 0, -1.45), (1.5, 0, 1.45))
    dinding((-1.45, 0, -1.5), (1.45, 0, -1.5))
    dinding((-1.45, 0, 1.5), (-0.72, 0, 1.5), False)
    dinding((0.72, 0, 1.5), (1.45, 0, 1.5), False)
    m.warna = (150, 154, 160)                                      # pintu geser dua daun
    for x0, x1 in ((-0.70, -0.005), (0.005, 0.70)):
        for a, b in ((x0, x0 + 0.05), (x1 - 0.05, x1)):
            m.kotak(a, b, 0.03, 2.40, 1.46, 1.50, BAJA, 0.006, "")
        for y in (0.03, 2.33):
            m.kotak(x0, x1, y, y + 0.07, 1.46, 1.50, BAJA, 0.006, "")
        jaring(m, [[(x0 + 0.05, 0.10, 1.48), (x1 - 0.05, 0.10, 1.48)], [(x0 + 0.05, 2.33, 1.48), (x1 - 0.05, 2.33, 1.48)]], lambda j, i, c: "kaca", g)
    m.warna = (62, 66, 72)                                          # bangku belakang dan panel tombol
    m.kotak(-1.2, 1.2, 0.40, 0.46, -1.38, -0.98, KURSI, 0.02, "")
    m.warna = (150, 154, 160)
    for x in (-0.9, 0.0, 0.9):
        m.kotak(x - 0.03, x + 0.03, 0.015, 0.40, -1.30, -1.05, BAJA, 0.006, "")
    m.warna = (196, 199, 202)
    m.kotak(1.02, 1.36, 0.85, 1.75, 1.36, 1.44, BAJA, 0.02, "")
    m.warna = (18, 60, 82)
    m.kotak(1.07, 1.31, 1.42, 1.68, 1.350, 1.361, LAYAR, 0.002, "")
    for i in range(4):
        m.warna = (255, 214, 120) if i == 0 else (225, 228, 230)
        m.bubut([(0.0, -0.012), (0.026, -0.010), (0.030, 0.0)], TIANG if i == 0 else BAJA, 14, (1.13 + 0.12 * (i % 2), 1.28 - 0.14 * (i // 2), 1.36), "z")
    return [("badan", m), ("kaca", g)]


# ---------- palang perlintasan trem (bahan perabot.gdshader) ----------
def palang():
    ABU, PT, MR, HT = (142, 146, 152), (236, 236, 232), (190, 28, 24), (24, 25, 28)
    m = Kd("tiang", True)
    m.warna = (150, 148, 142)
    m.kotak(-0.35, 0.35, 0, 0.12, -0.35, 0.35, 4, 0.03, "y")
    m.warna = ABU
    m.bubut([(0.16, 0.12), (0.16, 0.15), (0.075, 0.18), (0.070, 3.75), (0.0, 3.80)], 1, 20)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        m.bubut([(0.018, 0.12), (0.018, 0.19), (0, 0.195)], 1, 6, (0.125 * math.cos(a), 0, 0.125 * math.sin(a)))
    for k in (1, -1):                                               # silang peringatan bertepi merah
        for w, h, z, c in ((0.70, 0.115, 0.075, PT),):
            m.di((0, 3.35, z), 0, 0, k * PI / 4)
            m.warna = c
            m.kotak(-w, w, -h, h, -0.004, 0.004, 0, 0.002, "")
            m.warna = MR
            for y in (-h + 0.006, h - 0.030):
                m.kotak(-w, w, y, y + 0.024, 0.004, 0.0055, 0, 0, "z")
            m.di()
    m.warna = ABU
    for y in (3.25, 3.45, 2.55):
        m.bubut([(0.085, -0.02), (0.085, 0.02)], 1, 16, (0, y, 0))
    m.warna = HT
    m.kotak(-0.52, 0.52, 2.52, 2.58, 0.04, 0.10, 0, 0.01, "")
    g = Kd("lampu", True)
    for x in (-0.33, 0.33):
        for sg in (1, -1):
            m.warna = HT                                            # papan bulat, rumah lampu, topi
            m.bubut([(0.0, 0.0), (0.245, 0.0), (0.245, 0.012), (0.0, 0.012)][:: 1], 0, 28, (x, 2.55, sg * 0.10 - (0.0 if sg > 0 else 0.012)), "z")
            m.bubut([(0.10, 0.012), (0.115, 0.05), (0.115, 0.055)] if sg > 0 else [(0.115, -0.055), (0.115, -0.05), (0.10, -0.012)], 0, 24, (x, 2.55, sg * 0.10), "z")
            a = np.linspace(-0.15 * PI, 1.15 * PI, 15)
            P = np.stack([np.stack([x + 0.122 * np.cos(a), 2.55 + 0.122 * np.sin(a), np.full(15, sg * 0.11)], -1), np.stack([x + 0.128 * np.cos(a), 2.55 + 0.135 * np.sin(a), np.full(15, sg * 0.30)], -1)])
            jaring(m, P, lambda j, i, c: (0, HT))
            jaring(m, P, lambda j, i, c: (0, HT), balik=True)
            g.warna = (255, 60, 40)
            q = [(0.0, 0.066), (0.05, 0.062), (0.09, 0.048), (0.10, 0.035)]
            g.bubut([(r_, z_ * sg) for r_, z_ in (q[::-1] if sg > 0 else q)], 7, 24, (x, 2.55, sg * 0.10), "z")
    m.warna = (212, 170, 30)                                        # lonceng dan kotak kendali
    m.bubut([(0.0, 3.80), (0.05, 3.82), (0.13, 3.86), (0.135, 3.88), (0.11, 3.94), (0.0, 3.97)], 0, 24)
    m.warna = (170, 174, 178)
    m.kotak(0.20, 0.62, 0.14, 1.28, -0.24, 0.24, 0, 0.02, "")
    m.warna = (120, 124, 128)
    m.kotak(0.195, 0.202, 0.24, 1.18, -0.18, 0.18, 0, 0, "X")
    m.warna = HT
    m.bubut([(0.10, -0.16), (0.10, 0.16)], 1, 20, (0.41, 1.05, 0), "z")
    l = Kd("lengan", True)
    l.warna = ABU
    l.kotak(-0.05, 0.05, -0.09, 0.09, -0.30, 0.40, 1, 0.01, "")
    l.warna = (60, 62, 66)
    for sx in (-1, 1):
        l.kotak(sx * 0.10 - 0.05, sx * 0.10 + 0.05, -0.20, 0.20, -1.05, -0.45, 2, 0.02, "")
        l.kotak(sx * 0.055 - 0.01, sx * 0.055 + 0.01, -0.05, 0.05, -0.50, 0.0, 1, 0.004, "")
    for i in range(24):
        z0, z1 = 0.4 + i * 0.4833, 0.4 + (i + 1) * 0.4833
        s0, s1 = 0.062 - 0.030 * i / 24, 0.062 - 0.030 * (i + 1) / 24
        l.warna = MR if i % 2 == 0 else PT
        for (ax, ay, bx, by) in ((-1, 1, 1, 1), (1, 1, 1, -1), (1, -1, -1, -1), (-1, -1, -1, 1)):
            Q = [(ax * 0.022, ay * s0, z0), (bx * 0.022, by * s0, z0), (bx * 0.022, by * s1, z1), (ax * 0.022, ay * s1, z1)]
            n = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))
            if n @ np.array([ax + bx, ay + by, 0]) < 0:
                Q = Q[::-1]
            l.segi(Q, 0)
    l.warna = (255, 60, 40)
    for z in (4.0, 8.0, 11.9):
        l.kotak(-0.035, 0.035, 0.05, 0.12, z - 0.04, z + 0.04, 7, 0.01, "")
    return [("tiang", m), ("lampu", g), ("lengan", l)]


# ---------- AO dan tulis ----------
def panggang(m, halangan, nr=64):
    """AO dan keterbukaan ke atas; kaca tidak menghalangi."""
    V, N, F = np.array(m.V), np.array(m.N), np.array(m.F)
    sn = halangan or Sinar(np.concatenate([V, [(-60, -0.02, 60), (60, -0.02, 60), (60, -0.02, -60), (-60, -0.02, -60)]]), np.concatenate([F, [(len(V), len(V) + 1, len(V) + 2), (len(V), len(V) + 2, len(V) + 3)]]))
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    C, nc = np.zeros_like(V), np.zeros(len(V))
    for k in range(3):
        np.add.at(C, F[:, k], V[F].mean(1))
        np.add.at(nc, F[:, k], 1)
    d = C / np.maximum(nc, 1)[:, None] - V
    j = np.linalg.norm(d, axis=1, keepdims=True)
    Q = V + d * np.minimum(0.03 / np.maximum(j, 1e-9), 0.4)
    _, satu, balik = np.unique(np.concatenate([np.round(Q, 2), np.round(N, 1)], 1), axis=0, return_index=True, return_inverse=True)
    p, n = Q[satu] + N[satu] * 0.006, N[satu]
    rng = np.random.default_rng(5)
    D = rng.normal(size=(nr, 3))
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    ao, wt, bk, bw = (np.zeros(len(p)) for _ in range(4))
    for e in D:
        c = n @ e
        dd = np.where(c < 0, -1.0, 1.0)[:, None] * e
        c = np.abs(c)
        h, t = sn.lacak(p, dd, 3.0)
        ao += c * np.where(h < 0, 1.0, np.minimum(t / 1.5, 1.0) ** 0.7)
        wt += c
    th = np.linspace(0.05, PI - 0.05, 14)
    for e in np.concatenate([np.stack([np.cos(th), np.sin(th), 0 * th], 1), np.stack([0 * th, np.sin(th), np.cos(th)], 1)]):
        c = n @ e
        i = np.nonzero(c > 0)[0]
        h, _ = sn.lacak(p[i], np.broadcast_to(e, (len(i), 3)), 60.0, True)
        bk[i] += (c[i] + 0.1) * (h < 0)
        bw[i] += c[i] + 0.1
    return np.stack([np.minimum(ao / wt * 1.12, 1), bk / np.maximum(bw, 1e-6)], 1)[balik.reshape(-1)]


def tulis(folder, nama, daftar):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new("M_angkutan")
    r = {}
    for a, m in daftar:
        if m is None or not m.V:
            continue
        V, N, F, K, W = np.array(m.V), np.array(m.N), np.array(m.F), np.array(m.K), np.array(m.W_)
        hl = getattr(m, "halangan", None)
        R = np.ones((len(V), 2)) if a.endswith("kaca") else panggang(m, Sinar(np.array(hl.V), np.array(hl.F)) if hl else None, 40 if a == "jauh" else 64)
        V = V - getattr(m, "geser", 0.0)
        _, satu, balik = np.unique(np.concatenate([np.round(V, 4), np.round(N, 2), np.round(R, 2), np.round(W, 3), K[:, None]], 1), axis=0, return_index=True, return_inverse=True)
        V, N, K, R, W, F = V[satu], N[satu], K[satu], R[satu], W[satu], balik.reshape(-1)[F]
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        me = bpy.data.meshes.new("SM_" + a)
        me.from_pydata(bl(V).tolist(), [], F.tolist())
        at = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
        at.data.foreach_set("color", np.concatenate([np.sqrt(np.clip(W, 0, 1)), K[:, None] * 16 / 255], 1).astype(np.float32).ravel())
        uv = me.uv_layers.new(name="UVMap")
        q = R[F.ravel()].copy()
        q[:, 1] = 1 - q[:, 1]
        uv.data.foreach_set("uv", q.astype(np.float32).ravel())
        me.materials.append(mat)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        me.normals_split_custom_set_from_vertices(bl(N).tolist())
        ob = bpy.data.objects.new("SM_" + a, me)
        bpy.context.collection.objects.link(ob)
        r[a] = (len(V), len(F))
    f = os.path.join(folder, "Angkutan_" + nama)
    bpy.ops.wm.save_as_mainfile(filepath=f + ".blend", compress=True)
    bpy.ops.export_scene.gltf(filepath=f + ".glb", export_format="GLB", export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)
    print(nama, r, flush=True)


if __name__ == "__main__":
    for nm in sys.argv[2:]:
        if nm == "kursi_kereta":
            tulis(sys.argv[1], nm, list(kursi_kereta()))
            continue
        if nm in ("palang", "kabin"):
            tulis(sys.argv[1], nm, {"palang": palang, "kabin": kabin}[nm]())
            continue
        buat = {"trem": trem, "bus": bus, "kereta": kereta, "kereta_tengah": kereta_tengah, "kapsul": kapsul}[nm]
        B, rd, pa, pb = buat(True)
        J = buat(False)[0]
        q = [("badan", B.m), ("kaca", B.g), ("jauh", J.m), ("kaca_jauh", J.g), ("roda", rd)]
        for a, p in (("pintu_a", pa), ("pintu_b", pb)):
            if p:
                q += [(a, p[0]), (a + "_kaca", p[1])]
        tulis(sys.argv[1], nm, q)
