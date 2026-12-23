"""Payung jalan: kanopi 8 bidang melengkung, 8 rusuk, tongkat, dan gagang. python payung.py keluar.glb
Titik asal = puncak kanopi, tongkat ke -Y. COLOR.r: 0 kain, 0,5 logam, 1 gagang. UV = (nomor bidang + letak melintang, jarak dari puncak 0..1)."""
import sys, bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
V, F, U, C = [], [], [], []
R, N, M = 0.52, 8, 6
def tambah(v, f, u, c):
    o = len(V); V.extend(v); F.extend([[a + o for a in x] for x in f]); U.extend(u); C.extend([c] * len(v))
for b in range(8):                                      # kain: di antara rusuk turun dan tertarik ke dalam
    v, u, f = [], [], []
    for i in range(M + 1):
        t = i / M
        for j in range(N + 1):
            q = j / N; a = (b + q) * np.pi / 4; k = 4 * q * (1 - q); r = R * t * (1 - 0.085 * k * t); y = -0.235 * t ** 1.9 - 0.016 * k * t; v.append((r * np.sin(a), y, r * np.cos(a))); u.append((b + q, t))
    for i in range(M):
        for j in range(N):
            o = i * (N + 1) + j; f.append([o, o + N + 1, o + N + 2, o + 1])
    tambah(v, f, u, 0.0)
def pipa(P, r, c, n=6):
    P = [np.array(p, float) for p in P]; v, f = [], []
    for i, p in enumerate(P):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); x = np.cross(d, [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0]); x /= np.linalg.norm(x); y = np.cross(d, x)
        for j in range(n):
            a = 2 * np.pi * j / n; v.append(tuple(p + (x * np.cos(a) + y * np.sin(a)) * r))
    for i in range(len(P) - 1):
        for j in range(n):
            k = (j + 1) % n; f.append([i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j])
    tambah(v, f, [(0, 0)] * len(v), c)
for b in range(8):
    a = b * np.pi / 4; pipa([(R * t * np.sin(a), -0.235 * t ** 1.9 - 0.006, R * t * np.cos(a)) for t in np.linspace(0.02, 1.0, 6)], 0.0022, 0.5, 4); pipa([(0, -0.30, 0), (R * 0.52 * np.sin(a), -0.235 * 0.52 ** 1.9 - 0.01, R * 0.52 * np.cos(a))], 0.0018, 0.5, 4)
pipa([(0, 0.045, 0), (0, 0, 0), (0, -0.40, 0), (0, -0.84, 0)], 0.0052, 0.5, 7); pipa([(0, -0.28, 0), (0, -0.33, 0)], 0.011, 1.0, 8)
pipa([(0, -0.80, 0), (0, -0.96, 0)] + [(0, -0.96 - 0.028 * np.sin(t), 0.028 - 0.028 * np.cos(t)) for t in np.linspace(0.2, np.pi, 8)], 0.0095, 1.0, 9)
k = lambda p: (p[0], -p[2], p[1])
m = bpy.data.meshes.new('SM_Payung'); m.from_pydata([k(p) for p in V], [], F); uv = m.uv_layers.new(name='u'); uv.data.foreach_set('uv', np.array([U[l.vertex_index] for l in m.loops], np.float32).ravel()); c = m.color_attributes.new('c', 'BYTE_COLOR', 'CORNER'); c.data.foreach_set('color', np.array([(C[l.vertex_index],) * 3 + (1.0,) for l in m.loops], np.float32).ravel())
for p in m.polygons:
    p.use_smooth = True
o = bpy.data.objects.new('SM_Payung', m); bpy.context.scene.collection.objects.link(o); bpy.ops.export_scene.gltf(filepath=sys.argv[1], export_yup=True, export_vertex_color='ACTIVE', export_materials='NONE'); print('segi', sum(len(f) - 2 for f in F))
