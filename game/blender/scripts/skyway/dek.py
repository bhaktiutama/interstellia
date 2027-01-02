"""Dek bawah Skyway: aula 72 x 11 m setinggi 15,7 m di dalam dinding lubang Skyway, disusun dari ruas 9 m berperabot dan cahayanya dipanggang ke titik jaring.

python -E dek.py panggang [ruas,ruas]     /tmp/gd/dek.<ruas>.npz (boleh dibagi ke beberapa proses)
python -E dek.py kemas <folder>           Dek.bin dan Dek.json
python -E dek.py foto <keluar.png> <ruas,...> [x y z tujuan_x tujuan_y tujuan_z]

Kerangka ruas: x -4,5..4,5 sepanjang dinding, z 0 di kaki kaca sampai 11 di dinding belakang, y 0 lantai. Kacanya miring ke arah lubang (z -5,7 di plafon).
Galeri setinggi 7,6 m di z 6..11. Lorong z 0,5..2,7 selalu kosong untuk pejalan. Perabotnya dipakai bersama gedung kota (kota/gedung_dalam.py).
"""
import contextlib
import gzip
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kota"))
import bpy  # noqa: harus sebelum mathutils
import numpy as np

import gedung_dalam as G
from gedung_dalam import (BETON, BETON_G, BILAH, HITAM, KAIN, KAIN2, KARPET, KARPET_T, KISI, KULIT, LAYAR, LOGAM, LOGAM_G, LUMUT, MARMER, OAK, PLAFON_K, PLESTER, PUTIH, TERASO, UBIN, WALNUT, bagian, benda, g)

LX, DZ, H, MZ, MF, MIR = 4.5, 11.0, 15.66, 7.6, 6.0, 5.7
PANJAT, AIR, SELADA = g(51), g(52), g(53)
NAMA = [bagian(47, 0, i / 4, 1, (i + 1) / 4) for i in range(4)]
GERBANG = [bagian(49, 0, i / 4, 1, (i + 1) / 4) for i in range(4)]
PAPAN = [bagian(50, 0, i / 4, 1, (i + 1) / 4) for i in range(4)]
G.TEMA["dek"] = dict(lobi=(TERASO, 1.5, (255, 255, 255), 0.5), kantor=(OAK, 1.5, (255, 250, 242), 0.25), inti=(BILAH, 1.5, (255, 255, 255)), inti2=(PLESTER, 1.5, (255, 255, 255)), logam=(LOGAM, (246, 248, 250)), logam_g=(LOGAM_G, (190, 194, 204)),
                     kayu=(OAK, (255, 250, 240)), meja=(PLESTER, (252, 250, 246)), kain=[(206, 200, 188), (196, 104, 62), (64, 110, 118), (226, 176, 92)], kursi=(216, 218, 220), plafon=(PLAFON_K, 1.5, (255, 255, 255)), plafon_k=(PLAFON_K, 1.5, (255, 252, 246)),
                     lampu=(255, 238, 214), garis=(255, 206, 140), kuat=1.0, layar=[1, 5, 3, 7, 4], lukis=[24, 25, 26, 27], permadani=41, dinding=(PLESTER, 1.5, (244, 243, 240)), pot=(236, 234, 228))
RUAS = ["tangga1", "tangga2", "tangga3", "tangga4", "taman", "kolam", "kafe", "panjat", "gim", "rumah_a", "rumah_b", "teras", "hidro", "lab", "teropong", "arsip", "loket", "tunggu", "gerbang1", "gerbang2", "kargo", "ujung"]
LAIN = ["jembatan", "kabin", "poros", "sumur", "kios", "tabung", "bengkel"]
LANTAI = {"taman": (OAK, 1.5, (236, 226, 210), 0.2), "kolam": (UBIN, 1.5, (226, 240, 242), 0.45), "kafe": (OAK, 1.5, (255, 248, 236), 0.3), "panjat": (KARPET_T, 1.0, (255, 255, 255), 0.0), "gim": (HITAM, 1.5, (255, 255, 255), 0.12), "rumah_a": (TERASO, 1.5, (250, 244, 234), 0.35),
          "rumah_b": (TERASO, 1.5, (250, 244, 234), 0.35), "teras": (OAK, 1.5, (246, 234, 216), 0.25), "hidro": (UBIN, 1.5, (236, 242, 236), 0.4), "lab": (UBIN, 1.5, (246, 248, 250), 0.5), "teropong": (KARPET, 1.0, (210, 220, 240), 0.0), "arsip": (UBIN, 1.5, (236, 240, 246), 0.5),
          "kargo": (BETON, 1.5, (255, 255, 255), 0.2)}


class Dek(G.Petak):
    def __init__(s, nama):
        super().__init__("dek", H, 5200 + (RUAS + LAIN + ["kosong"]).index(nama) * 7)
        s.ruas, s.tingkat = nama, 0

    @contextlib.contextmanager
    def galeri(s):
        """Semua yang dibuat di sini berdiri di lantai galeri."""
        n0, l0, o0 = len(s.P), len(s.lampu), len(s.orang)
        yield
        for i in range(n0, len(s.P)):
            s.P[i] = [np.array(p) + [0, MZ, 0] for p in s.P[i]]
        s.lampu[l0:] = [(x, y + MZ, *q) for x, y, *q in s.lampu[l0:]]
        for o in s.orang[o0:]:
            o.append(1)

    def balok(s, a, b, w, t, c, tx=PUTIH, atas=(0, 1, 0), nyala=0.0):
        """Batang persegi dari a ke b; w = lebar mendatar, t = tebal ke arah atas."""
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        k = np.cross(d, atas)
        k = k / np.linalg.norm(k) * w / 2
        u = np.cross(k, d)
        u = u / np.linalg.norm(u) * t / 2
        q = [k + u, -k + u, -k - u, k - u]
        for i in range(4):
            p0, p1 = q[i], q[(i + 1) % 4]
            p = [a + p0, a + p1, b + p1, b + p0]
            n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0]))
            if n @ (p0 + p1) > 0:                                # segi menghadap ke luar: urutan (kanan, atas) dilihat dari luar, dengan z ke dalam
                p = [p[1], p[0], p[3], p[2]]
            s.segi(p, tx, c, nyala, bagi=1.2)
        for e, sg in ((a, 1), (b, -1)):
            p = [e + v for v in q]
            n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[3], p[0]))
            if n @ d * -sg > 0:
                p = p[::-1]
            s.segi(p, tx, c, nyala)

    def miring(s, y):
        return -MIR * y / H

    def kulit_dek(s, mezz=True, pintu=None, rel=None, liang=False):
        """Lantai, dinding belakang, plafon, rangka, kaca miring, dan galeri. Bentuknya sama di semua ruas supaya cahaya tepinya bisa disamakan."""
        tx, uk, c, kl = LANTAI.get(s.ruas, s.t["lobi"])
        s.ke_kilap = kl
        for x in (-4.5, -1.5, 1.5):
            s.ubin([(x, 0, 0.3), (x + 3, 0, 0.3), (x + 3, 0, DZ), (x, 0, DZ)], tx, uk, c, 0.75)
        s.ke_kilap = 0.0
        lg, lc = PLESTER, (214, 218, 224)
        s.kotak(-LX, LX, 0.0, 0.16, -0.10, 0.30, lc, lg, sisi="fpt", bagi=1.5)
        s.garis(-LX, LX, 0.17, 0.26, (255, 214, 160), 0.012, 1.6)
        dn = s.t["dinding"]
        s.ubin([(-LX, 0, DZ), (LX, 0, DZ), (LX, MZ - 0.35, DZ), (-LX, MZ - 0.35, DZ)], *dn[:3], 0.75)
        s.ubin([(-LX, MZ, DZ), (LX, MZ, DZ), (LX, H, DZ), (-LX, H, DZ)], BILAH, 1.5, (255, 250, 244), 0.75)
        for x0, x1, z0 in ((-LX, LX, -MIR),) if not liang else ((-LX, -2.1, -MIR), (-2.1, 2.1, -2.2), (2.1, LX, -MIR)):      # liang: tabung lift menembus plafon dan kaca dek paling atas
            s.ubin([(x0, H, DZ), (x1, H, DZ), (x1, H, z0), (x0, H, z0)], PLAFON_K, 1.5, (255, 255, 255), 1.5)
        for x in (-2.25, 2.25):                                    # lampu plafon panjang, letaknya sama dengan pantulan lantai di shader
            for z in (2.75, 8.25):
                s.kotak(x - 1.1, x + 1.1, H - 0.22, H - 0.02, z - 0.12, z + 0.12, (40, 42, 46), sisi="fpkb"), s.segi([(x - 1.07, H - 0.215, z + 0.10), (x + 1.07, H - 0.215, z + 0.10), (x + 1.07, H - 0.215, z - 0.10), (x - 1.07, H - 0.215, z - 0.10)], PUTIH, s.t["lampu"], 4.0)
                s.sinar(x, H - 0.6, z, 620, s.t["lampu"], 0.6)
        # rangka tiap 9 m: kaki di kaca, balok plafon, tiang galeri
        w = (232, 234, 236)
        for x in (-LX + 0.13,):
            s.balok((x, -0.1, 0.12), (x, H, -MIR + 0.12), 0.26, 0.46, w, PLESTER, (0, 0, 1)), s.balok((x, H - 0.24, -MIR), (x, H - 0.24, DZ), 0.26, 0.48, w, PLESTER)
            s.balok((x, 0.9, 0.12 + s.miring(0.9) + 0.24), (x, H - 1.2, 0.12 + s.miring(H - 1.2) + 0.24), 0.03, 0.02, (255, 206, 140), PUTIH, (0, 0, 1), 2.6)
            for y in (2.2, 5.2, 8.4, 11.6):
                s.sinar(x + 0.3, y, s.miring(y) + 0.9, 20, (255, 206, 140), 0.2)
        for y0, y1 in ((0, MZ - 0.35), (MZ, H)) if mezz else ((0, H),):   # pilaster dinding belakang di tiap sambungan ruas
            s.kotak(-LX, -LX + 0.26, y0, y1, DZ - 0.14, DZ, w, PLESTER, sisi="fkb", bagi=1.5)
        # kaca miring: lima baris, enam lajur
        ys = np.linspace(0.16, H - 0.05, 6)
        xs = np.linspace(-LX, LX, 7)
        for i in range(6):
            for j in range(5):
                if pintu and i in (2, 3) and j == 0:
                    continue
                y0, y1 = ys[j], ys[j + 1]
                if liang and j > 1 and i in (1, 2, 3, 4):
                    if i in (2, 3):
                        continue
                    a, b = (xs[1], -2.0) if i == 1 else (2.0, xs[5])
                    s.ke_kaca = True
                    s.dua([(a, y0, s.miring(y0)), (b, y0, s.miring(y0)), (b, y1, s.miring(y1)), (a, y1, s.miring(y1))], PUTIH, (206, 222, 230))
                    s.ke_kaca = False
                    continue
                s.ke_kaca = True
                s.dua([(xs[i], y0, s.miring(y0)), (xs[i + 1], y0, s.miring(y0)), (xs[i + 1], y1, s.miring(y1)), (xs[i], y1, s.miring(y1))], PUTIH, (206, 222, 230))
                s.ke_kaca = False
        for i in range(1, 6):
            a = ys[1] if pintu and i == 3 else ys[0]
            b = ys[2] if liang and i in (2, 3, 4) else H
            s.balok((xs[i], a, s.miring(a)), (xs[i], b, s.miring(b)), 0.055, 0.10, lc, lg, (0, 0, 1))
        for j in range(1, 6):
            for a, b in ((-LX, LX),) if not liang or j < 3 else ((-LX, -2.0), (2.0, LX)):
                s.balok((a, ys[j], s.miring(ys[j])), (b, ys[j], s.miring(ys[j])), 0.10, 0.055, lc, lg)
        if liang:
            for a in (-2.0, 2.0):
                s.balok((a, ys[2], s.miring(ys[2])), (a, H, -MIR), 0.10, 0.14, lc, lg, (0, 0, 1))
        s.kotak(-LX, LX, 0.98, 1.03, -0.02, 0.06, *s.t["kayu"][::-1], sisi="fpkbtu", bagi=1.5) if not pintu else [s.kotak(a, b, 0.98, 1.03, -0.02, 0.06, *s.t["kayu"][::-1], sisi="fpkbtu", bagi=1.5) for a, b in ((-LX, -1.55), (1.55, LX))]
        if pintu:
            m = (214, 120, 62)
            for a in (-1, 1):
                s.kotak(a * 1.53 - 0.09, a * 1.53 + 0.09, 0, 2.95, -1.15, 0.12, m, PLESTER, sisi="fpkb", bagi=0.45)
            s.kotak(-1.62, 1.62, 2.55, 2.95, -1.15, 0.12, m, PLESTER, sisi="fpkbtu", bagi=0.45)
            s.segi([(1.3, 2.58, 0.125), (-1.3, 2.58, 0.125), (-1.3, 2.92, 0.125), (1.3, 2.92, 0.125)], pintu[0], nyala=1.0), s.segi([(-1.3, 2.58, -1.155), (1.3, 2.58, -1.155), (1.3, 2.92, -1.155), (-1.3, 2.92, -1.155)], pintu[1], nyala=1.0)
            s.segi([(-1.4, 2.548, -0.1), (1.4, 2.548, -0.1), (1.4, 2.548, -0.9), (-1.4, 2.548, -0.9)], PUTIH, s.t["lampu"], 2.6), s.sinar(0, 2.3, -0.5, 60, s.t["lampu"], 0.3)
            s.kotak(-1.45, 1.45, -0.02, 0.012, -1.2, 0.32, (90, 94, 100), KISI, sisi="ft", ukur=0.9)
        if not mezz:
            return
        y0 = MZ - 0.35
        s.ubin([(-LX, y0, DZ), (LX, y0, DZ), (LX, y0, MF), (-LX, y0, MF)], PLAFON_K, 1.5, (255, 255, 255), 0.75)
        s.ke_kilap = 0.25
        s.ubin([(-LX, MZ, MF), (LX, MZ, MF), (LX, MZ, DZ), (-LX, MZ, DZ)], OAK, 1.5, (255, 246, 232), 0.75)
        s.ke_kilap = 0.0
        s.kotak(-LX, LX, y0, MZ, MF - 0.06, MF, (240, 240, 238), PLESTER, sisi="fu", bagi=1.0), s.garis(-LX, LX, y0 + 0.03, MF - 0.09, None, 0.025, 2.6)
        for x in (-2.25, 2.25):
            for z in (7.4, 9.8):
                s.segi([(x - 0.9, y0 - 0.006, z + 0.10), (x + 0.9, y0 - 0.006, z + 0.10), (x + 0.9, y0 - 0.006, z - 0.10), (x - 0.9, y0 - 0.006, z - 0.10)], PUTIH, s.t["lampu"], 3.0), s.sinar(x, y0 - 0.3, z, 125, s.t["lampu"], 0.35)
        s.kotak(-LX, -LX + 0.26, 0, y0, MF - 0.02, MF + 0.26, w, PLESTER, sisi="fpkb", bagi=1.5)
        for a, b in rel or ((-LX, LX),):                             # pagar galeri
            s.ke_kaca = True
            s.dua([(a, MZ + 0.05, MF + 0.05), (b, MZ + 0.05, MF + 0.05), (b, MZ + 1.0, MF + 0.05), (a, MZ + 1.0, MF + 0.05)], PUTIH, (206, 222, 230))
            s.ke_kaca = False
            s.kotak(a, b, MZ + 1.0, MZ + 1.06, MF + 0.015, MF + 0.085, *s.t["kayu"][::-1], sisi="fpkbtu", bagi=1.5), s.kotak(a, b, MZ, MZ + 0.06, MF + 0.02, MF + 0.08, lc, lg, sisi="fpkbt")
            for x in np.arange(a + 0.05, b, 1.5):
                s.kotak(x - 0.02, x + 0.02, MZ, MZ + 1.0, MF + 0.03, MF + 0.07, lc, lg, sisi="fpkb")

    # ---------- benda dek ----------
    @benda
    def bangku(s, x, z, putar=0.0, w=1.8, sandar=True):
        """Bangku kayu melengkung; putar 0 = menghadap +z."""
        n0 = len(s.P)
        c = s.t["kayu"]
        for i in range(5):
            s.kotak(-w / 2, w / 2, 0.42, 0.455, -0.20 + i * 0.09, -0.125 + i * 0.09, c[1], c[0], sisi="fpkbtu")
        if sandar:
            for i in range(3):
                s.kotak(-w / 2, w / 2, 0.58 + i * 0.11, 0.66 + i * 0.11, -0.27 - i * 0.02, -0.24 - i * 0.02, c[1], c[0], sisi="fpkbtu")
        for a in (-w / 2 + 0.25, w / 2 - 0.25):
            s.kotak(a - 0.03, a + 0.03, 0, 0.42, -0.22, 0.20, (226, 228, 232), PLESTER, sisi="fpkb")
            if sandar:
                s.kotak(a - 0.025, a + 0.025, 0.42, 0.92, -0.30, -0.27, (226, 228, 232), PLESTER, sisi="fpkbt")
        s.putar(n0, x, z, putar)
        for a in (-w * 0.25, w * 0.25):
            s.orang.append(["duduk", round(x + a * math.cos(putar), 2), round(z - a * math.sin(putar), 2), round(math.degrees(putar))])

    @benda
    def bak(s, x0, x1, z0, z1, h=0.5, c=None, n=26, tinggi=0.5, jenis=0):
        """Bak tanam berdinding putih berisi pakis dan daun lebar."""
        c = c or (238, 236, 230)
        q = s.r
        s.kotak(x0, x1, 0, h, z0, z1, c, PLESTER, sisi="fpkb", bagi=0.6)
        for a in ((x0, x1, z0, z0 + 0.07), (x0, x1, z1 - 0.07, z1), (x0, x0 + 0.07, z0, z1), (x1 - 0.07, x1, z0, z1)):
            s.kotak(a[0], a[1], h, h + 0.03, a[2], a[3], *s.t["kayu"][::-1], sisi="fpkbt")
        s.segi([(x0, h - 0.04, z0), (x1, h - 0.04, z0), (x1, h - 0.04, z1), (x0, h - 0.04, z1)], LUMUT, (190, 170, 130))
        for i in range(int(n * (x1 - x0) * (z1 - z0))):
            x, z, t = q.uniform(x0 + 0.12, x1 - 0.12), q.uniform(z0 + 0.10, z1 - 0.10), tinggi * q.uniform(0.6, 1.1)
            w = np.array([(150, 190, 104), (120, 170, 96), (176, 196, 120), (190, 120, 130)][int(q.integers(4 if jenis else 3))])
            for k in range(6):
                a = k * 1.05 + q.uniform(-0.4, 0.4)
                s.daun(x, h - 0.04, z, a, q.uniform(0.5, 1.25), t, t * 0.16, w * q.uniform(0.6, 1.1))

    @benda
    def papan(s, x, y, z, w, tx, hadap=-1, nyala=1.0, h=None, c=(30, 34, 40)):
        """Papan nama 4 : 1 menggantung atau menempel; hadap -1 = muka ke kaca."""
        h = h or w / 4
        s.kotak(x - w / 2 - 0.04, x + w / 2 + 0.04, y - 0.04, y + h + 0.04, z - 0.03, z + 0.03, c, sisi="fpkbtu")
        if hadap < 0:
            s.segi([(x - w / 2, y, z - 0.033), (x + w / 2, y, z - 0.033), (x + w / 2, y + h, z - 0.033), (x - w / 2, y + h, z - 0.033)], tx, nyala=nyala)
        else:
            s.segi([(x + w / 2, y, z + 0.033), (x - w / 2, y, z + 0.033), (x - w / 2, y + h, z + 0.033), (x + w / 2, y + h, z + 0.033)], tx, nyala=nyala)

    @benda
    def meja_makan(s, x, z, w=2.2, d=0.9, n=3, putar=0.0):
        """Meja panjang dengan kursi di kedua sisi."""
        n0, o0 = len(s.P), len(s.orang)
        tx, c = s.t["kayu"]
        s.ke_kilap = 0.2
        s.kotak(-w / 2, w / 2, 0.71, 0.75, -d / 2, d / 2, c, tx, sisi="fpkbtu", bagi=0.8)
        s.ke_kilap = 0.0
        for a in (-1, 1):
            s.kotak(a * (w / 2 - 0.3) - 0.04, a * (w / 2 - 0.3) + 0.04, 0, 0.71, -0.30, 0.30, (60, 64, 70), LOGAM_G, sisi="fpkb")
        for i in range(n):
            e = -w / 2 + (i + 0.5) * w / n
            for sg in (-1, 1):
                s.kursi_kafe(e, sg * (d / 2 + 0.24), 0 if sg < 0 else math.pi)
                s.bubut(e, sg * 0.20, [(0.001, 0.752), (0.10, 0.757), (0.115, 0.772), (0.11, 0.773)], (244, 242, 236), 14), s.bubut(e + 0.17, sg * 0.12, [(0.030, 0.751), (0.036, 0.84), (0.032, 0.84), (0.001, 0.82)], [(206, 110, 70), (236, 232, 222)][i % 2], 10)
        for i in range(n * 2):
            s.bubut(s.r.uniform(-w / 2 + 0.2, w / 2 - 0.2), s.r.uniform(-0.06, 0.06), [(0.001, 0.752), (0.05, 0.77), (0.045, 0.80), (0.001, 0.82)], [(206, 70, 50), (230, 180, 70), (110, 150, 70)][i % 3], 9)
        s.pindah(n0, o0, x, z, putar)

    def pindah(s, n0, o0, x, z, a):
        """Putar dan geser semua segi dan orang sejak n0, o0."""
        s.putar(n0, x, z, a)
        for o in s.orang[o0:]:
            u, v = o[1], o[2]
            o[1], o[2], o[3] = round(u * math.cos(a) + v * math.sin(a) + x, 2), round(-u * math.sin(a) + v * math.cos(a) + z, 2), round(o[3] + math.degrees(a))

    @benda
    def peti(s, x, z, w, h, d, c, y=0.0, putar=0.0, tx=LOGAM_G):
        """Peti muatan berusuk dengan kunci dan label."""
        n0 = len(s.P)
        s.kotak(-w / 2, w / 2, y, y + h, -d / 2, d / 2, c, tx, sisi="fpkbt", bagi=0.9)
        k = np.array(c) * 0.6
        for a in (-1, 1):
            for b in (-1, 1):
                s.kotak(a * w / 2 - 0.035 * (a + 1) + 0.0 - (0.0 if a > 0 else 0.01), a * w / 2 + 0.035 * (1 - a) + (0.01 if a > 0 else 0.0), y, y + h + 0.01, b * d / 2 - (0.07 if b > 0 else 0.01), b * d / 2 + (0.01 if b > 0 else 0.07), k, sisi="fpkbt")
        for a in (-0.25, 0.25):
            s.kotak(a * w - 0.03, a * w + 0.03, y + h * 0.1, y + h * 0.9, -d / 2 - 0.02, -d / 2, k, sisi="fkbt")
        s.segi([(-w * 0.18, y + h * 0.42, -d / 2 - 0.004), (w * 0.18, y + h * 0.42, -d / 2 - 0.004), (w * 0.18, y + h * 0.66, -d / 2 - 0.004), (-w * 0.18, y + h * 0.66, -d / 2 - 0.004)], GERBANG[3])
        s.putar(n0, x, z, putar)

    @benda
    def konsol(s, x, z, putar=0.0, w=1.6, layar=1):
        """Meja konsol miring berlayar lebar; yang memakai berdiri di -z menghadap +z."""
        n0 = len(s.P)
        c = (232, 234, 236)
        s.kotak(-w / 2, w / 2, 0, 0.86, 0.12, 0.62, c, PLESTER, sisi="fpkb", bagi=0.8), s.kotak(-w / 2, w / 2, 0.0, 0.08, 0.08, 0.14, (40, 42, 46), sisi="fkb")
        p = [(-w / 2, 0.86, 0.02), (w / 2, 0.86, 0.02), (w / 2, 1.04, 0.62), (-w / 2, 1.04, 0.62)]
        s.segi(p, LOGAM_G, (210, 214, 222)), s.segi([(x_, y - 0.05, z_) for x_, y, z_ in (p[0], p[1])] + [p[1], p[0]], LOGAM_G, (180, 184, 192))
        s.segi([(-w / 2 + 0.08, 0.905, 0.10), (w / 2 - 0.08, 0.905, 0.10), (w / 2 - 0.08, 1.005, 0.44), (-w / 2 + 0.08, 1.005, 0.44)], g(32), (180, 190, 205), 0.25)
        s.kotak(-w / 2 + 0.05, w / 2 - 0.05, 1.10, 1.10 + (w - 0.1) * 0.5, 0.60, 0.64, (26, 27, 30), sisi="fpkbtu"), s.segi([(-w / 2 + 0.07, 1.12, 0.597), (w / 2 - 0.07, 1.12, 0.597), (w / 2 - 0.07, 1.08 + (w - 0.1) * 0.5, 0.597), (-w / 2 + 0.07, 1.08 + (w - 0.1) * 0.5, 0.597)], LAYAR[layar] if layar >= 0 else g(54), nyala=1.5)
        s.kotak(-0.05, 0.05, 1.0, 1.12, 0.60, 0.64, (60, 62, 66), sisi="fpkb")
        s.putar(n0, x, z, putar)
        s.sinar(x + 0.0, 1.3, z + 0.35 * math.cos(putar), 6, (150, 200, 255), 0.2)


