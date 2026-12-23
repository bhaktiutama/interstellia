"""Bagian muka rumah: petak dinding berjendela, pintu, garasi, dan lis tepi, dibuat di Blender lalu ditata ribuan kali di Godot (scripts/rumah_dekat.gd).

python -I modul_rumah.py <folder>            Rumah.glb, Rumah.blend, rumah.json
python -I modul_rumah.py <folder> --lembar   juga T_Rumah_Modul_Rinci.webp dan T_Rumah_Modul_Bagian.webp (gambar lurus dari depan untuk rumah jauh)

Kerangka (meter): x = sepanjang dinding (0 = tengah), y = atas (0 = garis lantai), z = keluar (0 = muka dinding). Petak acuan 3,4 x 2,9 m dengan bukaan
versi web: 0,3 sampai 0,7 lebar petak, 0,32 sampai 0,8 tinggi lantai. COLOR = (AO, keterbukaan ke garis cahaya, bagian x 16 / 255).
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kota"))
import bpy
import numpy as np

import modul as K_
from modul import DINDING, KACA, KAIN, KISI, KUSEN, LANTAI, LOGAM, PAPAN, PINTU, SPANDREL, TRIM, Modul, gantung_ganda, jadikan, panggang, sash  # noqa

W0, H0 = 3.4, 2.9
BUKA = (-0.68, 0.68, 0.928, 2.32)
GENTENG = PAPAN                                              # bagian 7: bahan atap (bubungan, tepi genteng)


def petak(nama, r, buka=BUKA):
    return Modul(nama, W0, H0, buka, r)


def bingkai(m, L, lebar=0.095, tebal=0.024, kepala="datar", ambang=True, k=TRIM):
    """Papan bingkai luar jendela, ambang miring, dan kepala jendela."""
    a, b, c, d = L
    e = lebar
    m.kotak(a - e, a, c, d, 0, tebal, k, 0.004, "zyY")
    m.kotak(b, b + e, c, d, 0, tebal, k, 0.004, "zyY")
    if kepala == "datar":
        m.kotak(a - e, b + e, d, d + 0.115, 0, tebal, k, 0.004, "z")
        m.kotak(a - e - 0.012, b + e + 0.012, d + 0.115, d + 0.132, 0, tebal + 0.020, k, 0.004, "z")
    elif kepala == "mahkota":
        m.kotak(a - e, b + e, d, d + 0.17, 0, tebal, k, 0.004, "z")
        p = [(tebal, d + 0.155), (tebal + 0.018, d + 0.165), (tebal + 0.018, d + 0.180), (tebal + 0.045, d + 0.205), (tebal + 0.070, d + 0.222), (tebal + 0.074, d + 0.245), (0.0, d + 0.258)]
        m.profil(p if m.rinci else [p[0], p[4], p[5], p[6]], a - e - 0.05, b + e + 0.05, k)
        if m.rinci:
            m.kotak(a - e, b + e, d + 0.012, d + 0.026, tebal, tebal + 0.010, k, 0.004, "z")
    elif kepala == "segitiga":
        m.kotak(a - e, b + e, d, d + 0.13, 0, tebal, k, 0.004, "z")
        y0, h = d + 0.13, 0.26
        x = b + e + 0.05
        m.segi([(-x, y0 + 0.03, 0.03), (x, y0 + 0.03, 0.03), (0, y0 + h, 0.03)], k)
        m.kotak(-x, x, y0, y0 + 0.035, 0, 0.075, k, 0.004, "z")
        for sg in (-1, 1):
            q = [(sg * x, y0 + 0.032), (0, y0 + h)]
            n = np.array([sg * (h - 0.032), x])
            n = n / np.linalg.norm(n)
            t = 0.04
            P = [(*q[0], 0), (*q[1], 0), (*q[1], 0.08), (*q[0], 0.08)]
            up = [(p[0] + n[0] * t * 0, p[1] + t, p[2]) for p in P]
            f = lambda Q, N: m.segi(Q if np.dot(np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0])), N) > 0 else Q[::-1], k, N)
            f(up, (n[0], n[1], 0))
            f([P[3], P[2], up[2], up[3]], (0, 0, 1))
            f([P[0], P[1], P[2], P[3]], (-n[0], -n[1], 0))
    elif kepala == "bata":                                       # bata tegak di atas bukaan
        n = 17 if m.rinci else 1
        w = (b - a + 0.24) / n
        for i in range(n):
            x0 = a - 0.12 + i * w
            m.kotak(x0 + (0.005 if m.rinci else 0), x0 + w - (0.005 if m.rinci else 0), d, d + 0.20, 0, 0.012, DINDING, 0, "z")
    if ambang:
        m.kotak(a - e - 0.02, b + e + 0.02, c - 0.045, c, -0.02, tebal + 0.045, k, 0.008, "z")
        if kepala != "bata":
            m.kotak(a - e + 0.01, b + e - 0.01, c - 0.13, c - 0.045, 0, tebal - 0.006, k, 0.004, "zY")


def papan_a(r):
    """Jendela geser 1/1, bingkai datar."""
    m = petak("papan_a", r)
    m.dinding(BUKA)
    m.ceruk(BUKA, -0.10, KUSEN)
    bingkai(m, BUKA)
    gantung_ganda(m, BUKA, -0.035)
    return m


def papan_b(r):
    """Jendela geser 6/6 bermahkota."""
    m = petak("papan_b", r)
    m.dinding(BUKA)
    m.ceruk(BUKA, -0.10, KUSEN)
    bingkai(m, BUKA, kepala="mahkota")
    gantung_ganda(m, BUKA, -0.035, (3, 2), (3, 2))
    return m


def papan_c(r):
    """Dua jendela geser 2/2 sempit berdampingan, kepala segitiga."""
    m = petak("papan_c", r)
    a, b, c, d = BUKA
    m.dinding(BUKA)
    m.ceruk(BUKA, -0.10, KUSEN)
    bingkai(m, BUKA, kepala="segitiga")
    m.kotak(-0.05, 0.05, c, d, -0.06, 0.018, TRIM, 0.004, "zyY")
    gantung_ganda(m, (a, -0.05, c, d), -0.035, (2, 1), (2, 1))
    gantung_ganda(m, (0.05, b, c, d), -0.035, (2, 1), (2, 1))
    return m


def papan_d(r):
    """Bergaya pengrajin: daun atas 4 kotak, daun bawah polos, bingkai lebar bertanduk."""
    m = petak("papan_d", r)
    a, b, c, d = BUKA
    m.dinding(BUKA)
    m.ceruk(BUKA, -0.10, KUSEN)
    e = 0.12
    m.kotak(a - e, a, c, d, 0, 0.026, TRIM, 0.004, "zyY")
    m.kotak(b, b + e, c, d, 0, 0.026, TRIM, 0.004, "zyY")
    m.kotak(a - e - 0.05, b + e + 0.05, d, d + 0.165, 0, 0.036, TRIM, 0.006, "z")
    m.kotak(a - e - 0.07, b + e + 0.07, d + 0.165, d + 0.188, 0, 0.065, TRIM, 0.006, "z")
    m.kotak(a - e - 0.04, b + e + 0.04, c - 0.05, c, -0.02, 0.075, TRIM, 0.010, "z")
    m.kotak(a - e, b + e, c - 0.15, c - 0.05, 0, 0.022, TRIM, 0.004, "zY")
    gantung_ganda(m, BUKA, -0.035, (4, 1), (1, 1))
    return m


def bata_e(r):
    """Dinding bata atau plester: ceruk dalam, ambang batu, bata tegak di atas, jendela 2/2."""
    m = petak("bata_e", r)
    a, b, c, d = BUKA
    m.dinding(BUKA)
    m.ceruk(BUKA, -0.15, bawah=False)
    bingkai(m, BUKA, kepala="bata", ambang=False)
    K_.ambang_bawah(m, a, b, c, tonjol=0.05, lebih=0.08, t=0.09, z=-0.15)
    gantung_ganda(m, BUKA, -0.10, (2, 1), (2, 1))
    return m


def modern_f(r):
    """Dua daun jendela engsel berbingkai gelap tipis."""
    m = petak("modern_f", r)
    a, b, c, d = BUKA
    m.dinding(BUKA)
    m.ceruk(BUKA, -0.10, KUSEN)
    for q in ((a - 0.05, a, c - 0.05, d + 0.05), (b, b + 0.05, c - 0.05, d + 0.05), (a, b, d, d + 0.05), (a, b, c - 0.05, c)):
        m.kotak(*q, 0, 0.018, TRIM, 0.003, "z")
    m.kotak(a, b, c, c + 0.05, -0.07, -0.02, KUSEN, 0.006, "z")
    m.kotak(a, b, d - 0.05, d, -0.07, -0.02, KUSEN, 0.006, "z")
    for x0, x1 in ((a, -0.02), (0.02, b)):
        sash(m, x0 + 0.02, x1 - 0.02, c + 0.05, d - 0.05, -0.03, KUSEN, st=0.055, bw=0.06, at=0.055)
        if r:
            g = x1 - 0.045 if x0 < 0 else x0 + 0.045
            m.kotak(g - 0.010, g + 0.010, c + 0.42, c + 0.56, -0.03, -0.014, LOGAM, 0.003, "z")
    m.kotak(-0.022, 0.022, c + 0.05, d - 0.05, -0.07, -0.02, KUSEN, 0.004, "zyY")
    return m


# ---------- pintu depan: bukaan versi web 1,0 x 2,1 m di tengah petak ----------
PB = (-0.5, 0.5, 0.0, 2.1)


def _pintu(nama, r, daun, atas=False, samping=False, kepala="datar"):
    m = petak(nama, r, PB)
    a, b, c, d = PB
    d2 = d + (0.36 if atas else 0.0)
    a2, b2 = (a - 0.34, b + 0.34) if samping else (a, b)
    L = (a2, b2, 0.0, d2)
    m.dinding(L)
    m.ceruk(L, -0.12, KUSEN, bawah=False)
    m.kotak(a2 - 0.03, b2 + 0.03, -0.02, 0.045, -0.12, 0.05, LANTAI, 0.012, "zy")              # ambang pintu
    bingkai(m, L, 0.11, 0.028, kepala, ambang=False)
    z = -0.055
    for x0, x1 in ((a, a + 0.035), (b - 0.035, b)):
        m.kotak(x0, x1, 0.045, d, z - 0.05, z + 0.03, KUSEN, 0.005, "z")
    m.kotak(a, b, d - 0.035, d + (0.05 if atas else 0.0), z - 0.05, z + 0.03, KUSEN, 0.005, "z")
    if atas:
        m.kotak(a, b, d2 - 0.04, d2, z - 0.05, z + 0.02, KUSEN, 0.005, "z")
        m.bidang(a, b, d + 0.05, d2 - 0.04, z - 0.01, KACA)
        if r:
            for x in (-0.25, 0.0, 0.25):
                m.kotak(x - 0.012, x + 0.012, d + 0.05, d2 - 0.04, z - 0.02, z + 0.006, KUSEN, 0.003, "zyY")
    if samping:
        for x0, x1 in ((a2, a), (b, b2)):
            m.kotak(x0, x1, 0.045, 0.62, z - 0.05, z, PINTU, 0.0, "z")
            if r:
                m.kotak(x0 + 0.07, x1 - 0.07, 0.14, 0.53, z, z + 0.012, PINTU, 0.008, "z")
            sash(m, x0 + 0.005, x1 - 0.005, 0.62, d2 - 0.02, z + 0.01, KUSEN, st=0.045, bagi=(1, 3))
    x0, x1, y0, y1 = a + 0.038, b - 0.038, 0.05, d - 0.038
    daun(m, x0, x1, y0, y1, z)
    # pegangan tuas dan pelat, lubang kunci, engsel
    xg = x1 - 0.07
    if r:
        m.kotak(xg - 0.022, xg + 0.022, 0.92, 1.14, z, z + 0.008, LOGAM, 0.003, "z")
        m.kotak(xg - 0.012, xg + 0.012, 1.01, 1.034, z + 0.008, z + 0.052, LOGAM, 0.004, "z")
        m.kotak(xg - 0.115, xg + 0.012, 1.012, 1.032, z + 0.044, z + 0.060, LOGAM, 0.006, "")
        m.kotak(xg - 0.018, xg + 0.018, 1.20, 1.236, z, z + 0.012, LOGAM, 0.006, "z")
        for y in (0.25, 1.05, 1.82):
            m.kotak(x0 - 0.006, x0 + 0.010, y, y + 0.09, z + 0.0, z + 0.010, LOGAM, 0.003, "z")
    else:
        m.kotak(xg - 0.05, xg + 0.02, 0.98, 1.06, z, z + 0.04, LOGAM, 0, "z")
    return m


def _panel(m, x0, x1, y0, y1, z, kaca=False, bagi=(1, 1)):
    """Panel cekung berlis miring di daun pintu; isi timbul atau kaca."""
    t = 0.022
    for P, N in (([(x0, y0, z), (x1, y0, z), (x1 - t, y0 + t, z - 0.014), (x0 + t, y0 + t, z - 0.014)], (0, 0.5, 0.86)), ([(x1, y1, z), (x0, y1, z), (x0 + t, y1 - t, z - 0.014), (x1 - t, y1 - t, z - 0.014)], (0, -0.5, 0.86)),
                 ([(x0, y1, z), (x0, y0, z), (x0 + t, y0 + t, z - 0.014), (x0 + t, y1 - t, z - 0.014)], (0.5, 0, 0.86)), ([(x1, y0, z), (x1, y1, z), (x1 - t, y1 - t, z - 0.014), (x1 - t, y0 + t, z - 0.014)], (-0.5, 0, 0.86))):
        m.segi(P, PINTU, N)
    x0, x1, y0, y1 = x0 + t, x1 - t, y0 + t, y1 - t
    m.bidang(x0, x1, y0, y1, z - 0.014, KACA if kaca else PINTU)
    if kaca and m.rinci:
        for i in range(1, bagi[0]):
            x = x0 + (x1 - x0) * i / bagi[0]
            m.kotak(x - 0.011, x + 0.011, y0, y1, z - 0.014, z - 0.002, PINTU, 0.003, "zyY")
        for i in range(1, bagi[1]):
            y = y0 + (y1 - y0) * i / bagi[1]
            m.kotak(x0, x1, y - 0.011, y + 0.011, z - 0.014, z - 0.002, PINTU, 0.003, "zxX")
    elif m.rinci and x1 - x0 > 0.12 and y1 - y0 > 0.12:
        e = 0.03
        m.kotak(x0 + e, x1 - e, y0 + e, y1 - e, z - 0.014, z - 0.002, PINTU, 0.012, "z")


def _daun(kotak_):
    """Daun pintu berlubang panel: kotak_ = [(x0, x1, y0, y1, kaca, bagi)] dalam bagian daun."""
    def f(m, x0, x1, y0, y1, z):
        X = sorted({0.0, 1.0, *[q[0] for q in kotak_], *[q[1] for q in kotak_]})
        Y = sorted({0.0, 1.0, *[q[2] for q in kotak_], *[q[3] for q in kotak_]})
        fx, fy = lambda u: x0 + (x1 - x0) * u, lambda v: y0 + (y1 - y0) * v
        for i in range(len(X) - 1):
            for j in range(len(Y) - 1):
                cx, cy = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
                if not any(q[0] < cx < q[1] and q[2] < cy < q[3] for q in kotak_):
                    m.bidang(fx(X[i]), fx(X[i + 1]), fy(Y[j]), fy(Y[j + 1]), z, PINTU)
        for q in kotak_:
            _panel(m, fx(q[0]), fx(q[1]), fy(q[2]), fy(q[3]), z, q[4], q[5])
    return f


P1 = (1, 1)


def pintu_a(r):
    """Enam panel klasik, jendela atas."""
    return _pintu("pintu_a", r, _daun([(.13, .46, .08, .36, 0, P1), (.54, .87, .08, .36, 0, P1), (.13, .46, .44, .78, 0, P1), (.54, .87, .44, .78, 0, P1), (.13, .46, .83, .94, 0, P1), (.54, .87, .83, .94, 0, P1)]), atas=True, kepala="mahkota")


def pintu_b(r):
    """Setengah kaca 9 kotak di atas dua panel, jendela samping."""
    return _pintu("pintu_b", r, _daun([(.13, .87, .47, .94, 1, (3, 3)), (.13, .46, .08, .40, 0, P1), (.54, .87, .08, .40, 0, P1)]), samping=True, kepala="datar")


def pintu_c(r):
    """Gaya pengrajin: tiga kaca kecil di atas, dua panel tegak."""
    return _pintu("pintu_c", r, _daun([(.12, .35, .72, .92, 1, P1), (.385, .615, .72, .92, 1, P1), (.65, .88, .72, .92, 1, P1), (.12, .46, .08, .64, 0, P1), (.54, .88, .08, .64, 0, P1)]), kepala="datar")


def pintu_d(r):
    """Kaca penuh satu lembar, bingkai ramping, kepala segitiga."""
    return _pintu("pintu_d", r, _daun([(.15, .85, .13, .94, 1, (2, 5))]), kepala="segitiga")


def garasi(r):
    """Pintu garasi berpanel 4 baris x 4 kolom, baris atas berkaca. Acuan 3,0 x 2,3 m."""
    m = Modul("garasi", 5.5, 3.0, (-1.5, 1.5, 0.0, 2.3), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.14, TRIM, bawah=False)
    bingkai(m, m.buka, 0.13, 0.026, "datar", ambang=False)
    z = -0.10
    for j in range(4):
        y0, y1 = 0.02 + j * 0.57, 0.02 + (j + 1) * 0.57 - 0.006
        X = [a + 0.01 + (b - a - 0.02) * i / 4 for i in range(5)]
        for i in range(4):
            _daun([(.09, .91, .16, .84, j == 3, (2, 1))])(m, X[i], X[i + 1], y0, y1, z)
        m.segi([(a, y1, z), (b, y1, z), (b, y1 + 0.006, z - 0.01), (a, y1 + 0.006, z - 0.01)], KISI, (0, 0.5, 0.86))
    m.kotak(a, b, 0, 0.022, z - 0.03, z + 0.012, KAIN, 0.004, "zy")                            # karet bawah
    if r:
        m.kotak(-0.09, 0.09, 0.30, 0.33, z + 0.0, z + 0.03, LOGAM, 0.006, "z")
    return m


# ---------- lis sepanjang tepi: x = panjang (acuan 1 m, ditarik), y = atas, z = keluar ----------
def _lis(nama, prof, k, r, sederhana=None, tutup=True):
    m = Modul(nama, 1.0, 1.0, None, r)
    m.profil(prof if r or sederhana is None else sederhana, -0.5, 0.5, k, tutup=tutup)
    return m


def sudut(r):
    """Papan sudut tegak, siku dua muka 11 cm. Tegak lurus: y = tinggi (acuan 1 m), sudut di (0, 0)."""
    m = Modul("sudut", 1.0, 1.0, None, r)
    e, t = 0.115, 0.024
    m.segi([(-e, 0, t), (t, 0, t), (t, 1, t), (-e, 1, t)], TRIM)
    m.segi([(t, 0, t), (t, 0, -e), (t, 1, -e), (t, 1, t)], TRIM)
    m.segi([(-e, 0, 0), (-e, 0, t), (-e, 1, t), (-e, 1, 0)], TRIM)
    m.segi([(t, 0, -e), (0, 0, -e), (0, 1, -e), (t, 1, -e)], TRIM)
    return m


def fondasi(r):
    return _lis("fondasi", [(0.030, -0.6), (0.030, 0.0), (0.030, 0.24), (0.018, 0.262), (0.0, 0.268)], LANTAI, r, [(0.03, -0.6), (0.03, 0.25), (0.0, 0.268)])


def pangkal(r):
    """Papan air di atas fondasi."""
    return _lis("pangkal", [(0.0, 0.262), (0.042, 0.262), (0.046, 0.275), (0.022, 0.292), (0.022, 0.42), (0.0, 0.43)], TRIM, r, [(0.0, 0.262), (0.044, 0.265), (0.022, 0.292), (0.0, 0.43)])


def lisplang(r):
    """Tepi bawah atap: papan lisplang, bibir seng, dan ujung genteng. y = 0 di tepi atas bidang atap, z = 0 di ujung atap; menjorok ke luar +z."""
    m = Modul("lisplang", 1.0, 1.0, None, r)
    m.segi([(-0.5, -0.19, 0.0), (0.5, -0.19, 0.0), (0.5, -0.012, 0.0), (-0.5, -0.012, 0.0)], TRIM)
    m.segi([(-0.5, -0.19, -0.03), (0.5, -0.19, -0.03), (0.5, -0.19, 0.0), (-0.5, -0.19, 0.0)], TRIM, (0, -1, 0))
    m.profil([(0.0, -0.030), (0.014, -0.034), (0.016, -0.026), (0.012, -0.012)] if r else [(0.0, -0.030), (0.014, -0.012)], -0.5, 0.5, LOGAM, tutup=False)
    m.profil([(0.012, -0.012), (0.026, -0.010), (0.028, 0.004)], -0.5, 0.5, GENTENG, tutup=False)
    m.segi([(-0.5, 0.004, 0.028), (0.5, 0.004, 0.028), (0.5, 0.012, -0.20), (-0.5, 0.012, -0.20)], GENTENG, (0, 1, 0.03))
    return m


def bubungan(r):
    """Penutup bubungan melipat ke dua sisi; kemiringan diberi shader lewat a.y (tan). z = kedua arah."""
    m = Modul("bubungan", 1.0, 1.0, None, r)
    n = 5 if r else 2
    for sg in (-1, 1):
        for i in range(n):
            x0, x1 = -0.5 + i / n, -0.5 + (i + 1) / n
            y0, y1 = (0.008, 0.024) if r else (0.016, 0.016)
            P = [(x0, y0, 0), (x1, y1, 0), (x1, y1, sg * 0.155), (x0, y0, sg * 0.155)]
            m.segi(P if sg > 0 else P[::-1], GENTENG, (0, 1, 0.0))
            Q = [(x0, y0 - 0.012, sg * 0.155), (x1, y1 - 0.024, sg * 0.155), (x1, y1, sg * 0.155), (x0, y0, sg * 0.155)]
            m.segi(Q if sg > 0 else Q[::-1], GENTENG, (0, 0, sg))
            if r:
                P = [(x1, y1 - 0.02, 0), (x1, y1 - 0.02, sg * 0.155), (x1, y1, sg * 0.155), (x1, y1, 0)]
                m.segi(P if sg < 0 else P[::-1], GENTENG, (1, 0, 0))
    return m


def soffit(r):
    """Papan bawah tritisan: z dari 0 (dinding) sampai 1 (lisplang), ditarik; menghadap ke bawah."""
    m = Modul("soffit", 1.0, 1.0, None, r)
    n = 6 if r else 1
    for i in range(n):
        z0, z1 = i / n, (i + 1) / n
        m.segi([(-0.5, 0, z1), (-0.5, 0, z0), (0.5, 0, z0), (0.5, 0, z1)], TRIM, (0, -1, 0))
    return m


def segitiga(r):
    """Dinding segitiga di bawah atap pelana: x -0,5..0,5, y 0..1; ditarik ke ukuran sebenarnya."""
    m = Modul("segitiga", 1.0, 1.0, None, r)
    m.segi([(-0.5, 0, 0), (0.5, 0, 0), (0, 1, 0)], DINDING)
    return m


def polos(r):
    m = Modul("polos", 1.0, 1.0, None, r)
    m.dinding()
    return m


def ventilasi(r):
    """Kisi loteng di segitiga: 0,6 x 0,8 m bingkai dan bilah miring."""
    m = Modul("ventilasi", 1.0, 1.0, None, r)
    a, b, c, d = -0.27, 0.27, 0.0, 0.72
    e = 0.07
    for q in ((a - e, a, c - e, d + e), (b, b + e, c - e, d + e), (a, b, c - e, c), (a, b, d, d + e)):
        m.kotak(*q, 0, 0.026, TRIM, 0.005, "z")
    m.kotak(a - e - 0.02, b + e + 0.02, d + e, d + e + 0.03, 0, 0.05, TRIM, 0.005, "z")
    m.bidang(a, b, c, d, 0.002, KISI)
    n = 11 if r else 4
    for i in range(n):
        y = c + (d - c) * i / n
        h = (d - c) / n
        m.segi([(a, y + h * 0.10, 0.024), (b, y + h * 0.10, 0.024), (b, y + h * 1.05, 0.003), (a, y + h * 1.05, 0.003)], TRIM, (0, 0.55, 0.83))
        m.segi([(a, y + h * 0.10, 0.003), (b, y + h * 0.10, 0.003), (b, y + h * 0.10, 0.024), (a, y + h * 0.10, 0.024)], TRIM, (0, -1, 0))
    return m


def cerobong(r):
    """Cerobong bata: badan 0,62 x 0,46, mahkota bertingkat, tutup beton, dua pipa tanah liat. y = 0 di bubungan, menembus 1,6 m ke bawah."""
    m = Modul("cerobong", 1.0, 1.0, None, r)
    k = lambda w, d, y0, y1, bh, b=0.0: m.kotak(-w / 2, w / 2, y0, y1, -d / 2, d / 2, bh, b, "")
    k(0.62, 0.46, -1.6, 0.62, DINDING)
    k(0.68, 0.52, 0.62, 0.70, DINDING)
    k(0.74, 0.58, 0.70, 0.86, DINDING)
    k(0.80, 0.64, 0.86, 0.94, LANTAI, 0.015)
    n = 14 if r else 6
    for x in (-0.17, 0.17):
        prof = [(0.105, 0.94), (0.105, 1.14), (0.122, 1.15), (0.122, 1.19), (0.085, 1.19), (0.085, 1.0)]
        for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
            for i in range(n):
                t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
                P = [(x + r0 * math.cos(-t0), y0, r0 * math.sin(-t0)), (x + r0 * math.cos(-t1), y0, r0 * math.sin(-t1)), (x + r1 * math.cos(-t1), y1, r1 * math.sin(-t1)), (x + r1 * math.cos(-t0), y1, r1 * math.sin(-t0))]
                nr = np.array([y1 - y0, -(r1 - r0)])
                nr = nr / max(np.linalg.norm(nr), 1e-9)
                N = [(math.cos(-t) * nr[0], nr[1], math.sin(-t) * nr[0]) for t in (t0, t1, t1, t0)]
                c = np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])) if np.linalg.norm(np.subtract(P[2], P[1])) > 1e-9 else np.zeros(3)
                if np.dot(c, N[0]) < 0:
                    P, N = P[::-1], N[::-1]
                m.segi(P, SPANDREL, np.array(N))
    return m


def pipa_atap(r):
    """Pipa ventilasi atap dengan kerah karet, tinggi 45 cm."""
    m = Modul("pipa_atap", 1.0, 1.0, None, r)
    n = 12 if r else 6
    for prof, k in (([(0.13, -0.05), (0.13, 0.02), (0.06, 0.09), (0.042, 0.11)], KAIN), ([(0.040, 0.05), (0.040, 0.45), (0.034, 0.45), (0.034, 0.30)], LOGAM)):
        for (r0, y0), (r1, y1) in zip(prof[:-1], prof[1:]):
            for i in range(n):
                t0, t1 = -2 * math.pi * i / n, -2 * math.pi * (i + 1) / n
                P = [(r0 * math.cos(t0), y0, r0 * math.sin(t0)), (r0 * math.cos(t1), y0, r0 * math.sin(t1)), (r1 * math.cos(t1), y1, r1 * math.sin(t1)), (r1 * math.cos(t0), y1, r1 * math.sin(t0))]
                nr = np.array([y1 - y0, -(r1 - r0)]) / max(math.hypot(y1 - y0, r1 - r0), 1e-9)
                N = np.array([(math.cos(t) * nr[0], nr[1], math.sin(t) * nr[0]) for t in (t0, t1, t1, t0)])
                if np.dot(np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0])), N[0] + N[2]) < 0:
                    P, N = P[::-1], N[::-1]
                m.segi(P, k, N)
    return m


def lampu(r):
    """Lampu dinding di samping pintu: pelat, lengan, sangkar kaca."""
    m = Modul("lampu", 1.0, 1.0, None, r)
    m.kotak(-0.055, 0.055, -0.11, 0.11, 0, 0.018, LOGAM, 0.006, "z")
    m.kotak(-0.012, 0.012, 0.045, 0.069, 0.018, 0.115, LOGAM, 0.004, "z")
    z = 0.115
    m.kotak(-0.062, 0.062, -0.135, -0.118, z - 0.062, z + 0.062, LOGAM, 0.004, "")
    m.kotak(-0.070, 0.070, 0.055, 0.070, z - 0.070, z + 0.070, LOGAM, 0.004, "")
    m.kotak(-0.040, 0.040, 0.070, 0.105, z - 0.040, z + 0.040, LOGAM, 0.012, "y")
    for x in (-1, 1):
        for q in (-1, 1):
            m.kotak(x * 0.052 - 0.006, x * 0.052 + 0.006, -0.118, 0.055, z + q * 0.052 - 0.006, z + q * 0.052 + 0.006, LOGAM, 0, "yY")
    m.kotak(-0.046, 0.046, -0.118, 0.055, z - 0.046, z + 0.046, PAPAN, 0, "yY")
    return m


PETAK_ = [papan_a, papan_b, papan_c, papan_d, bata_e, modern_f, pintu_a, pintu_b, pintu_c, pintu_d, garasi]                 # punya lembar gambar jauh (0 sampai 10)
LIS = [sudut, fondasi, pangkal, lisplang, bubungan, soffit, segitiga, polos, ventilasi, cerobong, pipa_atap, lampu]


def main(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if "--lembar" in sys.argv:
        K_.DAFTAR = PETAK_ + [polos] * (16 - len(PETAK_))
        os.makedirs("/tmp/ko", exist_ok=True)
        K_.lembar(folder)
        for n in ("Rinci", "Bagian"):
            os.replace(os.path.join(folder, f"T_Modul_{n}.webp"), os.path.join(folder, f"T_Rumah_Modul_{n}.webp"))
        bpy.ops.wm.read_factory_settings(use_empty=True)
    M = bpy.data.materials.new("M_Rumah")
    info = {}
    for no, f in enumerate(PETAK_ + LIS):
        tri = []
        for l in (0, 1):
            m = f(l == 0)
            H = panggang(m, 96 if l == 0 else 64) if f in PETAK_ or f in (ventilasi, lampu) else np.ones((len(m.V), 2)) * [1.0, 0.9]
            W = np.stack([H[:, 0], H[:, 1], np.array(m.K) * 16 / 255.0, np.ones(len(H))], 1)
            jadikan(m, f"SM_{m.nama}_LOD{l}", M, W)
            tri.append(len(m.F))
        info[m.nama] = {"W": m.W, "H": m.H, "buka": m.buka, "tri": tri}
        print(m.nama, tri, flush=True)
    json.dump(info, open(os.path.join(folder, "rumah.json"), "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "Rumah.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, "Rumah.glb"), export_format="GLB", export_yup=True, export_texcoords=False, export_normals=True, export_tangents=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)


if __name__ == "__main__":
    main(sys.argv[1])
