"""Trotoar bertepi kanstin granit untuk 24 blok di sekitar Alun-alun New York, dan kolam air mancurnya.

python -I alunalun.py <folder>      menulis Trotoar.glb, AirMancur.glb, dan blend-nya
Batas blok dibaca dari peta jalan versi web (kontur 0,5). Kanstin: puncak 15 cm (6 inci), muka 15 cm di atas aspal; lempeng beton 5 kaki.
x = +s, z = +za dari pusat blok; lantai silinder yang melengkung (x kuadrat / 2000) sudah masuk ke bentuknya.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np

from benda import BAJA, BETON, CAT, GRANIT, KARET, KROM, NYALA, TUANG, Benda, bl, simpan

KIRI, KANAN = [(-113.25, -67.5), (-57.75, -20.0)], [(20.25, 58.5), (68.25, 123.0), (132.75, 180.75), (190.5, 230.0)]
Z_KIRI, Z_KANAN = [(512.25, 555.0), (564.5, 620.75), (631.25, 682.5), (692.75, 738.25)], [(512.25, 564.0), (573.75, 625.25), (635.0, 680.4), (690.25, 738.25)]
BLOK = [(a, b, c, d) for a, b in KIRI for c, d in Z_KIRI] + [(a, b, c, d) for a, b in KANAN for c, d in Z_KANAN]
R, T = 3.6, 0.15


def tepi(hx, hz, d):
    """Garis tepi persegi bersudut bulat, digeser ke dalam sejauh d; titik rapat di sudut, tiap 4 m di sisi."""
    p, n = [], []
    r = R - d
    for cx, cz, a0 in ((hx - R, hz - R, 0), (-hx + R, hz - R, 90), (-hx + R, -hz + R, 180), (hx - R, -hz + R, 270)):
        for a in np.radians(np.linspace(a0, a0 + 90, 9)):
            p.append((cx + r * math.cos(a), cz + r * math.sin(a)))
            n.append((math.cos(a), math.sin(a)))
    P, N = [], []
    for i in range(len(p)):
        a, b = np.array(p[i]), np.array(p[(i + 1) % len(p)])
        k = max(1, int(np.linalg.norm(b - a) / 4))
        if np.linalg.norm(b - a) < 1.5:
            k = 1
        for j in range(k):
            P.append(a + (b - a) * j / k)
            N.append(np.array(n[i]) + (np.array(n[(i + 1) % len(n)]) - n[i]) * j / k)
    N = np.array(N)
    return np.array(P), N / np.linalg.norm(N, axis=1, keepdims=True)


def trotoar(folder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = bpy.data.materials.new("M_Trotoar")
    for no, (s0, s1, a0, a1) in enumerate(BLOK):
        hx, hz = (s1 - s0) / 2, (a1 - a0) / 2
        V, NN, U, C, F = [], [], [], [], []
        prof = [(0.0, -0.06, 1, 0), (0.0, 0.132, 1, 0.1), (0.005, 0.144, 0.6, 0.8), (0.018, T, 0, 1), (0.150, T + 0.002, 0, 1), (0.156, T - 0.006, 0, 1), (0.163, T, 0, 1)]
        cin = None
        for (d, y, nh, nv) in prof:                          # sabuk kanstin
            P, N = tepi(hx, hz, d)
            if cin is None:
                cin = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))])
            for i in range(len(P) + 1):
                q, n = P[i % len(P)], N[i % len(P)]
                l = math.hypot(nh, nv)
                V.append((q[0], y + q[0] ** 2 / 2000, q[1]))
                NN.append((n[0] * nh / l, nv / l, n[1] * nh / l))
                U.append((cin[i], y - d))
                C.append((1.0, 0, 0, 1))
        k = len(cin)
        for j in range(len(prof) - 1):
            for i in range(k - 1):
                a, b, c, d = j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i
                F += [(a, c, b), (a, d, c)]
        # lempeng beton: pita-pita searah z, dipotong di tiap titik lengkung
        P, _ = tepi(hx, hz, 0.163)
        xs = np.unique(np.round(np.concatenate([P[:, 0], np.arange(-hx + R, hx - R, 4.0)]), 3))
        atas = lambda x: hz - R + math.sqrt(max((R - 0.163) ** 2 - max(abs(x) - (hx - R), 0) ** 2, 0))
        o = len(V)
        nz = 10
        for x in xs:
            for t in np.linspace(-1, 1, nz + 1):
                z = atas(x) * t
                V.append((x, T + x * x / 2000, z))
                NN.append((-x / 1000, 1, 0))
                U.append((x + (s0 + s1) / 2, z + (a0 + a1) / 2 - 600))
                C.append((0.0, 0, 0, 1))
        for i in range(len(xs) - 1):
            for j in range(nz):
                a, b = o + i * (nz + 1) + j, o + (i + 1) * (nz + 1) + j
                F += [(a, a + 1, b + 1), (a, b + 1, b)]
        V, NN, U, C, F = map(np.array, (V, NN, U, C, F))
        me = bpy.data.meshes.new(f"SM_Blok_{no:02d}")
        me.from_pydata(bl(V).tolist(), [], F.tolist())
        u = me.uv_layers.new(name="UV")
        q = U[F.ravel()].copy()
        q[:, 1] = 1 - q[:, 1]
        u.data.foreach_set("uv", q.astype(np.float32).ravel())
        w = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
        w.data.foreach_set("color", C.astype(np.float32).ravel())
        me.normals_split_custom_set_from_vertices(bl(NN / np.linalg.norm(NN, axis=1, keepdims=True)).astype(np.float32))
        ob = bpy.data.objects.new(me.name, me)
        ob.location = ((s0 + s1) / 2, -((a0 + a1) / 2 - 625), 0)   # letak datar di berkas blend; Godot menata ulang di silinder
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(M)
    print("blok", len(BLOK), "segitiga blok terakhir", len(F))
    json.dump([[round(float(q), 3) for q in b] for b in BLOK], open(os.path.join(folder, "blok.json"), "w"))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, "Trotoar.blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, "Trotoar.glb"), export_format="GLB", export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)


def kolam(tk):
    """Kolam granit garis tengah 9,6 m, bibir untuk duduk, sembilan nosel perunggu, plakat miring."""
    m = Benda("kolam", tk < 2)
    n = (72, 36, 20)[tk]
    rin, m.rinci = m.rinci, True
    m.warna = (150, 146, 140)
    luar = [(4.86, 0.14), (4.86, 0.20), (4.80, 0.215), (4.74, 0.24), (4.70, 0.44), (4.72, 0.475), (4.80, 0.495), (4.83, 0.52), (4.83, 0.575), (4.80, 0.60), (4.26, 0.612), (4.22, 0.60), (4.20, 0.575), (4.20, 0.50), (4.24, 0.48), (4.24, 0.17)]
    m.bubut(luar if tk < 2 else [luar[i] for i in (0, 4, 7, 9, 10, 12, 15)], GRANIT, n)
    m.warna = (52, 74, 78)
    m.bubut([(4.24, 0.17), (0.001, 0.165)][::-1][::-1], GRANIT, n)
    for i in range(24 if tk == 0 else 0):                     # sambungan balok granit di bibir
        a = 2 * math.pi * (i + 0.5) / 24
        m.di(yaw=a)
        m.warna = (46, 44, 42)
        m.kotak(4.215, 4.815, 0.585, 0.6125, -0.004, 0.004, GRANIT, 0, "y")
        m.kotak(4.74, 4.832, 0.50, 0.60, -0.004, 0.004, GRANIT, 0, "xyY")
    m.di()
    m.warna = (150, 146, 140)                                 # alas nosel tengah
    m.bubut([(0.62, 0.16), (0.60, 0.44), (0.50, 0.50), (0.34, 0.54), (0.30, 0.60), (0.28, 0.74), (0.33, 0.80), (0.33, 0.84), (0.20, 0.87), (0.001, 0.875)], GRANIT, (32, 20, 10)[tk])
    m.warna = (120, 84, 44)
    m.bubut([(0.075, 0.86), (0.06, 0.92), (0.045, 0.94), (0.030, 0.90)], KROM, 18)
    for k in range(8):
        a = k * math.pi / 4
        x, z = 2.6 * math.sin(a), 2.6 * math.cos(a)
        m.warna = (120, 84, 44)
        m.bubut([(0.10, 0.16), (0.10, 0.36), (0.055, 0.40), (0.045, 0.47), (0.036, 0.49), (0.022, 0.45)], KROM, 14, (x, 0, z))
        if tk == 0:
            m.warna = (255, 236, 200)
            m.bubut([(0.09, 0.30), (0.075, 0.325), (0.001, 0.33)], NYALA, 12, (x * 0.86, 0, z * 0.86))
    m.rinci = rin
    # plakat
    m.warna = (58, 60, 62)
    m.di((0, 0.14, 6.4))
    m.kotak(-0.32, 0.32, 0, 0.06, -0.16, 0.16, GRANIT, 0.012, "y")
    m.kotak(-0.045, 0.045, 0.06, 0.86, -0.045, 0.045, CAT, 0.01, "yY")
    m.di((0, 1.0, 6.42), pitch=0.62)
    m.kotak(-0.46, 0.46, -0.03, 0.0, -0.30, 0.30, CAT, 0.012, "")
    m.warna = (150, 112, 66)
    m.kotak(-0.42, 0.42, 0.0, 0.006, -0.26, 0.26, KROM, 0.004, "y")
    if tk == 0:                                               # baris huruf timbul dan bagan busur air
        m.warna = (72, 50, 28)
        g = np.random.default_rng(3)
        for i, (z, x1) in enumerate([(-0.20, 0.30), (0.09, 0.36), (0.125, 0.34), (0.16, 0.37), (0.195, 0.20)]):
            x = -0.36
            while x < x1:
                w = g.uniform(0.02, 0.07) * (1.5 if i == 0 else 1)
                m.kotak(x, x + w, 0.006, 0.0085, z - (0.016 if i == 0 else 0.007), z + (0.016 if i == 0 else 0.007), KROM, 0, "y")
                x += w + 0.012
        t = np.linspace(0, 1, 15)
        for d in (0.0, 0.10):
            m.pipa(np.stack([-0.2 + d * t ** 2, 0 * t + 0.009, 0.05 - 0.20 * np.sin(math.pi * t)], 1), 0.004, KROM, 4)
    m.di()
    return m


if __name__ == "__main__":
    trotoar(sys.argv[1])
    simpan(sys.argv[1], "AirMancur", [kolam], 48, 3)
