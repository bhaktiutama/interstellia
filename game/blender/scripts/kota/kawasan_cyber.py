"""Papan neon dan perabot kawasan cyberpunk New York (docs/app/kawasan-new-york.md). Semua merek karangan sendiri.

python -E -s kawasan_cyber.py <folder>      menulis KawasanCyber.glb dan KawasanCyber.blend

Papan bilah: z = keluar dari dinding, mukanya menghadap +x dan -x. Papan muka dan layar: menghadap +z, x = 0 di tengah.
Huruf tabung digambar dari goresan sendiri (GORES) sebagai pipa kaca; huruf padat dari fon terbuka (Inter, Unifont) yang diberi tebal.
Bahan 15 = layar iklan: UV titiknya menunjuk petak di T_Iklan.webp (kawasan_iklan.py).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np

import benda
from benda import BAJA, BETON, CAT, KACA, KAIN, KARET, KAYU, KROM, NYALA, TUANG, Benda

LAYAR = 15
HURUF = "/home/claude/interstellia/game/godot/assets/huruf/"
FON = {"tebal": HURUF + "InterDisplay-SemiBold.otf", "piksel": "/usr/share/fonts/opentype/unifont/unifont.otf"}
KUNING, MERAH, HIJAU, SIAN, UNGU, PUTIH, JINGGA, MAWAR = (255, 176, 40), (255, 34, 22), (140, 255, 40), (20, 214, 255), (150, 60, 255), (255, 236, 210), (255, 96, 14), (255, 40, 120)
HITAM, ARANG, KARAT, BESI = (22, 23, 26), (44, 46, 50), (96, 52, 32), (92, 95, 98)

GORES = {
    "A": [[(0, 0), (0, 4), (2, 6), (4, 4), (4, 0)], [(0, 2.4), (4, 2.4)]], "B": [[(0, 3.2), (0, 6), (3, 6), (4, 5.2), (4, 4), (3, 3.2), (0, 3.2), (0, 0), (3, 0), (4, 0.9), (4, 2.3), (3, 3.2)]],
    "C": [[(4, 4.8), (3, 6), (1, 6), (0, 4.8), (0, 1.2), (1, 0), (3, 0), (4, 1.2)]], "D": [[(0, 0), (0, 6), (2.4, 6), (4, 4.4), (4, 1.6), (2.4, 0), (0, 0)]],
    "E": [[(4, 6), (0, 6), (0, 0), (4, 0)], [(0, 3.1), (3, 3.1)]], "F": [[(4, 6), (0, 6), (0, 0)], [(0, 3.1), (3, 3.1)]],
    "G": [[(4, 4.8), (3, 6), (1, 6), (0, 4.8), (0, 1.2), (1, 0), (3, 0), (4, 1.2), (4, 2.8), (2.2, 2.8)]], "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(2, 0), (2, 6)]], "J": [[(3.4, 6), (3.4, 1.2), (2.4, 0), (1, 0), (0, 1.2)]], "K": [[(0, 0), (0, 6)], [(4, 6), (0, 2.6)], [(1.3, 3.7), (4, 0)]], "L": [[(0, 6), (0, 0), (4, 0)]],
    "M": [[(0, 0), (0, 6), (2, 3), (4, 6), (4, 0)]], "N": [[(0, 0), (0, 6), (4, 0), (4, 6)]], "O": [[(1, 0), (0, 1.2), (0, 4.8), (1, 6), (3, 6), (4, 4.8), (4, 1.2), (3, 0), (1, 0)]],
    "P": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 3.8), (3, 2.8), (0, 2.8)]], "Q": [[(1, 0), (0, 1.2), (0, 4.8), (1, 6), (3, 6), (4, 4.8), (4, 1.2), (3, 0), (1, 0)], [(2.6, 1.6), (4.2, -0.3)]],
    "R": [[(0, 0), (0, 6), (3, 6), (4, 5), (4, 3.8), (3, 2.8), (0, 2.8)], [(2, 2.8), (4, 0)]], "S": [[(4, 5), (3, 6), (1, 6), (0, 5), (0, 4), (1, 3.1), (3, 2.9), (4, 2), (4, 1), (3, 0), (1, 0), (0, 1)]],
    "T": [[(0, 6), (4, 6)], [(2, 6), (2, 0)]], "U": [[(0, 6), (0, 1.2), (1, 0), (3, 0), (4, 1.2), (4, 6)]], "V": [[(0, 6), (2, 0), (4, 6)]], "W": [[(0, 6), (0.8, 0), (2, 3.6), (3.2, 0), (4, 6)]],
    "X": [[(0, 0), (4, 6)], [(0, 6), (4, 0)]], "Y": [[(0, 6), (2, 3), (4, 6)], [(2, 3), (2, 0)]], "Z": [[(0, 6), (4, 6), (0, 0), (4, 0)]],
    "2": [[(0, 4.8), (1, 6), (3, 6), (4, 4.8), (4, 3.8), (0, 0), (4, 0)]], "4": [[(3, 0), (3, 6), (0, 1.8), (4, 1.8)]], "9": [[(4, 3), (1, 3), (0, 4), (0, 5), (1, 6), (3, 6), (4, 5), (4, 1.2), (3, 0), (1, 0)]],
    "&": [[(4, 0), (0.8, 4.2), (0.8, 5.3), (1.6, 6), (2.6, 5.3), (2.4, 4.2), (0.3, 2.2), (0.3, 0.9), (1.3, 0), (2.6, 0.3), (4, 2.4)]], "-": [[(0.6, 3), (3.4, 3)]], " ": []}


def lengkung(p, r=0.7):
    """Tumpulkan sudut goresan seperti pipa kaca yang dibengkokkan."""
    p = np.asarray(p, float)
    if len(p) < 3:
        return p
    tutup = np.allclose(p[0], p[-1])
    o = [] if tutup else [p[0]]
    n = len(p) - 1
    for i in range(0 if tutup else 1, n):
        a, b, c = p[i - 1] if i else p[n - 1], p[i], p[i + 1]
        u, v = a - b, c - b
        ru, rv = min(r, np.linalg.norm(u) * 0.45), min(r, np.linalg.norm(v) * 0.45)
        A, C = b + u / np.linalg.norm(u) * ru, b + v / np.linalg.norm(v) * rv
        o += [A, 0.25 * A + 0.5 * b + 0.25 * C, C]
    o += [o[0]] if tutup else [p[-1]]
    return np.array(o)


def goresan(m, P, z, r, warna):
    """Satu pipa neon dari titik (x, y)."""
    m.warna = warna
    J = np.column_stack([np.asarray(P, float), np.full(len(P), z)])
    if m.rinci:
        m.pipa(J, r, NYALA, 6, False)
    else:                                                    # pita datar menghadap keluar
        for a, b in zip(J[:-1], J[1:]):
            d = b - a
            l = np.linalg.norm(d)
            if l < 1e-6:
                continue
            q = np.array([-d[1], d[0], 0]) / l * r
            e = d / l * r * 0.5
            m.segi([a - q - e, b - q + e, b + q + e, a + q - e], NYALA)


def tabung(m, teks, x, y, z, h, warna, r=None, rapat=1.45, lebar=0.62, tengah=True, ganda=None):
    """Tulisan pipa neon setinggi h; ganda = warna garis tepi kedua di luar huruf."""
    sk = h / 6
    lb = 4 * sk * lebar / 0.667
    lk = lb * rapat
    r = r or h * 0.030
    maju = [lk * (0.52 if c == "I" and len(teks) > 1 else 0.62 if c == " " else 1.0) for c in teks]
    L = sum(maju) - (lk - lb)
    x0 = x - L / 2 if tengah else x
    for i, c in enumerate(teks):
        for g in GORES[c]:
            p = lengkung(g) * [lb / 4, sk] + [x0 + sum(maju[:i]) - (lb * 0.36 if c == "I" and len(teks) > 1 else 0), y]
            goresan(m, p, z, r, warna)
            if m.rinci and i % 2 == 0:                       # penyangga kaca
                w = m.warna
                m.warna = BESI
                m.kotak(p[0][0] - 0.01, p[0][0] + 0.01, p[0][1] - 0.01, p[0][1] + 0.01, z - 0.09, z, BAJA, 0, "zZ")
                m.warna = w
    return L


_F = {}


def padat(m, teks, x, y, z, h, warna, fon="tebal", tebal=0.05, sisi=HITAM, tegak=False, k=NYALA):
    """Huruf padat bertebal: muka menyala, sisi gelap. y = garis dasar, h = tinggi huruf besar. Hasil: lebar."""
    if fon not in _F:
        _F[fon] = bpy.data.fonts.load(FON[fon])
    c = bpy.data.curves.new("t", "FONT")
    c.font, c.body, c.align_x, c.resolution_u = _F[fon], teks, "CENTER", 3 if m.rinci else 1
    c.size = h / (0.727 if fon == "tebal" else 0.625)
    ob = bpy.data.objects.new("t", c)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = ob.to_mesh()
    V = np.array([v.co[:] for v in me.vertices])
    me.calc_loop_triangles()
    T = [tuple(t.vertices) for t in me.loop_triangles]
    tepi = {}
    for t in T:
        for i in range(3):
            e = (t[i], t[(i + 1) % 3])
            tepi[tuple(sorted(e))] = None if tuple(sorted(e)) in tepi else e
    lb = np.ptp(V[:, 0]) if len(V) else 0.0
    V = V + [x, y, 0]
    m.warna = warna
    for t in T:
        p = [(*V[i][:2], z + tebal) for i in t]
        if np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[2] < 0:
            p = p[::-1]
        m.segi(p, k)
    if m.rinci and tebal > 0:
        m.warna = sisi
        for e in tepi.values():
            if e is None:
                continue
            a, b = V[e[0]][:2], V[e[1]][:2]
            m.segi([(*a, z), (*b, z), (*b, z + tebal), (*a, z + tebal)], CAT)
            m.segi([(*b, z), (*a, z), (*a, z + tebal), (*b, z + tebal)], CAT)
    ob.to_mesh_clear()
    bpy.data.objects.remove(ob)
    bpy.data.curves.remove(c)
    return lb


def bingkai(m, x0, x1, y0, y1, z, r, warna, sudut=0.12):
    goresan(m, lengkung([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], sudut), z, r, warna)


def lampu_kecil(m, P, z, r, warna):
    m.warna = warna
    for x, y in P:
        if m.rinci:
            m.bubut([(r, 0), (r * 0.8, r * 0.7), (0.001, r)], NYALA, 6, (x, y, z), "z")
        else:
            m.segi([(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)], NYALA)


def dua_muka(m, zc, gambar):
    """Gambar isi papan di kedua muka bilah: kerangka lokal x = mendatar, y = atas, z = keluar dari muka."""
    m.di((0, 0, zc), yaw=math.pi / 2)
    gambar(1)
    m.di((0, 0, zc), yaw=-math.pi / 2)
    gambar(-1)
    m.di()


def kotak_bilah(m, w, y0, y1, t, warna=ARANG, celah=0.35, b=0.03, lengan=3):
    """Badan papan bilah dari z = celah sampai celah + w, setebal t, dengan lengan besi dan kabel ke dinding."""
    m.warna = warna
    m.kotak(-t / 2, t / 2, y0, y1, celah, celah + w, CAT, b, "")
    m.warna = BESI
    n = lengan if m.rinci else 2
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n
        m.kotak(-0.035, 0.035, y - 0.035, y + 0.035, 0, celah, BAJA, 0, "zZ")
        if m.rinci:
            m.batang((0, y + 0.55, 0.02), (0, y + 0.05, celah), 0.014, BAJA, 5)
            m.kotak(-0.12, 0.12, y - 0.14, y + 0.14, 0, 0.018, BAJA, 0.004, "z")
    if m.rinci:
        m.warna = HITAM
        t_ = np.linspace(0, 1, 8)
        m.pipa(np.stack([0.06 + 0 * t_, y1 - 0.2 + 0.3 * np.sin(t_ * 2.2), celah * (1 - t_)], 1), 0.014, KARET, 5)


# ---------------------------------------------------------------- papan bilah
def b_hotel(r):
    m = Benda("cy_b_hotel", r)
    kotak_bilah(m, 1.35, 0, 9.6, 0.30, (58, 22, 20), lengan=4)

    def isi(sg):
        z = 0.15 + 0.06
        tabung(m, "HOTEL", 0, 8.90, z, 0.36, PUTIH, 0.013, 1.32, 0.50)
        for i, c in enumerate("PERIGEE"):
            tabung(m, c, 0, 7.45 - i * 0.98, z, 0.74, KUNING, 0.026)
        bingkai(m, -0.60, 0.60, 0.10, 8.62, z - 0.02, 0.016, MERAH, 0.25)
        lampu_kecil(m, [(0, 0.95), (-0.28, 0.70), (0.28, 0.70), (0, 0.45)], 0.15, 0.05, PUTIH)
    dua_muka(m, 0.35 + 0.675, isi)
    return m


def b_mi(r):
    """NOODLES: tiap huruf di cakram susu yang menyala, seperti lampion pipih bertumpuk."""
    m = Benda("cy_b_mi", r)
    m.warna = BESI
    m.kotak(-0.04, 0.04, -0.1, 6.5, 0.98, 1.06, BAJA, 0, "")
    for y in (0.6, 3.2, 5.8):
        m.kotak(-0.03, 0.03, y - 0.03, y + 0.03, 0, 0.99, BAJA, 0, "z")
    for i, c in enumerate("NOODLES"):
        y = 5.75 - i * 0.92
        m.warna = (120, 20, 14)
        m.bubut([(0.001, -0.13), (0.40, -0.13), (0.43, -0.10), (0.43, 0.10), (0.40, 0.13), (0.001, 0.13)], CAT, 24, (0, y, 1.02), "x")

        def isi(sg):
            m.warna = (255, 120, 60)
            a = np.linspace(0, 2 * np.pi, 21 if m.rinci else 9)[:-1]
            m.segi([(0.375 * math.cos(q), y + 0.375 * math.sin(q), 0.134) for q in a], NYALA)
            padat(m, c, 0, y - 0.21, 0.137, 0.42, (60, 6, 4), tebal=0.004, k=CAT)
        dua_muka(m, 1.02, isi)
    return m


def b_karaoke(r):
    """KARAOKE: panel LED piksel hijau berbingkai tebal."""
    m = Benda("cy_b_karaoke", r)
    kotak_bilah(m, 1.15, 0, 7.4, 0.34, HITAM, lengan=3, b=0.05)

    def isi(sg):
        for i, c in enumerate("KARAOKE"):
            padat(m, c, 0, 6.38 - i * 0.92, 0.172, 0.70, HIJAU, "piksel", 0.012)
        padat(m, "5F", 0, 0.16, 0.172, 0.38, MAWAR, "piksel", 0.012)
        bingkai(m, -0.52, 0.52, 0.06, 7.32, 0.185, 0.014, MAWAR, 0.05)
    dua_muka(m, 0.35 + 0.575, isi)
    return m


def b_24(r):
    """24H dengan panah lampu bohlam menunjuk ke bawah."""
    m = Benda("cy_b_24", r)
    kotak_bilah(m, 1.7, 1.15, 2.75, 0.26, (30, 44, 52), lengan=2)
    m.warna = (150, 100, 20)

    def isi(sg):
        tabung(m, "24H", 0, 1.52, 0.19, 0.86, SIAN, 0.030, 1.30, 0.50)
        bingkai(m, -0.76, 0.76, 1.24, 2.66, 0.17, 0.012, SIAN, 0.2)
        q = [(-0.32, 1.15), (0.32, 1.15), (0.32, 0.62), (0.68, 0.62), (0.0, -0.06), (-0.68, 0.62), (-0.32, 0.62), (-0.32, 1.15)]
        m.warna = (120, 74, 12)
        for a in ([0, 1, 2, 6], [5, 4, 3]):
            p = [(q[i][0], q[i][1], 0.10) for i in a]
            m.segi(p[::-1] if np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[2] < 0 else p, CAT)
        L = []
        for a, b in zip(q[:-1], q[1:]):
            n = max(1, int(math.dist(a, b) / 0.17))
            L += [(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n) for j in range(n)]
        lampu_kecil(m, [(x * 0.90, 0.62 + (y - 0.62) * 0.90) for x, y in L], 0.105, 0.036, KUNING)
    dua_muka(m, 0.35 + 0.85, isi)
    return m


def ngengat(m, cx, cy, z, s, w1, w2):
    """Ngengat bulan: sayap atas, sayap bawah berekor, dan badan; gambar sendiri."""
    A = [(0.05, 0.10), (0.35, 0.62), (0.95, 0.86), (1.20, 0.72), (0.98, 0.28), (0.55, 0.02), (0.05, 0.0)]
    B = [(0.05, -0.02), (0.60, -0.06), (0.80, -0.32), (0.62, -0.62), (0.70, -1.05), (0.58, -1.28), (0.48, -0.95), (0.30, -0.52), (0.05, -0.22)]
    for sg in (-1, 1):
        for P, w in ((A, w1), (B, w1)):
            goresan(m, lengkung([(cx + sg * x * s, cy + y * s) for x, y in P], 0.12 * s), z, 0.022 * max(s, 0.6), w)
        for (x, y), q in (((0.72, 0.52), 0.12), ((0.50, -0.30), 0.08)):
            a = np.linspace(0, 2 * np.pi, 9)
            goresan(m, [(cx + sg * (x + q * math.cos(t)) * s, cy + (y + q * math.sin(t)) * s) for t in a], z, 0.018 * max(s, 0.6), w2)
        goresan(m, [(cx + sg * 0.03 * s, cy + 0.16 * s), (cx + sg * 0.16 * s, cy + 0.42 * s), (cx + sg * 0.34 * s, cy + 0.46 * s)], z, 0.012 * max(s, 0.6), w2)
    goresan(m, [(cx, cy + 0.16 * s), (cx, cy - 0.42 * s)], z, 0.035 * max(s, 0.6), w2)


def b_ngengat(r):
    m = Benda("cy_b_ngengat", r)
    kotak_bilah(m, 1.2, 0, 7.2, 0.26, (34, 24, 52), lengan=3)

    def isi(sg):
        ngengat(m, 0, 8.05, 0.0, 0.72, HIJAU, PUTIH) if sg > 0 else None
        for i, c in enumerate("LUNAMOTH"):
            tabung(m, c, 0, 6.42 - i * 0.80 - (0.18 if i > 3 else 0), 0.19, 0.56, UNGU if i < 4 else MAWAR, 0.022)
        bingkai(m, -0.52, 0.52, 0.08, 7.12, 0.17, 0.012, SIAN, 0.4)
    dua_muka(m, 0.35 + 0.6, isi)
    m.warna = BESI
    m.batang((0, 7.2, 0.95), (0, 8.8, 0.95), 0.02, BAJA)
    return m


def b_baterai(r):
    """BATTERY SWAP: bilah hijau asam dengan petir dan sel baterai yang terisi."""
    m = Benda("cy_b_baterai", r)
    kotak_bilah(m, 1.0, 0, 5.4, 0.22, (18, 26, 20), lengan=2)

    def isi(sg):
        for i, c in enumerate("SWAP"):
            padat(m, c, 0, 2.62 - i * 0.70, 0.112, 0.50, HIJAU, tebal=0.03)
        p = [(-0.10, 5.2), (0.26, 5.2), (0.08, 4.62), (0.30, 4.62), (-0.18, 3.78), (-0.02, 4.38), (-0.24, 4.38)]
        m.warna = KUNING
        for a in ((0, 6, 5, 2, 1), (5, 4, 3, 2)):
            q = [(p[i][0], p[i][1], 0.135) for i in a]
            m.segi(q[::-1] if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[2] < 0 else q, NYALA)
        padat(m, "BATTERY", 0, 3.40, 0.112, 0.17, PUTIH, tebal=0.01)
        bingkai(m, -0.44, 0.44, 0.10, 5.32, 0.125, 0.012, HIJAU, 0.06)
    dua_muka(m, 0.35 + 0.5, isi)
    return m


def b_kapsul(r):
    """CAPSULE INN: kotak susu bersudut bulat yang menyala penuh."""
    m = Benda("cy_b_kapsul", r)
    W, H, t = 1.1, 6.4, 0.30
    a = np.linspace(0, np.pi, 11 if r else 5)
    q = [(W / 2 * math.cos(x), H - W / 2 + W / 2 * math.sin(x)) for x in a] + [(-W / 2 * math.cos(x), W / 2 - W / 2 * math.sin(x)) for x in a]
    m.warna = (196, 200, 202)
    for i in range(len(q)):                                  # pelek keliling
        p0, p1 = q[i], q[(i + 1) % len(q)]
        m.segi([(t / 2, p0[1], 0.90 - p0[0]), (-t / 2, p0[1], 0.90 - p0[0]), (-t / 2, p1[1], 0.90 - p1[0]), (t / 2, p1[1], 0.90 - p1[0])], CAT)
        m.segi([(-t / 2, p0[1], 0.90 - p0[0]), (t / 2, p0[1], 0.90 - p0[0]), (t / 2, p1[1], 0.90 - p1[0]), (-t / 2, p1[1], 0.90 - p1[0])], CAT)

    def isi(sg):
        m.warna = (150, 196, 224)
        m.segi([(x * 0.93, H / 2 + (y - H / 2) * 0.985, t / 2 - 0.02) for x, y in q], NYALA)
        for i, c in enumerate("CAPSULE"):
            padat(m, c, 0, 5.35 - i * 0.60, t / 2 - 0.018, 0.42, (10, 30, 70), tebal=0.006, k=CAT)
        padat(m, "INN", 0, 0.72, t / 2 - 0.018, 0.36, (150, 20, 20), tebal=0.006, k=CAT)
    dua_muka(m, 0.90, isi)
    m.warna = BESI
    for y in (1.0, 3.2, 5.4):
        m.kotak(-0.03, 0.03, y - 0.03, y + 0.03, 0, 0.36, BAJA, 0, "zZ")
    return m


def b_gadai(r):
    """PAWN: huruf padat keemasan di rangka tangga besi terbuka."""
    m = Benda("cy_b_gadai", r)
    m.warna = KARAT
    for z in (0.35, 1.45):
        m.kotak(-0.04, 0.04, 0, 5.0, z - 0.04, z + 0.04, BAJA, 0, "")
    for i in range(6):
        y = 0.1 + i * 0.96
        m.kotak(-0.025, 0.025, y - 0.025, y + 0.025, 0, 1.45, BAJA, 0, "z")
        if r and i < 5:
            m.batang((0, y, 0.35), (0, y + 0.96, 1.45), 0.012, BAJA, 5)

    def isi(sg):
        for i, c in enumerate("PAWN"):
            m.warna = (64, 26, 18)
            m.bidang(-0.50, 0.50, 4.04 - i * 1.02, 5.02 - i * 1.02, 0.03, CAT)
            padat(m, c, 0, 4.14 - i * 1.02, 0.05, 0.78, KUNING, tebal=0.09, sisi=(60, 40, 12))
        goresan(m, [(0.62, 0.15), (0.62, 4.9)], 0.10, 0.016, MERAH)
        goresan(m, [(-0.62, 0.15), (-0.62, 4.9)], 0.10, 0.016, MERAH)
    dua_muka(m, 0.90, isi)
    return m


# ---------------------------------------------------------------- papan di muka dinding (y = 0 di garis bawah papan)
def rel(m, x0, x1, y, z=0.0, warna=ARANG):
    m.warna = warna
    m.kotak(x0, x1, y - 0.05, y + 0.05, z + 0.08, z + 0.16, CAT, 0.01, "")
    for x in np.linspace(x0 + 0.3, x1 - 0.3, 3):
        m.kotak(x - 0.03, x + 0.03, y - 0.03, y + 0.03, z, z + 0.09, BAJA, 0, "zZ")


def m_volt(r):
    m = Benda("cy_m_volt", r)
    m.warna = HITAM
    m.kotak(-2.9, 2.9, 0, 1.25, 0.02, 0.14, CAT, 0.02, "z")
    tabung(m, "VOLT & VEIN", 0, 0.42, 0.21, 0.62, MERAH, 0.021, 1.30)
    d = [(-2.7, 0.22), (-0.9, 0.22), (-0.7, 0.36), (-0.55, 0.22), (-0.4, 0.22), (-0.28, 0.05), (-0.1, 0.62 * 0.6), (0.1, 0.02), (0.22, 0.22), (0.5, 0.22), (0.68, 0.32), (0.85, 0.22), (2.7, 0.22)]
    goresan(m, d, 0.20, 0.013, PUTIH)
    bingkai(m, -2.8, 2.8, 0.09, 1.16, 0.19, 0.010, MAWAR, 0.1)
    return m


def m_suku(r):
    m = Benda("cy_m_suku", r)
    rel(m, -3.1, 3.1, 0.12)
    rel(m, -3.1, 3.1, 0.62)
    padat(m, "SPARE PARTS", 0, 0.04, 0.17, 0.74, JINGGA, tebal=0.10, sisi=(50, 30, 20))
    return m


def m_pasang(r):
    """LOW TIDE: gelombang tiga lapis di bawah nama bar."""
    m = Benda("cy_m_pasang", r)
    rel(m, -2.4, 2.4, 0.95)
    rel(m, -2.4, 2.4, 0.25)
    tabung(m, "LOW TIDE", 0, 0.62, 0.23, 0.78, SIAN, 0.026, 1.34)
    x = np.linspace(-2.4, 2.4, 31 if r else 17)
    for j, w in enumerate((SIAN, (30, 120, 255), UNGU)):
        goresan(m, np.stack([x, 0.40 - j * 0.15 + 0.055 * np.sin(x * 4.2 + j * 1.3)], 1), 0.21, 0.014, w)
    return m


def m_jahit(r):
    m = Benda("cy_m_jahit", r)
    m.warna = (32, 34, 40)
    m.kotak(-2.7, 2.7, 0, 0.92, 0.0, 0.16, CAT, 0.03, "z")
    m.warna = (150, 158, 170)
    m.bidang(-2.62, 2.62, 0.07, 0.85, 0.162, CAT)
    padat(m, "SYNTH TAILOR", 0, 0.24, 0.165, 0.44, (40, 10, 90), tebal=0.02, k=CAT)
    goresan(m, [(-2.6, 0.96), (2.6, 0.96)], 0.20, 0.022, PUTIH)
    goresan(m, [(-2.6, -0.04), (2.6, -0.04)], 0.20, 0.022, UNGU)
    return m


def m_sekring(r):
    """LUCKY FUSE di dalam bentuk sekring kaca."""
    m = Benda("cy_m_sekring", r)
    m.warna = (150, 118, 60)
    for sg in (-1, 1):
        m.bubut([(0.001, 0), (0.50, 0), (0.52, 0.03), (0.52, 0.55), (0.44, 0.62), (0.001, 0.62)], KROM, 18, (sg * 2.62 - 0.31, 0.55, 0.45), "x")
    for y in (0.08, 1.02):
        goresan(m, [(-2.35, y), (2.35, y)], 0.45, 0.022, MERAH)
    tabung(m, "LUCKY FUSE", 0, 0.30, 0.48, 0.50, KUNING, 0.020, 1.30)
    rel(m, -2.6, 2.6, 0.55, 0.15)
    return m


def m_data(r):
    m = Benda("cy_m_data", r)
    m.warna = HITAM
    m.kotak(-2.2, 2.2, 0, 1.0, 0.0, 0.20, CAT, 0.03, "z")
    padat(m, "DATA PAWN", 0, 0.24, 0.20, 0.56, HIJAU, "piksel", 0.010)
    bingkai(m, -2.12, 2.12, 0.07, 0.93, 0.215, 0.012, HIJAU, 0.03)
    return m


def m_mandi(r):
    m = Benda("cy_m_mandi", r)
    m.warna = (188, 192, 190)
    m.kotak(-2.0, 2.0, 0, 1.0, 0.0, 0.14, CAT, 0.02, "z")
    m.warna = (26, 150, 150)
    m.bidang(-1.93, 1.93, 0.07, 0.93, 0.142, NYALA)
    padat(m, "ION BATHS", 0, 0.28, 0.146, 0.44, PUTIH, tebal=0.03)
    return m


def m_kamar(r):
    m = Benda("cy_m_kamar", r)
    rel(m, -3.0, 3.0, 0.30)
    tabung(m, "RENT-A-ROOM", 0, 0.05, 0.23, 0.56, MAWAR, 0.020, 1.34)
    goresan(m, [(-2.9, -0.10), (2.9, -0.10)], 0.22, 0.014, KUNING)
    return m


# ---------------------------------------------------------------- papan atap (y = 0 di lantai atap)
def rangka_atap(m, W, H, k=5):
    m.warna = BESI
    for x in np.linspace(-W / 2, W / 2, k):
        m.kotak(x - 0.05, x + 0.05, 0, H, -0.10, 0.0, BAJA, 0, "y")
        m.batang((x, H * 0.92, -0.05), (x, 0, -H * 0.55), 0.045, BAJA, 5)
        if m.rinci:
            m.batang((x, H * 0.45, -0.05), (x, 0.1, -H * 0.30), 0.03, BAJA, 5)
    for y in (1.2, H * 0.62, H - 0.1):
        m.kotak(-W / 2, W / 2, y - 0.05, y + 0.05, -0.16, -0.06, BAJA, 0, "")


def a_perigee(r):
    m = Benda("cy_a_perigee", r)
    rangka_atap(m, 13.0, 4.6)
    padat(m, "PERIGEE", 0, 1.55, 0.02, 2.5, KUNING, tebal=0.22, sisi=(70, 30, 12))
    x = np.linspace(-6.3, 6.3, 25)
    goresan(m, np.stack([x, 1.05 + 0.0 * x], 1), 0.12, 0.05, MERAH)
    return m


def a_tenaga(r):
    m = Benda("cy_a_tenaga", r)
    rangka_atap(m, 12.0, 6.2)
    padat(m, "HALCYON", 0, 3.55, 0.02, 1.9, SIAN, tebal=0.18, sisi=(16, 40, 50))
    padat(m, "POWER", 0, 1.25, 0.02, 1.55, PUTIH, tebal=0.18, sisi=(60, 60, 60))
    return m


def a_ngengat(r):
    m = Benda("cy_a_ngengat", r)
    rangka_atap(m, 7.0, 7.6, 3)
    ngengat(m, 0, 4.6, 0.10, 2.9, HIJAU, UNGU)
    return m


# ---------------------------------------------------------------- layar iklan
def layar(nama, W, H, petak, r, tebal=0.32):
    m = Benda(nama, r)
    m.warna = HITAM
    m.kotak(-W / 2 - 0.12, W / 2 + 0.12, -0.12, H + 0.12, 0.10, 0.10 + tebal, CAT, 0.04, "")
    n0 = len(m.V)
    z = 0.10 + tebal + 0.012
    m.warna = PUTIH
    m.bidang(-W / 2, W / 2, 0, H, z, LAYAR)
    m.uvl = {n0: (petak[0], petak[1]), n0 + 1: (petak[2], petak[1]), n0 + 2: (petak[2], petak[3]), n0 + 3: (petak[0], petak[3])}
    m.warna = BESI
    for x in (-W * 0.35, 0, W * 0.35):
        m.kotak(x - 0.05, x + 0.05, 0.2, H - 0.2, 0, 0.12, BAJA, 0, "zZ")
    if r:                                                    # lampu sorot kecil, kotak kendali, kabel, catwalk
        m.warna = ARANG
        m.kotak(W / 2 - 0.9, W / 2 - 0.3, -0.52, -0.16, 0.05, 0.36, CAT, 0.02, "")
        for i in range(int(W / 0.6)):
            x = -W / 2 + 0.3 + i * 0.6
            m.kotak(x - 0.01, x + 0.01, -0.15, 0.0, 0.10, 0.44, BAJA, 0, "")
        m.warna = HITAM
        t = np.linspace(0, 1, 7)
        m.pipa(np.stack([W / 2 - 0.6 + 0.2 * t, -0.5 - 0.5 * np.sin(t * 3.14), 0.10 + 0 * t], 1), 0.018, KARET, 5)
    return m


def s_tegak(r):
    return layar("cy_s_tegak", 4.4, 8.8, (0.0, 0.0, 0.25, 0.5), r)          # UV diatur ulang per instans di shader


def s_lebar(r):
    return layar("cy_s_lebar", 8.4, 4.2, (0.0, 0.5, 0.5, 0.75), r)


def s_pita(r):
    return layar("cy_s_pita", 7.2, 0.95, (0.0, 0.0, 1.0, 1.0), r, 0.18)


# ---------------------------------------------------------------- perabot jalan
def lampu(r):
    """Tiang lampu kawasan: tiang baja persegi, garis cahaya di dua sisi, kotak peralatan, kamera; kepala lampunya di titik yang sama dengan lampu kota."""
    m = Benda("cy_lampu", r)
    m.warna = (40, 42, 46)
    m.kotak(-0.24, 0.24, 0, 0.10, -0.24, 0.24, TUANG, 0.02, "y")
    m.kotak(-0.15, 0.15, 0.10, 1.05, -0.15, 0.15, CAT, 0.02, "yY")
    m.kotak(-0.075, 0.075, 1.05, 8.6, -0.075, 0.075, CAT, 0.012, "y")
    for sg in (-1, 1):
        m.warna = [SIAN, MAWAR][sg > 0]
        m.kotak(*sorted((sg * 0.076, sg * 0.092)), 1.35, 6.9, -0.014, 0.014, NYALA, 0, "")
    m.warna = (52, 54, 58)
    m.kotak(-0.05, 0.05, 7.88, 7.98, 0.05, 1.30, CAT, 0.01, "z")
    m.kotak(-0.20, 0.20, 7.80, 7.92, 1.10, 1.92, CAT, 0.03, "")
    m.batang((0, 7.1, 0.05), (0, 7.88, 0.95), 0.022, BAJA, 5)
    m.warna = (150, 92, 24)
    m.kotak(-0.17, 0.17, 3.3, 3.95, -0.36, -0.07, CAT, 0.02, "")
    m.warna = (120, 124, 128)
    m.kotak(0.08, 0.34, 4.55, 4.85, -0.12, 0.12, CAT, 0.02, "")
    if r:
        m.warna = HITAM
        for i in range(4):
            t = np.linspace(0, 1, 7)
            m.pipa(np.stack([0.09 - 0.05 * i + 0 * t, 3.9 + 0.65 * t + 0.10 * np.sin(t * 3.1), -0.10 - 0.05 * i * np.sin(t * 3.1)], 1), 0.012, KARET, 5)
        m.bubut([(0.001, 0), (0.05, 0.0), (0.05, 0.16), (0.035, 0.18), (0.001, 0.18)], CAT, 10, (0.21, 4.62, 0.12), "z")
        m.warna = MERAH
        lampu_kecil(m, [(0.0, 3.75)], -0.06, 0.012, MERAH)
        m.warna = KUNING
        m.kotak(-0.12, 0.12, 0.62, 0.78, 0.151, 0.156, CAT, 0, "z")
    m.warna = (255, 60, 30)
    m.kotak(-0.02, 0.02, 8.6, 8.68, -0.02, 0.02, NYALA, 0, "y")
    return m


def mesin(nama, warna, lampu_, r):
    """Mesin jual otomatis: muka kaca berlampu dengan lima rak kaleng, papan tombol, celah ambil."""
    m = Benda(nama, r)
    m.warna = warna
    m.kotak(-0.55, 0.55, 0.06, 1.92, -0.40, 0.36, CAT, 0.03, "")
    m.warna = HITAM
    m.kotak(-0.50, 0.50, 0, 0.07, -0.36, 0.32, KARET, 0, "Y")
    m.warna = lampu_
    m.bidang(-0.48, 0.22, 0.52, 1.66, 0.363, NYALA)
    padat(m, "COLD", -0.13, 1.72, 0.362, 0.12, lampu_, tebal=0.006)
    m.warna = (30, 32, 36)
    m.kotak(-0.42, 0.42, 0.14, 0.40, 0.355, 0.375, CAT, 0.006, "z")
    rng = np.random.default_rng(len(nama))
    pal = [(210, 40, 30), (30, 120, 200), (240, 190, 30), (40, 160, 80), (230, 230, 230), (150, 50, 170)]
    for j in range(5):
        y = 0.56 + j * 0.22
        m.warna = BESI
        m.kotak(-0.48, 0.22, y - 0.015, y, 0.36, 0.44, BAJA, 0, "z")
        for i in range(6):
            x = -0.42 + i * 0.112
            m.warna = pal[int(rng.integers(6))]
            if m.rinci:
                m.bubut([(0.001, 0), (0.038, 0.0), (0.040, 0.01), (0.040, 0.13), (0.030, 0.15), (0.001, 0.15)], CAT, 9, (x, y, 0.402))
            else:
                m.kotak(x - 0.036, x + 0.036, y, y + 0.14, 0.37, 0.43, CAT, 0, "zy")
    m.warna = (24, 26, 30)
    m.kotak(-0.50, 0.24, 0.50, 0.53, 0.36, 0.47, CAT, 0, "z")
    m.kotak(-0.50, 0.24, 1.65, 1.68, 0.36, 0.47, CAT, 0, "z")
    m.warna = ARANG
    m.kotak(0.28, 0.48, 0.80, 1.60, 0.355, 0.375, CAT, 0.006, "z")
    m.warna = SIAN
    m.bidang(0.31, 0.45, 1.36, 1.54, 0.378, NYALA)
    for i in range(3 if r else 0):
        for j in range(4):
            m.warna = (200, 204, 208)
            m.kotak(0.315 + i * 0.05, 0.350 + i * 0.05, 0.98 + j * 0.07, 1.03 + j * 0.07, 0.375, 0.383, KROM, 0.003, "z")
    return m


def mesin_a(r):
    return mesin("cy_mesin_a", (150, 24, 22), (255, 214, 170), r)


def mesin_b(r):
    return mesin("cy_mesin_bb", (18, 52, 74), (120, 220, 255), r)


def lapak(r):
    """Lapak mi: meja masak baja, panci beruap, bangku bulat, atap kanvas, lampion bergaris, dan rambu menu menyala."""
    m = Benda("cy_lapak", r)
    m.warna = (150, 152, 154)
    m.kotak(-1.5, 1.5, 0.10, 0.92, -0.45, 0.35, BAJA, 0.02, "")
    m.warna = (120, 30, 22)
    m.kotak(-1.5, 1.5, 0.16, 0.86, 0.35, 0.37, CAT, 0, "z")
    m.warna = (110, 74, 44)
    m.kotak(-1.6, 1.6, 0.92, 0.97, 0.10, 0.75, KAYU, 0.01, "")
    m.warna = BESI
    for x in (-1.5, 1.5):
        for z in (-0.45, 0.62):
            m.kotak(x - 0.03, x + 0.03, 0, 2.45, z - 0.03, z + 0.03, BAJA, 0, "yY")
    # atap kanvas bergaris dan rumbainya
    n = 10
    for i in range(n):
        m.warna = [(150, 26, 20), (206, 190, 160)][i % 2]
        x0, x1 = -1.85 + 3.7 * i / n, -1.85 + 3.7 * (i + 1) / n
        m.segi([(x0, 2.38, 1.15), (x1, 2.38, 1.15), (x1, 2.78, -0.65), (x0, 2.78, -0.65)], KAIN)
        m.segi([(x0, 2.78, -0.65), (x1, 2.78, -0.65), (x1, 2.38, 1.15), (x0, 2.38, 1.15)], KAIN)
        m.segi([(x0, 2.16, 1.16), (x1, 2.16, 1.16), (x1, 2.38, 1.15), (x0, 2.38, 1.15)], KAIN)
        m.segi([(x1, 2.16, 1.15), (x0, 2.16, 1.15), (x0, 2.38, 1.14), (x1, 2.38, 1.14)], KAIN)
    m.warna = (170, 172, 176)
    for x, R in ((-0.95, 0.24), (-0.30, 0.24), (0.38, 0.17)):
        m.bubut([(R, 0.92), (R, 1.20), (R + 0.015, 1.22), (R - 0.02, 1.22), (R - 0.03, 1.12), (0.001, 1.12)], KROM, 18, (x, 0, -0.18))
    if r:
        for i in range(6):                                   # mangkuk dan botol
            m.warna = [(200, 60, 40), (230, 220, 200), (30, 60, 110)][i % 3]
            m.bubut([(0.035, 0), (0.05, 0.01), (0.085, 0.06), (0.09, 0.07), (0.078, 0.06), (0.001, 0.03)], CAT, 12, (0.75 + (i % 3) * 0.22, 0.97 + (i // 3) * 0.045, 0.02))
        for i in range(5):
            m.warna = [(120, 20, 10), (40, 60, 20), (90, 50, 20)][i % 3]
            m.bubut([(0.028, 0), (0.028, 0.12), (0.011, 0.16), (0.011, 0.20), (0.001, 0.20)], KACA, 8, (-1.3 + i * 0.10, 0.97, 0.52))
    for x in (-1.0, 0.0, 1.0):                               # bangku
        m.warna = (150, 30, 24)
        m.bubut([(0.16, 0.60), (0.17, 0.62), (0.17, 0.65), (0.15, 0.67), (0.001, 0.67)], CAT, 14, (x, 0, 1.20))
        m.warna = BESI
        m.bubut([(0.15, 0), (0.15, 0.02), (0.025, 0.04), (0.025, 0.60)], KROM, 10, (x, 0, 1.20))
    for i, x in enumerate((-1.55, -0.52, 0.52, 1.55)):       # lampion
        m.warna = [JINGGA, (255, 60, 30)][i % 2]
        m.bubut([(0.07, 0), (0.15, 0.06), (0.18, 0.17), (0.15, 0.28), (0.07, 0.34)], NYALA, 12, (x, 1.78, 1.02))
        m.warna = HITAM
        m.bubut([(0.075, 0), (0.075, 0.03)], CAT, 8, (x, 2.12, 1.02))
        m.bubut([(0.075, -0.03), (0.075, 0.0)], CAT, 8, (x, 1.78, 1.02))
    m.warna = HITAM
    m.kotak(-1.45, 1.45, 1.98, 2.30, -0.46, -0.40, CAT, 0.01, "")
    padat(m, "HOT BROTH 6  DUMPLINGS 4", 0, 2.09, -0.40, 0.115, KUNING, tebal=0.004)
    return m


def trafo(r):
    m = Benda("cy_trafo", r)
    m.warna = (62, 74, 70)
    m.kotak(-0.75, 0.75, 0.08, 1.65, -0.35, 0.35, CAT, 0.02, "")
    m.warna = (90, 90, 86)
    m.kotak(-0.85, 0.85, 0, 0.08, -0.45, 0.45, BETON, 0.01, "y")
    m.warna = (50, 60, 57)
    for x in (-0.37, 0.37):
        m.kotak(x - 0.34, x + 0.34, 0.16, 1.55, 0.35, 0.372, CAT, 0.008, "z")
        if r:
            for i in range(8):
                m.kotak(x - 0.22, x + 0.22, 0.28 + i * 0.05, 0.305 + i * 0.05, 0.372, 0.385, TUANG, 0, "z")
            m.warna = (190, 150, 30)
            m.segi([(x - 0.10, 1.10, 0.374), (x + 0.10, 1.10, 0.374), (x, 1.28, 0.374)], CAT)
            m.warna = (50, 60, 57)
    m.warna = HITAM
    for i in range(5 if r else 2):
        t = np.linspace(0, 1, 9)
        m.pipa(np.stack([-0.4 + i * 0.2 + 0.05 * np.sin(5 * t), 1.60 + 1.9 * t, -0.20 - 0.12 * t + 0.05 * np.sin(4 * t + i)], 1), 0.028, KARET, 6)
    m.warna = HIJAU
    m.kotak(0.52, 0.58, 1.40, 1.43, 0.372, 0.38, NYALA, 0, "z")
    return m


def sampah(r):
    """Tumpukan kantong hitam, dua peti plastik, kardus basah, dan tabung layar bekas."""
    m = Benda("cy_sampah", r)
    rng = np.random.default_rng(4)
    for x, z, R in ((-0.55, 0, 0.36), (0.0, 0.10, 0.40), (0.42, -0.12, 0.33), (-0.18, -0.20, 0.34)):
        m.warna = [(20, 20, 22), (26, 28, 34)][int(rng.integers(2))]
        n, k = (14, 8) if r else (7, 4)
        th, ph = np.linspace(0, 2 * np.pi, n + 1), np.linspace(0, np.pi / 2 * 1.02, k)
        f = lambda t, p: R * (1 + 0.10 * np.sin(3 * t + x * 9) * np.sin(2 * p) + 0.06 * np.sin(7 * t + 5 * p))
        T, Q = np.meshgrid(-th, ph)
        q = f(T, Q)
        q[:, -1] = q[:, 0]
        m.grid(np.stack([x + q * np.cos(T) * np.clip(np.cos(Q), 0, 1) ** 0.8, q * np.sin(Q) * 1.15, z + q * np.sin(T) * np.clip(np.cos(Q), 0, 1) ** 0.8], -1), KARET)
        m.bubut([(0.03, 0), (0.06, 0.08), (0.02, 0.10)], KARET, 7, (x, R * 1.10, z))
    for j, (x, y, w) in enumerate(((0.95, 0, (170, 60, 20)), (0.98, 0.30, (24, 70, 110)))):
        m.warna = w
        m.kotak(x - 0.24, x + 0.24, y + 0.0, y + 0.29, -0.18, 0.18, CAT, 0.012, "Y")
        m.warna = tuple(c // 3 for c in w)
        m.segi([(x - 0.21, y + 0.10, 0.15), (x + 0.21, y + 0.10, 0.15), (x + 0.21, y + 0.10, -0.15), (x - 0.21, y + 0.10, -0.15)], CAT)
    m.warna = (120, 92, 62)
    m.di((-1.05, 0, 0.05), yaw=0.4)
    m.kotak(-0.22, 0.22, 0, 0.34, -0.16, 0.16, KAIN, 0.01, "y")
    m.di()
    return m


def kabel(r):
    """Berkas kabel melintang 10 m (x -5..5) yang melendut 0,9 m, dengan kotak sambungan."""
    m = Benda("cy_kabel", r)
    n = 15 if r else 7
    x = np.linspace(-5, 5, n)
    rng = np.random.default_rng(8)
    for i in range(7 if r else 4):
        l, d, z = rng.uniform(0.35, 1.05), rng.uniform(-0.10, 0.10), rng.uniform(-0.22, 0.22)
        m.warna = [(16, 16, 18), (26, 26, 30), (60, 20, 16)][i % 3 if i > 4 else 0]
        m.pipa(np.stack([x, d - l * (1 - (x / 5) ** 2), z + 0.05 * np.sin(x * 0.7 + i)], 1), 0.012 + 0.008 * (i % 3 == 0), KARET, 5 if r else 3, False)
    m.warna = ARANG
    for q, y in ((-2.2, -0.62), (1.7, -0.70)):
        m.kotak(q - 0.16, q + 0.16, y - 0.10, y + 0.10, -0.08, 0.08, CAT, 0.01, "")
    return m


def lentera(r):
    """Kabel dengan sebelas lampion bulat melintang 10 m."""
    m = Benda("cy_lentera", r)
    x = np.linspace(-5, 5, 13)
    y = lambda q: -0.75 * (1 - (q / 5) ** 2)
    m.warna = (16, 16, 18)
    m.pipa(np.stack([x, y(x), 0 * x], 1), 0.010, KARET, 4, False)
    for i, q in enumerate(np.linspace(-4.4, 4.4, 11)):
        m.warna = [(255, 90, 30), KUNING, (255, 50, 40)][i % 3]
        R = 0.15 + 0.03 * (i % 2)
        m.bubut([(R * 0.35, -2 * R), (R * 0.85, -1.6 * R), (R, -R), (R * 0.85, -0.4 * R), (R * 0.35, 0)], NYALA, 10, (q, y(q) - 0.10, 0))
        m.warna = HITAM
        m.bubut([(R * 0.38, 0), (R * 0.38, 0.03), (0.004, 0.10)], CAT, 6, (q, y(q) - 0.10, 0))
    return m


def jembatan(r):
    """Jembatan layang antar gedung, 10 m (x -5..5): rangka segitiga, dinding kaca buram, lantai pelat, garis cahaya bawah, papan kecil."""
    m = Benda("cy_jembatan", r)
    m.warna = (58, 60, 64)
    for z in (-1.3, 1.3):
        for y in (0.0, 2.9):
            m.kotak(-5, 5, y - 0.12, y + 0.12, z - 0.10, z + 0.10, CAT, 0.015, "xX")
        n = 6
        for i in range(n):
            x0, x1 = -5 + 10 * i / n, -5 + 10 * (i + 1) / n
            m.kotak(x0 - 0.05, x0 + 0.05, 0.12, 2.78, z - 0.06, z + 0.06, CAT, 0, "yY")
            q = ((x0, 0.1), (x1, 2.8)) if i % 2 else ((x0, 2.8), (x1, 0.1))
            m.batang((*q[0], z * 1.05), (*q[1], z * 1.05), 0.045, BAJA, 6 if r else 4)
        m.warna = (48, 62, 66)
        s = 1 if z > 0 else -1
        p = [(-5, 0.95, z), (5, 0.95, z), (5, 2.70, z), (-5, 2.70, z)]
        m.segi(p if s > 0 else p[::-1], KACA)
        m.warna = (96, 48, 30)
        p = [(-5, 0.12, z), (5, 0.12, z), (5, 0.95, z), (-5, 0.95, z)]
        m.segi(p if s > 0 else p[::-1], CAT)
        m.warna = (255, 190, 110)
        m.kotak(-4.8, 4.8, 2.60, 2.66, z - s * 0.10 - 0.02, z - s * 0.10 + 0.02, NYALA, 0, "")
        m.warna = (58, 60, 64)
    m.kotak(-5, 5, 3.0, 3.10, -1.45, 1.45, CAT, 0, "xX")
    m.kotak(-5, 5, -0.14, -0.04, -1.3, 1.3, CAT, 0, "xX")
    if r:
        for i in range(9):
            m.kotak(-4.8 + i * 1.2 - 0.04, -4.8 + i * 1.2 + 0.04, -0.26, -0.14, -1.3, 1.3, BAJA, 0, "Y")
    m.warna = BESI
    for z in (-0.5, 0.0, 0.35):
        m.pipa([(-5, -0.36, z), (5, -0.36, z)], 0.06, BAJA, 7, False)
    m.warna = SIAN
    m.kotak(-5, 5, -0.20, -0.16, 1.40, 1.44, NYALA, 0, "xX")
    m.kotak(-5, 5, -0.20, -0.16, -1.44, -1.40, NYALA, 0, "xX")
    return m


def pipa(r):
    """Rumpun pipa dan saluran udara tegak 10 m yang menempel di dinding, dengan klem, katup, dan tekukan ke dalam."""
    m = Benda("cy_pipa", r)
    m.warna = (120, 122, 124)
    m.kotak(-0.62, -0.12, 0, 10, 0.05, 0.42, BAJA, 0.02, "yYz")
    if r:
        for y in np.arange(0.6, 10, 1.25):
            m.kotak(-0.65, -0.09, y, y + 0.05, 0.03, 0.45, BAJA, 0, "z")
    for x, q, w in ((0.08, 0.09, (110, 46, 28)), (0.32, 0.07, (70, 74, 78)), (0.50, 0.05, (150, 120, 40))):
        m.warna = w
        m.pipa([(x, 0, 0.16), (x, 9.6, 0.16), (x, 9.85, 0.10), (x, 9.9, -0.1)], q, CAT, 9, False)
        if r:
            for y in np.arange(1.0 + x, 9.5, 2.4):
                m.bubut([(q + 0.03, 0), (q + 0.03, 0.05)], TUANG, 9, (x, y, 0.16))
                m.kotak(x - q - 0.03, x + q + 0.03, y + 0.5, y + 0.54, 0, 0.18, BAJA, 0, "z")
    m.warna = (170, 30, 24)
    m.bubut([(0.11, -0.012), (0.13, 0), (0.11, 0.012)], CAT, 12, (0.08, 1.45, 0.34), "z")
    m.batang((0.08, 1.45, 0.16), (0.08, 1.45, 0.34), 0.018, BAJA)
    return m


def antena(r):
    """Gugus atap: tiang antena, dua piringan, sangkar panel, lampu merah."""
    m = Benda("cy_antena", r)
    m.warna = (130, 132, 134)
    m.kotak(-0.9, 0.9, 0, 0.16, -0.9, 0.9, BETON, 0.02, "y")
    m.bubut([(0.10, 0.1), (0.07, 4.0), (0.04, 7.4), (0.001, 7.6)], BAJA, 9)
    for y, w in ((2.6, 0.9), (3.4, 0.7), (5.2, 0.55), (6.0, 0.4)):
        m.kotak(-w, w, y, y + 0.05, -0.025, 0.025, BAJA, 0, "")
        for x in (-w, w):
            m.warna = (190, 192, 190)
            m.kotak(x - 0.09, x + 0.09, y - 0.45, y + 0.45, 0.03, 0.13, CAT, 0.02, "")
            m.warna = (130, 132, 134)
    m.warna = (176, 178, 180)
    for o, yaw in (((0.25, 1.7, 0.35), 0.5), ((-0.3, 4.4, 0.25), -0.8)):
        m.di(o, yaw=yaw, pitch=-0.35)
        m.bubut([(0.001, 0.0), (0.25, 0.04), (0.45, 0.13), (0.55, 0.21)], CAT, 16, (0, 0, 0), "z")
        m.bubut([(0.55, 0.21), (0.45, 0.11), (0.25, 0.02), (0.001, -0.02)], CAT, 16, (0, 0, 0), "z")
        m.batang((0, 0, 0), (0, 0, 0.45), 0.014, BAJA)
    m.di()
    m.warna = (255, 30, 20)
    m.bubut([(0.06, 7.55), (0.07, 7.62), (0.05, 7.72), (0.001, 7.74)], NYALA, 8)
    for a in range(3):
        m.warna = BESI
        m.batang((0, 4.0, 0), (2.4 * math.cos(a * 2.09), 0.05, 2.4 * math.sin(a * 2.09)), 0.010, BAJA, 4)
    return m


def tandon(r):
    """Menara pendingin dan tandon di atas rangka besi, dengan kipas dan pipa."""
    m = Benda("cy_tandon", r)
    m.warna = (108, 110, 112)
    m.kotak(-1.6, 1.6, 0.5, 2.5, -1.1, 1.1, CAT, 0.03, "")
    m.warna = BESI
    for x in (-1.5, 1.5):
        for z in (-1.0, 1.0):
            m.kotak(x - 0.06, x + 0.06, 0, 0.5, z - 0.06, z + 0.06, BAJA, 0, "yY")
    for x in (-0.8, 0.8):
        m.warna = (80, 82, 84)
        m.bubut([(0.62, 2.5), (0.62, 2.85), (0.58, 2.87), (0.55, 2.6), (0.001, 2.6)], CAT, 18, (x, 0, 0))
        if r:
            for i in range(5):
                a = i * 1.2566
                m.segi([(x + 0.06, 2.74, 0), (x + 0.5 * math.cos(a), 2.70, -0.5 * math.sin(a)), (x + 0.5 * math.cos(a + 0.5), 2.78, -0.5 * math.sin(a + 0.5))], CAT)
    if r:
        m.warna = (60, 62, 64)
        for i in range(9):
            m.kotak(-1.45, 1.45, 0.75 + i * 0.18, 0.80 + i * 0.18, 1.1, 1.13, BAJA, 0, "z")
    m.warna = (150, 60, 30)
    m.pipa([(1.6, 1.9, 0.4), (2.0, 1.9, 0.4), (2.1, 1.8, 0.4), (2.1, 0.0, 0.4)], 0.09, CAT, 9)
    m.warna = (190, 130, 60)
    m.kotak(-1.58, -1.3, 2.0, 2.04, 1.1, 1.14, NYALA, 0, "z")
    return m


def terminal(r):
    """Tiang informasi: layar miring dua muka, sandaran, pengecas, atap kecil."""
    m = Benda("cy_terminal", r)
    m.warna = (36, 38, 42)
    m.kotak(-0.42, 0.42, 0, 0.12, -0.30, 0.30, TUANG, 0.02, "y")
    m.kotak(-0.36, 0.36, 0.12, 2.35, -0.10, 0.10, CAT, 0.03, "y")
    m.kotak(-0.44, 0.44, 2.35, 2.43, -0.26, 0.26, CAT, 0.02, "")
    uv = {}
    for sg in (1, -1):
        m.di((0, 0, 0), yaw=0 if sg > 0 else math.pi)
        n0 = len(m.V)
        m.warna = PUTIH
        m.bidang(-0.31, 0.31, 0.95, 2.19, 0.104, LAYAR)
        uv.update({n0: (0, 0), n0 + 1: (0.25, 0), n0 + 2: (0.25, 0.5), n0 + 3: (0, 0.5)})
        m.warna = JINGGA
        m.kotak(-0.31, 0.31, 0.80, 0.83, 0.10, 0.108, NYALA, 0, "z")
        m.warna = (90, 92, 96)
        if r:
            m.kotak(-0.20, 0.20, 0.45, 0.62, 0.10, 0.13, BAJA, 0.01, "z")
    m.di()
    m.uvl = uv
    return m


def drone(r):
    """Drone pengantar: badan kotak barang, empat lengan berbaling, lampu navigasi."""
    m = Benda("cy_drone", r)
    m.warna = (200, 90, 20)
    m.kotak(-0.28, 0.28, -0.30, 0.02, -0.34, 0.34, CAT, 0.03, "")
    m.warna = (40, 42, 46)
    m.kotak(-0.34, 0.34, 0.02, 0.16, -0.40, 0.40, CAT, 0.04, "")
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.batang((sx * 0.30, 0.10, sz * 0.34), (sx * 0.74, 0.16, sz * 0.74), 0.028, CAT)
            m.bubut([(0.05, 0.08), (0.06, 0.12), (0.05, 0.22), (0.001, 0.23)], CAT, 8, (sx * 0.74, 0, sz * 0.74))
            m.bubut([(0.30, 0.20), (0.33, 0.21), (0.33, 0.25), (0.30, 0.26)], CAT, 16, (sx * 0.74, 0, sz * 0.74))
            m.warna = [(255, 30, 20), (40, 255, 90)][sx > 0]
            m.bubut([(0.03, 0), (0.03, 0.03), (0.001, 0.04)], NYALA, 6, (sx * 0.74, 0.03, sz * 0.74))
            m.warna = (40, 42, 46)
    m.warna = (255, 250, 230)
    m.kotak(-0.10, 0.10, 0.05, 0.10, 0.40, 0.415, NYALA, 0, "z")
    return m


def kanopi(r):
    """Kanopi toko: pelat baja bergelombang di rangka siku, garis neon di bibir, lampu bawah. Lebar satuan 1 m dan titik asal sama dengan kanopi kain kota (perabot.awning)."""
    m = Benda("cy_kanopi", r)
    m.di((0, -0.46, 0))
    m.warna = (70, 72, 76)
    n = 24 if r else 2
    xs = np.linspace(-0.5, 0.5, n + 1)
    for i in range(n):
        h = [0.02 * (1 if (i + j) % 2 else -1) if r else 0 for j in (0, 1)]
        p = [(xs[i], 0.10 + h[0], 1.15), (xs[i + 1], 0.10 + h[1], 1.15), (xs[i + 1], 0.42 + h[1], 0.0), (xs[i], 0.42 + h[0], 0.0)]
        m.segi(p, BAJA)
        m.segi(p[::-1], BAJA)
    m.warna = HITAM
    m.kotak(-0.505, 0.505, 0.02, 0.10, 1.10, 1.18, CAT, 0.01, "")
    for x in (-0.47, 0, 0.47):
        m.batang((x, 0.38, 0.0), (x, 0.06, 1.12), 0.02, BAJA, 5)
        m.batang((x, -0.25, 0.0), (x, 0.06, 0.8), 0.016, BAJA, 5)
    m.warna = MAWAR
    m.kotak(-0.50, 0.50, 0.045, 0.075, 1.18, 1.20, NYALA, 0, "z")
    m.warna = PUTIH
    m.kotak(-0.42, 0.42, 0.0, 0.02, 0.60, 0.64, NYALA, 0, "")
    return m


BILAH = [b_hotel, b_mi, b_karaoke, b_24, b_ngengat, b_baterai, b_kapsul, b_gadai]
MUKA = [m_volt, m_suku, m_pasang, m_jahit, m_sekring, m_data, m_mandi, m_kamar]
ATAP = [a_perigee, a_tenaga, a_ngengat]
LAYAR_ = [s_tegak, s_lebar, s_pita]
BENDA = [lampu, mesin_a, mesin_b, lapak, trafo, sampah, kabel, lentera, jembatan, pipa, antena, tandon, terminal, drone, kanopi]
DAFTAR = BILAH + MUKA + ATAP + LAYAR_ + BENDA

_pg = benda.panggang


def panggang(m, nr=64, tanah=True):
    """Tulisan dan pipa menyala tidak perlu AO; benda tinggi yang bukan perabot jalan tidak punya tanah di kakinya."""
    m.gali = False
    H = _pg(m, nr, m.nama in ("cy_lampu", "cy_mesin_a", "cy_mesin_bb", "cy_lapak", "cy_trafo", "cy_sampah", "cy_antena", "cy_tandon", "cy_terminal"))
    for i, u in getattr(m, "uvl", {}).items():
        H[i] = u
    return H


benda.panggang = panggang

if __name__ == "__main__":
    pilih = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    benda.simpan(sys.argv[1], "KawasanCyber", [f for f in DAFTAR if not pilih or f.__name__ in pilih], 32)
