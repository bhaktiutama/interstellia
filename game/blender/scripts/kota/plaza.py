"""Benda kegiatan di alun-alun New York: truk makanan, panggung musik, gitar, meja catur, kuda-kuda lukis, lapak buku, gerobak bunga dan es, meja makan, lampion.

python -E -s plaza.py <folder>      menulis Plaza.glb dan Plaza.blend

Semua nama karangan sendiri. Titik asal di tanah, muka depan ke +z. Tempat orang yang memakainya ada di game/godot/scripts/plaza.gd.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np

from kawasan_cyber import padat
from kawasan_modern import daun
from benda import BAJA, BETON, CAT, KACA, KAIN, KARET, KAYU, KROM, NYALA, TUANG, Benda
import benda

PUTIH, GELAP, HANGAT, KREM, ABU = (236, 234, 226), (34, 36, 40), (255, 206, 140), (226, 212, 182), (150, 152, 154)
JATI, TUA = (150, 104, 62), (92, 62, 40)


def roda(m, x, z, r=0.36, lebar=0.22):
    sg = 1 if z > 0 else -1
    m.warna = (24, 24, 26)
    m.bubut([(r * 0.62, -lebar / 2), (r * 0.96, -lebar / 2), (r, -lebar / 2 + 0.03), (r, lebar / 2 - 0.03), (r * 0.96, lebar / 2), (r * 0.62, lebar / 2)], KARET, 26, (x, r, z), "z")
    m.warna = (196, 198, 200)
    q = [(0.001, 0.05), (r * 0.16, 0.05), (r * 0.20, 0.02), (r * 0.5, -0.01), (r * 0.62, 0.05)]
    m.bubut([(a, b * sg) for a, b in (q if sg > 0 else q)][::-1 if sg > 0 else 1], KROM, 20, (x, r, z + sg * (lebar / 2 - 0.05)), "z")
    if m.rinci:
        m.warna = (60, 62, 66)
        for i in range(5):
            a = i * 2 * math.pi / 5
            m.bubut([(0.016, 0.0), (0.016, 0.02), (0.001, 0.022)] if sg > 0 else [(0.001, -0.022), (0.016, -0.02), (0.016, 0.0)], BAJA, 8, (x + r * 0.34 * math.cos(a), r + r * 0.34 * math.sin(a), z + sg * (lebar / 2 - 0.05)), "z")


def piring(m, x, y, z, no, q):
    """Makanan di piring atau kotak kertas."""
    m.warna = (244, 242, 236)
    m.bubut([(0.001, 0), (0.07, 0), (0.11, 0.018), (0.105, 0.020), (0.065, 0.006), (0.001, 0.006)], CAT, 16, (x, y, z))
    if not m.rinci:
        return
    c = [[(196, 120, 52), (96, 140, 52), (200, 62, 40)], [(226, 186, 110), (210, 160, 86), (150, 60, 40)], [(120, 70, 42), (230, 200, 130), (90, 130, 60)]][no % 3]
    for i in range(9):
        a, r = q.uniform(0, 6.28), q.uniform(0, 0.045)
        m.warna = c[i % 3]
        w = q.uniform(0.014, 0.026)
        m.bubut([(0.001, 0), (w, w * 0.4), (w * 0.8, w * 1.1), (0.001, w * 1.4)], KAIN, 8, (x + r * math.cos(a), y + 0.007 + q.uniform(0, 0.012), z + r * math.sin(a)))


def gelas(m, x, y, z, c, tinggi=0.11):
    m.warna = c
    m.bubut([(0.001, 0), (0.030, 0), (0.040, tinggi), (0.037, tinggi), (0.030, tinggi - 0.015), (0.001, tinggi - 0.015)], CAT, 12, (x, y, z))


def truk(huruf, nama, sub, cat, pita, warna_teks, dapur):
    """Truk makanan: badan kotak bersudut bulat, kabin di kiri, bukaan layanan di +z dengan awning terangkat, meja saji, dapur bercahaya, papan menu."""
    def f(r):
        m = Benda("pz_truk_" + huruf, r)
        q = np.random.default_rng(ord(huruf))
        # badan: x -1.9..2.9, tinggi 0.55..2.85, z -1.05..1.05, bukaan x -1.0..1.9, y 1.15..2.25
        a, b, c, d = -1.0, 1.9, 1.16, 2.26
        m.warna = cat
        m.kotak(-1.9, 2.9, 0.50, c, -1.05, 1.05, CAT, 0.05, "Y")
        m.kotak(-1.9, a, c, d, -1.05, 1.05, CAT, 0.0, "yYX"), m.kotak(b, 2.9, c, d, -1.05, 1.05, CAT, 0.0, "yYx")
        m.kotak(a, b, c, d, -1.05, -0.99, CAT, 0.0, "yYxX")
        m.warna = tuple(min(255, int(v * 0.5 + 120)) for v in cat)
        m.kotak(-1.9, 2.9, d, 2.86, -1.05, 1.05, CAT, 0.05, "y")
        m.warna = pita
        for y in ((0.62, 0.70), (0.74, 0.77)):
            m.kotak(-1.905, 2.905, *y, -1.056, 1.056, CAT, 0.0, "yY")
        if r:                                                      # keling di sambungan panel, tutup gas, kisi
            m.warna = (200, 200, 200)
            for x in np.arange(-1.8, 2.85, 0.23):
                m.kotak(x - 0.008, x + 0.008, 0.98, 0.996, 1.05, 1.056, BAJA, 0.0, "z")
            m.warna = (40, 42, 46)
            for i in range(6):
                m.kotak(2.15, 2.65, 0.85 + i * 0.035, 0.865 + i * 0.035, 1.05, 1.06, BAJA, 0.0, "z")
            m.warna = (180, 182, 186)
            m.kotak(-1.72, -1.34, 0.82, 1.06, 1.05, 1.062, BAJA, 0.008, "z")
        # dalam dapur
        m.warna = (186, 188, 190)
        m.segi([(a, c, -0.98), (b, c, -0.98), (b, d, -0.98), (a, d, -0.98)], BAJA)
        m.warna = (206, 206, 202)
        m.segi([(a, c, 1.0), (a, c, -0.98), (a, d, -0.98), (a, d, 1.0)], BAJA), m.segi([(b, c, 1.0), (b, c, -0.98), (b, d, -0.98), (b, d, 1.0)][::-1], BAJA)
        m.warna = (120, 120, 120)
        m.segi([(a, d, 1.0), (b, d, 1.0), (b, d, -0.98), (a, d, -0.98)][::-1], BAJA)
        m.warna = HANGAT
        m.kotak(a + 0.2, b - 0.2, d - 0.05, d - 0.02, -0.1, 0.02, NYALA, 0.0, "Y")
        m.warna = (150, 150, 152)
        m.kotak(a, b, c, c + 0.02, -0.98, 0.9, BAJA, 0.0, "y")
        if r:
            m.warna = (130, 132, 134)
            m.kotak(a + 0.1, b - 0.1, 1.74, 1.765, -0.98, -0.70, BAJA, 0.0, "z")
            for i in range(16):                                    # botol, panci, kotak di rak belakang
                m.warna = [(200, 60, 40), (230, 180, 60), (70, 120, 70), (236, 232, 220), (60, 70, 90)][int(q.integers(5))]
                x, h, w = a + 0.22 + i * 0.16, q.uniform(0.10, 0.24), q.uniform(0.03, 0.055)
                m.bubut([(w, 0), (w, h * 0.7), (w * 0.4, h * 0.85), (w * 0.4, h), (0.001, h)], CAT, 10, (x, 1.765, -0.84 + q.uniform(-0.05, 0.05)))
            m.warna = (50, 52, 56)
            m.kotak(a + 0.25, a + 1.25, c + 0.02, c + 0.24, -0.95, -0.45, BAJA, 0.01)
            m.warna = (90, 92, 96)
            m.bubut([(0.001, 0.02), (0.14, 0.02), (0.15, 0.18), (0.14, 0.18), (0.13, 0.05), (0.001, 0.05)], BAJA, 18, (a + 0.5, c + 0.23, -0.7))
            m.bubut([(0.001, 0), (0.17, 0), (0.20, 0.05), (0.19, 0.05), (0.16, 0.012), (0.001, 0.012)], TUANG, 18, (a + 0.98, c + 0.245, -0.7))
            m.warna = dapur
            m.kotak(b - 1.1, b - 0.2, c + 0.02, c + 0.17, -0.95, -0.55, CAT, 0.01)
        # meja saji dan awning
        m.warna = (206, 208, 210)
        m.kotak(a - 0.05, b + 0.05, c - 0.035, c, 0.98, 1.42, BAJA, 0.008)
        for x in (a + 0.1, (a + b) / 2, b - 0.1):
            m.warna = (150, 152, 154)
            m.batang((x, c - 0.035, 1.36), (x, c - 0.34, 1.055), 0.012, BAJA)
        m.warna = tuple(min(255, int(v * 0.5 + 120)) for v in cat)
        m.di((0, d, 1.03), 0, -0.34)
        m.kotak(a - 0.02, b + 0.02, 0.0, 0.05, 0.0, 1.12, CAT, 0.01)
        m.warna = HANGAT
        m.kotak(a + 0.15, b - 0.15, -0.012, 0.0, 0.50, 0.56, NYALA, 0.0, "Y")
        m.di()
        for x in (a + 0.05, b - 0.05):
            m.warna = (190, 192, 194)
            m.batang((x, c + 0.25, 1.05), (x, d + 0.33, 1.98), 0.014, KROM)
        # isi meja saji
        for i in range(4 if r else 2):
            piring(m, a + 0.35 + i * 0.62, c, 1.22, i + ord(huruf), q)
            gelas(m, a + 0.62 + i * 0.62, c, 1.16 + 0.1 * (i % 2), [(214, 70, 50), (240, 238, 230), (70, 130, 120)][i % 3])
        # papan menu di sisi kanan bukaan
        m.warna = (30, 32, 36)
        m.kotak(b + 0.12, 2.82, 1.24, 2.20, 1.05, 1.08, CAT, 0.01, "z")
        if r:
            padat(m, "MENU", (b + 2.94) / 2, 2.06, 1.081, 0.075, HANGAT, tebal=0.003)
            for i, (n_, h_) in enumerate(dict(a=(("Carnitas", 6), ("Baja Fish", 7), ("Black Bean", 5), ("Elote", 4)), b=(("Miso", 9), ("Chili Oil", 9), ("Cold Soba", 8), ("Gyoza", 5)), c=(("Espresso", 3), ("Flat White", 4), ("Cinnamon Bun", 4), ("Cocoa", 3)))[huruf]):
                padat(m, n_, b + 0.42, 1.90 - i * 0.16, 1.081, 0.045, PUTIH, tebal=0.0)
                padat(m, str(h_), 2.70, 1.90 - i * 0.16, 1.081, 0.045, HANGAT, tebal=0.0)
        # nama di atas
        m.warna = pita                                              # papan nama di tepi atap, di atas awning
        m.kotak(a - 0.1, b + 0.1, 2.84, 3.30, 0.92, 0.98, CAT, 0.02)
        padat(m, nama, 0.45, 2.965, 0.981, 0.22 if len(nama) < 12 else 0.20, warna_teks if huruf != "c" else PUTIH, tebal=0.02, k=CAT)
        m.warna = HANGAT
        m.kotak(a, b, 2.865, 2.885, 0.98, 1.0, NYALA, 0.0, "z")
        padat(m, sub, 0.45, 0.84, 1.051, 0.10, warna_teks, tebal=0.006, k=CAT)
        m.di((0, 0, 0), math.pi)
        padat(m, nama, -0.45, 1.70, 1.056, 0.36, warna_teks, tebal=0.02, k=CAT)
        padat(m, sub, -0.45, 1.40, 1.056, 0.12, warna_teks, tebal=0.006, k=CAT)
        m.di()
        # kabin
        m.warna = cat
        P = [(-1.9, 0.5), (-3.05, 0.5), (-3.12, 1.12), (-2.92, 1.22), (-2.52, 2.12), (-2.30, 2.24), (-1.9, 2.26)]
        for sg in (1, -1):
            for i in range(1, 6):
                p = [(*P[0], 0.98 * sg), (*P[i], 0.98 * sg), (*P[i + 1], 0.98 * sg)]
                m.segi(p[::-1] if sg > 0 else p, CAT)
        for i in range(1, 6):
            (x0, y0), (x1, y1) = P[i], P[i + 1]
            m.warna = cat
            m.segi([(x0, y0, -0.98), (x0, y0, 0.98), (x1, y1, 0.98), (x1, y1, -0.98)], CAT)
        m.warna = (40, 52, 60)                                     # kaca depan dan samping
        (x0, y0), (x1, y1) = P[3], P[4]
        t0, t1 = 0.10, 0.94
        w0, w1 = (x0 + (x1 - x0) * t0 - 0.012, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1 - 0.012, y0 + (y1 - y0) * t1)
        m.segi([(*w0, -0.88), (*w0, 0.88), (*w1, 0.84), (*w1, -0.84)], KACA)
        for sg in (1, -1):
            p = [(-2.70, 1.30, 0.986 * sg), (-2.02, 1.30, 0.986 * sg), (-2.02, 2.02, 0.986 * sg), (-2.40, 2.02, 0.986 * sg)]
            m.segi(p if sg > 0 else p[::-1], KACA)
        m.warna = (255, 244, 220)
        for z in (-0.72, 0.72):
            m.bubut([(0.10, 0.0), (0.085, -0.03), (0.001, -0.04)][::-1], NYALA, 18, (-3.10, 0.90, z), "x")
            m.warna = (190, 192, 194)
            m.bubut([(0.125, 0.01), (0.125, -0.02), (0.10, -0.02)][::-1], KROM, 18, (-3.10, 0.90, z), "x")
            m.warna = (255, 244, 220)
        m.warna = (60, 62, 66)
        m.kotak(-3.22, -3.02, 0.42, 0.58, -1.02, 1.02, BAJA, 0.03), m.kotak(2.88, 3.0, 0.42, 0.56, -1.02, 1.02, BAJA, 0.02)
        m.warna = (30, 32, 36)
        m.kotak(-3.135, -3.09, 0.72, 1.02, -0.48, 0.48, BAJA, 0.01)
        m.kotak(-2.9, 2.85, 0.30, 0.52, -0.9, 0.9, TUANG, 0.0, "Y")
        m.kotak(-1.96, 1.28, 0.13, 0.52, -1.02, 1.02, CAT, 0.02, "Y"), m.kotak(2.22, 2.88, 0.20, 0.52, -1.02, 1.02, CAT, 0.02, "Y")
        for x in (-2.42, 1.75):
            for z in (-0.90, 0.90):
                roda(m, x, z, 0.38, 0.24)
        m.warna = (170, 172, 176)                                  # cerobong dan kotak pendingin di atap
        m.bubut([(0.12, 0), (0.12, 0.34), (0.19, 0.36), (0.19, 0.42), (0.001, 0.46)], BAJA, 16, (1.3, 2.86, -0.3))
        m.kotak(-0.9, 0.1, 2.86, 3.10, -0.5, 0.4, BAJA, 0.03, "y")
        return m
    return f


def panggung(r):
    """Panggung kecil 4,4 x 3 m: dek kayu setinggi 24 cm, dua pengeras suara, penguat, mik, kajon, rangka lampu di belakang dengan kain nama."""
    m = Benda("pz_panggung", r)
    q = np.random.default_rng(4)
    for i in range(22 if r else 6):
        n = 22 if r else 6
        w = q.uniform(0.80, 1.10)
        m.warna = tuple(int(v * w) for v in JATI)
        w = 4.4 / n
        m.kotak(-2.2 + i * w + 0.003, -2.2 + (i + 1) * w - 0.003, 0.18, 0.24, -1.5, 1.5, KAYU, 0.004, "y")
    m.warna = (32, 32, 36)
    m.kotak(-2.17, 2.17, 0.0, 0.18, -1.47, 1.47, CAT, 0.0, "yY")
    m.warna = (60, 62, 66)
    for x in (-2.05, 2.05):
        for dx, dz in ((-0.1, -0.1), (0.1, -0.1), (-0.1, 0.1), (0.1, 0.1)):
            m.batang((x + dx, 0.24, -1.3 + dz), (x + dx, 2.9, -1.3 + dz), 0.018, BAJA)
        for i in range(9 if r else 0):
            y = 0.3 + i * 0.29
            for p, o in (((-0.1, -0.1), (0.1, -0.1)), ((-0.1, 0.1), (0.1, 0.1)), ((-0.1, -0.1), (-0.1, 0.1)), ((0.1, -0.1), (0.1, 0.1))):
                m.batang((x + p[0], y, -1.3 + p[1]), (x + o[0], y + 0.27, -1.3 + o[1]), 0.008, BAJA, 4)
    for dy, dz in ((2.72, -1.4), (2.9, -1.4), (2.72, -1.2), (2.9, -1.2)):
        m.batang((-2.15, dy, dz), (2.15, dy, dz), 0.018, BAJA)
    for i in range(5):
        x = -1.6 + i * 0.8
        m.warna = (26, 26, 30)
        m.bubut([(0.06, 0.16), (0.075, 0.0), (0.06, 0.0)], CAT, 14, (x, 2.52, -1.18))
        m.warna = [(255, 200, 130), (255, 130, 90), (255, 226, 180), (120, 190, 255), (255, 200, 130)][i]
        m.bubut([(0.001, 0.02), (0.066, 0.02)], NYALA, 14, (x, 2.50, -1.18))
    m.warna = (28, 44, 62)
    m.segi([(-1.9, 0.7, -1.28), (1.9, 0.7, -1.28), (1.9, 2.66, -1.28), (-1.9, 2.66, -1.28)], KAIN), m.segi([(-1.9, 0.7, -1.29), (1.9, 0.7, -1.29), (1.9, 2.66, -1.29), (-1.9, 2.66, -1.29)][::-1], KAIN)
    padat(m, "SQUARE", 0, 1.86, -1.279, 0.34, HANGAT, tebal=0.0, k=CAT), padat(m, "SESSIONS", 0, 1.40, -1.279, 0.28, PUTIH, tebal=0.0, k=CAT), padat(m, "live every day", 0, 1.10, -1.279, 0.11, (150, 190, 210), tebal=0.0, k=CAT)
    for sg in (-1, 1):                                            # pengeras suara
        m.di((sg * 1.85, 0.24, 1.05), -sg * 0.30)
        m.warna = (28, 28, 32)
        m.kotak(-0.20, 0.20, 0.0, 0.95, -0.18, 0.18, CAT, 0.02)
        m.warna = (58, 60, 64)
        for y, a in ((0.28, 0.15), (0.66, 0.10), (0.85, 0.045)):
            m.bubut([(a, 0.0), (a * 0.9, 0.012), (a * 0.35, -0.03), (0.001, 0.0)], KARET, 20, (0, y, 0.182), "z")
        m.di()
    m.di((1.25, 0.24, -0.65), 0.0)                                # penguat gitar
    m.warna = (40, 34, 30)
    m.kotak(-0.28, 0.28, 0.03, 0.50, -0.13, 0.13, CAT, 0.02)
    m.warna = (170, 150, 110)
    m.kotak(-0.25, 0.25, 0.06, 0.38, 0.13, 0.135, KAIN, 0.0, "z")
    m.di()
    m.warna = (176, 120, 66)                                      # kajon
    m.kotak(0.92, 1.24, 0.25, 0.73, -0.12, 0.20, KAYU, 0.012)
    m.warna = (26, 26, 28)
    m.bubut([(0.15, 0.24), (0.15, 0.262), (0.02, 0.275), (0.012, 0.28), (0.012, 1.42), (0.001, 1.42)], BAJA, 16, (-0.55, 0, 0.72))
    m.batang((-0.55, 1.42, 0.72), (-0.55, 1.52, 0.42), 0.008, BAJA)
    m.bubut([(0.001, 0), (0.026, 0.01), (0.030, 0.05), (0.018, 0.09), (0.014, 0.17), (0.001, 0.17)], BAJA, 12, (-0.55, 1.47, 0.36))
    if r:
        m.warna = (22, 22, 24)
        t = np.linspace(0, 1, 22)
        m.pipa(np.stack([-0.55 + 1.8 * t, 0 * t + 0.25, 0.72 - 1.3 * t + 0.25 * np.sin(t * 9)], 1), 0.006, KARET, 6)
        m.pipa(np.stack([-0.5 - 1.2 * t, 0 * t + 0.25, 0.1 + 0.9 * t + 0.15 * np.sin(t * 11)], 1), 0.006, KARET, 6)
    m.warna = (70, 46, 30)                                         # kotak gitar terbuka di tepi depan, berisi uang receh
    m.di((-1.2, 0.24, 1.15), 0.25)
    m.kotak(-0.50, 0.50, 0.0, 0.11, -0.17, 0.17, KAIN, 0.02)
    m.warna = (150, 30, 40)
    m.segi([(-0.46, 0.112, 0.14), (0.46, 0.112, 0.14), (0.46, 0.112, -0.14), (-0.46, 0.112, -0.14)], KAIN)
    if r:
        for i in range(12):
            m.warna = (214, 184, 90)
            m.bubut([(0.012, 0), (0.012, 0.003), (0.001, 0.003)], KROM, 8, (q.uniform(-0.4, 0.4), 0.113, q.uniform(-0.1, 0.1)))
    m.di()
    return m


def gitar(r):
    """Gitar akustik seukuran pemain 1,75 m yang berdiri di titik asal menghadap +z; lehernya ke kiri pemain."""
    m = Benda("pz_gitar", r)
    A, B = np.array([-0.10, 1.03, 0.175]), np.array([0.52, 1.275, 0.205])
    u = (B - A) / np.linalg.norm(B - A)
    n = np.cross(u, [0, 1.0, 0])
    n = np.array([0.0, 0.10, 1.0])
    n -= u * (n @ u)
    n /= np.linalg.norm(n)
    v = np.cross(n, u)
    P = lambda a, b, c: A + u * a + v * b + n * c
    k = 40 if r else 14
    t = np.linspace(0, 2 * math.pi, k + 1)
    # garis badan: dua lingkaran dengan pinggang
    x = -0.03 + 0.235 * np.cos(t)
    lebar = np.where(x < -0.02, 0.185, 0.145) * np.sqrt(np.clip(1 - ((x + 0.03) / 0.236) ** 2, 0, 1)) ** 0.75
    lebar *= 1 - 0.20 * np.exp(-((x - 0.045) / 0.06) ** 2)
    y = np.sign(np.sin(t)) * lebar
    dp, bl = [P(x[i], y[i], 0.045) for i in range(k + 1)], [P(x[i], y[i], -0.045) for i in range(k + 1)]
    m.warna = (206, 150, 84)
    for i in range(k):
        m.segi([P(-0.03, 0, 0.045), dp[i], dp[i + 1]], KAYU)
    m.warna = (110, 62, 36)
    for i in range(k):
        m.segi([P(-0.03, 0, -0.045), bl[i + 1], bl[i]], KAYU), m.segi([bl[i], bl[i + 1], dp[i + 1], dp[i]], KAYU)
    m.warna = (30, 20, 16)
    c = [P(0.065 + 0.046 * math.cos(a), 0.046 * math.sin(a), 0.0465) for a in np.linspace(0, 2 * math.pi, 17)]
    for i in range(16):
        m.segi([P(0.065, 0, 0.0465), c[i], c[i + 1]], CAT)
    balok = lambda a0, a1, b0, b1, c0, c1, bh: [m.segi([P(*q) for q in s], bh) for s in (
        [(a0, b0, c1), (a1, b0, c1), (a1, b1, c1), (a0, b1, c1)], [(a0, b1, c0), (a1, b1, c0), (a1, b0, c0), (a0, b0, c0)], [(a0, b0, c0), (a1, b0, c0), (a1, b0, c1), (a0, b0, c1)],
        [(a0, b1, c1), (a1, b1, c1), (a1, b1, c0), (a0, b1, c0)], [(a1, b0, c1), (a1, b0, c0), (a1, b1, c0), (a1, b1, c1)], [(a0, b0, c0), (a0, b0, c1), (a0, b1, c1), (a0, b1, c0)])]
    m.warna = (46, 30, 22)
    balok(0.12, 0.62, -0.024, 0.024, 0.030, 0.058, KAYU), balok(-0.155, -0.125, -0.07, 0.07, 0.045, 0.055, KAYU)
    m.warna = (120, 74, 44)
    balok(0.61, 0.76, -0.034, 0.034, 0.022, 0.040, KAYU)
    if r:
        m.warna = (210, 206, 190)
        for i in range(6):
            b = -0.018 + i * 0.0072
            m.pipa([P(-0.14, b * 1.5, 0.060), P(0.62, b, 0.062)], 0.0009, KROM, 4)
        m.warna = (214, 216, 218)
        for i in range(3):
            for sg in (-1, 1):
                m.batang(P(0.645 + i * 0.04, sg * 0.030, 0.03), P(0.645 + i * 0.04, sg * 0.056, 0.03), 0.006, KROM)
        m.warna = (60, 40, 30)                                     # tali bahu
        t = np.linspace(0, 1, 16)
        m.pipa(np.stack([P(-0.26, 0, 0.0)[0] + 0.52 * t, 1.02 + 0.55 * np.sin(np.pi * (0.10 + 0.72 * t)) - 0.15 * (1 - t) * 0, 0.16 - 0.02 * t], 1), 0.010, KAIN, 6)
    return m


def catur(r):
    """Meja catur beton dengan dua bangku; pemain duduk di x +-0,78 menghadap ke tengah."""
    m = Benda("pz_catur", r)
    m.warna = (168, 164, 156)
    m.bubut([(0.30, 0), (0.28, 0.04), (0.11, 0.09), (0.09, 0.62), (0.20, 0.68)], BETON, 22)
    m.kotak(-0.42, 0.42, 0.68, 0.76, -0.42, 0.42, BETON, 0.02)
    for sg in (-1, 1):
        m.warna = (160, 156, 148)
        m.bubut([(0.20, 0), (0.17, 0.05), (0.15, 0.38), (0.21, 0.42), (0.21, 0.45), (0.20, 0.46), (0.001, 0.46)], BETON, 20, (sg * 0.86, 0, 0))
    a = 0.064
    for i in range(8 if r else 0):
        for j in range(8):
            m.warna = (52, 44, 40) if (i + j) % 2 else (214, 200, 172)
            x, z = (i - 4) * a, (j - 4) * a
            m.segi([(x, 0.762, z + a), (x + a, 0.762, z + a), (x + a, 0.762, z), (x, 0.762, z)], TUANG)
    bidak = {"p": [(0.014, 0), (0.014, 0.006), (0.006, 0.014), (0.006, 0.026), (0.010, 0.032), (0.007, 0.042), (0.001, 0.044)],
             "r": [(0.017, 0), (0.016, 0.008), (0.010, 0.016), (0.009, 0.040), (0.014, 0.044), (0.014, 0.056), (0.001, 0.056)],
             "k": [(0.018, 0), (0.017, 0.008), (0.009, 0.020), (0.008, 0.052), (0.014, 0.060), (0.012, 0.072), (0.004, 0.076), (0.004, 0.088), (0.001, 0.090)]}
    if r:
        letak = [(0, 0, "r", 0), (0, 4, "k", 0), (0, 7, "r", 0), (1, 1, "p", 0), (1, 2, "p", 0), (2, 3, "p", 0), (3, 4, "p", 0), (1, 6, "p", 0), (2, 5, "r", 0), (7, 0, "r", 1), (7, 4, "k", 1), (6, 1, "p", 1), (5, 2, "p", 1), (4, 4, "p", 1), (6, 5, "p", 1), (6, 7, "p", 1), (4, 2, "r", 1)]
        for i, j, b, w in letak:
            m.warna = (226, 210, 176) if w else (44, 34, 30)
            m.bubut(bidak[b], KAYU, 12, ((i - 3.5) * a, 0.762, (j - 3.5) * a))
        m.warna = (40, 42, 46)                                     # jam catur
        m.kotak(-0.09, 0.09, 0.76, 0.84, 0.30, 0.36, CAT, 0.008)
        m.warna = (236, 234, 226)
        for x in (-0.045, 0.045):
            m.bubut([(0.030, 0), (0.001, 0.0005)], CAT, 16, (x, 0.80, 0.361), "z")
    return m


def lukis(r):
    """Kuda-kuda lukis berkanvas menghadap -z, meja lipat cat di kanan pelukis. Pelukis berdiri di titik asal menghadap +z."""
    m = Benda("pz_lukis", r)
    m.warna = (176, 126, 76)
    for x in (-0.30, 0.30):
        m.batang((x - 0.06, 0, 0.50), (x * 0.35 - 0.06, 1.85, 0.66), 0.014, KAYU)
    m.batang((-0.06, 0, 1.10), (-0.06, 1.72, 0.66), 0.014, KAYU)
    m.kotak(-0.50, 0.38, 0.94, 0.97, 0.53, 0.62, KAYU, 0.004)
    m.di((-0.06, 0.975, 0.585), math.pi, -0.085)
    w, h = 0.40, 0.66
    m.warna = (236, 232, 222)
    m.kotak(-w, w, 0, h, -0.03, 0.0, KAIN, 0.004, "Z")
    # lukisan cakrawala melengkung: kota dan ladang yang naik di kedua sisi
    n, t = (26, 18) if r else (8, 6)
    q = np.random.default_rng(8)
    X, Y = np.linspace(-w + 0.02, w - 0.02, n + 1), np.linspace(0.02, h - 0.02, t + 1)
    for i in range(n):
        for j in range(t):
            x, y = (X[i] + X[i + 1]) / 2, (Y[j] + Y[j + 1]) / 2
            b = y - (0.10 + 1.9 * x * x)
            c = np.array((222, 196, 150)) if b > 0.34 else np.array((150, 186, 204)) if b > 0.16 else np.array((96, 128, 72)) if b > 0.05 else np.array((176, 146, 70)) if b > -0.04 else np.array((70, 96, 62))
            if 0.05 < b < 0.20 and abs(x + 0.10) < 0.13 and (i * 7) % 3:
                c = np.array((120, 110, 112))
            if abs(x - 0.20) < 0.02 and b > 0.1:
                c = np.array((250, 236, 190))
            m.warna = tuple(np.clip(c * q.uniform(0.86, 1.14) + q.uniform(-8, 8, 3), 0, 255))
            m.segi([(X[i], Y[j], 0.002), (X[i + 1], Y[j], 0.002), (X[i + 1], Y[j + 1], 0.002), (X[i], Y[j + 1], 0.002)], KAIN)
    m.di()
    m.warna = (150, 104, 62)
    m.kotak(-0.98, -0.52, 0.70, 0.72, 0.02, 0.38, KAYU, 0.004)
    for x0, x1 in ((-0.95, -0.55), (-0.55, -0.95)):
        for z in (0.06, 0.34):
            m.batang((x0, 0, z), (x1, 0.70, z), 0.010, KAYU)
    for i in range(7 if r else 3):
        m.warna = [(200, 50, 40), (236, 190, 60), (60, 110, 170), (80, 140, 80), (240, 238, 230), (120, 70, 130), (230, 130, 60)][i]
        m.bubut([(0.022, 0), (0.022, 0.05), (0.001, 0.05)], CAT, 12, (-0.93 + (i % 4) * 0.065, 0.72, 0.10 + (i // 4) * 0.08))
    m.warna = (200, 206, 210)
    m.bubut([(0.034, 0), (0.038, 0.10), (0.034, 0.10), (0.001, 0.08)], KACA, 12, (-0.60, 0.72, 0.28))
    for i in range(5 if r else 0):
        m.warna = [(40, 40, 44), (150, 60, 40), (190, 150, 90)][i % 3]
        m.batang((-0.60, 0.74, 0.28), (-0.60 + 0.05 * math.cos(i * 1.3), 0.96, 0.28 + 0.05 * math.sin(i * 1.3)), 0.004, KAYU, 5)
    m.warna = (214, 206, 190)                                      # palet di tangan kiri
    m.bubut([(0.12, 0), (0.12, 0.008), (0.001, 0.008)], KAYU, 20, (0.24, 1.04, 0.31))
    for i in range(6 if r else 0):
        m.warna = [(200, 50, 40), (236, 190, 60), (60, 110, 170), (80, 140, 80), (240, 238, 230), (120, 70, 130)][i]
        m.bubut([(0.018, 0), (0.012, 0.008), (0.001, 0.010)], CAT, 9, (0.24 + 0.08 * math.cos(i), 1.048, 0.31 + 0.08 * math.sin(i)))
    return m


def atap_lapak(m, w, d, h, c1, c2, n=9):
    """Atap kain bergaris dengan lidah bergelombang di depan; empat tiang."""
    m.warna = (210, 206, 196)
    for x in (-w, w):
        for z, y in ((-d, h + 0.28), (d, h)):
            m.batang((x, 0, z), (x, y, z), 0.022, KAYU)
    for i in range(n):
        m.warna = c1 if i % 2 else c2
        a, b = -w - 0.08 + i * (2 * w + 0.16) / n, -w - 0.08 + (i + 1) * (2 * w + 0.16) / n
        p = [(a, h - 0.02, d + 0.25), (b, h - 0.02, d + 0.25), (b, h + 0.30, -d - 0.05), (a, h + 0.30, -d - 0.05)]
        m.segi(p, KAIN), m.segi([(x, y - 0.012, z) for x, y, z in p[::-1]], KAIN)
        k = 6 if m.rinci else 2
        t = np.linspace(0, math.pi, k + 1)
        for j in range(k):
            x0, x1 = a + (b - a) * j / k, a + (b - a) * (j + 1) / k
            y0, y1 = h - 0.14 - 0.06 * math.sin(t[j]), h - 0.14 - 0.06 * math.sin(t[j + 1])
            z = d + 0.252
            m.segi([(x0, y0, z), (x1, y1, z), (x1, h - 0.02, z), (x0, h - 0.02, z)], KAIN), m.segi([(x0, h - 0.02, z - 0.006), (x1, h - 0.02, z - 0.006), (x1, y1, z - 0.006), (x0, y0, z - 0.006)], KAIN)


def buku(r):
    """Lapak buku: dua meja berjajar buku tegak, peti di depan, atap kain. Penjaga berdiri di z -0,75."""
    m = Benda("pz_buku", r)
    q = np.random.default_rng(12)
    atap_lapak(m, 1.55, 0.95, 2.18, (52, 88, 84), (232, 224, 204))
    m.warna = TUA
    m.kotak(-1.45, 1.45, 0.78, 0.82, -0.35, 0.55, KAYU, 0.006)
    m.warna = (62, 84, 80)
    for p in ([(-1.45, 0.05, 0.555), (1.45, 0.05, 0.555), (1.45, 0.78, 0.555), (-1.45, 0.78, 0.555)], [(1.455, 0.05, 0.55), (1.455, 0.05, -0.35), (1.455, 0.78, -0.35), (1.455, 0.78, 0.55)], [(-1.455, 0.05, -0.35), (-1.455, 0.05, 0.55), (-1.455, 0.78, 0.55), (-1.455, 0.78, -0.35)]):
        m.segi(p, KAIN)
    padat(m, "PAGES AND TEA", 0, 0.38, 0.556, 0.17, KREM, tebal=0.0, k=CAT)
    for z, y in ((0.36, 0.82), (0.02, 0.82 + 0.12), (-0.22, 0.82 + 0.24)):
        if y > 0.83:
            m.warna = JATI
            m.kotak(-1.42, 1.42, 0.82, y, z - 0.11, z + 0.13, KAYU, 0.004, "y")
        x = -1.40
        while x < 1.36:
            w = q.uniform(0.018, 0.045) if r else 0.12
            h = q.uniform(0.17, 0.25)
            m.warna = tuple(np.clip(np.array([(150, 50, 42), (40, 70, 110), (200, 160, 70), (60, 100, 72), (220, 214, 196), (90, 56, 90), (36, 40, 48), (190, 104, 60)][int(q.integers(8))]) * q.uniform(0.8, 1.15), 0, 255))
            if q.random() < 0.94:
                m.kotak(x, x + w, y, y + h, z - 0.07, z + 0.09, CAT, 0.0, "y")
                if r:
                    m.warna = (232, 224, 204)
                    m.segi([(x + 0.003, y + h + 0.0005, z + 0.085), (x + w - 0.003, y + h + 0.0005, z + 0.085), (x + w - 0.003, y + h + 0.0005, z - 0.065), (x + 0.003, y + h + 0.0005, z - 0.065)], KAIN)
            x += w + 0.002
    for i, x in enumerate((-1.0, -0.35, 0.95)):
        m.di((x, 0, 1.05 + 0.1 * (i % 2)), 0.1 * (i - 1))
        m.warna = (186, 146, 96)
        for y in (0.02, 0.15, 0.28):
            for z in (-0.19, 0.19):
                m.kotak(-0.27, 0.27, y, y + 0.09, z - 0.008, z + 0.008, KAYU, 0.0)
            for a in (-0.27, 0.27):
                m.kotak(a - 0.008, a + 0.008, y, y + 0.09, -0.19, 0.19, KAYU, 0.0)
        for j in range(11 if r else 3):
            m.warna = [(150, 50, 42), (40, 70, 110), (200, 160, 70), (60, 100, 72), (220, 214, 196)][int(q.integers(5))]
            w = 0.5 / (11 if r else 3)
            m.kotak(-0.25 + j * w, -0.25 + (j + 0.88) * w, 0.03, 0.30 + q.uniform(0, 0.06), -0.16, 0.16, CAT, 0.0, "y")
        m.di()
    m.warna = HANGAT
    for x in (-0.8, 0.0, 0.8):
        m.bubut([(0.001, 0), (0.028, 0.02), (0.030, 0.05), (0.014, 0.09), (0.001, 0.09)], NYALA, 10, (x, 2.02, 0.30))
    return m


def bunga(r):
    """Gerobak bunga beroda dua: tiga undak ember bunga, payung kain. Penjual berdiri di x 1,15."""
    m = Benda("pz_bunga", r)
    q = np.random.default_rng(21)
    m.warna = (66, 104, 88)
    for i, (y, z, d) in enumerate(((0.52, 0.42, 0.30), (0.74, 0.12, 0.30), (0.96, -0.18, 0.30))):
        m.kotak(-0.85, 0.85, y - 0.04, y, z - d / 2, z + d / 2, KAYU, 0.006), m.kotak(-0.85, 0.85, y, y + 0.08, z + d / 2 - 0.015, z + d / 2, KAYU, 0.003)
    for x in (-0.80, 0.80):
        m.batang((x, 0.14, 0.50), (x, 0.96, -0.30), 0.022, KAYU), m.batang((x, 0, -0.28), (x, 1.9, -0.28), 0.020, KAYU)
    for sg in (-1, 1):                                             # roda jeruji
        m.warna = (60, 50, 42)
        t = np.linspace(0, 2 * math.pi, 26 if r else 11)
        m.pipa(np.stack([0 * t + sg * 0.93, 0.34 + 0.33 * np.sin(t), 0.05 + 0.33 * np.cos(t)], 1), 0.016, KAYU, 6, False)
        for i in range(8 if r else 4):
            a = i * math.pi / (4 if r else 2)
            m.batang((sg * 0.93, 0.34, 0.05), (sg * 0.93, 0.34 + 0.32 * math.sin(a), 0.05 + 0.32 * math.cos(a)), 0.009, KAYU, 5)
    for i in range(7):
        m.warna = (224, 120, 110) if i % 2 else (240, 232, 214)
        a, b = -0.95 + i * 1.9 / 7, -0.95 + (i + 1) * 1.9 / 7
        p = [(a, 1.82, 0.62), (b, 1.82, 0.62), (b, 2.05, -0.42), (a, 2.05, -0.42)]
        m.segi(p, KAIN), m.segi([(x, y - 0.01, z) for x, y, z in p[::-1]], KAIN)
        m.segi([(a, 1.70, 0.622), (b, 1.70, 0.622), (b, 1.82, 0.622), (a, 1.82, 0.622)], KAIN), m.segi([(a, 1.70, 0.618), (b, 1.70, 0.618), (b, 1.82, 0.618), (a, 1.82, 0.618)][::-1], KAIN)
    for x in (-0.85, 0.85):
        m.warna = (150, 104, 62)
        m.batang((x, 0.5, 0.56), (x, 1.82, 0.60), 0.016, KAYU)
    warna = [(214, 50, 60), (250, 200, 60), (240, 130, 160), (246, 240, 236), (150, 90, 190), (240, 120, 50), (90, 120, 220)]
    for b, (y, z) in enumerate(((0.52, 0.42), (0.74, 0.12), (0.96, -0.18))):
        for i in range(6):
            x = -0.70 + i * 0.28
            m.warna = (150, 156, 158)
            m.bubut([(0.001, 0), (0.085, 0), (0.115, 0.20), (0.108, 0.20), (0.08, 0.14), (0.001, 0.14)], BAJA, 14, (x, y, z))
            daun(m, x, y + 0.16, z, 0.05, 0.05, 16 if r else 4, 0.20, 40 + b * 7 + i)
            c = warna[(i * 3 + b * 2) % 7]
            for j in range(15 if r else 4):
                a, e = q.uniform(0, 6.28), q.uniform(0.0, 0.10)
                h = 0.27 + 0.10 * (1 - e / 0.1) + q.uniform(-0.02, 0.04)
                m.warna = tuple(np.clip(np.array(c) * q.uniform(0.82, 1.12), 0, 255))
                w = q.uniform(0.022, 0.034) * (1 if r else 2)
                m.bubut([(0.006, -0.02), (w, 0.0), (w * 0.95, 0.014), (w * 0.45, 0.018), (0.001, 0.010)], KAIN, 9, (x + e * math.cos(a), y + h, z + e * math.sin(a) + 0.02))
    m.warna = (36, 40, 42)
    m.di((-1.15, 0, 0.55), 0.35, -0.16)
    m.kotak(-0.24, 0.24, 0.02, 0.78, -0.012, 0.012, KAYU, 0.006)
    padat(m, "FRESH", 0, 0.55, 0.0125, 0.085, PUTIH, tebal=0.0, k=CAT), padat(m, "TODAY", 0, 0.42, 0.0125, 0.085, (240, 130, 160), tebal=0.0, k=CAT), padat(m, "roses 4", 0, 0.24, 0.0125, 0.055, PUTIH, tebal=0.0, k=CAT)
    m.di()
    return m


def es(r):
    """Gerobak es krim: kotak putih membulat, roda, payung, es krim besar di atasnya. Penjual di z -0,75."""
    m = Benda("pz_es", r)
    m.warna = (238, 240, 236)
    m.kotak(-0.70, 0.70, 0.34, 1.0, -0.38, 0.38, CAT, 0.07)
    m.warna = (120, 200, 190)
    m.kotak(-0.705, 0.705, 0.52, 0.60, -0.386, 0.386, CAT, 0.0, "yY")
    m.warna = (200, 204, 206)
    m.kotak(-0.66, 0.66, 1.0, 1.03, -0.34, 0.34, BAJA, 0.01)
    for x in (-0.33, 0.33):
        m.warna = (60, 62, 66)
        m.bubut([(0.15, 1.03), (0.15, 1.05), (0.03, 1.07), (0.02, 1.11), (0.001, 1.11)], BAJA, 20, (x, 0, 0))
    padat(m, "DRIFT CREAM", 0, 0.72, 0.381, 0.13, (30, 110, 110), tebal=0.004, k=CAT)
    for sg in (-1, 1):
        roda(m, 0.38, sg * 0.42, 0.24, 0.05), roda(m, -0.38, sg * 0.42, 0.24, 0.05)
    m.warna = (200, 204, 206)
    m.batang((0, 1.03, -0.30), (0, 2.42, -0.30), 0.016, KROM)
    n = 10
    for i in range(n):
        m.warna = (244, 240, 230) if i % 2 else (120, 200, 190)
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        p = lambda a, R, y: (R * math.cos(a), y, -0.30 - R * math.sin(a))
        m.segi([p(a, 1.05, 2.08), p(b, 1.05, 2.08), p(b, 0.02, 2.44), p(a, 0.02, 2.44)], KAIN), m.segi([p(a, 0.02, 2.43), p(b, 0.02, 2.43), p(b, 1.05, 2.07), p(a, 1.05, 2.07)], KAIN)
        m.segi([p(a, 1.05, 1.98), p(b, 1.05, 1.98), p(b, 1.05, 2.08), p(a, 1.05, 2.08)], KAIN), m.segi([p(b, 1.045, 1.98), p(a, 1.045, 1.98), p(a, 1.045, 2.08), p(b, 1.045, 2.08)], KAIN)
    m.warna = (214, 160, 96)                                       # contoh es krim
    m.bubut([(0.001, 1.03), (0.02, 1.05), (0.075, 1.24), (0.065, 1.24), (0.001, 1.20)], KAIN, 16, (0.56, 0, 0.18))
    for y, w, c in ((1.27, 0.080, (244, 226, 190)), (1.36, 0.068, (240, 150, 170)), (1.44, 0.052, (110, 66, 44))):
        m.warna = c
        m.bubut([(0.001, y - w), (w * 0.8, y - w * 0.6), (w, y), (w * 0.8, y + w * 0.6), (0.001, y + w)], KAIN, 16, (0.56, 0, 0.18))
    return m


def meja(r):
    """Meja bundar dengan dua kursi; yang duduk di z +-0,66 menghadap ke tengah."""
    m = Benda("pz_meja", r)
    q = np.random.default_rng(3)
    m.warna = (40, 44, 48)
    m.bubut([(0.24, 0), (0.22, 0.02), (0.03, 0.045), (0.025, 0.70), (0.10, 0.725)], BAJA, 20)
    m.warna = (186, 134, 84)
    m.bubut([(0.10, 0.725), (0.355, 0.725), (0.365, 0.737), (0.355, 0.75), (0.001, 0.75)], KAYU, 30)
    for i, sg in enumerate((-1, 1)):
        m.di((0, 0, sg * 0.66), 0 if sg < 0 else math.pi)
        m.warna = [(196, 74, 52), (52, 96, 110)][i]
        m.kotak(-0.21, 0.21, 0.43, 0.455, -0.20, 0.21, CAT, 0.012)
        t = np.linspace(-1, 1, 9 if r else 4)
        for y0, y1 in ((0.66, 0.74), (0.78, 0.86)):                # sandaran melengkung di belakang
            p = np.array([[(0.20 * a, y, -0.27 + 0.05 * a * a) for a in t] for y in (y0, y1)])
            m.grid(p, CAT), m.grid(p, CAT, balik=True)
        m.warna = (40, 44, 48)
        for x in (-0.19, 0.19):
            m.pipa([(x, 0, -0.26), (x, 0.44, -0.20), (x, 0.88, -0.24)], 0.011, BAJA), m.batang((x, 0, 0.22), (x, 0.44, 0.17), 0.011, BAJA)
        m.di()
        piring(m, 0.02, 0.75, sg * 0.20, i + 1, q), gelas(m, sg * 0.17, 0.75, sg * 0.10, [(240, 238, 230), (210, 110, 60)][i])
    return m


def lampion(r):
    """Gapura lampion: dua tiang berjarak 8 m dengan tiga untai lampu kertas di antaranya."""
    m = Benda("pz_lampion", r)
    for x in (-4, 4):
        m.warna = (36, 38, 42)
        m.bubut([(0.16, 0), (0.15, 0.06), (0.05, 0.12), (0.045, 3.9), (0.07, 3.94), (0.001, 4.0)], BAJA, 14, (x, 0, 0))
    q = np.random.default_rng(9)
    for k, (y, tr) in enumerate(((3.85, 0.55), (3.55, 0.45))):
        t = np.linspace(-1, 1, 25 if r else 9)
        m.warna = (26, 26, 28)
        m.pipa(np.stack([4 * t, y - tr * (1 - t * t), 0 * t + (k - 0.5) * 0.06], 1), 0.007, KARET, 5, False)
        for i in range(7):
            a = -0.84 + i * 0.28 + 0.07 * k
            x, yy = 4 * a, y - tr * (1 - a * a)
            c = [(255, 96, 60), (255, 190, 90), (255, 120, 160), (120, 220, 255)][int(q.integers(4))]
            w = 0.155 - 0.025 * k
            m.warna = (40, 30, 26)
            m.bubut([(w * 0.34, 0), (w * 0.34, 0.03)], CAT, 12, (x, yy - 0.085, 0)), m.bubut([(w * 0.34, 0), (w * 0.34, 0.03)], CAT, 12, (x, yy - 0.085 - 1.62 * w, 0))
            n = 13 if r else 4                                     # rusuk bambu: pita terang dan gelap bergantian, badan sedikit menggembung di antaranya
            e = np.linspace(0.30, math.pi - 0.30, n)
            P = [(w * math.sin(b) ** 0.8, yy - 0.085 - 0.81 * w * (1 - math.cos(b) / math.cos(0.30)) * 1.0) for b in e][::-1]
            for j in range(n - 1):
                m.warna = tuple(int(v * (1.0 if j % 2 or not r else 0.72)) for v in c)
                m.bubut([P[j], P[j + 1]], NYALA, 16, (x, 0, 0))
            if r:
                m.warna = (150, 30, 24)
                m.batang((x, yy - 0.085 - 1.62 * w, 0), (x, yy - 0.085 - 1.62 * w - 0.14, 0), 0.006, KAIN, 5)
    return m


def lantai(r):
    """Lantai tari 5 x 4 m bermotif papan dan tape besar di tepinya."""
    m = Benda("pz_lantai", r)
    for i in range(10):
        for j in range(8):
            m.warna = (38, 40, 46) if (i + j) % 2 else (206, 200, 188)
            x, z = -2.5 + i * 0.5, -2 + j * 0.5
            m.segi([(x, 0.03, z + 0.5), (x + 0.5, 0.03, z + 0.5), (x + 0.5, 0.03, z), (x, 0.03, z)], TUANG)
    m.warna = (150, 152, 154)
    m.kotak(-2.56, 2.56, 0, 0.032, -2.06, -2.0, BAJA, 0.006), m.kotak(-2.56, 2.56, 0, 0.032, 2.0, 2.06, BAJA, 0.006), m.kotak(-2.56, -2.5, 0, 0.032, -2.0, 2.0, BAJA, 0.006), m.kotak(2.5, 2.56, 0, 0.032, -2.0, 2.0, BAJA, 0.006)
    m.di((0, 0, -2.45), 0.0)
    m.warna = (34, 36, 42)
    m.kotak(-0.46, 0.46, 0.0, 0.46, -0.14, 0.14, CAT, 0.04)
    for x in (-0.27, 0.27):
        m.warna = (70, 72, 78)
        m.bubut([(0.165, 0.0), (0.15, 0.015), (0.06, -0.03), (0.001, 0.0)], KARET, 22, (x, 0.22, 0.141), "z")
        m.warna = [(255, 90, 150), (90, 210, 255)][x > 0]
        m.bubut([(0.178, 0.0), (0.178, 0.006), (0.166, 0.006)], NYALA, 22, (x, 0.22, 0.141), "z")
    m.warna = (190, 192, 196)
    m.batang((-0.34, 0.46, 0), (-0.34, 0.60, 0), 0.014, KROM), m.batang((0.34, 0.46, 0), (0.34, 0.60, 0), 0.014, KROM), m.batang((-0.34, 0.60, 0), (0.34, 0.60, 0), 0.016, KROM)
    m.di()
    return m


DAFTAR = [truk("a", "TILT TACOS", "corn from across the river", (216, 92, 48), (244, 206, 90), (252, 244, 224), (200, 70, 40)), truk("b", "NOODLE RING", "slow broth, fast hands", (38, 92, 98), (232, 120, 84), (246, 238, 214), (60, 120, 110)),
          truk("c", "DOUGH AND DRIP", "bakery and coffee", (232, 218, 190), (112, 74, 52), (96, 54, 38), (180, 130, 80)), panggung, gitar, catur, lukis, buku, bunga, es, meja, lampion, lantai]

if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("-")]
    pilih = a[1].split(",") if len(a) > 1 else None
    benda.simpan(a[0], "Plaza", [f for f in DAFTAR if not pilih or getattr(f, "__name__", "") in pilih], nr=48)
