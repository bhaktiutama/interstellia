"""Isi ruangan di balik kaca: 24 ruangan kecil dimodelkan di Blender lalu dirender sekali dari depan jendela.

python -I ruang.py <folder> [nomor,...]     menulis T_Ruang.webp (6 x 4 petak 768) dan Ruang.blend (ruangan terakhir)

Shader memotong sinar pandang ke kotak ruangan (interior mapping) dan membaca gambar ini, jadi isi ruangan bergeser benar saat pemain lewat.
Kamera berada sejauh kedalaman ruangan di depan jendela, maka dinding belakang menempati setengah lebar gambar.
"""
import math
import os
import sys

import bpy
import numpy as np

S = 768
rng = np.random.default_rng(1)
_bahan = {}


def srgb(c):
    c = np.asarray(c, float) / 255
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


def bahan(c, kasar=0.6, nyala=0.0, logam=0.0, kaca=False):
    k = (tuple(c), kasar, nyala, logam)
    if k in _bahan:
        return _bahan[k]
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(c), 1)
    b.inputs["Roughness"].default_value = kasar
    b.inputs["Metallic"].default_value = logam
    if nyala:
        b.inputs["Emission Color"].default_value = (*srgb(c), 1)
        b.inputs["Emission Strength"].default_value = nyala
    _bahan[k] = m
    return m


