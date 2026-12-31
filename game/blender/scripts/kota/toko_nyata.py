"""Isi toko sebagai benda sungguhan di balik kaca (kota_dekat.gd memasangnya di toko yang dekat), jadi benar dilihat dari depan maupun dari samping.

python toko_nyata.py folder_aset [nomor,...]      lalu: python toko_nyata.py ruang T_Ruang.webp
nomor 0..10 = urutan TOKO, sama dengan lapis 12..22 di T_Ruang

Kerangka: x = lebar (-2,1..2,1), y = atas (0..3,24), z = ke dalam ruangan (0 = muka toko, kaca di 0,13). Tiap titik membawa dua cahaya hasil Cycles:
lampu toko dan cahaya siang dari kaca. Pintu yang menjorok ke dalam memakan z < 1,0, jadi barang tinggi mulai di z 1,1; etalase dipasang terpisah di sisi kaca.
"""
import json
import math
import os
import sys

import bpy
import numpy as np

W, H, D = 4.2, 3.24, 6.0
LEMBAR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/kota/T_Toko.webp"))
TOKO = ["makan", "roti", "pangan", "buku", "apotek", "perkakas", "busana", "bunga", "cukur", "cuci", "layanan"]
PUTIH = (11.3, 10.3, 11.7, 10.7)
KAYU, UBIN, PLESTER, PLAFON = (0, 12, 4, 16), (4, 12, 8, 16), (8, 12, 12, 16), (12, 12, 16, 16)
MENU, LAYAR, HARGA = (8, 10, 10, 12), (10, 10, 11, 11), (11, 11, 12, 12)
c3 = lambda c: np.where(np.asarray(c, float) / 255 <= 0.04045, np.asarray(c, float) / 255 / 12.92, ((np.asarray(c, float) / 255 + 0.055) / 1.055) ** 2.4)


