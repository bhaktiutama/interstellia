"""Modul fasad kota New York: jendela, tirai kaca, muka toko, dan lis atap, dibuat di Blender lalu dipakai ribuan kali di Godot.

python -I modul.py <folder> [--semua] [--lembar] [--mulai 16]      menulis Modul.glb, Modul.blend, T_Modul_Rinci.webp, T_Modul_Bagian.webp, modul.json

Kerangka modul (meter): x = sepanjang dinding (0 = tengah), y = atas (0 = garis lantai), z = keluar (0 = muka dinding).
Tiap modul dibuat pada ukuran acuan; shader menarik dinding dan kaca ke ukuran bangunan sebenarnya, kusen dan ambang tidak ikut melar.
COLOR = (AO, keterbukaan ke garis cahaya, bagian x 16 / 255, 1). Lembar T_Modul berisi modul yang sama dilihat lurus dari depan
(normal, AO, keterbukaan, dan luas tiap bagian) untuk gedung yang jauh, jadi gambar dekat dan jauh sama.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

DINDING, TRIM, KUSEN, KACA, LOGAM, SPANDREL, KAIN, PAPAN, LANTAI, PINTU, KISI = range(11)


class Modul:
    def __init__(s, nama, W, H, buka=None, rinci=True):
        s.nama, s.W, s.H, s.buka, s.rinci = nama, W, H, buka, rinci   # buka = (x0, x1, y0, y1) bidang bukaan
        s.V, s.N, s.F, s.K = [], [], [], []

    def segi(s, P, k, N=None):
        """Segi empat atau segi banyak cembung, urut berlawanan jarum jam dilihat dari luar."""
        P = np.asarray(P, float)
        if N is None:
            n = np.cross(P[1] - P[0], P[2] - P[0])
            N = np.broadcast_to(n / max(np.linalg.norm(n), 1e-12), P.shape)
        N = np.asarray(N, float)
        if N.ndim == 1:
            N = np.broadcast_to(N, P.shape)
        o = len(s.V)
        s.V += list(P)
        s.N += list(N)
        s.K += [k] * len(P)
        s.F += [(o, o + i, o + i + 1) for i in range(1, len(P) - 1)]

    def kotak(s, x0, x1, y0, y1, z0, z1, k, b=0.0, tanpa="z"):
        """Balok; b = tepi serong; tanpa = muka yang tidak dibuat (z = belakang, xX yY zZ)."""
        lo, hi = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float)
        if not s.rinci:
            b = 0.0
        b = min(b, (hi - lo).min() * 0.45)
        for ax in range(3):
            for sg in (0, 1):
                if "xyz"[ax] in tanpa and sg == 0 or "XYZ"[ax] in tanpa and sg == 1:
                    continue
                a1, a2 = ((ax + 1) % 3, (ax + 2) % 3) if sg else ((ax + 2) % 3, (ax + 1) % 3)
                q = np.zeros((4, 3))
                for i, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                    q[i, ax] = hi[ax] if sg else lo[ax]
                    q[i, a1] = hi[a1] - b if u else lo[a1] + b
                    q[i, a2] = hi[a2] - b if v else lo[a2] + b
                s.segi(q, k)
        if b > 0:                                            # 12 tepi serong dengan normal halus
            for ax in range(3):
                a, d = (ax + 1) % 3, (ax + 2) % 3
                for sa in (0, 1):
                    for sd in (0, 1):
                        nm = ("XYZ" if sa else "xyz")[a], ("XYZ" if sd else "xyz")[d]
                        if nm[0] in tanpa or nm[1] in tanpa:
                            continue
                        P, N = [], []
                        for (mx, ms, ox, os_), t in (((a, sa, d, sd), 0), ((a, sa, d, sd), 1), ((d, sd, a, sa), 1), ((d, sd, a, sa), 0)):
                            p = np.zeros(3)
                            p[mx] = hi[mx] if ms else lo[mx]
                            p[ox] = hi[ox] - b if os_ else lo[ox] + b
                            p[ax] = hi[ax] - b if t else lo[ax] + b
                            n = np.zeros(3)
                            n[mx] = 1 if ms else -1
                            P.append(p)
                            N.append(n)
                        if sa != sd:
                            P, N = P[::-1], N[::-1]
                        P = np.array(P)
                        c = np.cross(P[1] - P[0], P[2] - P[0])
                        if np.dot(c, N[0] + N[2]) < 0:
                            P, N = P[::-1], N[::-1]
                        s.segi(P, k, np.array(N))

    def dinding(s, lubang=None, y0=0.0, y1=None):
        """Bidang dinding selebar modul dengan satu lubang."""
        W, y1 = s.W / 2, s.H if y1 is None else y1
        q = lambda a, b, c, d: s.segi([(a, c, 0), (b, c, 0), (b, d, 0), (a, d, 0)], DINDING) if b - a > 1e-6 and d - c > 1e-6 else None
        if lubang is None:
            q(-W, W, y0, y1)
            return
        a, b, c, d = lubang
        q(-W, a, y0, c), q(a, b, y0, c), q(b, W, y0, c)
        q(-W, a, c, d), q(b, W, c, d)
        q(-W, a, d, y1), q(a, b, d, y1), q(b, W, d, y1)

    def ceruk(s, lubang, z, k=DINDING, bawah=True):
        a, b, c, d = lubang
        s.segi([(a, c, 0), (a, d, 0), (a, d, z), (a, c, z)][::-1], k, (1, 0, 0))
        s.segi([(b, c, 0), (b, c, z), (b, d, z), (b, d, 0)][::-1], k, (-1, 0, 0))
        s.segi([(a, d, 0), (b, d, 0), (b, d, z), (a, d, z)][::-1], k, (0, -1, 0))
        if bawah:
            s.segi([(a, c, 0), (a, c, z), (b, c, z), (b, c, 0)][::-1], k, (0, 1, 0))

    def bidang(s, a, b, c, d, z, k):
        s.segi([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], k)

    def profil(s, titik, x0, x1, k, tutup=True, halus=False):
        """Profil (z, y) dari bawah ke atas ditarik sepanjang x."""
        t = np.asarray(titik, float)
        for (z0, y0), (z1, y1) in zip(t[:-1], t[1:]):
            n = np.array([0, -(z1 - z0), (y1 - y0)], float)
            s.segi([(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)], k, n / np.linalg.norm(n))
        if tutup:
            for x, sg in ((x0, -1), (x1, 1)):
                o = [(x, t[0][1], 0)] + [(x, y, z) for z, y in t] + [(x, t[-1][1], 0)]
                for i in range(1, len(o) - 1):               # kipas dari kaki dinding
                    p = [o[0], o[i], o[i + 1]]
                    s.segi(p if sg < 0 else p[::-1], k, (sg, 0, 0))


def sash(m, a, b, c, d, z, k=KUSEN, st=0.045, bw=0.045, at=0.045, t=0.035, bagi=(1, 1), kaca=True):
    """Daun jendela: bingkai st, kisi pembagi, satu lembar kaca."""
    for q in ((a, a + st, c, d), (b - st, b, c, d), (a + st, b - st, c, c + bw), (a + st, b - st, d - at, d)):
        m.kotak(*q, z - t, z, k, 0.006, "z")
    if m.rinci:
        for i in range(1, bagi[0]):
            x = a + st + (b - a - 2 * st) * i / bagi[0]
            m.kotak(x - 0.011, x + 0.011, c + bw, d - at, z - t * 0.7, z - 0.006, k, 0.004, "zyY")
        for i in range(1, bagi[1]):
            y = c + bw + (d - at - c - bw) * i / bagi[1]
            m.kotak(a + st, b - st, y - 0.011, y + 0.011, z - t * 0.7, z - 0.006, k, 0.004, "zxX")
    if kaca:
        m.bidang(a + st, b - st, c + bw, d - at, z - t * 0.6, KACA)


def gantung_ganda(m, L, z, bagi_atas=(1, 1), bagi_bawah=(1, 1), k=KUSEN):
    """Jendela geser tegak dua daun: daun atas di depan, daun bawah 4 cm lebih dalam."""
    a, b, c, d = L
    m.kotak(a, a + 0.05, c, d, z - 0.02, z + 0.05, k, 0.012, "zx")
    m.kotak(b - 0.05, b, c, d, z - 0.02, z + 0.05, k, 0.012, "zX")
    m.kotak(a + 0.05, b - 0.05, d - 0.05, d, z - 0.02, z + 0.05, k, 0.012, "zY")
    tg = (c + d) / 2
    sash(m, a + 0.05, b - 0.05, tg - 0.02, d - 0.05, z, k, bw=0.038, bagi=bagi_atas)
    sash(m, a + 0.05, b - 0.05, c + 0.012, tg + 0.018, z - 0.042, k, bw=0.07, at=0.038, bagi=bagi_bawah)


# ---------- jendela ----------
def ambang_bawah(m, a, b, c, tonjol=0.07, lebih=0.10, t=0.11, z=-0.17):
    m.kotak(a - lebih, b + lebih, c - t, c - 0.012, 0, tonjol, TRIM, 0.012, "z")
    m.segi([(a, c - 0.012, tonjol * 0.4), (b, c - 0.012, tonjol * 0.4), (b, c + 0.012, z), (a, c + 0.012, z)], TRIM, (0, 0.995, 0.1))


def bata_a(r):
    """Bata, ambang batu datar, jendela 1/1."""
    m = Modul("bata_a", 2.95, 3.2, (-0.575, 0.575, 0.64, 2.56), r)
    L = m.buka
    a, b, c, d = L
    m.dinding(L)
    m.ceruk(L, -0.17, bawah=False)
    m.kotak(a - 0.12, b + 0.12, d, d + 0.21, 0, 0.018, TRIM, 0.008, "z")
    ambang_bawah(m, a, b, c)
    gantung_ganda(m, L, -0.13)
    return m


def bata_b(r):
    """Bata, lengkung segmen dari bata tegak, batu kunci, jendela 2/2."""
    m = Modul("bata_b", 2.95, 3.2, (-0.575, 0.575, 0.64, 2.56), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.17, bawah=False)
    n = 11 if r else 4
    f, R = 0.13, (0.575 ** 2 + 0.13 ** 2) / (2 * 0.13)       # tinggi busur 13 cm
    yo = d - R
    an = np.linspace(-math.asin(0.575 / R), math.asin(0.575 / R), n + 1)
    P = np.stack([R * np.sin(an), yo + R * np.cos(an)], 1)
    for i in range(n):                                       # pengisi sudut di atas lengkung + sisi bawah lengkung
        p, q = P[i], P[i + 1]
        m.segi([(p[0], p[1], 0), (q[0], q[1], 0), (q[0], d, 0), (p[0], d, 0)], DINDING)
        nn = (-(p + q) / 2 + [0, yo]) / R
        m.segi([(p[0], p[1], 0), (p[0], p[1], -0.17), (q[0], q[1], -0.17), (q[0], q[1], 0)], DINDING, (nn[0], nn[1], 0))
    aw = math.asin(0.68 / R)
    nb = 17 if r else 5
    for i in range(nb):                                      # bata tegak menyebar
        t0, t1 = -aw + 2 * aw * (i + 0.06) / nb, -aw + 2 * aw * (i + 0.94) / nb
        kunci = r and i == nb // 2
        r0, r1, z = R + 0.0, R + (0.29 if kunci else 0.22), 0.045 if kunci else 0.014
        q = [(r0 * math.sin(t0), yo + r0 * math.cos(t0)), (r0 * math.sin(t1), yo + r0 * math.cos(t1)), (r1 * math.sin(t1), yo + r1 * math.cos(t1)), (r1 * math.sin(t0), yo + r1 * math.cos(t0))]
        k = TRIM if kunci else DINDING
        m.segi([(x, y, z) for x, y in q], k)
        if r:
            for j in range(4):
                p0, p1 = q[j], q[(j + 1) % 4]
                m.segi([(p0[0], p0[1], z), (p0[0], p0[1], 0), (p1[0], p1[1], 0), (p1[0], p1[1], z)], k)
    ambang_bawah(m, a, b, c)
    gantung_ganda(m, m.buka, -0.13, (2, 1), (2, 1))
    return m


def bata_c(r):
    """Bata, tudung logam bergaya Italia di atas konsol, jendela 6/1."""
    m = Modul("bata_c", 2.95, 3.2, (-0.575, 0.575, 0.64, 2.56), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.17, bawah=False)
    m.kotak(a - 0.11, b + 0.11, d - 0.01, d + 0.16, 0, 0.035, TRIM, 0.006, "z")
    prof = [(0.035, d + 0.13), (0.055, d + 0.145), (0.055, d + 0.165), (0.085, d + 0.185), (0.125, d + 0.20), (0.135, d + 0.215), (0.135, d + 0.245), (0.0, d + 0.285)]
    m.profil(prof if r else [prof[0], prof[4], prof[6], prof[7]], a - 0.19, b + 0.19, TRIM)
    for x in (a - 0.105, b + 0.105):
        m.kotak(x - 0.05, x + 0.05, d - 0.12, d + 0.14, 0, 0.075, TRIM, 0.014, "z")
        if r:
            m.kotak(x - 0.035, x + 0.035, d - 0.20, d - 0.12, 0, 0.045, TRIM, 0.014, "z")
    ambang_bawah(m, a, b, c)
    if r:
        for x in (a + 0.02, b - 0.02):
            m.kotak(x - 0.045, x + 0.045, c - 0.20, c - 0.11, 0, 0.05, TRIM, 0.012, "z")
    gantung_ganda(m, m.buka, -0.13, (3, 2), (1, 1))
    return m


def batu_a(r):
    """Muka batu kapur: pilaster rata, panel antar lantai cekung, jendela logam tiga bagian."""
    m = Modul("batu_a", 1.95, 3.6, (-0.624, 0.624, 0.576, 3.024), r)
    a, b, c, d = m.buka
    W = m.W / 2
    P = (a, b, 0.0, 3.6)                                      # lajur jendela mundur setinggi lantai, pilaster menerus
    q = lambda x0, x1: m.bidang(x0, x1, 0, 3.6, 0, DINDING)
    q(-W, a), q(b, W)
    m.segi([(a, 0, 0), (a, 0, -0.24), (a, 3.6, -0.24), (a, 3.6, 0)], DINDING, (1, 0, 0))
    m.segi([(b, 0, 0), (b, 3.6, 0), (b, 3.6, -0.24), (b, 0, -0.24)], DINDING, (-1, 0, 0))
    m.bidang(a, b, 0, c - 0.09, -0.10, SPANDREL)              # panel antar lantai
    m.bidang(a, b, d + 0.03, 3.6, -0.10, SPANDREL)
    m.segi([(a, d + 0.03, -0.10), (a, d + 0.03, -0.24), (b, d + 0.03, -0.24), (b, d + 0.03, -0.10)], SPANDREL, (0, -1, 0))
    if r:
        for x0, x1 in ((a + 0.10, -0.05), (0.05, b - 0.10)):  # bingkai timbul panel
            y0, y1 = 0.02, c - 0.17
            for z in ((x0, x1, y0, y0 + 0.035), (x0, x1, y1 - 0.035, y1), (x0, x0 + 0.035, y0 + 0.035, y1 - 0.035), (x1 - 0.035, x1, y0 + 0.035, y1 - 0.035)):
                m.kotak(*z, -0.10, -0.078, SPANDREL, 0.008, "z")
    m.kotak(a, b, c - 0.10, c, -0.24, -0.055, TRIM, 0.012, "zxX")
    sash(m, a, a + 0.36, c, d + 0.03, -0.17, KUSEN, bagi=(1, 1))
    sash(m, a + 0.36, b - 0.36, c, d + 0.03, -0.17, KUSEN)
    sash(m, b - 0.36, b, c, d + 0.03, -0.17, KUSEN, bagi=(1, 1))
    return m


def batu_b(r):
    """Batu dengan ceruk dalam, bingkai bertingkat, panel perunggu, jendela 1/1."""
    m = Modul("batu_b", 1.95, 3.6, (-0.624, 0.624, 0.576, 3.024), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.12, bawah=False)
    a2, b2, d2 = a + 0.07, b - 0.07, d - 0.07
    for q in ((a, a2, c, d2), (b2, b, c, d2), (a, b, d2, d)):
        m.bidang(*q, -0.12, DINDING)
    m.ceruk((a2, b2, c, d2), -0.28, bawah=False)
    for v in range(0):
        pass
    ambang_bawah(m, a, b, c, tonjol=0.09, lebih=0.06, t=0.14, z=-0.28)
    m.kotak(a - 0.02, b + 0.02, d + 0.02, d + 0.16, 0, 0.03, TRIM, 0.01, "z")
    if r:
        m.kotak(-0.09, 0.09, d - 0.0, d + 0.24, 0, 0.06, TRIM, 0.014, "z")
    gantung_ganda(m, (a2, b2, c, d2), -0.22)
    return m


def apt(r):
    """Apartemen: jendela aluminium lebar tiga daun, pelat ambang tipis, celah AC di bawah."""
    m = Modul("apt", 3.4, 3.25, (-1.02, 1.02, 0.91, 2.795), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.12, bawah=False)
    ambang_bawah(m, a, b, c, tonjol=0.045, lebih=0.03, t=0.06, z=-0.12)
    z = -0.08
    for q in ((a, a + 0.045, c, d), (b - 0.045, b, c, d), (a, b, d - 0.045, d), (a, b, c, c + 0.045)):
        m.kotak(*q, z - 0.05, z, KUSEN, 0.006, "z")
    x1, x2 = a + 0.64, b - 0.64
    sash(m, a + 0.045, x1, c + 0.045, d - 0.045, z - 0.012, KUSEN, bagi=(1, 1))
    sash(m, x1, x2, c + 0.045, d - 0.045, z - 0.030, KUSEN, st=0.03, bw=0.03, at=0.03)
    sash(m, x2, b - 0.045, c + 0.045, d - 0.045, z - 0.012, KUSEN)
    if r:                                                    # kisi alat pendingin di bawah jendela
        m.kotak(-0.40, 0.40, 0.36, 0.72, 0, 0.012, LOGAM, 0.004, "z")
        for i in range(9):
            y = 0.385 + i * 0.036
            m.kotak(-0.37, 0.37, y, y + 0.016, 0.012, 0.024, LOGAM, 0.0, "zxX")
    else:
        m.kotak(-0.40, 0.40, 0.36, 0.72, 0, 0.012, LOGAM, 0, "z")
    return m


def balkon(r):
    """Tambahan untuk apartemen: pelat beton dan pagar batang baja."""
    m = Modul("balkon", 3.4, 3.25, None, r)
    w, t = 1.40, 1.25
    m.kotak(-w, w, -0.17, 0.0, 0, t, DINDING, 0.012, "z")
    m.kotak(-w, w, 1.02, 1.065, t - 0.075, t - 0.03, LOGAM, 0.008, "")
    m.kotak(-w, w, 0.08, 0.11, t - 0.067, t - 0.037, LOGAM, 0.004, "")
    for x in (-w + 0.022, w - 0.022):
        m.kotak(x - 0.022, x + 0.022, 1.02, 1.065, 0, t - 0.03, LOGAM, 0.008, "z")
        m.kotak(x - 0.015, x + 0.015, 0.08, 0.11, 0, t - 0.03, LOGAM, 0, "z")
        for zz in (0.02, t - 0.075):
            m.kotak(x - 0.022, x + 0.022, 0, 1.03, zz, zz + 0.045, LOGAM, 0.004, "yY")
    if r:
        for x in np.arange(-w + 0.13, w - 0.05, 0.115):
            m.kotak(x - 0.008, x + 0.008, 0.11, 1.02, t - 0.060, t - 0.044, LOGAM, 0, "yY")
        for zz in np.arange(0.13, t - 0.12, 0.115):
            for x in (-w + 0.022, w - 0.022):
                m.kotak(x - 0.008, x + 0.008, 0.11, 1.02, zz, zz + 0.016, LOGAM, 0, "yY")
    else:
        for x in np.arange(-w + 0.2, w - 0.05, 0.4):
            m.kotak(x - 0.012, x + 0.012, 0.11, 1.02, t - 0.06, t - 0.05, LOGAM, 0, "zyYxX")
    return m


def kantor(r):
    """Kantor: satu kaca besar dengan daun buka di bawah, bingkai aluminium rata."""
    m = Modul("kantor", 3.0, 3.6, (-0.9, 0.9, 1.08, 2.952), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.15, bawah=False)
    ambang_bawah(m, a, b, c, tonjol=0.035, lebih=0.0, t=0.045, z=-0.15)
    z = -0.10
    for q in ((a, a + 0.05, c, d), (b - 0.05, b, c, d), (a, b, d - 0.05, d), (a, b, c, c + 0.05)):
        m.kotak(*q, z - 0.05, z, KUSEN, 0.006, "z")
    m.kotak(-0.025, 0.025, c + 0.05, d - 0.05, z - 0.05, z + 0.004, KUSEN, 0.006, "z")
    yb = c + 0.52
    for x0, x1 in ((a + 0.05, -0.025), (0.025, b - 0.05)):
        m.kotak(x0, x1, yb - 0.022, yb + 0.022, z - 0.05, z + 0.002, KUSEN, 0.006, "zxX")
        sash(m, x0, x1, c + 0.05, yb - 0.022, z - 0.008, KUSEN, st=0.03, bw=0.03, at=0.03)
        m.bidang(x0, x1, yb + 0.022, d - 0.05, z - 0.03, KACA)
    return m


def pita(r):
    """Jendela pita: kaca menerus antara dua pita dinding, tiang tipis di tiap petak."""
    m = Modul("pita", 3.0, 3.6, (-1.46, 1.46, 1.08, 2.952), r)
    a, b, c, d = m.buka
    W = m.W / 2
    m.bidang(-W, W, 0, c, 0, DINDING)
    m.bidang(-W, W, d, m.H, 0, DINDING)
    m.segi([(-W, d, 0), (-W, d, -0.12), (W, d, -0.12), (W, d, 0)], DINDING, (0, -1, 0))
    m.kotak(-W, W, c - 0.03, c + 0.008, -0.12, 0.03, LOGAM, 0.006, "zxX")
    z = -0.07
    m.kotak(-W, W, c + 0.008, c + 0.055, z - 0.05, z, KUSEN, 0.006, "zxX")
    m.kotak(-W, W, d - 0.05, d, z - 0.05, z, KUSEN, 0.006, "zxX")
    m.kotak(-W, -W + 0.03, c + 0.055, d - 0.05, z - 0.05, z + 0.02, KUSEN, 0.006, "zx")
    m.kotak(W - 0.03, W, c + 0.055, d - 0.05, z - 0.05, z + 0.02, KUSEN, 0.006, "zX")
    m.kotak(-0.022, 0.022, c + 0.055, d - 0.05, z - 0.05, z, KUSEN, 0.006, "z")
    m.bidang(-W + 0.03, -0.022, c + 0.055, d - 0.05, z - 0.03, KACA)
    m.bidang(0.022, W - 0.03, c + 0.055, d - 0.05, z - 0.03, KACA)
    return m


def tirai(r):
    """Dinding tirai kaca: tiang aluminium menonjol, kaca pandang, kaca spandrel buram setinggi pelat lantai."""
    m = Modul("tirai", 1.8, 4.0, (-0.87, 0.87, 0.95, 3.86), r)
    W = m.W / 2
    m.kotak(-W, -W + 0.03, 0, 4.0, -0.06, 0.09, KUSEN, 0.006, "zyYx")
    m.kotak(W - 0.03, W, 0, 4.0, -0.06, 0.09, KUSEN, 0.006, "zyYX")
    for y, t in ((0.0, 0.03), (0.92, 0.05), (3.86, 0.05)):
        m.kotak(-W + 0.03, W - 0.03, y, y + t, -0.06, 0.018, KUSEN, 0.005, "zxX")
    m.bidang(-W + 0.03, W - 0.03, 0.03, 0.92, -0.02, SPANDREL)
    m.bidang(-W + 0.03, W - 0.03, 3.91, 4.0, -0.02, SPANDREL)
    m.bidang(-W + 0.03, W - 0.03, 0.97, 3.86, -0.02, KACA)
    return m


def sirip(r):
    """Dinding tirai dengan sirip tegak 35 cm dan garis lantai logam."""
    m = Modul("sirip", 1.8, 4.0, (-0.87, 0.87, 0.55, 3.80), r)
    W = m.W / 2
    m.kotak(-W, -W + 0.035, 0, 4.0, -0.06, 0.34, KUSEN, 0.008, "zyYx")
    m.kotak(W - 0.035, W, 0, 4.0, -0.06, 0.34, KUSEN, 0.008, "zyYX")
    m.kotak(-W + 0.035, W - 0.035, 0.12, 0.50, -0.06, 0.05, LOGAM, 0.01, "zxX")
    m.bidang(-W + 0.035, W - 0.035, 0, 0.12, -0.02, SPANDREL)
    m.kotak(-W + 0.035, W - 0.035, 0.50, 0.55, -0.06, 0.02, KUSEN, 0.005, "zxX")
    m.kotak(-W + 0.035, W - 0.035, 3.80, 3.85, -0.06, 0.02, KUSEN, 0.005, "zxX")
    m.bidang(-W + 0.035, W - 0.035, 3.85, 4.0, -0.02, SPANDREL)
    m.bidang(-W + 0.035, W - 0.035, 0.55, 3.80, -0.02, KACA)
    return m


# ---------- muka toko (acuan 4,2 x 4,2 m; papan nama y 3,1 sampai 3,9 seperti versi web) ----------
def tiang_toko(m, x0, x1, z=0.07):
    m.kotak(x0, x1, 0.42, 3.02, 0, z, TRIM, 0.01, "z")
    m.kotak(x0 - 0.0, x1 + 0.0, 0, 0.42, 0, z + 0.035, TRIM, 0.014, "z")
    if m.rinci:
        w = x1 - x0
        m.kotak(x0 + w * 0.22, x1 - w * 0.22, 0.62, 2.78, z, z + 0.014, TRIM, 0.01, "z")
        m.profil([(z, 2.90), (z + 0.02, 2.925), (z + 0.045, 2.96), (z + 0.05, 3.02), (0, 3.04)], x0, x1, TRIM)


def pintu_toko(m, a, b, z, k=PINTU):
    t = 2.32
    m.kotak(a, a + 0.055, 0.02, t, z - 0.05, z + 0.02, KUSEN, 0.008, "z")
    m.kotak(b - 0.055, b, 0.02, t, z - 0.05, z + 0.02, KUSEN, 0.008, "z")
    m.kotak(a, b, t, t + 0.07, z - 0.05, z + 0.02, KUSEN, 0.008, "z")
    x0, x1 = a + 0.06, b - 0.06
    for q in ((x0, x0 + 0.10, 0.035, t), (x1 - 0.10, x1, 0.035, t), (x0 + 0.10, x1 - 0.10, 0.035, 0.36), (x0 + 0.10, x1 - 0.10, t - 0.11, t)):
        m.kotak(*q, z - 0.045, z - 0.005, k, 0.008, "z")
    m.bidang(x0 + 0.10, x1 - 0.10, 0.36, t - 0.11, z - 0.025, KACA)
    m.bidang(a, b, t + 0.07, 3.02, z - 0.025, KACA)
    if m.rinci:                                              # pelat tendang dan gagang tarik
        m.kotak(x0 + 0.02, x1 - 0.02, 0.05, 0.25, z - 0.005, z - 0.001, LOGAM, 0, "z")
        xg = x1 - 0.055
        m.kotak(xg - 0.011, xg + 0.011, 0.86, 1.30, z + 0.035, z + 0.057, LOGAM, 0.006, "")
        for y in (0.90, 1.24):
            m.kotak(xg - 0.008, xg + 0.008, y, y + 0.018, z - 0.005, z + 0.036, LOGAM, 0, "z")


def etalase(m, a, b, z, kisi=2, dasar=0.55, alas=True):
    """Kaca pajang di atas dinding rendah berpanel, dengan jendela atas berkisi."""
    if alas:
        m.kotak(a, b, 0.0, dasar, z - 0.05, z, PINTU, 0.0, "zxX")
        if m.rinci:
            n = max(1, round((b - a) / 0.9))
            for i in range(n):
                x0, x1 = a + (b - a) * (i + 0.07) / n, a + (b - a) * (i + 0.93) / n
                for q in ((x0, x1, 0.10, 0.125), (x0, x1, dasar - 0.115, dasar - 0.09), (x0, x0 + 0.025, 0.125, dasar - 0.115), (x1 - 0.025, x1, 0.125, dasar - 0.115)):
                    m.kotak(*q, z, z + 0.014, PINTU, 0.006, "z")
        m.kotak(a, b, dasar - 0.035, dasar + 0.02, z - 0.05, z + 0.055, KUSEN, 0.012, "zxX")
    for q in ((a, a + 0.05, dasar, 3.02), (b - 0.05, b, dasar, 3.02)):
        m.kotak(*q, z - 0.05, z + 0.015, KUSEN, 0.008, "z")
    m.kotak(a + 0.05, b - 0.05, 2.46, 2.53, z - 0.05, z + 0.025, KUSEN, 0.01, "zxX")
    m.kotak(a + 0.05, b - 0.05, 2.96, 3.02, z - 0.05, z + 0.015, KUSEN, 0.008, "zxX")
    m.bidang(a + 0.05, b - 0.05, dasar + 0.02, 2.46, z - 0.03, KACA)
    m.bidang(a + 0.05, b - 0.05, 2.53, 2.96, z - 0.03, KACA)
    if m.rinci:
        n = max(2, round((b - a) / 0.42))
        for i in range(1, n):
            x = a + (b - a) * i / n
            m.kotak(x - 0.011, x + 0.011, 2.53, 2.96, z - 0.04, z + 0.004, KUSEN, 0.004, "zyY")
        for i in range(1, kisi):
            x = a + (b - a) * i / kisi
            m.kotak(x - 0.02, x + 0.02, dasar + 0.02, 2.46, z - 0.045, z + 0.006, KUSEN, 0.006, "zyY")


def papan(m, a, b, z=0.05):
    """Papan nama berbingkai, lis di atasnya, dan pita dinding sampai garis lantai dua."""
    m.kotak(a, b, 3.04, 3.12, 0, z + 0.03, TRIM, 0.01, "z")
    m.bidang(a + 0.04, b - 0.04, 3.12, 3.88, z, PAPAN)
    for q in ((a, a + 0.045, 3.12, 3.88), (b - 0.045, b, 3.12, 3.88)):
        m.kotak(*q, 0, z + 0.022, TRIM, 0.008, "z")
    m.profil([(z, 3.88), (z + 0.03, 3.90), (z + 0.05, 3.94), (z + 0.12, 3.985), (z + 0.19, 4.02), (z + 0.20, 4.06), (z + 0.20, 4.10), (0.0, 4.16)] if m.rinci else [(z, 3.88), (z + 0.19, 4.02), (z + 0.20, 4.10), (0, 4.16)], a, b, TRIM)
    m.bidang(a, b, 4.10, 4.2, 0, DINDING)


def _toko(nama, r, balik):
    m = Modul(nama, 4.2, 4.2, (-2.1, 2.1, 0, 4.2), r)
    f = lambda a, b: (-b, -a) if balik else (a, b)
    tiang_toko(m, -2.1, -1.82)
    tiang_toko(m, 1.82, 2.1)
    papan(m, -2.1, 2.1)
    return m, f


def toko_a(r, balik=False):
    """Kaca pajang lebar, pintu masuk menjorok 85 cm dengan sisi kaca miring."""
    m, f = _toko("toko_a" + ("b" if balik else ""), r, balik)
    etalase(m, *f(-1.82, 0.42), -0.10)
    a, b = 0.42, 1.82                                         # ceruk pintu
    z = -0.95
    xa, xb = f(a, b)
    pa, pb = f(a + 0.24, b - 0.02)
    m.segi([(xa, 0.02, -0.10), (xb, 0.02, -0.10), (xb, 0.02, z), (xa, 0.02, z)], LANTAI, (0, 1, 0))
    m.segi([(xa, 3.02, 0.0), (xa, 3.02, z), (xb, 3.02, z), (xb, 3.02, 0.0)], KISI, (0, -1, 0))
    pintu_toko(m, pa, pb, z + 0.05)
    m.bidang(xa, xb, 0, 3.02, z - 0.01, KUSEN)
    for (x0, x1) in (((a), (a + 0.24)), ((b), (b - 0.02))):   # sisi ceruk: dinding rendah dan kaca
        s0, s1 = (-x0, -x1) if balik else (x0, x1)
        kiri = s0 < 0.0 if x0 == a and balik else None
        P = lambda y0, y1: [(s0, y0, -0.12), (s0, y1, -0.12), (s1, y1, z + 0.02), (s1, y0, z + 0.02)]
        arah = (1.0 if (x0 == a) != balik else -1.0)
        nn = np.array([0.95 * arah, 0, 0.27 * (1 if x0 == a else 0.05)])
        nn /= np.linalg.norm(nn)
        for y0, y1, k in ((0, 0.55, PINTU), (0.55, 0.60, KUSEN), (0.60, 2.94, KACA), (2.94, 3.02, KUSEN)):
            q = P(y0, y1)
            c = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))
            m.segi(q if np.dot(c, nn) > 0 else q[::-1], k, nn)
    x = -a if balik else a
    m.kotak(x - 0.045, x + 0.045, 0, 3.02, -0.17, -0.07, KUSEN, 0.012, "")
    return m


def toko_ab(r):
    return toko_a(r, True)


def toko_b(r):
    """Pintu di tengah, dua kaca pajang simetris."""
    m, f = _toko("toko_b", r, False)
    etalase(m, -1.82, -0.52, -0.10, 1)
    etalase(m, 0.52, 1.82, -0.10, 1)
    pintu_toko(m, -0.52, 0.52, -0.08)
    m.kotak(-0.52, 0.52, 0, 0.02, -0.14, 0.02, LANTAI, 0, "z")
    return m


def toko_c(r):
    """Muka kaca penuh berangka aluminium (abad 20): dinding rendah pendek, pintu ganda di sisi."""
    m, f = _toko("toko_c", r, False)
    etalase(m, -1.82, 0.62, -0.10, 2, dasar=0.22)
    pintu_toko(m, 0.62, 1.82, -0.08)
    m.kotak(0.62, 1.82, 0, 0.02, -0.14, 0.02, LANTAI, 0, "z")
    return m


def lobi(r):
    """Kaki menara: kaca setinggi lantai, tiang logam, kanopi tipis."""
    m = Modul("lobi", 2.6, 4.6, (-1.25, 1.25, 0.1, 3.75), r)
    W = m.W / 2
    m.kotak(-W, -W + 0.05, 0, 3.8, -0.12, 0.05, KUSEN, 0.01, "zx")
    m.kotak(W - 0.05, W, 0, 3.8, -0.12, 0.05, KUSEN, 0.01, "zX")
    m.kotak(-W + 0.05, W - 0.05, 0, 0.10, -0.12, 0.0, LOGAM, 0.01, "zxX")
    m.kotak(-W + 0.05, W - 0.05, 2.55, 2.62, -0.12, 0.02, KUSEN, 0.008, "zxX")
    m.bidang(-W + 0.05, W - 0.05, 0.10, 2.55, -0.08, KACA)
    m.bidang(-W + 0.05, W - 0.05, 2.62, 3.75, -0.08, KACA)
    m.kotak(-W, W, 3.8, 4.3, -0.1, 0.12, LOGAM, 0.015, "zxX")
    m.kotak(-W, W, 3.86, 3.98, 0.12, 1.15, LOGAM, 0.015, "zxX")
    m.bidang(-W, W, 4.3, 4.6, 0, DINDING)
    return m


def polos(r):
    m = Modul("polos", 1.0, 1.0, None, r)
    m.dinding()
    return m


# ---------- lis ----------
def lis_a(r):
    """Lis logam gaya Italia: konsol besar, gigi, dan mahkota lengkung. Panjang satuan 0,6 m, tinggi 0,7 m, menonjol 0,45 m."""
    m = Modul("lis_a", 0.6, 0.7, None, r)
    p = [(0.0, -0.02), (0.05, 0.0), (0.05, 0.06), (0.075, 0.075), (0.075, 0.30), (0.12, 0.33), (0.12, 0.40), (0.34, 0.42), (0.34, 0.47), (0.36, 0.49), (0.375, 0.53), (0.41, 0.59), (0.445, 0.63), (0.45, 0.65), (0.45, 0.70), (0.0, 0.72)]
    m.profil(p if r else [p[0], p[2], p[4], p[6], p[7], p[8], p[13], p[14], p[15]], -0.3, 0.3, TRIM, tutup=False)
    if r:
        m.kotak(-0.055, 0.055, 0.10, 0.415, 0.075, 0.20, TRIM, 0.02, "zY")
        m.kotak(-0.055, 0.055, 0.29, 0.415, 0.20, 0.315, TRIM, 0.02, "zY")
        for x in (-0.24, -0.16, 0.16, 0.24):
            m.kotak(x - 0.022, x + 0.022, 0.335, 0.395, 0.12, 0.155, TRIM, 0.006, "zY")
        m.kotak(-0.25, -0.10, 0.12, 0.27, 0.075, 0.088, TRIM, 0.008, "z")
        m.kotak(0.10, 0.25, 0.12, 0.27, 0.075, 0.088, TRIM, 0.008, "z")
    return m


def lis_b(r):
    """Lis batu: deret gigi rapat dan mahkota tebal."""
    m = Modul("lis_b", 0.6, 0.7, None, r)
    p = [(0.0, -0.02), (0.04, 0.0), (0.04, 0.10), (0.07, 0.13), (0.09, 0.17), (0.09, 0.32), (0.13, 0.35), (0.35, 0.38), (0.37, 0.40), (0.37, 0.52), (0.39, 0.54), (0.41, 0.58), (0.45, 0.62), (0.45, 0.70), (0.0, 0.73)]
    m.profil(p if r else [p[0], p[2], p[5], p[7], p[9], p[12], p[13], p[14]], -0.3, 0.3, TRIM, tutup=False)
    if r:
        for i in range(4):
            x = -0.225 + 0.15 * i
            m.kotak(x - 0.045, x + 0.045, 0.19, 0.32, 0.09, 0.17, TRIM, 0.008, "z")
    return m


def lis_c(r):
    """Lis bata bertingkat dengan tutup batu, untuk gedung sederhana."""
    m = Modul("lis_c", 0.6, 0.7, None, r)
    p = [(0.0, 0.0), (0.05, 0.0), (0.05, 0.14), (0.10, 0.14), (0.10, 0.22), (0.10, 0.36), (0.18, 0.36), (0.18, 0.44), (0.25, 0.44), (0.25, 0.54)]
    m.profil(p if r else [p[0], p[2], p[5], p[7], p[9]], -0.3, 0.3, DINDING, tutup=False)
    m.profil([(0.25, 0.54), (0.36, 0.55), (0.38, 0.57), (0.38, 0.66), (0.0, 0.70)], -0.3, 0.3, TRIM, tutup=False)
    if r:
        for x in (-0.20, 0.0, 0.20):
            m.kotak(x - 0.05, x + 0.05, 0.22, 0.36, 0.10, 0.18, DINDING, 0.004, "zY")
    return m


def pitabatu(r):
    """Pita batu mendatar antar lantai. Panjang satuan 1 m."""
    m = Modul("pitabatu", 1.0, 0.25, None, r)
    p = [(0.0, 0.0), (0.03, 0.0), (0.03, 0.05), (0.05, 0.07), (0.05, 0.17), (0.075, 0.19), (0.09, 0.22), (0.09, 0.245), (0.0, 0.26)]
    m.profil(p if r else [p[0], p[1], p[4], p[7], p[8]], -0.5, 0.5, TRIM, tutup=False)
    return m


DAFTAR = [bata_a, bata_b, bata_c, batu_a, batu_b, apt, kantor, pita, tirai, sirip, toko_a, toko_b, toko_c, lobi, lis_a, lis_b]   # punya lembar gambar jauh
TAMBAHAN = [toko_ab, balkon, polos, lis_c, pitabatu]


# ---------- cahaya terpanggang di titik ----------
def rakit(m):
    return np.array(m.V), np.array(m.N), np.array(m.F), np.array(m.K)


def panggang(m, nr=96):
    """AO dan keterbukaan ke garis cahaya di tiap titik, dengan modul tetangga ikut menaungi."""
    V, N, F, K = rakit(m)
    ulang = m.nama not in ("balkon",)
    VV, FF = [], []
    for i in (-1, 0, 1) if ulang else (0,):
        for j in (-1, 0, 1) if m.H > 2 and not m.nama.startswith(("toko", "lobi", "polos")) and ulang else (0,):
            FF.append(F + sum(map(len, VV)))
            VV.append(V + [i * m.W, j * m.H, 0])
    VV, FF = np.concatenate(VV), np.concatenate(FF)
    w = 60.0
    o = len(VV)
    VV = np.concatenate([VV, [(-w, -w, -1.6), (w, -w, -1.6), (w, w, -1.6), (-w, w, -1.6)]])   # dinding belakang
    if m.nama.startswith(("toko", "lobi")):
        VV = np.concatenate([VV, [(-w, 0, 60), (w, 0, 60), (w, 0, -2), (-w, 0, -2)]])
        FF = np.concatenate([FF, [(o, o + 1, o + 2), (o, o + 2, o + 3), (o + 4, o + 5, o + 6), (o + 4, o + 6, o + 7)]])
    else:
        FF = np.concatenate([FF, [(o, o + 1, o + 2), (o, o + 2, o + 3)]])
    bv = BVHTree.FromPolygons([tuple(p) for p in VV], [tuple(int(i) for i in f) for f in FF])
    rng = np.random.default_rng(5)
    D = rng.normal(size=(nr, 3))
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    th = np.linspace(0.06, math.pi - 0.06, 24)               # arah ke garis cahaya: bidang sejajar dinding dan bidang tegak lurus dinding
    G = np.concatenate([np.stack([np.cos(th), np.sin(th), 0 * th], 1), np.stack([0 * th, np.sin(th), np.cos(th)], 1)])
    kunci, hasil = {}, np.zeros((len(V), 2))
    for i in range(len(V)):
        kk = (tuple(np.round(V[i], 4)), tuple(np.round(N[i], 2)))
        if kk not in kunci:
            p = Vector(V[i] + N[i] * 0.006)
            d = D * np.sign(D @ N[i])[:, None]
            ww = d @ N[i]
            ao = sum(c for q, c in zip(d, ww) if bv.ray_cast(p, Vector(q), 6.0)[0] is None) / ww.sum()
            c = G @ N[i]
            ada = [(q, max(x, 0.0) + 0.12) for q, x in zip(G, c) if x > -0.05]
            bk = sum(x for q, x in ada if bv.ray_cast(p, Vector(q), 12.0)[0] is None) / max(sum(x for q, x in ada), 1e-6) if ada else 0.0
            kunci[kk] = (ao, bk)
        hasil[i] = kunci[kk]
    return hasil


bl = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def jadikan(m, nama, mat, warna):
    V, N, F, K = rakit(m)
    me = bpy.data.meshes.new(nama)
    me.from_pydata(bl(V).tolist(), [], F.tolist())
    a = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", warna.astype(np.float32).ravel())
    me.update()
    me.normals_split_custom_set_from_vertices(bl(N).astype(np.float32))
    ob = bpy.data.objects.new(nama, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


# ---------- lembar gambar jauh ----------
def lembar(folder, S=512, mulai=0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.resolution_x = sc.render.resolution_y = S
    sc.render.image_settings.file_format = "OPEN_EXR"
    sc.render.image_settings.color_depth = "16"
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Raw"
    sc.cycles.use_denoising = False
    cd = bpy.data.cameras.new("K")
    cd.type = "ORTHO"
    co = bpy.data.objects.new("K", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    wo = bpy.data.worlds.new("W")
    sc.world = wo
    wo.use_nodes = True
    wt = wo.node_tree
    bg = wt.nodes["Background"]

    def bahan(jenis):
        x = bpy.data.materials.new(jenis)
        x.use_nodes = True
        t = x.node_tree
        t.nodes.clear()
        out = t.nodes.new("ShaderNodeOutputMaterial")
        if jenis == "difus":
            e = t.nodes.new("ShaderNodeBsdfDiffuse")
            e.inputs[0].default_value = (1, 1, 1, 1)
        else:
            e = t.nodes.new("ShaderNodeEmission")
            if jenis == "normal":
                g = t.nodes.new("ShaderNodeNewGeometry")
                v = t.nodes.new("ShaderNodeVectorMath")
                v.operation = "MULTIPLY_ADD"
                v.inputs[1].default_value = v.inputs[2].default_value = (0.5, 0.5, 0.5)
                t.links.new(g.outputs["Normal"], v.inputs[0])
                t.links.new(v.outputs[0], e.inputs[0])
            else:
                a = t.nodes.new("ShaderNodeVertexColor")
                a.layer_name = jenis
                t.links.new(a.outputs[0], e.inputs[0])
        t.links.new(e.outputs[0], out.inputs[0])
        return x

    B = {k: bahan(k) for k in ("difus", "normal", "B1", "B2")}
    # langit pita: hanya arah di bidang sejajar dan tegak lurus dinding, separuh atas
    co_ = wt.nodes.new("ShaderNodeTexCoord")
    sp = wt.nodes.new("ShaderNodeSeparateXYZ")
    wt.links.new(co_.outputs["Generated"], sp.inputs[0])

    def mth(op, *q):
        n = wt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, z in enumerate(q):
            if isinstance(z, (int, float)):
                n.inputs[i].default_value = z
            else:
                wt.links.new(z, n.inputs[i])
        return n.outputs[0]

    pita_ = mth("MULTIPLY", mth("GREATER_THAN", sp.outputs[2], 0.05), mth("LESS_THAN", mth("MINIMUM", mth("ABSOLUTE", sp.outputs[0]), mth("ABSOLUTE", sp.outputs[1])), 0.12))
    r1, r2, info = [], [], []
    tmp = os.path.join(folder, "_r.exr")

    def ambil(mat, sampel):
        for o in obs:
            o.data.materials[0] = B[mat]
        sc.cycles.samples = sampel
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp, check_existing=False)
        A = np.array(im.pixels[:], np.float32).reshape(S, S, 4)[::-1, :, :3].copy()
        bpy.data.images.remove(im)
        return A

    for f in DAFTAR[mulai:]:
        m = f(True)
        V, N, F, K = rakit(m)
        w1 = np.stack([K == KACA, K == KUSEN, K == TRIM, np.ones(len(K))], 1).astype(np.float32)
        w2 = np.stack([(K == SPANDREL) | (K == PINTU), (K == LOGAM) | (K == LANTAI) | (K == KISI), K == PAPAN, np.ones(len(K))], 1).astype(np.float32)
        ob = jadikan(m, "sem", B["difus"], w1)
        ob.data.color_attributes["Warna"].name = "B1"
        c = ob.data.color_attributes.new("B2", "FLOAT_COLOR", "POINT")
        c.data.foreach_set("color", w2.ravel())
        obs = [ob]
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                if (i or j) and (j == 0 or not (m.nama.startswith(("toko", "lobi")) or "lis" in m.nama)):
                    o2 = bpy.data.objects.new("sem2", ob.data)
                    o2.location = (i * m.W, 0, j * m.H)
                    sc.collection.objects.link(o2)
                    obs.append(o2)
        co.location = (0, -20, m.H / 2)
        co.rotation_euler = (math.pi / 2, 0, 0)
        cd.ortho_scale = max(m.W, m.H)
        cd.sensor_fit = "AUTO"
        sc.render.pixel_aspect_x, sc.render.pixel_aspect_y = (1, m.W / m.H) if m.W > m.H else (m.H / m.W, 1)
        sc.render.pixel_aspect_x = m.W / m.H if m.W > m.H else 1.0
        sc.render.pixel_aspect_y = 1.0 if m.W > m.H else m.H / m.W
        cd.ortho_scale = max(m.W, m.H)
        for l in list(wt.links):
            if l.to_node == bg:
                wt.links.remove(l)
        bg.inputs[1].default_value = 0.0
        n, b1, b2 = ambil("normal", 16), ambil("B1", 16), ambil("B2", 16)
        bg.inputs[1].default_value = 1.0
        bg.inputs[0].default_value = (1, 1, 1, 1)
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 0
        ao = ambil("difus", 48)[..., 0] * 1.0
        wt.links.new(pita_, bg.inputs[0])
        bk = ambil("difus", 96)[..., 0]
        sc.cycles.use_denoising = False
        ao = ao / max(np.percentile(ao, 97), 1e-4)           # dinding rata yang bebas = 1
        bk = bk / max(np.percentile(bk, 97), 1e-4)
        q = lambda x: (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
        r1.append(np.dstack([q(n[..., 0]), q(n[..., 2]), q(ao), q(bk)]))
        lo = q(b1[..., 0]), q(b1[..., 1]), q(b1[..., 2])
        # bagian: R kaca, G kusen, B trim; A = 0 dinding, 85 spandrel/pintu, 170 logam/lantai, 255 papan (dominan)
        lain = np.stack([b2[..., 0], b2[..., 1], b2[..., 2]], -1)
        a = np.where(lain.max(-1) > 0.5, (lain.argmax(-1) + 1) * 85, 0).astype(np.uint8)
        r2.append(np.dstack([*lo, a]))
        for o in obs:
            bpy.data.objects.remove(o)
        print("lembar", m.nama, flush=True)
    from PIL import Image
    kosong = np.zeros((S, S, 4), np.uint8)
    gab = lambda L: np.vstack([np.hstack((L + [kosong] * 32)[i:i + 4]) for i in range(0, 32, 4)])
    for nm, L in (("Rinci", r1), ("Bagian", r2)):
        if mulai:                                            # lembar lama dibaca lagi dari berkas tanpa susut
            A = np.asarray(Image.open(os.path.join(folder, f"T_Modul_{nm}.webp")).convert("RGBA"))
            L = [A[i // 4 * S:i // 4 * S + S, i % 4 * S:i % 4 * S + S] for i in range(mulai)] + L
        Image.fromarray(gab(L)).save(os.path.join(folder, f"T_Modul_{nm}.webp"), lossless=True, exact=True)
        Image.fromarray(gab(L)[..., :3]).save(f"/tmp/ko/_modul_{nm}.png")
    os.remove(tmp)


if __name__ == "__main__":
    from modul_kawasan import DAFTAR_KW
    DAFTAR = DAFTAR + DAFTAR_KW                              # lembar 16 ke atas: dua kawasan New York
    folder = sys.argv[1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if "--lembar" in sys.argv or "--semua" in sys.argv:
        lembar(folder, mulai=int(sys.argv[sys.argv.index("--mulai") + 1]) if "--mulai" in sys.argv else 0)
        bpy.ops.wm.read_factory_settings(use_empty=True)
    if "--lembar" not in sys.argv:
        M = bpy.data.materials.new("M_Modul")
        info = {}
        for no, f in enumerate(DAFTAR + TAMBAHAN):
            tri = []
            for l in (0, 1):
                m = f(l == 0)
                H = panggang(m, 96 if l == 0 else 64)
                W = np.stack([H[:, 0], H[:, 1], np.array(m.K) * 16 / 255.0, np.ones(len(H))], 1)
                ob = jadikan(m, f"SM_{m.nama}_LOD{l}", M, W)
                tri.append(len(m.F))
                ob.location.x = no * 5.0 if "--jajar" in sys.argv else 0.0
            info[m.nama] = {"W": m.W, "H": m.H, "buka": m.buka, "lembar": no if no < len(DAFTAR) else -1, "tri": tri}
            print(m.nama, tri, flush=True)
        json.dump(info, open(os.path.join(folder, "modul.json"), "w"), indent=1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "Modul.blend"), compress=True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(folder, "Modul.glb"), export_format="GLB", export_yup=True, export_texcoords=False, export_normals=True, export_tangents=False,
                                  export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)