# ---------- rekreasi ----------
def tangga(s):
    """Ruas tengah: pintu lift di kaca, tangga dua arah ke galeri, papan petunjuk, ruang duduk di galeri."""
    c, tx = s.t["kayu"][1], s.t["kayu"][0]
    n, naik = 22, 3.8 / 22
    with s.satu():
        for r_, (x0, z0, z1, y0, arah) in enumerate(((-3.2, 3.1, 4.5, 0.0, 1), (2.74, 4.5, 5.9, 3.8, -1))):
            for i in range(n):
                a, b = x0 + arah * i * 0.27, x0 + arah * (i + 1) * 0.27
                xa, xb, y = min(a, b), max(a, b), y0 + (i + 1) * naik
                s.kotak(xa, xb, y - naik + 0.01, y - 0.01, z0 + 0.03, z1 - 0.03, (240, 238, 232), PLESTER, sisi="kb"), s.segi([(xa, y, z0 + 0.03), (xb, y, z0 + 0.03), (xb, y, z1 - 0.03), (xa, y, z1 - 0.03)], tx, c)
                e = xa if arah > 0 else xb
                s.kotak(min(e, e + arah * 0.02), max(e, e + arah * 0.02), y - 0.02, y + 0.003, z0, z1, (50, 52, 56), sisi="fkbt")
            p, q = (x0, y0), (x0 + arah * n * 0.27, y0 + 3.8)
            b = [(p[0], p[1] - 0.10, z1), (q[0], q[1] - 0.19, z1), (q[0], q[1] - 0.19, z0), (p[0], p[1] - 0.10, z0)]
            s.segi(b if arah > 0 else [b[1], b[0], b[3], b[2]], PLESTER, (250, 248, 244), bagi=0.7)
            for z, sg in ((z0, 1), (z1, -1)):                      # pipi tangga
                s.balok((p[0], p[1] + 0.05, z), (q[0], q[1] - 0.04, z), 0.05, 0.30, (250, 248, 244), PLESTER)
                zz = z + sg * 0.05
                s.ke_kaca = True
                s.dua([(p[0], p[1] + 0.2, zz), (q[0], q[1] + 0.1, zz), (q[0], q[1] + 1.0, zz), (p[0], p[1] + 1.0, zz)], PUTIH, (206, 222, 230))
                s.ke_kaca = False
                s.balok((p[0], p[1] + 1.0, zz), (q[0], q[1] + 1.0, zz), 0.06, 0.05, c, tx)
        s.kotak(2.74, 4.2, 3.62, 3.8, 3.1, 5.9, (250, 248, 244), PLESTER, sisi="fpkbu"), s.segi([(2.74, 3.8, 3.1), (4.2, 3.8, 3.1), (4.2, 3.8, 5.9), (2.74, 3.8, 5.9)], tx, c)
        s.kotak(-4.4, -3.2, MZ - 0.18, MZ, 4.5, 6.02, (250, 248, 244), PLESTER, sisi="fpkbu"), s.segi([(-4.4, MZ, 4.5), (-3.2, MZ, 4.5), (-3.2, MZ, 6.02), (-4.4, MZ, 6.02)], tx, c)
        s.ke_kaca = True
        for p in ([(2.74, 3.85, 3.15), (4.15, 3.85, 3.15), (4.15, 4.8, 3.15), (2.74, 4.8, 3.15)], [(4.15, 3.85, 3.15), (4.15, 3.85, 5.85), (4.15, 4.8, 5.85), (4.15, 4.8, 3.15)], [(2.74, 3.85, 5.85), (4.15, 3.85, 5.85), (4.15, 4.8, 5.85), (2.74, 4.8, 5.85)],
                  [(-4.35, MZ + 0.05, 4.55), (-3.2, MZ + 0.05, 4.55), (-3.2, MZ + 1.0, 4.55), (-4.35, MZ + 1.0, 4.55)], [(-4.35, MZ + 0.05, 4.55), (-4.35, MZ + 0.05, 6.05), (-4.35, MZ + 1.0, 6.05), (-4.35, MZ + 1.0, 4.55)]):
            s.dua(p, PUTIH, (206, 222, 230))
        s.ke_kaca = False
        for a, b in (((2.74, 4.8, 3.15), (4.15, 4.8, 3.15)), ((4.15, 4.8, 3.15), (4.15, 4.8, 5.85)), ((2.74, 4.8, 5.85), (4.15, 4.8, 5.85)), ((-4.35, MZ + 1.0, 4.55), (-3.2, MZ + 1.0, 4.55)), ((-4.35, MZ + 1.0, 4.55), (-4.35, MZ + 1.0, 6.05))):
            s.balok(a, b, 0.06, 0.05, c, tx)
        for x, z in ((4.0, 3.3), (4.0, 5.7), (-4.2, 4.7)):
            h = 3.62 if x > 0 else MZ - 0.18                       # titik dekat ujung supaya gelap di sambungan tidak merambat ke seluruh tiang
            s.bubut(x, z, [(0.07, v) for v in (0, 0.12, h * 0.35, h * 0.7, h - 0.12, h)], (232, 234, 236), 14, tx=PLESTER)
    s.bak(-2.6, 2.2, 6.3, 7.1, 0.45, n=22, tinggi=0.7)
    s.papan(2.9, 1.2, 10.9, 1.5, g(28), h=1.5)
    s.konsol(-3.0, 10.2, 0.0, 1.5, 5)
    s.sofa(0.3, 9.0, 2.4, math.pi, s.t["kain"][1]), s.meja_kopi(0.3, 7.9)
    s.orang += [["berdiri", 2.5, 9.9, 10], ["berdiri", 3.5, 8.2, 200]]
    with s.galeri():
        s.sofa(1.0, 9.9, 2.6, math.pi, s.t["kain"][2]), s.sofa(3.4, 8.3, 1.8, -math.pi / 2, s.t["kain"][3], 2), s.meja_kopi(1.2, 8.3), s.permadani(-0.6, 2.9, 7.3, 9.4)
        s.lampu_berdiri(-0.9, 10.2), s.pot(3.9, 10.4, 0.3, 0.5, tinggi=1.7), s.bingkai(-3.6, -2.2, 1.1, 2.5, 10.97, g(24))


def taman(s):
    """Taman dalam: pohon setinggi 6 m, bak pakis, bangku, jalan setapak kayu."""
    s.bak(-4.1, -1.0, 3.2, 5.4, 0.55, n=11, tinggi=0.8, jenis=1), s.bak(1.2, 4.2, 3.2, 5.4, 0.55, n=11, tinggi=0.8)
    for x, z, t in ((-2.9, 4.3, 7.0), (2.8, 4.2, 6.2)):
        s.pohon(x, z, 0.5, t, 3.4, 420)
    s.bangku(-2.6, 7.0, math.pi), s.bangku(2.7, 7.0, math.pi), s.bak(-4.2, 4.2, 9.7, 10.9, 0.55, n=9, tinggi=1.1)
    s.pohon(0.0, 10.3, 0.5, 4.6, 2.0, 260), s.bangku(0.1, 9.2, math.pi, 1.5, False)
    for x in (-3.0, 0.0, 3.0):
        s.gantung(x, 5.6, 8.0, (226, 120, 70), 40, 0.26)
    s.orang += [["berdiri", -0.4, 8.0, 80], ["berdiri", 0.5, 8.0, 262], ["taichi", 0.2, 5.9, 180]]
    with s.galeri():
        s.bak(-3.3, 3.3, MF + 0.25, MF + 0.65, 0.42, n=14, tinggi=0.6)
        s.bangku(-2.4, 9.8, math.pi), s.bangku(2.0, 9.8, math.pi), s.pot(0.0, 10.2, 0.34, 0.6, tinggi=1.9), s.pot(-4.0, 10.3, 0.28, 0.5, tinggi=1.4)
        s.rak_kecil(3.9, 10.4)
    q = s.r                                                        # sulur menggantung dari galeri
    with s.satu():
        for i in range(64):
            x, l = q.uniform(-4.2, 4.2), q.uniform(0.6, 2.2)
            for k in range(int(l / 0.11)):
                s.daun(x + math.sin(k * 0.7 + i) * 0.05, MZ + 0.36 - k * 0.11, MF - 0.10 + math.cos(k + i) * 0.03, k * 2.4 + i, -0.5, 0.13, 0.07, np.array([140, 186, 100]) * q.uniform(0.6, 1.1))


@benda
def rak_kecil(s, x, z):
    n0 = len(s.P)
    c, tx = s.t["kayu"][1], s.t["kayu"][0]
    s.kotak(-0.45, 0.45, 0, 1.9, -0.16, 0.16, c, tx, sisi="pkbt"), s.segi([(-0.42, 0.08, -0.10), (0.42, 0.08, -0.10), (0.42, 1.84, -0.10), (-0.42, 1.84, -0.10)], g(30))
    for y in (0.0, 0.62, 1.24, 1.86):
        s.kotak(-0.45, 0.45, y, y + 0.04, -0.16, 0.0, c, tx, sisi="ftu")
    for a in (-0.45, 0.42):
        s.kotak(a, a + 0.03, 0, 1.9, -0.16, -0.08, c, tx, sisi="fkb")
    s.putar(n0, x, z, 0.0)


Dek.rak_kecil = rak_kecil