def sel(i, y0=0, n=1):
    return (i % 16, y0 + i // 16, i % 16 + 1, y0 + i // 16 + 1)


class Ruang:
    def __init__(s, bibit, D=D, sudut=False):
        s.P, s.U, s.C, s.N = [], [], [], []
        s.D, s.sudut = D, sudut                                 # sudut = toko di pojok gedung: sisi x = -2,1 juga berkaca
        s.blk, s.ke_blk = [], False                             # segi yang hanya tampak dari dalam toko (punggung meja, konter), digambar kalau pemain masuk
        s.barang = []                                           # yang bisa diambil: [jenis, x0, x1, y0, y1, z0, z1]
        s.halus, s.ke_halus = [], False                         # segi benda bulat: cahayanya diratakan di semua sudut yang bertemu
        s.r = np.random.default_rng(bibit)
        s.lampu = []
        s.k = None
        s.pajang = 0

    # ---- dasar ----
    def segi(s, p, tx=PUTIH, c=(255, 255, 255), nyala=0.0, uv=None, bagi=0.0):
        """Segi empat p (4 titik berurut dari kiri bawah, dilihat dari muka); bagi > 0 = dipotong tiap sekian meter supaya cahayanya halus."""
        p = np.asarray(p, float)
        if s.k is not None:                                     # kerangka rak: (sepanjang, atas, keluar) ke ruangan
            o, e, f = s.k
            p = o + p[:, :1] * e + p[:, 1:2] * np.array([0, 1.0, 0]) + p[:, 2:] * f
        if uv is None:
            uv = np.array([(0, 1), (1, 1), (1, 0), (0, 0)], float)
        x0, y0, x1, y1 = tx
        g = 0.035
        if bagi:
            nu = max(1, int(math.ceil(np.linalg.norm(p[1] - p[0]) / bagi)))
            nv = max(1, int(math.ceil(np.linalg.norm(p[3] - p[0]) / bagi)))
        else:
            nu = nv = 1
        for i in range(nu):
            for j in range(nv):
                q = []
                t = []
                for a, b in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    a, b = a / nu, b / nv
                    q.append((p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[3] * (1 - a) + p[2] * a) * b)
                    t.append((uv[0] * (1 - a) + uv[1] * a) * (1 - b) + (uv[3] * (1 - a) + uv[2] * a) * b)
                s.blk.append(s.ke_blk); s.halus.append(s.ke_halus); s.P.append(q)
                s.U.append([((x0 + g + (x1 - x0 - 2 * g) * u) / 16, (y0 + g + (y1 - y0 - 2 * g) * v) / 16) for u, v in t])
                s.C.append(c3(c))
                s.N.append(nyala)

    def ubin(s, p, tx, ukur, c=(255, 255, 255)):
        """Bidang besar berulang: tiap petak ukur x ukur memakai seluruh gambar tx."""
        p = np.asarray(p, float)
        lu, lv = np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0])
        nu, nv = int(math.ceil(lu / ukur - 1e-6)), int(math.ceil(lv / ukur - 1e-6))
        for i in range(nu):
            for j in range(nv):
                a0, a1, b0, b1 = i * ukur / lu, min((i + 1) * ukur / lu, 1), j * ukur / lv, min((j + 1) * ukur / lv, 1)
                f = lambda a, b: (p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[3] * (1 - a) + p[2] * a) * b
                ku, kv = (a1 - a0) * lu / ukur, (b1 - b0) * lv / ukur
                s.segi([f(a0, b0), f(a1, b0), f(a1, b1), f(a0, b1)], tx, c, uv=np.array([(0, kv), (ku, kv), (ku, 0), (0, 0)]), bagi=0.45)

    def kotak(s, x0, x1, y0, y1, z0, z1, c=(255, 255, 255), tx=PUTIH, muka=None, sisi="fkbtu", nyala=0.0, bagi=0.0):
        """Kotak; muka = gambar khusus sisi depan (menghadap kaca, atau keluar di kerangka rak). sisi: f depan, k kiri, b kanan, t atas, u bawah."""
        r = s.k is not None                                     # di kerangka rak z = keluar, jadi depan = z1
        zf, zb = (z1, z0) if r else (z0, z1)
        if "f" in sisi:
            s.segi([(x0, y0, zf), (x1, y0, zf), (x1, y1, zf), (x0, y1, zf)], muka or tx, (255, 255, 255) if muka else c, nyala, bagi=bagi)
        if "f" in sisi and not r and z1 < s.D - 0.12 and y0 < 2.2 and (x1 - x0 > 0.03 or z1 - z0 < 0.2):
            s.ke_blk = True                                     # punggung benda yang berdiri bebas
            s.segi([(x1, y0, zb), (x0, y0, zb), (x0, y1, zb), (x1, y1, zb)], tx, c, nyala, bagi=bagi)
            s.ke_blk = False
        if "k" in sisi:
            s.segi([(x0, y0, zb), (x0, y0, zf), (x0, y1, zf), (x0, y1, zb)], tx, c, nyala, bagi=bagi)
        if "b" in sisi:
            s.segi([(x1, y0, zf), (x1, y0, zb), (x1, y1, zb), (x1, y1, zf)], tx, c, nyala, bagi=bagi)
        if "t" in sisi and y1 < 2.6:
            s.segi([(x0, y1, zf), (x1, y1, zf), (x1, y1, zb), (x0, y1, zb)], tx, c, nyala, bagi=bagi)
        if "u" in sisi and y0 > 1.35:
            s.segi([(x0, y0, zb), (x1, y0, zb), (x1, y0, zf), (x0, y0, zf)], tx, c, nyala, bagi=bagi)

    def bubut(s, x, z, prof, c=(255, 255, 255), n=8, tx=PUTIH, nyala=0.0, penuh=True, warna=None):
        """Benda putar; penuh=False hanya separuh yang terlihat. uv melilit gambar tx."""
        a0, a1 = (0, 2 * math.pi) if penuh else (-0.62 * math.pi, 0.62 * math.pi)
        A = np.linspace(a0, a1, n + 1)
        sg = 1 if s.k is not None else -1
        L = np.cumsum([0] + [math.hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(len(prof) - 1)])
        L = L / max(L[-1], 1e-6)
        for j in range(len(prof) - 1):
            (r0, y0), (r1, y1) = prof[j], prof[j + 1]
            for i in range(n):
                p = [(x + r * math.sin(a), y, z + sg * r * math.cos(a)) for r, y, a in ((r0, y0, A[i]), (r0, y0, A[i + 1]), (r1, y1, A[i + 1]), (r1, y1, A[i]))]
                u0, u1 = i / n, (i + 1) / n
                s.segi(p, tx, warna[j] if warna else c, nyala, uv=np.array([(u0, 1 - L[j]), (u1, 1 - L[j]), (u1, 1 - L[j + 1]), (u0, 1 - L[j + 1])]))

    def sinar(s, x, y, z, watt, c=(255, 214, 160), r=0.10):
        s.lampu.append((x, y, z, watt, c, r))

    # ---- ruangan ----
    def kulit(s, dinding, lantai="kayu", cl=(255, 255, 255), plafon="panel", bawah=None):
        L, R = -W / 2 + 0.01, W / 2 - 0.01
        q = 0.16
        s.ubin([(L, 0.012, q), (R, 0.012, q), (R, 0.012, s.D), (L, 0.012, s.D)], KAYU if lantai == "kayu" else UBIN, 1.0 if lantai == "kayu" else 0.84, cl)
        s.ubin([(L, 0, s.D - 0.01), (R, 0, s.D - 0.01), (R, H, s.D - 0.01), (L, H, s.D - 0.01)], PLESTER, 2.0, dinding)
        if not s.sudut:
            s.ubin([(L, 0, 0.11), (L, 0, s.D), (L, H, s.D), (L, H, 0.11)], PLESTER, 2.0, dinding)
        s.ubin([(R, 0, s.D), (R, 0, 0.11), (R, H, 0.11), (R, H, s.D)], PLESTER, 2.0, dinding)
        s.ubin([(L, H - 0.01, s.D), (R, H - 0.01, s.D), (R, H - 0.01, q), (L, H - 0.01, q)], PLAFON if plafon == "panel" else KAYU if plafon == "kayu" else PLESTER, 0.6 if plafon == "panel" else 1.0, (255, 255, 255) if plafon != "gelap" else (70, 66, 62))
        s.kotak(L, R, 0.012, 0.13, s.D - 0.03, s.D - 0.01, (236, 232, 222), sisi="ft", bagi=0.6)
        if bawah:                                               # panel kayu setinggi pinggang
            s.kotak(L, R, 0.13, 1.05, s.D - 0.035, s.D - 0.01, bawah, KAYU, sisi="ft", bagi=0.5)
        for x, sg in ((R, -1),) if s.sudut else ((L, 1), (R, -1)):
            for y0, y1, t in ((0.012, 0.13, 0.02),) + (((0.13, 1.05, 0.02),) if bawah else ()):
                p = [(x + sg * t, y0, q), (x + sg * t, y0, s.D), (x + sg * t, y1, s.D), (x + sg * t, y1, q)]
                s.segi(p if sg > 0 else [p[1], p[0], p[3], p[2]], KAYU if y1 > 1 else PUTIH, bawah if y1 > 1 else (236, 232, 222), bagi=0.5)

    def panel_lampu(s, xs=(-1.05, 1.05), zs=(1.5, 3.3, 5.0), watt=46, c=(255, 246, 232)):
        for x in xs:
            for z in zs:
                s.kotak(x - 0.30, x + 0.30, H - 0.05, H - 0.012, z - 0.60, z + 0.60, (255, 252, 244), sisi="fkb", nyala=1.6)
                s.segi([(x - 0.3, H - 0.05, z + 0.6), (x + 0.3, H - 0.05, z + 0.6), (x + 0.3, H - 0.05, z - 0.6), (x - 0.3, H - 0.05, z - 0.6)], PUTIH, (255, 252, 244), 3.2)
                s.sinar(x, H - 0.12, z, watt, c, 0.30)

    def gantung(s, x, y, z, c=(38, 38, 40), watt=26, d=0.17):
        s.kotak(x - 0.004, x + 0.004, y + 0.2, H, z - 0.004, z + 0.004, (24, 24, 24), sisi="fkb")
        s.bubut(x, z, [(d, y), (d * 0.76, y + 0.10), (0.04, y + 0.2), (0.03, y + 0.23)], c, 12)
        s.bubut(x, z, [(0.004, y - 0.035), (0.045, y - 0.01), (0.05, y + 0.03), (0.02, y + 0.09)], (255, 226, 176), 8, nyala=5.0)
        s.sinar(x, y - 0.09, z, watt, r=0.05)

    def sorot(s, x, z, watt=22, c=(255, 226, 186)):             # rel lampu sorot
        s.bubut(x, z, [(0.045, H - 0.22), (0.045, H - 0.08), (0.02, H - 0.05)], (30, 30, 32), 8)
        s.segi([(x - 0.035, H - 0.221, z + 0.035), (x + 0.035, H - 0.221, z + 0.035), (x + 0.035, H - 0.221, z - 0.035), (x - 0.035, H - 0.221, z - 0.035)], PUTIH, c, 5.0)
        s.sinar(x, H - 0.27, z, watt, c, 0.05)

    # ---- rak dan barang ----
    def rangka(s, sisi, a, L=4.4, o=0.0):
        """Kerangka rak sepanjang L: kiri/kanan sepanjang z mulai a (kanan dihitung dari ujung jauh supaya tulisan tidak terbalik), belakang sepanjang x; o = jarak punggung rak dari dinding."""
        s.k = {"kiri": (np.array([-W / 2 + 0.03 + o, 0, a]), np.array([0, 0, 1.0]), np.array([1.0, 0, 0])), "kanan": (np.array([W / 2 - 0.03 - o, 0, a + L]), np.array([0, 0, -1.0]), np.array([-1.0, 0, 0])),
               "belakang": (np.array([a, 0, s.D - 0.04 - o]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]))}[sisi]

    def rak(s, L, y0, y1, dalam, isi, c=(150, 108, 70), tx=KAYU, tingkat=5, ruas=1.0, harga=True, punggung=True, bebas=False):
        r = s.r
        t = 0.022
        if punggung:
            s.segi([(0, y0, 0.012), (L, y0, 0.012), (L, y1, 0.012), (0, y1, 0.012)], tx, np.array(c) * 0.82, bagi=0.5)
        if bebas:                                               # rak di tengah ruangan: punggungnya terlihat dari dalam
            s.ke_blk = True
            s.segi([(L, y0, -0.004), (0, y0, -0.004), (0, y1, -0.004), (L, y1, -0.004)], tx, np.array(c) * 0.9, bagi=0.5)
            s.ke_blk = False
        n = max(1, int(round(L / ruas)))
        for i in range(n + 1):
            x = L * i / n
            s.kotak(x - t / 2 if i else 0, x + t / 2 if i < n else L, y0, y1, 0, dalam, c, tx, sisi="fkbt")
        tg = (y1 - y0) / tingkat
        for k in range(tingkat):
            y = y0 + k * tg + (0.10 if k == 0 and y0 < 0.05 else 0)
            s.kotak(0, L, y, y + t, 0.0, dalam, c, tx, sisi="ftu", bagi=0.5)
            if harga:
                for i in range(n):
                    x0, x1 = L * i / n + 0.02, L * (i + 1) / n - 0.02
                    m = max(1, int((x1 - x0) / 0.5))
                    for j in range(m):
                        s.segi([(x0 + (x1 - x0) * j / m, y - 0.012, dalam + 0.004), (x0 + (x1 - x0) * (j + 1) / m, y - 0.012, dalam + 0.004), (x0 + (x1 - x0) * (j + 1) / m, y + 0.026, dalam + 0.004), (x0 + (x1 - x0) * j / m, y + 0.026, dalam + 0.004)], HARGA)
            for i in range(n):
                s.isi_rak(L * i / n + 0.025, L * (i + 1) / n - 0.025, y + t, tg - t - 0.035 - (0.10 if k == 0 and y0 < 0.05 else 0), dalam, isi[int(r.integers(len(isi)))] if isinstance(isi, (list, tuple)) else isi)
        s.kotak(0, L, y1 - t, y1, 0, dalam, c, tx, sisi="ftu", bagi=0.5)

    def catat(s, jenis, x0, x1, y0, y1, z0, z1):
        """Daftarkan barang yang bisa diambil pemain; kotaknya di kerangka toko."""
        q = np.array([(x0, y0, z0), (x1, y1, z1)], float)
        if s.k is not None:
            o, e, f = s.k
            q = o + q[:, :1] * e + q[:, 1:2] * np.array([0, 1.0, 0]) + q[:, 2:] * f
        a, b = q.min(0), q.max(0)
        for e in s.barang:                                      # yang berdempetan digabung
            if e[0] == jenis and jenis in ("roti", "kue", "baju", "kopi") and all(a[i] < e[2 + 2 * i] + 0.06 and b[i] > e[1 + 2 * i] - 0.06 for i in range(3)) and max(b[0], e[2]) - min(a[0], e[1]) < 0.6 and max(b[2], e[6]) - min(a[2], e[5]) < 0.6:
                for i in range(3):
                    e[1 + 2 * i], e[2 + 2 * i] = round(float(min(a[i], e[1 + 2 * i])), 2), round(float(max(b[i], e[2 + 2 * i])), 2)
                return
        s.barang.append([jenis] + [round(float(v), 2) for v in (a[0], b[0], a[1], b[1], a[2], b[2])])

    def isi_rak(s, x0, x1, y, h, dalam, isi):
        r = s.r
        x = x0
        if isi != "campur":
            s.catat(isi, x0, x1, y, y + min(h, 0.32), 0.05, dalam)
        while x < x1 - 0.03:
            if isi == "buku":
                if r.random() < 0.05:
                    x += r.uniform(0.02, 0.10)
                    continue
                w, t = r.uniform(0.024, 0.052), min(r.uniform(0.62, 0.94) * h, 0.30)
                w = min(w, x1 - x)
                i, j = int(r.integers(32)), int(r.integers(4))
                a = sel(i, 6)
                q = (a[0] + j * 0.25 - 0.03 * (j > 0), a[1], a[0] + j * 0.25 + 0.25 + 0.03 * (j < 3), a[3])
                d = dalam * r.uniform(0.80, 0.92)
                s.kotak(x, x + w - 0.0015, y, y + t, d - 0.16, d, (222, 214, 196), muka=q, sisi="fkt")
                x += w
            elif isi in ("dus", "kaleng", "botol", "toples"):
                m = int(r.integers(2, 6))
                i = int(r.integers(64 if isi == "dus" else 16))
                if isi == "dus":
                    w, t = r.uniform(0.10, 0.21), h * r.uniform(0.62, 0.94)
                    t = min(t, w * 2.0)
                    tm = 2 if t * 2 < h else 1
                    for _ in range(m):
                        if x + w > x1:
                            break
                        for u in range(tm):
                            g = r.uniform(-0.004, 0.004)
                            s.kotak(x, x + w - 0.004, y + u * t, y + u * t + t - 0.002, dalam * 0.25, dalam * 0.90 + g, PALET[i % len(PALET)], muka=sel(i), sisi="fkbt")
                        x += w
                    else:
                        continue
                    if x + w > x1:
                        x = x + w if x1 - x < 0.10 else x
                        if x1 - x < 0.10:
                            break
                else:
                    w = {"kaleng": 0.082, "botol": 0.074, "toples": 0.10}[isi]
                    t = {"kaleng": 0.115, "botol": min(0.27, h * 0.95), "toples": min(0.15, h * 0.9)}[isi]
                    tm = max(1, min(2, int(h / t))) if isi == "kaleng" else 1
                    for _ in range(m):
                        if x + w > x1:
                            x = x1
                            break
                        cx = x + w / 2
                        for u in range(tm):
                            b = y + u * t
                            q = w * 0.47
                            if isi == "kaleng":
                                s.bubut(cx, dalam * 0.90 - q, [(q, b), (q, b + t - 0.002)], n=6, tx=sel(i, 4), penuh=False)
                                s.segi([(cx - q, b + t - 0.003, dalam * 0.9), (cx + q, b + t - 0.003, dalam * 0.9), (cx + q, b + t - 0.003, dalam * 0.9 - 2 * q), (cx - q, b + t - 0.003, dalam * 0.9 - 2 * q)], PUTIH, (176, 178, 180)) if b < 1.5 and u == tm - 1 else None
                            elif isi == "botol":
                                s.bubut(cx, dalam * 0.88 - q, [(q, b), (q, b + t * 0.62), (q * 0.36, b + t * 0.80), (q * 0.36, b + t)], n=6, tx=sel(i, 5), penuh=False)
                            else:
                                s.bubut(cx, dalam * 0.88 - q, [(q, b), (q, b + t * 0.74), (q * 0.8, b + t * 0.80)], ISI_TOPLES[i % 6], 6, penuh=False)
                                s.bubut(cx, dalam * 0.88 - q, [(q * 0.86, b + t * 0.80), (q * 0.86, b + t), (0.002, b + t)], (186, 160, 96), 6, penuh=False)
                        x += w
                x += 0.004
            elif isi == "lipat":
                w = 0.27
                if x + w > x1 + 0.02:
                    break
                n = int(r.integers(2, 6))
                for u in range(n):
                    q = 0.036
                    if (u + 1) * q > h:
                        break
                    i = int(r.integers(16)) if u % 2 == 0 else i
                    s.kotak(x + 0.008 + r.uniform(0, 0.006), x + w - 0.012, y + u * q, y + (u + 1) * q - 0.003, dalam * 0.15, dalam * 0.9 + r.uniform(-0.006, 0.006), tx=sel(i, 9), sisi="fkbt")
                x += w
            elif isi == "roti":
                w = r.uniform(0.13, 0.20)
                if x + w > x1:
                    break
                i = int(r.integers(2))
                for u in range(2):
                    z = dalam * (0.72 - 0.38 * u)
                    s.roti(x + w / 2, y + 0.004, z, w * 0.46, i)
                x += w
            else:                                               # campuran: dus besar, gulungan, kaleng
                isi2 = ["dus", "kaleng", "botol"][int(r.integers(3))]
                e = min(x + r.uniform(0.25, 0.5), x1)
                s.isi_rak(x, e, y, h, dalam, isi2)
                x = e

    def roti(s, x, y, z, r0, i=0):
        t = r0 * s.r.uniform(0.75, 1.0)
        s.catat("roti", x - r0, x + r0, y, y + 0.12, z - r0, z + r0)
        s.bubut(x, z, [(r0 * 0.82, y), (r0, y + t * 0.35), (r0 * 0.80, y + t * 0.78), (r0 * 0.30, y + t), (0.001, y + t * 1.02)], (255, 250, 240), 8, tx=(12 + i, 10, 13 + i, 11))

    def konter(s, x0, x1, z0, z1, h=0.98, c=(120, 84, 56), atas=(214, 208, 196), tx=KAYU):
        s.kotak(x0, x1, 0.08, h - 0.04, z0, z1, c, tx, sisi="fkb", bagi=0.45)
        s.kotak(x0 + 0.04, x1 - 0.04, 0.012, 0.08, z0 + 0.05, z1, (40, 38, 36), sisi="fkb")
        n = max(1, int(round((x1 - x0) / 0.55)))
        for i in range(n):                                      # panel berbingkai
            a, b = x0 + (x1 - x0) * i / n + 0.05, x0 + (x1 - x0) * (i + 1) / n - 0.05
            s.kotak(a, b, 0.18, h - 0.14, z0 - 0.012, z0, np.array(c) * 0.88, tx, sisi="fkbt")
        s.kotak(x0 - 0.03, x1 + 0.03, h - 0.04, h, z0 - 0.04, z1 + 0.02, atas, PLESTER, sisi="fkbt", bagi=0.4)

    def kasir(s, x, y, z):
        s.catat("kasir", x - 0.2, x + 0.35, y, y + 0.42, z - 0.05, z + 0.32)
        s.kotak(x - 0.17, x + 0.17, y, y + 0.09, z - 0.02, z + 0.30, (40, 42, 46), sisi="fkbt")
        s.kotak(x - 0.02, x + 0.02, y + 0.09, y + 0.20, z + 0.12, z + 0.15, (60, 62, 66), sisi="fkb")
        s.kotak(x - 0.15, x + 0.15, y + 0.18, y + 0.40, z + 0.10, z + 0.13, (28, 30, 34), sisi="fkbt")
        s.kotak(x + 0.24, x + 0.33, y, y + 0.05, z, z + 0.15, (52, 54, 58), sisi="fkbt")

    def meja(s, x, z, w, d, h=0.75, c=(176, 128, 84)):
        s.kotak(x - w / 2, x + w / 2, h - 0.035, h, z - d / 2, z + d / 2, c, KAYU, sisi="fkbt")
        for a in (-1, 1):
            for b in (-1, 1):
                px, pz = x + a * (w / 2 - 0.05), z + b * (d / 2 - 0.05)
                s.kotak(px - 0.022, px + 0.022, 0.012, h - 0.035, pz - 0.022, pz + 0.022, np.array(c) * 0.7, KAYU, sisi="fkb")

    def meja_bundar(s, x, z, r=0.33, h=0.74, c=(84, 60, 42)):
        s.bubut(x, z, [(0.20, 0.012), (0.19, 0.03), (0.03, 0.05), (0.03, h - 0.03)], (38, 38, 40), 10)
        s.bubut(x, z, [(r - 0.01, h - 0.03), (r, h - 0.02), (r, h), (0.001, h + 0.0005)], c, 16, tx=KAYU)

    def kursi(s, x, z, hadap=1, c=(120, 82, 52)):
        g = np.array(c) * 0.78
        s.kotak(x - 0.20, x + 0.20, 0.43, 0.46, z - 0.20, z + 0.20, c, KAYU, sisi="fkbt")
        for a in (-1, 1):
            for b in (-1, 1):
                t = 0.90 if b == hadap else 0.43
                s.kotak(x + a * 0.18 - 0.014, x + a * 0.18 + 0.014, 0.012, t, z + b * 0.18 - 0.014, z + b * 0.18 + 0.014, g, KAYU, sisi="fkbt")
        for y in (0.60, 0.72, 0.84):
            s.kotak(x - 0.17, x + 0.17, y, y + 0.055, z + hadap * 0.18 - 0.008, z + hadap * 0.18 + 0.008, c, KAYU, sisi="fkbt")

    def cangkir(s, x, y, z, c=(244, 242, 236)):
        s.catat("kopi", x - 0.08, x + 0.08, y, y + 0.12, z - 0.08, z + 0.08)
        s.bubut(x, z, [(0.07, y), (0.075, y + 0.008), (0.03, y + 0.010)], c, 8)
        s.bubut(x, z, [(0.026, y + 0.01), (0.038, y + 0.065), (0.034, y + 0.066), (0.001, y + 0.055)], c, 8, warna=[c, c, (62, 38, 24)])

    def gambar(s, sisi, a, y, w, h, tx, bingkai=(58, 42, 30)):
        s.rangka(sisi, a, w)
        s.kotak(0, w, y, y + h, 0, 0.03, bingkai, sisi="fkbtu")
        s.segi([(0.035, y + 0.035, 0.032), (w - 0.035, y + 0.035, 0.032), (w - 0.035, y + h - 0.035, 0.032), (0.035, y + h - 0.035, 0.032)], tx)
        s.k = None

    def tanaman(s, x, z, h=1.1, pot=(178, 96, 62), n=46):
        r = s.r
        s.bubut(x, z, [(0.12, 0.012), (0.17, 0.30), (0.15, 0.30), (0.001, 0.27)], pot, 10, warna=[pot, pot, (54, 40, 28)])
        for _ in range(n):
            a, e, p = r.uniform(0, 6.28), r.uniform(0.25, 1.4), r.uniform(0.35, 0.7) * h
            d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)])
            b = np.array([x, 0.28, z]) + d * p * 0.12
            sm = np.array([-math.sin(a), 0, math.cos(a)]) * h * r.uniform(0.022, 0.036)
            m = b + d * p * 0.55 + [0, 0.02, 0]
            u = b + d * p - [0, p * 0.18 * math.cos(e), 0]
            g = r.uniform(0.75, 1.15)
            s.segi([b, m + sm, u, m - sm], PUTIH, np.clip(np.array([74, 120, 56]) * g, 0, 255))

    def buah(s, x, y, z, r0, c):
        s.ke_halus = True
        s.bubut(x, z, [(r0 * 0.5, y), (r0 * 0.96, y + r0 * 0.55), (r0 * 0.97, y + r0 * 1.05), (r0 * 0.66, y + r0 * 1.62), (r0 * 0.22, y + r0 * 1.80), (0.001, y + r0 * 1.70)], np.clip(np.array(c) * s.r.uniform(0.85, 1.12), 0, 255), 9)
        s.ke_halus = False

    def peti_buah(s, x, z, y, c, w=0.40, d=0.42, r0=0.038):
        s.kotak(x, x + w, y - 0.13, y + 0.02, z, z + d, (190, 150, 102), KAYU, sisi="fkb")
        nx, nz = int((w - 0.03) / (2 * r0)), int((d - 0.03) / (2 * r0))
        s.catat(["apel", "jeruk", "pir", "lemon", "anggur", "jeruk"][BUAH.index(c)], x, x + w, y - 0.05, y + 0.12, z, z + d)
        for i in range(nx):
            for j in range(nz):
                s.buah(x + 0.02 + r0 + i * 2 * r0 + s.r.uniform(-0.006, 0.006), y - 0.03 + 0.10 * j / max(nz, 1) + s.r.uniform(0, 0.014), z + 0.02 + r0 + j * 2 * r0, r0, c)

    def baju_gantung(s, x, y, z, i, arah=1.0, p=0.72):
        """Baju di gantungan, tampak dari sisi sempitnya: dua lembar kain bergelombang."""
        w = 0.21
        s.catat("baju", x - w, x + w, y - p, y, z - 0.03, z + 0.03)
        for sg in (-1, 1):
            q = [(x - w, y - 0.05, z + sg * 0.012), (x + w, y - 0.05, z + sg * 0.012)]
            b = [(x - w * 1.12, y - p, z + sg * 0.022), (x + w * 1.12, y - p, z + sg * 0.022)]
            f = [b[0], b[1], q[1], q[0]]
            s.segi(f if sg < 0 else [f[1], f[0], f[3], f[2]], sel(i, 9))
        s.segi([(x - w * 1.12, y - p, z + 0.02), (x - w * 1.12, y - p, z - 0.02), (x - w, y - 0.05, z - 0.012), (x - w, y - 0.05, z + 0.012)], sel(i, 9))
        s.segi([(x + w * 1.12, y - p, z - 0.02), (x + w * 1.12, y - p, z + 0.02), (x + w, y - 0.05, z + 0.012), (x + w, y - 0.05, z - 0.012)], sel(i, 9))
        s.segi([(x - w, y - 0.05, z - 0.012), (x + w, y - 0.05, z - 0.012), (x + 0.03, y + 0.01, z), (x - 0.03, y + 0.01, z)], sel(i, 9))
        s.kotak(x - 0.004, x + 0.004, y, y + 0.06, z - 0.004, z + 0.004, (150, 150, 152), sisi="fkb")

    def boneka(s, x, z, i, j, y0=0.012):
        P = lambda a: [(r, y + y0) for r, y in a]
        s.bubut(x, z, P([(0.15, 0), (0.15, 0.015), (0.012, 0.02), (0.012, 0.10)]), (190, 190, 192), 10)
        for a in (-0.075, 0.075):
            s.bubut(x + a, z, P([(0.045, 0.08), (0.055, 0.40), (0.075, 0.70), (0.09, 0.92)]), n=8, tx=sel(j, 9))
        s.bubut(x, z, P([(0.17, 0.84), (0.165, 1.00), (0.135, 1.14), (0.17, 1.34), (0.155, 1.44), (0.055, 1.50)]), n=12, tx=sel(i, 9))
        s.bubut(x, z, P([(0.05, 1.48), (0.045, 1.56), (0.075, 1.64), (0.085, 1.72), (0.065, 1.80), (0.001, 1.83)]), (232, 224, 212), 10)
        for a in (-1, 1):
            s.bubut(x + a * 0.205, z - 0.01, P([(0.035, 0.80), (0.042, 1.10), (0.055, 1.40), (0.02, 1.46)]), n=6, tx=sel(i, 9))

    # ---- keluaran ----
    def halang(s, P):
        """Petak 10 cm yang terisi benda setinggi 0,25 sampai 1,7 m, untuk langkah pemain di dalam toko."""
        nz = int(round(s.D * 10))
        G = np.zeros((nz, 42), np.uint8)
        t = np.linspace(0, 1, 12)
        a, b = np.meshgrid(t, t)
        q = (P[:, 0][:, None] * (1 - a.ravel()[:, None]) + P[:, 1][:, None] * a.ravel()[:, None]) * (1 - b.ravel()[:, None]) + (P[:, 3][:, None] * (1 - a.ravel()[:, None]) + P[:, 2][:, None] * a.ravel()[:, None]) * b.ravel()[:, None]
        q = q.reshape(-1, 3)
        q = q[(q[:, 1] > 0.25) & (q[:, 1] < 1.70) & (q[:, 2] > 0.95 if not s.sudut else q[:, 2] > 0.2)]
        ix, iz = np.floor((q[:, 0] + W / 2) * 10).astype(int), np.floor(q[:, 2] * 10).astype(int)
        m = (ix >= 0) & (ix < 42) & (iz >= 0) & (iz < nz)
        G[iz[m], ix[m]] = 1
        return G

    def jadi(s, siang=True):
        P = np.array(s.P)
        U = np.array(s.U)
        C = np.repeat(np.array(s.C)[:, None], 4, 1)
        N = np.array(s.N)
        n = len(P)
        k = np.array(s.blk, bool)                               # urutan: isi toko, etalase, lalu punggung benda yang hanya digambar saat pemain di dalam
        u = np.arange(n)
        u = [u[(u < s.pajang) & ~k], u[(u >= s.pajang) & ~k], u[k]]
        bagian = [len(q) * 6 for q in u]
        u = np.concatenate(u)
        P, U, C, N = P[u], U[u], C[u], N[u]
        halus = np.array(s.halus, bool)[u]
        luas = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0]), axis=1)
        cahaya = []
        for tahap in (0, 1):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc = bpy.context.scene
            me = bpy.data.meshes.new("toko")
            v = P.reshape(-1, 3)[:, [0, 2, 1]]
            me.from_pydata(v.tolist(), [], np.arange(4 * n).reshape(-1, 4).tolist())
            a = me.color_attributes.new("dasar", "FLOAT_COLOR", "CORNER")
            a.data.foreach_set("color", np.concatenate([np.clip(C * 0.85, 0, 1), np.ones((n, 4, 1))], 2).astype(np.float32).ravel())
            k = me.color_attributes.new("panggang", "FLOAT_COLOR", "CORNER")
            me.color_attributes.active_color = k
            ob = bpy.data.objects.new("toko", me)
            sc.collection.objects.link(ob)
            for i, ny in enumerate((0.0, 1.0)):
                m = bpy.data.materials.new("m%d" % i)
                m.use_nodes = True
                t = m.node_tree
                b = t.nodes["Principled BSDF"]
                b.inputs["Roughness"].default_value = 1.0
                b.inputs["Specular IOR Level"].default_value = 0.0
                q = t.nodes.new("ShaderNodeVertexColor")
                q.layer_name = "dasar"
                t.links.new(q.outputs[0], b.inputs["Base Color"])
                me.materials.append(m)
            me.polygons.foreach_set("material_index", (N > 0).astype(np.int32))
            w = bpy.data.worlds.new("w")
            sc.world = w
            w.use_nodes = True
            w.node_tree.nodes["Background"].inputs[0].default_value = (0.90, 0.95, 1.0, 1)
            w.node_tree.nodes["Background"].inputs[1].default_value = 1.0 if tahap else 0.0
            # kulit luar rapat supaya langit hanya masuk lewat kaca
            kiri = ((-2.3, -W / 2 - 0.05, 3.0, H + 0.4, -0.1, 7), (-2.18, -W / 2 - 0.05, 0, 0.5, 0, 7)) if s.sudut else ((-3, -W / 2, 0, H, 0, 7),)
            lx = -W / 2 if s.sudut else -3
            for x0, x1, y0, y1, z0, z1 in ((lx, 3, -0.3, 0.0, 0, 7), (lx, 3, H, H + 0.3, -0.1, 7)) + kiri + ((W / 2, 3, 0, H, 0, 7), (lx, 3, 0, H, s.D, 7), (-3, 3, 3.0, H + 0.4, -0.2, 0.05), (-3, 3, 0, 0.5, 0.0, 0.08)):
                q = bpy.data.meshes.new("k")
                q.from_pydata([(x, z, y) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
                sc.collection.objects.link(bpy.data.objects.new("k", q))
            if tahap == 0:
                for x, y, z, watt, c, r in s.lampu:
                    l = bpy.data.lights.new("l", "POINT")
                    l.energy, l.color, l.shadow_soft_size = watt, tuple(c3(c)), r
                    o = bpy.data.objects.new("l", l)
                    o.location = (x, z, y)
                    sc.collection.objects.link(o)
            sc.render.engine = "CYCLES"
            sc.cycles.device = "CPU"
            sc.cycles.samples = 96
            sc.cycles.max_bounces = 5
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
            nm = np.repeat(np.round(nm / (np.linalg.norm(nm, axis=1, keepdims=True) + 1e-12), 1)[:, None] * ~halus[:, None, None], 4, 1).reshape(-1, 3)
            _, kb = np.unique(np.concatenate([np.round(P.reshape(-1, 3), 3), nm], 1), axis=0, return_inverse=True)      # sudut yang bertemu di bidang yang sama berbagi cahaya, jadi dinding tidak berpetak
            kb = kb.ravel()
            z = (np.stack([np.bincount(kb, z[..., i].ravel()) for i in range(3)], 1) / np.bincount(kb)[:, None])[kb].reshape(n, 4, 3)
            r = z.mean(1, keepdims=True)
            z = np.maximum(np.where(luas[:, None, None] < 0.02, 0.65 * z + 0.35 * r, z), 0.30 * z.max(1, keepdims=True))         # sudut yang terbenam di papan tidak hitam pekat
            cahaya.append(z)
        lm, sg = cahaya
        lm = lm / max(np.percentile(lm.mean(2), 80), 1e-3) * 0.62
        ny = N[:, None, None]
        A = C * np.where(ny > 0, ny, lm)
        B = C * np.where(ny > 0, 0.25, sg)
        f = lambda a: (np.sqrt(np.clip(a / 4.0, 0, 1)) * 255 + 0.5).astype(np.uint8)
        pos = np.stack([P[..., 0], P[..., 1], -P[..., 2]], -1)
        # titik kembar disatukan
        k = np.concatenate([np.round(pos.reshape(-1, 3), 4), np.round(U.reshape(-1, 2), 5), f(A).reshape(-1, 3) // 3, f(B).reshape(-1, 3) // 3], 1)
        _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
        t = np.arange(4 * n).reshape(-1, 4)
        t = np.stack([t[:, [0, 2, 1]], t[:, [0, 3, 2]]], 1).reshape(-1, 3)
        return dict(v=pos.reshape(-1, 3)[i], uv=U.reshape(-1, 2)[i], a=f(A).reshape(-1, 3)[i], b=f(B).reshape(-1, 3)[i], f=inv.ravel()[t], pajang=bagian[0], belakang=bagian[0] + bagian[1], halang=s.halang(P[: (bagian[0] // 6)]), barang=json.dumps(s.barang), D=s.D, sudut=s.sudut)


PALET = [(196, 44, 38), (28, 74, 128), (238, 178, 44), (34, 104, 66), (244, 238, 224), (92, 48, 30), (222, 104, 40), (112, 60, 122), (66, 150, 170), (250, 246, 238), (24, 26, 32), (206, 214, 120), (236, 150, 160), (250, 250, 250)]
ISI_TOPLES = [(120, 70, 36), (196, 150, 60), (150, 40, 34), (222, 200, 150), (84, 104, 52), (70, 44, 30)]
BUAH = [(196, 40, 32), (232, 140, 36), (120, 164, 52), (236, 206, 70), (150, 40, 70), (206, 96, 50)]


def toko(k):
    s = Ruang(300 + TOKO.index(k))
    r = s.r
    L, R = -W / 2, W / 2
    if k == "makan":
        s.kulit((214, 190, 152), "kayu", plafon="gelap", bawah=(96, 68, 46))
        for x in (-1.15, 0.25, 1.45):
            s.gantung(x, 2.15, 1.9 if x < 1 else 2.6)
        for x in (0.1, 0.95, 1.7):
            s.gantung(x, 2.25, 4.25, (120, 44, 34), 20, 0.12)
        s.konter(-0.35, R - 0.03, 4.0, 4.6, 1.06, (112, 76, 50), (206, 200, 190))
        s.kotak(0.95, 1.75, 1.06, 1.50, 4.12, 4.55, (188, 192, 196), sisi="fkbt")                      # mesin kopi
        s.kotak(0.99, 1.71, 1.10, 1.30, 4.10, 4.13, (44, 46, 50), sisi="fkb")
        for x in (1.15, 1.35, 1.55):
            s.bubut(x, 4.08, [(0.03, 1.22), (0.034, 1.27)], (30, 30, 32), 8)
            s.cangkir(x, 1.50, 4.3)
        s.kasir(-0.02, 1.06, 4.12)
        for x in (0.40, 0.62, 0.80):
            s.bubut(x, 4.25, [(0.07, 1.06), (0.075, 1.28), (0.05, 1.31), (0.02, 1.33)], ISI_TOPLES[int(r.integers(6))], 10)
        s.rangka("belakang", -0.35)
        s.rak(2.40, 1.25, 2.70, 0.30, ["botol", "toples", "botol"], (92, 62, 42), tingkat=4, harga=False)
        s.k = None
        s.konter(-0.35, R - 0.03, 5.45, 5.95, 0.92, (112, 76, 50))
        s.gambar("belakang", -1.95, 1.30, 1.35, 1.25, MENU, (100, 70, 44))
        for x, z in ((-1.35, 1.65), (0.05, 1.75), (-1.35, 3.25), (1.55, 2.55)):
            s.meja_bundar(x, z)
            s.kursi(x, z + 0.55, 1), s.kursi(x, z - 0.55, -1)
            s.cangkir(x + 0.12, 0.745, z - 0.08), s.cangkir(x - 0.12, 0.745, z + 0.10)
            s.bubut(x, z, [(0.03, 0.745), (0.035, 0.84), (0.02, 0.86)], (214, 220, 216), 8)
        for x in (0.15, 0.80):
            s.bubut(x, 3.62, [(0.19, 0.012), (0.18, 0.03), (0.022, 0.04), (0.022, 0.70)], (150, 152, 156), 10)
            s.bubut(x, 3.62, [(0.17, 0.70), (0.18, 0.73), (0.16, 0.78), (0.001, 0.785)], (126, 40, 32), 12)
        s.gambar("kiri", 1.7, 1.35, 0.8, 0.8, (0, 10, 2, 12)), s.gambar("kiri", 3.6, 1.35, 0.8, 0.8, (2, 10, 4, 12)), s.gambar("kanan", 2.3, 1.35, 0.9, 0.9, (6, 10, 8, 12))
        s.tanaman(-1.75, 4.6, 1.5)
    elif k == "roti":
        s.kulit((240, 228, 204), "kayu", plafon="kayu", bawah=(232, 224, 206))
        for x in (-1.2, 0.0, 1.2):
            s.gantung(x, 2.1, 3.3, (232, 224, 208), 26)
        for x in (-1.2, 1.2):
            s.sorot(x, 1.6), s.sorot(x, 4.9)
        s.konter(-1.55, 1.25, 3.25, 3.95, 0.86, (226, 216, 194), (240, 236, 226))
        # etalase kue: rangka logam dan dua papan kaca berisi kue
        for y in (0.86, 1.10, 1.32):
            s.kotak(-1.52, 1.0, y, y + 0.012, 3.32, 3.80, (200, 214, 214), sisi="ft")
            for x in np.arange(-1.42, 0.95, 0.155):
                for z in (3.42, 3.60):
                    c = [(214, 150, 84), (176, 106, 54), (246, 226, 206), (118, 62, 38), (236, 170, 170)][int((x + 2) / 0.62) % 5]
                    if y < 1.3:
                        s.catat("kue", x - 0.07, x + 0.07, y, y + 0.14, z - 0.08, z + 0.08)
                    if y < 1.3 and r.random() < 0.94:
                        s.bubut(x, z, [(0.050, y + 0.013), (0.062, y + 0.045), (0.040, y + 0.085), (0.001, y + 0.095)], np.clip(np.array(c) * r.uniform(0.9, 1.1), 0, 255), 8)
        for x in (-1.53, 1.0):
            s.kotak(x, x + 0.02, 0.86, 1.33, 3.31, 3.33, (176, 150, 96), sisi="fkb"), s.kotak(x, x + 0.02, 0.86, 1.33, 3.79, 3.81, (176, 150, 96), sisi="fkb")
        s.kotak(-1.53, 1.02, 1.332, 1.352, 3.30, 3.82, (176, 150, 96), sisi="fkbt")
        s.kasir(1.05, 0.86, 3.42) if False else None
        s.konter(1.35, R - 0.03, 3.25, 3.95, 0.98, (226, 216, 194), (240, 236, 226))
        s.kasir(1.66, 0.98, 3.45)
        s.rangka("belakang", L + 0.15)
        s.rak(W - 0.3, 0.75, 2.75, 0.42, "roti", (166, 120, 78), tingkat=5, harga=False)
        s.k = None
        s.meja(-1.35, 2.0, 0.95, 0.70, 0.78)
        for x in np.arange(-1.72, -0.95, 0.17):
            for z in (1.78, 2.0, 2.2):
                s.roti(x, 0.785, z, 0.075, int(r.integers(2)))
        for q in range(9):                                                                              # baguette tegak di keranjang
            a = q * 0.7
            s.bubut(1.62 + 0.09 * math.cos(a) * (q % 3) / 2, 1.9 + 0.09 * math.sin(a), [(0.022, 0.30), (0.032, 0.50), (0.032, 0.86), (0.012, 0.95)], (255, 250, 240), 6, tx=(12, 10, 13, 11))
        s.bubut(1.62, 1.9, [(0.17, 0.012), (0.21, 0.42), (0.19, 0.42)], (176, 128, 76), 12, tx=KAYU)
        s.gambar("kiri", 1.5, 1.45, 0.9, 0.9, (2, 10, 4, 12)), s.gambar("kanan", 2.6, 1.40, 0.7, 0.9, MENU)
        s.tanaman(1.75, 2.7, 1.1)
    elif k in ("pangan", "perkakas", "apotek"):
        cr = {"pangan": (226, 226, 220), "perkakas": (186, 146, 98), "apotek": (244, 246, 244)}[k]
        tx = KAYU if k == "perkakas" else PUTIH
        isi = {"pangan": ["dus", "kaleng", "dus", "botol", "toples"], "perkakas": ["dus", "kaleng", "campur", "dus"], "apotek": ["botol", "dus", "botol", "toples"]}[k]
        s.kulit({"pangan": (236, 234, 224), "perkakas": (206, 196, 172), "apotek": (238, 244, 242)}[k], "ubin", (255, 255, 255) if k != "perkakas" else (196, 180, 160))
        s.panel_lampu()
        for sisi in ("kiri", "kanan"):
            s.rangka(sisi, 1.15)
            s.rak(4.4, 0.0, 2.25, 0.40, isi, cr, tx, 6, 1.1)
        s.rangka("belakang", L + 0.55)
        s.rak(W - 1.1, 0.0, 2.35, 0.40, isi, cr, tx, 6, 1.0)
        s.k = None
        if k == "pangan":
            for x, i in ((-1.02, 0), (-0.60, 1), (-0.18, 2), (0.24, 3)):
                s.peti_buah(x, 1.72, 0.74, BUAH[i]), s.peti_buah(x, 1.26, 0.58, BUAH[(i + 2) % 6])
            s.kotak(-1.04, 0.66, 0.012, 0.60, 1.74, 2.12, (150, 112, 74), KAYU, sisi="fkb", bagi=0.5), s.kotak(-1.04, 0.66, 0.012, 0.44, 1.28, 1.74, (150, 112, 74), KAYU, sisi="fkb", bagi=0.5)
            s.k = (np.array([-0.45, 0, 3.05]), np.array([0, 0, 1.0]) * 0 + np.array([1.0, 0, 0]), np.array([0, 0, -1.0]))
            s.rak(1.1, 0.0, 1.35, 0.34, isi, cr, tx, 4, 1.1, bebas=True)
            s.k = None
            for x in (-1.0, 0.5):                                                                       # papan gantung petunjuk lorong
                s.kotak(x - 0.35, x + 0.35, 2.55, 2.78, 3.0, 3.02, (34, 104, 66), sisi="fkbu")
                s.kotak(x - 0.24, x + 0.24, 2.63, 2.70, 2.995, 3.0, (246, 240, 220), sisi="f")
        else:
            for z in (2.2, 3.5):
                s.k = (np.array([-0.55, 0, z]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]))
                s.rak(1.1, 0.0, 1.40, 0.36, isi, cr, tx, 4, 1.1, bebas=True)
            s.k = None
        s.konter(-1.45, 0.15, 4.45, 4.95, 1.0, (96, 108, 104) if k != "perkakas" else (120, 84, 56), tx=PUTIH if k != "perkakas" else KAYU)
        s.kasir(-0.35, 1.0, 4.58)
        s.kotak(-1.25, -0.85, 1.0, 1.22, 4.5, 4.8, (238, 200, 80), muka=sel(20), sisi="fkbt")
        if k == "apotek":
            s.kotak(-0.45, 0.45, 2.42, 3.02, D - 0.10, D - 0.02, (34, 140, 96), sisi="fkbu", nyala=0.9)
            s.kotak(-0.09, 0.09, 2.50, 2.94, D - 0.115, D - 0.10, (250, 252, 250), sisi="f", nyala=1.6), s.kotak(-0.22, 0.22, 2.63, 2.81, D - 0.116, D - 0.10, (250, 252, 250), sisi="f", nyala=1.6)
        if k == "perkakas":
            s.rangka("kiri", 1.15)
            s.catat("alat", 0.1, 4.3, 2.28, 2.80, 0.0, 0.1)
            for i in range(16):                                                                         # alat tergantung di papan berlubang
                x = 0.15 + i * 0.27
                s.kotak(x, x + 0.03, 2.32, 2.72, 0.02, 0.05, (176, 128, 84) if i % 2 else (190, 40, 34), KAYU if i % 2 else PUTIH, sisi="fkbtu")
                s.kotak(x - 0.05, x + 0.08, 2.72, 2.79, 0.02, 0.06, (120, 124, 130), sisi="fkbtu")
            s.k = None
    elif k == "buku":
        s.kulit((126, 80, 58), "kayu", (226, 206, 190), plafon="plester", bawah=(92, 58, 38))
        for x in (-0.9, 0.9):
            for z in (1.7, 3.3, 4.7):
                s.gantung(x, 2.45, z, (58, 82, 66), 26, 0.15)
        for sisi in ("kiri", "kanan"):
            s.rangka(sisi, 1.12, 4.5)
            s.rak(4.5, 0.0, 2.75, 0.30, "buku", (124, 82, 54), tingkat=8, ruas=0.9, harga=False)
        s.rangka("belakang", L + 0.40)
        s.rak(W - 0.8, 0.0, 2.75, 0.30, "buku", (124, 82, 54), tingkat=8, ruas=0.85, harga=False)
        s.k = None
        for z in (1.75, 3.05):
            s.meja(0, z, 1.5, 0.80, 0.78, (150, 100, 66))
            for i, x in enumerate(np.arange(-0.62, 0.55, 0.205)):
                for d in (-0.26, 0.02):
                    q = int(r.integers(16))
                    n = int(r.integers(1, 7))
                    for u in range(n):
                        s.kotak(x + r.uniform(0, 0.008), x + 0.165, 0.78 + u * 0.026, 0.805 + u * 0.026, z + d, z + d + 0.23, PALET[(q * 3) % 14], sisi="fkb")
                    y = 0.7805 + n * 0.026
                    s.catat("buku", x, x + 0.165, 0.78, y + 0.03, z + d, z + d + 0.23)
                    s.segi([(x, y, z + d), (x + 0.165, y, z + d), (x + 0.165, y, z + d + 0.23), (x, y, z + d + 0.23)], sel(q, 8))
        s.konter(-1.2, 0.3, 4.35, 4.85, 1.0, (110, 72, 48))
        s.kasir(-0.1, 1.0, 4.45)
        for u in range(5):
            s.kotak(-1.05, -0.80, 1.0 + u * 0.03, 1.027 + u * 0.03, 4.45, 4.64, PALET[u + 2], sisi="fkbt")
        s.bubut(1.15, 3.9, [(0.24, 0.42), (0.27, 0.46), (0.26, 0.56), (0.02, 0.58)], (120, 44, 38), 12)
        s.kotak(0.86, 1.44, 0.45, 1.05, 4.10, 4.24, (120, 44, 38), sisi="fkbt")
    elif k == "busana":
        s.kulit((232, 226, 218), "kayu", plafon="gelap")
        for x in (-1.3, 0.0, 1.3):
            for z in (1.5, 3.0, 4.6):
                s.sorot(x, z, 26)
        for sx in (-1, 1):
            x = sx * (W / 2 - 0.34)
            for y, z0, z1 in ((1.70, 1.25, 5.1),):
                s.kotak(x - 0.012, x + 0.012, y + 0.05, y + 0.075, z0, z1, (52, 50, 50), sisi="fkbtu")
                for z in (z0, (z0 + z1) / 2, z1):
                    s.kotak(x - 0.014, x + 0.014, 0.012, y + 0.05, z - 0.014, z + 0.014, (52, 50, 50), sisi="fkb")
                i = int(r.integers(16))
                for z in np.arange(z0 + 0.05, z1 - 0.03, 0.062):
                    if r.random() < 0.22:
                        i = int(r.integers(16))
                    s.baju_gantung(x, y, z, i, p=0.70 + 0.35 * (i % 3) / 2)
            s.rangka("kiri" if sx < 0 else "kanan", 1.25, 3.85)
            s.kotak(0, 3.85, 1.98, 2.00, 0, 0.32, (170, 128, 84), KAYU, sisi="ftu", bagi=0.6)
            for q in np.arange(0.1, 3.6, 0.42):                                                         # sepatu dan tas di atas papan
                s.kotak(q, q + 0.26, 2.0, 2.0 + r.uniform(0.10, 0.24), 0.06, 0.26, PALET[int(r.integers(14))], sel(int(r.integers(16)), 9), sisi="fkbt")
            s.k = None
        s.boneka(-0.62, 2.0, 2, 4), s.boneka(0.66, 2.05, 8, 0)
        s.meja(0, 3.15, 1.15, 0.72, 0.80, (196, 150, 104))
        s.catat("lipat", -0.45, 0.52, 0.80, 1.0, 2.9, 3.3)
        for x in (-0.42, -0.10, 0.22):
            for u in range(int(r.integers(3, 6))):
                s.kotak(x, x + 0.27, 0.80 + u * 0.034, 0.831 + u * 0.034, 2.95, 3.28, tx=sel(int(r.integers(16)), 9), sisi="fkbt")
        s.rangka("belakang", -1.45)
        s.rak(2.9, 0.35, 2.45, 0.38, "lipat", (214, 188, 152), tingkat=6, harga=False)
        s.k = None
        s.konter(-0.8, 0.6, 4.55, 5.05, 1.0, (214, 206, 194), (90, 64, 46), PUTIH)
        s.kasir(0.25, 1.0, 4.65)
        s.kotak(-1.9, -1.3, 0.012, 2.1, D - 0.06, D - 0.02, (188, 204, 208), sisi="fkbt")
    elif k == "bunga":
        s.kulit((206, 214, 194), "kayu", (214, 208, 196), plafon="kayu")
        for x in (-1.1, 1.1):
            for z in (1.7, 3.4):
                s.gantung(x, 2.35, z, (74, 82, 70), 34)
        s.sorot(0, 4.9, 34)
        wb = [(226, 60, 70), (244, 190, 60), (240, 236, 230), (206, 110, 170), (240, 130, 60), (150, 100, 190)]
        for tk, z in enumerate((1.45, 2.05, 2.65, 3.25)):
            for sx in (-1, 1) if tk else (-1,):                  # jalur masuk dari pintu kanan tetap kosong
                for x in np.arange(0.62, W / 2 - 0.12, 0.40):
                    x = sx * x
                    b = 0.18 * tk * 0.9
                    if b > 0:
                        s.kotak(x - 0.20, x + 0.20, 0.012, b, z - 0.28, z + 0.28, (150, 112, 74), KAYU, sisi="fkbt")
                    t = r.uniform(0.24, 0.34)
                    s.bubut(x, z, [(0.095, b + 0.012), (0.13, b + t), (0.12, b + t)], [(168, 174, 176), (176, 96, 64), (70, 76, 74)][int(r.integers(3))], 10)
                    c = wb[int(r.integers(6))]
                    s.catat("bunga", x - 0.18, x + 0.18, b, b + t + 0.45, z - 0.2, z + 0.2)
                    for _ in range(15):
                        a, q = r.uniform(0, 6.28), r.uniform(0.0, 0.17)
                        px, pz, y = x + math.cos(a) * q, z + math.sin(a) * q, b + t + r.uniform(0.12, 0.40)
                        s.segi([(x + math.cos(a) * 0.05 - 0.004, b + t - 0.02, z), (x + math.cos(a) * 0.05 + 0.004, b + t - 0.02, z), (px + 0.004, y, pz), (px - 0.004, y, pz)], PUTIH, (72, 112, 52))
                        s.bubut(px, pz, [(0.010, y - 0.012), (0.042, y + 0.016), (0.030, y + 0.042), (0.001, y + 0.046)], np.clip(np.array(c) * r.uniform(0.8, 1.12), 0, 255) if r.random() < 0.8 else (86, 130, 66), 6)
                        g = y - r.uniform(0.06, 0.16)
                        s.segi([(px - 0.05, g, pz - 0.01), (px, g - 0.02, pz - 0.03), (px + 0.05, g + 0.03, pz - 0.01), (px, g + 0.03, pz + 0.01)], PUTIH, (80, 124, 58))
        s.konter(-1.2, 1.0, 4.45, 4.95, 0.95, (150, 110, 74))
        s.kasir(0.65, 0.95, 4.55)
        for i in range(4):
            s.kotak(-1.05 + i * 0.12, -0.96 + i * 0.12, 0.95, 1.30, 4.60, 4.69, wb[i], sisi="fkbt")
        s.rangka("belakang", -1.6)
        s.rak(3.2, 1.2, 2.6, 0.28, "toples", (170, 128, 84), tingkat=4, harga=False)
        s.k = None
        s.tanaman(-1.75, 5.2, 2.2, n=70), s.tanaman(1.75, 5.2, 2.0, n=70)
    elif k == "cukur":
        s.kulit((226, 230, 230), "ubin", plafon="panel", bawah=(70, 96, 104))
        s.panel_lampu(zs=(1.7, 3.6), xs=(-0.75, 0.75), watt=52)
        for sx, sisi in ((-1, "kiri"), (1, "kanan")):
            for z in (1.75, 3.05, 4.35):
                s.rangka(sisi, z - 0.48, 0.96)
                s.kotak(0, 0.96, 1.10, 2.15, 0, 0.03, (60, 44, 34), KAYU, sisi="fkbtu")
                s.segi([(0.05, 1.15, 0.032), (0.91, 1.15, 0.032), (0.91, 2.10, 0.032), (0.05, 2.10, 0.032)], PLESTER, (150, 170, 178), bagi=0.3)
                s.kotak(0.10, 0.86, 2.20, 2.28, 0.01, 0.07, (255, 244, 224), sisi="fkbtu", nyala=2.6)
                s.kotak(-0.06, 1.02, 0.80, 0.86, 0, 0.36, (232, 230, 226), PLESTER, sisi="fkbt"), s.kotak(0.0, 0.96, 0.40, 0.80, 0, 0.32, (92, 64, 46), KAYU, sisi="fkb")
                s.isi_rak(0.05, 0.55, 0.86, 0.2, 0.20, "botol")
                s.k = None
                cx = sx * (W / 2 - 1.0)
                s.bubut(cx, z, [(0.27, 0.012), (0.27, 0.035), (0.05, 0.05), (0.05, 0.40)], (196, 198, 202), 14)
                s.kotak(cx - 0.27, cx + 0.27, 0.42, 0.57, z - 0.26, z + 0.26, (132, 32, 28), sisi="fkbtu")
                q = cx - sx * 0.27
                s.kotak(q - 0.06, q + 0.06, 0.55, 1.20, z - 0.24, z + 0.24, (132, 32, 28), sisi="fkbt"), s.kotak(q - 0.045, q + 0.045, 1.24, 1.40, z - 0.13, z + 0.13, (132, 32, 28), sisi="fkbt")
                for d in (-0.29, 0.29):
                    s.kotak(cx - 0.22, cx + 0.22, 0.72, 0.77, z + d - 0.03, z + d + 0.03, (34, 32, 32), sisi="fkbt"), s.kotak(cx - 0.02, cx + 0.02, 0.50, 0.72, z + d - 0.015, z + d + 0.015, (196, 198, 202), sisi="fkb")
        s.rangka("belakang", -0.95)
        s.rak(1.9, 0.9, 2.3, 0.25, ["botol", "botol", "dus"], (236, 234, 230), PUTIH, 4, harga=False)
        s.k = None
        s.konter(-0.95, 0.95, 5.35, 5.80, 0.90, (92, 64, 46))
        s.gambar("belakang", 1.15, 1.35, 0.75, 0.95, (0, 10, 2, 12))
    elif k == "cuci":
        s.kulit((210, 226, 232), "ubin")
        s.panel_lampu(watt=50)
        for sx, sisi in ((-1, "kiri"), (1, "kanan")):
            s.rangka(sisi, 1.15 if sx < 0 else 1.87, 4.32 if sx < 0 else 3.60)
            for i in range(6 if sx < 0 else 5):
                for y in (0.06, 1.02):
                    a = i * 0.72
                    s.kotak(a, a + 0.69, y, y + 0.92, 0, 0.62, (232, 234, 234), sisi="fkbt", bagi=0.5)
                    s.kotak(a + 0.02, a + 0.67, y + 0.76, y + 0.90, 0.62, 0.628, (196, 202, 206), sisi="fkbt")
                    s.kotak(a + 0.42, a + 0.62, y + 0.79, y + 0.87, 0.628, 0.632, muka=LAYAR, sisi="f")
                    s.kotak(a + 0.06, a + 0.12, y + 0.80, y + 0.86, 0.628, 0.65, (60, 64, 70), sisi="fkbt")
                    for ro, c, e in ((0.235, (168, 172, 176), 0.640), (0.195, (40, 48, 56), 0.655), (0.17, (96, 112, 124), 0.650)):
                        n = 16
                        q = [(a + 0.345 + ro * math.cos(t), y + 0.40 + ro * math.sin(t), e) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
                        for m in range(0, n // 2 - 1):
                            s.segi([q[m], q[m + 1], q[n - 2 - m], q[n - 1 - m]], PUTIH, c)
                    i2 = int(r.integers(16))
                    s.segi([(a + 0.21, y + 0.27, 0.657), (a + 0.48, y + 0.27, 0.657), (a + 0.44, y + 0.42, 0.657), (a + 0.24, y + 0.38, 0.657)], sel(i2, 9))
            s.k = None
        for z in (1.9, 3.4):
            s.kotak(-0.42, 0.42, 0.012, 0.86, z, z + 1.05, (206, 212, 214), PLESTER, sisi="fkbt", bagi=0.45)
            s.kotak(-0.26, 0.18, 0.86, 1.08, z + 0.2, z + 0.66, (74, 122, 176), sisi="fkb")
            for u in range(4):
                s.kotak(-0.25 + 0.02 * u, 0.17, 1.02 + u * 0.034, 1.05 + u * 0.034, z + 0.21, z + 0.64, tx=sel(int(r.integers(16)), 9), sisi="fkbt")
        s.gambar("belakang", -0.95, 1.35, 1.0, 1.0, (4, 10, 6, 12)), s.gambar("belakang", 0.25, 1.35, 0.8, 1.0, MENU)
        for x in (-0.75, -0.25, 0.25, 0.75):
            s.kursi(x, 5.55, 1, (90, 120, 140))
    else:                                                        # layanan: loket, optik, perhiasan
        s.kulit((214, 204, 186), "ubin", bawah=(104, 74, 50))
        s.panel_lampu(xs=(-0.9, 0.9), zs=(1.7, 3.2, 5.0))
        s.konter(L + 0.15, R - 0.15, 3.95, 4.5, 1.08, (124, 86, 58), (72, 70, 68))
        for x in (-1.35, 0.0, 1.35):
            s.kasir(x, 1.08, 4.05)
        for x in (-0.68, 0.68):
            s.kotak(x - 0.02, x + 0.02, 1.08, 1.95, 4.0, 4.4, (190, 164, 104), sisi="fkbt")
        s.rangka("belakang", L + 0.2)
        s.rak(W - 0.4, 0.5, 2.5, 0.34, ["dus", "buku", "campur"], (166, 124, 82), tingkat=5, harga=False)
        s.k = None
        for sx in (-1, 1):                                                                              # lemari kaca rendah berisi perhiasan
            a, z0 = sx * 1.52, 1.25 if sx < 0 else 2.06
            s.kotak(a - 0.36, a + 0.36, 0.012, 0.80, z0, 3.25, (124, 86, 58), KAYU, sisi="fkb", bagi=0.5)
            s.kotak(a - 0.34, a + 0.34, 0.80, 0.81, z0 + 0.02, 3.23, (44, 40, 60), sel(4, 9), sisi="t")
            s.catat("cincin", a - 0.3, a + 0.3, 0.80, 0.95, z0, 3.2)
            for z in np.arange(z0 + 0.11, 3.2, 0.135):
                for d in (-0.22, -0.08, 0.06, 0.20):
                    s.kotak(a + d - 0.035, a + d + 0.035, 0.81, 0.835, z, z + 0.06, (236, 232, 224), sisi="fkbt")
                    s.bubut(a + d, z + 0.03, [(0.022, 0.836), (0.018, 0.85), (0.001, 0.852)], (228, 186, 84) if r.random() < 0.55 else (214, 220, 226), 6)
            for q in ((-0.36, z0), (0.35, z0), (-0.36, 3.24), (0.35, 3.24)):
                s.kotak(a + q[0], a + q[0] + 0.012, 0.80, 1.05, q[1], q[1] + 0.012, (190, 164, 104), sisi="fkbt")
            s.kotak(a - 0.36, a + 0.362, 1.05, 1.062, z0, z0 + 0.015, (190, 164, 104), sisi="fkbt"), s.kotak(a - 0.36, a - 0.348, 1.05, 1.062, z0, 3.25, (190, 164, 104), sisi="kbt"), s.kotak(a + 0.35, a + 0.362, 1.05, 1.062, z0, 3.25, (190, 164, 104), sisi="kbt")
        s.gambar("kiri", 1.6, 1.4, 1.0, 1.0, (2, 10, 4, 12)), s.gambar("kanan", 1.6, 1.4, 1.0, 1.0, (0, 10, 2, 12))
        s.tanaman(0.0, 2.2, 1.3, (206, 200, 190))
    return s


def etalase(s, k):
    """Pajangan di balik kaca lebar (x -1,72..0,34; z 0,18..0,88). Dipisah di berkas karena toko berpintu tengah tidak memakainya."""
    s.pajang = len(s.P)
    r = s.r
    x0, x1, z0, z1 = -1.70, 0.32, 0.20, 0.86
    kayu, putih = (176, 128, 84), (232, 228, 220)
    def panggung(h, c=kayu, tx=KAYU):
        s.kotak(x0, x1, 0.012, h, z0, z1, c, tx, sisi="fkbt", bagi=0.45)
    if k == "makan":
        panggung(0.56, (112, 76, 50))
        for x in (-1.45, -0.85, 0.05):
            s.tanaman(x, 0.62, 0.62, [(178, 96, 62), (232, 226, 214), (74, 92, 88)][int(r.integers(3))], 30) if False else None
        for x in (-1.40, -0.95, -0.50, -0.05):
            s.cangkir(x, 0.565, 0.45)
            s.bubut(x + 0.2, 0.62, [(0.07, 0.56), (0.075, 0.78), (0.05, 0.81), (0.02, 0.83)], ISI_TOPLES[int(r.integers(6))], 10)
            s.bubut(x, 0.66, [(0.10, 0.56), (0.11, 0.60), (0.001, 0.60)], putih, 12)
            s.roti(x, 0.605, 0.66, 0.075, int(r.integers(2)))
    elif k == "roti":
        for h, a, b in ((0.52, 0.20, 0.42), (0.70, 0.42, 0.64), (0.88, 0.64, 0.86)):
            s.kotak(x0, x1, 0.012, h, a, b, (222, 208, 180), KAYU, sisi="fkbt", bagi=0.45)
            for x in np.arange(x0 + 0.13, x1 - 0.08, 0.20):
                s.roti(x, h + 0.004, (a + b) / 2, r.uniform(0.072, 0.092), int(r.integers(2)))
    elif k == "pangan":
        for i, x in enumerate(np.arange(x0, x1 - 0.3, 0.41)):
            s.peti_buah(x, 0.22, 0.60, BUAH[i % 6], d=0.30), s.peti_buah(x, 0.54, 0.76, BUAH[(i + 3) % 6], d=0.30)
        s.kotak(x0, x1, 0.012, 0.46, 0.22, 0.86, (150, 112, 74), KAYU, sisi="fkb", bagi=0.5)
    elif k == "buku":
        panggung(0.50, (124, 82, 54))
        for x in np.arange(x0 + 0.06, x1 - 0.18, 0.235):
            for y, z in ((0.50, 0.34), (0.72, 0.66)):
                if y > 0.6:
                    s.kotak(x - 0.02, x + 0.20, 0.50, 0.72, z, z + 0.14, (124, 82, 54), KAYU, sisi="fkbt")
                q = int(r.integers(16))
                s.segi([(x, y + 0.005, z), (x + 0.17, y + 0.005, z), (x + 0.17, y + 0.245, z + 0.09), (x, y + 0.245, z + 0.09)], sel(q, 8))
                s.kotak(x + 0.002, x + 0.168, y + 0.004, y + 0.03, z + 0.004, z + 0.10, PALET[q % 14], sisi="kb")
    elif k in ("apotek", "cuci", "perkakas"):
        panggung(0.46, putih if k != "perkakas" else kayu, PLESTER if k != "perkakas" else KAYU)
        for x in (-1.35, -0.70, -0.05):                                                                  # piramida kemasan
            i = int(r.integers(64))
            for t in range(4):
                for j in range(4 - t):
                    a = x + (j - (4 - t) / 2) * 0.125
                    if k == "perkakas":
                        s.bubut(a + 0.06, 0.55, [(0.058, 0.462 + t * 0.125), (0.058, 0.580 + t * 0.125)], n=10, tx=sel(i % 16, 4))
                        s.segi([(a + 0.004, 0.581 + t * 0.125, 0.49), (a + 0.116, 0.581 + t * 0.125, 0.49), (a + 0.116, 0.581 + t * 0.125, 0.61), (a + 0.004, 0.581 + t * 0.125, 0.61)], PUTIH, (170, 172, 176))
                    else:
                        s.kotak(a, a + 0.12, 0.462 + t * 0.16, 0.618 + t * 0.16, 0.48, 0.60, PALET[i % 14], muka=sel(i), sisi="fkbt")
    elif k == "busana":
        panggung(0.30, (206, 198, 186), PLESTER)
        for x, i, j in ((-1.40, 5, 4), (-0.72, 11, 0), (-0.04, 1, 7)):
            s.boneka(x, 0.52, i, j, 0.30)
    elif k == "bunga":
        wb = [(226, 60, 70), (244, 190, 60), (240, 236, 230), (206, 110, 170), (240, 130, 60)]
        for h, a, b in ((0.42, 0.20, 0.52), (0.66, 0.52, 0.86)):
            s.kotak(x0, x1, 0.012, h, a, b, (150, 112, 74), KAYU, sisi="fkbt", bagi=0.45)
            for x in np.arange(x0 + 0.17, x1 - 0.1, 0.30):
                z, c = (a + b) / 2, wb[int(r.integers(5))]
                s.bubut(x, z, [(0.075, h), (0.10, h + 0.20), (0.09, h + 0.20)], [(168, 174, 176), (176, 96, 64), (70, 76, 74)][int(r.integers(3))], 10)
                for _ in range(12):
                    t, q = r.uniform(0, 6.28), r.uniform(0.0, 0.13)
                    px, pz, y = x + math.cos(t) * q, z + math.sin(t) * q, h + 0.20 + r.uniform(0.08, 0.28)
                    s.bubut(px, pz, [(0.010, y - 0.012), (0.038, y + 0.014), (0.028, y + 0.036), (0.001, y + 0.040)], np.clip(np.array(c) * r.uniform(0.8, 1.12), 0, 255) if r.random() < 0.75 else (86, 130, 66), 6)
                    g = y - r.uniform(0.04, 0.12)
                    s.segi([(px - 0.05, g, pz - 0.01), (px, g - 0.02, pz - 0.03), (px + 0.05, g + 0.03, pz - 0.01), (px, g + 0.03, pz + 0.01)], PUTIH, (80, 124, 58))
    elif k == "cukur":
        panggung(0.46, (92, 64, 46))
        s.k = (np.array([-1.55, 0.0, 0.72]), np.array([1.0, 0, 0]), np.array([0, 0, -1.0]))
        s.isi_rak(0.0, 0.62, 0.462, 0.3, 0.26, "botol"), s.isi_rak(0.80, 1.60, 0.462, 0.3, 0.26, "botol")
        s.k = None
        for i in range(10):                                                                              # tiang cukur bergaris
            s.bubut(-0.80, 0.52, [(0.055, 0.50 + i * 0.055), (0.055, 0.555 + i * 0.055)], [(214, 40, 36), (244, 242, 236), (34, 66, 150), (244, 242, 236)][i % 4], 12)
        s.bubut(-0.80, 0.52, [(0.075, 1.05), (0.075, 1.09), (0.04, 1.14), (0.001, 1.15)], (200, 202, 206), 12)
    else:
        panggung(0.60, (52, 48, 70), PLESTER)
        for x in np.arange(x0 + 0.16, x1 - 0.08, 0.27):
            for z, h in ((0.38, 0.05), (0.66, 0.16)):
                s.bubut(x, z, [(0.055, 0.60), (0.055, 0.60 + h), (0.001, 0.601 + h)], (238, 234, 226), 12)
                s.bubut(x, z, [(0.030, 0.602 + h), (0.034, 0.615 + h), (0.026, 0.63 + h), (0.001, 0.632 + h)], (228, 186, 84) if r.random() < 0.6 else (214, 220, 226), 10)


def semua_toko(no):
    """0..10 toko sedalam 6 m, 11..21 toko pendek, 22..32 toko sudut (toko_ragam.py)."""
    n = len(TOKO)
    if no >= n:
        import toko_ragam
        s = (toko_ragam.pendek if no < 2 * n else toko_ragam.sudut)(TOKO[no % n])
        s.pajang = len(s.P)
        return s
    s = toko(TOKO[no])
    b = list(s.barang)
    etalase(s, TOKO[no])
    s.barang = b
    return s


def simpan(folder, pilih):
    """Toko.bin (gzip): per toko titik (float32 x 3), uv (float32 x 2), cahaya lampu dan siang (uint8 x 4, disimpan sebagai akar(x / 4)), lalu indeks int32.
    "pajang" = indeks pertama milik etalase, "belakang" = indeks pertama milik segi yang hanya digambar saat pemain di dalam, "belakang_e" = bagian dari itu yang milik etalase, "halang" = petak 10 cm yang tidak bisa diinjak."""
    import base64
    import gzip
    for no in pilih:
        s = semua_toko(no)
        q = s.jadi()
        np.savez_compressed(f"/tmp/toko_{no}.npz", **q)
        print(no, TOKO[no % len(TOKO)], "titik", len(q["v"]), "segitiga", len(q["f"]), "belakang", len(q["f"]) - int(q["belakang"]) // 3, "barang", len(s.barang), flush=True)
    J, o, isi = [], 0, []
    import toko_ragam
    def punggung_etalase(no):
        """Indeks pertama punggung milik etalase; punggung diurutkan menurut urutan dibuat, jadi milik etalase selalu di ujung."""
        s = semua_toko(no)
        return -6 * sum(s.blk[s.pajang:])
    for no in range(3 * len(TOKO) + len(toko_ragam.RUPA)):                                              # sesudah 33 ruangan: barang yang bisa diambil
        brg = no - 3 * len(TOKO)
        q = toko_ragam.ringan(toko_ragam.rupa(toko_ragam.RUPA[brg])) if brg >= 0 else np.load(f"/tmp/toko_{no}.npz")
        J.append({"nama": toko_ragam.RUPA[brg] if brg >= 0 else TOKO[no % len(TOKO)], "o": o, "v": len(q["v"]), "i": int(q["f"].size), "pajang": int(q["pajang"]), "belakang": int(q["belakang"]), "belakang_e": int(q["f"].size) + (punggung_etalase(no) if brg < 0 else 0), "D": float(q["D"]), "sudut": bool(q["sudut"]),
                  "halang": base64.b64encode(q["halang"].tobytes()).decode(), "barang": json.loads(str(q["barang"]))})
        for x in ((np.round(q["v"] * 4096) / 4096).astype("<f4"), (np.round(q["uv"] * 16384) / 16384).astype("<f4"), np.pad(q["a"], ((0, 0), (0, 1)), constant_values=255), np.pad(q["b"], ((0, 0), (0, 1)), constant_values=255), q["f"].astype("<i4")):
            b = np.ascontiguousarray(x).tobytes()
            isi.append(b)
            o += len(b)
    with open(os.path.join(folder, "Toko.bin"), "wb") as f:
        f.write(gzip.compress(b"".join(isi), 9, mtime=0))
    json.dump({"besar": o, "toko": J}, open(os.path.join(folder, "Toko.json"), "w"), separators=(",", ":"))
    print("byte", o, os.path.getsize(os.path.join(folder, "Toko.bin")))


def foto(no, keluar, letak=None, S=768, dalam=False):
    """Gambar toko jadi (lampu + sebagian siang). letak None = kamera T_Ruang, selain itu (x, y, z, sasaran x, y, z, lensa) untuk memeriksa."""
    q = np.load(f"/tmp/toko_{no}.npz")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    me = bpy.data.meshes.new("t")
    me.from_pydata((q["v"] * [1, 1, -1])[:, [0, 2, 1]].tolist(), [], q["f"].tolist())
    f = q["f"].ravel()
    uv = me.uv_layers.new(name="u")
    uv.data.foreach_set("uv", (q["uv"][f] * [1, -1] + [0, 1]).astype(np.float32).ravel())
    a, b = ((q[k] / 255.0) ** 2 * 4.0 for k in "ab")
    c = me.color_attributes.new("c", "FLOAT_COLOR", "POINT")
    c.data.foreach_set("color", np.concatenate([(a + b * 0.30 if letak is None else a * [1.0, 0.92, 0.80] + b * 0.30), np.ones((len(a), 1))], 1).astype(np.float32).ravel())
    ob = bpy.data.objects.new("t", me)
    sc.collection.objects.link(ob)
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    o, e, g, k, x = (t.nodes.new("ShaderNode" + n) for n in ("OutputMaterial", "Emission", "TexImage", "VertexColor", "Mix"))
    g.image = bpy.data.images.load(LEMBAR)
    k.layer_name = "c"
    x.data_type, x.blend_type = "RGBA", "MULTIPLY"
    x.inputs[0].default_value = 1.0
    t.links.new(g.outputs[0], x.inputs[6]), t.links.new(k.outputs[0], x.inputs[7]), t.links.new(x.outputs[2], e.inputs[0]), t.links.new(e.outputs[0], o.inputs[0])
    me.materials.append(m)
    cd = bpy.data.cameras.new("K")
    co = bpy.data.objects.new("K", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    if letak is None:
        co.location, co.rotation_euler = (0, -D, H / 2), (math.pi / 2, 0, 0)
        cd.sensor_fit, cd.sensor_width, cd.lens, cd.clip_start = "HORIZONTAL", 36.0, 36.0 * D / W, D * 0.985
        sc.render.pixel_aspect_x = W / H
        sc.render.resolution_x = sc.render.resolution_y = S
    else:
        from mathutils import Vector
        p, s_ = Vector((letak[0], letak[2], letak[1])), Vector((letak[3], letak[5], letak[4]))
        co.location, co.rotation_euler, cd.lens = p, (s_ - p).to_track_quat("-Z", "Y").to_euler(), letak[6]
        sc.render.resolution_x, sc.render.resolution_y = S * 4 // 3, S
    sc.render.engine = "CYCLES"
    sc.cycles.device, sc.cycles.samples, sc.cycles.max_bounces = "CPU", 24, 0
    sc.view_settings.view_transform = "Standard"
    if dalam:                                                    # kedalaman / D untuk alfa T_Ruang, sama dengan ruang_dalam.py
        t.nodes.clear()
        z, e, o, k = (t.nodes.new("ShaderNode" + n) for n in ("CameraData", "Emission", "OutputMaterial", "Math"))
        k.operation = "MULTIPLY_ADD"
        k.inputs[1].default_value, k.inputs[2].default_value = 1.0 / D, -1.0
        t.links.new(z.outputs["View Z Depth"], k.inputs[0]), t.links.new(k.outputs[0], e.inputs[0]), t.links.new(e.outputs[0], o.inputs[0])
        sc.cycles.samples, sc.cycles.pixel_filter_type, sc.cycles.filter_width = 1, "BOX", 0.01
        sc.view_settings.view_transform = "Raw"
        q = sc.render.image_settings
        q.file_format, q.color_mode, q.color_depth = "PNG", "BW", "16"
    sc.render.filepath = keluar
    bpy.ops.render.render(write_still=True)


def ruang(berkas):
    """Ganti lapis 12..22 di T_Ruang.webp (toko jauh) dengan gambar dan kedalaman toko yang sama, supaya pergantiannya tidak terlihat."""
    from PIL import Image
    im = np.array(Image.open(berkas))
    for no in range(len(TOKO)):
        foto(no, "/tmp/_r.png"), foto(no, "/tmp/_z.png", dalam=True)
        c = np.asarray(Image.open("/tmp/_r.png").convert("RGB"))
        z = np.clip(np.round(np.asarray(Image.open("/tmp/_z.png")).astype(float) / 65535 * 254) + 1, 1, 255).astype(np.uint8)
        y, x = (no + 12) // 6 * 768, (no + 12) % 6 * 768
        im[y:y + 768, x:x + 768] = np.dstack([c, z])
    Image.fromarray(im).save(berkas, quality=95, exact=True)


def blend(berkas):
    """Semua toko berjajar dalam satu berkas Blender: warna titik "lampu" dan "siang" adalah cahaya yang dipakai game."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m = bpy.data.materials.new("Toko")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    o, e, g, k, x = (t.nodes.new("ShaderNode" + n) for n in ("OutputMaterial", "Emission", "TexImage", "VertexColor", "Mix"))
    g.image = bpy.data.images.load(LEMBAR)
    g.image.filepath = "//../../godot/assets/kota/T_Toko.webp"
    k.layer_name, x.data_type, x.blend_type = "lampu", "RGBA", "MULTIPLY"
    x.inputs[0].default_value = 1.0
    t.links.new(g.outputs[0], x.inputs[6]), t.links.new(k.outputs[0], x.inputs[7]), t.links.new(x.outputs[2], e.inputs[0]), t.links.new(e.outputs[0], o.inputs[0])
    for no, nm in enumerate(TOKO):
        q = np.load(f"/tmp/toko_{no}.npz")
        me = bpy.data.meshes.new("SM_toko_" + nm)
        me.from_pydata((q["v"] * [1, 1, -1])[:, [0, 2, 1]].tolist(), [], q["f"].tolist())
        me.uv_layers.new(name="u").data.foreach_set("uv", (q["uv"][q["f"].ravel()] * [1, -1] + [0, 1]).astype(np.float32).ravel())
        for a, b in (("lampu", "a"), ("siang", "b")):
            c = (q[b] / 255.0) ** 2 * 4.0
            me.color_attributes.new(a, "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel())
        me.materials.append(m)
        ob = bpy.data.objects.new(me.name, me)
        ob.location.x = no * 5.0
        bpy.context.scene.collection.objects.link(ob)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(berkas), compress=True)


if __name__ == "__main__":
    sys.modules["toko_nyata"] = sys.modules["__main__"]
    if sys.argv[1] == "blend":
        blend(sys.argv[2])
    elif sys.argv[1] == "ruang":
        ruang(sys.argv[2])
    elif sys.argv[1] == "foto":
        for no in [int(q) for q in sys.argv[3].split(",")]:
            foto(no, f"{sys.argv[2]}/d{no:02d}.png", None if len(sys.argv) < 5 else [float(x) for x in sys.argv[4].split(",")], 560)
    else:
        simpan(sys.argv[1], [] if sys.argv[2:] == ["kemas"] else [int(q) for q in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(3 * len(TOKO)))
