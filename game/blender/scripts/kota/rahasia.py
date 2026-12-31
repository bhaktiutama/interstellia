"""Model untuk scripts/rahasia.gd. Isi dan ceritanya ada di docs/app/SPOILER-rahasia.md (jangan dibuka kalau ingin menemukannya sendiri).

python rahasia.py berkas.glb [gambar.png]
"""
import math
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
SC = bpy.context.scene
MAT = {}


def bahan(nm, w, kasar=0.5, logam=0.0, nyala=0.0, alfa=1.0, lapis=0.0):
    if nm not in MAT:
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        c = [(x / 255 / 12.92 if x / 255 <= 0.04045 else ((x / 255 + 0.055) / 1.055) ** 2.4) for x in w] + [1.0]
        b.inputs["Base Color"].default_value = c
        b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value, b.inputs["Alpha"].default_value = kasar, logam, alfa
        b.inputs["Coat Weight"].default_value = lapis
        if nyala:
            b.inputs["Emission Color"].default_value, b.inputs["Emission Strength"].default_value = c, nyala
        if alfa < 1:
            m.surface_render_method = "BLENDED"
        MAT[nm] = m
    return MAT[nm]


def jadi(me, m, induk, nm="b", halus=True, serong=0.0, seg=2):
    ob = bpy.data.objects.new(nm, me)
    SC.collection.objects.link(ob)
    me.materials.append(m)
    if serong:
        q = ob.modifiers.new("s", "BEVEL")
        q.width, q.segments, q.limit_method, q.angle_limit = serong, seg, "ANGLE", 0.6
        q.harden_normals = True
    for p in me.polygons:
        p.use_smooth = halus
    if halus and not serong:
        me.set_sharp_from_angle(angle=0.7)
    ob.parent = induk
    return ob