def kotak(x0, x1, y0, y1, z0, z1, c, b=0.01, **k):
    """x = lebar, y = atas, z = ke dalam ruangan (0 = jendela)."""
    v = [(x, z, y) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    me = bpy.data.meshes.new("k")
    me.from_pydata(v, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    o = bpy.data.objects.new("k", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(bahan(c, **k))
    if b:
        q = o.modifiers.new("b", "BEVEL")
        q.width = min(b, abs(x1 - x0) * 0.3, abs(y1 - y0) * 0.3, abs(z1 - z0) * 0.3)
        q.segments = 2
    return o


def bubut(x, z, prof, c, n=24, **k):
    v, f = [], []
    for r, y in prof:
        v += [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n), y) for i in range(n)]
    for j in range(len(prof) - 1):
        f += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    f += [tuple(range(n))[::-1], tuple(range((len(prof) - 1) * n, len(prof) * n))]
    me = bpy.data.meshes.new("b")
    me.from_pydata(v, [], f)
    for p in me.polygons:
        p.use_smooth = len(p.vertices) == 4
    o = bpy.data.objects.new("b", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(bahan(c, **k))
    return o


def kulit(W, H, D, dinding, lantai, plafon=(236, 232, 224), papan=True, ubin=0.0):
    t = 0.05
    kotak(-W / 2 - t, -W / 2, 0, H, 0, D, dinding, 0)
    kotak(W / 2, W / 2 + t, 0, H, 0, D, dinding, 0)
    kotak(-W / 2, W / 2, 0, H, D, D + t, dinding, 0)
    kotak(-W / 2, W / 2, H, H + t, 0, D, plafon, 0)
    kotak(-W / 2, W / 2, -0.2, -0.045, 0, D, np.array(lantai) * 0.3, 0)
    if ubin:                                                 # ubin catur
        n = int(W / ubin) + 1
        for i in range(n):
            for j in range(int(D / ubin) + 1):
                c = np.array(lantai) * (1.0 if (i + j) % 2 else 0.62)
                kotak(-W / 2 + i * ubin, min(-W / 2 + (i + 1) * ubin, W / 2), -t, 0, j * ubin, min((j + 1) * ubin, D), c, 0, kasar=0.3)
    else:                                                    # papan lantai
        w = 0.11
        for i in range(int(W / w) + 1):
            kotak(-W / 2 + i * w, -W / 2 + (i + 1) * w - 0.003, -t, 0, 0, D, np.array(lantai) * rng.uniform(0.82, 1.08), 0, kasar=0.35)
    if papan:
        for q in ((-W / 2, -W / 2 + 0.018, 0, D), (W / 2 - 0.018, W / 2, 0, D), (-W / 2, W / 2, D - 0.018, D)):
            kotak(q[0], q[1], 0, 0.13, q[2], q[3], (238, 236, 230), 0.004)


def lampu(x, y, z, watt, c=(255, 214, 160), r=0.12):
    l = bpy.data.lights.new("l", "POINT")
    l.energy, l.color, l.shadow_soft_size = watt, srgb(c), r
    o = bpy.data.objects.new("l", l)
    o.location = (x, z, y)
    bpy.context.scene.collection.objects.link(o)


def lampu_meja(x, y, z, c=(255, 226, 178)):
    bubut(x, z, [(0.07, y), (0.07, y + 0.015), (0.02, y + 0.03), (0.035, y + 0.14), (0.012, y + 0.26)], (150, 110, 70), kasar=0.4)
    bubut(x, z, [(0.16, y + 0.24), (0.11, y + 0.46)], c, nyala=2.2)
    lampu(x, y + 0.34, z, 14)


def gambar(x, y, z, w, h, sisi="b"):
    c = [tuple(rng.integers(40, 230, 3)) for _ in range(4)]
    if sisi == "b":
        kotak(x - w / 2, x + w / 2, y - h / 2, y + h / 2, z - 0.03, z, (60, 45, 32) if rng.random() < 0.5 else (226, 222, 212), 0.006)
        kotak(x - w / 2 + 0.05, x + w / 2 - 0.05, y - h / 2 + 0.05, y + h / 2 - 0.05, z - 0.034, z - 0.03, c[0], 0)
        kotak(x - w * 0.3, x + w * rng.uniform(0, 0.3), y - h * 0.3, y + h * rng.uniform(-0.1, 0.2), z - 0.037, z - 0.034, c[1], 0)
        bubut(x + w * 0.12, z - 0.036, [(0.0001, y)], c[2]) if False else None
    else:
        q = (x, x + 0.03) if x < 0 else (x - 0.03, x)
        kotak(*q, y - h / 2, y + h / 2, z - w / 2, z + w / 2, (70, 52, 38), 0.006)
        q = (x + 0.03, x + 0.034) if x < 0 else (x - 0.034, x - 0.03)
        kotak(*q, y - h / 2 + 0.05, y + h / 2 - 0.05, z - w / 2 + 0.05, z + w / 2 - 0.05, c[3], 0)


def rak(x0, x1, y0, y1, z0, z1, isi="buku", c=(120, 84, 54), jarak=0.34, papan=0.022):
    """Rak menempel dinding belakang atau samping, muka terbuka ke arah lorong."""
    dalam_x = (z1 - z0) > (x1 - x0)                          # rak di dinding samping
    kotak(x0, x1, y0, y1, z1 - 0.02, z1, np.array(c) * 0.7, 0) if not dalam_x else kotak(*((x0, x0 + 0.02) if x0 < 0 else (x1 - 0.02, x1)), y0, y1, z0, z1, np.array(c) * 0.7, 0)
    L = (z0, z1) if dalam_x else (x0, x1)
    for t in np.linspace(L[0], L[1], max(2, int(round((L[1] - L[0]) / 0.95)) + 1)):
        q = (t - papan / 2, t + papan / 2)
        kotak(*((x0, x1) if dalam_x else q), y0, y1, *(q if dalam_x else (z0, z1)), c, 0.003)
    ys = np.arange(y0 + 0.08, y1 - 0.05, jarak)
    for y in ys:
        kotak(x0, x1, y, y + papan, z0, z1, c, 0.003)
        a = L[0] + 0.03
        while a < L[1] - 0.05:
            if isi == "buku":
                w, h, warna = rng.uniform(0.02, 0.05), rng.uniform(0.18, jarak - 0.07), rng.integers(30, 220, 3) * np.array([1, 0.85, 0.7])
                if rng.random() < 0.12:
                    a += rng.uniform(0.03, 0.14)
                    continue
                d = 0.62
            elif isi == "kaleng":
                w, h, warna, d = 0.075, rng.uniform(0.11, min(0.27, jarak - 0.06)), None, 0.85
                if int((a - L[0]) / 0.45) != int((a - w - L[0]) / 0.45) or a < L[0] + 0.05:
                    s_w, s_h = rng.integers(40, 245, 3), rng.uniform(0.10, jarak - 0.07)
                warna, h = s_w, s_h
            elif isi == "botol":
                w, h, warna, d = 0.055, rng.uniform(0.08, 0.17), rng.integers(140, 250, 3), 0.8
            elif isi == "lipat":
                w, h, warna, d = 0.27, rng.uniform(0.07, 0.20), rng.integers(50, 225, 3), 0.8
            else:                                            # kotak barang campuran
                w, h, warna, d = rng.uniform(0.08, 0.24), rng.uniform(0.08, jarak - 0.07), rng.integers(50, 220, 3), 0.8
            b0, b1 = a, min(a + w - 0.004, L[1] - 0.02)
            tb = y + papan
            if dalam_x:
                q = (x0 + 0.02, x0 + 0.02 + (x1 - x0) * d) if x0 < 0 else (x1 - 0.02 - (x1 - x0) * d, x1 - 0.02)
                kotak(*q, tb, tb + h, b0, b1, warna, 0.004 if isi != "botol" else 0.014, kasar=0.4)
            else:
                kotak(b0, b1, tb, tb + h, z1 - 0.02 - (z1 - z0) * d, z1 - 0.02, warna, 0.004 if isi != "botol" else 0.014, kasar=0.4)
            a += w


def meja(x, z, w, d, h=0.74, c=(140, 96, 60), kaki=(90, 62, 40)):
    kotak(x - w / 2, x + w / 2, h - 0.035, h, z - d / 2, z + d / 2, c, 0.006, kasar=0.35)
    for a in (-1, 1):
        for b in (-1, 1):
            kx, kz = x + a * (w / 2 - 0.05), z + b * (d / 2 - 0.05)
            kotak(kx - 0.022, kx + 0.022, 0, h - 0.035, kz - 0.022, kz + 0.022, kaki, 0.004)


def kursi(x, z, hadap=1, c=(120, 82, 52)):
    kotak(x - 0.21, x + 0.21, 0.42, 0.46, z - 0.21, z + 0.21, c, 0.012)
    for a in (-1, 1):
        for b in (-1, 1):
            t = 0.88 if b == hadap else 0.42
            kotak(x + a * 0.19 - 0.016, x + a * 0.19 + 0.016, 0, t, z + b * 0.19 - 0.016, z + b * 0.19 + 0.016, np.array(c) * 0.8, 0.004)
    kotak(x - 0.19, x + 0.19, 0.64, 0.86, z + hadap * 0.19 - 0.012, z + hadap * 0.19 + 0.012, c, 0.008)


def sofa(x, z, w=1.9, c=(110, 118, 126)):
    kotak(x - w / 2, x + w / 2, 0.08, 0.42, z - 0.42, z + 0.42, c, 0.04, kasar=0.95)
    kotak(x - w / 2, x + w / 2, 0.42, 0.86, z + 0.20, z + 0.42, c, 0.06, kasar=0.95)
    for s in (-1, 1):
        kotak(x + s * (w / 2 - 0.09) - 0.09, x + s * (w / 2 - 0.09) + 0.09, 0.42, 0.62, z - 0.42, z + 0.42, c, 0.05, kasar=0.95)
    n = 3 if w > 1.7 else 2
    for i in range(n):
        xw = (w - 0.4) / n
        x0 = x - w / 2 + 0.2 + i * xw
        kotak(x0 + 0.01, x0 + xw - 0.01, 0.40, 0.52, z - 0.42, z + 0.18, np.array(c) * 1.08, 0.04, kasar=0.95)
    kotak(x - w * 0.36, x - w * 0.16, 0.52, 0.80, z + 0.02, z + 0.18, rng.integers(90, 230, 3), 0.05, kasar=0.95)


def tanaman(x, z, h=1.1):
    bubut(x, z, [(0.13, 0), (0.17, 0.30), (0.15, 0.30)], (178, 96, 62))
    for _ in range(46):
        a, e, r = rng.uniform(0, 6.28), rng.uniform(0.15, 1.35), rng.uniform(0.25, 0.5) * h
        p0 = np.array([x, 0.30 + rng.uniform(0, 0.25) * h])
        dx, dz, dy = math.cos(a) * math.cos(e) * r, math.sin(a) * math.cos(e) * r, math.sin(e) * r
        w = 0.035
        px, pz = -math.sin(a) * w, math.cos(a) * w
        me = bpy.data.meshes.new("d")
        y0 = p0[1] + rng.uniform(0, 0.3) * h
        me.from_pydata([(x, z, y0), (x + dx * 0.5 + px, z + dz * 0.5 + pz, y0 + dy * 0.7), (x + dx, z + dz, y0 + dy * 0.85), (x + dx * 0.5 - px, z + dz * 0.5 - pz, y0 + dy * 0.7)], [], [(0, 1, 2, 3)])
        o = bpy.data.objects.new("d", me)
        bpy.context.scene.collection.objects.link(o)
        me.materials.append(bahan((58 + int(rng.integers(0, 3)) * 14, 104 + int(rng.integers(0, 3)) * 12, 48)))


def panel_plafon(W, H, D, watt=30):
    for x in np.arange(-W / 2 + 1.0, W / 2 - 0.4, 2.0):
        for z in np.arange(1.0, D - 0.3, 2.0):
            kotak(x - 0.3, x + 0.3, H - 0.012, H + 0.01, z - 0.6, z + 0.6, (250, 248, 240), 0, nyala=6.0)


def gantung(x, y, z, c=(40, 40, 42), t=None):
    H = t or 3.3
    kotak(x - 0.005, x + 0.005, y + 0.2, H, z - 0.005, z + 0.005, (20, 20, 20), 0)
    bubut(x, z, [(0.17, y), (0.13, y + 0.10), (0.04, y + 0.2)], c, kasar=0.4)
    bubut(x, z, [(0.05, y - 0.02), (0.06, y + 0.03), (0.02, y + 0.09)], (255, 224, 170), nyala=9.0)
    lampu(x, y - 0.06, z, 22)


# ---------- hunian: 3,0 x 2,7 x 4,0 m ----------
def rumah(i):
    W, H, D = 3.4, 2.7, 4.0
    dd = [(226, 214, 190), (196, 206, 198), (214, 190, 170), (206, 210, 218), (232, 226, 214), (178, 190, 176), (222, 204, 160), (200, 184, 190)][i]
    kulit(W, H, D, dd, [(150, 104, 64), (120, 78, 48), (172, 130, 86), (132, 92, 60)][i % 4])
    lampu(0, H - 0.3, D * 0.5, 40, r=0.2)
    bubut(0, D * 0.5, [(0.16, H - 0.10), (0.19, H - 0.05), (0.1, H)], (255, 240, 214), nyala=3.0)
    if i % 4 == 0:                                           # ruang duduk
        kotak(-1.2, 1.2, 0.0, 0.012, 1.1, 3.0, [(150, 60, 52), (70, 92, 120)][i // 4], 0.004, kasar=1.0)
        sofa(-0.1, D - 0.5, 2.0, [(96, 112, 104), (150, 104, 74)][i // 4])
        kotak(-0.55, 0.45, 0.30, 0.34, 1.7, 2.3, (110, 74, 46), 0.01)
        for a in (-0.5, 0.4):
            kotak(a - 0.02, a + 0.02, 0, 0.3, 1.75, 2.25, (90, 60, 38), 0)
        gambar(-0.4, 1.65, D, 0.9, 0.6)
        gambar(0.6, 1.62, D, 0.42, 0.56)
        kotak(1.18, 1.62, 0, 0.55, D - 0.7, D - 0.25, (112, 78, 50), 0.01)
        lampu_meja(1.4, 0.55, D - 0.48)
        rak(-W / 2, -W / 2 + 0.3, 0, 2.05, 0.9, 2.1, "buku")
        tanaman(1.35, 0.8, 1.2)
    elif i % 4 == 1:                                         # kamar tidur
        kotak(-0.85, 0.75, 0.12, 0.38, D - 2.05, D - 0.06, (118, 82, 54), 0.02)
        kotak(-0.83, 0.73, 0.38, 0.58, D - 2.03, D - 0.10, (236, 232, 224), 0.07, kasar=1.0)
        kotak(-0.86, 0.76, 0.40, 0.62, D - 2.06, D - 0.75, [(96, 118, 146), (152, 84, 78)][i // 4], 0.06, kasar=1.0)
        for a in (-0.42, 0.32):
            kotak(a - 0.30, a + 0.30, 0.58, 0.72, D - 0.55, D - 0.16, (244, 242, 236), 0.06, kasar=1.0)
        kotak(-0.92, 0.82, 0.12, 1.12, D - 0.07, D, (106, 72, 46), 0.02)
        kotak(0.95, 1.4, 0, 0.55, D - 0.5, D - 0.05, (118, 82, 54), 0.01)
        lampu_meja(1.17, 0.55, D - 0.28)
        kotak(-W / 2, -W / 2 + 0.55, 0, 2.1, 1.3, 2.7, (226, 222, 212), 0.01)
        gambar(-0.05, 1.75, D, 0.8, 0.55)
        gambar(W / 2, 1.6, 1.6, 0.6, 0.8, "s")
    elif i % 4 == 2:                                         # dapur dan ruang makan
        kab = [(222, 220, 210), (88, 112, 104)][i // 4]
        kotak(-W / 2, 0.9, 0, 0.88, D - 0.6, D, kab, 0.006)
        kotak(-W / 2, 0.92, 0.88, 0.92, D - 0.63, D, (70, 68, 66), 0.006, kasar=0.25)
        kotak(-W / 2, 0.9, 1.45, 2.2, D - 0.34, D, kab, 0.006)
        for x in np.arange(-W / 2, 0.8, 0.45):
            for y0, y1, z in ((0.10, 0.84, D - 0.6), (1.48, 2.17, D - 0.34)):
                kotak(x + 0.02, x + 0.43, y0, y1, z - 0.018, z, np.array(kab) * 0.96, 0.006)
                kotak(x + 0.36, x + 0.375, y0 + 0.25, y0 + 0.40, z - 0.04, z - 0.02, (60, 56, 50), 0)
        kotak(0.95, 1.65, 0, 1.82, D - 0.68, D, (206, 208, 208), 0.03, kasar=0.3, logam=0.6)
        for x in (-1.3, -0.4, 0.3):
            bubut(x, D - 0.35, [(0.07, 0.92), (0.08, 1.05), (0.05, 1.10)], rng.integers(60, 220, 3))
        meja(-0.1, 1.7, 1.2, 0.8)
        kursi(-0.45, 2.3, 1), kursi(0.25, 2.3, 1), kursi(-0.9, 1.7, 1)
        gantung(-0.1, 1.62, 1.7, t=H)
        bubut(-0.1, 1.7, [(0.06, 0.74), (0.15, 0.80), (0.16, 0.82)], (216, 150, 70))
    else:                                                    # ruang kerja
        rak(-W / 2, 0.55, 0, 2.3, D - 0.32, D, "buku", [(120, 84, 54), (224, 220, 208)][i // 4])
        meja(0.75, 2.0, 1.4, 0.7)
        kotak(0.35, 0.95, 0.80, 1.16, 2.06, 2.09, (18, 20, 24), 0.008, kasar=0.2)
        kotak(0.61, 0.69, 0.74, 0.84, 2.05, 2.08, (40, 40, 40), 0)
        lampu_meja(1.3, 0.74, 2.1)
        kursi(0.7, 1.45, -1, (50, 52, 58))
        gambar(1.1, 1.6, D, 0.7, 0.9)
        gambar(W / 2, 1.6, 2.9, 0.9, 0.6, "s")
        tanaman(-1.25, 0.9, 1.3)
        kotak(0.5, 1.6, 0, 0.012, 1.0, 3.1, (92, 104, 118), 0.004, kasar=1.0)
    return W, H, D


# ---------- kantor: 6 x 2,9 x 6 m ----------
def kantor(i):
    W, H, D = 6.0, 2.9, 6.0
    kulit(W, H, D, [(226, 226, 222), (212, 216, 218), (230, 224, 212), (120, 128, 134)][i], [(118, 122, 126), (92, 100, 112), (146, 112, 78), (104, 100, 96)][i], (240, 240, 236), False, ubin=0.0)
    kotak(-W / 2, W / 2, 0, 0.01, 0, D, [(106, 110, 116), (86, 96, 112), (150, 138, 120), (92, 90, 88)][i], 0, kasar=1.0)
    panel_plafon(W, H, D)
    if i == 2:                                               # ruang rapat
        meja(0, 3.1, 3.4, 1.3, c=(126, 84, 52))
        for x in (-1.3, -0.5, 0.3, 1.1):
            kursi(x, 4.05, 1, (34, 36, 40)), kursi(x, 2.15, -1, (34, 36, 40))
        kotak(-1.3, 1.3, 1.0, 2.2, D - 0.05, D, (16, 18, 22), 0.01, kasar=0.15)
        tanaman(-2.5, 5.3, 1.5), tanaman(2.5, 0.9, 1.4)
    else:
        for z in (1.5, 3.4, 5.2):
            for x in (-2.0, 0.0, 2.0):
                meja(x, z, 1.5, 0.75, c=(224, 222, 214), kaki=(120, 122, 124))
                kotak(x - 0.31, x + 0.31, 0.84, 1.20, z + 0.12, z + 0.15, (22, 24, 28), 0.008, kasar=0.2)
                kotak(x - 0.03, x + 0.03, 0.74, 0.86, z + 0.12, z + 0.15, (50, 50, 52), 0)
                kotak(x - 0.7, x + 0.7, 0.74, 1.12, z + 0.36, z + 0.385, [(90, 118, 140), (150, 128, 90), 0, (70, 74, 78)][i], 0.008, kasar=1.0)
                kursi(x + rng.uniform(-0.2, 0.2), z - 0.55, -1, (40, 42, 46))
                for _ in range(3):
                    a = x + rng.uniform(-0.6, 0.5)
                    kotak(a, a + rng.uniform(0.08, 0.22), 0.74, 0.74 + rng.uniform(0.01, 0.09), z - 0.25, z - 0.05, rng.integers(120, 245, 3), 0.002)
        rak(-W / 2, W / 2 - 2.4, 0, 1.3, D - 0.4, D, "kotak", (206, 206, 200), 0.4)
        kotak(1.2, 2.2, 0, 2.1, D - 0.06, D, (120, 84, 56), 0.01)
        gambar(-1.4, 1.9, D, 1.2, 0.7)
        tanaman(2.6, 0.8, 1.4)
    return W, H, D


# ---------- toko: 4,2 x 3,3 x 6 m ----------
def konter(x0, x1, z0, z1, h=0.95, c=(92, 62, 42), atas=(222, 218, 208), kaca=False):
    kotak(x0, x1, 0, h - 0.04, z0, z1, c, 0.01)
    kotak(x0 - 0.02, x1 + 0.02, h - 0.04, h, z0 - 0.03, z1 + 0.02, atas, 0.008, kasar=0.2)


def toko(i):
    W, H, D = 4.2, 3.3, 6.0
    k = ["makan", "roti", "pangan", "buku", "apotek", "perkakas", "busana", "bunga", "cukur", "cuci", "layanan"][i]
    dd = dict(makan=(204, 178, 140), roti=(238, 226, 200), pangan=(232, 230, 220), buku=(118, 74, 52), apotek=(236, 240, 238), perkakas=(196, 186, 160), busana=(228, 222, 214),
              bunga=(190, 204, 180), cukur=(222, 226, 226), cuci=(206, 222, 228), layanan=(206, 196, 178))[k]
    kulit(W, H, D, dd, (150, 106, 66) if k in ("buku", "busana", "bunga", "roti") else (212, 206, 194), ubin=0.0 if k in ("buku", "busana", "bunga", "roti") else 0.42)
    if k in ("pangan", "apotek", "perkakas", "cuci", "layanan"):
        panel_plafon(W, H, D)
    else:
        for x in (-1.1, 1.1):
            for z in (1.6, 3.4):
                gantung(x, 2.25, z, t=H)
    L, R = -W / 2, W / 2
    if k == "makan":
        konter(-0.2, R, 4.3, 4.8, 1.05, (70, 48, 34))
        rak(-0.2, R, 1.2, 2.7, D - 0.3, D, "botol", (70, 48, 34), 0.36)
        for z in (1.2, 2.7):
            for x in (-1.35, 0.25, 1.45):
                bubut(x, z, [(0.20, 0), (0.03, 0.04), (0.03, 0.70), (0.34, 0.71), (0.34, 0.74)], (60, 44, 32))
                kursi(x - 0.02, z + 0.55, 1), kursi(x, z - 0.55, -1)
        for x in (0.2, 0.8, 1.4):
            bubut(x, 3.95, [(0.17, 0), (0.025, 0.03), (0.025, 0.70), (0.17, 0.71), (0.17, 0.76)], (130, 44, 36))
        kotak(-1.9, -0.6, 1.3, 2.4, D - 0.03, D, (28, 34, 32), 0.01)
        for y in np.arange(1.45, 2.3, 0.12):
            kotak(-1.75, rng.uniform(-1.3, -0.75), y, y + 0.03, D - 0.034, D - 0.03, (226, 224, 214), 0)
    elif k == "roti":
        konter(-1.7, 1.2, 3.2, 3.85, 1.15, (222, 212, 190))
        for y in (0.45, 0.78, 1.15):
            for x in np.arange(-1.6, 1.1, 0.17):
                c = [(196, 136, 74), (166, 100, 50), (218, 168, 104), (120, 66, 40)][int(rng.integers(4))]
                kotak(x, x + 0.13, y + 0.01, y + rng.uniform(0.06, 0.12), 3.12 if y < 1 else 3.4, 3.2 if y < 1 else 3.6, c, 0.03)
        rak(L + 0.2, R - 0.2, 0.9, 2.6, D - 0.45, D, "kosong" if False else "lipat", (150, 108, 70), 0.42)
        for y in (1.05, 1.48, 1.9, 2.32):
            for x in np.arange(-1.8, 1.8, 0.24):
                bubut(x + 0.1, D - 0.5, [(0.03, y), (0.085, y + 0.03), (0.07, y + 0.10), (0.02, y + 0.12)], (190, 124, 62), 12)
        kotak(1.35, 1.95, 0, 0.75, 1.2, 1.9, (176, 128, 84), 0.01)
        for _ in range(16):
            x, z = rng.uniform(1.4, 1.9), rng.uniform(1.25, 1.85)
            bubut(x, z, [(0.02, 0.75), (0.07, 0.78), (0.05, 0.86), (0.01, 0.88)], (206, 146, 80), 12)
    elif k in ("pangan", "perkakas", "apotek"):
        isi = {"pangan": "kaleng", "perkakas": "kotak", "apotek": "botol"}[k]
        cr = {"pangan": (222, 222, 216), "perkakas": (150, 120, 84), "apotek": (240, 242, 240)}[k]
        jr = 0.36 if k != "apotek" else 0.28
        rak(L, L + 0.42, 0, 2.35, 0.7, 5.6, isi, cr, jr)
        rak(R - 0.42, R, 0, 2.35, 0.7, 5.6, isi, cr, jr)
        rak(L + 0.6, R - 0.6, 0, 2.35, D - 0.4, D, isi, cr, jr)
        if k == "pangan":
            for x in np.arange(-0.9, 0.7, 0.42):             # peti buah
                for z in (1.3, 1.75):
                    kotak(x, x + 0.40, 0.55, 0.72, z, z + 0.42, (176, 138, 92), 0.004)
                    c = [(196, 40, 32), (232, 150, 40), (120, 164, 52), (236, 206, 70)][int(rng.integers(4))]
                    for _ in range(14):
                        a, b = x + rng.uniform(0.05, 0.35), z + rng.uniform(0.05, 0.37)
                        bubut(a, b, [(0.012, 0.70), (0.042, 0.735), (0.036, 0.775), (0.01, 0.79)], c, 10, kasar=0.35)
            kotak(-0.92, 0.80, 0, 0.55, 1.35, 2.1, (120, 90, 60), 0.01)
        else:
            rak(-0.35, 0.35, 0, 1.4, 1.8, 4.2, isi, cr, jr)
        konter(-1.4, 0.2, 4.6, 5.1, 1.0, (90, 100, 96))
        kotak(-0.5, -0.15, 1.0, 1.25, 4.75, 4.95, (34, 36, 38), 0.02)
    elif k == "buku":
        rak(L, L + 0.32, 0, 2.7, 0.7, 5.6, "buku", (92, 58, 38), 0.32)
        rak(R - 0.32, R, 0, 2.7, 0.7, 5.6, "buku", (92, 58, 38), 0.32)
        rak(L + 0.5, R - 0.5, 0, 2.7, D - 0.32, D, "buku", (92, 58, 38), 0.32)
        for z in (1.5, 3.2):
            meja(0, z, 1.5, 0.8, 0.78, (110, 70, 44))
            for x in np.arange(-0.65, 0.6, 0.24):
                for d in (-0.25, 0.05):
                    t = rng.uniform(0.03, 0.18)
                    kotak(x, x + 0.17, 0.78, 0.78 + t, z + d, z + d + 0.23, rng.integers(40, 230, 3), 0.004)
    elif k == "busana":
        for x in (L + 0.35, R - 0.35):
            for y in (1.75,):
                kotak(x - 0.015, x + 0.015, y, y + 0.03, 1.0, 5.0, (60, 58, 56), 0, logam=0.8)
            for z in np.arange(1.05, 4.95, 0.055):
                h = rng.uniform(0.65, 1.05)
                kotak(x - 0.22, x + 0.22, 1.72 - h, 1.70, z, z + 0.028, rng.integers(40, 225, 3) * np.array([1.0, 0.92, 0.88]), 0.01, kasar=1.0)
        for x in (-0.8, 0.8):                                 # boneka pajang
            bubut(x, 0.75, [(0.15, 0), (0.15, 0.02), (0.015, 0.03), (0.015, 0.85), (0.11, 0.90), (0.15, 1.05), (0.11, 1.18), (0.16, 1.38), (0.14, 1.45), (0.045, 1.49), (0.045, 1.58)], rng.integers(60, 220, 3), kasar=1.0)
        meja(0, 2.8, 1.2, 0.7, 0.8, (170, 130, 90))
        for x in np.arange(-0.5, 0.4, 0.3):
            kotak(x, x + 0.26, 0.80, 0.80 + rng.uniform(0.06, 0.2), 2.6, 2.95, rng.integers(60, 230, 3), 0.02, kasar=1.0)
        rak(-1.4, 1.4, 0.3, 2.4, D - 0.4, D, "lipat", (210, 190, 160), 0.36)
    elif k == "bunga":
        for z in (1.0, 1.7, 2.5, 3.4):
            for x in np.arange(L + 0.3, R - 0.2, 0.42):
                if abs(x) < 0.5 and z > 1.2:
                    continue
                h = rng.uniform(0.25, 0.5) + 0.25 * (z > 2)
                bubut(x, z, [(0.10, 0), (0.13, h)], [(150, 156, 158), (176, 96, 64), (70, 76, 74)][int(rng.integers(3))], logam=0.3)
                c = [(226, 60, 70), (244, 190, 60), (240, 236, 230), (206, 110, 170), (240, 130, 60)][int(rng.integers(5))]
                for _ in range(26):
                    a, r = rng.uniform(0, 6.28), rng.uniform(0, 0.2)
                    px, pz, y = x + math.cos(a) * r, z + math.sin(a) * r, h + rng.uniform(0.12, 0.45)
                    kotak(px - 0.004, px + 0.004, h - 0.05, y, pz - 0.004, pz + 0.004, (70, 110, 50), 0)
                    bubut(px, pz, [(0.008, y - 0.01), (0.038, y + 0.015), (0.03, y + 0.04), (0.006, y + 0.045)], c if rng.random() < 0.75 else (74, 122, 58), 8, kasar=0.9)
        konter(-1.2, 1.2, 4.6, 5.1, 0.95, (120, 88, 58))
        tanaman(-1.7, 5.2, 2.0), tanaman(1.7, 5.2, 1.8)
    elif k == "cukur":
        for s in (-1, 1):
            x = L + 0.05 if s < 0 else R - 0.05
            for z in (1.4, 2.8, 4.2):
                q = (x - 0.02, x + 0.02)
                kotak(*q, 1.0, 2.2, z - 0.5, z + 0.5, (196, 214, 220), 0.01, kasar=0.04, logam=1.0)
                kotak(*((L, L + 0.35) if s < 0 else (R - 0.35, R)), 0.80, 0.86, z - 0.55, z + 0.55, (236, 234, 230), 0.008)
                cx = x + (-s) * 0.95
                bubut(cx, z, [(0.26, 0), (0.26, 0.03), (0.05, 0.05), (0.05, 0.42)], (190, 192, 194), kasar=0.2, logam=1.0)
                kotak(cx - 0.28, cx + 0.28, 0.42, 0.58, z - 0.27, z + 0.27, (126, 30, 28), 0.05, kasar=0.4)
                q = (cx - s * 0.28 - 0.06, cx - s * 0.28 + 0.06)
                kotak(*q, 0.55, 1.18, z - 0.25, z + 0.25, (126, 30, 28), 0.05, kasar=0.4)
                for d in (-0.3, 0.3):
                    kotak(cx - 0.2, cx + 0.2, 0.72, 0.77, z + d - 0.03, z + d + 0.03, (30, 28, 28), 0.012)
        rak(-1.0, 1.0, 0.9, 2.2, D - 0.25, D, "botol", (230, 230, 226), 0.3)
    elif k == "cuci":
        for z0 in np.arange(1.0, 5.4, 0.72):
            for s in (-1, 1):
                for y in (0.0, 0.95):
                    a, b = ((L, L + 0.62) if s < 0 else (R - 0.62, R))
                    kotak(a, b, y + 0.02, y + 0.92, z0, z0 + 0.68, (226, 228, 228), 0.02, kasar=0.3)
                    xf = b if s < 0 else a
                    for r, c, e in ((0.23, (150, 154, 156), 0.012), (0.18, (30, 36, 42), 0.02)):
                        n = 24
                        v = [(xf - s * e, z0 + 0.34 + r * math.cos(t), y + 0.48 + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
                        me = bpy.data.meshes.new("c")
                        me.from_pydata(v, [], [tuple(range(n))])
                        o = bpy.data.objects.new("c", me)
                        bpy.context.scene.collection.objects.link(o)
                        me.materials.append(bahan(c, 0.15))
        for z in (1.6, 3.2):
            kotak(-0.45, 0.45, 0.0, 0.85, z, z + 1.0, (200, 206, 208), 0.02)
            kotak(-0.3, 0.2, 0.85, 1.05, z + 0.2, z + 0.7, (90, 130, 180), 0.03)
        kotak(-0.9, 0.9, 1.2, 2.2, D - 0.04, D, (60, 110, 150), 0.01)
    else:                                                    # layanan: bank, pos, optik, perhiasan
        konter(L + 0.2, R - 0.2, 4.0, 4.6, 1.1, (104, 72, 48), (60, 58, 56))
        for x in (-1.0, 0.0, 1.0):
            kotak(x - 0.02, x + 0.02, 1.1, 2.1, 4.1, 4.14, (170, 150, 100), 0.004, logam=0.8)
            kotak(x + 0.35, x + 0.65, 1.1, 1.38, 4.3, 4.34, (24, 26, 30), 0.01)
        rak(L + 0.2, R - 0.2, 0.5, 2.6, D - 0.35, D, "kotak", (150, 116, 80), 0.4)
        for s in (-1, 1):
            a = s * 1.55
            kotak(a - 0.32, a + 0.32, 0, 0.85, 1.0, 3.2, (112, 78, 52), 0.01)
            kotak(a - 0.30, a + 0.30, 0.85, 0.88, 1.02, 3.18, (190, 206, 210), 0.004, kasar=0.05)
            for z in np.arange(1.1, 3.1, 0.13):
                for d in (-0.15, 0.1):
                    kotak(a + d, a + d + 0.07, 0.88, 0.90, z, z + 0.05, (226, 190, 90) if rng.random() < 0.5 else (220, 224, 228), 0.004, kasar=0.2, logam=1.0)
        gambar(0, 1.9, D - 0.4, 0.8, 0.8)
    return W, H, D


def lobi():
    W, H, D = 6.0, 4.2, 8.0
    kulit(W, H, D, (198, 186, 166), (206, 200, 190), ubin=1.0, papan=False)
    for x in (-1.8, 0, 1.8):
        for z in (1.5, 4.0, 6.5):
            kotak(x - 0.5, x + 0.5, H - 0.015, H + 0.01, z - 0.5, z + 0.5, (255, 240, 214), 0, nyala=6.0)
    konter(-1.6, 1.6, 5.2, 5.9, 1.1, (70, 52, 40), (220, 214, 204))
    kotak(-2.4, 2.4, 0.4, 3.4, D - 0.08, D, (112, 80, 54), 0.02)
    for x in (-1.6, 1.6):
        kotak(x - 0.6, x + 0.6, 0, 2.4, D - 0.12, D, (180, 176, 164), 0.01, kasar=0.2, logam=1.0)
    sofa(-1.9, 2.8, 1.5, (60, 64, 70)), tanaman(2.4, 1.2, 2.2), tanaman(-2.4, 4.6, 2.0)
    return W, H, D


if __name__ == "__main__":
    folder = sys.argv[1]
    pilih = [int(q) for q in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(24)
    for no in pilih:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        _bahan.clear()
        rng = np.random.default_rng(100 + no)
        W, H, D = rumah(no) if no < 8 else kantor(no - 8) if no < 12 else toko(no - 12) if no < 23 else lobi()
        sc = bpy.context.scene
        w = bpy.data.worlds.new("W")
        sc.world = w
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = (0.82, 0.88, 1.0, 1)
        w.node_tree.nodes["Background"].inputs[1].default_value = 1.6
        cd = bpy.data.cameras.new("K")
        co = bpy.data.objects.new("K", cd)
        co.location = (0, -D, H / 2)                          # kerangka ruangan: y Blender = ke dalam
        co.rotation_euler = (math.pi / 2, 0, 0)
        sc.collection.objects.link(co)
        sc.camera = co
        cd.sensor_fit = "HORIZONTAL"
        cd.sensor_width = 36.0
        cd.lens = 36.0 * D / W
        cd.clip_start = D * 0.985
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = 32
        sc.cycles.use_denoising = True
        sc.cycles.max_bounces = 5
        sc.render.resolution_x = sc.render.resolution_y = S
        sc.render.pixel_aspect_x, sc.render.pixel_aspect_y = (W / H, 1.0) if W > H else (1.0, H / W)
        sc.view_settings.view_transform = "Standard"
        sc.view_settings.exposure = -0.25
        sc.render.filepath = os.path.join(folder, f"_ruang{no:02d}.png")
        bpy.ops.render.render(write_still=True)
        print("ruang", no, len(sc.objects), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "Ruang.blend"), compress=True)
    from PIL import Image
    im = Image.new("RGB", (6 * S, 4 * S))
    for no in range(24):
        p = os.path.join(folder, f"_ruang{no:02d}.png")
        if os.path.exists(p):
            im.paste(Image.open(p).convert("RGB"), (no % 6 * S, no // 6 * S))
    im.save(os.path.join(folder, "T_Ruang.webp"), quality=94)
    im.resize((1800, 1200)).save("/tmp/ko/_ruang.png")