def kolam(s):
    """Kolam renang 9 m per ruas, bersambung ke ruas kolam di sebelahnya; kursi santai di galeri dan tepi."""
    y = 0.46
    with s.satu():
        s.kotak(-LX, LX, 0, y + 0.06, 3.1, 3.5, (232, 240, 240), UBIN, sisi="fpt", ukur=1.5), s.kotak(-LX, LX, 0, y + 0.06, 9.1, 9.5, (232, 240, 240), UBIN, sisi="fpt", ukur=1.5)
        s.ke_kilap = 1.0
        for i in range(6):
            for j in range(4):
                a, b = -LX + i * 1.5, 3.5 + j * 1.4
                s.segi([(a, y, b), (a + 1.5, y, b), (a + 1.5, y, b + 1.4), (a, y, b + 1.4)], AIR, (255, 255, 255), 0.55, uv=np.array([(0, 1), (1, 1), (1, 0.06), (0, 0.06)]))
        s.ke_kilap = 0.0
        for z in (4.9, 6.3, 7.7):                                  # tali lintasan berpelampung
            for i in range(36):
                s.bubut(-LX + 0.125 + i * 0.25, z, [(0.001, y - 0.02), (0.045, y), (0.045, y + 0.03), (0.001, y + 0.05)], (226, 90, 50) if i // 3 % 2 else (244, 244, 240), 7)
        for x in (-3.6, 3.6):
            for z in (3.3, 9.3):
                sg = 1 if z < 5 else -1
                for a in (-0.22, 0.22):
                    s.balok((x + a, y - 0.1, z + sg * 0.28), (x + a, 1.25, z + sg * 0.20), 0.035, 0.035, (230, 232, 236), LOGAM), s.balok((x + a, 1.25, z + sg * 0.20), (x + a, 0.5, z - sg * 0.18), 0.035, 0.035, (230, 232, 236), LOGAM)
        for x in (-2.0, 2.0):
            s.sinar(x, 0.9, 6.0, 40, (120, 220, 235), 0.6)
    for x in (-3.2, -1.2, 1.2, 3.2):                               # kursi santai menghadap kolam
        s.santai(x, 10.3)
    s.orang += [["duduk", -1.6, 3.22, 180], ["duduk", -0.9, 3.22, 172], ["duduk", 2.2, 3.22, 184], ["berdiri", 4.0, 2.75, 20]]
    with s.galeri():
        s.bangku(-2.7, 9.9, math.pi), s.pot(0.0, 10.2, 0.32, 0.55, tinggi=1.7), s.santai(1.7, 9.6), s.santai(3.3, 9.6), s.papan(-2.7, 1.3, 10.95, 1.5, g(25), h=1.5, nyala=0.0)


@benda
def santai(s, x, z):
    """Kursi santai berbantal; kakinya ke -z."""
    c, tx = s.t["kayu"][1], s.t["kayu"][0]
    for a in (-0.30, 0.30):
        s.kotak(x + a - 0.02, x + a + 0.02, 0.26, 0.32, z - 1.35, z + 0.30, c, tx, sisi="fpkbtu")
        for b in (-1.25, 0.15):
            s.kotak(x + a - 0.02, x + a + 0.02, 0, 0.26, z + b - 0.02, z + b + 0.02, c, tx, sisi="fpkb")
    s.bantal(x - 0.30, x + 0.30, 0.32, 0.41, z - 1.35, z - 0.25, 0.035, (240, 238, 230), KAIN2), s.bantal(x - 0.30, x + 0.30, 0.52, 0.61, z - 0.36, z + 0.38, 0.035, (240, 238, 230), KAIN2, miring=-36), s.bantal(x - 0.2, x + 0.2, 0.66, 0.74, z + 0.05, z + 0.28, 0.03, s.t["kain"][1], KAIN2, miring=-36)


Dek.santai = santai


def kafe(s):
    """Low Tide Cafe di bawah galeri, meja di depan kaca, sofa di galeri."""
    with s.satu():
        n0, o0, l0 = len(s.P), len(s.orang), len(s.lampu)
        h, s.H = s.H, 4.1
        k, s.kel = s.kel, None
        G.bagian = lambda sel, *a: PAPAN[0] if sel == 47 else bagian(sel, *a)
        G.l_kafe(s)
        G.bagian = bagian
        s.H, s.kel = h, k
        for i in range(n0, len(s.P)):
            s.P[i] = [np.array(p) * [1.25, 1, 1] + [0.6, 0, 5.2] for p in s.P[i]]
        for o in s.orang[o0:]:
            o[1], o[2] = round(o[1] * 1.25 + 0.6, 2), round(o[2] + 5.2, 2)
        s.lampu[l0:] = [(x * 1.25 + 0.6, y, z + 5.2, *q) for x, y, z, *q in s.lampu[l0:]]
    s.papan(-0.2, 3.3, 8.6, 3.4, PAPAN[0], nyala=1.2)
    for x, z in ((-3.1, 4.0), (0.0, 3.7), (3.1, 4.1)):
        with s.satu():
            s.bubut(x, z, [(0.24, 0.0), (0.23, 0.02), (0.03, 0.04), (0.03, 0.70)], (70, 74, 80), 14, tx=LOGAM_G), s.bubut(x, z, [(0.40, 0.70), (0.415, 0.715), (0.40, 0.735), (0.001, 0.736)], s.t["kayu"][1], 24, tx=s.t["kayu"][0])
            for a in (0.5, 0.5 + math.pi):
                s.kursi_kafe(x + 0.66 * math.sin(a), z + 0.66 * math.cos(a), a + math.pi)
                s.bubut(x + 0.2 * math.sin(a), z + 0.2 * math.cos(a), [(0.03, 0.737), (0.038, 0.82), (0.034, 0.82), (0.001, 0.80)], (242, 240, 234), 12)
            s.bubut(x, z, [(0.035, 0.737), (0.05, 0.79), (0.03, 0.85)], (226, 120, 70), 12), s.daun(x, 0.84, z, 0.3, 1.2, 0.22, 0.05, (150, 190, 100)), s.daun(x, 0.84, z, 2.4, 1.0, 0.20, 0.05, (170, 200, 110)), s.daun(x, 0.84, z, 4.4, 1.1, 0.2, 0.05, (140, 180, 96))
    s.pot(-4.0, 6.5, 0.32, 0.55, tinggi=1.8), s.pot(4.05, 5.9, 0.28, 0.5, tinggi=1.5)
    with s.galeri():
        s.sofa(-2.6, 9.8, 2.6, math.pi, s.t["kain"][1]), s.meja_kopi(-2.6, 8.5), s.sofa(2.4, 9.8, 2.6, math.pi, s.t["kain"][3]), s.meja_kopi(2.4, 8.5), s.lampu_berdiri(0.0, 10.1), s.bingkai(-3.3, -1.9, 1.2, 2.6, 10.97, g(26)), s.bingkai(1.7, 3.1, 1.2, 2.6, 10.97, g(27))


def panjat(s):
    """Dinding panjat setinggi 14 m tanpa galeri, matras, tali pengaman."""
    q = s.r
    bid = [(-LX + 0.3, -1.6, 10.7, 9.9), (-1.6, 1.4, 9.9, 10.5), (1.4, LX - 0.05, 10.5, 9.7)]
    with s.satu():
        for x0, x1, z0, z1 in bid:                                 # bidang patah: ke dalam dan ke luar
            for j in range(5):
                y0, y1 = j * 2.9, (j + 1) * 2.9
                dz0, dz1 = (0.0, -0.5, -0.2, -0.9, -0.6, -0.2)[j], (0.0, -0.5, -0.2, -0.9, -0.6, -0.2)[j + 1]
                p = [(x0, y0, z0 + dz0), (x1, y0, z1 + dz0), (x1, y1, z1 + dz1), (x0, y1, z0 + dz1)]
                s.ubin(p, PANJAT, 1.5, [(255, 255, 255), (230, 240, 246), (255, 236, 220)][(j + int(x0)) % 3], 0.75)
                n = np.cross(np.subtract(p[3], p[0]), np.subtract(p[1], p[0]))
                n = n / np.linalg.norm(n)
                if n[2] > 0:
                    n = -n
                for i in range(17):                               # pegangan
                    u, v = q.uniform(0.05, 0.95), q.uniform(0.04, 0.96)
                    o = (np.array(p[0]) * (1 - u) + np.array(p[1]) * u) * (1 - v) + (np.array(p[3]) * (1 - u) + np.array(p[2]) * u) * v
                    c = [(226, 80, 50), (60, 130, 200), (240, 190, 60), (110, 180, 90), (200, 90, 160)][(i + j) % 5]
                    w, t = q.uniform(0.05, 0.12), q.uniform(0.04, 0.09)
                    a = q.uniform(0, 3.1)
                    k1 = np.cross(n, [0, 1, 0])
                    k1 /= np.linalg.norm(k1)
                    k2 = np.cross(n, k1)
                    e1, e2 = k1 * math.cos(a) + k2 * math.sin(a), -k1 * math.sin(a) + k2 * math.cos(a)
                    l0 = [o + e1 * w * math.cos(b) + e2 * w * 0.6 * math.sin(b) for b in np.arange(6) * math.pi / 3]
                    l1 = [o + n * t + e1 * w * 0.5 * math.cos(b) + e2 * w * 0.3 * math.sin(b) for b in np.arange(6) * math.pi / 3]
                    for b in range(6):
                        s.dua([l0[b], l0[(b + 1) % 6], l1[(b + 1) % 6], l1[b]], PUTIH, c)
                    s.dua([l1[0], l1[1], l1[2], l1[3]], PUTIH, np.array(c) * 1.1), s.dua([l1[3], l1[4], l1[5], l1[0]], PUTIH, np.array(c) * 1.1)
        for x in (-2.6, 0.2, 2.9):
            s.balok((x, 14.4, 9.2), (x, 1.1, 8.9), 0.014, 0.014, (240, 220, 90), PUTIH, (0, 0, 1)), s.balok((x, 14.4, 9.15), (x + 0.02, 0.4, 7.9), 0.014, 0.014, (240, 220, 90), PUTIH, (0, 0, 1))
            s.kotak(x - 0.06, x + 0.06, 14.3, 14.6, 9.05, 9.3, (200, 204, 210), LOGAM, sisi="fpkbtu")
    for x in (-3.0, 0.0, 3.0):
        with s.satu():
            s.ke_lunak = True
            s.bantal(x - 1.48, x + 1.48, 0.0, 0.22, 7.2, 9.6, 0.07, (60, 110, 120) if x else (206, 110, 66), KULIT)
            s.ke_lunak = False
    s.bangku(-2.6, 4.2, 0.0), s.bangku(2.4, 4.2, 0.0), s.rak_helm(4.0, 5.9), s.papan(0.0, 3.2, 5.0, 3.0, NAMA[0], c=(214, 120, 62)) if False else None
    s.orang += [["panjat", -2.6, 9.25, 0, 0, 3.4], ["panjat", 0.25, 9.3, 0, 0, 6.3], ["panjat", 2.9, 9.0, 0, 0, 1.6], ["berdiri", -2.5, 7.5, 0], ["tepuk", 0.3, 7.3, 0], ["berdiri", 2.8, 7.4, 0]]


@benda
def rak_helm(s, x, z):
    c, tx = s.t["kayu"][1], s.t["kayu"][0]
    for a in (-0.02, 0.62, 1.22, 1.78):
        s.kotak(x - 0.25, x + 0.25, a + 0.02, a + 0.06, z - 0.8, z + 0.8, c, tx, sisi="fpkbtu")
    for b in (-0.8, 0.77):
        s.kotak(x - 0.25, x + 0.25, 0, 1.84, z + b, z + b + 0.03, c, tx, sisi="fpkbt")
    for j in range(3):
        for i in range(4):
            s.bubut(x, z - 0.55 + i * 0.37, [(0.13, 0.06 + j * 0.62), (0.135, 0.14 + j * 0.62), (0.09, 0.21 + j * 0.62), (0.001, 0.235 + j * 0.62)], [(240, 240, 236), (226, 90, 50), (60, 130, 190), (240, 190, 60)][(i + j) % 4], 12)


Dek.rak_helm = rak_helm


def gim(s):
    """Lari menghadap bintang, rak beban, bangku angkat; galeri untuk tai chi."""
    for x in (-3.3, -1.3, 0.7, 2.7):
        s.lari(x, 4.1)
    with s.satu():
        for j, y in enumerate((0.35, 0.80, 1.25)):                 # rak barbel tangan
            s.kotak(-4.1, -0.4, y, y + 0.05, 10.3 - j * 0.0, 10.7, (70, 74, 80), LOGAM_G, sisi="fpkbtu")
            for i in range(11):
                x, r = -3.9 + i * 0.33, 0.055 + 0.006 * (i % 6)
                for a in (-0.09, 0.09):
                    s.kotak(x + a - 0.04, x + a + 0.04, y + 0.05, y + 0.05 + 2 * r, 10.5 - r, 10.5 + r, (40, 42, 46) if i % 3 else (206, 110, 66), sisi="fpkbt")
                s.kotak(x - 0.06, x + 0.06, y + 0.04 + r, y + 0.065 + r, 10.49, 10.515, (206, 208, 212), LOGAM, sisi="fpt")
        for a in (-4.12, -0.38):
            s.kotak(a - 0.03, a + 0.03, 0, 1.5, 10.25, 10.75, (70, 74, 80), LOGAM_G, sisi="fpkbt")
    for x in (1.4, 3.2):
        with s.satu():
            s.bantal(x - 0.15, x + 0.15, 0.42, 0.50, 8.2, 9.6, 0.03, (46, 48, 54), KULIT), s.kotak(x - 0.05, x + 0.05, 0, 0.42, 8.4, 8.5, (70, 74, 80), LOGAM_G, sisi="fpkb"), s.kotak(x - 0.05, x + 0.05, 0, 0.42, 9.3, 9.4, (70, 74, 80), LOGAM_G, sisi="fpkb")
            for a in (-0.5, 0.5):
                s.kotak(x + a - 0.03, x + a + 0.03, 0, 1.15, 9.5, 9.56, (70, 74, 80), LOGAM_G, sisi="fpkbt")
            s.balok((x - 0.78, 1.10, 9.46), (x + 0.78, 1.10, 9.46), 0.03, 0.03, (210, 212, 216), LOGAM)
            for a in (-0.68, 0.68):
                s.balok((x + a - 0.06, 1.10, 9.46), (x + a + 0.06, 1.10, 9.46), 0.40, 0.40, (40, 42, 46))
    s.ubin([(-0.0, 0.35, 10.985), (4.3, 0.35, 10.985), (4.3, 2.4, 10.985), (0.0, 2.4, 10.985)], LOGAM, 1.5, (255, 255, 255), 0.5), s.pot(4.1, 6.5, 0.28, 0.5, tinggi=1.4)
    s.orang += [["lari", -3.3, 4.35, 180, 0, 0.16], ["lari", 0.7, 4.35, 180, 0, 0.16], ["lari", 2.7, 4.35, 180, 0, 0.16], ["berdiri", -2.0, 9.4, 30], ["berdiri", 2.3, 8.4, 100]]
    with s.galeri():
        for i, x in enumerate((-3.2, -1.1, 1.1, 3.2)):
            s.segi([(x - 0.35, 0.012, 7.3), (x + 0.35, 0.012, 7.3), (x + 0.35, 0.012, 9.1), (x - 0.35, 0.012, 9.1)], KAIN2, s.t["kain"][(i + 1) % 4])
            s.orang.append(["taichi", x, 8.2, 180])
        s.pot(-4.0, 10.3, 0.3, 0.5, tinggi=1.6), s.pot(4.0, 10.3, 0.3, 0.5, tinggi=1.6), s.bangku(0.0, 10.3, math.pi, 2.2, False)


@benda
def lari(s, x, z):
    """Mesin lari; pelari menghadap ke kaca (-z)."""
    s.kotak(x - 0.40, x + 0.40, 0, 0.14, z - 0.85, z + 0.95, (52, 55, 60), LOGAM_G, sisi="fpkbt"), s.segi([(x - 0.26, 0.145, z - 0.75), (x + 0.26, 0.145, z - 0.75), (x + 0.26, 0.145, z + 0.92), (x - 0.26, 0.145, z + 0.92)], HITAM, (200, 200, 204))
    for a in (-0.36, 0.36):
        s.balok((x + a, 0.1, z - 0.55), (x + a, 1.28, z - 0.80), 0.05, 0.07, (226, 228, 232), PLESTER, (0, 0, 1)), s.balok((x + a, 0.98, z - 0.74), (x + a, 0.98, z - 0.10), 0.04, 0.04, (226, 228, 232), PLESTER)
    s.kotak(x - 0.38, x + 0.38, 1.20, 1.56, z - 0.88, z - 0.84, (26, 28, 32), sisi="fpkbtu"), s.segi([(x + 0.34, 1.23, z - 0.836), (x - 0.34, 1.23, z - 0.836), (x - 0.34, 1.53, z - 0.836), (x + 0.34, 1.53, z - 0.836)], LAYAR[1], nyala=1.4)


Dek.lari = lari


# ---------- hunian ----------
def muka_rumah(s, z, no, warna, pintu, jendela, y1=3.3, tingkat2=True):
    """Muka rumah di bidang z: dinding, pintu terbuka, jendela besar; di atasnya lantai dua berjendela menyala."""
    dw = (PLESTER, 1.5, warna)
    a, b = pintu
    c, d, e, f = jendela
    X0, X1 = -LX + 0.28, LX
    with s.satu():
        for x0, x1, yy0, yy1 in ((X0, min(a, c), 0, y1), (max(a + b, d), X1, 0, y1), (min(a + b, d), max(a, c), 0, y1), (a, a + b, 2.25, y1), (c, d, 0, e), (c, d, f, y1)):
            if x1 - x0 > 0.03:
                s.kotak(x0, x1, yy0, yy1, z, z + 0.14, warna, PLESTER, sisi="fpkbtu", ukur=1.5)
        k, tx = s.t["kayu"][1], s.t["kayu"][0]
        for x0, x1, yy0, yy1 in ((a - 0.08, a, 0, 2.25), (a + b, a + b + 0.08, 0, 2.25), (a - 0.08, a + b + 0.08, 2.25, 2.33), (c - 0.07, c, e, f), (d, d + 0.07, e, f), (c - 0.07, d + 0.07, e - 0.07, e), (c - 0.07, d + 0.07, f, f + 0.07), ((c + d) / 2 - 0.025, (c + d) / 2 + 0.025, e, f)):
            s.kotak(x0, x1, yy0, yy1, z - 0.05, z + 0.17, k, tx, sisi="fpkbtu")
        s.ke_kaca = True
        s.dua([(c, e, z + 0.07), (d, e, z + 0.07), (d, f, z + 0.07), (c, f, z + 0.07)], PUTIH, (214, 226, 230))
        s.ke_kaca = False
        n0 = len(s.P)                                             # daun pintu terbuka ke dalam
        s.kotak(0, b - 0.04, 0.02, 2.22, -0.025, 0.025, np.array(s.t["kain"][(no + 1) % 4]) * 1.0, PLESTER, sisi="fpkbt"), s.kotak(b - 0.16, b - 0.10, 0.98, 1.06, -0.06, 0.06, (210, 212, 216), LOGAM, sisi="fpkbtu")
        s.putar(n0, a, z + 0.16, -1.45)
        s.kotak(a + b + 0.2, a + b + 0.5, 1.55, 1.75, z - 0.03, z, (40, 46, 54), sisi="fkbtu"), s.kotak(a + b + 0.15, a + b + 0.55, 0.95, 1.25, z - 0.12, z, (214, 120, 62), LOGAM, sisi="fkbtu")
        s.kotak(a + 0.2, a + b - 0.2, 2.42, 2.52, z - 0.14, z, (60, 62, 66), sisi="fkbt"), s.segi([(a + 0.22, 2.418, z - 0.01), (a + b - 0.22, 2.418, z - 0.01), (a + b - 0.22, 2.418, z - 0.13), (a + 0.22, 2.418, z - 0.13)], PUTIH, (255, 220, 170), 3.0), s.sinar(a + b / 2, 2.25, z - 0.3, 22, (255, 214, 160), 0.1)
    return dw


def lantai_atas(s, z, y0, y1, warna, no):
    """Lantai dua yang tidak dimasuki: dinding, balkon kecil, jendela bertirai menyala."""
    q = s.r
    with s.satu():
        s.kotak(-LX + 0.28, LX, y0, y1, z, z + 0.14, warna, PLESTER, sisi="fu", ukur=1.5)
        for i, x in enumerate((-3.0, 0.0, 3.0)):
            w, a, b = (0.75, y0 + 0.75, y1 - 0.5) if i != 1 else (1.0, y0 + 0.18, y1 - 0.5)
            k, tx = s.t["kayu"][1], s.t["kayu"][0]
            s.segi([(x - w, a, z - 0.004), (x + w, a, z - 0.004), (x + w, b, z - 0.004), (x - w, b, z - 0.004)], KAIN2, [(255, 206, 150), (255, 226, 190), (200, 214, 230)][(i + no) % 3], [0.9, 0.55, 0.3][(i + no) % 3])
            for c in (-w, w - 0.34):
                s.segi([(x + c, a, z - 0.012), (x + c + 0.34, a, z - 0.012), (x + c + 0.34, b, z - 0.012), (x + c, b, z - 0.012)], KAIN, s.t["kain"][(i + no) % 4])
            for p in ((x - w - 0.07, x - w, a, b), (x + w, x + w + 0.07, a, b), (x - w - 0.07, x + w + 0.07, a - 0.07, a), (x - w - 0.07, x + w + 0.07, b, b + 0.07), (x - 0.02, x + 0.02, a, b)):
                s.kotak(*p, z - 0.05, z, k, tx, sisi="fkbtu")
            s.ke_kaca = True
            s.dua([(x - w, a, z - 0.03), (x + w, a, z - 0.03), (x + w, b, z - 0.03), (x - w, b, z - 0.03)], PUTIH, (214, 226, 230))
            s.ke_kaca = False
        s.kotak(-1.5, 1.5, y0 + 0.02, y0 + 0.12, z - 0.85, z, (240, 238, 232), PLESTER, sisi="fkbtu")
        for x in np.arange(-1.46, 1.5, 0.146):
            s.kotak(x - 0.008, x + 0.008, y0 + 0.12, y0 + 1.02, z - 0.84, z - 0.824, (70, 74, 80), LOGAM_G, sisi="fpkb")
        s.kotak(-1.5, 1.5, y0 + 1.02, y0 + 1.06, z - 0.86, z - 0.80, k, tx, sisi="fpkbtu")
        for x in (-1.5, 1.47):
            s.kotak(x, x + 0.03, y0 + 1.02, y0 + 1.06, z - 0.86, z, k, tx, sisi="fkbtu")
        for i in range(3):
            x = -1.1 + i * 1.1
            s.kotak(x - 0.3, x + 0.3, y0 + 0.62, y0 + 0.82, z - 1.06, z - 0.86, (196, 104, 62), PLESTER, sisi="fpkbu")
            for j in range(26):
                s.daun(x + q.uniform(-0.28, 0.28), y0 + 0.80, z - 0.96 + q.uniform(-0.08, 0.08), q.uniform(0, 6.28), q.uniform(-0.4, 1.2), 0.24, 0.05, np.array([(140, 186, 100), (226, 110, 120), (240, 200, 90)][0 if j % 3 else 1 + i % 2]) * q.uniform(0.7, 1.1))


def dapur(s, x0, x1, z, warna):
    """Dapur sebaris di dinding belakang z."""
    k, tx = s.t["kayu"][1], s.t["kayu"][0]
    with s.satu():
        s.kotak(x0, x1, 0.08, 0.88, z - 0.60, z, warna, PLESTER, sisi="fkb"), s.kotak(x0, x1, 0.0, 0.08, z - 0.55, z, (40, 42, 46), sisi="fkb")
        s.ke_kilap = 0.3
        s.kotak(x0 - 0.02, x1 + 0.02, 0.88, 0.92, z - 0.63, z, (250, 246, 238), MARMER, sisi="fkbt", bagi=0.6)
        s.ke_kilap = 0.0
        s.kotak(x0, x1, 1.48, 2.18, z - 0.34, z, warna, PLESTER, sisi="fkbtu"), s.segi([(x0, 0.92, z - 0.004), (x1, 0.92, z - 0.004), (x1, 1.48, z - 0.004), (x0, 1.48, z - 0.004)], UBIN, (230, 240, 236))
        s.segi([(x0 + 0.1, 1.476, z - 0.05), (x1 - 0.1, 1.476, z - 0.05), (x1 - 0.1, 1.476, z - 0.12), (x0 + 0.1, 1.476, z - 0.12)], PUTIH, (255, 226, 180), 2.6), s.sinar((x0 + x1) / 2, 1.35, z - 0.3, 16, (255, 226, 180), 0.15)
        n = int((x1 - x0) / 0.6)
        for i in range(1, n):
            x = x0 + (x1 - x0) * i / n
            s.kotak(x - 0.004, x + 0.004, 0.10, 0.86, z - 0.604, z - 0.60, (90, 90, 88), sisi="f"), s.kotak(x - 0.004, x + 0.004, 1.50, 2.16, z - 0.344, z - 0.34, (90, 90, 88), sisi="f")
        s.kotak(x0 + 0.3, x0 + 0.9, 0.921, 0.927, z - 0.55, z - 0.12, (24, 25, 28), sisi="fpkbt"), s.bubut(x0 + 0.46, z - 0.42, [(0.11, 0.93), (0.12, 1.05), (0.11, 1.05), (0.10, 0.95), (0.001, 0.95)], (196, 90, 60), 16)
        s.kotak(x1 - 0.9, x1 - 0.4, 0.90, 0.923, z - 0.52, z - 0.14, (170, 174, 178), LOGAM, sisi="t"), s.balok((x1 - 0.65, 0.92, z - 0.10), (x1 - 0.65, 1.22, z - 0.10), 0.03, 0.03, (220, 222, 226), LOGAM, (0, 0, 1)), s.balok((x1 - 0.65, 1.21, z - 0.10), (x1 - 0.65, 1.19, z - 0.30), 0.028, 0.028, (220, 222, 226), LOGAM)
        for i in range(5):
            s.bubut(x1 - 1.35 + i * 0.09, z - 0.12, [(0.035, 0.92), (0.035, 1.02 + (i % 3) * 0.05), (0.02, 1.06 + (i % 3) * 0.05), (0.001, 1.07 + (i % 3) * 0.05)], [(210, 180, 120), (120, 150, 90), (200, 90, 60)][i % 3], 10)


def ranjang(s, x, z, w=1.5, putar=0.0, c=None):
    """Ranjang dengan kepala di +z."""
    n0 = len(s.P)
    c = c or s.t["kain"][2]
    k, tx = s.t["kayu"][1], s.t["kayu"][0]
    with s.satu():
        s.kotak(-w / 2 - 0.04, w / 2 + 0.04, 0.08, 0.30, -1.02, 1.02, k, tx, sisi="fpkbt"), s.kotak(-w / 2 - 0.04, w / 2 + 0.04, 0.08, 0.98, 1.00, 1.06, k, tx, sisi="fpkbt")
        s.bantal(-w / 2, w / 2, 0.28, 0.50, -1.0, 1.0, 0.06, (246, 244, 238), KAIN2), s.bantal(-w / 2 - 0.02, w / 2 + 0.02, 0.42, 0.55, -1.02, 0.42, 0.06, c, KAIN2), s.bantal(-w / 2 - 0.02, w / 2 + 0.02, 0.50, 0.575, 0.20, 0.48, 0.035, (246, 244, 238), KAIN2)
        for a in ((-0.36, 0.36) if w > 1.2 else (0.0,)):
            s.bantal(a - 0.30, a + 0.30, 0.50, 0.66, 0.56, 0.96, 0.07, (250, 248, 244), KAIN2, miring=-14)
        s.putar(n0, x, z, putar)


def rumah(s, kiri, warna, no):
    """Rumah di bawah galeri: ruang duduk dengan dapur, kamar tidur di balik sekat, teras berpot di depannya."""
    a = -1 if kiri else 1
    zf = 5.7
    muka_rumah(s, zf, no, warna, (a * 1.9 - 0.5, 1.0), (-a * 2.1 - 1.5, -a * 2.1 + 1.5, 0.75, 2.45))
    lantai_atas(s, zf, 3.3, MZ - 0.35, warna, no)
    with s.satu():
        s.segi([(-LX + 0.28, 3.14, DZ), (LX, 3.14, DZ), (LX, 3.14, zf + 0.14), (-LX + 0.28, 3.14, zf + 0.14)], PLESTER, (250, 248, 244), bagi=0.9)
        for x, sg in ((-LX + 0.28, 1), (LX - 0.02, -1)):
            p = [(x, 0, zf + 0.14), (x, 0, DZ), (x, 3.14, DZ), (x, 3.14, zf + 0.14)]
            s.ubin([p[1], p[0], p[3], p[2]] if sg < 0 else p, PLESTER, 1.5, np.array(warna) * 0.5 + 125, 0.6)
        for x, z in ((-2.6, 7.3), (0.4, 7.4), (2.8, 7.2), (-2.4, 9.8), (2.6, 9.8)):
            s.bubut(x, z, [(0.001, 3.10), (0.14, 3.10), (0.15, 3.135)][::-1], (255, 226, 180), 16, nyala=2.6), s.sinar(x, 2.9, z, 76, (255, 222, 176), 0.2)
        # sekat kamar tidur
        s.kotak(-a * 0.55 - 0.05, -a * 0.55 + 0.05, 0, 3.14, 8.3, DZ, np.array(warna) * 0.4 + 145, PLESTER, sisi="fkb", ukur=1.5)
    dapur(s, *sorted((a * 0.35, a * 3.9)), DZ, [(96, 128, 116), (190, 110, 76), (70, 96, 120)][no % 3])
    s.sofa(-a * 2.2, 7.5, 2.2, 0.0 if False else math.pi, s.t["kain"][(no + 1) % 4]) if False else s.sofa(-a * 2.9, 7.25, 2.0, a * math.pi / 2 if False else math.pi * 0.0, s.t["kain"][(no + 1) % 4])
    s.permadani(-a * 2.2 - 1.3, -a * 2.2 + 1.3, 7.6, 8.9) if False else None
    ranjang(s, -a * 2.7, 9.85, 1.5, 0.0, s.t["kain"][(no + 2) % 4])
    s.meja_makan(a * 1.5, 8.0, 1.5, 0.8, 2, 0.0)
    s.rak_kecil(a * 3.9, 7.0) if False else s.pot(a * 4.0, 6.4, 0.22, 0.4, tinggi=1.1)
    s.bingkai(-a * 2.7 - 0.55, -a * 2.7 + 0.55, 1.4, 2.5, 10.97, g(24 + no % 4)), s.lampu_berdiri(-a * 4.0, 8.5)
    for x in (-3.0, 0.0, 3.0):                                     # lampu dinding luar: muka rumah terang rata
        s.sinar(x, 2.9, 3.9, 62, (255, 232, 200), 0.5), s.sinar(x, 5.6, 4.0, 46, (255, 236, 210), 0.5)
    # teras
    s.bangku(-a * 2.1, 5.25, math.pi, 1.6), s.pot(-a * 3.9, 4.85, 0.24, 0.42, (196, 104, 62), 1.1), s.pot(a * 3.1, 4.85, 0.26, 0.45, tinggi=1.15), s.pot(a * 0.9, 5.3, 0.18, 0.34, (64, 110, 118), 0.8, 1), s.bak(-a * 2.1 - 1.7, -a * 2.1 + 1.7, 3.0, 3.35, 0.4, n=34, tinggi=0.4, jenis=1)
    s.sepeda_kecil(a * 3.4, 4.2) if False else None
    s.segi([(a * 1.9 - 0.5, 0.012, zf - 0.75), (a * 1.9 + 0.5, 0.012, zf - 0.75), (a * 1.9 + 0.5, 0.012, zf - 0.15), (a * 1.9 - 0.5, 0.012, zf - 0.15)], KARPET, (190, 130, 90))
    s.orang += [["berdiri", a * 2.6, 9.7, 20], ["berdiri", a * 1.9, 4.5, 200]]
    with s.galeri():                                               # studio di galeri
        z2 = 8.2
        w2 = [(226, 214, 190), (196, 208, 200), (232, 196, 170), (206, 210, 220)][(no + 1) % 4]
        muka_rumah(s, z2, no + 1, w2, (-a * 2.4 - 0.5, 1.0), (a * 1.6 - 1.6, a * 1.6 + 1.6, 0.7, 2.4))
        lantai_atas(s, z2, 3.3, H - MZ - 0.35, w2, no + 2)
        with s.satu():
            s.segi([(-LX + 0.28, 3.14, DZ), (LX, 3.14, DZ), (LX, 3.14, z2 + 0.14), (-LX + 0.28, 3.14, z2 + 0.14)], PLESTER, (250, 248, 244), bagi=0.9)
            for x, sg in ((-LX + 0.28, 1), (LX - 0.02, -1)):
                p = [(x, 0, z2 + 0.14), (x, 0, DZ), (x, 3.14, DZ), (x, 3.14, z2 + 0.14)]
                s.ubin([p[1], p[0], p[3], p[2]] if sg < 0 else p, PLESTER, 1.5, np.array(w2) * 0.5 + 125, 0.6)
            s.segi([(-LX + 0.28, 0.005, DZ), (LX, 0.005, DZ), (LX, 3.14, DZ), (-LX + 0.28, 3.14, DZ)][0:0] or [(-LX + 0.28, 0.0, DZ - 0.01), (LX, 0.0, DZ - 0.01), (LX, 3.14, DZ - 0.01), (-LX + 0.28, 3.14, DZ - 0.01)], PLESTER, np.array(w2) * 0.5 + 125, bagi=0.75)
            for x in (-2.8, 0.0, 2.8):
                s.bubut(x, 9.7, [(0.15, 3.135), (0.14, 3.10), (0.001, 3.10)], (255, 226, 180), 16, nyala=2.6), s.sinar(x, 2.9, 9.7, 88, (255, 222, 176), 0.2)
        ranjang(s, a * 3.1, 9.75, 1.1, 0.0, s.t["kain"][no % 4]), s.meja_kerja(a * 0.6, 10.35, 1 if False else -1, 1.3, 0.65, layar=1) if False else s.rak_kecil(a * 1.6, 10.75)
        s.sofa(-0.4 * a, 10.4, 1.7, math.pi, s.t["kain"][(no + 3) % 4], 2), s.pot(-a * 4.0, 10.5, 0.2, 0.36, tinggi=1.0)
        s.pot(a * 3.9, 7.9, 0.2, 0.36, (196, 104, 62), 0.9), s.bangku(a * 1.6, 7.85, math.pi, 1.5, False), s.orang.append(["berdiri", -a * 2.0, 7.2, 190])


def rumah_a(s):
    rumah(s, True, (236, 224, 200), 0)


def rumah_b(s):
    rumah(s, False, (206, 220, 214), 1)


def teras(s):
    """Dapur dan meja bersama warga, jemuran, tikar main anak; galeri perpustakaan."""
    dapur(s, -4.1, 0.9, DZ, (96, 128, 116)), s.papan(-1.6, 2.5, 10.95, 3.0, PAPAN[1], nyala=0.6)
    s.meja_makan(-1.5, 7.6, 3.4, 1.0, 5), s.meja_makan(-1.5, 4.5, 3.0, 0.9, 4)
    for x in (-3.0, -1.5, 0.0):
        s.gantung(x, 2.4, 7.6, (196, 104, 62), 30, 0.24)
    with s.satu():                                                 # jemuran
        for z in (8.0, 10.2):
            s.bubut(3.9, z, [(0.05, 0), (0.05, 2.1), (0.001, 2.12)], (226, 228, 232), 10, tx=PLESTER), s.kotak(3.3, 4.4, 2.02, 2.06, z - 0.02, z + 0.02, (226, 228, 232), sisi="fpkbtu")
        for j, x in enumerate((3.4, 3.85, 4.3)):
            s.balok((x, 2.06, 8.0), (x, 2.06, 10.2), 0.006, 0.006, (240, 240, 236))
            for i in range(3):
                z, w, h = 8.3 + i * 0.68, 0.5, [0.75, 0.55, 0.95][(i + j) % 3]
                s.dua([(x, 2.05 - h, z), (x, 2.05 - h, z + w), (x, 2.055, z + w), (x, 2.055, z)], KAIN2, [(240, 238, 232), (196, 104, 62), (64, 110, 118), (226, 176, 92), (150, 170, 190)][(i * 2 + j) % 5])
    with s.satu():                                                 # tikar main
        s.ke_lunak = True
        for i in range(4):
            for j in range(3):
                s.kotak(1.5 + i * 0.66, 2.15 + i * 0.66, 0, 0.02, 3.3 + j * 0.66, 3.95 + j * 0.66, [(226, 110, 70), (64, 130, 140), (240, 196, 90), (120, 160, 100)][(i + j) % 4], KAIN2, sisi="fpkbt")
        s.ke_lunak = False
        for i in range(9):
            a, b = s.r.uniform(1.7, 3.9), s.r.uniform(3.5, 5.0)
            s.kotak(a, a + 0.12, 0.02, 0.14, b, b + 0.12, [(200, 70, 50), (60, 120, 190), (240, 190, 60), (90, 160, 90)][i % 4], OAK, sisi="fpkbt")
    s.orang += [["duduk_lantai", 2.3, 4.2, 120], ["layan", -2.6, 10.05, 0], ["layan", 0.1, 10.05, 0], ["berdiri", 3.0, 8.9, 90], ["berdiri", 2.9, 5.9, 190]]
    with s.galeri():
        k = s.t["kayu"]
        for x0, x1 in ((-4.1, -1.2), (1.0, 4.1)):
            with s.satu():
                G.rak_buku(s, x0, x1, 10.55, 10.9, 2.5)
        s.meja_makan(-2.3, 8.3, 2.2, 0.9, 3), s.sofa(2.4, 9.0, 2.2, math.pi, s.t["kain"][2]), s.meja_kopi(2.4, 7.8), s.lampu_berdiri(0.2, 10.3), s.papan(0.0, 1.6, 10.95, 1.0, g(57), h=1.0, nyala=0.0)


# ---------- penelitian ----------
def hidro(s):
    """Menara tanam bertingkat dengan lampu merah muda, tangki, meja petik; galeri pembibitan."""
    def rak(x, z0, z1, n=5, y0=0.45, dy=1.05):
        with s.satu():
            for a in (-0.55, 0.55):
                for z in (z0 + 0.04, (z0 + z1) / 2, z1 - 0.04):
                    s.kotak(x + a - 0.03, x + a + 0.03, 0, y0 + n * dy, z - 0.03, z + 0.03, (232, 234, 236), LOGAM, sisi="fpkbt")
            for i in range(n):
                y = y0 + i * dy
                s.kotak(x - 0.58, x + 0.58, y - 0.10, y, z0, z1, (240, 242, 242), PLESTER, sisi="fpkbu", bagi=1.0)
                m = max(1, round((z1 - z0) / 1.16))
                for j in range(m):
                    a, b = z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m
                    s.segi([(x - 0.56, y + 0.05, a), (x + 0.56, y + 0.05, a), (x + 0.56, y + 0.05, b), (x - 0.56, y + 0.05, b)], SELADA, (230, 230, 230), 0.10)
                for k in range(int(26 * (z1 - z0))):
                    c = np.array([(150, 200, 96), (120, 176, 84), (190, 120, 120)][(i + k // 40) % 3]) * s.r.uniform(0.7, 1.1)
                    s.daun(x + s.r.uniform(-0.58, 0.58), y + 0.03, s.r.uniform(z0, z1), s.r.uniform(0, 6.28), s.r.uniform(0.3, 1.2), 0.20, 0.10, c)
                if i < n:
                    s.segi([(x - 0.40, y + dy - 0.13, z1 - 0.05), (x + 0.40, y + dy - 0.13, z1 - 0.05), (x + 0.40, y + dy - 0.13, z0 + 0.05), (x - 0.40, y + dy - 0.13, z0 + 0.05)], PUTIH, (255, 150, 200), 1.6)
                    for z in np.arange(z0 + 0.6, z1, 1.2):
                        s.sinar(x, y + dy - 0.25, z, 15, (255, 140, 190), 0.25)
    for x in (-3.3, -0.9, 1.5):
        rak(x, 6.6, 10.4)
    for x in (-2.1, 2.3):
        rak(x, 3.1, 5.3, 3)
    with s.satu():
        for i, z in enumerate((7.0, 8.5, 10.0)):
            s.bubut(3.75, z, [(0.52, 0.0), (0.52, 1.7), (0.40, 1.95), (0.12, 2.05), (0.12, 2.15), (0.001, 2.16)], (226, 232, 236), 24, tx=PLESTER), s.bubut(3.75, z, [(0.53, 1.0), (0.53, 1.12)], [(64, 130, 190), (110, 170, 90), (226, 120, 70)][i], 24)
            s.balok((3.75, 2.1, z), (3.75, 6.9, z), 0.08, 0.08, (206, 210, 216), LOGAM, (0, 0, 1))
    s.meja_kerja(0.1, 4.2, -1, 1.5, 0.7, layar=1)
    s.orang += [["layan", -0.6, 3.6, 315], ["berdiri", 3.5, 4.4, 270], ["berdiri", -1.0, 5.9, 0]]
    with s.galeri():
        for x in (-2.9, 0.0, 2.9):
            with s.satu():
                s.kotak(x - 1.1, x + 1.1, 0.80, 0.86, 9.3, 10.6, (240, 242, 242), PLESTER, sisi="fpkbu"), s.segi([(x - 1.08, 0.90, 9.32), (x + 1.08, 0.90, 9.32), (x + 1.08, 0.90, 10.58), (x - 1.08, 0.90, 10.58)], SELADA, (240, 255, 220), 0.05)
                for a in (-1.05, 1.05):
                    s.kotak(x + a - 0.03, x + a + 0.03, 0, 0.8, 9.35, 10.55, (206, 210, 216), LOGAM, sisi="fpkb")
                s.kotak(x - 1.1, x + 1.1, 2.2, 2.26, 9.85, 10.05, (60, 62, 66), sisi="fpkbt"), s.segi([(x - 1.08, 2.198, 10.04), (x + 1.08, 2.198, 10.04), (x + 1.08, 2.198, 9.86), (x - 1.08, 2.198, 9.86)], PUTIH, (255, 240, 220), 3.0), s.sinar(x, 2.0, 9.9, 34, (255, 236, 214), 0.3)
        s.konsol(-3.0, 6.9 + 0.6, math.pi, 1.4, 2) if False else None
        s.bingkai(-0.6, 0.6, 2.5, 3.7, 10.97, g(27)), s.orang.append(["layan", 0.3, 8.75, 0]), s.orang.append(["berdiri", -2.8, 8.6, 10])


def lab(s):
    """Dua pulau meja lab, lemari asam, kotak sarung tangan, hologram; galeri kantor peneliti."""
    with s.satu():
        for z in (4.3, 7.6):
            s.kotak(-3.0, 1.2, 0.06, 0.88, z - 0.45, z + 0.45, (236, 238, 240), PLESTER, sisi="fpkb", bagi=0.8)
            s.ke_kilap = 0.35
            s.kotak(-3.1, 1.3, 0.88, 0.92, z - 0.52, z + 0.52, (70, 74, 80), HITAM, sisi="fpkbt", bagi=0.8)
            s.ke_kilap = 0.0
            s.kotak(-3.0, 1.2, 1.35, 1.38, z - 0.14, z + 0.14, (236, 238, 240), PLESTER, sisi="fpkbtu")
            for x in (-2.9, -0.9, 1.1):
                s.kotak(x - 0.02, x + 0.02, 0.92, 1.35, z - 0.02, z + 0.02, (200, 204, 210), LOGAM, sisi="fpkb")
            for i in range(17):
                x, h, w = -2.85 + i * 0.24, s.r.uniform(0.10, 0.24), s.r.uniform(0.03, 0.06)
                y = 1.38 if i % 2 else 0.92
                c = [(90, 160, 200), (220, 110, 70), (236, 236, 232), (130, 180, 110), (200, 180, 90)][i % 5]
                s.bubut(x, z + s.r.uniform(-0.08, 0.08) + (0.28 if y < 1 else 0), [(w, y), (w, y + h * 0.7), (w * 0.4, y + h * 0.85), (w * 0.4, y + h), (0.001, y + h)], c, 10)
            s.monitor(-1.8, 0.92, z - 0.2, -1, 1, 0.6), s.monitor(0.3, 0.92, z - 0.2, -1, 3, 0.6)
            s.bubut(-0.7, z - 0.25, [(0.13, 0.92), (0.13, 0.96), (0.03, 0.98), (0.03, 1.22), (0.06, 1.24), (0.06, 1.34), (0.001, 1.34)], (226, 228, 232), 16, tx=LOGAM)
        for i, x in enumerate((-3.2, -1.2)):                       # lemari asam
            s.kotak(x - 0.95, x + 0.95, 0, 0.9, 10.15, 10.95, (236, 238, 240), PLESTER, sisi="fkb"), s.kotak(x - 0.95, x + 0.95, 2.1, 2.6, 10.15, 10.95, (236, 238, 240), PLESTER, sisi="fkbtu"), s.kotak(x - 0.95, x - 0.88, 0.9, 2.1, 10.15, 10.95, (236, 238, 240), PLESTER, sisi="fkb"), s.kotak(x + 0.88, x + 0.95, 0.9, 2.1, 10.15, 10.95, (236, 238, 240), PLESTER, sisi="fkb")
            s.segi([(x - 0.88, 0.902, 10.15), (x + 0.88, 0.902, 10.15), (x + 0.88, 0.902, 10.95), (x - 0.88, 0.902, 10.95)], HITAM), s.segi([(x - 0.8, 2.098, 10.8), (x + 0.8, 2.098, 10.8), (x + 0.8, 2.098, 10.4), (x - 0.8, 2.098, 10.4)], PUTIH, (220, 240, 255), 2.4), s.sinar(x, 1.9, 10.5, 20, (220, 240, 255), 0.2)
            for k in range(4):
                s.bubut(x - 0.5 + k * 0.32, 10.6, [(0.07, 0.905), (0.08, 0.95), (0.025, 1.08), (0.025, 1.16), (0.03, 1.17)], [(120, 200, 220), (240, 170, 80), (170, 120, 200), (130, 200, 120)][k], 14)
            s.ke_kaca = True
            s.dua([(x - 0.88, 1.35, 10.16), (x + 0.88, 1.35, 10.16), (x + 0.88, 2.1, 10.16), (x - 0.88, 2.1, 10.16)], PUTIH, (210, 226, 232))
            s.ke_kaca = False
    with s.satu():                                                 # alas hologram stasiun
        x, z = 3.0, 6.2
        s.bubut(x, z, [(0.9, 0), (0.92, 0.35), (0.85, 0.42), (0.80, 0.42), (0.001, 0.42)], (236, 238, 240), 32, tx=PLESTER), s.bubut(x, z, [(0.86, 0.425), (0.82, 0.43)], (110, 210, 255), 32, nyala=3.5), s.sinar(x, 0.9, z, 30, (110, 200, 255), 0.4)
        s.ke_kaca = True
        for k in range(22):
            a0, a1 = k * 2 * math.pi / 22, (k + 1) * 2 * math.pi / 22
            for y0, y1, r in ((1.0, 2.3, 0.62), (1.45, 1.50, 0.75), (1.0, 1.04, 0.66), (2.26, 2.30, 0.66)):
                s.dua([(x + r * math.sin(a0), y0, z + r * math.cos(a0)), (x + r * math.sin(a1), y0, z + r * math.cos(a1)), (x + r * math.sin(a1), y1, z + r * math.cos(a1)), (x + r * math.sin(a0), y1, z + r * math.cos(a0))], g(19) if r == 0.62 else PUTIH, (120, 210, 255), 1.6 if r == 0.62 else 2.6)
        s.ke_kaca = False
    s.konsol(3.0, 9.9, 0.0, 1.9, 1)
    s.orang += [["layan", -1.8, 3.4, 0], ["layan", 0.3, 8.5, 180], ["berdiri", 3.1, 4.9, 0], ["berdiri", 1.65, 6.6, 75], ["berdiri", 3.0, 9.5, 0]]
    with s.galeri():
        for x in (-2.9, 0.0, 2.9):
            s.meja_kerja(x, 9.4, 1, 1.6, 0.75, layar=2)
        s.bingkai(-3.6, -2.2, 1.5, 2.6, 10.97, g(29)), s.bingkai(2.2, 3.6, 1.3, 2.7, 10.97, g(56)), s.pot(4.0, 10.3, 0.28, 0.5, tinggi=1.5)


def teropong(s):
    """Ruang amat: teropong besar di tiang, meja konsol, model Saturnus; galeri setengah gelap dengan kursi rebah."""
    with s.satu():
        x, z = 0.0, 6.0
        s.bubut(x, z, [(0.85, 0), (0.80, 0.12), (0.42, 0.25), (0.36, 1.9), (0.48, 2.0), (0.48, 2.15), (0.001, 2.2)], (236, 238, 240), 28, tx=PLESTER)
        d = np.array([0.0, 0.50, -0.866])
        o = np.array([x, 2.95, z])
        k1, k2 = np.array([1.0, 0, 0]), np.cross(d, [1.0, 0, 0])

        def tabung(a, b, r0, r1, c, tx=PLESTER, n=28, nyala=0.0):
            for i in range(n):
                t0, t1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
                f = lambda q, r, t: o + d * q + (k1 * math.cos(t) + k2 * math.sin(t)) * r
                s.dua([f(a, r0, t0), f(a, r0, t1), f(b, r1, t1), f(b, r1, t0)], tx, c, nyala)
        s.ke_halus = True
        tabung(-1.3, 2.4, 0.48, 0.48, (244, 246, 248)), tabung(2.4, 2.45, 0.48, 0.55, (214, 120, 62)), tabung(2.45, 2.85, 0.55, 0.55, (70, 74, 80), LOGAM_G), tabung(-1.3, -1.45, 0.48, 0.30, (70, 74, 80), LOGAM_G), tabung(-1.45, -1.9, 0.12, 0.12, (200, 204, 210), LOGAM), tabung(-0.2, 0.2, 0.52, 0.52, (70, 74, 80), LOGAM_G), tabung(2.4, 2.41, 0.47, 0.001, (30, 50, 80), nyala=0.3)
        s.ke_halus = False
        for a in (-0.62, 0.62):
            s.balok((x + a, 2.1, z), (x + a, 3.1, z), 0.14, 0.36, (236, 238, 240), PLESTER, (0, 0, 1))
        s.balok((x - 0.7, 2.15, z), (x + 0.7, 2.15, z), 0.4, 0.14, (236, 238, 240), PLESTER)
        for i in range(5):                                         # tangga pengamat
            s.kotak(0.7, 1.5, i * 0.22, (i + 1) * 0.22, z + 2.6 - i * 0.28, z + 2.9 - i * 0.28 + 0.0, (80, 84, 92), KISI, sisi="fpkbt")
    s.konsol(-3.0, 9.8, 0.0, 2.2, -1), s.konsol(0.0, 9.9, 0.0, 1.8, 6), s.konsol(3.0, 9.8, 0.0, 2.2, 1)
    with s.satu():                                                 # model Saturnus menggantung
        x, y, z = -3.0, 3.4, 4.6
        s.ke_halus = True
        s.bubut(x, z, [(0.001, y - 0.5), (0.25, y - 0.44), (0.43, y - 0.25), (0.5, y), (0.43, y + 0.25), (0.25, y + 0.44), (0.001, y + 0.5)], (226, 196, 140), 28, tx=PLESTER, nyala=0.25, warna=[(200, 170, 120), (226, 190, 130), (240, 210, 160), (214, 180, 126), (240, 214, 166), (220, 190, 140), (200, 176, 130)])
        s.ke_halus = False
        for i in range(40):
            a0, a1 = i * 2 * math.pi / 40, (i + 1) * 2 * math.pi / 40
            for r0, r1, c in ((0.64, 0.86, (200, 176, 136)), (0.90, 1.08, (170, 150, 120))):
                s.dua([(x + r * math.cos(a), y + 0.34 * r * math.cos(a + 0.5), z + r * math.sin(a)) for r, a in ((r0, a0), (r1, a0), (r1, a1), (r0, a1))], PLESTER, c, 0.2)
        s.balok((x, y + 0.5, z), (x, 12.0, z), 0.01, 0.01, (200, 200, 200), PUTIH, (0, 0, 1))
    s.orang += [["berdiri", 0.1, 8.0, 180], ["berdiri", -3.0, 9.3, 0], ["berdiri", 3.0, 9.3, 0], ["berdiri", -3.2, 3.3, 10]]
    with s.galeri():
        for x in (-3.3, -1.3, 1.3, 3.3):
            s.santai(x, 9.0)
        s.papan(0.0, 1.2, 10.95, 2.0, g(54), h=2.0, nyala=1.2), s.pot(-4.0, 10.4, 0.26, 0.45, tinggi=1.3)


def arsip(s):
    """Gudang inti es dan contoh batuan: rak tabung bercahaya dingin, lemari beku, meja potong; galeri ruang peladen."""
    with s.satu():
        for z, sg in ((10.55, 1), (7.3, 1)):
            s.kotak(-4.1, 3.4, 0, 0.12, z - 0.35, z + 0.35, (70, 74, 80), LOGAM_G, sisi="fpkbt")
            for j in range(6):
                y = 0.35 + j * 0.42
                s.kotak(-4.1, 3.4, y - 0.05, y - 0.02, z - 0.35, z + 0.35, (206, 210, 216), LOGAM, sisi="fpkbtu", bagi=1.5)
                for i in range(17):
                    x = -3.95 + i * 0.44
                    c = [(190, 226, 244), (220, 240, 250), (170, 206, 232), (214, 200, 184)][(i * 3 + j) % 4]
                    s.kotak(x, x + 0.36, y, y + 0.20, z - 0.33, z + 0.33, c, PLESTER, sisi="fpkbt", nyala=0.16 if (i + j) % 4 else 0.5)
                    s.kotak(x + 0.04, x + 0.32, y + 0.06, y + 0.14, z - 0.335, z - 0.33, (250, 250, 250), sisi="f")
            for x in (-4.1, -1.6, 0.9, 3.37):
                s.kotak(x, x + 0.05, 0, 2.95, z - 0.36, z + 0.36, (232, 234, 236), LOGAM, sisi="fpkbt")
            for x in (-3.0, 0.0, 2.6):
                s.sinar(x, 1.8, z - 0.9, 26, (180, 220, 255), 0.3)
        s.kotak(3.55, 4.4, 0, 2.1, 9.7, 10.9, (236, 238, 240), LOGAM, sisi="fkbt", bagi=0.9), s.kotak(3.6, 3.66, 0.9, 1.4, 9.64, 9.7, (60, 62, 66), sisi="fkbtu"), s.segi([(3.8, 1.5, 9.695), (4.25, 1.5, 9.695), (4.25, 1.75, 9.695), (3.8, 1.75, 9.695)], LAYAR[1], nyala=1.5)
        s.kotak(-2.6, 0.6, 0.82, 0.90, 3.9, 4.9, (226, 232, 236), LOGAM, sisi="fpkbtu", bagi=0.9)
        for x in (-2.45, 0.45):
            s.kotak(x - 0.04, x + 0.04, 0, 0.82, 4.0, 4.8, (200, 204, 210), LOGAM, sisi="fpkb")
        s.ke_halus = True
        for i in range(3):                                          # inti es di meja
            for k in range(14):
                a0, a1 = k * math.pi / 7, (k + 1) * math.pi / 7
                f = lambda x, a: (x, 1.0 + 0.10 * math.sin(a), 4.15 + i * 0.27 + 0.10 * math.cos(a))
                s.dua([f(-2.3, a0), f(-0.1 - i * 0.3, a0), f(-0.1 - i * 0.3, a1), f(-2.3, a1)], MARMER, (200, 236, 252), 0.3)
        s.ke_halus = False
    s.konsol(2.9, 4.0, 0.0, 1.8, 2), s.peti(2.9, 7.6, 0.0 + 1.0, 0.7, 0.8, (214, 120, 62)) if False else None
    s.orang += [["layan", -1.0, 5.35, 180], ["berdiri", 2.9, 3.4, 0], ["berdiri", -3.0, 8.9, 0], ["berdiri", 1.2, 9.0, 20]]
    with s.galeri():
        with s.satu():
            for x in np.arange(-3.9, 4.0, 0.72):
                s.kotak(x - 0.33, x + 0.33, 0, 2.2, 10.0, 10.9, (34, 36, 42), LOGAM_G, sisi="fkbt"), s.segi([(x - 0.29, 0.1, 9.995), (x + 0.29, 0.1, 9.995), (x + 0.29, 2.1, 9.995), (x - 0.29, 2.1, 9.995)], g(46), nyala=0.9)
        s.konsol(-2.2, 7.3, 0.0, 1.8, 0), s.konsol(2.2, 7.3, 0.0, 1.8, 1), s.orang.append(["berdiri", -2.2, 6.9, 0])


# ---------- terminal kapal ----------
def loket(s):
    """Meja lapor, papan keberangkatan besar, tiang antre; galeri ruang tunggu."""
    for x in (-2.8, 0.0, 2.8):
        with s.satu():
            s.kotak(x - 0.95, x + 0.95, 0, 1.05, 8.6, 9.1, s.t["kayu"][1], s.t["kayu"][0], sisi="fkb", bagi=0.6)
            s.ke_kilap = 0.35
            s.kotak(x - 1.0, x + 1.0, 1.05, 1.10, 8.5, 9.2, (250, 246, 238), MARMER, sisi="fpkbtu")
            s.ke_kilap = 0.0
            s.garis(x - 0.95, x + 0.95, 0.99, 8.56, kuat=2.0), s.monitor(x + 0.45, 1.10, 8.95, 1, 2, 0.44)
            s.kotak(x - 0.55, x + 0.55, 2.35, 3.45, 9.35, 9.40, (26, 28, 32), sisi="fpkbtu"), s.segi([(x - 0.52, 2.38, 9.345), (x + 0.52, 2.38, 9.345), (x + 0.52, 3.42, 9.345), (x - 0.52, 3.42, 9.345)], g(55), nyala=1.3)
            s.kotak(x + 1.05, x + 1.35, 0, 0.35, 8.6, 10.6, (70, 74, 80), HITAM, sisi="fpkbt")
        s.orang += [["layan", x - 0.2, 9.55, 180], ["berdiri", x - 0.1, 7.9, 0]]
    s.kotak(-4.2, 4.2, 2.2, 2.33, 9.30, 9.45, (232, 234, 236), PLESTER, sisi="fpkbtu")
    with s.satu():                                                 # papan keberangkatan menggantung di tepi galeri
        s.kotak(-2.1, 2.1, 3.1, 7.2, 5.78, 5.9, (20, 24, 30), LOGAM_G, sisi="fpkbtu"), s.segi([(-2.0, 3.2, 5.775), (2.0, 3.2, 5.775), (2.0, 7.1, 5.775), (-2.0, 7.1, 5.775)], g(48), nyala=1.5), s.segi([(2.0, 3.2, 5.905), (-2.0, 3.2, 5.905), (-2.0, 7.1, 5.905), (2.0, 7.1, 5.905)], g(48), nyala=1.5)
        for x in (-1.5, 1.5):
            s.sinar(x, 5.0, 5.2, 14, (150, 200, 255), 0.5)
    with s.satu():
        for x in (-4.0, -2.0, 0.0, 2.0, 4.0):
            for z in (6.3, 7.2):
                s.bubut(x, z, [(0.16, 0), (0.15, 0.03), (0.025, 0.05), (0.025, 0.92), (0.035, 0.94), (0.001, 0.97)], (206, 208, 212), 12, tx=LOGAM)
                if x < 4:
                    s.dua([(x, 0.82, z), (x + 2, 0.82, z), (x + 2, 0.88, z), (x, 0.88, z)], KAIN, (214, 120, 62))
    for i in range(3):                                             # koper
        s.peti(3.6 - i * 0.55, 4.4 + 0.2 * (i % 2), 0.42, 0.62, 0.26, [(196, 104, 62), (64, 110, 118), (90, 94, 110)][i], 0.06, 0.2 * i)
    s.orang += [["berdiri", 1.9, 5.3, 60], ["berdiri", -1.2, 3.9, 0], ["berdiri", -0.2, 4.1, 340]]
    with s.galeri():
        s.kursi_tunggu(-2.3, 8.6, 4), s.kursi_tunggu(2.3, 8.6, 4), s.kursi_tunggu(0.0, 10.2, 5), s.pot(-4.0, 10.3, 0.3, 0.5, tinggi=1.6)


@benda
def kursi_tunggu(s, x, z, n=4, putar=math.pi):
    """Deret kursi ruang tunggu menghadap kaca."""
    n0, o0 = len(s.P), len(s.orang)
    w = 0.60
    for i in range(n):
        a = (i - (n - 1) / 2) * w
        s.bantal(a - 0.27, a + 0.27, 0.40, 0.47, -0.22, 0.26, 0.03, s.t["kain"][2], KULIT, tekan=0.012), s.bantal(a - 0.27, a + 0.27, 0.50, 0.98, -0.33, -0.26, 0.03, s.t["kain"][2], KULIT, miring=-9)
        s.orang.append(["duduk", round(a, 2), 0.0, 0])
    for i in range(n + 1):
        a = (i - n / 2) * w
        s.kotak(a - 0.02, a + 0.02, 0.60, 0.64, -0.22, 0.20, s.t["kayu"][1], s.t["kayu"][0], sisi="fpkbtu"), s.kotak(a - 0.012, a + 0.012, 0.36, 0.60, -0.02, 0.02, (206, 210, 216), LOGAM, sisi="fpkb")
    s.kotak(-n * w / 2, n * w / 2, 0.33, 0.38, -0.05, 0.05, (206, 210, 216), LOGAM, sisi="fpkbu")
    for a in (-n * w / 2 + 0.3, n * w / 2 - 0.3):
        s.kotak(a - 0.03, a + 0.03, 0, 0.33, -0.04, 0.04, (206, 210, 216), LOGAM, sisi="fpkb"), s.kotak(a - 0.03, a + 0.03, 0, 0.03, -0.28, 0.26, (206, 210, 216), LOGAM, sisi="fpkbt")
    s.pindah(n0, o0, x, z, putar)


Dek.kursi_tunggu = kursi_tunggu


def tunggu(s):
    """Ruang tunggu menghadap kapal: tiga deret kursi, mesin minum, layar."""
    for z in (4.2, 5.9):
        s.kursi_tunggu(-2.2, z, 5), s.kursi_tunggu(2.2, z, 5)
    with s.satu():
        for x in (-3.4, -2.3):
            s.kotak(x - 0.48, x + 0.48, 0, 1.95, 10.1, 10.95, (150, 30, 40), LOGAM, muka=g(44), sisi="fkbt", nyala=0.9)
        s.sinar(-2.9, 1.2, 9.6, 24, (255, 220, 200), 0.3)
    s.sofa(1.6, 9.9, 2.6, math.pi, s.t["kain"][1]), s.meja_kopi(1.6, 8.6), s.pot(3.9, 10.2, 0.34, 0.6, tinggi=2.0), s.pot(-0.9, 10.3, 0.3, 0.5, tinggi=1.5), s.bingkai(0.9, 2.3, 1.5, 2.9, 10.97, g(24)), s.papan(0.0, 3.4, 6.1, 3.6, NAMA[3], nyala=1.1)
    s.orang += [["berdiri", -2.8, 9.4, 0], ["berdiri", 3.3, 2.9, 180], ["berdiri", 3.9, 3.0, 200]]
    with s.galeri():
        s.meja_makan(-2.2, 8.6, 2.2, 0.9, 3), s.meja_makan(2.2, 8.6, 2.2, 0.9, 3), s.bingkai(-0.7, 0.7, 1.2, 2.6, 10.97, g(26)), s.pot(4.0, 10.3, 0.28, 0.5, tinggi=1.4)


def gerbang(s):
    """Pintu kapal: kubah pintu kedap di kaca, meja petugas, jalur antre, tanda nomor."""
    with s.satu():
        o = (214, 120, 62)
        for a in (-1, 1):
            s.kotak(a * 1.45 - 0.15, a * 1.45 + 0.15, 0, 3.1, -0.9, 0.35, (236, 238, 240), PLESTER, sisi="fpkb")
        s.kotak(-1.6, 1.6, 2.6, 3.3, -0.9, 0.35, (236, 238, 240), PLESTER, sisi="fpkbtu"), s.segi([(1.25, 2.68, 0.356), (-1.25, 2.68, 0.356), (-1.25, 3.22, 0.356), (1.25, 3.22, 0.356)], GERBANG[int(s.ruas[-1]) - 1], nyala=1.3)
        for a in (-1, 1):                                          # daun pintu kedap
            s.kotak(min(a * 1.3, a * 0.01), max(a * 1.3, a * 0.01), 0.06, 2.6, 0.02, 0.10, (196, 202, 210), LOGAM, sisi="fp", bagi=0.7)
            for y in (0.5, 1.2, 1.9):
                s.kotak(min(a * 1.2, a * 0.12), max(a * 1.2, a * 0.12), y, y + 0.06, 0.10, 0.125, (120, 124, 132), sisi="pkbtu")
            s.segi([(a * 0.66 + 0.24, 1.42, 0.104), (a * 0.66 - 0.24, 1.42, 0.104), (a * 0.66 - 0.24, 1.78, 0.104), (a * 0.66 + 0.24, 1.78, 0.104)], PUTIH, (60, 90, 120), 0.5)
        s.kotak(-1.3, 1.3, 0.0, 0.02, 0.35, 1.5, (240, 196, 60), PLESTER, sisi="fpkbt")
        for a in (-1.62, 1.62):
            s.kotak(a - 0.04, a + 0.04, 0.3, 2.9, 0.352, 0.37, (96, 220, 170), sisi="pkb", nyala=3.0)
        s.sinar(0, 2.3, 0.8, 30, (200, 255, 230), 0.3)
    with s.satu():                                                 # meja petugas
        s.kotak(1.9, 3.5, 0, 1.05, 3.2, 3.6, s.t["kayu"][1], s.t["kayu"][0], sisi="fpkb", bagi=0.6), s.kotak(1.85, 3.55, 1.05, 1.10, 3.1, 3.7, (250, 246, 238), MARMER, sisi="fpkbtu"), s.monitor(2.9, 1.10, 3.4, -1, 2, 0.46)
    with s.satu():
        for x in (-3.6, -1.4):
            for z in (3.2, 5.0, 6.8):
                s.bubut(x, z, [(0.16, 0), (0.15, 0.03), (0.025, 0.05), (0.025, 0.92), (0.035, 0.94), (0.001, 0.97)], (206, 208, 212), 12, tx=LOGAM)
                if z < 6.5:
                    s.dua([(x, 0.82, z), (x, 0.82, z + 1.8), (x, 0.88, z + 1.8), (x, 0.88, z)], KAIN, (214, 120, 62))
        for i in range(4):                                          # lemari baju antariksa
            x = -3.6 + i * 1.15
            s.kotak(x - 0.5, x + 0.5, 0, 2.3, 10.6, 10.95, (70, 74, 80), LOGAM_G, sisi="kbt"), s.segi([(x - 0.5, 0, 10.9), (x + 0.5, 0, 10.9), (x + 0.5, 2.3, 10.9), (x - 0.5, 2.3, 10.9)], HITAM)
            c = (240, 240, 236)
            s.bantal(x - 0.25, x + 0.25, 0.85, 1.45, 10.45, 10.78, 0.10, c, KAIN2), s.bantal(x - 0.19, x + 0.19, 1.44, 1.84, 10.42, 10.80, 0.16, c, PLESTER), s.bantal(x - 0.14, x + 0.14, 1.52, 1.74, 10.40, 10.46, 0.05, (214, 150, 70), KULIT)
            for a in (-1, 1):
                s.bantal(x + a * 0.33 - 0.09, x + a * 0.33 + 0.09, 0.72, 1.42, 10.50, 10.70, 0.08, c, KAIN2), s.bantal(x + a * 0.13 - 0.11, x + a * 0.13 + 0.11, 0.06, 0.88, 10.48, 10.74, 0.09, c, KAIN2)
            s.kotak(x - 0.16, x + 0.16, 1.05, 1.22, 10.40, 10.46, [(214, 120, 62), (64, 130, 190)][i % 2], sisi="fkbtu"), s.segi([(x - 0.45, 2.298, 10.85), (x + 0.45, 2.298, 10.85), (x + 0.45, 2.298, 10.65), (x - 0.45, 2.298, 10.65)], PUTIH, (230, 244, 255), 2.4), s.sinar(x, 2.1, 10.5, 14, (230, 244, 255), 0.15)
    s.kursi_tunggu(2.4, 7.4, 4)
    s.orang += [["layan", 2.7, 4.0, 180], ["berdiri", -2.5, 3.6, 180], ["berdiri", -2.4, 4.6, 180], ["berdiri", -2.6, 5.7, 180], ["berdiri", 0.9, 3.0, 40]]
    with s.galeri():
        s.kursi_tunggu(-2.0, 9.0, 4), s.kursi_tunggu(1.6, 9.0, 4), s.pot(3.9, 10.2, 0.3, 0.5, tinggi=1.6), s.bingkai(-0.7, 0.7, 1.2, 2.6, 10.97, g(24))


def kargo(s):
    """Dek muatan: tumpukan peti berjaring, pemuat kecil, garis kuning, lengan angkat."""
    w = [(214, 120, 62), (64, 110, 118), (206, 176, 92), (150, 156, 166), (110, 130, 96)]
    q = s.r
    for i, (x, z) in enumerate(((-3.3, 9.6), (-1.4, 9.7), (0.6, 9.6), (2.7, 9.7), (-3.4, 7.4), (2.9, 7.3))):
        for j in range([3, 2, 3, 2, 1, 2][i]):
            s.peti(x + q.uniform(-0.05, 0.05), z, 1.7, 1.15, 1.5, w[(i + j * 2) % 5], j * 1.17, q.uniform(-0.05, 0.05))
    for i in range(5):
        s.peti(-0.4 + (i % 2) * 0.62 + (0.3 if i > 3 else 0), 7.3 + (i // 2 % 2) * 0.6, 0.56, 0.46, 0.52, w[(i + 2) % 5], 0.0 if i < 4 else 0.47)
    with s.satu():                                                 # pemuat garpu listrik
        x, z = 0.2, 4.6
        s.bantal(x - 0.95, x + 0.75, 0.28, 0.95, z - 0.55, z + 0.55, 0.12, (240, 190, 60), PLESTER), s.bantal(x - 0.95, x - 0.35, 0.9, 1.25, z - 0.50, z + 0.50, 0.10, (60, 62, 68), PLESTER), s.bantal(x - 0.25, x + 0.15, 0.92, 1.06, z - 0.25, z + 0.25, 0.05, (40, 42, 46), KULIT)
        for a in (-0.5, 0.5):
            s.balok((x - 0.45, 1.2, z + a), (x - 0.35, 2.15, z + a), 0.06, 0.06, (60, 62, 68), LOGAM_G, (0, 0, 1)), s.balok((x + 0.72, 0.5, z + a), (x + 0.45, 2.15, z + a), 0.06, 0.06, (60, 62, 68), LOGAM_G, (0, 0, 1)), s.balok((x + 0.95, 0.05, z + a * 0.7), (x + 0.95, 2.6, z + a * 0.7), 0.09, 0.09, (70, 74, 80), LOGAM_G, (0, 0, 1)), s.kotak(x + 1.0, x + 2.1, 0.06, 0.11, z + a * 0.6 - 0.06, z + a * 0.6 + 0.06, (70, 74, 80), LOGAM_G, sisi="fpkbtu")
        s.kotak(x - 0.40, x + 0.50, 2.13, 2.19, z - 0.55, z + 0.55, (240, 190, 60), sisi="fpkbtu")
        for a in (-0.6, 0.5):
            for b in (-0.52, 0.52):
                s.balok((x + a, 0.24, z + b - 0.08), (x + a, 0.24, z + b + 0.08), 0.44, 0.44, (30, 31, 34))
    s.peti(1.75, 4.6, 1.0, 0.8, 0.95, w[3], 0.12)
    with s.satu():
        for x0, x1, z0, z1 in ((-4.3, 4.3, 2.85, 2.97), (-4.3, 4.3, 6.25, 6.37), (-4.3, -4.18, 2.85, 6.37), (4.18, 4.3, 2.85, 6.37)):
            s.segi([(x0, 0.008, z0), (x1, 0.008, z0), (x1, 0.008, z1), (x0, 0.008, z1)], PLESTER, (240, 196, 60))
    s.papan(0.0, 5.9, 5.85, 3.4, GERBANG[3], nyala=1.2)
    s.orang += [["berdiri", -1.6, 5.4, 60], ["berdiri", 3.3, 4.2, 250], ["layan", -0.2, 6.75, 0]]
    with s.galeri():
        s.meja_kerja(-2.4, 8.4, 1, 1.6, 0.75, layar=2), s.meja_kerja(0.6, 8.4, 1, 1.6, 0.75, layar=1), s.rak_kecil(3.2, 10.7), s.bingkai(-3.1, -1.7, 1.3, 2.4, 10.97, g(29))


# ---------- di luar aula ----------
def jembatan(s):
    """Ruas jembatan 4,5 m (z 0..4,5) selebar 3 m: dek kayu di atas balok putih, pagar kaca, garis cahaya; lewat tengahnya lantai kaca."""
    L_ = 4.5
    k, tx = s.t["kayu"][1], s.t["kayu"][0]
    for a in (-1, 1):
        s.ubin([(min(a * 0.45, a * 1.4), 0, 0), (max(a * 0.45, a * 1.4), 0, 0), (max(a * 0.45, a * 1.4), 0, L_), (min(a * 0.45, a * 1.4), 0, L_)], tx, 1.5, k, 0.75)
        s.balok((a * 1.45, -0.22, 0), (a * 1.45, -0.22, L_), 0.16, 0.50, (236, 238, 240), PLESTER), s.balok((a * 0.45, -0.14, 0), (a * 0.45, -0.14, L_), 0.08, 0.27, (200, 204, 212), LOGAM_G)
        s.balok((a * 1.36, 0.035, 0), (a * 1.36, 0.035, L_), 0.02, 0.02, (255, 206, 140), nyala=3.0)
        s.ke_kaca = True
        s.dua([(a * 1.45, 0.05, 0), (a * 1.45, 0.05, L_), (a * 1.45, 1.05, L_), (a * 1.45, 1.05, 0)], PUTIH, (206, 222, 230))
        s.ke_kaca = False
        s.balok((a * 1.45, 1.08, 0), (a * 1.45, 1.08, L_), 0.07, 0.05, k, tx)
        for z in (0.0, 1.5, 3.0):
            s.balok((a * 1.45, 0, z + 0.02), (a * 1.45, 1.06, z + 0.02), 0.03, 0.06, (200, 204, 212), LOGAM_G, (0, 0, 1))
        for z in (0.75, 2.25, 3.75):
            s.sinar(a * 1.2, 0.35, z, 7, (255, 206, 140), 0.1)
    s.ke_kaca = True
    s.dua([(-0.45, 0.0, 0), (0.45, 0.0, 0), (0.45, 0.0, L_), (-0.45, 0.0, L_)], PUTIH, (190, 214, 226))
    s.ke_kaca = False
    for z in (0.0, 2.25):
        s.balok((-1.45, -0.38, z + 0.06), (1.45, -0.38, z + 0.06), 0.12, 0.16, (236, 238, 240), PLESTER)


def kabin(s):
    """Kabin lift bundar jari-jari 1,45 m, pusat di x 0, z 1,5; pintunya di +z."""
    cz, n = 1.5, 28
    f = lambda a, r: (r * math.sin(a), cz + r * math.cos(a))
    s.bubut(0, cz, [(1.45, -0.16), (1.45, 0.0), (0.001, 0.0)], (236, 226, 208), n, tx=OAK), s.bubut(0, cz, [(0.001, -0.16), (1.45, -0.16)], (200, 204, 210), n, tx=LOGAM)
    s.bubut(0, cz, [(1.45, 2.50), (1.45, 2.72), (0.001, 2.80)], (236, 238, 240), n, tx=PLESTER), s.bubut(0, cz, [(1.1, 2.49), (0.001, 2.49)][::-1], (255, 236, 206), n, nyala=2.2), s.bubut(0, cz, [(1.45, 2.50), (1.1, 2.49)], (236, 238, 240), n, tx=PLESTER)
    s.sinar(0, 2.2, cz, 60, (255, 232, 200), 0.5)
    for i in range(n):
        a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        am = (a0 + a1) / 2
        if abs(math.sin(am)) * 1.42 < 0.85 and (math.cos(am) > 0):
            continue                                              # bukaan pintu
        (x0, z0), (x1, z1) = f(a0, 1.42), f(a1, 1.42)
        s.ke_kaca = True
        s.dua([(x0, 0, z0), (x1, 0, z1), (x1, 2.5, z1), (x0, 2.5, z0)], PUTIH, (206, 222, 230))
        s.ke_kaca = False
        if math.cos(am) < 0.5:
            (u0, v0), (u1, v1) = f(a0, 1.34), f(a1, 1.34)
            s.balok((u0, 0.98, v0), (u1, 0.98, v1), 0.05, 0.05, s.t["kayu"][1], s.t["kayu"][0])
    for a in (-0.66, 0.66, math.pi - 0.9, math.pi + 0.9):
        x, z = f(a, 1.43)
        s.balok((x, 0, z), (x, 2.5, z), 0.06, 0.06, (236, 238, 240), PLESTER, (0, 0, 1))
    x, z = f(0.95, 1.33)
    s.kotak(x - 0.10, x + 0.10, 0.95, 1.55, z - 0.02, z + 0.02, (40, 44, 50), sisi="fpkbtu"), s.segi([(x - 0.08, 1.0, z - 0.024), (x + 0.08, 1.0, z - 0.024), (x + 0.08, 1.5, z - 0.024), (x - 0.08, 1.5, z - 0.024)], bagian(28, 0.02, 0.16, 0.18, 0.98), nyala=1.4)


def poros(s):
    """Ruas poros lift setinggi 3 m: empat rel, dua gelang, pusat di x 0, z 1,5."""
    for a in (math.pi * 0.25, math.pi * 0.75, math.pi * 1.25, math.pi * 1.75):
        x, z = 1.62 * math.sin(a), 1.5 + 1.62 * math.cos(a)
        s.balok((x, 0, z), (x, 3, z), 0.10, 0.10, (236, 238, 240), PLESTER, (0, 0, 1))
    n = 28
    for i in range(n):
        a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        p, q = (1.62 * math.sin(a0), 0.06, 1.5 + 1.62 * math.cos(a0)), (1.62 * math.sin(a1), 0.06, 1.5 + 1.62 * math.cos(a1))
        s.balok(p, q, 0.10, 0.12, (236, 238, 240), PLESTER)
        s.balok((p[0] * 0.965, 0.13, 1.5 + (p[2] - 1.5) * 0.965), (q[0] * 0.965, 0.13, 1.5 + (q[2] - 1.5) * 0.965), 0.02, 0.02, (255, 206, 140), nyala=2.6)
    s.sinar(0, 0.6, 1.5, 24, (255, 206, 140), 0.6)


def kios(s):
    """Anjungan lift di tepi Skyway: dinding kaca bundar, atap putih melayang bertanaman, papan nama. Pusat z 1,5, pintu ke +z."""
    cz, n = 1.5, 32
    f = lambda a, r: (r * math.sin(a), cz + r * math.cos(a))
    s.bubut(0, cz, [(2.35, 0.0), (2.35, 0.10), (1.46, 0.10)], (232, 230, 224), n, tx=TERASO)
    for i in range(n):
        a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        am = (a0 + a1) / 2
        if abs(math.sin(am)) * 1.9 < 1.0 and math.cos(am) > 0:
            continue
        (x0, z0), (x1, z1) = f(a0, 1.9), f(a1, 1.9)
        s.ke_kaca = True
        s.dua([(x0, 0.10, z0), (x1, 0.10, z1), (x1, 2.9, z1), (x0, 2.9, z0)], PUTIH, (206, 222, 230))
        s.ke_kaca = False
        s.balok((x0, 0.14, z0), (x1, 0.14, z1), 0.08, 0.10, (236, 238, 240), PLESTER)
    for a in np.arange(8) * math.pi / 4 + math.pi / 8 * 1.5:
        x, z = f(a, 1.95)
        if z - cz > 0 and abs(x) < 1.0:
            continue
        s.balok((x, 0.1, z), (x, 2.9, z), 0.09, 0.09, s.t["kayu"][1], s.t["kayu"][0], (0, 0, 1))
    s.bubut(0, cz, [(1.5, 2.90), (2.7, 2.94), (2.85, 3.02), (2.75, 3.14), (2.4, 3.18), (0.001, 3.20)], (240, 240, 236), 40, tx=PLESTER), s.bubut(0, cz, [(1.5, 2.895), (1.7, 2.90)], (255, 226, 180), 40, nyala=3.0), s.sinar(0, 2.6, cz, 90, (255, 230, 196), 0.5)
    q = s.r
    for i in range(150):
        a, r = q.uniform(0, 6.28), 2.3 * math.sqrt(q.uniform(0, 1))
        for k in range(3):
            s.daun(r * math.sin(a), 3.16, cz + r * math.cos(a), q.uniform(0, 6.28), q.uniform(0.4, 1.2), 0.34, 0.06, np.array([(150, 190, 104), (190, 196, 120), (206, 130, 110)][i % 3]) * q.uniform(0.6, 1.1))
    s.kotak(-1.35, 1.35, 2.42, 2.90, cz + 1.90, cz + 1.98, (214, 120, 62), PLESTER, sisi="fpkbtu"), s.segi([(1.25, 2.45, cz + 1.985), (-1.25, 2.45, cz + 1.985), (-1.25, 2.87, cz + 1.985), (1.25, 2.87, cz + 1.985)], PAPAN[3], nyala=1.0)
    s.kotak(1.75, 2.45, 0.10, 2.0, cz + 1.55, cz + 1.63, (36, 42, 50), sisi="fpkbt"), s.segi([(2.42, 1.20, cz + 1.635), (1.78, 1.20, cz + 1.635), (1.78, 1.90, cz + 1.635), (2.42, 1.90, cz + 1.635)], g(28), nyala=0.8)


def tabung(s):
    """Lorong sandar 6 m berusuk dari pintu kapal ke lambung kapal: pusat y 1,3, menjulur ke -z."""
    n = 20
    for k in range(8):
        z0, z1 = -0.9 - k * 0.72, -0.9 - (k + 1) * 0.72
        for i in range(n):
            a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
            for (za, ra), (zb, rb) in (((z0, 1.62), (z0 - 0.16, 1.62)), ((z0 - 0.16, 1.62), (z0 - 0.24, 1.44)), ((z0 - 0.24, 1.44), (z1 + 0.08, 1.44)), ((z1 + 0.08, 1.44), (z1, 1.62))):
                s.segi([(ra * math.cos(a0), 1.3 + ra * math.sin(a0), za), (ra * math.cos(a1), 1.3 + ra * math.sin(a1), za), (rb * math.cos(a1), 1.3 + rb * math.sin(a1), zb), (rb * math.cos(a0), 1.3 + rb * math.sin(a0), zb)], PLESTER if ra == rb == 1.62 else HITAM, (236, 238, 240) if ra == rb == 1.62 else (150, 154, 162))
    for a in (0.8, 2.3, 3.9, 5.5):
        s.balok((1.68 * math.cos(a), 1.3 + 1.68 * math.sin(a), -0.9), (1.68 * math.cos(a), 1.3 + 1.68 * math.sin(a), -6.7), 0.09, 0.09, (214, 120, 62), PLESTER)
    s.sinar(0, 3.6, -3.0, 60, (255, 240, 220), 0.5), s.sinar(3.0, 0.0, -3.0, 40, (200, 220, 255), 0.5)


def sumur(s):
    """Ruas 3,5 m tabung lift yang menembus tanah dan pelat: dinding beton dilihat dari dalam, gelang cahaya."""
    n = 28
    s.ke_halus = True
    for i in range(n):
        a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        f = lambda a, y: (1.76 * math.sin(a), y, 1.5 + 1.76 * math.cos(a))
        s.ubin([f(a1, 0), f(a0, 0), f(a0, 3.5), f(a1, 3.5)], BETON, 1.5, (236, 232, 224), 0.6)
    s.ke_halus = False
    for i in range(n):
        a0, a1 = i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n
        s.balok((1.72 * math.sin(a0), 1.75, 1.5 + 1.72 * math.cos(a0)), (1.72 * math.sin(a1), 1.75, 1.5 + 1.72 * math.cos(a1)), 0.04, 0.10, (255, 206, 140), nyala=3.0)
    s.sinar(0, 1.75, 1.5, 60, (255, 214, 160), 0.8)


def ujung(s):
    """Dinding penutup di kedua ujung aula, tegak di x 0 dan bermuka dua: kisi kayu, pintu dek tertutup, poster."""
    with s.satu():
        for j in range(10):
            y0, y1 = H * j / 10, H * (j + 1) / 10
            z0, z1 = s.miring(y0), s.miring(y1)
            for x, sg in ((-0.06, -1), (0.06, 1)):
                p = [(x, y0, DZ), (x, y0, z0), (x, y1, z1), (x, y1, DZ)]
                tx, c = (BILAH, (255, 250, 244)) if y0 > 3.0 else (PLESTER, (244, 243, 240))
                s.ubin(p if sg < 0 else [p[1], p[0], p[3], p[2]], tx, 1.5, c, 0.8)
        for x, sg in ((-0.07, -1), (0.07, 1)):
            for z0, z1, c in ((6.2, 7.45, (196, 202, 210)), (7.45, 8.7, (196, 202, 210))):
                p = [(x, 0.03, z1), (x, 0.03, z0), (x, 2.5, z0), (x, 2.5, z1)]
                s.segi(p if sg < 0 else [p[1], p[0], p[3], p[2]], LOGAM, c, bagi=0.8)
            for a in ((6.05, 6.2, 0, 2.65), (8.7, 8.85, 0, 2.65), (6.05, 8.85, 2.5, 2.65), (7.43, 7.47, 0, 2.5)):
                s.kotak(min(x, x + sg * 0.06), max(x, x + sg * 0.06), a[2], a[3], a[0], a[1], (214, 120, 62) if a[1] - a[0] > 0.1 else (60, 64, 70), PLESTER, sisi="fpkbtu")
            p = [(x + sg * 0.005, 1.2, 4.9), (x + sg * 0.005, 1.2, 3.5), (x + sg * 0.005, 2.6, 3.5), (x + sg * 0.005, 2.6, 4.9)]
            s.segi(p if sg < 0 else [p[1], p[0], p[3], p[2]], g(25))
            s.garis(0, 0.001, 3.05, 0) if False else None
    for sg in (-1, 1):
        for z in (0.5, 5.0, 9.0):
            s.sinar(sg * 3.5, 7.0, z, 520, s.t["lampu"], 0.8), s.sinar(sg * 2.5, 2.6, z, 60, s.t["lampu"], 0.5)


def bengkel(s):
    """Ruang kerja kecil 6 x 6 m tanpa jendela, pintunya di tengah sisi z 0. Lihat docs/app/SPOILER-rahasia.md."""
    X, D, T = 3.0, 6.0, 2.85
    k, tx, q = s.t["kayu"][1], s.t["kayu"][0], s.r
    hg = (255, 206, 150)
    s.ke_kilap = 0.12
    s.ubin([(-X, 0, 0), (X, 0, 0), (X, 0, D), (-X, 0, D)], WALNUT, 1.5, (255, 240, 226), 0.5)
    s.ke_kilap = 0.0
    w = (226, 206, 176)
    s.ubin([(-X, 0, D), (X, 0, D), (X, T, D), (-X, T, D)], PLESTER, 1.5, w, 0.4), s.ubin([(-X, 0, 0), (-X, 0, D), (-X, T, D), (-X, T, 0)], PLESTER, 1.5, w, 0.4), s.ubin([(X, 0, D), (X, 0, 0), (X, T, 0), (X, T, D)], PLESTER, 1.5, w, 0.4)
    for a, b, y0 in ((X, 0.5, 0), (-0.5, -X, 0), (0.5, -0.5, 2.1)):
        s.ubin([(a, y0, 0), (b, y0, 0), (b, T, 0), (a, T, 0)], PLESTER, 1.5, w, 0.4)
    s.ubin([(-X, T, D), (X, T, D), (X, T, 0), (-X, T, 0)], OAK, 1.5, (214, 196, 170), 0.5)
    for z in (1.0, 2.6, 4.2, 5.6):
        s.kotak(-X, X, T - 0.16, T, z - 0.07, z + 0.07, (150, 118, 86), OAK, sisi="fpu", bagi=0.7)
    for a in ((-X, -0.62), (0.62, X)):
        s.kotak(a[0], a[1], 0, 0.12, 0.0, 0.02, (110, 80, 58), OAK, sisi="pt")
    s.kotak(-X, X, 0, 0.12, D - 0.02, D, (110, 80, 58), OAK, sisi="ft")
    for a, b in ((-0.62, -0.5), (0.5, 0.62)):                      # kusen; yang kanan memuat tanda tinggi badan
        s.kotak(a, b, 0, 2.2, -0.02, 0.05, (150, 118, 86), OAK, sisi="pkb", bagi=0.5)
    s.kotak(-0.62, 0.62, 2.1, 2.2, -0.02, 0.05, (150, 118, 86), OAK, sisi="pu")
    s.segi([(0.86, 0.72, 0.03), (0.64, 0.72, 0.03), (0.64, 1.60, 0.03), (0.86, 1.60, 0.03)], bagian(37, 0, 0, 0.25, 1), bagi=0.3)
    s.kotak(-0.48, 0.48, 0.02, 2.08, -0.05, -0.01, (64, 112, 108), PLESTER, sisi="p", bagi=0.5), s.kotak(0.34, 0.40, 1.0, 1.05, -0.01, 0.05, (206, 176, 110), LOGAM, sisi="pkbtu")
    with s.satu():                                                 # meja kerja sepanjang dinding belakang
        s.ke_kilap = 0.15
        s.kotak(-2.9, 1.5, 0.84, 0.90, 5.2, 5.98, (170, 128, 88), OAK, sisi="fkbtu", bagi=0.5)
        s.ke_kilap = 0.0
        for x in (-2.8, -0.9, 1.4):
            s.kotak(x - 0.05, x + 0.05, 0, 0.84, 5.28, 5.38, (120, 88, 60), OAK, sisi="fpkb")
        s.kotak(-2.8, 1.4, 0.22, 0.26, 5.35, 5.95, (140, 104, 72), OAK, sisi="ft", bagi=0.7)
        for i in range(9):
            x = -2.6 + i * 0.45
            h = q.uniform(0.16, 0.34)
            s.kotak(x - 0.16, x + 0.16, 0.26, 0.26 + h, 5.45, 5.85, [(196, 104, 62), (64, 110, 118), (206, 176, 92), (150, 130, 110)][i % 4], PLESTER, sisi="fkbt")
    s.bingkai(-0.55, 0.75, 1.15, 2.45, D, g(38), c=(90, 66, 48)), s.bingkai(-2.75, -0.85, 1.20, 2.35, D, bagian(37, 0.26, 0.0, 1, 1), c=(90, 66, 48))
    with s.satu():                                                 # benda setengah jadi
        for i, x in enumerate((-2.55, -2.3, -2.05)):               # patung penerbang kecil: tanah liat, putih, setengah dicat
            c = [(196, 150, 116), (240, 238, 232), (240, 238, 232)][i]
            s.bubut(x, 5.62, [(0.045, 0.90), (0.05, 0.94), (0.045, 1.00), (0.03, 1.015)], c, 12), s.bubut(x, 5.62, [(0.02, 1.01), (0.045, 1.03), (0.05, 1.06), (0.035, 1.09), (0.001, 1.10)], c, 12)
            for a in (-0.055, 0.055):
                s.balok((x + a * 0.8, 0.985, 5.62), (x + a * 1.5, 1.03 if a > 0 else 0.94, 5.60), 0.018, 0.018, c)
            if i == 2:
                s.kotak(x - 0.028, x + 0.028, 1.04, 1.075, 5.565, 5.575, (230, 160, 60), sisi="fkbtu"), s.kotak(x - 0.02, x + 0.02, 0.965, 0.985, 5.565, 5.575, (214, 120, 62), sisi="fkbtu")
        for i, c in enumerate(((214, 120, 62), (240, 238, 232), (64, 110, 118), (230, 180, 70))):
            s.bubut(-1.78 + i * 0.09, 5.72 - 0.05 * (i % 2), [(0.03, 0.90), (0.03, 0.96), (0.026, 0.96), (0.001, 0.95)], c, 10)
        s.bubut(-1.45, 5.55, [(0.17, 0.90), (0.19, 0.94), (0.19, 0.99), (0.12, 1.03), (0.001, 1.04)], (232, 234, 236), 22, tx=PLESTER)      # badan robot penyapu, telinganya masih tergeletak
        for a in (0.0, 0.16):
            s.dua([(-1.18 + a, 0.905, 5.42), (-1.08 + a, 0.905, 5.44), (-1.12 + a, 0.91, 5.56), (-1.13 + a, 0.91, 5.56)], PUTIH, (232, 150, 140))
        for i in range(6):
            s.bubut(-1.56 + i * 0.045, 5.28 + 0.03 * (i % 2), [(0.008, 0.90), (0.008, 0.91), (0.001, 0.912)], (206, 176, 110), 6)
        s.bubut(-0.62, 5.62, [(0.07, 0.90), (0.12, 0.93), (0.12, 0.98), (0.07, 1.02), (0.05, 1.03), (0.075, 1.07), (0.07, 1.12), (0.001, 1.15)], (250, 206, 60), 18), s.kotak(-0.63, -0.61, 1.07, 1.085, 5.50, 5.55, (236, 120, 40), sisi="fkbtu")
        s.bubut(0.98, 5.60, [(0.085, 0.90), (0.09, 0.92), (0.09, 1.10), (0.07, 1.13), (0.07, 1.16), (0.001, 1.165)], (210, 226, 220), 18, nyala=0.25)      # stoples kunang-kunang
        for i in range(16):
            a, r = q.uniform(0, 6.28), q.uniform(0.02, 0.10)
            y = q.uniform(0.95, 1.30)
            s.bubut(0.98 + r * math.sin(a), 5.60 + r * math.cos(a), [(0.001, y - 0.007), (0.007, y), (0.001, y + 0.007)], (255, 236, 130), 6, nyala=6.0)
        s.sinar(0.98, 1.10, 5.45, 5, (255, 232, 130), 0.06)
        for i in range(7):                                         # alat di meja
            s.balok((0.2 + i * 0.06, 0.905, 5.34), (0.22 + i * 0.06, 0.905, 5.34 + 0.12 + 0.03 * (i % 3)), 0.012, 0.012, [(206, 110, 70), (190, 194, 200), (230, 190, 80)][i % 3])
        s.bubut(-0.05, 5.80, [(0.09, 0.90), (0.09, 0.915), (0.012, 0.92), (0.012, 1.30)], (64, 112, 108), 16), s.balok((-0.05, 1.30, 5.80), (-0.22, 1.42, 5.56), 0.016, 0.016, (64, 112, 108)), s.bubut(-0.24, 5.54, [(0.10, 1.33), (0.05, 1.45), (0.001, 1.46)], (64, 112, 108), 16), s.bubut(-0.24, 5.54, [(0.001, 1.335), (0.095, 1.332)], (255, 232, 196), 14, nyala=3.5)
        s.sinar(-0.24, 1.28, 5.52, 22, hg, 0.08)
    with s.satu():                                                 # papan sambungan telepon di dinding kiri
        s.kotak(-X, -X + 0.34, 0.72, 2.05, 1.7, 3.3, (120, 86, 60), WALNUT, sisi="fpbt", bagi=0.5)
        x = -X + 0.345
        s.segi([(x, 0.95, 1.75), (x, 0.95, 3.25), (x, 2.0, 3.25), (x, 2.0, 1.75)], g(59), (255, 246, 230), bagi=0.5)
        s.kotak(-X, -X + 0.62, 0.70, 0.76, 1.66, 3.34, (150, 110, 78), OAK, sisi="fpbtu", bagi=0.5), s.kotak(-X, -X + 0.5, 0.0, 0.70, 1.75, 1.83, (120, 88, 60), OAK, sisi="fpb"), s.kotak(-X, -X + 0.5, 0.0, 0.70, 3.17, 3.25, (120, 88, 60), OAK, sisi="fpb")
        for i in range(11):                                        # kabel sambungan menjuntai
            z0, z1 = 1.9 + q.uniform(0, 1.2), 1.9 + q.uniform(0, 1.2)
            y0, y1 = q.uniform(1.2, 1.75), q.uniform(1.2, 1.75)
            c = [(206, 70, 50), (64, 110, 118), (230, 190, 80), (230, 228, 220)][i % 4]
            p = [np.array([x + 0.01 + 0.10 * math.sin(math.pi * t), y0 * (1 - t) + y1 * t - 0.36 * math.sin(math.pi * t), z0 * (1 - t) + z1 * t]) for t in np.linspace(0, 1, 9)]
            for a, b in zip(p[:-1], p[1:]):
                s.balok(a, b, 0.010, 0.010, c)
        s.bubut(-X + 0.42, 2.5, [(0.05, 0.76), (0.05, 0.80), (0.02, 0.82)], (30, 30, 34), 12), s.balok((-X + 0.42, 0.86, 2.38), (-X + 0.42, 0.86, 2.62), 0.035, 0.03, (30, 30, 34))
        s.sinar(-X + 1.1, 2.1, 2.5, 46, hg, 0.15)
    s.kursi_kafe(-1.95, 2.5, -math.pi / 2)
    with s.satu():                                                 # rak kaleng dan gulungan kain balon di kanan
        for y in (0.5, 1.0, 1.5, 2.0):
            s.kotak(X - 0.34, X, y, y + 0.03, 3.3, 5.0, (150, 110, 78), OAK, sisi="fpktu", bagi=0.6)
        for z in (3.3, 4.97):
            s.kotak(X - 0.34, X, 0, 2.3, z, z + 0.03, (150, 110, 78), OAK, sisi="fpkt", bagi=0.6)
        for j, y in enumerate((0.53, 1.03, 1.53)):
            for i in range(13):
                if q.random() < 0.2:
                    continue
                c = [(150, 200, 214), (206, 110, 70), (96, 120, 160), (230, 230, 224), (240, 200, 90), (110, 80, 64)][(i + j * 2) % 6]
                s.bubut(X - 0.18 + q.uniform(-0.03, 0.03), 3.42 + i * 0.12, [(0.032, y), (0.035, y + 0.01), (0.035, y + 0.11), (0.028, y + 0.12), (0.001, y + 0.12)], c, 10, tx=LOGAM)
        for i in range(5):
            s.ke_lunak = False
            s.balok((X - 0.25 - 0.10 * (i % 2), 0.12 + 0.19 * (i // 2), 3.45), (X - 0.25 - 0.10 * (i % 2), 0.12 + 0.19 * (i // 2), 4.85), 0.17, 0.17, [(214, 80, 50), (240, 200, 90), (64, 130, 140)][i % 3], KAIN2)
    s.meja_kecil(1.9, 2.0)
    s.sofa(1.5, 0.75 + 0.1, 1.5, 0.0, (120, 92, 74), 2) if False else None
    with s.satu():                                                 # gantungan baju: kait pakaian terbangnya kosong
        s.kotak(-2.6, -1.3, 1.70, 1.82, 0.02, 0.05, (150, 110, 78), OAK, sisi="pkbtu")
        for i in range(4):
            x = -2.45 + i * 0.33
            s.balok((x, 1.74, 0.05), (x, 1.78, 0.14), 0.02, 0.02, (206, 176, 110), LOGAM)
        s.bantal(-2.60, -2.28, 0.95, 1.72, 0.06, 0.20, 0.05, (196, 130, 70), KAIN), s.bantal(-1.90, -1.72, 1.44, 1.70, 0.06, 0.14, 0.03, (64, 110, 118), KAIN)
    for i, c in enumerate(((150, 74, 54), (222, 204, 170), (64, 104, 108), (222, 204, 170), (190, 140, 80), (222, 204, 170), (64, 104, 108), (222, 204, 170), (150, 74, 54))):      # tikar tenun bergaris
        s.ubin([(-1.05, 0.012, 1.45 + i * 0.27), (1.15, 0.012, 1.45 + i * 0.27), (1.15, 0.012, 1.72 + i * 0.27), (-1.05, 0.012, 1.72 + i * 0.27)], KAIN2, 1.1, c, 0.55)
    for i in range(14):                                            # pesawat kertas menggantung
        x, z, y = q.uniform(-2.0, 2.2), q.uniform(1.2, 4.9), q.uniform(1.95, 2.5)
        a = q.uniform(0, 6.28)
        d, e = np.array([math.sin(a), 0.06, math.cos(a)]) * 0.15, np.array([math.cos(a), 0, -math.sin(a)]) * 0.07
        o = np.array([x, y, z])
        with s.satu():
            for sg in (-1, 1):
                s.dua([o + d, o - d, o - d + e * sg + [0, 0.02, 0], o - d + e * sg + [0, 0.02, 0]], PLESTER, (250, 248, 240)), s.dua([o + d, o - d, o - d - [0, 0.04, 0], o - d * 0.8 - [0, 0.04, 0]], PLESTER, (236, 232, 222))
            s.balok(o, o + [0, T - y, 0], 0.003, 0.003, (230, 230, 230), PUTIH, (0, 0, 1))
    s.gantung(0.1, 2.15, 2.7, (64, 112, 108), 95, 0.26)
    s.sinar(0.1, 2.0, 2.7, 100, hg, 0.25), s.sinar(1.7, 2.0, 1.6, 50, hg, 0.2), s.sinar(0.9, 2.0, 0.9, 20, hg, 0.15)


@benda
def meja_kecil(s, x, z):
    """Meja bundar: perekam pita, foto berbingkai, cangkir."""
    s.bubut(x, z, [(0.20, 0), (0.19, 0.03), (0.03, 0.05), (0.03, 0.66)], (120, 88, 60), 16, tx=OAK), s.bubut(x, z, [(0.44, 0.66), (0.45, 0.68), (0.43, 0.70), (0.001, 0.70)], (176, 132, 92), 28, tx=OAK)
    s.bantal(x - 0.20, x + 0.16, 0.70, 0.80, z - 0.14, z + 0.12, 0.02, (58, 62, 70), PLESTER)
    for a in (-0.10, 0.06):
        s.bubut(x + a, z + 0.01, [(0.065, 0.80), (0.065, 0.815), (0.012, 0.816), (0.012, 0.83), (0.001, 0.83)], (214, 206, 190), 16)
    s.kotak(x - 0.17, x + 0.13, 0.80, 0.806, z - 0.12, z - 0.08, (206, 176, 110), LOGAM, sisi="fpkbt"), s.kotak(x + 0.09, x + 0.115, 0.806, 0.818, z - 0.112, z - 0.088, (230, 60, 40), sisi="fpkbt", nyala=3.0)
    s.kotak(x - 0.10, x + 0.22, 0.70, 0.90, z + 0.24, z + 0.27, (150, 110, 78), OAK, sisi="fpkbt"), s.segi([(x - 0.085, 0.715, z + 0.238), (x + 0.205, 0.715, z + 0.238), (x + 0.205, 0.885, z + 0.238), (x - 0.085, 0.885, z + 0.238)], bagian(39, 0.03, 0.03, 0.97, 0.47))
    s.bubut(x + 0.28, z - 0.10, [(0.035, 0.70), (0.042, 0.78), (0.038, 0.78), (0.001, 0.765)], (236, 230, 216), 14)
    s.kursi_kafe(x - 0.05, z + 0.78, math.pi)


Dek.meja_kecil = meja_kecil


# ---------- panggang ----------
def buat(nama):
    G.T.H = H
    s = Dek(nama)
    if nama in LAIN:
        globals()[nama](s)
    else:
        if nama == "ujung":
            ujung(s)
            return s
        tg = nama.startswith("tangga")
        s.kulit_dek(nama != "panjat", (PAPAN[2 if nama[-1] == "4" else 3], NAMA[int(nama[-1]) - 1]) if tg else (PAPAN[2], NAMA[2]) if nama == "lab" else None, ((-LX, -4.35), (-3.2, LX)) if tg else None, nama == "tangga1")
        if nama != "kosong":
            globals()[nama.rstrip("1234")](s)
    return s


def halang(s):
    """Kotak penahan langkah per lantai: [lantai, x0, x1, z0, z1] dari segi yang setinggi lutut sampai bahu. Kaca dan pagar dijaga daerah langkah di dek_skyway.gd."""
    P = np.array(s.P)[~np.array(s.lunak, bool)]
    a, b = np.meshgrid(np.linspace(0, 1, 16), np.linspace(0, 1, 16))
    a, b = a.ravel()[:, None], b.ravel()[:, None]
    q = ((P[:, 0][:, None] * (1 - a) + P[:, 1][:, None] * a) * (1 - b) + (P[:, 3][:, None] * (1 - a) + P[:, 2][:, None] * a) * b).reshape(-1, 3)
    R = []
    for lt, y0 in ((0, 0.0), (1, MZ)):
        p = q[(q[:, 1] > y0 + 0.25) & (q[:, 1] < y0 + 1.70)]
        M = np.zeros((125, 100), bool)
        ix, iz = np.floor((p[:, 0] + 5.0) * 10).astype(int), np.floor((p[:, 2] + 1.0) * 10).astype(int)
        m = (ix >= 0) & (ix < 100) & (iz >= 13) & (iz < 119)
        M[iz[m], ix[m]] = True
        while M.any():
            z, x = np.argwhere(M)[0]
            x1 = x
            while x1 < 100 and M[z, x1]:
                x1 += 1
            z1 = z
            while z1 < 125 and M[z1, x:x1].all():
                z1 += 1
            M[z:z1, x:x1] = False
            R.append([lt, *(round(float(v), 2) for v in (x / 10 - 5, x1 / 10 - 5, z / 10 - 1, z1 / 10 - 1))])
    return R


SKALA, TANDA = 0.38, 1


def panggang(nama):
    s = buat(nama)
    P, U, N = np.array(s.P), np.array(s.U), np.array(s.N)
    C = np.repeat(np.array(s.C)[:, None], 4, 1)
    sel = np.floor(U[:, 0, 0] * 8 + 1e-6) + 8 * np.floor(U[:, 2, 1] * 8 + 1e-6)
    C = C * np.where(sel == 33, 2.3, np.where(sel == 3, 2.0, 1.0))[:, None, None]      # daun dan batang di dalam ruangan jangan sampai hitam
    kc, kl, halus = np.array(s.kaca, bool), np.array(s.kilap), np.array(s.halus, bool)
    Gr = np.array(s.gr)
    hal = halang(s) if nama not in LAIN[:-1] and nama != "kosong" else []
    u = np.concatenate([np.flatnonzero(~kc), np.flatnonzero(kc)])
    P, U, C, N, kc, kl, halus, Gr = P[u], U[u], C[u], N[u], kc[u], kl[u], halus[u], Gr[u]
    n = len(P)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    me = bpy.data.meshes.new("ruas")
    nq = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0])        # muka digeser 1 mm ke luar supaya dua sisi yang berimpit tidak saling menggelapkan
    Pb = P - (nq / (np.linalg.norm(nq, axis=1)[:, None] + 1e-12) * 0.001)[:, None] * TANDA
    me.from_pydata(Pb.reshape(-1, 3)[:, [0, 2, 1]].tolist(), [], np.arange(4 * n).reshape(-1, 4).tolist())
    me.color_attributes.new("dasar", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate([np.clip(C * 0.72, 0, 1), np.ones((n, 4, 1))], 2).astype(np.float32).ravel())
    k = me.color_attributes.new("panggang", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = k
    ob = bpy.data.objects.new("ruas", me)
    sc.collection.objects.link(ob)
    for i in range(2):
        m = bpy.data.materials.new("m%d" % i)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 1.0, 0.0
        q = m.node_tree.nodes.new("ShaderNodeVertexColor")
        q.layer_name = "dasar"
        m.node_tree.links.new(q.outputs[0], b.inputs["Base Color"])
        if i:
            b.inputs["Alpha"].default_value = 0.05
        me.materials.append(m)
    me.polygons.foreach_set("material_index", kc.astype(np.int32))
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1.0, 0.95, 0.88, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.03 if nama == "bengkel" else 0.62 if nama in LAIN else 0.06
    if nama not in LAIN:                                          # aula diteruskan ke kedua sisi: bidang pemantul di x +-13,5 dan lampu tetangga
        def bidang(p, a):
            q = bpy.data.meshes.new("b")
            q.from_pydata(p, [], [(0, 1, 2, 3)])
            m = bpy.data.materials.new("b")
            m.use_nodes = True
            b = m.node_tree.nodes["Principled BSDF"]
            b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (a, a, a, 1), 1.0
            q.materials.append(m)
            sc.collection.objects.link(bpy.data.objects.new("b", q))
        X = 13.5
        for p, a in (([(-X, -MIR, H + 0.03), (X, -MIR, H + 0.03), (X, DZ + 0.1, H + 0.03), (-X, DZ + 0.1, H + 0.03)], 0.6), ([(-X, DZ + 0.03, 0), (X, DZ + 0.03, 0), (X, DZ + 0.03, H), (-X, DZ + 0.03, H)], 0.5), ([(-X, 0, -0.03), (X, 0, -0.03), (X, DZ + 0.1, -0.03), (-X, DZ + 0.1, -0.03)], 0.45),
                     ([(-X, -6, 0), (-X, DZ, 0), (-X, DZ, H), (-X, -6, H)], 0.35), ([(X, -6, 0), (X, DZ, 0), (X, DZ, H), (X, -6, H)], 0.35)):
            bidang(p, a)
        if nama != "panjat":
            for a in (-1, 1):
                bidang([(a * 4.52, MF, MZ - 0.17), (a * X, MF, MZ - 0.17), (a * X, DZ, MZ - 0.17), (a * 4.52, DZ, MZ - 0.17)], 0.5)
    besar = [q for q in s.lampu if q[3] > 100 and nama not in LAIN]
    for dx in (-9, 0, 9) if nama not in LAIN else (0,):
        for x, y, z, watt, c, r in (s.lampu if dx == 0 else besar):
            l = bpy.data.lights.new("l", "POINT")
            l.energy, l.color, l.shadow_soft_size = watt, tuple(G.c3(c)), r
            o = bpy.data.objects.new("l", l)
            o.location = (x + dx, z, y)
            sc.collection.objects.link(o)
    sc.render.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.max_bounces = "CYCLES", "CPU", int(os.environ.get("SAMPEL", 256)), 4
    sc.render.bake.target = "VERTEX_COLORS"
    sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True
    sc.render.bake.use_pass_color = False
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.bake(type="DIFFUSE")
    z = np.empty(n * 16, np.float32)
    me.color_attributes["panggang"].data.foreach_get("color", z)
    z = z.reshape(n, 4, 4)[..., :3].astype(float)
    nm = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0])
    luas = np.linalg.norm(nm, axis=1)
    nm = np.repeat(np.round(nm / (luas[:, None] + 1e-12), 1)[:, None] * ~halus[:, None, None], 4, 1).reshape(-1, 3)
    _, kb = np.unique(np.concatenate([np.round(P.reshape(-1, 3), 3), nm], 1), axis=0, return_inverse=True)
    kb = kb.ravel()
    z = (np.stack([np.bincount(kb, z[..., i].ravel()) for i in range(3)], 1) / np.bincount(kb)[:, None])[kb].reshape(n, 4, 3)
    z = np.maximum(np.where(luas[:, None, None] < 0.02, 0.6 * z + 0.4 * z.mean(1, keepdims=True), z), 0.28 * z.max(1, keepdims=True))
    q = P.reshape(-1, 3)
    lt = np.median(z[(nm.reshape(n, 4, 3)[:, 0, 1] < -0.9) & (P[:, :, 1].max(1) < 0.02) & (P[:, :, 1].min(1) > -0.02)].mean(2)) * SKALA if nama not in LAIN else 0
    ks = "/tmp/gd/dek_kosong.npz"
    if nama not in LAIN:                                          # tepi ruas memakai cahaya ruas kosong supaya sambungannya tidak terlihat
        zf = z.reshape(-1, 3)
        tepi = (Gr.repeat(4) < 0) & (np.abs(np.abs(q[:, 0]) - LX) < 1.6)
        kunci = [(round(a[0], 2), round(a[1], 2), round(a[2], 2), *b) for a, b in zip(q[tepi], nm[tepi])]
        if nama == "kosong":
            np.savez(ks, k=np.array(kunci), v=zf[tepi])
            return
        d = np.load(ks)
        dsr = {tuple(a): b for a, b in zip(d["k"].tolist(), d["v"])}
        for i, kk in zip(np.flatnonzero(tepi), kunci):
            b = dsr.get(tuple(float(v) for v in kk))
            if b is not None:
                t = min((LX - abs(q[i, 0])) / 1.5, 1)
                t = t * t * (3 - 2 * t)
                zf[i] = zf[i] * t + b * (1 - t)
    z = z * SKALA
    ny = N[:, None, None]
    A_ = C * np.where(ny > 0, ny, z)
    B_ = np.zeros((n, 4, 4))
    B_[..., 0], B_[..., 1], B_[..., 2] = kl[:, None], np.clip(ny[..., 0], 0, 1), 0.5
    a8, b8 = (np.sqrt(np.clip(A_ / 4.0, 0, 1)) * 255 + 0.5).astype(np.uint8), np.round(np.clip(B_, 0, 1) * 255).astype(np.uint8)
    pos = np.stack([P[..., 0], P[..., 1], -P[..., 2]], -1)
    k = np.concatenate([np.round(pos.reshape(-1, 3), 4), np.round(U.reshape(-1, 2), 5), a8.reshape(-1, 3) // 3, b8.reshape(-1, 4)], 1)
    _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    t = np.arange(4 * n).reshape(-1, 4)
    t = np.stack([t[:, [0, 2, 1]], t[:, [0, 3, 2]]], 1).reshape(-1, 3)
    og = [[o[0], o[1], o[2], o[3], o[4] if len(o) > 4 else 0, o[5] if len(o) > 5 else 0.0] for o in s.orang]
    np.savez_compressed(f"/tmp/gd/dek.{nama}.npz", v=pos.reshape(-1, 3)[i], uv=U.reshape(-1, 2)[i], a=a8.reshape(-1, 3)[i], b=b8.reshape(-1, 4)[i], f=inv.ravel()[t], kaca=int((~kc).sum()) * 6, halang=json.dumps(hal), orang=json.dumps(og))
    print(nama, "titik", len(i), "segitiga", 2 * n, "kaca", 2 * int(kc.sum()), "terang lantai %.3f" % lt, "orang", len(og), "halang", len(hal), flush=True)


def kemas(folder):
    J, o, isi = [], 0, []
    for nama in RUAS + LAIN:
        q = np.load(f"/tmp/gd/dek.{nama}.npz")
        J.append({"nama": nama, "o": o, "v": len(q["v"]), "i": int(q["f"].size), "kaca": int(q["kaca"]), "halang": json.loads(str(q["halang"])), "orang": json.loads(str(q["orang"]))})
        for x in ((np.round(q["v"] * 4096) / 4096).astype("<f4"), (np.round(q["uv"] * 16384) / 16384).astype("<f4"), np.pad(q["a"], ((0, 0), (0, 1)), constant_values=255), q["b"], q["f"].ravel().astype("<i4")):
            b = np.ascontiguousarray(x).tobytes()
            isi.append(b)
            o += len(b)
    open(os.path.join(folder, "Dek.bin"), "wb").write(gzip.compress(b"".join(isi), 9, mtime=0))
    json.dump({"besar": o, "petak": J}, open(os.path.join(folder, "Dek.json"), "w"), separators=(",", ":"))
    print("byte", o, os.path.getsize(os.path.join(folder, "Dek.bin")))


def foto(keluar, daftar, kam=None):
    """Ruas berjajar di sumbu x, memakai cahaya panggangnya."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    im = bpy.data.images.load("/tmp/gd/T_Dek.png")
    M = []
    for i in range(2):
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out, em, tx, vc, mx = [nt.nodes.new("ShaderNode" + q) for q in ("OutputMaterial", "Emission", "TexImage", "VertexColor", "VectorMath")]
        tx.image, vc.layer_name, mx.operation = im, "A", "MULTIPLY"
        nt.links.new(tx.outputs[0], mx.inputs[0]), nt.links.new(vc.outputs[0], mx.inputs[1]), nt.links.new(mx.outputs[0], em.inputs[0])
        if i:
            tr, ms = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
            ms.inputs[0].default_value = 0.08
            nt.links.new(tr.outputs[0], ms.inputs[1]), nt.links.new(em.outputs[0], ms.inputs[2]), nt.links.new(ms.outputs[0], out.inputs[0])
        else:
            nt.links.new(em.outputs[0], out.inputs[0])
        M.append(m)
    for j, nama in enumerate(daftar):
        q = np.load(f"/tmp/gd/dek.{nama}.npz")
        v, f = q["v"].astype(float), q["f"]
        me = bpy.data.meshes.new(nama)
        me.from_pydata(np.stack([v[:, 0] + (j - (len(daftar) - 1) / 2) * 9, -v[:, 2], v[:, 1]], 1).tolist(), [], f.tolist())
        a = (q["a"] / 255.0) ** 2 * 4
        c = me.color_attributes.new("A", "FLOAT_COLOR", "POINT")
        c.data.foreach_set("color", np.concatenate([a, np.ones((len(a), 1))], 1).astype(np.float32).ravel())
        uv = me.uv_layers.new()
        w = q["uv"][f.ravel()].astype(float).copy()
        w[:, 1] = 1 - w[:, 1]
        uv.data.foreach_set("uv", w.astype(np.float32).ravel())
        for m in M:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", (np.arange(len(f)) * 3 >= int(q["kaca"])).astype(np.int32))
        sc.collection.objects.link(bpy.data.objects.new(nama, me))
    import mathutils
    kam = kam or [0.0, 1.7, 1.2, 0.3, 2.6, 8.0]
    c = bpy.data.cameras.new("c")
    c.lens_unit, c.angle = "FOV", math.radians(95)
    co = bpy.data.objects.new("c", c)
    a, b = mathutils.Vector((kam[0], kam[2], kam[1])), mathutils.Vector((kam[3], kam[5], kam[4]))
    co.location, co.rotation_euler = a, (b - a).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(co)
    sc.camera = co
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    sc.render.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = "CYCLES", "CPU", 8, 0, 16
    sc.cycles.use_denoising = False
    sc.render.resolution_x, sc.render.resolution_y = 960, 600
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = keluar
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "panggang":
        for n_ in a[1].split(",") if len(a) > 1 else ["kosong"] + RUAS + LAIN:
            panggang(n_)
    elif a[0] == "kemas":
        kemas(a[1])
    else:
        foto(a[1], a[2].split(","), [float(v) for v in a[3:9]] if len(a) > 8 else None)
