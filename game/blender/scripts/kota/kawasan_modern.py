"""Papan nama dan perabot kawasan modern future New York (docs/app/kawasan-new-york.md). Semua nama karangan sendiri.

python -E -s kawasan_modern.py <folder>      menulis KawasanModern.glb dan KawasanModern.blend

Bahasa bentuknya satu: keramik putih bersudut bulat, kayu laminasi, daun, dan cahaya putih hangat tersembunyi. Alat bantu huruf dipakai bersama kawasan_cyber.py.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np

import kawasan_cyber as kc
from kawasan_cyber import padat
from benda import BAJA, BETON, CAT, KACA, KAIN, KARET, KAYU, KROM, NYALA, TUANG, Benda
import benda

PUTIH, GADING, ABU, GELAP, HANGAT, SEJUK, DAUN, LAUT = (236, 236, 230), (214, 210, 198), (150, 154, 156), (46, 52, 56), (255, 214, 160), (206, 232, 255), (86, 128, 52), (90, 210, 190)
LAMINASI = (186, 140, 88)


def daun(m, x, y, z, wx, wz, n, t, benih=1, juntai=0.0, warna=None, arah=None):
    """Rumpun daun berhelai lengkung; warnanya beragam di sekitar hijau tua sampai muda."""
    rng = np.random.default_rng(benih)
    n, t = (int(n * 1.7), t * 0.86) if m.rinci else (max(6, n // 2), t)
    for i in range(n):
        c = np.array(warna or [(70, 112, 44), (104, 140, 62), (54, 92, 46), (128, 150, 84)][int(rng.integers(4))], float) * rng.uniform(0.8, 1.2)
        m.warna = tuple(np.clip(c, 0, 255))
        a = rng.uniform(0, 2 * math.pi)
        turun = rng.random() < juntai
        l = t * rng.uniform(0.6, 1.25) * (1 if m.rinci else 1.22)
        d = np.array([math.cos(a) * 0.55, -1.0 if turun else 1.0, math.sin(a) * 0.55])
        if turun and arah is not None:
            d = np.array([arah[0] * 0.25 + math.cos(a) * 0.15, -1.0, arah[1] * 0.25 + math.sin(a) * 0.15])
        d /= np.linalg.norm(d)
        s_ = np.cross(d, [math.sin(a), 0, -math.cos(a)])
        s_ = s_ / max(np.linalg.norm(s_), 1e-6) * l * 0.10 * (1 if m.rinci else 1.7)
        p0 = np.array([x + rng.uniform(-wx, wx), y, z + rng.uniform(-wz, wz)])
        h = np.array([math.cos(a), 0, math.sin(a)]) * l
        p1, p2 = p0 + d * l * 0.55 + h * 0.08, p0 + d * l * 0.9 + h * 0.34
        m.segi([p0, p1 - s_, p2, p1 + s_], KAIN)
        m.segi([p0, p1 + s_, p2, p1 - s_], KAIN)


def lonjong(m, a, b, prof, k, n=28, c=(0, 0, 0), pangkat=2.6):
    """Badan putar berdenah lonjong-persegi: prof = [(faktor denah, y)] dari bawah ke atas."""
    n = n if m.rinci else 12
    t = np.linspace(0, 2 * math.pi, n + 1)
    ex = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / pangkat)
    ez = np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / pangkat)
    P = np.array([[(c[0] + (a + f) * x, c[1] + y, c[2] - (b + f) * z) for x, z in zip(ex, ez)] for f, y in prof])
    m.grid(P, k)


def tutup_lonjong(m, a, b, y, k, n=28, c=(0, 0, 0), pangkat=2.6, bawah=False):
    n = n if m.rinci else 12
    t = np.linspace(0, 2 * math.pi, n + 1)
    ex = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / pangkat) * a + c[0]
    ez = -np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / pangkat) * b + c[2]
    for i in range(n):
        p = [(c[0], c[1] + y, c[2]), (ex[i], c[1] + y, ez[i]), (ex[i + 1], c[1] + y, ez[i + 1])]
        m.segi(p[::-1] if bawah else p, k)


# ---------- papan nama ----------
def nama_dinding(id_, teks, h, warna=HANGAT, sub=None, garis=False):
    """Huruf saluran putih yang mengambang 6 cm dari dinding, cahayanya memancar di tepi belakang."""
    def f(r):
        m = Benda("md_" + id_, r)
        L = padat(m, teks, 0, 0, 0.06, h, (250, 248, 240), tebal=0.05, sisi=ABU)
        m.warna = PUTIH
        m.kotak(-L / 2 - 0.05, L / 2 + 0.05, -0.16, -0.13, 0.02, 0.09, CAT, 0.006, "z")
        m.warna = warna
        m.kotak(-L / 2, L / 2, -0.132, -0.125, 0.02, 0.06, NYALA, 0, "xXY")
        if sub:
            padat(m, sub, 0, -0.42, 0.03, h * 0.30, (230, 230, 224), tebal=0.02, sisi=ABU)
        return m
    f.__name__ = id_
    f.lebar = None
    return f


def nama_gantung(id_, teks, warna, simbol):
    """Kotak cahaya bulat bergaris tengah 0,9 m, tegak lurus dinding, dengan satu lambang sederhana."""
    def f(r):
        m = Benda("md_" + id_, r)
        n = 36 if r else 14
        m.warna = PUTIH
        m.batang((0, 0.45, 0), (0, 0.45, 0.32), 0.022, CAT, 8)
        m.kotak(-0.08, 0.08, 0.30, 0.60, 0, 0.03, CAT, 0.01, "z")
        t = np.linspace(0, 2 * math.pi, n + 1)
        for sg in (1, -1):
            m.di((0, 0.45, 0.80), yaw=math.pi / 2 * sg)
            P = [(0.43 * math.cos(a), 0.43 * math.sin(a)) for a in t]
            m.warna = warna
            for i in range(n):
                m.segi([(0, 0, 0.055), (*P[i], 0.055), (*P[i + 1], 0.055)], NYALA)
            m.warna = GELAP if sum(warna) > 380 else (255, 250, 240)
            simbol(m)
        m.di((0, 0.45, 0.80), yaw=math.pi / 2)
        m.warna = PUTIH
        m.grid(np.array([[(q * math.cos(a), q * math.sin(a), z) for a in t] for q, z in ((0.43, -0.058), (0.475, -0.05), (0.485, 0.0), (0.475, 0.05), (0.43, 0.058))])[::-1], CAT)
        m.di()
        return m
    f.__name__ = id_
    return f


def _cincin(m, r0, r1, z, a0=0, a1=2 * math.pi, k=CAT, c=(0, 0)):
    t = np.linspace(a0, a1, 25 if m.rinci else 9)
    for a, b in zip(t[:-1], t[1:]):
        m.segi([(c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a), z), (c[0] + r1 * math.cos(a), c[1] + r1 * math.sin(a), z), (c[0] + r1 * math.cos(b), c[1] + r1 * math.sin(b), z), (c[0] + r0 * math.cos(b), c[1] + r0 * math.sin(b), z)], k)


def sm_daun(m):
    for sg in (-1, 1):
        t = np.linspace(0, 1, 9)
        w = 0.15 * np.sin(math.pi * t) ** 0.8
        y = -0.26 + 0.52 * t
        for i in range(8):
            p = [(0, y[i], 0.06), (sg * w[i], y[i], 0.06), (sg * w[i + 1], y[i + 1], 0.06), (0, y[i + 1], 0.06)]
            m.segi(p if sg > 0 else p[::-1], CAT)


def sm_cangkir(m):
    m.kotak(-0.17, 0.12, -0.14, 0.12, 0.055, 0.062, CAT, 0, "z")
    _cincin(m, 0.055, 0.095, 0.06, -math.pi / 2, math.pi / 2, CAT, (0.12, 0.0))
    m.kotak(-0.22, 0.18, -0.21, -0.18, 0.055, 0.062, CAT, 0, "z")


def sm_buku(m):
    for sg in (-1, 1):
        p = [(0, -0.17, 0.06), (sg * 0.25, -0.12, 0.06), (sg * 0.25, 0.18, 0.06), (0, 0.13, 0.06)]
        m.segi(p if sg > 0 else p[::-1], CAT)


def sm_ombak(m):
    x = np.linspace(-0.27, 0.27, 17)
    for y0 in (-0.12, 0.0, 0.12):
        y = y0 + 0.035 * np.sin(x * 23)
        for i in range(16):
            m.segi([(x[i], y[i] - 0.018, 0.06), (x[i + 1], y[i + 1] - 0.018, 0.06), (x[i + 1], y[i + 1] + 0.018, 0.06), (x[i], y[i] + 0.018, 0.06)], CAT)


NAMA = [nama_dinding("n_utara", "NORTHLIGHT", 0.62, HANGAT, "STUDIOS"), nama_dinding("n_pakis", "Fernhouse", 0.70), nama_dinding("n_air", "SLOW WATER", 0.55, SEJUK, "BATHS"),
        nama_dinding("n_kebun", "Orchard Hall", 0.66), nama_dinding("n_layang", "PAPER KITE", 0.58, HANGAT, "SCHOOL"), nama_dinding("n_bersama", "The Commons", 0.68), nama_dinding("n_tenun", "LOOM & LIGHT", 0.52, SEJUK),
        nama_dinding("n_pagi", "First Morning", 0.66)]
GANTUNG = [nama_gantung("g_daun", "", (210, 236, 196), sm_daun), nama_gantung("g_kopi", "", (255, 226, 186), sm_cangkir), nama_gantung("g_buku", "", (232, 236, 240), sm_buku), nama_gantung("g_ombak", "", (120, 206, 214), sm_ombak)]


globals().update({f.__name__: f for f in NAMA + GANTUNG})


# ---------- jalan ----------
def lampu(r):
    """Tiang lampu: satu batang putih yang melengkung menjadi lengan, cahaya tersembunyi di sisi bawah lengkungnya. Kepala di titik lampu kota (7,8 m, 1,5 m ke jalan)."""
    m = Benda("md_lampu", r)
    m.warna = PUTIH
    m.bubut([(0.17, 0), (0.17, 0.05), (0.13, 0.10), (0.10, 0.5)], CAT, 16)
    n = 22 if r else 8
    J = [(0, 0.4, 0), (0, 3.0, 0), (0, 5.4, 0)] + [(0, 5.4 + 2.5 * math.sin(a), 1.25 - 1.25 * math.cos(a)) for a in np.linspace(0.12, math.pi / 2, n)] + [(0, 7.9, 2.0)]
    m.pipa(np.array(J), 0.075, CAT, 12 if r else 6)
    m.warna = (255, 236, 204)
    B = np.array(J[6 if r else 4:])
    for a, b in zip(B[:-1], B[1:]):
        d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        q = np.array([0, -d[2], d[1]])
        q = q if q[1] < 0 else -q
        o = q * 0.079
        m.segi([a + o - [0.022, 0, 0], b + o - [0.022, 0, 0], b + o + [0.022, 0, 0], a + o + [0.022, 0, 0]], NYALA)
    m.warna = LAMINASI
    m.bubut([(0.115, 0.55), (0.12, 0.60), (0.12, 1.55), (0.115, 1.60)], KAYU, 16)
    m.warna = LAUT
    m.bubut([(0.106, 1.70), (0.110, 1.715), (0.106, 1.73)], NYALA, 16)
    return m


def bangku(r):
    """Bak tanaman lonjong dengan bangku kayu melingkari satu sisi dan garis cahaya di kolongnya."""
    m = Benda("md_bangku", r)
    m.warna = PUTIH
    lonjong(m, 1.35, 0.52, [(0.0, 0.06), (0.05, 0.12), (0.06, 0.42), (0.03, 0.50), (-0.04, 0.52), (-0.09, 0.50), (-0.09, 0.40)], CAT)
    m.warna = (62, 46, 34)
    tutup_lonjong(m, 1.27, 0.44, 0.41, TUANG)
    m.warna = HANGAT
    lonjong(m, 1.30, 0.47, [(0.0, 0.035), (0.0, 0.06)], NYALA)
    m.warna = GELAP
    lonjong(m, 1.27, 0.44, [(0.0, 0.0), (0.0, 0.035)], TUANG)
    m.warna = LAMINASI
    for i in range(5):
        z = 0.60 + i * 0.095
        x = 1.16 - 0.03 * i * i / 2
        m.kotak(-x, x, 0.40, 0.445, z, z + 0.075, KAYU, 0.012, "" if r else "y")
    m.warna = ABU
    for x in (-0.8, 0.8):
        m.kotak(x - 0.03, x + 0.03, 0.30, 0.40, 0.45, 1.04, CAT, 0.01, "")
        m.kotak(x - 0.03, x + 0.03, 0.0, 0.30, 0.86, 0.92, CAT, 0.01, "yY")
    daun(m, 0, 0.40, 0, 1.05, 0.28, 90, 0.52, 3)
    daun(m, 0, 0.50, -0.42, 1.0, 0.05, 26, 0.34, 4, 1.0, None, (0, -1))
    daun(m, 0.2, 0.55, 0, 0.7, 0.2, 22, 0.55, 5, 0.0, (196, 120, 150))
    return m


def pohon_surya(r):
    """Pohon surya: batang laminasi bercabang tiga menopang tajuk segi enam bersel surya; bawahnya bercahaya lembut. Tinggi 5,4 m."""
    m = Benda("md_pohon", r)
    m.warna = PUTIH
    m.bubut([(0.42, 0), (0.42, 0.06), (0.30, 0.16), (0.21, 0.40)], CAT, 20)
    m.warna = LAMINASI
    for i in range(6):
        a = i * math.pi / 3 + 0.2
        c, s_ = math.cos(a), math.sin(a)
        t = np.linspace(0, 1, 10 if r else 4)
        R_ = 0.13 + 1.55 * t ** 2.6
        y = 0.25 + 4.99 * t
        m.pipa(np.column_stack([R_ * c, y, R_ * s_]), 0.062 if r else 0.07, KAYU, 8 if r else 5)
    S = 0.98
    pusat = [(0, 0)] + [(S * math.sqrt(3) * math.cos(i * math.pi / 3 + 0.2), S * math.sqrt(3) * math.sin(i * math.pi / 3 + 0.2)) for i in range(6)]
    for j, (cx, cz) in enumerate(pusat):
        y = 5.10 + (0.16 if j == 0 else 0.0)
        A = [(cx + S * 0.955 * math.cos(k * math.pi / 3 + 0.2 + math.pi / 6), cz + S * 0.955 * math.sin(k * math.pi / 3 + 0.2 + math.pi / 6)) for k in range(6)]
        mir = lambda p: 0.10 * math.hypot(*p)                 # tajuk sedikit menengadah di tepi
        for k in range(6):
            a, b = A[k], A[(k + 1) % 6]
            ia, ib = [(cx + (q[0] - cx) * 0.93, cz + (q[1] - cz) * 0.93) for q in (a, b)]
            Y = lambda q, dy: y + mir(q) + dy
            m.warna = (16, 24, 46)
            m.segi([(cx, Y((cx, cz), 0.065), cz), (ib[0], Y(ib, 0.065), ib[1]), (ia[0], Y(ia, 0.065), ia[1])], KROM if r else CAT)
            m.warna = PUTIH
            m.segi([(a[0], Y(a, 0.07), a[1]), (ia[0], Y(ia, 0.07), ia[1]), (ib[0], Y(ib, 0.07), ib[1]), (b[0], Y(b, 0.07), b[1])], CAT)
            m.segi([(a[0], Y(a, 0), a[1]), (a[0], Y(a, 0.07), a[1]), (b[0], Y(b, 0.07), b[1]), (b[0], Y(b, 0), b[1])], CAT)
            m.segi([(a[0], Y(a, 0), a[1]), (b[0], Y(b, 0), b[1]), (ib[0], Y(ib, 0), ib[1]), (ia[0], Y(ia, 0), ia[1])], CAT)
            m.warna = (150, 132, 106)
            m.segi([(cx, Y((cx, cz), 0.0), cz), (ia[0], Y(ia, 0.0), ia[1]), (ib[0], Y(ib, 0.0), ib[1])], NYALA)
    m.warna = LAMINASI
    if r:
        for i in range(24):                                   # bangku melingkar
            a0, a1 = i * math.pi / 12, (i + 0.86) * math.pi / 12
            if i % 8 == 7:
                continue
            P = [(q * math.cos(a), 0.44, q * math.sin(a)) for q, a in ((0.62, a0), (0.62, a1), (1.10, a1), (1.10, a0))]
            m.segi(P, KAYU)
            m.segi([(p[0], 0.39, p[2]) for p in P[::-1]], KAYU)
            m.segi([(P[2][0], 0.39, P[2][2]), (P[3][0], 0.39, P[3][2]), P[3], P[2]][::-1], KAYU)
    else:
        m.bubut([(1.10, 0.39), (1.10, 0.44), (0.62, 0.44)], KAYU, 12)
    m.warna = PUTIH
    m.bubut([(0.60, 0.05), (0.80, 0.10), (0.90, 0.39)], CAT, 20)
    m.warna = HANGAT
    m.bubut([(0.92, 0.36), (0.92, 0.385)], NYALA, 20)
    return m


def pengisi(r):
    """Tiang pengisi daya mobil: bilah putih bersudut bulat, layar kecil, kabel."""
    m = Benda("md_pengisi", r)
    m.warna = GELAP
    lonjong(m, 0.26, 0.13, [(0.0, 0), (0.0, 0.06), (-0.02, 0.07)], TUANG, 20)
    m.warna = PUTIH
    lonjong(m, 0.20, 0.085, [(0.0, 0.06), (0.0, 1.48), (-0.03, 1.55), (-0.09, 1.58)], CAT, 24, pangkat=5)
    tutup_lonjong(m, 0.12, 0.01, 1.58, CAT, 24)
    m.warna = LAUT
    m.kotak(-0.13, 0.13, 1.36, 1.375, 0.083, 0.090, NYALA, 0, "z")
    m.warna = (24, 34, 40)
    m.kotak(-0.11, 0.11, 1.08, 1.32, 0.083, 0.089, KROM, 0, "z")
    m.warna = (70, 200, 190)
    if r:
        m.kotak(-0.08, 0.02, 1.24, 1.26, 0.089, 0.091, NYALA, 0, "z")
        m.kotak(-0.08, 0.07, 1.14, 1.19, 0.089, 0.091, NYALA, 0, "z")
        m.warna = (34, 36, 38)
        t = np.linspace(0, 1, 11)
        m.pipa(np.stack([0.21 + 0.10 * np.sin(math.pi * t), 1.0 - 0.75 * np.sin(math.pi * t) - 0.05 * t, 0.02 + 0.06 * t], 1), 0.014, KARET, 6)
    m.warna = (40, 44, 46)
    m.kotak(0.17, 0.24, 0.86, 1.04, -0.01, 0.09, CAT, 0.012, "")
    return m


def totem(r):
    """Penunjuk arah: bilah putih ramping 2,6 m, muka kaca gelap bercahaya, atap kecil berdaun."""
    m = Benda("md_totem", r)
    m.warna = PUTIH
    lonjong(m, 0.36, 0.10, [(0.0, 0), (0.0, 2.52), (-0.02, 2.58), (-0.06, 2.60)], CAT, 28, pangkat=6)
    tutup_lonjong(m, 0.31, 0.05, 2.60, CAT, 28, pangkat=6)
    for sg in (1, -1):
        m.di(yaw=0 if sg > 0 else math.pi)
        m.warna = (20, 30, 36)
        m.kotak(-0.27, 0.27, 0.90, 2.36, 0.095, 0.106, KROM, 0, "z")
        m.warna = (220, 236, 240)
        if r:
            for i, (t, w) in enumerate((("TRAM", 0.075), ("GARDEN ROOF", 0.045), ("LIBRARY", 0.045), ("PLAZA", 0.045))):
                padat(m, t, -0.02, 2.14 - i * 0.24, 0.107, w, (232, 240, 240), tebal=0.0)
            for i in range(3):
                m.kotak(-0.22, 0.22, 2.04 - i * 0.24, 2.044 - i * 0.24, 0.106, 0.108, NYALA, 0, "z")
        m.warna = LAUT
        m.kotak(-0.27, 0.27, 0.86, 0.872, 0.10, 0.108, NYALA, 0, "z")
    m.di()
    return m


def kios(r):
    """Kios kopi berdenah lonjong: dinding laminasi tegak, jendela lengkung, atap putih melayang bertanaman. Ukuran tapak mengikuti kios kota."""
    m = Benda("md_kios", r)
    a, b = 1.25, 0.85
    m.warna = GELAP
    lonjong(m, a, b, [(0.02, 0), (0.02, 0.10)], TUANG)
    m.warna = LAMINASI
    n = 44 if r else 12
    t = np.linspace(0, 2 * math.pi, n + 1)
    ex = np.sign(np.cos(t)) * np.abs(np.cos(t)) ** (2 / 3.2) * a
    ez = -np.sign(np.sin(t)) * np.abs(np.sin(t)) ** (2 / 3.2) * b
    for i in range(n):
        depan = ez[i] > b * 0.55 and ez[i + 1] > b * 0.55 or (ez[i] + ez[i + 1]) / 2 > b * 0.62
        for y0, y1, k in ((0.10, 1.02 if depan else 2.30, KAYU), *(((1.10, 2.10, KACA), (2.10, 2.30, KAYU)) if depan else ())):
            p, q = np.array([ex[i], 0, ez[i]]), np.array([ex[i + 1], 0, ez[i + 1]])
            c = (p + q) / 2
            luar = c / max(np.linalg.norm(c), 1e-6) * (0.018 if i % 2 and k == KAYU and r else 0.0)
            m.warna = LAMINASI if k == KAYU else (190, 200, 200)
            if k == KACA:                                     # bukaan: rak dan cahaya di dalam
                m.warna = (255, 214, 160)
                g = 0.72
                m.segi([(p[0] * g, y0, p[2] * g), (q[0] * g, y0, q[2] * g), (q[0] * g, y1, q[2] * g), (p[0] * g, y1, p[2] * g)], NYALA if i % 4 == 0 else KAYU)
                continue
            m.segi([p + luar + [0, y0, 0], q + luar + [0, y0, 0], q + luar + [0, y1, 0], p + luar + [0, y1, 0]], k)
    m.warna = PUTIH
    m.kotak(-1.02, 1.02, 1.02, 1.08, b * 0.60, b + 0.30, CAT, 0.02, "")
    lonjong(m, a + 0.32, b + 0.38, [(-0.30, 2.28), (-0.03, 2.32), (0.0, 2.38), (-0.02, 2.46), (-0.08, 2.50)], CAT)
    m.warna = (70, 56, 40)
    tutup_lonjong(m, a + 0.24, b + 0.30, 2.48, TUANG)
    m.warna = PUTIH
    tutup_lonjong(m, a + 0.02, b + 0.08, 2.285, CAT, bawah=True)
    m.warna = HANGAT
    lonjong(m, a + 0.10, b + 0.16, [(0.0, 2.262), (0.0, 2.29)], NYALA)
    daun(m, 0, 2.47, 0, 1.1, 0.75, 80, 0.34, 21)
    daun(m, 0, 2.50, 1.12, 1.1, 0.05, 30, 0.34, 22, 1.0, None, (0, 1))
    if r:
        rng = np.random.default_rng(3)
        for i in range(9):
            m.warna = [(240, 236, 226), (150, 60, 40), (60, 90, 80)][i % 3]
            m.bubut([(0.035, 0), (0.045, 0.10), (0.001, 0.10)], CAT, 9, (-0.8 + i * 0.2, 1.08, b + 0.05 + rng.uniform(-0.06, 0.1)))
    padat(m, "coffee", 0, 2.36, b + 0.385, 0.075, GELAP, tebal=0.004)
    return m


def kanopi(r):
    """Kanopi toko: selembar kaca bersel surya di bingkai putih tipis dengan garis cahaya. Lebar satuan 1 m, titik asal sama dengan kanopi kain kota."""
    m = Benda("md_kanopi", r)
    m.di((0, -0.46, 0))
    m.warna = PUTIH
    m.kotak(-0.505, 0.505, 0.30, 0.37, 1.20, 1.27, CAT, 0.015, "" if r else "Z")
    m.kotak(-0.505, 0.505, 0.34, 0.41, 0.0, 0.06, CAT, 0.01, "")
    for x in ((-0.49, -0.17, 0.17, 0.49) if r else (-0.49, 0.49)):
        m.kotak(x - 0.014, x + 0.014, 0.32, 0.37, 0.05, 1.21, CAT, 0, "")
    m.warna = (28, 40, 66)
    m.segi([(-0.49, 0.355, 1.20), (0.49, 0.355, 1.20), (0.49, 0.375, 0.05), (-0.49, 0.375, 0.05)], KROM)
    m.segi([(-0.49, 0.350, 0.05), (0.49, 0.350, 0.05), (0.49, 0.335, 1.20), (-0.49, 0.335, 1.20)], KACA)
    m.warna = HANGAT
    m.kotak(-0.50, 0.50, 0.295, 0.302, 1.22, 1.25, NYALA, 0, "")
    return m


def jembatan(r):
    """Jembatan taman 10 m: dek putih menipis di tengah, pagar kaca, tanaman menjuntai di kedua sisi. Panjang diskalakan sepanjang x."""
    m = Benda("md_jembatan", r)
    n = 24 if r else 8
    x = np.linspace(-5, 5, n + 1)
    y0 = -0.95 + 0.62 * np.cos(x / 5 * math.pi / 2)
    m.warna = PUTIH
    for i in range(n):
        a, b = x[i], x[i + 1]
        for sg in (1, -1):
            z = sg * 1.5
            p = [(a, y0[i], z * 0.86), (b, y0[i + 1], z * 0.86), (b, 0.0, z), (a, 0.0, z)]
            m.segi(p if sg > 0 else p[::-1], CAT)
            q = [(a, 0.0, z), (b, 0.0, z), (b, 0.42, z), (a, 0.42, z)]
            m.segi(q if sg > 0 else q[::-1], CAT)
            q = [(a, 0.42, z), (b, 0.42, z), (b, 0.42, z - sg * 0.42), (a, 0.42, z - sg * 0.42)]
            m.warna = (66, 50, 36)
            m.segi(q if sg > 0 else q[::-1], TUANG)
            m.warna = PUTIH
        m.segi([(a, y0[i], -1.29), (b, y0[i + 1], -1.29), (b, y0[i + 1], 1.29), (a, y0[i], 1.29)], CAT)
        m.warna = HANGAT
        if i % 2 == 0:
            m.segi([(a, y0[i] - 0.004, -0.03), (b, y0[i + 1] - 0.004, -0.03), (b, y0[i + 1] - 0.004, 0.03), (a, y0[i] - 0.004, 0.03)], NYALA)
        m.warna = PUTIH
    m.warna = LAMINASI
    m.segi([(-5, 0.12, 1.1), (5, 0.12, 1.1), (5, 0.12, -1.1), (-5, 0.12, -1.1)], KAYU)
    for sg in (1, -1):
        m.warna = PUTIH
        m.kotak(-5, 5, 1.22, 1.27, sg * 1.06 - 0.03, sg * 1.06 + 0.03, KROM, 0.01, "xX")
        for i in range(11 if r else 5):
            c = -4.95 + 9.9 * i / (10 if r else 4)
            m.kotak(c - 0.02, c + 0.02, 0.12, 1.22, sg * 1.06 - 0.02, sg * 1.06 + 0.02, KROM, 0, "yY")
        for i in range(9):
            daun(m, -4.4 + i * 1.1, 0.41, sg * 1.30, 0.6, 0.14, 16, 0.55, 40 + i + 20 * (sg > 0))
            daun(m, -4.4 + i * 1.1, 0.42, sg * 1.50, 0.6, 0.02, 11, 0.75, 90 + i + 20 * (sg > 0), 1.0, None, (0, sg))
    return m


def turbin(r):
    """Turbin angin tegak di atap: tiga bilah heliks putih, 4,6 m."""
    m = Benda("md_turbin", r)
    m.warna = ABU
    m.bubut([(0.30, 0), (0.30, 0.10), (0.07, 0.22), (0.055, 4.6), (0.001, 4.66)], CAT, 12)
    n = 16 if r else 6
    for b in range(3):
        t = np.linspace(0, 1, n)
        a = b * 2.094 + t * 1.9
        R_ = 0.95 * np.sin(math.pi * (0.10 + 0.80 * t)) ** 0.45
        P, Q = [], []
        for s_, o in ((-0.13, P), (0.13, Q)):
            o += [(q * math.cos(c + s_), 1.1 + 3.3 * u, q * math.sin(c + s_)) for q, c, u in zip(R_, a, t)]
        G = np.array([P, Q])
        m.warna = PUTIH
        m.grid(G, CAT)
        m.grid(G, CAT, balik=True)
        for i in (n // 5, n - 1 - n // 5):
            m.batang((0, G[0][i][1], 0), tuple((G[0][i] + G[1][i]) / 2), 0.02, CAT, 6)
    m.warna = (255, 60, 40)
    m.bubut([(0.03, 4.64), (0.03, 4.70), (0.001, 4.72)], NYALA, 6)
    return m


def surya(r):
    """Deret panel surya atap 6 x 3 m, tiga baris miring, rumput di antaranya."""
    m = Benda("md_surya", r)
    for j in range(3):
        z = -1.15 + j * 1.15
        for i in range(4 if r else 1):
            a, b = (-2.95 + i * 1.5, -1.50 + i * 1.5) if r else (-2.95, 3.0)
            m.warna = (14, 22, 44)
            m.segi([(a, 0.25, z + 0.42), (b, 0.25, z + 0.42), (b, 0.72, z - 0.42), (a, 0.72, z - 0.42)], KROM)
            m.warna = PUTIH
            m.segi([(b, 0.22, z + 0.42), (a, 0.22, z + 0.42), (a, 0.69, z - 0.42), (b, 0.69, z - 0.42)], CAT)
            m.segi([(a, 0.21, z + 0.43), (b, 0.21, z + 0.43), (b, 0.25, z + 0.42), (a, 0.25, z + 0.42)], CAT)
        m.warna = ABU
        for x in (-2.7, 0, 2.7):
            m.kotak(x - 0.025, x + 0.025, 0, 0.68, z - 0.40, z - 0.35, BAJA, 0, "yY")
            m.kotak(x - 0.025, x + 0.025, 0, 0.24, z + 0.32, z + 0.37, BAJA, 0, "yY")
        daun(m, 0, 0.0, z + 0.56, 2.8, 0.10, 46, 0.24, 60 + j, 0.0, (128, 146, 74))
    return m


def rumah_kaca(r):
    """Rumah kaca atap 6 x 3,4 m beratap lengkung: rusuk putih, kaca, bedeng sayur, cahaya tumbuh merah muda lembut."""
    m = Benda("md_kaca", r)
    n = 14 if r else 6
    t = np.linspace(0, math.pi, n + 1)
    P = [(1.7 * math.cos(a), 1.0 + 1.55 * math.sin(a) ** 0.85) for a in t]
    P = [(1.7, 0.0)] + P + [(-1.7, 0.0)]
    m.warna = (200, 220, 214)
    for (a, y), (b, y2) in zip(P[:-1], P[1:]):
        m.segi([(3, y, a), (3, y2, b), (-3, y2, b), (-3, y, a)][::-1], KACA)
    for sg in (1, -1):
        for (a, y), (b, y2) in zip(P[1:-2], P[2:-1]):
            q = [(sg * 3, 0, a), (sg * 3, 0, b), (sg * 3, y2, b), (sg * 3, y, a)]
            m.segi(q if sg > 0 else q[::-1], KACA)
            m.segi(q[::-1] if sg > 0 else q, KACA)
    m.warna = PUTIH
    for x in np.linspace(-3, 3, 7 if r else 3):
        m.pipa(np.array([(x, y, z) for z, y in P]), 0.035, CAT, 6 if r else 4)
    m.kotak(-3.05, 3.05, 0, 0.22, 1.66, 1.76, CAT, 0.01, "")
    m.kotak(-3.05, 3.05, 0, 0.22, -1.76, -1.66, CAT, 0.01, "")
    for j, z in enumerate((-1.0, 0.0, 1.0)):
        m.warna = LAMINASI
        m.kotak(-2.7, 2.7, 0, 0.55, z - 0.28, z + 0.28, KAYU, 0, "y")
        daun(m, 0, 0.54, z, 2.6, 0.2, 60, 0.42, 70 + j)
        m.warna = (255, 196, 210)
        m.kotak(-2.7, 2.7, 2.0, 2.03, z - 0.04, z + 0.04, NYALA, 0, "")
    return m


def taman_atap(r):
    """Bedeng atap 5 x 3 m bertepi bulat dengan pohon kecil berdaun jarang dan rumput tinggi."""
    m = Benda("md_taman", r)
    m.warna = PUTIH
    lonjong(m, 2.5, 1.5, [(0.0, 0), (0.0, 0.40), (-0.05, 0.46), (-0.14, 0.44), (-0.14, 0.34)], CAT, 36, pangkat=3.2)
    m.warna = (74, 58, 40)
    tutup_lonjong(m, 2.36, 1.36, 0.36, TUANG, 36, pangkat=3.2)
    daun(m, 0, 0.35, 0, 2.0, 1.0, 150, 0.62, 31)
    daun(m, 0, 0.35, 0, 2.0, 1.0, 50, 0.9, 32, 0.0, (176, 160, 100))
    for j, (x, z, h) in enumerate(((-1.1, 0.2, 2.6), (0.9, -0.3, 3.2))):
        m.warna = (112, 96, 80)
        for k in range(4):
            a = k * 1.57 + j
            m.pipa(np.array([(x, 0.3, z), (x + 0.12 * math.cos(a), h * 0.5, z + 0.12 * math.sin(a)), (x + 0.55 * math.cos(a), h * 0.92, z + 0.55 * math.sin(a))]), 0.035, KAYU, 5)
        for k in range(7):
            a = k * 0.9
            q = 0.55 if k else 0
            daun(m, x + q * math.cos(a), h * (0.86 + 0.12 * math.sin(k * 2.1)), z + q * math.sin(a), 0.42, 0.42, 46, 0.36, 200 + j * 10 + k, 0.35)
    return m


def drone(r):
    """Wahana barang senyap: cakram putih pipih dengan cincin baling di dalam dan garis cahaya di lingkarnya."""
    m = Benda("md_drone", r)
    m.warna = PUTIH
    m.bubut([(0.001, -0.10), (0.30, -0.10), (0.46, -0.04), (0.80, 0.0), (0.92, 0.06), (0.92, 0.10), (0.80, 0.15), (0.42, 0.20), (0.22, 0.27), (0.001, 0.29)], CAT, 32)
    m.warna = LAUT
    m.bubut([(0.925, 0.065), (0.93, 0.08), (0.925, 0.095)], NYALA, 32)
    m.warna = GELAP
    for i in range(4):
        a = i * math.pi / 2 + 0.785
        m.bubut([(0.17, 0.0), (0.17, 0.006), (0.001, 0.006)], CAT, 14, (0.62 * math.cos(a), 0.155, 0.62 * math.sin(a)))
    m.warna = LAMINASI
    m.kotak(-0.22, 0.22, -0.42, -0.10, -0.22, 0.22, CAT, 0.04, "Y")
    m.warna = HANGAT
    m.bubut([(0.001, -0.105), (0.10, -0.105)], NYALA, 12, (0.34, 0, 0))
    return m


JALAN = [lampu, bangku, pohon_surya, pengisi, totem, kios, kanopi, jembatan]
ATAP = [turbin, surya, rumah_kaca, taman_atap]
DAFTAR = NAMA + GANTUNG + JALAN + ATAP + [drone]
BERTANAH = ("md_lampu", "md_bangku", "md_pohon", "md_pengisi", "md_totem", "md_kios", "md_turbin", "md_surya", "md_kaca", "md_taman")


def panggang(m, nr=64, tanah=True):
    m.gali = False
    return kc._pg(m, nr, m.nama in BERTANAH)


if __name__ == "__main__":
    benda.panggang = panggang
    pilih = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    benda.simpan(sys.argv[1], "KawasanModern", [f for f in DAFTAR if not pilih or f.__name__ in pilih], 32)
