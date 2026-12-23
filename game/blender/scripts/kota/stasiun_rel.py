"""Stasiun dan lintasan rel: Ekspres Skyway (3 stasiun, tiang, balok, tabung kaca) dan Lingkar Nol-G (2 stasiun, balok keliling). Ukuran dari docs/app/inventaris/copper7.md bagian 3.

python -I stasiun_rel.py <folder> [stasiun_ekspres stasiun_lingkar rel_ekspres rel_lingkar]     Angkutan_<nama>.glb
Kerangka stasiun: u = x melintang dari sumbu rel (+ = sisi peron), y = atas dari tanah, v = z sepanjang rel. Stasiun Lingkar diputar 90 derajat: x = searah putaran, z = -u.
COLOR = (akar warna linear, bahan perabot.gdshader x 16 / 255), UV = (AO, keterbukaan).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np

from angkutan import Kd, tulis

CAT, BAJA, TUANG, KAYU, BETON, KARET, KACA, NYALA, KAIN, KROM, CATMOBIL, GRANIT = range(12)
PI = math.pi
BT, BJ, GL, KN, KY, GR, GG, AL = (194, 190, 181), (150, 156, 164), (44, 48, 54), (217, 180, 44), (164, 116, 74), (176, 172, 164), (104, 104, 106), (188, 192, 198)


class Tempat:
    """Sepasang mesh (padat, kaca) dengan putaran yang sama."""

    def __init__(s, r, yaw=0.0):
        s.m, s.g, s.r = Kd("badan" if r else "jauh", r), Kd("kaca", r), r
        s.yaw = yaw
        s.pusat()

    def pusat(s, o=(0, 0, 0), putar=0.0):
        c, q = math.cos(s.yaw), math.sin(s.yaw)
        o = (c * o[0] + q * o[2], o[1], -q * o[0] + c * o[2])
        for x in (s.m, s.g):
            x.di(o, s.yaw + putar)

    def kot(s, w, k, x0, x1, y0, y1, z0, z1, b=0.0, tanpa=""):
        s.m.warna = w
        s.m.kotak(min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), k, b, tanpa)

    def pipa(s, w, J, r, k=BAJA, n=10, tutup=False):
        s.m.warna = w
        s.m.pipa(J, r, k, n, tutup)

    def kaca(s, *P):
        s.g.warna = (150, 165, 172)
        s.g.segi(P, 0)


def busur(ua, ub, naik, yb, n):
    a = np.linspace(PI, 0, n + 1)
    c, h = (ua + ub) / 2, (ub - ua) / 2
    return np.stack([c + h * np.cos(a), yb + naik * np.sin(a)], 1)


def busur_y(ua, ub, naik, yb, u):
    q = (u - (ua + ub) / 2) / ((ub - ua) / 2)
    return yb + naik * math.sqrt(max(0.0, 1 - q * q))


def bangku(t, u, y, v, putar, pj=1.8):
    """Bangku rangka baja dan bilah kayu, menghadap -u bila putar 0."""
    t.pusat((u, y, v), putar)
    for e in (-1, 0, 1):
        z = e * (pj / 2 - 0.14)
        t.kot(GL, CAT, -0.24, 0.26, 0.0, 0.012, z - 0.035, z + 0.035, 0.004)
        t.pipa(GL, [(-0.18, 0.01, z), (-0.16, 0.40, z), (0.10, 0.40, z), (0.21, 0.44, z), (0.30, 0.86, z)], 0.017, CAT, 8, True)
        t.pipa(GL, [(0.20, 0.01, z), (0.10, 0.40, z)], 0.015, CAT, 8, True)
    for i in range(5):
        x = -0.19 + i * 0.090
        t.kot(KY, KAYU, x - 0.038, x + 0.038, 0.418, 0.446, -pj / 2, pj / 2, 0.006)
    for i in range(3):
        t.m.warna = KY
        x, yy = 0.235 + i * 0.033, 0.56 + i * 0.125
        t.m.kotak(x - 0.014, x + 0.014, yy - 0.048, yy + 0.048, -pj / 2, pj / 2, KAYU, 0.006, "")
    t.pusat()


def tempat_sampah(t, u, y, v):
    m = t.m
    for i, (w, z) in enumerate(((BJ, -0.24), ((70, 96, 84), 0.24))):
        m.warna = w
        m.bubut([(0.0, y), (0.19, y), (0.19, y + 0.04), (0.20, y + 0.06), (0.20, y + 0.78), (0.185, y + 0.80)], BAJA, 24, (u, 0, v + z))
        m.warna = GL
        m.bubut([(0.185, y + 0.80), (0.21, y + 0.81), (0.21, y + 0.86), (0.19, y + 0.90), (0.09, y + 0.92), (0.085, y + 0.90), (0.0, y + 0.86)], CAT, 24, (u, 0, v + z))


def lift(t, u, v, pf, yr):
    """Menara kaca lift dari tanah ke peron: tiang sudut, sabuk tiap 3 m, rel pemandu, pintu bawah (+u) dan pintu atas (-u)."""
    h = 1.3
    atas = yr + 0.45
    for a in (-1, 1):
        for b in (-1, 1):
            t.kot(GL, CAT, u + a * h - 0.09, u + a * h + 0.09, -0.4, atas, v + b * h - 0.09, v + b * h + 0.09, 0.02)
            if t.r:
                t.pipa(AL, [(u + a * (h + 0.10), 0.1, v + b * (h - 0.16)), (u + a * (h + 0.10), atas - 0.2, v + b * (h - 0.16))], 0.022, BAJA, 8)
    n = int(round((atas - 2.9) / 2.6))
    ys = [2.62] + [2.62 + (atas - 2.72) * i / n for i in range(1, n + 1)]
    for y in ys:
        for q in ((u - h, u + h, v - h - 0.05, v - h + 0.05), (u - h, u + h, v + h - 0.05, v + h + 0.05), (u - h - 0.05, u - h + 0.05, v - h, v + h), (u + h - 0.05, u + h + 0.05, v - h, v + h)):
            t.kot(GL, CAT, q[0], q[1], y - 0.06, y + 0.06, q[2], q[3], 0.01)
    lapis = [0.02] + ys
    for y0, y1 in zip(lapis[:-1], lapis[1:]):
        y0, y1 = y0 + 0.06, y1 - 0.06
        for b in (-1, 1):
            z = v + b * h
            t.kaca((u - h, y0, z), (u + h, y0, z), (u + h, y1, z), (u - h, y1, z))
        for a in (-1, 1):
            x = u + a * h
            if a > 0 and y0 < 0.5 or a < 0 and y0 < pf + 0.5 and y1 > pf + 0.5:
                continue
            t.kaca((x, y0, v - h), (x, y0, v + h), (x, y1, v + h), (x, y1, v - h))
    t.kot(GL, CAT, u - 1.48, u + 1.48, atas, atas + 0.30, v - 1.48, v + 1.48, 0.05)
    t.kot(BJ, BAJA, u - 0.8, u + 0.8, atas + 0.30, atas + 0.62, v - 0.6, v + 0.6, 0.04)
    t.kot((150, 150, 146), GRANIT, u - 1.6, u + 2.3, -0.3, 0.02, v - 1.7, v + 1.7, 0.01)
    if t.r:
        for a, y in ((1, 0.02), (-1, pf)):                                    # kusen pintu, ambang baja, dan panel panggil
            x = u + a * (h + 0.06)
            for b in (-1, 1):
                t.kot(BJ, BAJA, x - 0.07, x + 0.07, y, y + 2.35, v + b * 0.72 - 0.05, v + b * 0.72 + 0.05, 0.01)
            t.kot(BJ, BAJA, x - 0.07, x + 0.07, y + 2.25, y + 2.55, v - 0.77, v + 0.77, 0.012)
            t.kot(AL, BAJA, x - 0.12, x + 0.12, y - 0.01, y + 0.012, v - 0.72, v + 0.72, 0.003)
            t.kot(AL, BAJA, x + a * 0.06, x + a * 0.09, y + 0.95, y + 1.25, v + 0.95, v + 1.07, 0.008)
            t.kot((255, 226, 170), NYALA, x + a * 0.088, x + a * 0.096, y + 1.08, y + 1.12, v + 0.99, v + 1.03, 0.0)
        for i in range(1, 9):
            t.kot(BJ, BAJA, u - 0.05, u + 0.05, i * pf / 9, i * pf / 9 + 0.08, v - h + 0.02, v - h + 0.14, 0.01)
        for b in (-0.5, 0.5):                                                  # rel pemandu T
            t.kot(AL, BAJA, u + b - 0.012, u + b + 0.012, 0.05, atas - 0.1, v - h + 0.08, v - h + 0.17, 0.002)
        t.kot((255, 240, 210), NYALA, u - 0.7, u + 0.7, atas - 0.05, atas - 0.02, v - 0.08, v + 0.08, 0)


def aula(t, P):
    """Peron dalam aula kaca. P: ua ub tepi (u dalam peron) up (u luar peron) pj pf hb naik tinggi pintu lift tiang bangku papan."""
    r, H = t.r, P["pj"] / 2
    pf, ua, ub, yr = P["pf"], P["ua"], P["ub"], P["pf"] + P["tinggi"]
    L = P["peron"] / 2
    # ---------- lantai peron ----------
    t.kot(BT, BETON, P["tepi"], P["up"], pf - P["tebal"], pf - 0.03, -L, L, 0.02)
    bt = max(1, int(round(2 * L / (1.2 if r else 12.0))))
    dz = 2 * L / bt
    ubin = [(P["tepi"] + 0.72, 1.18), (P["tepi"] + 0.72 + 1.2, 1.18), (P["tepi"] + 0.72 + 2.4, P["up"] - P["tepi"] - 3.14)] if r else [(P["tepi"] + 0.72, P["up"] - P["tepi"] - 0.72)]
    rng = np.random.default_rng(3)
    for i in range(bt):
        for a, w in ubin:
            c = tuple(int(q * f) for q, f in zip(GR, [0.93 + 0.12 * rng.random()] * 3))
            z0 = -L + i * dz
            t.kot(c, GRANIT, a, a + w, pf - 0.03, pf, z0 + 0.006, z0 + dz - 0.006, 0.003 if r else 0, "y")
    t.kot(GG, GRANIT, P["tepi"] + 0.34, P["tepi"] + 0.72, pf - 0.03, pf + 0.001, -L, L, 0.002, "y")
    t.kot(KN, CAT, P["tepi"] + 0.04, P["tepi"] + 0.32, pf - 0.03, pf + 0.002, -L, L, 0.002, "y")
    if r:
        for i in range(5):                                                     # alur ubin pemandu
            x = P["tepi"] + 0.08 + i * 0.05
            t.kot((228, 192, 60), CAT, x - 0.011, x + 0.011, pf, pf + 0.007, -L, L, 0.003, "y")
    t.kot((196, 226, 255), NYALA, P["tepi"] + 0.0, P["tepi"] + 0.03, pf - 0.02, pf + 0.004, -L, L, 0, "y")
    t.kot(GL, KARET, P["tepi"] - 0.10, P["tepi"], pf - 0.16, pf - 0.05, -L, L, 0.02)
    # ---------- balok dan tiang beton ----------
    t.kot(BT, BETON, ub - 0.40, ub + 0.25, pf - 0.80, pf, -H - 0.2, H + 0.2, 0.03)
    for v in P["tiang"]:
        uu = P["utiang"]
        t.m.warna = BT
        for x0, x1, y0, y1, z0, z1, b in ((P["tepi"] - 0.05, P["up"] + 0.05, pf - P["tebal"] - 0.34, pf - P["tebal"], -0.34, 0.34, 0.05), (uu - 0.45, uu + 0.45, 0.30, pf - P["tebal"] - 0.30, -0.45, 0.45, 0.09), (uu - 0.62, uu + 0.62, pf - P["tebal"] - 0.85, pf - P["tebal"] - 0.30, -0.55, 0.55, 0.10), (uu - 0.9, uu + 0.9, -0.3, 0.32, -0.9, 0.9, 0.08)):
            t.m.kotak(x0, x1, y0, y1, v + z0, v + z1, BETON, b, "")
        if P["silang"]:
            t.m.kotak(-1.0, 6.6, P["hb"] - 1.75, P["hb"] - 1.10, v - 0.45, v + 0.45, BETON, 0.07, "")
        if r:
            t.pipa(BJ, [(uu + 0.50, 0.3, v + 0.25), (uu + 0.50, pf - P["tebal"] - 0.9, v + 0.25)], 0.045, BAJA, 10)       # talang
            for y in np.arange(1.5, pf - 1.5, 2.4):
                t.kot(BJ, BAJA, uu + 0.44, uu + 0.56, y, y + 0.04, v + 0.19, v + 0.31, 0.004)
    # ---------- rangka aula ----------
    kr = P["rusuk"]
    n = 20 if r else 8
    B = busur(ua, ub, P["naik"], yr + 0.1, n)
    kaki = P["hb"] - 1.1 if P["silang"] else pf - 0.45
    for v in kr:
        t.pipa(BJ, [(x, y, v) for x, y in B], 0.105, BAJA, 10)
        for x, y0 in ((ub, pf), (ua, kaki)):
            t.pipa(BJ, [(x, y0, v), (x, yr + 0.1, v)], [0.15, 0.115], BAJA, 14)
            if r:
                t.m.warna = GL
                t.m.bubut([(0.27, y0), (0.27, y0 + 0.03), (0.20, y0 + 0.035), (0.19, y0 + 0.16), (0.15, y0 + 0.17)], TUANG, 24, (x, 0, v))
                for k in range(6):
                    a = k * PI / 3
                    t.m.warna = AL
                    t.m.bubut([(0.018, y0 + 0.03), (0.018, y0 + 0.055), (0, y0 + 0.058)], BAJA, 6, (x + 0.235 * math.cos(a), 0, v + 0.235 * math.sin(a)))
                t.pipa(BJ, [(x, yr - 0.75, v), (x + (0.62 if x < 0 else -0.62), busur_y(ua, ub, P["naik"], yr + 0.1, x + (0.62 if x < 0 else -0.62)) - 0.08, v)], 0.05, BAJA, 8)
        if r and len(kr) > 1:                                                  # batang tarik mendatar
            t.pipa(AL, [(ua + 0.1, yr + 0.02, v), (ub - 0.1, yr + 0.02, v)], 0.018, BAJA, 6)
    for x in (ua, ub):
        t.kot(GL, CAT, x - 0.13, x + 0.13, yr - 0.18, yr + 0.17, -H - 0.2, H + 0.2, 0.03)
        t.kot(BJ, BAJA, x - 0.20, x + 0.20, yr + 0.17, yr + 0.20, -H - 0.25, H + 0.25, 0.005)
    if r:
        for i in range(2, n - 1, 2):                                           # gording sepanjang aula
            x, y = B[i]
            t.pipa(BJ, [(x, y + 0.075, -H), (x, y + 0.075, H)], 0.036, BAJA, 8)
        m2 = int(round(2 * H / 2.2))
        for k in range(m2 + 1):                                                # rusuk halus pemegang lembar kaca
            v = -H + 2 * H * k / m2
            if min(abs(v - q) for q in kr) < 0.3:
                continue
            t.pipa(GL, [(x, y + 0.115, v) for x, y in B[::2]], 0.02, CAT, 6)
    for k in range(len(B) - 1):
        (x0, y0), (x1, y1) = B[k], B[k + 1]
        nn = lambda x, y: np.array([(x - (ua + ub) / 2) / ((ub - ua) / 2) ** 2, max(y - yr - 0.1, 0) / P["naik"] ** 2, 0]) + [0, 1e-6, 0]
        N = np.array([nn(x0, y0), nn(x0, y0), nn(x1, y1), nn(x1, y1)])
        N /= np.linalg.norm(N, axis=1, keepdims=True)
        t.g.warna = (150, 165, 172)
        t.g.segi([(x0, y0 + 0.12, H), (x1, y1 + 0.12, H), (x1, y1 + 0.12, -H), (x0, y0 + 0.12, -H)][::1], 0, N[[0, 2, 2, 0]])
    # ---------- dinding kaca sisi ----------
    lu, lv = P["lift"]
    for x, yb in ((ub, pf), (ua, kaki)):
        m2 = int(round(2 * H / 2.2))
        for k in range(m2):
            v0, v1 = -H + 2 * H * k / m2, -H + 2 * H * (k + 1) / m2
            buka = x == ub and v0 < lv + 0.75 and v1 > lv - 0.75
            y0 = yb + 0.12 if not buka else pf + 2.45
            t.kaca((x, y0, v0 + 0.03), (x, y0, v1 - 0.03), (x, yr - 0.18, v1 - 0.03), (x, yr - 0.18, v0 + 0.03))
            if r:
                t.kot(GL, CAT, x - 0.03, x + 0.03, yb + 0.10 if not (x == ub and abs(v0 - lv) < 0.75) else pf + 2.45, yr - 0.15, v0 - 0.025, v0 + 0.025, 0.004)
        for y in (yb + 0.06, pf + 2.42):
            for a, b in (((-H, lv - 1.1), (lv + 1.1, H)) if x == ub else ((-H, H),)):
                t.kot(GL, CAT, x - 0.04, x + 0.04, y - 0.05, y + 0.05, a, b, 0.006)
        if x == ub and r:                                                      # pegangan di dinding luar
            for a, b in ((-H + 0.4, lv - 1.4), (lv + 1.4, H - 0.4)):
                t.pipa(AL, [(x - 0.12, pf + 0.95, a), (x - 0.12, pf + 0.95, b)], 0.022, BAJA, 8, True)
    # ---------- dinding pintu peron ----------
    up = P["tepi"] + 0.30
    tepi = [-L] + [q for d in P["pintu"] for q in (d - 0.85, d + 0.85)] + [L]
    for k in range(0, len(tepi), 2):
        a, b = tepi[k], tepi[k + 1]
        n2 = max(1, int(round((b - a) / 2.0)))
        for i in range(n2):
            v0, v1 = a + (b - a) * i / n2, a + (b - a) * (i + 1) / n2
            t.kaca((up, pf + 0.10, v0 + 0.03), (up, pf + 0.10, v1 - 0.03), (up, pf + 2.18, v1 - 0.03), (up, pf + 2.18, v0 + 0.03))
            if r:
                t.kot(AL, BAJA, up - 0.035, up + 0.035, pf, pf + 2.2, v1 - 0.03, v1 + 0.03, 0.006)
                t.kaca((up + 0.001, pf + 1.32, v0 + 0.03), (up + 0.001, pf + 1.32, v1 - 0.03), (up + 0.001, pf + 1.40, v1 - 0.03), (up + 0.001, pf + 1.40, v0 + 0.03))
        t.kot(AL, BAJA, up - 0.05, up + 0.05, pf, pf + 0.12, a, b, 0.008)
    for d in P["pintu"]:
        for e in (-1, 1):
            t.kot(GL, CAT, up - 0.07, up + 0.07, pf, pf + 2.2, d + e * 0.85 - 0.06, d + e * 0.85 + 0.06, 0.012)
        t.kot(AL, BAJA, up - 0.10, up + 0.06, pf - 0.005, pf + 0.008, d - 0.80, d + 0.80, 0.002)
        if r:
            t.kot((255, 238, 205), NYALA, up + 0.105, up + 0.112, pf + 2.26, pf + 2.29, d - 0.80, d + 0.80, 0)
            t.kot(KN, CAT, up + 0.32, up + 0.36, pf, pf + 0.003, d - 1.0, d + 1.0, 0, "y")                                      # garis antre
            for e in (-1, 1):
                t.kot((240, 240, 236), CAT, up + 0.45, up + 1.15, pf, pf + 0.003, d + e * 0.98 - 0.05, d + e * 0.98 + 0.05, 0, "y")
    t.kot(GL, CAT, up - 0.11, up + 0.11, pf + 2.20, pf + 2.52, -L, L, 0.03)
    t.kot(BJ, BAJA, up - 0.13, up + 0.13, pf + 2.52, pf + 2.55, -L, L, 0.005)
    # ---------- lampu, papan, perabot ----------
    for x in P["ulampu"]:
        y = busur_y(ua, ub, P["naik"], yr + 0.1, x) - 0.24
        t.kot(BJ, BAJA, x - 0.11, x + 0.11, y, y + 0.09, -L + 1, L - 1, 0.012)
        t.kot((255, 240, 212), NYALA, x - 0.075, x + 0.075, y - 0.012, y + 0.002, -L + 1.1, L - 1.1, 0, "Y")
    for v in P["papan"]:
        x, y = P["upapan"], pf + 3.0
        t.kot(GL, CAT, x - 1.25, x + 1.25, y - 0.31, y + 0.31, v - 0.08, v + 0.08, 0.025)
        for e in (-1, 1):
            t.kot((8, 20, 28), KACA, x - 1.19, x + 1.19, y - 0.26, y + 0.26, v + e * 0.081 - 0.002, v + e * 0.081 + 0.002, 0)
            t.pipa(BJ, [(x + e, y + 0.3, v), (x + e, busur_y(ua, ub, P["naik"], yr + 0.1, x + e) - 0.05, v)], 0.018, BAJA, 8)
    if r:
        for u, v, a, pj in P["bangku"]:
            bangku(t, u, pf, v, a, pj)
        for u, v in P["sampah"]:
            tempat_sampah(t, u, pf, v)
        for u, v in P["pelat"]:                                                # pelat peta rute berdiri
            t.kot(GL, CAT, u - 0.05, u + 0.05, pf, pf + 2.0, v - 0.45, v + 0.45, 0.02)
            t.kot((228, 232, 232), CAT, u - 0.056, u - 0.049, pf + 0.75, pf + 1.85, v - 0.38, v + 0.38, 0.002)
            t.kot((255, 240, 212), NYALA, u - 0.054, u - 0.048, pf + 1.88, pf + 1.91, v - 0.38, v + 0.38, 0)
        for v in P["kamera"]:                                                  # kamera pengawas dan pengeras suara
            t.m.warna = (232, 233, 232)
            t.m.bubut([(0.0, yr - 0.34), (0.05, yr - 0.31), (0.055, yr - 0.24), (0.03, yr - 0.20), (0.03, yr - 0.16)], CAT, 16, (ub - 0.3, 0, v))
            t.kot((52, 56, 60), CAT, ub - 0.30, ub - 0.13, yr - 0.62, yr - 0.44, v + 0.6, v + 0.86, 0.02)
    # ---------- ujung aula ----------
    for e in (-1, 1):
        v = e * H
        if P["gerbang"]:                                                       # cincin gerbang kedap di mulut tabung
            a = np.linspace(0, 2 * PI, 41 if r else 17)
            for rr, tb, w in ((2.88, 0.20, GL), (2.70, 0.10, BJ)):
                t.pipa(w, [(rr * math.cos(q), 13.8 + rr * math.sin(q), v) for q in a], tb, CAT, 8)
            t.kot(GL, CAT, ua, ub, yr - 0.5, yr - 0.1, v - 0.14, v + 0.14, 0.03)
            t.kot((56, 60, 66), CAT, -0.42, 0.42, 16.92, 17.22, v - e * 0.32 - 0.05, v - e * 0.32 + 0.05, 0.02)
            x0 = 3.05
        else:
            t.kot(GL, CAT, ua, ub, yr - 0.18, yr + 0.05, v - 0.10, v + 0.10, 0.02)
            x0 = P["tepi"] + 0.3
        for k in range(4 if r else 1):
            n3 = 4 if r else 1
            a, b = x0 + (ub - x0) * k / n3, x0 + (ub - x0) * (k + 1) / n3
            t.kaca((a + 0.03, pf + 0.1, v), (b - 0.03, pf + 0.1, v), (b - 0.03, yr - 0.5, v), (a + 0.03, yr - 0.5, v))
            if r:
                t.kot(GL, CAT, a - 0.03, a + 0.03, pf, yr - 0.4, v - 0.04, v + 0.04, 0.005)
        t.kot(GL, CAT, x0, ub, pf, pf + 0.12, v - 0.06, v + 0.06, 0.01)
        q = [((B[0][0] + B[-1][0]) / 2, yr + 0.1, v)] + [(x, y, v) for x, y in B]
        t.g.warna = (150, 165, 172)
        for i in range(1, len(q) - 1):
            t.g.segi([q[0], q[i], q[i + 1]], 0)
        if r:
            for x in np.linspace(ua, ub, 8)[1:-1]:
                t.pipa(GL, [(x, yr + 0.1, v), (x, busur_y(ua, ub, P["naik"], yr + 0.1, x), v)], 0.03, CAT, 6)
    # ---------- lift dan layar pilih tujuan ----------
    lift(t, lu, lv, pf, yr)
    t.kot(BT, BETON, ub - 0.1, lu - 1.25, pf - 0.30, pf - 0.03, lv - 1.1, lv + 1.1, 0.02)
    t.kot(GR, GRANIT, ub - 0.1, lu - 1.25, pf - 0.03, pf, lv - 1.05, lv + 1.05, 0.004)
    ku, kv = lu + 2.4, lv + P["kios"]
    t.kot(GL, CAT, ku - 0.16, ku + 0.16, 0.0, 0.05, kv - 0.30, kv + 0.30, 0.01)
    t.kot((58, 63, 70), CAT, ku - 0.07, ku + 0.07, 0.05, 1.52, kv - 0.25, kv + 0.25, 0.025)
    t.kot((10, 26, 36), KACA, ku - 0.075, ku - 0.066, 0.72, 1.44, kv - 0.21, kv + 0.21, 0)


EKSPRES = dict(ua=-2.4, ub=6.9, tepi=1.65, up=6.5, pj=88.0, peron=86.0, pf=12.45, tebal=0.5, hb=12.0, naik=1.8, tinggi=4.6, silang=True, gerbang=True, pintu=[-32, -20, -6, 6, 20, 32], lift=(8.2, 30.0), utiang=5.6,
               tiang=[k * 13 for k in range(-3, 4)], rusuk=[k * 11 for k in range(-4, 5)], ulampu=(0.0, 4.2), papan=(-15, 15), upapan=4.0, kios=-2.2,
               bangku=[(5.9, v, 0.0, 1.8) for v in (-36, -24, -12, 12, 24, 36)], sampah=[(6.35, -18), (6.35, 18)], pelat=[(6.30, -30), (6.30, 0), (6.30, 21)], kamera=(-38, -16, 5, 27))
LINGKAR = dict(ua=-0.2, ub=8.05, tepi=1.75, up=8.0, pj=24.4, peron=24.0, pf=15.49, tebal=0.45, hb=15.0, naik=1.0, tinggi=3.4, silang=False, gerbang=False, pintu=[-4.4, 4.4], lift=(10.5, 0.0), utiang=5.5,
               tiang=[-10, 0, 10], rusuk=[-12, -6, 0, 6, 12], ulampu=(3.0, 6.2), papan=(-6, 6), upapan=5.0, kios=1.6,
               bangku=[(6.9, v, 0.0, 1.6) for v in (-9, -3, 3, 9)], sampah=[(7.4, -4.6), (7.4, 7.4)], pelat=[(7.75, -7.5)], kamera=(-11, 11))


def stasiun(P, yaw):
    A, J = Tempat(True, yaw), Tempat(False, yaw)
    aula(A, P)
    aula(J, P)
    pt = []
    for sg in (-1, 1):                                                         # daun pintu peron; asal di tengah bukaan
        t = Tempat(True, yaw)
        a, b = (-0.80, -0.004) if sg < 0 else (0.004, 0.80)
        for z0, z1 in ((a, a + 0.06), (b - 0.06, b)):
            t.kot(AL, BAJA, -0.025, 0.025, 0.02, 2.18, z0, z1, 0.006)
        for y0, y1 in ((0.02, 0.10), (2.10, 2.18), (1.02, 1.08)):
            t.kot(AL, BAJA, -0.022, 0.022, y0, y1, a, b, 0.006)
        t.kot(GL, KARET, -0.03, 0.03, 0.02, 2.18, (b if sg < 0 else a) - 0.008, (b if sg < 0 else a) + 0.008, 0.003)
        t.kaca((0, 0.10, a + 0.06), (0, 0.10, b - 0.06), (0, 2.10, b - 0.06), (0, 2.10, a + 0.06))
        pt.append(t)
    k = Tempat(True, yaw)                                                      # kabin lift 2,4 m
    k.kot(GL, CAT, -1.18, 1.18, -0.08, 0.0, -1.18, 1.18, 0.02)
    k.kot((150, 148, 143), GRANIT, -1.10, 1.10, 0.0, 0.012, -1.10, 1.10, 0.003)
    k.kot(GL, CAT, -1.18, 1.18, 2.50, 2.66, -1.18, 1.18, 0.03)
    k.kot((236, 236, 232), CAT, -1.10, 1.10, 2.475, 2.50, -1.10, 1.10, 0.004)
    for x in (-0.6, 0.6):
        k.kot((255, 240, 212), NYALA, x - 0.05, x + 0.05, 2.462, 2.476, -0.9, 0.9, 0)
    for a in (-1, 1):
        for b in (-1, 1):
            k.kot(AL, BAJA, a * 1.15 - 0.035, a * 1.15 + 0.035, 0, 2.5, b * 1.15 - 0.035, b * 1.15 + 0.035, 0.008)
        k.pipa(AL, [(-0.95, 0.95, a * 1.06), (0.95, 0.95, a * 1.06)], 0.02, BAJA, 10, True)
        for x in (-0.8, 0.8):
            k.pipa(AL, [(x, 0.95, a * 1.06), (x, 0.95, a * 1.15)], 0.01, BAJA, 6)
        k.kaca((-1.12, 0.04, a * 1.16), (1.12, 0.04, a * 1.16), (1.12, 2.48, a * 1.16), (-1.12, 2.48, a * 1.16))
    k.kot(AL, BAJA, 0.55, 0.85, 0.85, 1.70, -1.15, -1.11, 0.012)
    k.kot((10, 26, 36), KACA, 0.60, 0.80, 1.40, 1.64, -1.112, -1.106, 0)
    for i in range(4):
        k.m.warna = (232, 232, 230)
        k.kot((255, 214, 120) if i == 0 else (232, 232, 230), NYALA if i == 0 else CAT, 0.62 + 0.10 * (i % 2), 0.68 + 0.10 * (i % 2), 1.24 - 0.12 * (i // 2), 1.30 - 0.12 * (i // 2), -1.112, -1.100, 0.004)
    return [("badan", A.m), ("kaca", A.g), ("jauh", J.m), ("kaca_jauh", J.g), ("pintu_a", pt[0].m), ("pintu_a_kaca", pt[0].g), ("pintu_b", pt[1].m), ("pintu_b_kaca", pt[1].g), ("lift", k.m), ("lift_kaca", k.g)]


def rel_ekspres():
    """balok: ruas 25 m (z -12,5..12,5), tiang, cincin rusuk, kaca tabung 25 m, dan penahan ujung."""
    hb = 12.0
    R = []
    for r in (True, False):
        b = Tempat(r)
        prof = [(-0.44, 10.90), (0.44, 10.90), (0.60, 11.10), (0.60, 11.92), (0.52, 12.0), (-0.52, 12.0), (-0.60, 11.92), (-0.60, 11.10)]
        b.m.warna = BT
        for i in range(8):
            (x0, y0), (x1, y1) = prof[i], prof[(i + 1) % 8]
            b.m.segi([(x0, y0, 12.49), (x0, y0, -12.49), (x1, y1, -12.49), (x1, y1, 12.49)][::-1], BETON)
        for e in (-1, 1):
            b.m.segi([(x, y, e * 12.49) for x, y in (prof if e > 0 else prof[::-1])], BETON)
            b.kot(BJ, BAJA, e * 0.60, e * 0.68, 11.45, 11.95, -12.49, 12.49, 0.01)                         # pelat reaksi motor linear
            if r:
                b.kot(GL, CAT, e * 0.60, e * 0.82, 11.18, 11.22, -12.49, 12.49, 0.004)                     # talang kabel
                b.kot(GL, CAT, e * 0.80, e * 0.82, 11.18, 11.30, -12.49, 12.49, 0.004)
                for j, (x, q) in enumerate(((0.66, 0.022), (0.71, 0.018), (0.755, 0.026))):
                    b.pipa((28, 29, 32) if j != 1 else (150, 64, 28), [(e * x, 11.222 + q, -12.49), (e * x, 11.222 + q, 12.49)], q, KARET, 6)
                for z in np.arange(-11.25, 12, 2.5):
                    b.kot(BJ, BAJA, e * 0.58, e * 0.80, 11.12, 11.18, z - 0.03, z + 0.03, 0.004)
                    for y in (11.53, 11.87):
                        b.m.warna = AL
                        b.m.bubut([(0.016, 0.0), (0.016, e * 0.014), (0.0, e * 0.016)][:: e], BAJA, 6, (e * 0.68, y, z), "x")
        R.append(b)
    T = []
    for r in (True, False):
        t = Tempat(r)
        u = 7.5
        t.kot(BT, BETON, u - 0.9, u + 0.9, -0.3, 0.28, -0.9, 0.9, 0.06)
        t.kot(BT, BETON, u - 0.5, u + 0.5, 0.28, 10.3, -0.5, 0.5, 0.11)
        t.m.warna = BT
        for s in ((-1, 0.45), (1, -0.45)):                                                                      # lengan kantilever meruncing ke ujung
            q = [(-0.75, 10.30), (-0.75, 10.90), (u + 0.62, 10.90), (u + 0.62, 9.95), (u - 0.5, 9.55), (u - 1.6, 9.95)]
            P = [(x, y, s[1]) for x, y in q]
            t.m.segi(P[::-1] if s[1] > 0 else P, BETON)
        for i in range(len(q)):
            (x0, y0), (x1, y1) = q[i], q[(i + 1) % len(q)]
            t.m.segi([(x0, y0, 0.45), (x1, y1, 0.45), (x1, y1, -0.45), (x0, y0, -0.45)][::1], BETON)
        t.kot(GL, KARET, -0.42, 0.42, 10.86, 10.92, -0.36, 0.36, 0.01)
        t.pipa(BJ, [(u - 0.4, 8.4, 0), (2.2, 10.2, 0)], 0.11, BAJA, 12)
        if r:
            t.kot(BJ, BAJA, u - 0.56, u - 0.48, 8.1, 8.7, -0.25, 0.25, 0.012)
            t.kot(BJ, BAJA, 1.9, 2.5, 10.06, 10.16, -0.25, 0.25, 0.012)
            t.pipa(BJ, [(u + 0.55, 0.28, 0.28), (u + 0.55, 10.1, 0.28)], 0.05, BAJA, 10)
            t.pipa((60, 63, 68), [(u + 0.55, 0.28, -0.05), (u + 0.55, 10.1, -0.05)], 0.028, BAJA, 8)
            for y in np.arange(1.2, 10, 2.2):
                t.kot(BJ, BAJA, u + 0.48, u + 0.61, y, y + 0.05, -0.10, 0.35, 0.004)
            t.kot((176, 180, 184), CAT, u + 0.5, u + 0.68, 1.2, 1.9, -0.42, -0.14, 0.015)
            t.kot(KN, CAT, u - 0.505, u + 0.505, 0.9, 1.15, -0.505, 0.505, 0.0, "yY")
        T.append(t)
    C = []
    for r in (True, False):
        c = Tempat(r)
        a = np.linspace(-0.40 * PI, 1.40 * PI, 49 if r else 13)
        c.pipa(BJ, [(2.73 * math.cos(q), 13.8 + 2.73 * math.sin(q), 0) for q in a], 0.075, BAJA, 8, True)
        if r:
            for q in np.linspace(-0.35 * PI, 1.35 * PI, 13):
                x, y = 2.73 * math.cos(q), 13.8 + 2.73 * math.sin(q)
                c.m.warna = GL
                c.m.di((x, y, 0), 0, 0, q)
                c.m.kotak(-0.10, 0.10, -0.05, 0.05, -0.11, 0.11, CAT, 0.012, "")
                c.m.di()
        for e in (-1, 1):                                                                                       # kaki rusuk di sisi balok
            c.pipa(BJ, [(e * 2.73 * math.cos(0.40 * PI), 13.8 - 2.73 * math.sin(0.40 * PI), 0), (e * 0.62, 11.35, 0)], 0.06, BAJA, 8, True)
        C.append(c)
    k = Tempat(True)
    n = 40
    a = np.linspace(-0.40 * PI, 1.40 * PI, n + 1)
    for i in range(n):
        N = np.array([(math.cos(q), math.sin(q), 0) for q in (a[i], a[i + 1], a[i + 1], a[i])])
        k.g.segi([(2.7 * math.cos(a[i]), 13.8 + 2.7 * math.sin(a[i]), 12.5), (2.7 * math.cos(a[i]), 13.8 + 2.7 * math.sin(a[i]), -12.5), (2.7 * math.cos(a[i + 1]), 13.8 + 2.7 * math.sin(a[i + 1]), -12.5), (2.7 * math.cos(a[i + 1]), 13.8 + 2.7 * math.sin(a[i + 1]), 12.5)][::-1], 0, N[[3, 2, 0, 0]] * 0 + N[[3, 3, 0, 0]])
    p = Tempat(True)
    p.kot(BT, BETON, -1.2, 1.2, 10.9, 13.6, 0.0, 1.2, 0.08)
    p.kot(KN, CAT, -1.1, 1.1, 12.3, 13.3, -0.03, 0.0, 0.01)
    for x in (-0.6, 0.6):
        p.m.warna = GL
        p.m.bubut([(0.0, -0.62), (0.22, -0.62), (0.24, -0.58), (0.24, -0.50), (0.10, -0.48), (0.10, 0.0)], TUANG, 24, (x, 12.8, 0), "z")
        p.kot((255, 60, 40), NYALA, x - 0.09, x + 0.09, 13.42, 13.52, -0.035, 0.0, 0.01)
    return [("balok", R[0].m), ("balok_jauh", R[1].m), ("tiang", T[0].m), ("tiang_jauh", T[1].m), ("rusuk", C[0].m), ("rusuk_jauh", C[1].m), ("tabung_kaca", k.g), ("penahan", p.m)]


def rel_lingkar():
    """Balok keliling r 985,2..986 (y 14..14,8 dari tanah) sepanjang 1/206 lingkaran, dengan penyangga ke bingkai kaca cap (z 0,6..5,6)."""
    H = []
    for r in (True, False):
        t = Tempat(r)
        n = 6 if r else 2
        th = np.linspace(-PI / 206, PI / 206, n + 1)
        T = lambda a, q, z: (q * math.sin(a), 1000.0 - q * math.cos(a), z)
        prof = [(985.2, -0.52), (985.28, -0.6), (985.92, -0.6), (986.0, -0.52), (986.0, 0.52), (985.92, 0.6), (985.28, 0.6), (985.2, 0.52)]
        for i in range(n):
            a, b = th[i], th[i + 1]
            for w, k, pr in ((BT, BETON, prof), (BJ, BAJA, [(985.32, -0.66), (985.88, -0.66), (985.88, -0.60), (985.32, -0.60)]), (BJ, BAJA, [(985.32, 0.60), (985.88, 0.60), (985.88, 0.66), (985.32, 0.66)])):
                t.m.warna = w
                for j in range(len(pr)):
                    (q0, z0), (q1, z1) = pr[j], pr[(j + 1) % len(pr)]
                    Q = [T(a, q0, z0), T(a, q1, z1), T(b, q1, z1), T(b, q0, z0)]
                    nn = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))
                    c = np.array(T((a + b) / 2, sum(x[0] for x in pr) / len(pr), sum(x[1] for x in pr) / len(pr)))
                    if nn @ (np.mean(Q, 0) - c) < 0:
                        Q = Q[::-1]
                    t.m.segi(Q, k)
        t.kot(BJ, BAJA, -0.225, 0.225, 14.18, 14.62, 0.55, 5.55, 0.03)                                          # penyangga kotak, pelat jangkar, dan sirip
        t.kot(BJ, BAJA, -0.8, 0.8, 13.6, 15.2, 5.40, 5.60, 0.02)
        t.pipa(BJ, [(0, 14.15, 0.7), (0, 15.25, 5.42)], 0.08, BAJA, 10)
        if r:
            for e in (-1, 1):
                t.m.warna = BJ
                t.m.segi([(e * 0.24, 14.62, 5.40), (e * 0.24, 15.1, 5.40), (e * 0.24, 14.62, 4.7)], BAJA)
                t.m.segi([(e * 0.24, 14.62, 4.7), (e * 0.24, 15.1, 5.40), (e * 0.24, 14.62, 5.40)], BAJA)
                for y in (13.75, 14.4, 15.05):
                    t.m.warna = AL
                    t.m.bubut([(0.0, -0.05), (0.045, -0.045), (0.045, 0.0)], BAJA, 6, (e * 0.65, y, 5.40), "z")
        H.append(t)
    return [("ruas", H[0].m), ("ruas_jauh", H[1].m)]


if __name__ == "__main__":
    for nm in sys.argv[2:] or ["stasiun_ekspres", "stasiun_lingkar", "rel_ekspres", "rel_lingkar"]:
        tulis(sys.argv[1], nm, {"stasiun_ekspres": lambda: stasiun(EKSPRES, 0.0), "stasiun_lingkar": lambda: stasiun(LINGKAR, PI / 2), "rel_ekspres": rel_ekspres, "rel_lingkar": rel_lingkar}[nm]())
