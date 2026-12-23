"""Bagian bangunan industri: gudang, hanggar, unit atap, rak pipa, cerobong, dan tangki kompleks utilitas dan spaceport.

python -I modul_industri.py <folder>      Industri.glb, Industri.blend, industri.json; ditata scripts/gudang_dekat.gd di atas kotak versi web.

Kerangka (meter): x = sepanjang dinding, y = atas, z = keluar. COLOR = (AO, keterbukaan, bagian x 16 / 255), sama dengan kota/modul.py.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kota"))
import bpy
import numpy as np

from modul import DINDING, KACA, KAIN, KISI, KUSEN, LANTAI, LOGAM, PAPAN, PINTU, SPANDREL, TRIM, Modul, jadikan, panggang  # noqa


class M2(Modul):
    def bubut(s, prof, k, n=16, c=(0, 0, 0), sumbu="y", halus=True):
        """Benda putar dari profil (jari, tinggi)."""
        n = n if s.rinci else max(6, n // 2)
        c = np.asarray(c, float)
        f = {"y": lambda r, y, t: (r * math.cos(t), y, r * math.sin(t)), "z": lambda r, y, t: (r * math.cos(t), -r * math.sin(t), y), "x": lambda r, y, t: (y, r * math.cos(t), r * math.sin(t))}[sumbu]
        for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
            l = max(math.hypot(r1 - r0, y1 - y0), 1e-9)
            a, b = (y1 - y0) / l, -(r1 - r0) / l
            for i in range(n):
                t0, t1 = -2 * math.pi * i / n, -2 * math.pi * (i + 1) / n
                P = np.array([f(r0, y0, t0), f(r0, y0, t1), f(r1, y1, t1), f(r1, y1, t0)]) + c
                N = np.array([f(a, b, t) for t in (t0, t1, t1, t0)])
                nn = np.cross(P[1] - P[0], P[2] - P[0]) + np.cross(P[2] - P[0], P[3] - P[0])
                if np.linalg.norm(nn) < 1e-10:
                    continue
                if np.dot(nn, N[0] + N[2]) < 0:
                    P, N = P[::-1], N[::-1]
                s.segi(P, k, N)

    def pipa(s, J, r, k, n=10):
        J = np.asarray(J, float)
        n = n if s.rinci else max(4, n // 2)
        T = np.gradient(J, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        u = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0])
        C = []
        for i in range(len(J)):
            b = np.cross(u, T[i])
            b /= np.linalg.norm(b)
            u = np.cross(T[i], b)
            C.append([(J[i] + r * (math.cos(a) * b + math.sin(a) * u), math.cos(a) * b + math.sin(a) * u) for a in np.linspace(0, 2 * math.pi, n + 1)])
        for i in range(len(J) - 1):
            for q in range(n):
                P = np.array([C[i][q][0], C[i][q + 1][0], C[i + 1][q + 1][0], C[i + 1][q][0]])
                N = np.array([C[i][q][1], C[i][q + 1][1], C[i + 1][q + 1][1], C[i + 1][q][1]])
                if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), N[0] + N[1]) < 0:
                    P, N = P[::-1], N[::-1]
                s.segi(P, k, N)


def jendela_pita(r):
    """Petak 6 m: jendela tinggi 1,6 m di bawah tepi atap, lima daun, ambang dan tudung seng."""
    m = M2("jendela_pita", 6.0, 3.0, (-2.52, 2.52, 0.4, 2.0), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.14, TRIM)
    m.kotak(a - 0.08, b + 0.08, c - 0.07, c + 0.01, -0.12, 0.07, TRIM, 0.006, "z")
    m.kotak(a - 0.08, b + 0.08, d - 0.01, d + 0.06, -0.12, 0.11, TRIM, 0.006, "z")
    for x0, x1 in ((a - 0.08, a), (b, b + 0.08)):
        m.kotak(x0, x1, c, d, 0, 0.035, TRIM, 0.004, "zyY")
    n = 6
    for i in range(n):
        x0, x1 = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        for q in ((x0, x0 + 0.035, c, d), (x1 - 0.035, x1, c, d), (x0 + 0.035, x1 - 0.035, c, c + 0.045), (x0 + 0.035, x1 - 0.035, d - 0.045, d)):
            m.kotak(*q, -0.12, -0.075, KUSEN, 0.005, "z")
        if r:
            m.kotak(x0 + 0.035, x1 - 0.035, (c + d) / 2 - 0.016, (c + d) / 2 + 0.016, -0.115, -0.082, KUSEN, 0.004, "zxX")
        m.bidang(x0 + 0.035, x1 - 0.035, c + 0.045, d - 0.045, -0.10, KACA)
    return m


def pintu_gulung(r):
    """Pintu gulung 4,0 x 4,3 m menempel di muka dinding: bilah, rel, kotak gulungan, lis kuning hitam di tiang, dan lampu."""
    m = M2("pintu_gulung", 4.0, 4.3, (-2.0, 2.0, 0, 4.3), r)
    W, H = 2.0, 4.3
    n = 43 if r else 10
    h = H / n
    for i in range(n):
        y = i * h
        m.segi([(-W, y, 0.045), (W, y, 0.045), (W, y + h * 0.62, 0.062), (-W, y + h * 0.62, 0.062)], PINTU, (0, -0.30, 0.95))
        m.segi([(-W, y + h * 0.62, 0.062), (W, y + h * 0.62, 0.062), (W, y + h, 0.045), (-W, y + h, 0.045)], PINTU, (0, 0.45, 0.89))
    m.kotak(-W, W, 0, 0.09, 0.03, 0.085, KAIN, 0.006, "zy")
    for sg in (-1, 1):
        x0, x1 = sorted((sg * W, sg * (W + 0.14)))
        m.kotak(x0, x1, 0, H, 0, 0.13, LOGAM, 0.008, "zy")
        xb = sg * (W + 0.42)                                        # tiang pengaman beton berbaju kuning
        m.bubut([(0.085, 0.0), (0.085, 0.95), (0.06, 1.01), (0.0, 1.03)], SPANDREL, 16, (xb, 0, 0.55))
        for y in (0.45, 0.72):
            m.bubut([(0.087, y), (0.087, y + 0.12)], KAIN, 16, (xb, 0, 0.55))
    m.kotak(-W - 0.16, W + 0.16, H, H + 0.52, 0, 0.50, TRIM, 0.02, "z")
    m.kotak(-W - 0.17, W + 0.17, H - 0.03, H + 0.02, 0, 0.51, LOGAM, 0.006, "z")
    m.kotak(-0.22, 0.22, H + 0.74, H + 0.82, 0, 0.30, LOGAM, 0.01, "z")
    m.kotak(-0.18, 0.18, H + 0.725, H + 0.74, 0.08, 0.27, PAPAN, 0, "z")
    if r:
        m.kotak(W + 0.30, W + 0.46, 1.25, 1.55, 0, 0.07, LOGAM, 0.008, "z")          # kotak tombol
        for y in (1.33, 1.40, 1.47):
            m.kotak(W + 0.36, W + 0.40, y - 0.018, y + 0.018, 0.07, 0.082, KAIN, 0.004, "z")
    m.kotak(-W - 0.2, W + 0.2, 0, 0.03, 0, 1.2, LANTAI, 0.01, "zy")
    return m


def pintu_orang(r):
    """Pintu baja 1,0 x 2,1 m dengan kaca kawat, tudung, lampu, dan anak tangga beton."""
    m = M2("pintu_orang", 1.2, 2.3, (-0.5, 0.5, 0, 2.1), r)
    for q in ((-0.58, -0.5, 0, 2.18), (0.5, 0.58, 0, 2.18), (-0.5, 0.5, 2.10, 2.18)):
        m.kotak(*q, 0, 0.075, TRIM, 0.006, "z")
    m.bidang(-0.5, 0.5, 0.02, 2.10, 0.035, PINTU)
    if r:
        for q in ((-0.38, -0.36, 0.2, 0.95), (0.36, 0.38, 0.2, 0.95), (-0.38, 0.38, 0.2, 0.22), (-0.38, 0.38, 0.93, 0.95)):
            m.kotak(*q, 0.035, 0.045, PINTU, 0.003, "z")
    m.kotak(-0.20, 0.20, 1.35, 1.80, 0.035, 0.052, KUSEN, 0.005, "z")
    m.bidang(-0.16, 0.16, 1.39, 1.76, 0.0525, KACA)
    m.kotak(0.36, 0.44, 0.96, 1.14, 0.035, 0.05, LOGAM, 0.004, "z")
    m.kotak(0.28, 0.42, 1.04, 1.065, 0.085, 0.105, LOGAM, 0.006, "")
    m.kotak(0.395, 0.42, 1.04, 1.065, 0.05, 0.09, LOGAM, 0, "zZ")
    m.kotak(-0.48, 0.48, 0.03, 0.22, 0.035, 0.042, LOGAM, 0, "z")
    m.kotak(-0.75, 0.75, 2.42, 2.47, 0, 0.75, TRIM, 0.01, "z")
    for x in (-0.68, 0.68):
        m.pipa([(x, 2.05, 0.02), (x, 2.42, 0.62)], 0.016, LOGAM, 6)
    m.kotak(-0.10, 0.10, 2.27, 2.35, 0, 0.12, LOGAM, 0.01, "z")
    m.kotak(-0.085, 0.085, 2.215, 2.27, 0.01, 0.11, PAPAN, 0.01, "z")
    m.kotak(-0.75, 0.75, 0, 0.15, 0, 0.95, LANTAI, 0.012, "zy")
    return m


def kisi_udara(r):
    m = M2("kisi_udara", 1.6, 1.3, None, r)
    a, b, c, d = -0.8, 0.8, 0.0, 1.3
    for q in ((a, a + 0.07, c, d), (b - 0.07, b, c, d), (a + 0.07, b - 0.07, c, c + 0.07), (a + 0.07, b - 0.07, d - 0.07, d)):
        m.kotak(*q, 0, 0.11, TRIM, 0.006, "z")
    m.bidang(a, b, c, d, 0.004, KISI)
    n = 11 if r else 4
    for i in range(n):
        y = c + 0.07 + (d - c - 0.14) * i / n
        h = (d - c - 0.14) / n
        m.segi([(a + 0.07, y, 0.10), (b - 0.07, y, 0.10), (b - 0.07, y + h * 1.0, 0.03), (a + 0.07, y + h * 1.0, 0.03)], TRIM, (0, 0.6, 0.8))
        m.segi([(a + 0.07, y, 0.03), (b - 0.07, y, 0.03), (b - 0.07, y, 0.10), (a + 0.07, y, 0.10)], TRIM, (0, -1, 0))
    return m


def _lis(nama, prof, k, r, ringkas=None):
    m = M2(nama, 1.0, 1.0, None, r)
    m.profil(prof if r or ringkas is None else ringkas, -0.5, 0.5, k, tutup=True)
    return m


def tepi_atap(r):
    """Penutup dinding atas (parapet) seng lipat; y = 0 di puncak kotak."""
    return _lis("tepi_atap", [(0.0, -0.22), (0.03, -0.24), (0.035, -0.235), (0.030, -0.215), (0.030, -0.02), (0.045, 0.0), (0.045, 0.035), (-0.30, 0.055), (-0.30, -0.20)], TRIM, r, [(0.0, -0.22), (0.035, -0.22), (0.045, 0.035), (-0.30, 0.055), (-0.30, -0.2)])


def alas_beton(r):
    return _lis("alas_beton", [(0.05, -0.5), (0.05, 0.86), (0.035, 0.885), (0.0, 0.90)], LANTAI, r, [(0.05, -0.5), (0.05, 0.87), (0.0, 0.90)])


def sudut_seng(r):
    m = M2("sudut_seng", 1.0, 1.0, None, r)
    e, t = 0.17, 0.034
    m.segi([(-e, 0, t), (t, 0, t), (t, 1, t), (-e, 1, t)], TRIM)
    m.segi([(t, 0, t), (t, 0, -e), (t, 1, -e), (t, 1, t)], TRIM)
    m.segi([(-e, 0, 0), (-e, 0, t), (-e, 1, t), (-e, 1, 0)], TRIM)
    m.segi([(t, 0, -e), (0, 0, -e), (0, 1, -e), (t, 1, -e)], TRIM)
    return m


def pipa_air(r):
    """Pipa turun 12 cm di dinding, tinggi 1 m (ditarik)."""
    m = M2("pipa_air", 1.0, 1.0, None, r)
    n = 12 if r else 6
    for i in range(n):
        t0, t1 = -2 * math.pi * i / n, -2 * math.pi * (i + 1) / n
        f = lambda t, y: (0.06 * math.cos(t), y, 0.09 + 0.06 * math.sin(t))
        N = np.array([(math.cos(t), 0, math.sin(t)) for t in (t0, t1, t1, t0)])
        P = np.array([f(t0, 0), f(t1, 0), f(t1, 1), f(t0, 1)])
        if np.dot(np.cross(P[1] - P[0], P[2] - P[0]), N[0]) < 0:
            P, N = P[::-1], N[::-1]
        m.segi(P, TRIM, N)
    return m


def unit_atap(r):
    """Unit pendingin atap: badan berpanel, dua kipas bersangkar di atas, sirip kondensor, dan rangka alas. Acuan 1 x 1 x 1 (ditarik), y 0..1."""
    m = M2("unit_atap", 1.0, 1.0, None, r)
    m.kotak(-0.5, 0.5, 0.0, 0.07, -0.5, 0.5, LOGAM, 0.0, "y")
    m.kotak(-0.485, 0.485, 0.07, 0.88, -0.485, 0.485, PINTU, 0.012, "y")
    for sg in (-1, 1):                                              # sirip di sisi panjang
        n = 26 if r else 5
        for i in range(n):
            x0 = -0.44 + 0.42 * i / n
            P = [(x0, 0.16, sg * 0.487), (x0 + 0.42 / n, 0.16, sg * 0.496), (x0 + 0.42 / n, 0.80, sg * 0.496), (x0, 0.80, sg * 0.487)]
            m.segi(P if sg > 0 else P[::-1], KISI, (0.2, 0, sg))
        for x in (0.02, 0.24, 0.46):
            m.kotak(x - 0.004, x + 0.004, 0.10, 0.86, min(sg * 0.485, sg * 0.492), max(sg * 0.485, sg * 0.492), LOGAM, 0, "")
        for x in (0.13, 0.35) if r else ():
            m.kotak(x + 0.06, x + 0.075, 0.42, 0.52, min(sg * 0.485, sg * 0.502), max(sg * 0.485, sg * 0.502), LOGAM, 0.003, "")
    for x in (-0.24, 0.24):
        m.bubut([(0.215, 0.88), (0.20, 0.965), (0.19, 0.965), (0.19, 0.90)], LOGAM, 24, (x, 0, 0))
        m.bubut([(0.19, 0.905), (0.0, 0.905)], KISI, 20, (x, 0, 0))
        if r:
            for q in (0.05, 0.09, 0.13, 0.17):
                m.pipa([(x + q * math.cos(t), 0.968, q * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)], 0.0035, LOGAM, 4)
            for i in range(5):                                       # bilah kipas
                t = i * 1.2566
                c, s_ = math.cos(t), math.sin(t)
                P = [(x + 0.03 * c, 0.925, 0.03 * s_), (x + 0.18 * c - 0.03 * s_, 0.915, 0.18 * s_ + 0.03 * c), (x + 0.17 * c - 0.10 * s_, 0.945, 0.17 * s_ + 0.10 * c), (x + 0.03 * c - 0.03 * s_, 0.94, 0.03 * s_ + 0.03 * c)]
                m.segi(P if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] > 0 else P[::-1], KUSEN, (0, 1, 0))
    return m


def kipas_atap(r):
    """Ventilator turbin atap diameter 0,7 m."""
    m = M2("kipas_atap", 1.0, 1.0, None, r)
    m.kotak(-0.42, 0.42, 0, 0.18, -0.42, 0.42, TRIM, 0.015, "y")
    m.bubut([(0.30, 0.18), (0.26, 0.50), (0.30, 0.52)], LOGAM, 20)
    n = 24 if r else 10
    for i in range(n):
        t = -2 * math.pi * i / n
        d = -2 * math.pi / n * 1.15
        prof = [(0.27, 0.53), (0.36, 0.64), (0.385, 0.76), (0.35, 0.89), (0.20, 0.98)] if r else [(0.27, 0.53), (0.385, 0.76), (0.20, 0.98)]
        for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
            P = [(r0 * math.cos(t), y0, r0 * math.sin(t)), (r0 * 0.93 * math.cos(t + d), y0, r0 * 0.93 * math.sin(t + d)), (r1 * 0.93 * math.cos(t + d), y1, r1 * 0.93 * math.sin(t + d)), (r1 * math.cos(t), y1, r1 * math.sin(t))]
            if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])), (math.cos(t), 0, math.sin(t))) < 0:
                P = P[::-1]
            m.segi(P, LOGAM)
    m.bubut([(0.22, 0.975), (0.12, 1.02), (0.0, 1.03)], LOGAM, 20)
    return m


def tangga_panjat(r):
    """Ruas tangga panjat bersangkar 3 m; ditumpuk setinggi dinding."""
    m = M2("tangga_panjat", 0.8, 3.0, None, r)
    for x in (-0.22, 0.22):
        m.kotak(x - 0.008, x + 0.008, 0, 3.0, 0.17, 0.23, SPANDREL, 0, "yY")
        for y in (0.5, 2.0):
            m.kotak(x - 0.01, x + 0.01, y, y + 0.05, 0, 0.18, SPANDREL, 0, "zZ")
    for i in range(10 if r else 5):
        y = 0.15 + i * (0.3 if r else 0.6)
        m.pipa([(-0.22, y, 0.20), (0.22, y, 0.20)], 0.011, SPANDREL, 6)
    A = [(-0.34 * math.cos(t), 0.20 + 0.70 * math.sin(t)) for t in np.linspace(0, math.pi, 9 if r else 5)]
    for y in (0.6, 1.8) if r else (0.6,):
        for (x0, z0), (x1, z1) in zip(A[:-1], A[1:]):
            for sg in (1, -1):
                P = [(x0, y, z0), (x1, y, z1), (x1, y + 0.06, z1), (x0, y + 0.06, z0)]
                m.segi(P if sg > 0 else P[::-1], SPANDREL)
    for x, z in A[1:-1:2]:
        m.kotak(x - 0.02, x + 0.02, 0, 3.0, z - 0.004, z + 0.004, SPANDREL, 0, "yY")
    return m


def rak_pipa(r):
    """Rak pipa sepanjang 1 m (ditarik): dua balok I, empat pipa berbeda jari-jari. Acuan lebar 1,6 tinggi 1,2, pusat x."""
    m = M2("rak_pipa", 1.0, 1.0, None, r)
    H = 0.5
    for z in (-0.72, 0.72):
        for q in ((z - 0.09, z + 0.09, 0.0, 0.018), (z - 0.008, z + 0.008, 0.018, 0.232), (z - 0.09, z + 0.09, 0.232, 0.25)):
            m.kotak(-H, H, q[2], q[3], q[0], q[1], TRIM, 0, "xX")
    for z, y, d, k in ((-0.42, 0.25, 0.22, LOGAM), (0.08, 0.25, 0.16, SPANDREL), (0.42, 0.25, 0.10, TRIM), (0.60, 0.25, 0.05, LOGAM), (-0.12, 0.82, 0.13, LOGAM), (0.30, 0.82, 0.09, SPANDREL)):
        n = 16 if r else 6
        for i in range(n):
            t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            f = lambda t, x: (x, y + d + d * math.cos(t), z + d * math.sin(t))
            m.segi([f(t0, -H), f(t1, -H), f(t1, H), f(t0, H)], k, np.array([(0, math.cos(t), math.sin(t)) for t in (t0, t1, t1, t0)]))
    return m


def portal_rak(r):
    """Portal rak pipa tiap beberapa meter: dudukan pipa atas dan klem."""
    m = M2("portal_rak", 1.0, 1.0, None, r)
    for z in (-0.72, 0.72):
        m.kotak(-0.06, 0.06, 0.25, 0.82, z - 0.06, z + 0.06, TRIM, 0.006, "yY")
    m.kotak(-0.07, 0.07, 0.74, 0.82, -0.78, 0.78, TRIM, 0.006, "")
    m.kotak(-0.07, 0.07, 0.17, 0.25, -0.70, 0.70, TRIM, 0.006, "")
    for z, d, y in ((-0.42, 0.23, 0.25), (0.08, 0.17, 0.25), (0.42, 0.11, 0.25)):
        m.bubut([(d, -0.035), (d + 0.012, -0.03), (d + 0.012, 0.03), (d, 0.035)], KISI, 18, (0, y + d - 0.01, z), "x")
    return m


def tiang_rak(r):
    """Kolom baja I (tinggi 1 m, ditarik)."""
    m = M2("tiang_rak", 1.0, 1.0, None, r)
    for q in ((-0.15, 0.15, 0.13, 0.15), (-0.15, 0.15, -0.15, -0.13), (-0.01, 0.01, -0.13, 0.13)):
        m.kotak(q[0], q[1], 0, 1, q[2], q[3], TRIM, 0, "yY")
    return m


def alas_tiang(r):
    m = M2("alas_tiang", 1.0, 1.0, None, r)
    m.kotak(-0.42, 0.42, -0.3, 0.42, -0.42, 0.42, LANTAI, 0.03, "y")
    m.kotak(-0.24, 0.24, 0.42, 0.45, -0.24, 0.24, LOGAM, 0.004, "y")
    for x in (-0.19, 0.19):
        for z in (-0.19, 0.19):
            m.kotak(x - 0.018, x + 0.018, 0.45, 0.51, z - 0.018, z + 0.018, LOGAM, 0.004, "y")
    return m


def pita_cerobong(r):
    """Sabuk baja dan lantai kerja cerobong persegi 7 x 7 m: acuan lebar 1 (ditarik), menonjol 1,1 m dengan pagar."""
    m = M2("pita_cerobong", 1.0, 1.0, None, r)
    m.kotak(-0.5, 0.5, -0.12, 0.0, 0, 1.1, LOGAM, 0, "zxX")
    m.kotak(-0.5, 0.5, 0.0, 0.10, 1.07, 1.10, SPANDREL, 0, "xX")
    for y in (0.52, 1.05):
        m.kotak(-0.5, 0.5, y, y + 0.05, 1.05, 1.10, SPANDREL, 0, "xX")
    return m


def tiang_pagar(r):
    m = M2("tiang_pagar", 1.0, 1.0, None, r)
    m.kotak(-0.025, 0.025, 0, 1.05, 1.05, 1.10, SPANDREL, 0, "y")
    m.kotak(-0.03, 0.03, -0.55, -0.12, 0.0, 0.06, LOGAM, 0, "z")
    m.segi([(-0.03, -0.55, 0.06), (0.03, -0.55, 0.06), (0.03, -0.12, 1.0), (-0.03, -0.12, 1.0)], LOGAM, (0, -0.9, 0.42))
    return m


def tangki_badan(r):
    """Badan tangki baja jari-jari 1 dan tinggi 1 (ditarik): pelat berlas, garis cincin tiap pelat dilukis shader."""
    m = M2("tangki_badan", 1.0, 1.0, None, r)
    n = 48 if r else 24
    for i in range(n):
        t0, t1 = -2 * math.pi * i / n, -2 * math.pi * (i + 1) / n
        m.segi([(math.cos(t0), 0, math.sin(t0)), (math.cos(t1), 0, math.sin(t1)), (math.cos(t1), 1, math.sin(t1)), (math.cos(t0), 1, math.sin(t0))], DINDING, np.array([(math.cos(t), 0, math.sin(t)) for t in (t0, t1, t1, t0)]))
    return m


def tangki_cincin(r):
    """Cincin tepi atap tangki dengan lantai kerja 0,65 m dan pagar. y = 0 di puncak badan; jari-jari 3,75 m (dikalikan skala tangki)."""
    m = M2("tangki_cincin", 1.0, 1.0, None, r)
    R, L = 3.75, 0.65
    m.bubut([(R, -0.14), (R + 0.07, -0.14), (R + 0.07, 0.02), (R, 0.03)], LOGAM, 48)
    m.bubut([(R + 0.02, -0.02), (R + L, -0.02), (R + L, 0.10), (R + L - 0.012, 0.10), (R + L - 0.012, 0.0), (R + 0.02, 0.0)], LOGAM, 48)
    n = 24 if r else 12
    for y in (0.55, 1.08):
        m.pipa([((R + L - 0.03) * math.cos(t), y, (R + L - 0.03) * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 2 * n + 1)], 0.022, SPANDREL, 6)
    for i in range(n):
        t = 2 * math.pi * i / n
        c, q = math.cos(t), math.sin(t)
        m.pipa([((R + L - 0.03) * c, 0.0, (R + L - 0.03) * q), ((R + L - 0.03) * c, 1.08, (R + L - 0.03) * q)], 0.020, SPANDREL, 5)
        if r:
            m.pipa([((R + 0.0) * c, -0.62, (R + 0.0) * q), ((R + L - 0.05) * c, -0.03, (R + L - 0.05) * q)], 0.022, LOGAM, 5)
    return m


def tangki_puncak(r):
    """Katup napas di puncak kerucut atap tangki."""
    m = M2("tangki_puncak", 1.0, 1.0, None, r)
    m.bubut([(0.55, -0.42), (0.42, -0.05), (0.30, 0.02), (0.30, 0.36), (0.48, 0.40), (0.48, 0.48), (0.22, 0.70), (0.0, 0.73)], LOGAM, 24)
    return m


def tangki_bawah(r):
    """Cincin alas beton, lubang orang berbaut, pipa keluar dengan katup, dan tangga berpelindung."""
    m = M2("tangki_bawah", 1.0, 1.0, None, r)
    R = 3.75
    m.bubut([(R + 0.28, -0.3), (R + 0.28, 0.12), (R + 0.24, 0.16), (R, 0.17)], LANTAI, 48)
    m.bubut([(0.36, R - 0.05), (0.36, R + 0.20), (0.46, R + 0.20), (0.46, R + 0.25), (0.0, R + 0.25)], LOGAM, 24, (0, 0.95, 0), "z")
    for i in range(12 if r else 0):
        t = i * math.pi / 6
        m.bubut([(0.025, R + 0.25), (0.025, R + 0.28), (0.0, R + 0.28)], KISI, 6, (0.41 * math.cos(t), 0.95 + 0.41 * math.sin(t), 0), "z")
    x = 1.35
    z = math.sqrt(R * R - x * x)
    m.pipa([(x, 0.55, z - 0.1), (x, 0.55, z + 0.62), (x, 0.50, z + 0.72), (x, 0.40, z + 0.76), (x, -0.1, z + 0.76)], 0.11, LOGAM, 14)
    m.bubut([(0.19, -0.03), (0.19, 0.03)], LOGAM, 18, (x, 0.55, z + 0.22), "z")
    m.bubut([(0.14, 0.06), (0.17, 0.16), (0.14, 0.28)], SPANDREL, 14, (x, 0.55, z + 0.28), "z")
    m.pipa([(x, 0.66, z + 0.45), (x, 0.95, z + 0.45)], 0.02, LOGAM, 6)
    m.pipa([(x + 0.17 * math.cos(t), 0.95, z + 0.45 + 0.17 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17 if r else 9)], 0.016, SPANDREL, 6)
    return m


def polos(r):
    m = M2("polos", 1.0, 1.0, None, r)
    m.dinding()
    return m


DAFTAR = [jendela_pita, pintu_gulung, pintu_orang, kisi_udara, tepi_atap, alas_beton, sudut_seng, pipa_air, unit_atap, kipas_atap, tangga_panjat, rak_pipa, portal_rak, tiang_rak, alas_tiang, pita_cerobong, tiang_pagar, tangki_badan, tangki_cincin, tangki_puncak, tangki_bawah, polos]
RATA = (tepi_atap, alas_beton, sudut_seng, pipa_air, rak_pipa, tiang_rak, tangki_badan, pita_cerobong, polos)            # ditarik: AO rata


def main(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = bpy.data.materials.new("M_Industri")
    info = {}
    for f in DAFTAR:
        tri = []
        for l in (0, 1):
            m = f(l == 0)
            if f in RATA:
                H = np.ones((len(m.V), 2)) * [1.0, 0.9]
            else:
                m2 = m.nama
                m.nama = "balkon"                                     # tanpa modul tetangga
                H = panggang(m, 64 if l == 0 else 40)
                m.nama = m2
                if f in (unit_atap, kipas_atap, tangki_cincin, tangki_puncak, tangki_bawah, portal_rak, alas_tiang):       # berdiri bebas: dinding belakang modul tidak ada
                    H = np.clip(H * 0.5 + 0.5, 0, 1) if f is not unit_atap else np.clip(H * 0.6 + 0.4, 0, 1)
            W = np.stack([H[:, 0], H[:, 1], np.array(m.K) * 16 / 255.0, np.ones(len(H))], 1)
            jadikan(m, f"SM_{m.nama}_LOD{l}", M, W)
            tri.append(len(m.F))
        info[m.nama] = {"W": m.W, "H": m.H, "buka": m.buka, "tri": tri}
        print(m.nama, tri, flush=True)
    json.dump(info, open(os.path.join(folder, "industri.json"), "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "Industri.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, "Industri.glb"), export_format="GLB", export_yup=True, export_texcoords=False, export_normals=True, export_tangents=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)


if __name__ == "__main__":
    main(sys.argv[1])