def kotak(induk, m, x, y, z, sx, sy, sz, serong=0.01, putar=None):
    """Pusat (x, y, z), ukuran penuh; z = atas."""
    v = [(a * sx / 2, b * sy / 2, c * sz / 2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new("k")
    me.from_pydata(v, [], f)
    ob = jadi(me, m, induk, serong=min(serong, min(sx, sy, sz) * 0.45), halus=True)
    ob.matrix_local = Matrix.Translation((x, y, z)) @ (putar or Matrix())
    return ob


def bubut(induk, m, prof, n=32, letak=(0, 0, 0), skala=(1, 1, 1), putar=None, tajam=0.7):
    v, f = [], []
    for r, z in prof:
        v += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for j in range(len(prof) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    me = bpy.data.meshes.new("b")
    me.from_pydata(v, [], f)
    ob = jadi(me, m, induk)
    ob.matrix_local = Matrix.Translation(letak) @ (putar or Matrix()) @ Matrix.Diagonal((*skala, 1))
    return ob


def bola(induk, m, letak, r, skala=(1, 1, 1), n=28, putar=None):
    k = n // 2
    return bubut(induk, m, [(max(r * math.sin(math.pi * i / k), 0.0004 * r), -r * math.cos(math.pi * i / k)) for i in range(k + 1)], n, letak, skala, putar)


def pipa(induk, m, titik, r, n=10):
    c = bpy.data.curves.new("p", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u = "3D", r, max(1, n // 4), 8
    s = c.splines.new("BEZIER")
    s.bezier_points.add(len(titik) - 1)
    for p, t in zip(s.bezier_points, titik):
        p.co = t
        p.handle_left_type = p.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("p", c)
    SC.collection.objects.link(ob)
    c.materials.append(m)
    ob.parent = induk
    return ob


def tulisan(induk, m, s, letak, u, putar=None, tebal=0.004):
    c = bpy.data.curves.new("t", "FONT")
    c.body, c.size, c.align_x, c.align_y, c.extrude, c.resolution_u = s, u, "CENTER", "CENTER", tebal, 3
    ob = bpy.data.objects.new("t", c)
    SC.collection.objects.link(ob)
    c.materials.append(m)
    ob.parent = induk
    ob.matrix_local = Matrix.Translation(letak) @ (putar or Matrix())
    return ob


def kosong(nm, induk=None, letak=(0, 0, 0)):
    o = bpy.data.objects.new(nm, None)
    SC.collection.objects.link(o)
    o.parent = induk
    o.location = letak
    return o


TEGAK = Matrix.Rotation(math.pi / 2, 4, "X")                     # tulisan di xy menjadi tegak menghadap -y


def telepon():
    o = kosong("telepon")
    biru, putih, kaca = bahan("cat_biru", (48, 116, 168), 0.35, 0.0, lapis=0.4), bahan("enamel", (236, 232, 220), 0.4), bahan("kaca_bilik", (200, 226, 232), 0.05, 0.0, 0, 0.18)
    baja, hitam, nyala = bahan("baja", (176, 180, 184), 0.28, 0.9), bahan("bakelit", (40, 40, 44), 0.25, lapis=0.5), bahan("papan_nyala", (255, 236, 196), 0.4, 0, 2.2)
    for x in (-0.44, 0.44):
        for y in (-0.44, 0.44):
            kotak(o, biru, x, y, 1.14, 0.07, 0.07, 2.28, 0.012)
    kotak(o, biru, 0, 0, 0.05, 0.98, 0.98, 0.10, 0.015), kotak(o, biru, 0, 0, 2.36, 1.02, 1.02, 0.20, 0.03), kotak(o, biru, 0, 0, 2.49, 0.80, 0.80, 0.08, 0.03)
    for sx, sy in ((1, 0), (-1, 0), (0, 1)):
        a = Matrix.Rotation(math.pi / 2 if sx else 0, 4, "Z")
        for z, t in ((0.34, 0.42), (2.22, 0.06), (1.30, 0.035)):
            kotak(o, biru, sx * 0.44, sy * 0.44, z, 0.82, 0.035, t, 0.006, a)
        for q in (-0.137, 0.137):
            kotak(o, biru, sx * 0.44 + (0 if sx else q), sy * 0.44 + (q if sx else 0), 1.36, 0.022, 0.028, 1.66, 0.004, a)
        kotak(o, kaca, sx * 0.44, sy * 0.44, 1.38, 0.82, 0.006, 1.66, 0, a)
    for x, y, r in ((0, -0.515, 0), (0.515, 0, 1), (-0.515, 0, 3)):
        kotak(o, nyala, x * 0.995, y * 0.995, 2.36, 0.78, 0.01, 0.13, 0.002, Matrix.Rotation(r * math.pi / 2, 4, "Z"))
        tulisan(o, biru, "TELEPHONE", (x * 1.012, y * 1.012, 2.36), 0.105, Matrix.Rotation(r * math.pi / 2, 4, "Z") @ TEGAK)
    kotak(o, putih, 0, 0.40, 1.32, 0.56, 0.03, 0.80, 0.008)
    kotak(o, hitam, -0.02, 0.33, 1.32, 0.27, 0.13, 0.40, 0.03)
    kotak(o, baja, 0.02, 0.262, 1.34, 0.15, 0.012, 0.18, 0.004)
    for i in range(4):
        for j in range(3):
            kotak(o, hitam, -0.024 + j * 0.044, 0.253, 1.405 - i * 0.044, 0.032, 0.012, 0.032, 0.005)
    kotak(o, baja, 0.02, 0.262, 1.19, 0.10, 0.01, 0.05, 0.004), kotak(o, putih, 0, 0.30, 0.86, 0.60, 0.24, 0.03, 0.008), kotak(o, bahan("buku_kuning", (222, 180, 50), 0.8), 0.14, 0.29, 0.895, 0.20, 0.17, 0.04, 0.004)
    g = kosong("gagang", o, (-0.20, 0.27, 1.34))
    pipa(g, hitam, [(0, 0.0, -0.09), (0, -0.045, 0), (0, 0.0, 0.09)], 0.016)
    bubut(g, hitam, [(0.001, -0.02), (0.030, -0.018), (0.032, 0.008), (0.018, 0.022), (0.001, 0.024)], 20, (0, 0.012, 0.10), putar=Matrix.Rotation(-math.pi / 2, 4, "X"))
    bubut(g, hitam, [(0.001, -0.02), (0.030, -0.018), (0.032, 0.008), (0.018, 0.022), (0.001, 0.024)], 20, (0, 0.012, -0.10), putar=Matrix.Rotation(-math.pi / 2, 4, "X"))
    pipa(o, baja, [(-0.20, 0.27, 1.22), (-0.22, 0.20, 1.02), (-0.13, 0.22, 0.98), (-0.08, 0.31, 1.12)], 0.007)


def pintu():
    o = kosong("pintu")
    kayu, kusen, kuning = bahan("cat_kuning", (206, 150, 34), 0.42, lapis=0.3), bahan("kusen_putih", (228, 222, 208), 0.5), bahan("kuningan", (206, 160, 74), 0.25, 1.0)
    for x in (-0.53, 0.53):
        kotak(o, kusen, x, 0, 1.08, 0.12, 0.20, 2.16, 0.012)
        kotak(o, kusen, x, 0, 0.12, 0.15, 0.23, 0.24, 0.012)
    kotak(o, kusen, 0, 0, 2.20, 1.22, 0.20, 0.13, 0.012), kotak(o, kusen, 0, 0, 2.29, 1.32, 0.26, 0.05, 0.015), kotak(o, bahan("batu_ambang", (150, 146, 138), 0.85), 0, 0, 0.02, 1.24, 0.42, 0.06, 0.02)
    d = kosong("daun", o, (-0.46, 0, 0.05))
    kotak(d, kayu, 0.46, 0, 1.04, 0.90, 0.045, 2.05, 0.006)
    for z, t in ((0.42, 0.56), (1.02, 0.36), (1.63, 0.62)):
        for x in (0.25, 0.67):
            for y in (-0.024, 0.024):
                for a, b, c, e in ((x, z + t / 2, 0.34, 0.022), (x, z - t / 2, 0.34, 0.022)):
                    kotak(d, kayu, a, y, b, c, 0.014, e, 0.005)
                for a in (x - 0.16, x + 0.16):
                    kotak(d, kayu, a, y, z, 0.022, 0.014, t, 0.005)
                kotak(d, kayu, x, y * 0.92, z, 0.24, 0.012, t - 0.12, 0.012)
    for y in (-1, 1):
        bubut(d, kuning, [(0.001, 0.0), (0.030, 0.002), (0.030, 0.008), (0.011, 0.014), (0.011, 0.034), (0.026, 0.044), (0.031, 0.060), (0.022, 0.074), (0.001, 0.078)], 24, (0.84, y * 0.023, 1.0), putar=Matrix.Rotation(-y * math.pi / 2, 4, "X"))
        kotak(d, kuning, 0.84, y * 0.025, 1.0, 0.055, 0.006, 0.19, 0.003)
    bola(d, bahan("lubang_intip", (30, 40, 60), 0.05, 0.4), (0.46, -0.024, 1.52), 0.014, (1, 0.5, 1), 16)


def bebek():
    o = kosong("bebek")
    kuning, oranye, hitam, putih = bahan("karet_kuning", (250, 200, 24), 0.32, lapis=0.6), bahan("karet_oranye", (236, 108, 22), 0.38, lapis=0.4), bahan("mata_hitam", (12, 12, 14), 0.12, lapis=1.0), bahan("kilau_mata", (250, 250, 250), 0.2)
    p = [(0.02, 0.0), (0.72, 0.02), (1.02, 0.18), (1.18, 0.46), (1.20, 0.72), (1.06, 0.98), (0.78, 1.16), (0.42, 1.25), (0.02, 1.27)]
    q = bubut(o, kuning, p, 48, skala=(1.28, 1.0, 1.0))
    me = q.data
    for v in me.vertices:                                       # ekor terangkat di belakang, dada membulat di depan
        t = max(0.0, (-v.co.x - 0.45) / 0.75)
        v.co.z += 0.42 * t * t * (v.co.z / 1.27 + 0.35)
        v.co.y *= 1.0 - 0.42 * min(t, 1.0)
        v.co.x -= 0.16 * t * t
    bola(o, kuning, (0.72, 0, 1.78), 0.66, (1.0, 0.95, 0.98), 44)
    bubut(o, kuning, [(0.70, 0.0), (0.56, 0.16), (0.52, 0.30), (0.56, 0.44)], 40, (0.66, 0, 1.02))
    for s in (-1, 1):
        w = bola(o, kuning, (-0.18, s * 0.98, 0.80), 0.56, (1.15, 0.34, 0.62), 32, Matrix.Rotation(0.22, 4, "Y"))
        for v in w.data.vertices:
            t = max(0.0, -v.co.x / 0.56)
            v.co.z += 0.22 * t * t
        bola(o, hitam, (1.18, s * 0.33, 1.95), 0.115, (0.6, 0.85, 1.0), 24, Matrix.Rotation(s * 0.5, 4, "Z"))
        bola(o, putih, (1.245, s * 0.315, 2.005), 0.030, n=14)
    b = bola(o, oranye, (1.36, 0, 1.70), 0.30, (1.15, 1.05, 0.30), 32)
    for v in b.data.vertices:
        v.co.z += 0.10 * max(0.0, v.co.x / 0.3) ** 2
    bola(o, oranye, (1.32, 0, 1.60), 0.24, (1.05, 0.95, 0.26), 28)


def robot():
    o = kosong("robot")
    putih, abu, hitam = bahan("plastik_putih", (236, 236, 232), 0.30, lapis=0.5), bahan("plastik_abu", (96, 102, 108), 0.5), bahan("layar_hitam", (10, 12, 16), 0.08, lapis=1.0)
    merah, mata = bahan("telinga_dalam", (232, 140, 140), 0.6), bahan("mata_nyala", (110, 232, 255), 0.4, 0, 4.0)
    bubut(o, abu, [(0.001, 0.012), (0.150, 0.012), (0.165, 0.022), (0.168, 0.045)], 48)
    bubut(o, putih, [(0.168, 0.045), (0.172, 0.050), (0.170, 0.075), (0.150, 0.100), (0.110, 0.118), (0.001, 0.124)], 48)
    bubut(o, abu, [(0.1735, 0.052), (0.1745, 0.058), (0.1735, 0.064)], 48)
    k = kosong("kepala", o, (0.03, 0, 0.115))
    bola(k, putih, (0, 0, 0.075), 0.085, (1.0, 1.08, 0.92), 36)
    bola(k, hitam, (0.030, 0, 0.078), 0.066, (0.98, 1.12, 0.78), 32)
    for s in (-1, 1):
        t = bubut(k, putih, [(0.034, 0.0), (0.024, 0.030), (0.012, 0.056), (0.001, 0.070)], 20, (-0.012, s * 0.054, 0.130), (0.55, 1.0, 1.0), Matrix.Rotation(-s * 0.32, 4, "X"))
        bubut(k, merah, [(0.022, 0.0), (0.014, 0.026), (0.001, 0.046)], 16, (0.002, s * 0.055, 0.138), (0.45, 1.0, 1.0), Matrix.Rotation(-s * 0.32, 4, "X"))
    e = kosong("mata", k, (0.0935, 0, 0.086))
    for s in (-1, 1):
        kotak(e, mata, 0, s * 0.027, 0, 0.004, 0.016, 0.026, 0.0019)
    ek = kosong("ekor", o, (-0.155, 0, 0.09))
    pipa(ek, abu, [(0, 0, 0), (-0.055, 0, 0.03), (-0.065, 0, 0.10), (-0.035, 0, 0.16)], 0.009)
    bola(ek, mata, (-0.035, 0, 0.165), 0.014, n=16)


def balon():
    o = kosong("balon")
    prof = [(0.9, -8.4), (1.5, -7.6), (3.0, -5.6), (4.8, -3.2), (6.3, -0.6), (7.0, 1.8), (6.9, 4.0), (6.0, 6.2), (4.4, 7.8), (2.2, 8.8), (0.02, 9.1)]
    n, w = 96, [bahan("kain_merah", (198, 46, 40), 0.75), bahan("kain_krem", (240, 226, 196), 0.75), bahan("kain_biru", (32, 84, 132), 0.75), bahan("kain_krem", (240, 226, 196), 0.75)]
    hal = []                                                     # profil dihaluskan
    for j in range(len(prof) - 1):
        for t in range(4):
            a, b, c, d = (np.array(prof[max(0, min(len(prof) - 1, j + q))]) for q in (-1, 0, 1, 2))
            t_ = t / 4
            hal.append(0.5 * ((2 * b) + (-a + c) * t_ + (2 * a - 5 * b + 4 * c - d) * t_ ** 2 + (-a + 3 * b - 3 * c + d) * t_ ** 3))
    hal.append(np.array(prof[-1]))
    v, f = [], []
    for r, z in hal:
        for i in range(n):
            a = 2 * math.pi * i / n
            g = 1.0 + 0.030 * abs(math.sin(a * 8)) * min(1.0, r / 4)        # panel menggembung di antara jahitan
            v.append((r * g * math.cos(a), r * g * math.sin(a), z))
    for j in range(len(hal) - 1):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    me = bpy.data.meshes.new("balon")
    me.from_pydata(v, [], f)
    for m in (w[0], w[1], w[2]):
        me.materials.append(m)
    ob = bpy.data.objects.new("kain", me)
    SC.collection.objects.link(ob)
    ob.parent = o
    for p in me.polygons:
        p.use_smooth = True
        p.material_index = [0, 1, 2, 1][(p.index % n) // 6 % 4]
    anyam, kulit, baja, api = bahan("rotan", (150, 104, 56), 0.85), bahan("kulit_coklat", (92, 54, 32), 0.6), bahan("baja", (176, 180, 184), 0.28, 0.9), bahan("api", (255, 170, 60), 0.5, 0, 6.0)
    for z in np.arange(-12.0, -10.95, 0.075):
        for a in range(4):
            q = Matrix.Rotation(a * math.pi / 2, 4, "Z")
            kotak(o, anyam, *(q @ Vector((0.70, 0, z))), 0.055 if int(round(z / 0.075)) % 2 else 0.07, 1.44, 0.066, 0.012, q)
    for x in (-0.70, 0.70):
        for y in (-0.70, 0.70):
            kotak(o, kulit, x, y, -11.5, 0.11, 0.11, 1.16, 0.02), pipa(o, baja, [(x, y, -10.9), (x * 1.05, y * 1.05, -9.4), (x * 0.95, y * 0.95, -8.2)], 0.012)
    kotak(o, anyam, 0, 0, -12.05, 1.42, 1.42, 0.05, 0.01)
    for a in range(4):
        q = Matrix.Rotation(a * math.pi / 2, 4, "Z")
        kotak(o, kulit, *(q @ Vector((0.70, 0, -10.90))), 0.12, 1.50, 0.08, 0.03, q)
    kotak(o, baja, 0, 0, -9.35, 1.5, 0.04, 0.04, 0.01), kotak(o, baja, 0, 0, -9.35, 0.04, 1.5, 0.04, 0.01)
    bubut(o, baja, [(0.16, -0.25), (0.20, 0.0), (0.24, 0.18), (0.22, 0.18), (0.18, 0.0)], 24, (0, 0, -9.15))
    bubut(kosong("semburan", o, (0, 0, -8.95)), api, [(0.10, 0.0), (0.17, 0.35), (0.10, 0.95), (0.01, 1.5)], 16)


def peti():
    o = kosong("peti")
    kayu, besi, emas = bahan("kayu_tua", (96, 62, 36), 0.8), bahan("besi_tua", (92, 88, 82), 0.5, 0.85), bahan("emas", (240, 188, 72), 0.22, 1.0)
    for i in range(4):
        z = 0.05 + i * 0.095
        kotak(o, kayu, 0, -0.27, z + 0.04, 0.92, 0.035, 0.088, 0.008), kotak(o, kayu, 0, 0.27, z + 0.04, 0.92, 0.035, 0.088, 0.008)
        for s in (-1, 1):
            kotak(o, kayu, s * 0.45, 0, z + 0.04, 0.035, 0.52, 0.088, 0.008)
    kotak(o, kayu, 0, 0, 0.04, 0.92, 0.55, 0.04, 0.006)
    for x in (-0.30, 0.30):
        for y in (-0.292, 0.292):
            kotak(o, besi, x, y, 0.23, 0.06, 0.012, 0.42, 0.003)
    t = kosong("tutup", o, (0, 0.28, 0.43))
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        kotak(t, kayu, 0, -0.28 + 0.27 * math.cos(a), 0.20 * math.sin(a), 0.94, 0.095, 0.035, 0.008, Matrix.Rotation(math.pi / 2 - a if False else -(math.pi / 2 - a), 4, "X"))
    for x in (-0.46, 0.46):
        me = bpy.data.meshes.new("u")
        vv = [(0, -0.28 + 0.27 * math.cos(math.pi * i / 14), 0.20 * math.sin(math.pi * i / 14)) for i in range(15)]
        me.from_pydata(vv, [], [tuple(range(15)) if x > 0 else tuple(range(14, -1, -1))])
        q = jadi(me, kayu, t, halus=False)
        q.location.x = x * 0.985
    for x in (-0.30, 0.30):
        pipa(t, besi, [(x, -0.28 + 0.292 * math.cos(math.pi * i / 8), 0.222 * math.sin(math.pi * i / 8)) for i in range(9)], 0.016)
    kotak(t, emas, 0, -0.565, -0.02, 0.11, 0.022, 0.14, 0.012), bubut(t, bahan("lubang_intip", (30, 40, 60), 0.05, 0.4), [(0.001, 0), (0.014, 0.002), (0.001, 0.004)], 12, (0, -0.578, -0.03), putar=Matrix.Rotation(math.pi / 2, 4, "X"))
    r = np.random.default_rng(4)
    isi = kosong("isi", o)
    for _ in range(150):
        x, y = r.uniform(-0.40, 0.40), r.uniform(-0.22, 0.22)
        z = 0.24 + 0.11 * (1 - (x / 0.42) ** 2) * (1 - (y / 0.26) ** 2) + r.uniform(-0.02, 0.012)
        bubut(isi, emas, [(0.001, -0.003), (0.021, -0.003), (0.022, 0.0), (0.021, 0.003), (0.001, 0.003)], 14, (x, y, z), putar=Matrix.Rotation(r.uniform(-0.6, 0.6), 4, "X") @ Matrix.Rotation(r.uniform(-0.6, 0.6), 4, "Y"))


def astronot():
    o = kosong("astronot")
    putih, emas, abu, jingga = bahan("keramik_putih", (240, 238, 230), 0.22, lapis=0.8), bahan("kaca_helm", (232, 168, 62), 0.08, 0.95), bahan("plastik_abu", (96, 102, 108), 0.5), bahan("keramik_jingga", (222, 98, 34), 0.25, lapis=0.8)
    bubut(o, bahan("batu_ambang", (150, 146, 138), 0.85), [(0.001, 0), (0.060, 0), (0.064, 0.008), (0.056, 0.020), (0.001, 0.024)], 28)
    for s in (-1, 1):
        bubut(o, putih, [(0.001, 0.0), (0.021, 0.002), (0.022, 0.014), (0.019, 0.030), (0.020, 0.062)], 20, (0, s * 0.021, 0.022)), bubut(o, abu, [(0.0225, 0.0), (0.0235, 0.004), (0.0225, 0.010)], 20, (0, s * 0.021, 0.023))
        pipa(o, putih, [(0, s * 0.036, 0.128), (0.004, s * 0.056, 0.105), (0.018, s * 0.050 if s < 0 else s * 0.062, 0.088 if s < 0 else 0.150)], 0.0125, 16)
        bola(o, abu, (0.020, s * 0.050 if s < 0 else s * 0.063, 0.084 if s < 0 else 0.158), 0.0135, n=18)
    bubut(o, putih, [(0.030, 0.075), (0.040, 0.085), (0.042, 0.110), (0.036, 0.135), (0.020, 0.146)], 28, skala=(0.85, 1.0, 1.0))
    kotak(o, abu, -0.040, 0, 0.112, 0.030, 0.056, 0.060, 0.008), kotak(o, jingga, 0.035, 0, 0.112, 0.008, 0.030, 0.020, 0.003)
    bola(o, putih, (0, 0, 0.176), 0.042, (1, 1.04, 1), 32), bola(o, emas, (0.013, 0, 0.177), 0.0355, (0.95, 1.05, 0.80), 28)
    bubut(o, jingga, [(0.031, 0.0), (0.033, 0.004), (0.031, 0.008)], 28, (0, 0, 0.138))


def mesin():
    o = kosong("mesin")
    merah, hitam, baja, layar, nyala = bahan("cat_merah_tua", (206, 52, 48), 0.35, lapis=0.5), bahan("bakelit", (40, 40, 44), 0.25, lapis=0.5), bahan("baja", (176, 180, 184), 0.28, 0.9), bahan("kaca_bilik", (200, 226, 232), 0.05, 0.0, 0, 0.18), bahan("papan_nyala", (255, 236, 196), 0.4, 0, 2.2)
    kotak(o, merah, 0, 0.0, 0.95, 0.96, 0.72, 1.86, 0.03), kotak(o, hitam, 0, 0, 0.03, 0.88, 0.64, 0.06, 0.01)
    kotak(o, nyala, 0, -0.365, 1.74, 0.84, 0.012, 0.15, 0.004), tulisan(o, merah, "COLD SURPRISE", (0, -0.374, 1.74), 0.088, TEGAK)
    kotak(o, hitam, -0.14, -0.355, 1.10, 0.56, 0.02, 1.04, 0.006)
    r = np.random.default_rng(3)
    for i in range(4):
        z = 0.66 + i * 0.25
        kotak(o, baja, -0.14, -0.37, z, 0.54, 0.05, 0.012, 0.003)
        for j in range(6):
            c = bahan("kaleng%d" % ((i * 5 + j * 3) % 6), [(40, 130, 150), (230, 180, 40), (200, 70, 50), (90, 60, 130), (60, 140, 70), (232, 232, 226)][(i * 5 + j * 3) % 6], 0.3, 0.6)
            bubut(o, c, [(0.001, 0), (0.026, 0.0), (0.029, 0.008), (0.029, 0.100), (0.025, 0.108), (0.001, 0.109)], 18, (-0.365 + j * 0.090, -0.378, z + 0.008))
    kotak(o, layar, -0.14, -0.412, 1.10, 0.56, 0.006, 1.04, 0)
    for x in (-0.425, 0.145):
        kotak(o, baja, x, -0.385, 1.10, 0.02, 0.06, 1.06, 0.004)
    kotak(o, hitam, 0.32, -0.362, 1.20, 0.19, 0.012, 0.56, 0.006), kotak(o, bahan("mata_nyala", (110, 232, 255), 0.4, 0, 4.0), 0.32, -0.370, 1.40, 0.13, 0.006, 0.05, 0.002)
    for i in range(4):
        for j in range(3):
            kotak(o, baja, 0.275 + j * 0.045, -0.372, 1.30 - i * 0.048, 0.032, 0.012, 0.034, 0.005)
    kotak(o, baja, 0.32, -0.374, 1.03, 0.045, 0.016, 0.075, 0.004), kotak(o, hitam, -0.14, -0.360, 0.32, 0.56, 0.02, 0.20, 0.01), kotak(o, baja, -0.14, -0.372, 0.33, 0.50, 0.012, 0.14, 0.008)


def kertas():
    o = kosong("kertas")
    m = bahan("kertas_putih", (244, 240, 228), 0.9)
    me = bpy.data.meshes.new("kertas")
    # hidung +x; dua sayap dan lunas
    v = [(0.20, 0, 0), (-0.16, 0.13, 0.035), (-0.16, 0.012, 0.028), (-0.16, 0, -0.055), (-0.16, -0.012, 0.028), (-0.16, -0.13, 0.035), (0.20, 0, 0.001)]
    f = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)]
    f += [tuple(q[::-1]) for q in f]
    me.from_pydata(v + v, [], f[:4] + [tuple(i + 7 for i in q) for q in f[4:]])
    jadi(me, m, o, halus=False)


for q in (telepon, pintu, bebek, robot, balon, peti, astronot, mesin, kertas):
    q()
bpy.context.view_layer.update()
# satukan bagian di bawah tiap simpul kosong, lalu panggang keterbukaan ke warna titik
akar = [o for o in SC.objects if o.type == "EMPTY"]
dg = bpy.context.evaluated_depsgraph_get()
hasil = []
for e in akar:
    anak = [c for c in e.children if c.type in ("MESH", "CURVE", "FONT")]
    if not anak:
        continue
    bm = []
    for c in anak:
        me = bpy.data.meshes.new_from_object(c.evaluated_get(dg), depsgraph=dg)
        me.transform(e.matrix_world.inverted() @ c.matrix_world)
        ob = bpy.data.objects.new("g", me)
        SC.collection.objects.link(ob)
        bm.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for b in bm:
        b.select_set(True)
    bpy.context.view_layer.objects.active = bm[0]
    if len(bm) > 1:
        bpy.ops.object.join()
    g = bpy.context.view_layer.objects.active
    g.name = "SM_" + e.name
    g.parent = e
    hasil.append(g)
    for c in anak:
        bpy.data.objects.remove(c)
SC.render.engine = "CYCLES"
SC.cycles.device, SC.cycles.samples = "CPU", 48
SC.render.bake.target = "VERTEX_COLORS"
w = bpy.data.worlds.new("w")
SC.world = w
w.light_settings.distance = 0.6
for i, e in enumerate([a for a in akar if a.parent is None]):
    e.location.x += i * 40
bpy.context.view_layer.update()
for g in hasil:
    a = g.data.color_attributes.new("ao", "BYTE_COLOR", "CORNER")
    g.data.color_attributes.active_color = a
    bpy.ops.object.select_all(action="DESELECT")
    g.select_set(True)
    bpy.context.view_layer.objects.active = g
    bpy.ops.object.bake(type="AO")
    z = np.empty(len(a.data) * 4, np.float32)
    a.data.foreach_get("color", z)
    z = z.reshape(-1, 4)
    z[:, :3] = 0.30 + 0.70 * z[:, :3]
    z[:, 3] = 1
    a.data.foreach_set("color", z.ravel())
    print(g.name, len(g.data.loop_triangles) or sum(len(p.vertices) - 2 for p in g.data.polygons), flush=True)
for i, e in enumerate([a for a in akar if a.parent is None]):
    e.location.x -= i * 40
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_format="GLB", export_apply=True, export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
if len(sys.argv) > 2:
    for i, e in enumerate([a for a in akar if a.parent is None]):
        e.location = ((i % 5) * 3.0, (i // 5) * 4.0, 0.0 if e.name != "balon" else 2.0)
        k = {"robot": 6.0, "astronot": 9.0, "kertas": 5.0, "balon": 0.13, "bebek": 0.8, "peti": 1.8}.get(e.name, 1.0)
        e.scale = (k, k, k)
        e.rotation_euler.z = {"bebek": -1.2, "robot": -1.2, "astronot": -1.3, "kertas": -0.6}.get(e.name, 0.35)
    for m in MAT.values():                                       # AO ikut di gambar pemeriksaan
        t = m.node_tree
        b = t.nodes["Principled BSDF"]
        x, c = t.nodes.new("ShaderNodeMix"), t.nodes.new("ShaderNodeVertexColor")
        x.data_type, x.blend_type, c.layer_name = "RGBA", "MULTIPLY", "ao"
        x.inputs[0].default_value = 1.0
        x.inputs[6].default_value = b.inputs["Base Color"].default_value
        t.links.new(c.outputs[0], x.inputs[7]), t.links.new(x.outputs[2], b.inputs["Base Color"])
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value, w.node_tree.nodes["Background"].inputs[1].default_value = (0.55, 0.62, 0.70, 1), 0.7
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN"))
    l.data.energy, l.data.angle, l.rotation_euler = 3.0, 0.2, (0.6, 0.35, 0.4)
    SC.collection.objects.link(l)
    k = bpy.data.objects.new("k", bpy.data.cameras.new("k"))
    k.location, k.data.lens = (6.0, -13.5, 6.0), 34
    k.rotation_euler = (Vector((6.0, 2.0, 1.2)) - k.location).to_track_quat("-Z", "Y").to_euler()
    SC.collection.objects.link(k)
    SC.camera = k
    SC.render.resolution_x, SC.render.resolution_y, SC.render.filepath = 1500, 850, sys.argv[2]
    SC.cycles.samples = 40
    SC.view_settings.view_transform = "Standard"
    bpy.ops.render.render(write_still=True)
