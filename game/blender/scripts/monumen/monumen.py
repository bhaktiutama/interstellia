"""Masjid (Utsmani, Maroko, Arab Saudi), gereja, dan balai distrik, menggantikan kotak dan kubah sederhana versi web di tapak dan tinggi yang sama.

python -I monumen.py <folder> [nama ...]     <nama>.glb dan <nama>.blend; ditata scripts/monumen.gd

Kerangka: x = lebar, y = atas, muka depan menghadap -z (sisi -za), sama dengan versi web (index.html 15e dan 16c). COLOR = (akar warna linear, bahan x 16 / 255), UV = (AO, keterbukaan).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kota"))
import numpy as np
from benda import Benda, simpan

GAMPING, PLESTER, TIMBAL, GENTENG, SABAK, BATA, KAYU, EMAS, BESI, KACA, KERAMIK, GRANIT, PAPAN, NYALA = range(14)
BATU, PUTIH, EMASW, HIJAU, TIMBALW = (222, 214, 196), (240, 236, 226), (226, 182, 84), (38, 112, 82), (128, 138, 148)
TP = 2 * math.pi


class Mon(Benda):
    geser = 0.5
    ao_min = 0.24

    def di2(s, x=0, y=0, z=0, yaw=0.0):
        return s.di((x, y, z), yaw)

    def segi(s, P, k, N=None):
        """Bidang besar dibagi petak 2,4 m (5 m di tingkat ringan) supaya bayangan sudut per titik tidak merembet ke seluruh dinding."""
        P = np.asarray(P, float)
        if len(P) == 4:
            L = 2.4 if s.rinci else 5.0
            nu = int(np.ceil(max(np.linalg.norm(P[1] - P[0]), np.linalg.norm(P[2] - P[3])) / L - 1e-6))
            nv = int(np.ceil(max(np.linalg.norm(P[3] - P[0]), np.linalg.norm(P[2] - P[1])) / L - 1e-6))
            if nu > 1 or nv > 1:
                nu, nv = max(nu, 1), max(nv, 1)
                M = None if N is None else np.asarray(N, float)
                f = lambda A, u, v: (A[0] * (1 - u) + A[1] * u) * (1 - v) + (A[3] * (1 - u) + A[2] * u) * v
                for j in range(nv):
                    for i in range(nu):
                        q = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
                        super().segi(np.array([f(P, *a) for a in q]), k, M if M is None or M.ndim == 1 else np.array([f(M, *a) for a in q]))
                return
        super().segi(P, k, N)

    def balok(s, x0, x1, y0, y1, z0, z1, k, w=None, b=0.0, tanpa=""):
        if w is not None:
            s.warna = w
        s.kotak(x0, x1, y0, y1, z0, z1, k, b, tanpa)

    def putar(s, prof, k, w=None, n=32, c=(0, 0, 0), a0=0.0, a1=TP, sisi=False):
        """Benda putar sebagian (a0..a1); profil (jari, tinggi) dari bawah ke atas."""
        if w is not None:
            s.warna = w
        n = n if s.rinci else max(8, n // 2)
        prof = np.asarray(prof, float)
        if not s.rinci and len(prof) > 7:
            prof = prof[np.unique(np.linspace(0, len(prof) - 1, 7).round().astype(int))]
        d = np.diff(prof, axis=0)
        fn = np.stack([d[:, 1], -d[:, 0]], 1)
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        A = np.linspace(a0, a1, n + 1)
        for j in range(len(prof) - 1):
            na = fn[j] if j == 0 or fn[j] @ fn[j - 1] < 0.8 else fn[j] + fn[j - 1]
            nb = fn[j] if j == len(fn) - 1 or fn[j] @ fn[j + 1] < 0.8 else fn[j] + fn[j + 1]
            na, nb = na / np.linalg.norm(na), nb / np.linalg.norm(nb)
            for i in range(n):
                t0, t1 = A[i], A[i + 1]
                tm = (t0 + t1) / 2
                f = lambda r, y, t: np.array([r * math.sin(t), y, r * math.cos(t)]) + c
                g = lambda q, t: np.array([q[0] * math.sin(tm if sisi else t), q[1], q[0] * math.cos(tm if sisi else t)])
                P = np.array([f(*prof[j], t0), f(*prof[j], t1), f(*prof[j + 1], t1), f(*prof[j + 1], t0)])
                N = np.array([g(na, t0), g(na, t1), g(nb, t1), g(nb, t0)])
                if prof[j + 1][0] < 1e-6:
                    P, N = P[:3], N[:3]
                elif prof[j][0] < 1e-6:
                    P, N = P[[0, 2, 3]], N[[0, 2, 3]]
                s.segi(P, k, N)

    def lengkung(s, w, h, jenis="bundar", n=14):
        """Garis tepi bukaan berpuncak lengkung, dari kaki kanan ke kaki kiri: (x, y). h = tinggi puncak."""
        n = n if s.rinci else 6
        r = w / 2
        if jenis == "bundar":
            t = np.linspace(0, math.pi, n)
            P = np.stack([r * np.cos(t), h - r + r * np.sin(t)], 1)
        elif jenis == "runcing":
            R = w * 0.82
            c = R - r
            a = math.acos(c / R)
            t = np.linspace(0, a, n // 2 + 1)
            Q = np.stack([-c + R * np.cos(t), R * np.sin(t)], 1)
            P = np.concatenate([Q, (Q * [-1, 1])[::-1][1:]]) + [0, h - R * math.sin(a)]
        else:                                                     # tapal kuda
            R = r * 1.10
            a0 = -math.asin(math.sqrt(max(R * R - r * r, 0)) / R)
            t = np.linspace(a0, math.pi - a0, n)
            P = np.stack([R * np.cos(t), h - R + R * np.sin(t)], 1)
        return np.concatenate([[(r, 0)], P, [(-r, 0)]])

    def bukaan(s, w, h, jenis, z, bingkai, kb, wb, isi=KACA, wi=(60, 70, 80), kisi=(3, 6), wk=(70, 60, 50), tebal=0.14, kk=KAYU, lubang=0.05):
        """Jendela atau pintu lengkung menempel di muka dinding (z arah keluar = +z kerangka setempat)."""
        A = s.lengkung(w, h, jenis)
        B = s.lengkung(w + 2 * bingkai, h + bingkai, jenis)
        s.warna = wb
        for i in range(len(A) - 1):
            a, b, c, d = A[i], A[i + 1], B[i + 1], B[i]
            s.segi([(*d, z + tebal), (*c, z + tebal), (*b, z + tebal), (*a, z + tebal)][::-1] if (c - d)[0] * (b - d)[1] - (c - d)[1] * (b - d)[0] < 0 else [(*d, z + tebal), (*c, z + tebal), (*b, z + tebal), (*a, z + tebal)], kb, (0, 0, 1))
            for p, q, t in ((a, b, -1), (d, c, 1)):
                m = np.array([q[1] - p[1], -(q[0] - p[0])])
                if np.linalg.norm(m) < 1e-6:
                    continue
                m = -m / np.linalg.norm(m) * t
                P = [(*p, z), (*q, z), (*q, z + tebal), (*p, z + tebal)]
                nn = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
                out = np.array([m[0], m[1], 0])
                cen = np.array([0, h * 0.5])
                if (np.dot(m, (p + q) / 2 - cen) > 0) != (t > 0):
                    out = -out
                s.segi(P if np.dot(nn, out) > 0 else P[::-1], kb, out)
        s.warna = wi
        C = [(x, y, z + lubang) for x, y in A]
        pusat = (0, h * 0.45, z + lubang)
        for i in range(len(C) - 1):
            s.segi([pusat, C[i], C[i + 1]], isi, (0, 0, 1))
        s.segi([pusat, C[-1], C[0]], isi, (0, 0, 1))
        if s.rinci and kisi:
            s.warna = wk
            batas = lambda x: np.interp(abs(x), [q[0] for q in A[:len(A) // 2 + 1]][::-1], [q[1] for q in A[:len(A) // 2 + 1]][::-1])
            for i in range(1, kisi[0]):
                x = -w / 2 + w * i / kisi[0]
                s.kotak(x - 0.018, x + 0.018, 0.0, float(batas(x)) - 0.01, z + lubang, z + lubang + 0.035, kk, 0, "zyY")
            for j in range(1, kisi[1]):
                y = h * j / kisi[1]
                e = w / 2 if y < h - w / 2 else math.sqrt(max((w / 2) ** 2 - (y - h + w / 2) ** 2, 0.0))
                if e > 0.08:
                    s.kotak(-e, e, y - 0.018, y + 0.018, z + lubang, z + lubang + 0.03, kk, 0, "zxX")

    def kubah(s, R, y, k, w, rusuk=0, c=(0, 0), tinggi=1.0, n=40, runcing=0.0, a0=0.0, a1=TP):
        t = np.linspace(0, math.pi / 2, 13)
        P = [(R * math.cos(q) * (1 + runcing * math.sin(2 * q) * 0.5), R * tinggi * math.sin(q) + runcing * R * 0.35 * q / (math.pi / 2) * math.sin(q)) for q in t]
        s.putar([(p, y + q) for p, q in P[:-1]] + [(0.0, y + P[-1][1])], k, w, n, (c[0], 0, c[1]), a0, a1)
        if s.rinci:
            for i in range(rusuk):
                a = a0 + (a1 - a0) * (i + (0.5 if a1 - a0 < 6 else 0)) / rusuk
                s.warna = tuple(int(q * 0.94) for q in w)
                s.pipa([(c[0] + p * 1.004 * math.sin(a), y + q * 1.004, c[1] + p * 1.004 * math.cos(a)) for p, q in P[:-1]], R * 0.010 + 0.012, k, 5, False)
        return y + P[-1][1]

    def alem(s, x, y, z, t=2.2, bulan=True):
        """Alem emas: bola bertingkat dan bulan sabit."""
        s.putar([(0.10, y), (0.05, y + t * 0.10), (0.16, y + t * 0.16), (0.24, y + t * 0.24), (0.16, y + t * 0.32), (0.05, y + t * 0.38), (0.12, y + t * 0.44), (0.16, y + t * 0.49), (0.11, y + t * 0.55), (0.035, y + t * 0.60), (0.03, y + t * 0.74), (0.0, y + t * 0.75)], EMAS, EMASW, 16, (x, 0, z))
        if bulan:
            r = t * 0.115
            cy = y + t * 0.75 + r
            A = np.linspace(-1.25 * math.pi, 0.25 * math.pi, 15 if s.rinci else 7)
            luar = [(x + r * math.cos(a), cy + r * math.sin(a)) for a in A]
            dalam = [(x + r * 0.80 * math.cos(a), cy + r * 0.20 + r * 0.80 * math.sin(a)) for a in A]
            dalam[0], dalam[-1] = luar[0], luar[-1]
            for i in range(len(A) - 1):
                for sg in (-1, 1):
                    P = [(*luar[i], z + sg * 0.025), (*luar[i + 1], z + sg * 0.025), (*dalam[i + 1], z + sg * 0.025), (*dalam[i], z + sg * 0.025)]
                    if np.linalg.norm(np.cross(np.subtract(P[2], P[0]), np.subtract(P[3], P[1]))) < 1e-9:
                        continue
                    n = np.cross(np.subtract(P[2], P[0]), np.subtract(P[3], P[1]))
                    s.segi(P if n[2] * sg > 0 else P[::-1], EMAS, (0, 0, sg))

    def lis(s, x0, x1, z0, z1, y, prof, k, w):
        """Lis keliling persegi; prof = [(menonjol, tinggi)] dari bawah ke atas, sudut disambung 45 derajat."""
        s.warna = w
        for (o0, a), (o1, b) in zip(prof[:-1], prof[1:]):
            c0 = [(x0 - o0, z1 + o0), (x1 + o0, z1 + o0), (x1 + o0, z0 - o0), (x0 - o0, z0 - o0)]
            c1 = [(x0 - o1, z1 + o1), (x1 + o1, z1 + o1), (x1 + o1, z0 - o1), (x0 - o1, z0 - o1)]
            for i in range(4):
                j = (i + 1) % 4
                s.segi([(c0[i][0], y + a, c0[i][1]), (c0[j][0], y + a, c0[j][1]), (c1[j][0], y + b, c1[j][1]), (c1[i][0], y + b, c1[i][1])], k)

    def dinding(s, x0, x1, z0, z1, y0, y1, k, w):
        s.balok(x0, x1, y0, y1, z0, z1, k, w, 0.0, "yY")


KORNIS = [(0.0, -0.75), (0.06, -0.72), (0.06, -0.52), (0.12, -0.44), (0.12, -0.36), (0.34, -0.22), (0.38, -0.16), (0.38, -0.04), (0.42, 0.0), (0.42, 0.06), (-0.4, 0.10)]
KORNIS_K = [(0.0, -0.35), (0.05, -0.32), (0.05, -0.22), (0.16, -0.10), (0.18, 0.0), (-0.2, 0.04)]
ALAS = [(0.16, 0.0), (0.16, 0.62), (0.10, 0.72), (0.0, 0.76)]


def tangga(m, x0, x1, z, n=4, k=GRANIT, w=(176, 172, 164), t=0.15, l=0.34):
    for i in range(n):
        m.balok(x0 - (n - 1 - i) * l * 0.5, x1 + (n - 1 - i) * l * 0.5, 0, t * (i + 1), z - (n - i) * l, z + 0.05, k, w, 0.012, "y")


def kolom(m, x, z, y0, y1, r, k=GAMPING, w=BATU, alur=16):
    """Kolom beralur dengan alas dan kepala; sedikit mengecil ke atas."""
    m.balok(x - r * 1.45, x + r * 1.45, y0, y0 + r * 0.35, z - r * 1.45, z + r * 1.45, k, w, 0.012, "y")
    m.putar([(r * 1.36, y0 + r * 0.35), (r * 1.42, y0 + r * 0.50), (r * 1.34, y0 + r * 0.66), (r * 1.10, y0 + r * 0.72), (r * 1.10, y0 + r * 0.80), (r * 1.22, y0 + r * 0.90), (r * 1.18, y0 + r * 1.02), (r, y0 + r * 1.10)], k, w, 24, (x, 0, z))
    yb, yt = y0 + r * 1.10, y1 - r * 1.05
    n = (alur * 4 or 24) if m.rinci else 12
    nt = 5 if m.rinci else 1
    P = np.zeros((nt + 1, n + 1, 3))
    for j in range(nt + 1):
        f = j / nt
        rr = r * (1 - 0.14 * f ** 1.6)
        for i in range(n + 1):
            a = TP * i / n
            q = rr * (1 - (0.055 * abs(math.sin(a * alur / 2)) if m.rinci else 0))
            P[j, i] = (x + q * math.sin(a), yb + (yt - yb) * f, z + q * math.cos(a))
    m.warna = w
    m.grid(P, k)
    m.putar([(r * 0.88, yt), (r * 0.96, yt + r * 0.08), (r * 0.88, yt + r * 0.16), (r * 0.95, yt + r * 0.30), (r * 1.22, yt + r * 0.62), (r * 1.26, yt + r * 0.68)], k, w, 24, (x, 0, z))
    m.balok(x - r * 1.35, x + r * 1.35, y1 - r * 0.37, y1, z - r * 1.35, z + r * 1.35, k, w, 0.012, "")


# ---------- masjid ----------
def utsmani(r):
    m = Mon("utsmani", r)
    # badan 24 x 24 x 10, serambi 24 x 8 x 6 di z -16
    m.dinding(-12, 12, -12, 12, 0, 10, GAMPING, BATU)
    m.lis(-12, 12, -12, 12, 0, ALAS, GAMPING, (204, 196, 180))
    m.lis(-12, 12, -12, 12, 10, KORNIS, GAMPING, BATU)
    m.balok(-12, 12, 9.9, 10.05, -12, 12, TIMBAL, TIMBALW, 0, "yxXzZ")
    for yaw, d in ((0, 12), (math.pi / 2, 12), (-math.pi / 2, 12)):
        for x in (-8, -4, 0, 4, 8):
            m.di2(0, 0, 0, yaw)
            m.o = m.R @ np.array([x, 0, 0])
            m.o = m.o + np.array([0, 1.5, 0])
            m.bukaan(1.35, 3.0, "runcing", d, 0.22, GAMPING, (232, 226, 210), kisi=(3, 6), kk=BESI, wk=(50, 48, 46))
            m.o = m.R @ np.array([x, 0, 0]) + np.array([0, 5.9, 0])
            m.bukaan(1.10, 2.1, "bundar", d, 0.18, GAMPING, (232, 226, 210), wi=(90, 110, 120), kisi=(4, 5), kk=GAMPING, wk=(214, 206, 190))
        m.di()
    if r:                                                        # penopang tegak di antara jendela
        for x in (-10, -6, -2, 2, 6, 10):
            for q in ((x - 0.28, x + 0.28, 12, 12.24), (12, 12.24, x - 0.28, x + 0.28), (-12.24, -12, x - 0.28, x + 0.28)):
                m.balok(q[0], q[1], 0.7, 9.2, q[2], q[3], GAMPING, BATU, 0.02, "y")
    # serambi: lima lengkung di atas kolom, atap datar bertimbal, lima kubah kecil
    m.balok(-12, 12, 0, 0.45, -20.2, -12, GRANIT, (182, 178, 170), 0.02, "yZ")
    tangga(m, -11, 11, -20.2, 3)
    X = np.linspace(-11.4, 11.4, 6)
    for x in X:
        kolom(m, x, -19.4, 0.45, 3.35, 0.24, GRANIT, (196, 190, 182), 0)
    lb = X[1] - X[0]
    for q in range(5):                                           # muka lengkung serambi
        cx = (X[q] + X[q + 1]) / 2
        A = m.lengkung(lb - 0.42, 1.95, "runcing")
        m.warna = (228, 220, 204)
        for sz, zz in ((-1, -19.72), (1, -19.08)):
            for i in range(1, len(A) - 2):
                a, b = A[i], A[i + 1]
                P = [(cx + a[0], 3.35 + a[1], zz), (cx + a[0], 6.0, zz), (cx + b[0], 6.0, zz), (cx + b[0], 3.35 + b[1], zz)]
                n = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
                m.segi(P if n[2] * sz > 0 else P[::-1], GAMPING, (0, 0, sz))
            for e, f in ((X[q], cx - (lb - 0.42) / 2), (cx + (lb - 0.42) / 2, X[q + 1])):
                P = [(e, 3.35, zz), (f, 3.35, zz), (f, 6.0, zz), (e, 6.0, zz)]
                m.segi(P if sz > 0 else P[::-1], GAMPING, (0, 0, sz))
        for i in range(1, len(A) - 2):                            # sisi bawah lengkung, batu berselang dua warna
            a, b = A[i], A[i + 1]
            m.warna = (150, 88, 70) if i % 2 else (232, 226, 212)
            n = -np.array([(a + b)[0] / 2, (a + b)[1] / 2 - 0.4, 0])
            P = [(cx + a[0], 3.35 + a[1], -19.72), (cx + b[0], 3.35 + b[1], -19.72), (cx + b[0], 3.35 + b[1], -19.08), (cx + a[0], 3.35 + a[1], -19.08)]
            m.segi(P if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])), n) > 0 else P[::-1], GAMPING, n / np.linalg.norm(n))
        m.kubah(1.85, 6.12, TIMBAL, TIMBALW, 8, (cx, -16.2), 0.80, 24)
        m.alem(cx, 6.12 + 1.48, -16.2, 0.9, False)
    m.balok(-11.72, 11.72, 5.98, 6.0, -19.72, -12, PLESTER, (236, 230, 218), 0, "Yz")
    m.balok(-11.72, 11.72, 6.0, 6.12, -19.72, -12, TIMBAL, TIMBALW, 0, "yzZxX")
    for x0, x1 in ((-11.72, -11.4), (11.4, 11.72)):
        m.balok(x0, x1, 0.45, 6.0, -19.1, -12, GAMPING, BATU, 0, "yYZz")
    m.lis(-11.72, 11.72, -19.72, -11.6, 6.12, KORNIS_K, GAMPING, BATU)
    # portal masuk
    m.di2(0, 0.45, -12.0, math.pi)
    m.balok(-2.6, 2.6, 0, 5.2, 0, 0.35, GAMPING, (232, 226, 210), 0.03, "z")
    m.bukaan(2.2, 3.9, "runcing", 0.35, 0.30, GAMPING, (214, 206, 190), KAYU, (92, 62, 40), (4, 5), (70, 46, 30), 0.22)
    for x in (-8, -4, 4, 8):
        m.di2(x, 1.3, -12.0, math.pi)
        m.bukaan(1.3, 2.6, "runcing", 0.0, 0.2, GAMPING, (232, 226, 210), kisi=(3, 5), kk=BESI, wk=(50, 48, 46))
    m.di()
    # tambur dan kubah pusat: puncak 21,2 m seperti versi web
    m.balok(-9.9, 9.9, 10.0, 10.9, -9.9, 9.9, GAMPING, BATU, 0.05, "y")
    n = 24
    m.putar([(9.35, 10.3), (9.35, 10.45), (9.2, 10.5), (9.2, 11.95), (9.42, 12.05), (9.5, 12.2), (9.3, 12.3), (9.05, 12.32)], GAMPING, BATU, 48)
    for i in range(n if r else 0):
        a = TP * (i + 0.5) / n
        m.di((9.16 * math.sin(a), 10.62, 9.16 * math.cos(a)), a)
        m.bukaan(0.72, 1.20, "bundar", 0.0, 0.12, GAMPING, (232, 226, 210), wi=(96, 112, 122), kisi=(3, 3), kk=GAMPING, wk=(210, 204, 190), tebal=0.10)
        a = TP * i / n
        m.di((9.2 * math.sin(a), 0, 9.2 * math.cos(a)), a)
        m.balok(-0.22, 0.22, 10.5, 12.0, 0, 0.32, GAMPING, BATU, 0.02, "zy")
    m.di()
    m.alem(0, m.kubah(9.0, 12.3, TIMBAL, TIMBALW, 24, tinggi=0.985, n=64) - 0.05, 0, 2.7)
    for e in (0, math.pi):                                        # dua setengah kubah
        q = (0, 6 * math.cos(e))
        m.putar([(6.15, 10.05), (6.15, 10.4), (6.0, 10.5)], GAMPING, BATU, 24, (q[0], 0, q[1]), e - math.pi / 2, e + math.pi / 2)
        m.kubah(6.0, 10.45, TIMBAL, TIMBALW, 11, q, 0.93, 28, 0.0, e - math.pi / 2, e + math.pi / 2)
    for x in (-8.5, 8.5):
        for z in (-8.5, 8.5):
            m.putar([(2.95, 10.0), (2.95, 10.7), (3.05, 10.78), (2.8, 10.86)], GAMPING, BATU, 16, (x, 0, z), sisi=True)
            m.alem(x, m.kubah(2.8, 10.8, TIMBAL, TIMBALW, 12, (x, z), 0.92, 24) - 0.03, z, 1.1, False)
    # dua menara pensil 38 m + kerucut 9 m
    for x in (-14.5, 14.5):
        c = (x, 0, -20.5)
        m.balok(x - 1.75, x + 1.75, 0, 5.2, -22.25, -18.75, GAMPING, BATU, 0.04, "y")
        m.putar([(1.95, 5.2), (1.45, 7.4), (1.45, 7.6), (1.35, 7.7)], GAMPING, BATU, 16, c, sisi=True)
        nb = 16
        for y0, y1, r0 in ((7.7, 24.0, 1.33), (25.8, 31.0, 1.22), (32.8, 38.0, 1.12)):
            m.putar([(r0, y0), (r0 - 0.03, y1)], GAMPING, BATU, nb, c, sisi=True)
            if r:
                for i in range(nb):
                    a = TP * i / nb
                    m.warna = (228, 221, 205)
                    m.pipa([(x + r0 * math.sin(a), y0, c[2] + r0 * math.cos(a)), (x + (r0 - 0.03) * math.sin(a), y1, c[2] + (r0 - 0.03) * math.cos(a))], 0.055, GAMPING, 6, False)
        for y, r0 in ((24.0, 1.32), (31.0, 1.22)):               # balkon di atas mukarnas
            for j in range(4 if r else 1):
                rr = r0 + 0.10 + 0.17 * j if r else r0 + 0.4
                m.putar([(rr - 0.12, y + j * 0.24), (rr + 0.04, y + j * 0.24 + 0.05), (rr + 0.10, y + j * 0.24 + 0.24)], GAMPING, BATU, 32, c)
                for i in range(20 if r else 0):
                    a = TP * (i + 0.5 * (j % 2)) / 20
                    m.di((x + (rr + 0.06) * math.sin(a), y + j * 0.24, c[2] + (rr + 0.06) * math.cos(a)), a)
                    m.balok(-0.05, 0.05, 0.02, 0.24, -0.06, 0.07, GAMPING, (232, 226, 212), 0.015, "")
                    m.di()
            yb = y + 0.98
            R = r0 + 0.78
            m.putar([(R - 0.1, yb - 0.02), (R, yb), (R, yb + 0.14), (r0, yb + 0.16)], GAMPING, BATU, 32, c)
            for i in range(16):                                   # pagar batu berukir
                a = TP * i / 16
                m.di((x + (R - 0.08) * math.sin(a), yb + 0.14, c[2] + (R - 0.08) * math.cos(a)), a)
                L = (R - 0.08) * math.sin(math.pi / 16)
                m.balok(-L, L, 0.80, 0.92, -0.06, 0.06, GAMPING, BATU, 0.012, "xX")
                m.balok(-0.07, 0.07, 0, 0.86, -0.07, 0.07, GAMPING, BATU, 0.012, "yY")
                if r:
                    for q in range(1, 5):
                        xx = -L + 2 * L * q / 5
                        m.balok(xx - 0.022, xx + 0.022, 0, 0.80, -0.025, 0.025, GAMPING, BATU, 0, "yY")
                m.di()
            m.di((x, yb + 0.14, c[2] - r0 + 0.02), math.pi)
            m.bukaan(0.62, 1.7, "bundar", 0.0, 0.08, GAMPING, BATU, KAYU, (84, 58, 40), None, tebal=0.06)
            m.di()
        m.putar([(1.12, 38.0), (1.38, 38.25), (1.45, 38.3), (1.45, 38.42), (1.36, 38.5)], GAMPING, BATU, 24, c)
        m.putar([(1.40, 38.45), (1.28, 38.9), (0.72, 43.0), (0.16, 47.2), (0.0, 47.3)], TIMBAL, TIMBALW, 24, c)
        if r:
            for i in range(12):
                a = TP * i / 12
                m.warna = (120, 130, 140)
                m.pipa([(x + q * math.sin(a), y, c[2] + q * math.cos(a)) for q, y in ((1.41, 38.46), (1.29, 38.9), (0.73, 43.0), (0.17, 47.2))], 0.028, TIMBAL, 5, False)
        m.alem(x, 47.2, c[2], 2.4)
    return m


def maroko(r):
    m = Mon("maroko", r)
    OK, OKT = (232, 208, 164), (214, 186, 138)
    m.dinding(-14, 14, -11, 11, 0, 8, PLESTER, OK)
    m.lis(-14, 14, -11, 11, 0, [(0.10, 0), (0.10, 1.05), (0.0, 1.10)], KERAMIK, HIJAU)
    m.lis(-14, 14, -11, 11, 8, [(0.0, -0.95), (0.08, -0.92), (0.08, -0.40)], KERAMIK, HIJAU)
    m.lis(-14, 14, -11, 11, 8, [(0.08, -0.40), (0.16, -0.34), (0.30, -0.10), (0.32, 0.0), (-0.3, 0.02)], KAYU, (120, 78, 46))
    # atap limas genteng hijau 28,6 x 22,6 x 3,6
    a, b, y0, y1 = 14.5, 11.5, 7.98, 11.6
    for P in ([(-a, y0, b), (a, y0, b), (0, y1, 0)], [(a, y0, b), (a, y0, -b), (0, y1, 0)], [(a, y0, -b), (-a, y0, -b), (0, y1, 0)], [(-a, y0, -b), (-a, y0, b), (0, y1, 0)]):
        m.warna = HIJAU
        m.segi(P, GENTENG)
        m.warna = (150, 104, 62)
        m.segi([(p[0], p[1] - 0.04, p[2]) for p in P][::-1], KAYU)
        p, q = np.array(P[0]), np.array(P[1])
        if r:                                                    # ujung genteng bulat di tepi
            n = int(np.linalg.norm(q - p) / 0.24)
            for i in range(n):
                o = p + (q - p) * (i + 0.5) / n
                d = (q - p) / np.linalg.norm(q - p)
                m.di(o, math.atan2(-d[2], d[0]))
                m.warna = (44, 124, 92) if i % 2 else (34, 102, 74)
                m.kotak(-0.085, 0.085, -0.05, 0.05, -0.35, 0.05, GENTENG, 0.03, "z")
            m.di()
        m.warna = (32, 98, 72)
        m.pipa([p, (0, y1 + 0.03, 0)], 0.13, GENTENG, 8)
    m.alem(0, y1, 0, 1.8, False)
    for yaw, d, X in ((0, 11, (-10.5, -7, -3.5, 0, 3.5, 7, 10.5)), (math.pi / 2, 14, (-8, -4, 0, 4, 8)), (-math.pi / 2, 14, (-8, -4, 0, 4, 8)), (math.pi, 11, (-11, -7, 7, 11))):
        for x in X:
            if yaw == math.pi and x < -6:                         # kerangka diputar: -x = sisi menara (+11)
                continue
            m.di2(0, 0, 0, yaw)
            m.o = m.R @ np.array([x, 0, 0]) + np.array([0, 2.0, 0])
            m.balok(-1.05, 1.05, -0.25, 4.1, d, d + 0.05, KERAMIK, (52, 96, 128), 0.0, "z")
            m.bukaan(1.15, 3.2, "tapal", d + 0.05, 0.26, PLESTER, (240, 224, 190), wi=(80, 92, 96), kisi=(4, 7), kk=KAYU, wk=(96, 62, 38), tebal=0.12)
    # portal depan: bingkai keramik, lengkung tapal kuda besar, atap kecil genteng
    m.di2(0, 0, -11, math.pi)
    m.balok(-3.4, 3.4, 0, 6.6, 0, 0.9, PLESTER, (240, 222, 184), 0.03, "yz")
    m.balok(-2.9, 2.9, 0.3, 6.1, 0.9, 0.95, KERAMIK, (40, 98, 120), 0, "z")
    m.bukaan(3.0, 5.0, "tapal", 0.95, 0.42, PLESTER, (244, 230, 198), KAYU, (104, 66, 38), (6, 9), (150, 116, 60), 0.20, EMAS)
    m.warna = HIJAU
    m.segi([(-3.9, 6.55, 1.75), (3.9, 6.55, 1.75), (3.5, 7.35, 0.0), (-3.5, 7.35, 0.0)], GENTENG)
    for sg in (-1, 1):
        P = [(sg * 3.9, 6.55, 1.75), (sg * 3.5, 7.35, 0.0), (sg * 3.5, 6.55, 0.0)]
        m.segi(P if sg < 0 else P[::-1], KAYU)
        if r:
            for q in range(3):
                m.balok(sg * 3.2 - 0.09, sg * 3.2 + 0.09, 5.5 + q * 0.34, 5.8 + q * 0.34, 0.9, 1.05 + q * 0.28, KAYU, (120, 78, 46), 0.02, "z")
    m.balok(-3.8, 3.8, 6.45, 6.56, 0.0, 1.7, KAYU, (120, 78, 46), 0.01, "")
    m.di()
    tangga(m, -3.6, 3.6, -11.9, 3)
    # menara persegi 5,6 m setinggi 30 m di (11, -14)
    x, z, h = 11.0, -14.0, 2.8
    m.dinding(x - h, x + h, z - h, z + h, 0, 30, PLESTER, OK)
    m.lis(x - h, x + h, z - h, z + h, 0, [(0.12, 0), (0.12, 1.05), (0.0, 1.10)], KERAMIK, HIJAU)
    for i in range(4):                                           # ukiran jala lengkung (sebka) dan jendela kembar
        yaw = i * math.pi / 2
        f = lambda px, py: (m.di2(x, 0, z, yaw), setattr(m, "o", m.R @ np.array([px, 0, 0]) + np.array([x, py, z])))
        f(0, 0)
        m.balok(-2.3, 2.3, 12.0, 20.6, h, h + 0.06, PLESTER, OKT, 0, "z")
        if r:
            for q in range(6):
                for c in range(5 - (q % 2)):
                    f(-1.84 + 0.92 * c + 0.46 * (q % 2), 12.25 + q * 1.36)
                    A = m.lengkung(0.88, 1.36, "runcing", 8)
                    m.warna = (244, 228, 192)
                    m.pipa([(p[0], p[1], h + 0.10) for p in A], 0.055, PLESTER, 5, False)
        for yy in (4.0, 8.0, 23.4):
            for px in (-0.72, 0.72):
                f(px, yy)
                m.bukaan(0.95, 2.6, "tapal", h, 0.18, PLESTER, (244, 230, 198), wi=(56, 60, 62), kisi=(3, 6), kk=KAYU, wk=(96, 62, 38), tebal=0.10)
    m.di()
    for y in (22.0, 27.5):
        m.lis(x - h, x + h, z - h, z + h, y, [(0.0, -0.55), (0.14, -0.5), (0.14, 0.5), (0.0, 0.55)], KERAMIK, HIJAU)
    m.lis(x - h, x + h, z - h, z + h, 30, [(0.0, -0.2), (0.32, 0.0), (0.38, 0.3), (0.38, 0.6), (-0.1, 0.62)], PLESTER, OKT)
    m.balok(x - h, x + h, 30.0, 30.3, z - h, z + h, PLESTER, OKT, 0, "yxXzZ")
    for i in range(4):                                           # mahkota bertangga
        m.di2(x, 30.6, z, i * math.pi / 2)
        for q in range(6):
            c = -2.75 + 1.1 * q
            for w, a0, a1 in ((0.42, 0, 0.36), (0.28, 0.36, 0.68), (0.14, 0.68, 0.98)):
                m.balok(c - w, c + w, a0, a1, 2.74, 3.06, PLESTER, OK, 0.012, "y")
    m.di()
    m.dinding(x - 1.3, x + 1.3, z - 1.3, z + 1.3, 30.3, 35.5, PLESTER, OK)
    for i in range(4):
        m.di2(x, 31.2, z, i * math.pi / 2)
        m.bukaan(1.2, 2.9, "tapal", 1.3, 0.24, KERAMIK, HIJAU, wi=(56, 60, 62), kisi=(3, 5), kk=KAYU, wk=(96, 62, 38), tebal=0.10)
    m.di()
    m.lis(x - 1.3, x + 1.3, z - 1.3, z + 1.3, 35.5, [(0.0, -0.4), (0.16, -0.3), (0.2, 0.0), (0.0, 0.02)], KERAMIK, HIJAU)
    yb, yt, q = 35.5, 37.7, 1.55
    for P in ([(-q, yb, q), (q, yb, q), (0, yt, 0)], [(q, yb, q), (q, yb, -q), (0, yt, 0)], [(q, yb, -q), (-q, yb, -q), (0, yt, 0)], [(-q, yb, -q), (-q, yb, q), (0, yt, 0)]):
        m.warna = HIJAU
        m.segi([(p[0] + x, p[1], p[2] + z) for p in P], GENTENG)
    m.warna = EMASW                                               # jamur: tiga bola emas
    m.putar([(0.05, 37.5), (0.05, 38.0)], EMAS, EMASW, 12, (x, 0, z))
    for y, rr in ((38.15, 0.34), (38.85, 0.27), (39.45, 0.20)):
        m.putar([(rr * math.sin(t), y - rr * math.cos(t)) for t in np.linspace(0.05, math.pi - 0.05, 9)], EMAS, EMASW, 16, (x, 0, z))
    m.putar([(0.04, 39.6), (0.03, 40.2), (0.0, 40.25)], EMAS, EMASW, 8, (x, 0, z))
    return m


def saudi(r):
    m = Mon("saudi", r)
    W, W2 = (244, 240, 232), (226, 220, 208)
    m.dinding(-13, 13, -13, 13, 0, 9, PLESTER, W)
    m.lis(-13, 13, -13, 13, 0, [(0.12, 0), (0.12, 0.8), (0.0, 0.86)], GRANIT, (178, 168, 152))
    m.lis(-13, 13, -13, 13, 9, [(0.0, -0.5), (0.10, -0.45), (0.10, -0.25), (0.25, -0.1), (0.25, 0.55), (-0.15, 0.58), (-0.15, 0.0)], PLESTER, W)
    m.balok(-12.9, 12.9, 8.9, 9.02, -12.9, 12.9, PLESTER, W2, 0, "yxXzZ")
    for yaw in (0, math.pi / 2, -math.pi / 2, math.pi):
        for x in (-10, -6, -2, 2, 6, 10):
            if yaw == math.pi and abs(x) < 5:
                continue
            m.di2(0, 0, 0, yaw)
            m.o = m.R @ np.array([x, 0, 0]) + np.array([0, 1.3, 0])
            m.balok(-1.25, 1.25, -0.2, 6.3, 13, 13.10, PLESTER, W, 0.02, "z")
            m.bukaan(1.5, 5.7, "runcing", 13.10, 0.20, PLESTER, W2, wi=(84, 104, 112), kisi=(6, 16), kk=PLESTER, wk=(238, 232, 220), tebal=0.10)
    m.di2(0, 0, -13, math.pi)                                       # portal: relung besar berbingkai
    m.balok(-4.2, 4.2, 0, 8.2, 0, 1.1, PLESTER, W, 0.03, "yz")
    m.balok(-3.7, 3.7, 0.3, 7.7, 1.1, 1.14, GRANIT, (206, 194, 170), 0, "z")
    m.bukaan(3.4, 6.4, "runcing", 1.14, 0.40, PLESTER, W, KAYU, (112, 78, 48), (6, 10), (190, 152, 84), 0.2, EMAS)
    m.di()
    tangga(m, -4.2, 4.2, -14.1, 3)
    m.balok(-9.2, 9.2, 9.0, 9.35, -9.2, 9.2, PLESTER, W, 0.04, "y")
    m.putar([(8.6, 9.3), (8.6, 9.5), (8.3, 9.55), (8.3, 10.85), (8.5, 10.95), (8.5, 11.05), (8.1, 11.1)], PLESTER, W, 48)
    for i in range(20 if r else 0):
        a = TP * i / 20
        m.di((8.27 * math.sin(a), 9.62, 8.27 * math.cos(a)), a)
        m.bukaan(0.75, 1.1, "runcing", 0.0, 0.10, PLESTER, W2, wi=(84, 104, 112), kisi=(3, 3), kk=PLESTER, wk=W, tebal=0.08)
    m.di()
    y = m.kubah(8.0, 11.05, PLESTER, W, 0, tinggi=0.995, n=64)
    if r:                                                         # pita timbul berliku di kaki dan rusuk halus kubah
        for i in range(32):
            a = TP * i / 32
            m.warna = W2
            m.pipa([(8.02 * math.cos(q) * math.sin(a), 11.05 + 7.98 * math.sin(q), 8.02 * math.cos(q) * math.cos(a)) for q in np.linspace(0.05, 1.45, 12)], 0.045, PLESTER, 5, False)
    m.alem(0, y - 0.05, 0, 2.4)
    for x in (-9, 9):
        for z in (-9, 9):
            m.putar([(2.4, 9.0), (2.4, 9.55), (2.5, 9.6), (2.2, 9.66)], PLESTER, W, 24, (x, 0, z))
            m.alem(x, m.kubah(2.2, 9.62, PLESTER, W, 0, (x, z), 1.0, 28) - 0.03, z, 1.0, False)
    for x in (-15.5, 15.5):
        c = (x, 0, -14)
        m.balok(x - 2.1, x + 2.1, 0, 6.0, -16.1, -11.9, PLESTER, W, 0.04, "y")
        m.lis(x - 2.1, x + 2.1, -16.1, -11.9, 0, [(0.10, 0), (0.10, 0.8), (0.0, 0.86)], GRANIT, (178, 168, 152))
        m.lis(x - 2.1, x + 2.1, -16.1, -11.9, 6.0, [(0.0, -0.4), (0.22, -0.1), (0.22, 0.1), (-0.3, 0.12)], PLESTER, W)
        m.putar([(1.85, 6.1), (1.75, 20.0)], PLESTER, W, 8, c, sisi=True)
        m.putar([(1.62, 21.0), (1.55, 28.0)], PLESTER, W, 8, c, sisi=True)
        m.putar([(1.38, 29.0), (1.15, 35.6), (1.36, 35.8), (1.36, 36.05), (1.25, 36.1)], PLESTER, W, 8, c, sisi=True)
        for y, r0 in ((19.6, 1.75), (27.6, 1.55)):
            for j in range(3 if r else 1):
                m.putar([(r0 + 0.22 * j, y + 0.26 * j), (r0 + 0.22 * j + 0.24, y + 0.26 * j + 0.26)], PLESTER, W2, 8 if j % 2 else 16, c, sisi=True)
            R = r0 + 0.78
            m.putar([(R - 0.1, y + 0.8), (R, y + 0.82), (R, y + 1.0), (r0 - 0.3, y + 1.02)], PLESTER, W, 8, c, sisi=True)
            for i in range(8):
                a = TP * (i + 0.5) / 8
                L = (R - 0.05) * math.tan(math.pi / 8) * math.cos(math.pi / 8)
                q = (R - 0.05) * math.cos(math.pi / 8)
                m.di((x + q * math.sin(a), y + 1.0, c[2] + q * math.cos(a)), a)
                m.balok(-L, L, 0.86, 0.98, -0.07, 0.05, PLESTER, W, 0.01, "")
                m.balok(-L, L, 0.0, 0.10, -0.07, 0.05, PLESTER, W, 0, "xX")
                for q2 in range(7 if r else 2):
                    xx = -L + 2 * L * (q2 + 0.5) / (7 if r else 2)
                    m.balok(xx - 0.035, xx + 0.035, 0.10, 0.86, -0.045, 0.025, PLESTER, W, 0, "yY")
            m.di()
        for i in range(8):
            a = TP * (i + 0.5) / 8
            for yy, rr, wj, tj in ((9.0, 1.83, 0.55, 2.4), (14.0, 1.79, 0.55, 2.4), (22.6, 1.60, 0.5, 2.2), (30.6, 1.32, 0.55, 2.8)):
                if i % 2 and yy < 20:
                    continue
                q = rr * math.cos(math.pi / 8)
                m.di((x + q * math.sin(a), yy, c[2] + q * math.cos(a)), a)
                m.bukaan(wj, tj, "runcing", 0.0, 0.10, PLESTER, W2, wi=(66, 80, 86), kisi=(2, 5), kk=PLESTER, wk=W, tebal=0.07)
        m.di()
        m.alem(x, m.kubah(1.28, 36.05, PLESTER, W, 0, (x, -14), 1.05, 24, 0.25) - 0.03, -14, 1.9)
    return m


# ---------- gereja ----------
def gereja(r):
    """Gereja kayu putih: badan 16 x 30 x 11 m, bubungan searah z setinggi 14,3 m, menara 6 x 6 x 26 m di z -17 dengan puncak 33,8 m."""
    m = Mon("gereja", r)
    W, T = (238, 234, 224), (248, 246, 240)
    m.dinding(-8, 8, -15, 15, 0.6, 11, PAPAN, W)
    m.balok(-8.08, 8.08, 0, 0.6, -15.08, 15.08, GRANIT, (150, 146, 138), 0.02, "y")
    m.lis(-8, 8, -15, 15, 0.6, [(0.05, 0.0), (0.05, 0.32), (0.0, 0.34)], PLESTER, T)
    for z in (-15, 15):                                           # segitiga atap
        P = [(-8, 11, z), (8, 11, z), (0, 14.3, z)]
        m.warna = W
        m.segi(P if z > 0 else P[::-1], PAPAN)
    ye, xe, zr = 11 * 0.97, 8.8, 15.6
    mir = math.atan2(14.3 - ye, xe)
    for sg in (-1, 1):
        m.warna = (92, 96, 106)
        P = [(sg * xe, ye, -zr), (sg * xe, ye, zr), (0, 14.3, zr), (0, 14.3, -zr)]
        m.segi(P if sg < 0 else P[::-1], SABAK)
        m.warna = T
        Q = [(p[0], p[1] - 0.16, p[2]) for p in P]
        m.segi(Q[::-1] if sg < 0 else Q, PLESTER)
        m.balok(min(sg * xe, sg * (xe + 0.03)), max(sg * xe, sg * (xe + 0.03)), ye - 0.26, ye + 0.01, -zr, zr, PLESTER, T, 0, "")
        m.balok(min(sg * 8, sg * xe), max(sg * 8, sg * xe), ye - 0.28, ye - 0.24, -zr, zr, PLESTER, T, 0, "Y")
        m.balok(min(sg * 8.0, sg * 8.06), max(sg * 8.0, sg * 8.06), ye - 0.85, ye - 0.28, -15, 15, PLESTER, T, 0.01, "")
        for zz in (-zr, zr):                                       # lisplang miring
            a, b = np.array([sg * xe, ye, zz]), np.array([0, 14.3, zz])
            P = [a + [0, -0.30, 0], b + [0, -0.30, 0], b + [0, 0.02, 0], a + [0, 0.02, 0]]
            n = np.cross(P[1] - P[0], P[2] - P[0])
            m.warna = T
            m.segi(P if n[2] * zz > 0 else P[::-1], PLESTER, (0, 0, math.copysign(1, zz)))
        if r:
            for zz in np.arange(-14.4, 14.5, 0.9):                  # gigi lis
                m.balok(min(sg * 8.06, sg * 8.42), max(sg * 8.06, sg * 8.42), ye - 0.48, ye - 0.30, zz - 0.10, zz + 0.10, PLESTER, T, 0.01, "")
    m.balok(-0.16, 0.16, 14.24, 14.38, -zr, zr, SABAK, (80, 84, 92), 0.03, "")
    for x in (-8, 8):
        for z in (-15, 15):
            m.balok(min(x, x - math.copysign(0.55, x)) - 0.05, max(x, x - math.copysign(0.55, x)) + 0.05, 0.6, 10.4, min(z, z - math.copysign(0.55, z)) - 0.05, max(z, z - math.copysign(0.55, z)) + 0.05, PLESTER, T, 0.012, "yY")
    for yaw in (math.pi / 2, -math.pi / 2):
        for i in range(6):
            m.di2(0, 0, 0, yaw)
            m.o = m.R @ np.array([-12.5 + 5.0 * i, 0, 0]) + np.array([0, 2.4, 0])
            m.bukaan(1.45, 6.3, "bundar", 8.0, 0.17, PLESTER, T, wi=(92, 104, 112), kisi=(4, 14), kk=PLESTER, wk=T, tebal=0.07)
            m.balok(-0.95, 0.95, -0.12, 0.0, 8.0, 8.16, PLESTER, T, 0.015, "z")
            if r:
                m.balok(-0.12, 0.12, 6.15, 6.62, 8.0, 8.12, PLESTER, T, 0.015, "z")
    m.di2(0, 0.6, 15, 0)
    m.bukaan(1.3, 2.5, "bundar", 0.0, 0.15, PLESTER, T, KAYU, (96, 40, 32), (2, 4), (84, 34, 28), 0.07)
    m.di()
    # menara
    x0, x1, z0, z1 = -3, 3, -20, -14
    m.dinding(x0, x1, z0, z1, 0.6, 17.2, PAPAN, W)
    m.balok(x0 - 0.08, x1 + 0.08, 0, 0.6, z0 - 0.08, z1, GRANIT, (150, 146, 138), 0.02, "y")
    m.lis(x0, x1, z0, z1, 17.2, KORNIS, PLESTER, T)
    m.dinding(x0 + 0.35, x1 - 0.35, z0 + 0.35, z1 - 0.35, 17.2, 26, PAPAN, W)
    m.lis(x0 + 0.35, x1 - 0.35, z0 + 0.35, z1 - 0.35, 26, KORNIS, PLESTER, T)
    for y0, y1, e in ((0.6, 16.45, 0.0), (17.3, 25.25, 0.35)):
        for x in (x0 + e, x1 - e):
            for z in (z0 + e, z1 - e):
                a, b = math.copysign(0.5, x), math.copysign(0.5, z + 17)
                m.balok(min(x, x - a) - 0.05, max(x, x - a) + 0.05, y0, y1, min(z, z - b) - 0.05, max(z, z - b) + 0.05, PLESTER, T, 0.012, "yY")
    for i in range(4):
        yaw = i * math.pi / 2
        m.di((0, 18.6, -17), yaw)                                   # ruang lonceng berkisi
        m.bukaan(1.9, 5.4, "bundar", 2.65, 0.22, PLESTER, T, KAYU, (196, 192, 182), None, tebal=0.10, lubang=0.01)
        n = 16 if r else 5
        for q in range(n):
            y = 0.05 + 4.3 * q / n
            h = 4.3 / n
            m.warna = (222, 218, 208)
            m.segi([(-0.94, y, 2.74), (0.94, y, 2.74), (0.94, y + h, 2.67), (-0.94, y + h, 2.67)], PAPAN, (0, 0.4, 0.92))
        if i in (1, 2, 3):
            m.di((0, 13.2, -17), yaw)                               # muka jam
            m.balok(-1.25, 1.25, -1.25, 1.25, 3.0, 3.08, PLESTER, T, 0.02, "z")
            m.warna = (28, 28, 30)
            nn = 40 if r else 16
            A = [(1.02 * math.cos(t), 1.02 * math.sin(t), 3.085) for t in np.linspace(0, TP, nn + 1)[:-1]]
            m.segi(A, BESI, (0, 0, 1))
            m.warna = EMASW
            m.pipa([(1.04 * math.cos(t), 1.04 * math.sin(t), 3.09) for t in np.linspace(0, TP, nn + 1)], 0.04, EMAS, 6, False)
            for h in range(12):
                a = h * math.pi / 6
                m.R0 = m.R
                c, q = math.cos(a), math.sin(a)
                P = [(0.80 * c - 0.03 * q, 0.80 * q + 0.03 * c), (0.80 * c + 0.03 * q, 0.80 * q - 0.03 * c), (0.95 * c + 0.03 * q, 0.95 * q - 0.03 * c), (0.95 * c - 0.03 * q, 0.95 * q + 0.03 * c)]
                m.segi([(*p, 3.092) for p in P], EMAS, (0, 0, 1))
            for a, L, w in ((math.radians(90 - 305), 0.52, 0.045), (math.radians(90 - 60), 0.80, 0.03)):       # pukul 10.10
                c, q = math.cos(a), math.sin(a)
                m.segi([(-0.10 * c - w * q, -0.10 * q + w * c, 3.10), (-0.10 * c + w * q, -0.10 * q - w * c, 3.10), (L * c, L * q, 3.10)], EMAS, (0, 0, 1))
        if i != 0:
            m.di((0, 7.6, -17), yaw)
            m.bukaan(1.2, 3.4, "bundar", 3.0, 0.16, PLESTER, T, wi=(92, 104, 112), kisi=(3, 7), kk=PLESTER, wk=T, tebal=0.07)
    m.di2(0, 0.6, -20, math.pi)                                      # pintu ganda dengan jendela kipas dan kepala segitiga
    m.bukaan(2.3, 4.1, "bundar", 0.0, 0.28, PLESTER, T, KAYU, (110, 34, 28), None, tebal=0.16, lubang=0.03)
    for sg in (-1, 1):
        for y0, y1 in ((0.25, 1.15), (1.35, 2.65)):
            a, b = sorted((sg * 0.12, sg * 1.02))
            m.balok(a, b, y0, y1, 0.03, 0.065, KAYU, (122, 40, 33), 0.02, "z")
        m.balok(min(sg * 0.05, sg * 0.10), max(sg * 0.05, sg * 0.10), 1.15, 1.45, 0.05, 0.11, EMAS, EMASW, 0.01, "z")
    m.balok(-1.15, 1.15, 2.85, 2.95, 0.03, 0.10, PLESTER, T, 0.01, "z")
    m.di2(0, 0, 0)
    tangga(m, -1.7, 1.7, -20.1, 4)
    e, yb, yt = 2.65 + 0.42, 26.06, 33.8                             # puncak limas segi delapan
    m.putar([(e * 1.30, yb), (e * 0.98, yb + 0.9)], SABAK, (84, 90, 98), 8, (0, 0, -17), math.pi / 8, TP + math.pi / 8, sisi=True)
    m.putar([(e * 0.98, yb + 0.9), (0.10, yt), (0.0, yt)], SABAK, (84, 90, 98), 8, (0, 0, -17), math.pi / 8, TP + math.pi / 8, sisi=True)
    m.putar([(0.05, yt - 0.1), (0.05, yt + 0.3), (0.16, yt + 0.42), (0.05, yt + 0.55), (0.04, yt + 0.6)], EMAS, EMASW, 12, (0, 0, -17))
    m.balok(-0.05, 0.05, yt + 0.55, yt + 2.0, -17.05, -16.95, EMAS, EMASW, 0.01, "")
    m.balok(-0.42, 0.42, yt + 1.35, yt + 1.45, -17.05, -16.95, EMAS, EMASW, 0.01, "")
    return m


# ---------- balai distrik: aula 40 x 26 x 11 m, serambi enam kolom di muka -z ----------
def _balai(nama, r, berkubah):
    m = Mon(nama, r)
    B = (226, 218, 200)
    zd, W, D = 3.0, 20.0, 13.0
    z0, z1 = zd - D, zd + D
    m.dinding(-W, W, z0, z1, 0, 11, GAMPING, B)
    m.lis(-W, W, z0, z1, 0, [(0.25, 0), (0.25, 1.1), (0.15, 1.25), (0.0, 1.3)], GAMPING, (204, 196, 178))
    m.lis(-W, W, z0, z1, 10.2, KORNIS, GAMPING, B)
    m.lis(-W, W, z0, z1, 11, [(0.0, -0.75), (0.0, 0.0), (0.08, 0.02), (0.08, 0.18), (-0.35, 0.2), (-0.35, -0.6)], GAMPING, B)
    m.balok(-W, W, 10.35, 10.4, z0, z1, TIMBAL, TIMBALW, 0, "yxXzZ")
    zf = z0 - 3.5                                                    # pusat kolom, sama dengan versi web
    for yaw, d, X in ((0, z1, np.linspace(-17, 17, 9)), (math.pi / 2, W, zd * -1 + np.linspace(-9.6, 9.6, 5)), (-math.pi / 2, W, zd + np.linspace(-9.6, 9.6, 5)), (math.pi, -z0, np.array([-18.0, -14.6, 14.6, 18.0]) * 0.985)):
        for x in X:
            for yy, h, js in ((1.7, 4.1, "bundar"), (7.0, 2.2, "bundar")):
                m.di2(0, 0, 0, yaw)
                m.o = m.R @ np.array([x, 0, 0]) + np.array([0, yy, 0])
                m.bukaan(1.65, h, js, d, 0.24, GAMPING, (236, 229, 212), wi=(80, 92, 100), kisi=(3, 6 if h > 3 else 3), kk=PLESTER, wk=(230, 226, 214), tebal=0.16)
                m.balok(-1.15, 1.15, -0.22, 0.0, d, d + 0.26, GAMPING, B, 0.02, "z")
    m.di()
    for x in np.linspace(-19.7, 19.7, 2):                              # pilaster sudut
        for z in (z0, z1):
            m.balok(x - 0.5, x + 0.5, 1.3, 9.5, z - 0.22, z + 0.22, GAMPING, B, 0.02, "yY")
    lx = 40 * 0.41
    m.balok(-lx, lx, 0, 0.9, zf - 1.2, z0, GRANIT, (180, 176, 168), 0.02, "yZ")
    tangga(m, -lx + 1.5, lx - 1.5, zf - 1.2, 6, l=0.36)
    for q in range(6):
        x = -14.4 + q * 5.76
        kolom(m, x, zf, 0.9, 9.0, 0.62, GAMPING, B, 20)
        m.balok(x - 0.55, x + 0.55, 0.9, 9.0, z0 - 0.25, z0, GAMPING, B, 0.02, "yYZ")
    zt = zf + 0.5                                                      # balok atas dan segitiga (web: 1,2 m, lalu limas 2,4 m)
    m.balok(-lx, lx, 9.0, 9.55, zt - 3.0, z0 + 0.0, GAMPING, B, 0.02, "Z")
    m.balok(-lx + 0.06, lx - 0.06, 9.55, 10.05, zt - 2.94, z0, GAMPING, (232, 225, 208), 0.01, "yYZ")
    m.lis(-lx, lx, zt - 3.0, z0 + 0.3, 10.2, [(-0.06, -0.16), (0.10, -0.10), (0.34, 0.02), (0.40, 0.14), (0.40, 0.24), (-0.4, 0.26)], GAMPING, B)
    if r:
        for x in np.arange(-lx + 0.3, lx - 0.1, 0.52):                   # gigi di bawah lis
            m.balok(x - 0.13, x + 0.13, 9.90, 10.08, zt - 3.12, zt - 2.94, GAMPING, B, 0.012, "Z")
    ya, h = 10.42, 2.55
    for zz, sg in ((zt - 2.9, -1),):
        m.warna = (232, 225, 208)
        P = [(-lx - 0.3, ya, zz), (lx + 0.3, ya, zz), (0, ya + h, zz)]
        m.segi(P[::-1], GAMPING)
    for sg in (-1, 1):                                                  # lis miring segitiga dan bidang atap timbal
        a, b = np.array([sg * (lx + 0.45), ya - 0.02, 0]), np.array([0, ya + h + 0.02, 0])
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([-d[1], d[0], 0]) * (-sg) if (np.array([-d[1], d[0], 0]) * (-sg))[1] > 0 else np.array([-d[1], d[0], 0]) * sg
        f = lambda t, u, z: tuple(a + (b - a) * t + n * u + [0, 0, z])
        m.warna = B
        for u0, u1, e in ((0.0, 0.16, 0.22), (0.16, 0.34, 0.42)):
            for P in ([f(0, u0, zt - 2.9 - e), f(1, u0, zt - 2.9 - e), f(1, u1, zt - 2.9 - e), f(0, u1, zt - 2.9 - e)], [f(0, u0, zt - 2.9 - e), f(1, u0, zt - 2.9 - e), f(1, u0, zt - 2.9), f(0, u0, zt - 2.9)]):
                q = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
                arah = np.array([0, 0, -1.0]) if abs(P[0][2] - P[2][2]) < 1e-6 else -n
                m.segi(P if np.dot(q, arah) > 0 else P[::-1], GAMPING, arah)
        m.warna = TIMBALW
        P = [f(0, 0.34, zt - 3.32), f(1, 0.34, zt - 3.32), f(1, 0.34, z0 + 2.0), f(0, 0.34, z0 + 2.0)]
        q = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
        m.segi(P if np.dot(q, n) > 0 else P[::-1], TIMBAL, n)
    m.di((0, ya + 0.95, zt - 2.9), math.pi)                              # lencana bundar: gandum dan cincin stasiun
    m.putar([(0.0, 0.0)], GAMPING)
    for rr, t in ((0.78, 0.07), (0.62, 0.035)):
        m.warna = EMASW
        m.pipa([(rr * math.cos(a), rr * math.sin(a), 0.05) for a in np.linspace(0, TP, 41 if r else 17)], t, EMAS, 8, False)
    if r:
        for sg in (-1, 1):
            for q in range(6):
                y = -0.38 + q * 0.14
                a = sg * 0.55
                p = np.array([sg * (0.05 + 0.02 * q), y, 0.05])
                m.pipa([p, p + [0.17 * math.sin(a) * 1.3, 0.17 * math.cos(a), 0.0]], [0.045, 0.012], EMAS, 6)
        m.pipa([(0, -0.5, 0.04), (0, 0.45, 0.04)], 0.018, EMAS, 6)
    m.di2(0, 0.9, z0, math.pi)                                           # tiga pintu perunggu
    for x, w, h2 in ((-5.76, 1.9, 4.2), (0, 2.6, 5.4), (5.76, 1.9, 4.2)):
        m.o = np.array([x, 0.9, z0])
        m.bukaan(w, h2, "bundar", 0.0, 0.34, GAMPING, (236, 229, 212), EMAS, (92, 70, 46), (4, 7), (120, 92, 58), 0.24, EMAS, 0.04)
    m.di()
    if berkubah:
        c = (0, 0, 3)
        m.balok(-7.4, 7.4, 10.4, 11.4, -4.4, 10.4, GAMPING, B, 0.05, "y")
        m.putar([(6.9, 11.4), (6.9, 11.7), (6.4, 11.8), (6.4, 13.6), (6.75, 13.75), (6.85, 13.95), (6.4, 14.05), (6.1, 14.08)], GAMPING, B, 56, c)
        n = 20
        for i in range(n):
            a = TP * i / n
            m.di((6.42 * math.sin(a), 0, 3 + 6.42 * math.cos(a)), a)
            m.balok(-0.16, 0.16, 11.75, 13.65, 0, 0.24, GAMPING, B, 0.02, "zyY")
            if r:
                a = TP * (i + 0.5) / n
                m.di((6.38 * math.sin(a), 11.95, 3 + 6.38 * math.cos(a)), a)
                m.bukaan(0.85, 1.35, "bundar", 0.0, 0.10, GAMPING, (236, 229, 212), wi=(80, 92, 100), kisi=(2, 3), kk=PLESTER, wk=(230, 226, 214), tebal=0.08)
        m.di()
        y = m.kubah(6.0, 14.05, TIMBAL, TIMBALW, 20, (0, 3), 1.0, 56)
        m.putar([(1.1, y - 0.12), (1.1, y + 0.1), (0.8, y + 0.15), (0.8, y + 1.5), (1.0, y + 1.6), (0.85, y + 1.7), (0.5, y + 2.2), (0.12, y + 2.45), (0.05, y + 3.6), (0.0, y + 3.6)], GAMPING, B, 16, c)
    return m


def balai(r):
    return _balai("balai", r, False)


def balai_kubah(r):
    return _balai("balai_kubah", r, True)


def pasar(r):
    """Atap lengkung gedung pasar 44 x 24 m di atas dinding 6,5 m: lembaran logam berlipat, menara cahaya kaca di bubungan, dan muka ujung berkaca."""
    m = Mon("pasar", r)
    H, B = (104, 138, 128), (214, 206, 188)
    X, a, b, y0 = 22.0, 12.0, 6.6, 6.2
    n = 28 if r else 14
    T = np.linspace(0, math.pi, n + 1)
    Q = [(a * math.cos(t), y0 + b * math.sin(t)) for t in T]               # (z, y) dari +z ke -z
    nr = lambda t: np.array([0, math.sin(t) / b, math.cos(t) / a]) / np.linalg.norm([math.sin(t) / b, math.cos(t) / a])
    for i in range(n):
        (z0, ya), (z1, yb) = Q[i], Q[i + 1]
        m.warna = H
        N = [nr(T[i]), nr(T[i]), nr(T[i + 1]), nr(T[i + 1])]
        m.segi([(-X - 0.25, ya, z0), (X + 0.25, ya, z0), (X + 0.25, yb, z1), (-X - 0.25, yb, z1)], TIMBAL, np.array(N))
        m.warna = B
        for sg in (-1, 1):                                                 # tepi tebal di ujung
            k = 0.55
            P = [(sg * (X + 0.25), ya, z0), (sg * (X + 0.25), yb, z1), (sg * (X + 0.25), y0 + (yb - y0) * (1 - k / b), z1 * (1 - k / a)), (sg * (X + 0.25), y0 + (ya - y0) * (1 - k / b), z0 * (1 - k / a))]
            m.segi(P if sg < 0 else P[::-1], PLESTER, (sg, 0, 0))
            P = [(sg * (X + 0.25), y0 + (ya - y0) * (1 - k / b), z0 * (1 - k / a)), (sg * (X + 0.25), y0 + (yb - y0) * (1 - k / b), z1 * (1 - k / a)), (sg * X, y0 + (yb - y0) * (1 - k / b), z1 * (1 - k / a)), (sg * X, y0 + (ya - y0) * (1 - k / b), z0 * (1 - k / a))]
            q = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
            m.segi(P if np.dot(q, [0, y0 - ya, -z0]) > 0 else P[::-1], PLESTER)
    if r:
        for x in np.arange(-X, X + 0.01, 0.55):                              # lipatan lembaran
            m.warna = (112, 146, 136)
            m.pipa([(x, y, z) for z, y in Q[::2]], 0.022, TIMBAL, 4, False)
    for sg in (-1, 1):                                                     # muka ujung: kaca setengah elips berangka baja
        m.warna = (70, 84, 92)
        C = [(z * 0.954, y0 + (y - y0) * 0.917) for z, y in Q]
        x = sg * (X + 0.02)
        for i in range(n):
            P = [(x, y0, 0), (x, C[i][1], C[i][0]), (x, C[i + 1][1], C[i + 1][0])]
            q = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))
            m.segi(P if q[0] * sg > 0 else P[::-1], KACA, (sg, 0, 0))
        bts = lambda z: y0 + 0.917 * b * math.sqrt(max(1 - (z / (a * 0.954)) ** 2, 0))
        for z in np.arange(-10.5, 10.6, 1.5 if r else 3.0):
            w = 0.09 if abs(z / 4.5 - round(z / 4.5)) < 0.01 else 0.045
            m.balok(min(x, x + sg * 0.12), max(x, x + sg * 0.12), y0, bts(z), z - w, z + w, BESI, (52, 60, 58), 0, "yY")
        for y in (7.6, 9.0, 10.4) if r else (9.0,):
            e = a * 0.954 * math.sqrt(1 - ((y - y0) / (b * 0.917)) ** 2)
            m.balok(min(x, x + sg * 0.09), max(x, x + sg * 0.09), y - 0.045, y + 0.045, -e, e, BESI, (52, 60, 58), 0, "zZ")
    for sg in (-1, 1):                                                     # lisplang bergerigi di sisi panjang
        a0, a1 = sorted((sg * 11.82, sg * 12.18))
        m.balok(-X - 0.2, X + 0.2, 6.0, 6.70, a0, a1, PLESTER, B, 0.03, "")
        a0, a1 = sorted((sg * 12.15, sg * 12.36))
        m.balok(-X - 0.3, X + 0.3, 6.58, 6.72, a0, a1, PLESTER, B, 0.02, "")
        if r:
            for x in np.arange(-X, X + 0.1, 0.6):
                a0, a1 = sorted((sg * 12.15, sg * 12.30))
                m.balok(x - 0.12, x + 0.12, 6.40, 6.58, a0, a1, PLESTER, B, 0.01, "Y")
    yt, L, w = y0 + b, 18.0, 1.9                                             # menara cahaya di bubungan
    m.balok(-L, L, yt - 0.35, yt + 0.12, -w, w, PLESTER, B, 0.02, "y")
    for sg in (-1, 1):
        m.warna = (84, 98, 106)
        P = [(-L, yt + 0.12, sg * w * 0.94), (L, yt + 0.12, sg * w * 0.94), (L, yt + 1.0, sg * w * 0.94), (-L, yt + 1.0, sg * w * 0.94)]
        m.segi(P if sg > 0 else P[::-1], KACA, (0, 0, sg))
        P = [(sg * L * 0.998, yt + 0.12, -w), (sg * L * 0.998, yt + 0.12, w), (sg * L * 0.998, yt + 1.0, w), (sg * L * 0.998, yt + 1.0, -w)]
        m.segi(P if sg < 0 else P[::-1], KACA, (sg, 0, 0))
        for x in np.arange(-L, L + 0.1, 1.5 if r else 4.5):
            m.balok(x - 0.045, x + 0.045, yt + 0.1, yt + 1.0, min(sg * w * 0.93, sg * w), max(sg * w * 0.93, sg * w), BESI, (52, 60, 58), 0, "yY")
        m.warna = H
        P = [(-L - 0.3, yt + 0.98, sg * (w + 0.35)), (L + 0.3, yt + 0.98, sg * (w + 0.35)), (L + 0.3, yt + 1.75, 0), (-L - 0.3, yt + 1.75, 0)]
        m.segi(P if sg > 0 else P[::-1], TIMBAL)
        m.warna = B
        P = [(p[0], p[1] - 0.06, p[2]) for p in P]
        m.segi(P[::-1] if sg > 0 else P, PLESTER)
        for e in (-1, 1):
            m.warna = B
            P = [(e * L, yt + 1.0, -w), (e * L, yt + 1.0, w), (e * L, yt + 1.7, 0)]
            m.segi(P if e < 0 else P[::-1], PLESTER, (e, 0, 0)) if sg > 0 else None
    # tulisan MARKET berhuruf logam di lisplang muka
    G = {"M": [[(0, 0), (0, 1), (0.32, 0.38), (0.64, 1), (0.64, 0)]], "A": [[(0, 0), (0.32, 1), (0.64, 0)], [(0.12, 0.34), (0.52, 0.34)]],
         "R": [[(0, 0), (0, 1), (0.42, 1), (0.6, 0.86), (0.6, 0.62), (0.42, 0.48), (0, 0.48)], [(0.30, 0.48), (0.62, 0)]], "K": [[(0, 0), (0, 1)], [(0.60, 1), (0, 0.42)], [(0.20, 0.62), (0.62, 0)]],
         "E": [[(0.58, 1), (0, 1), (0, 0), (0.58, 0)], [(0, 0.52), (0.46, 0.52)]], "T": [[(0, 1), (0.64, 1)], [(0.32, 1), (0.32, 0)]]}
    m.balok(-4.2, 4.2, 6.75, 8.55, -12.32, -12.10, PLESTER, (44, 62, 58), 0.04, "")
    for i, h in enumerate("MARKET"):
        for g in G[h]:
            m.warna = (236, 208, 140)
            m.pipa([(3.72 - i * 1.33 - p * 1.20, 7.05 + q * 1.2, -12.38) for p, q in g], 0.065, NYALA, 6 if r else 4)
    return m


SEMUA = [utsmani, maroko, saudi, gereja, balai, balai_kubah, pasar]

if __name__ == "__main__":
    for f in SEMUA:                                                     # satu berkas per bangunan supaya bisa dibangun berdampingan
        if len(sys.argv) < 3 or f.__name__ in sys.argv[2:]:
            simpan(sys.argv[1], f.__name__, [f], 32)
