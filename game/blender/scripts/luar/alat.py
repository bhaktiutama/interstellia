"""Alat bangun mesh luar stasiun. Tiap titik = jangkar x ukuran benda + geser (meter), jadi satu model bisa direntang
ke ukuran berapa pun di shader tanpa ikut melar detailnya (pintu, pipa, dan talang tetap berukuran nyata).
Jangkar: x dan z -0,5..0,5, y 0..1 (dasar menempel di kulit lambung). Lokal x = tangen, y = ke luar, z = sumbu stasiun.
Bahan: 0 panel cat (warna benda), 1 logam gelap, 2 logam terang, 3 kaca jendela, 4 foil emas, 5 lampu hangat, 6 hitam doff,
7 sirip radiator, 8 jingga peringatan, 9 lampu merah, 10 panel surya, 11 putih, 12 abu, 13 lampu putih, 14 semburan mesin."""
import numpy as np, bpy, math

class M:
    def __init__(s, nama, ukur=(1, 1, 1)):
        s.nama = nama; s.u = np.array(ukur, float); s.A = []; s.O = []; s.F = []; s.B = []; s.H = []; s.n = 0
    def _t(s, a, o, f, b, halus):
        a = np.asarray(a, float); o = np.asarray(o, float); s.A.append(a); s.O.append(o)
        for q in f: s.F.append([i + s.n for i in q]); s.B.append(b); s.H.append(halus)
        s.n += len(a)
    # kotak yang direntang: sudut bawah (a0,o0) dan atas (a1,o1), tepi dipangkas p meter
    def kotak(s, a0, o0, a1, o1, b=0, p=0.12, muka='xXyYzZ'):
        a0, o0, a1, o1 = map(lambda q: np.array(q, float), (a0, o0, a1, o1))
        V = []; AA = []; idx = {}
        for i in range(8):
            c = [(i >> k) & 1 for k in range(3)]
            for ax in range(3):                         # tiap sudut tiga titik, satu per muka
                a = np.where(c, a1, a0); o = np.where(c, o1, o0).copy()
                for k in range(3):
                    if k != ax: o[k] += -p if c[k] else p
                idx[(i, ax)] = len(V); V.append(o); AA.append(a)
        F = []
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for sisi in (0, 1):
                if ('xyz'[ax] if sisi == 0 else 'XYZ'[ax]) not in muka: continue
                q = [idx[((sisi << ax) | (du << u) | (dv << v), ax)] for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1))]
                F.append(q if sisi else q[::-1])
        if p > 0:
            for ax in range(3):                         # rusuk sejajar sumbu ax
                u, v = (ax + 1) % 3, (ax + 2) % 3
                for du in (0, 1):
                    for dv in (0, 1):
                        i0 = (du << u) | (dv << v); i1 = i0 | (1 << ax)
                        q = [idx[(i0, u)], idx[(i1, u)], idx[(i1, v)], idx[(i0, v)]]
                        F.append(q if (du ^ dv) else q[::-1])
            for i in range(8):
                q = [idx[(i, 0)], idx[(i, 1)], idx[(i, 2)]]
                F.append(q if bin(i).count('1') % 2 else q[::-1])
        s._t(AA, V, F, b, False); return s
    # benda ukuran tetap di jangkar a: kotak pusat t ukuran d
    def tetap(s, a, t, d, b=1, p=0.03, R=None):
        d = np.array(d, float) / 2; n0 = s.n; k = len(s.A)
        s.kotak((0, 0, 0), -d, (0, 0, 0), d, b, min(p, d.min() * 0.6))
        o = s.O[k]
        if R is not None: o = o @ np.array(R, float).T
        s.O[k] = o + np.array(t, float); s.A[k] = np.tile(np.array(a, float), (len(o), 1)); return s
    # benda putar: profil [(jangkar r, r, jangkar aksial, aksial)], sumbu 'x' 'y' 'z'
    def putar(s, prof, n=20, b=0, sumbu='z', a=(0, 0, 0), t=(0, 0, 0), halus=True, tutup=(True, True), a0=0.0, a1=None, R=None, arah=None):
        prof = [tuple(q) for q in prof]; penuh = a1 is None; a1 = a0 + 2 * math.pi if penuh else a1
        m = n if penuh else n + 1
        ex, ey, ez = {'z': ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 'y': ((0, 0, 1), (1, 0, 0), (0, 1, 0)), 'x': ((0, 1, 0), (0, 0, 1), (1, 0, 0))}[sumbu]
        E = np.array([ex, ey, ez], float)
        if R is not None: E = E @ np.array(R, float).T
        A = []; O = []
        for (ar, r, az, z) in prof:
            for i in range(m):
                w = a0 + (a1 - a0) * i / n; c, si = math.cos(w), math.sin(w); d = E[0] * c + E[1] * si
                A.append(np.array(a, float) + d * ar + E[2] * az); O.append(np.array(t, float) + d * r + E[2] * z)
        F = []
        for j in range(len(prof) - 1):
            for i in range(n):
                k = (i + 1) % m
                F.append([j * m + i, j * m + k, (j + 1) * m + k, (j + 1) * m + i])
        s._t(A, O, F, b, halus)
        for ujung, ya in ((0, tutup[0]), (len(prof) - 1, tutup[1])):
            if ya and penuh and (prof[ujung][0] > 1e-6 or prof[ujung][1] > 1e-6):
                k = [ujung * m + i for i in range(m)]; aa = [A[i] for i in k]; oo = [O[i] for i in k]
                q = list(range(m)); s._t(aa, oo, [q[::-1] if ujung == 0 else q], b, False)
        return s
    # selubung antar penampang [(z, [(x, y), ...])]; b boleh daftar bahan per sisi
    def lofi(s, ring, b=0, tutup=(True, True), halus=False):
        n = len(ring[0][1]); O = [(x, y, z) for z, r in ring for x, y in r]
        for i in range(n):
            for j in range(len(ring) - 1):
                k = (i + 1) % n; q = [O[j * n + i], O[j * n + k], O[(j + 1) * n + k], O[(j + 1) * n + i]]
                s._t(np.zeros((4, 3)), q, [[0, 1, 2, 3]], b[i] if isinstance(b, (list, tuple)) else b, halus)
        bb = b[0] if isinstance(b, (list, tuple)) else b
        if tutup[0]: s._t(np.zeros((n, 3)), O[:n], [list(range(n))[::-1]], bb, False)
        if tutup[1]: s._t(np.zeros((n, 3)), O[-n:], [list(range(n))], bb, False)
        return s
    # torus di bidang xy: jari-jari R, tabung r (boleh fungsi sudut), nb potong keliling, nr potong tabung
    def torus(s, R, r, nb=48, nr=12, b=0, z=0.0, a0=0.0, a1=None, bent=None):
        penuh = a1 is None; a1 = a0 + 2 * math.pi if penuh else a1; m = nb if penuh else nb + 1; O = []
        for i in range(m):
            w = a0 + (a1 - a0) * i / nb
            for j in range(nr):
                q = 2 * math.pi * j / nr; dr, dz = (r * math.cos(q), r * math.sin(q)) if bent is None else bent(q); O.append(((R + dr) * math.cos(w), (R + dr) * math.sin(w), z + dz))
        F = [[i * nr + j, ((i + 1) % m) * nr + j, ((i + 1) % m) * nr + (j + 1) % nr, i * nr + (j + 1) % nr] for i in range(nb) for j in range(nr)]
        s._t(np.zeros((len(O), 3)), O, F, b, True); return s
    # batang antara dua titik (geser meter) di jangkar yang boleh berbeda
    def batang(s, aA, tA, aB, tB, r, b=2, n=8):
        aA, tA, aB, tB = map(lambda q: np.array(q, float), (aA, tA, aB, tB))
        pA = aA * s.u + tA; pB = aB * s.u + tB; d = pB - pA; d /= max(np.linalg.norm(d), 1e-9)
        u = np.cross(d, (0, 1, 0) if abs(d[1]) < 0.9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
        A = []; O = []
        for a, t in ((aA, tA), (aB, tB)):
            for i in range(n):
                w = 2 * math.pi * i / n; A.append(a); O.append(t + (u * math.cos(w) + v * math.sin(w)) * r)
        s._t(A, O, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], b, n > 5); return s
    # pelat datar dari titik (posisi mutlak meter, tanpa jangkar)
    def pelat(s, titik, tebal, b=0):
        T = np.array(titik, float); n = len(T); nr = np.cross(T[1] - T[0], T[2] - T[0]); nr /= np.linalg.norm(nr)
        V = np.vstack([T, T - nr * tebal]); F = [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)]
        s._t(np.zeros_like(V), V, F, b, False); return s
    def gabung(s, o, R=None, t=(0, 0, 0)):
        k = s.n
        for a, v in zip(o.A, o.O):
            v = v if R is None else v @ np.array(R, float).T
            s.A.append(a); s.O.append(v + np.array(t, float))
        s.F += [[i + k for i in f] for f in o.F]; s.B += o.B; s.H += o.H; s.n += o.n; return s
    def jadi(s):
        A = np.vstack(s.A); O = np.vstack(s.O); P = A * s.u + O
        me = bpy.data.meshes.new(s.nama); me.from_pydata([tuple(p) for p in P[:, [0, 2, 1]] * (1, -1, 1)], [], s.F)   # y ke atas -> z ke atas Blender
        u1 = me.uv_layers.new(name='UVMap'); u2 = me.uv_layers.new(name='UV2')
        L = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', L)
        B = np.concatenate([[b] * len(f) for b, f in zip(s.B, s.F)]); 
        u1.data.foreach_set('uv', np.stack([O[L, 0], 1 - O[L, 1]], 1).ravel().astype('f4'))          # glTF membalik v
        u2.data.foreach_set('uv', np.stack([O[L, 2], 1 - B], 1).ravel().astype('f4'))
        me.polygons.foreach_set('use_smooth', np.array(s.H, bool)); me.validate(); me.update()
        ob = bpy.data.objects.new(s.nama, me); bpy.context.collection.objects.link(ob); return ob
    def segitiga(s): return sum(len(f) - 2 for f in s.F)

def rotY(w): c, q = math.cos(w), math.sin(w); return [[c, 0, q], [0, 1, 0], [-q, 0, c]]
def rotZ(w): c, q = math.cos(w), math.sin(w); return [[c, -q, 0], [q, c, 0], [0, 0, 1]]
def rotX(w): c, q = math.cos(w), math.sin(w); return [[1, 0, 0], [0, c, -q], [0, q, c]]

def ekspor(daftar, glb, blend):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    x = 0
    for m in daftar:
        o = m.jadi(); print('%-18s %6d segitiga' % (m.nama, m.segitiga()))
    bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', export_apply=True, export_yup=True, export_materials='NONE', export_animations=False)
    for o in bpy.data.objects: o.location.x = x; x += o.dimensions.x + 4
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
