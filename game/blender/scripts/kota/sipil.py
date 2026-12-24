"""Rincian sekolah (9) dan rumah sakit (2) di atas gedung peta web: serambi masuk, kanopi gawat darurat, landasan helikopter di atap, totem,
gawang, tribun. x = mendatar sepanjang muka gedung, z = menjauhi gedung, y = atas. Pakai: python -I sipil.py <folder hasil>"""
import sys, os, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'ladang')); _a = sys.argv
import mesin as Q
from mesin import *
Q.PAL.update({20: (0, (.80, .81, .80)), 21: (1, (.50, .51, .52)), 22: (4, (.60, .59, .56)), 23: (3, (.42, .26, .13)), 24: (0, (.62, .03, .025)), 25: (7, (1.0, .10, .06)), 26: (7, (1.0, .95, .86)), 27: (6, (.03, .05, .06)),
    28: (0, (.02, .10, .42)), 29: (0, (.045, .05, .055)), 30: (4, (.42, .41, .39)), 31: (0, (.85, .62, .06)), 32: (0, (.05, .23, .13)), 33: (8, (.72, .73, .72)), 34: (0, (.78, .30, .03)), 35: (7, (.25, 1.0, .45)), 36: (8, (.60, .05, .04)), 37: (4, (.20, .20, .205)), 38: (7, (.35, .60, 1.0))})
S = []; Y = (0, 1, 0)
def baru(n): m = M(n); S.append(m); return m
def tiang(A, x, z, h, r=.11, b=21): B(A, (x, 0, z), (x, h, z), r, b, 14); P(A, [(r * 2.0, 0), (r * 2.0, .04), (r * 1.2, .07)], 16, b, 'y', (x, 0, z), tutup=(False, False)); P(A, [(r * 1.1, h - .06), (r * 1.7, h - .02), (r * 1.7, h)], 16, b, 'y', (x, 0, z), tutup=(False, False))
def atap(A, w, d, y, bibir, tepi=20, z0=0):                                    # pelat atap baja: rangka, panel bawah beralur, lampu benam, talang
    K(A, (0, y + .16, z0 + d / 2), (w, .06, d), 29, .01); K(A, (0, y + .02, z0 + d / 2), (w - .1, .02, d - .1), 20, .004); K(A, (0, y + .10, z0 + d - .03), (w + .06, bibir, .08), tepi, .015)
    for s in (-1, 1): K(A, (s * (w / 2 - .03), y + .10, z0 + d / 2), (.08, bibir, d), tepi, .015)
    n = int(w / 1.2)
    for i in range(1, n): K(A, (-w / 2 + i * w / n, y + .008, z0 + d / 2), (.02, .012, d - .2), 29, 0)
    for i in range(max(2, int(w / 2.4))):
        for j in range(max(1, int(d / 2.2))): x, z = -w / 2 + (i + .5) * w / max(2, int(w / 2.4)), z0 + (j + .5) * d / max(1, int(d / 2.2)); P(A, [(.13, .012), (.13, -.012), (.10, -.012)], 20, 21, 'y', (x, y, z), tutup=(False, False)); P(A, [(.10, -.004), (0, -.004)], 20, 26, 'y', (x, y, z), tutup=(False, False))
def pintu(A, w, h, z=.05):                                                     # portal pintu geser kaca dengan rangka aluminium
    K(A, (0, h + .11, z), (w + .3, .22, .30), 21, .015); K(A, (0, h + .11, z + .155), (.5, .05, .01), 35, .002)
    for s in (-1, 1): K(A, (s * (w / 2 + .07), h / 2, z), (.14, h, .24), 21, .015)
    n = 4
    for i in range(n):
        x = -w / 2 + (i + .5) * w / n; K(A, (x, h / 2, z + (.02 if i in (1, 2) else -.03)), (w / n - .06, h - .1, .02), 27, 0)
        for s in (-1, 1): K(A, (x + s * (w / n / 2 - .03), h / 2, z + (.02 if i in (1, 2) else -.03)), (.05, h - .04, .05), 21, .006)
        for y in (.06, 1.05, h - .06): K(A, (x, y, z + (.02 if i in (1, 2) else -.03)), (w / n - .05, .06 if y != 1.05 else .04, .045), 21, .006)
    K(A, (0, .012, z + .9), (w - .2, .024, 1.5), 29, .004)
# serambi sekolah 9 x 2,1 m (halaman depannya hanya 2 m): empat kolom, tiga anak tangga, landaian, pintu, rak sepeda di sisi
A = baru('SM_serambi'); atap(A, 9.0, 2.1, 3.7, .46, 32); [tiang(A, x, 1.85, 3.7, .09) for x in (-4.2, -1.5, 1.5, 4.2)]
for i in range(3): K(A, (0, .06 + i * .12 - .02, 1.15 - i * .17), (9.6 - i * .5, .16, 2.4 - i * .34), 30, .02)
pintu(A, 3.6, 2.6); [K(A, (s * 3.0, 1.7, .06), (1.5, 1.5, .06), 23, .01) or K(A, (s * 3.0, 1.7, .10), (1.36, 1.36, .02), 28 if s < 0 else 32, .004) for s in (-1, 1)]
for s in (-1, 1):                                                               # pegangan tangga dan bangku kayu
    B(A, (s * 1.9, .10, 2.25), (s * 1.9, .96, 2.25), .022, 21, 8); B(A, (s * 1.9, .34, 1.4), (s * 1.9, 1.24, 1.4), .022, 21, 8); B(A, (s * 1.9, .96, 2.25), (s * 1.9, 1.24, 1.4), .022, 21, 8)
    for k in range(4): K(A, (s * 3.1, .76, .55 + k * .11), (1.9, .035, .09), 23, .006)
    for e in (-.75, .75): K(A, (s * 3.1 + e, .54, .72), (.05, .42, .40), 21, .008)
# kanopi rumah sakit 14 x 6 m dengan jalur kendaraan, pilar berlapis, pembatas, dan pintu ganda
A = baru('SM_kanopi_rs'); atap(A, 14.0, 6.2, 4.1, .70, 20); K(A, (0, 4.20, 6.245), (14.1, .20, .012), 25, .002)
for x in (-6.2, 6.2): tiang(A, x, 5.5, 4.1, .17, 20); P(A, [(.26, .07), (.26, 1.15), (.20, 1.2)], 20, 31, 'y', (x, 0, 5.5), tutup=(False, False)); [P(A, [(.263, .25 + k * .3), (.263, .38 + k * .3)], 20, 29, 'y', (x, 0, 5.5), tutup=(False, False)) for k in range(3)]
pintu(A, 5.2, 2.7); K(A, (0, .035, 1.3), (13.6, .07, 2.5), 22, .02)
for x in (-6, -4.5, 4.5, 6): P(A, [(.07, 0), (.07, .95), (.05, 1.0), (0, 1.0)], 14, 21, 'y', (x, .07, 2.3)); P(A, [(.073, .78), (.073, .90)], 14, 25, 'y', (x, .07, 2.3), tutup=(False, False))
for s in (-1, 1): K(A, (s * 3.9, .47, .5), (1.6, .05, .5), 21, .01); [K(A, (s * 3.9 + e, .26, .5), (.05, .40, .46), 21, .008) for e in (-.7, .7)]
# landasan helikopter 18 x 18 m di atas rangka 1,5 m, jaring pengaman, lampu tepi hijau, tangga; gambar H di luar (tekstur garis)
A = baru('SM_helipad'); o8 = [(9.2 * math.cos(T / 16 + k * T / 8), 9.2 * math.sin(T / 16 + k * T / 8)) for k in range(8)]
A._t(np.zeros((16, 3)), [(x, 1.62, z) for x, z in o8] + [(x, 1.36, z) for x, z in o8], [[7, 6, 5, 4, 3, 2, 1, 0], [8, 9, 10, 11, 12, 13, 14, 15]], 37, False); A._t(np.zeros((16, 3)), [(x, 1.62, z) for x, z in o8] + [(x, 1.36, z) for x, z in o8], [[k, (k + 1) % 8, (k + 1) % 8 + 8, k + 8] for k in range(8)], 21, False)
for r0, r1, b in ((6.0, 6.45, 20),): P(A, [(r1, 1.627), (r0, 1.627)], 72, b, 'y', tutup=(False, False))
for s in (-1, 1): K(A, (s * 1.35, 1.627, 0), (.62, .012, 5.0), 20, 0)
K(A, (0, 1.627, 0), (2.1, .012, .62), 20, 0)
for k in range(8):
    a, b_ = o8[k], o8[(k + 1) % 8]; n_ = ((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2); l = math.hypot(*n_); u = (n_[0] / l, n_[1] / l)
    lu = lambda q, r: (q[0] * (l + r) / l, 1.45 + .17 * r / 1.3, q[1] * (l + r) / l)          # jaring: cincin yang bertemu di sudut, bukan ujung lepas
    for t in (0, .25, .5, .75): q = (a[0] + (b_[0] - a[0]) * t, a[1] + (b_[1] - a[1]) * t); B(A, lu(q, 0), lu(q, 1.3), .025, 21, 6)
    for m in range(1, 28): q = (a[0] + (b_[0] - a[0]) * m / 28, a[1] + (b_[1] - a[1]) * m / 28); B(A, lu(q, .03), lu(q, 1.3), .006, 21, 3)
    for j in range(8): B(A, lu(a, .1 + j * .155), lu(b_, .1 + j * .155), .006, 21, 3)
    B(A, lu(a, 1.3), lu(b_, 1.3), .022, 21, 6)
    P(A, [(.09, 1.62), (.09, 1.70), (0, 1.74)], 12, 35 if k % 2 else 26, 'y', (a[0] * .97, 0, a[1] * .97)); P(A, [(.09, 1.62), (.09, 1.70), (0, 1.74)], 12, 35, 'y', (n_[0] * .97, 0, n_[1] * .97))
for x in (-6, 0, 6):
    for z in (-6, 0, 6): B(A, (x, 0, z), (x, 1.38, z), .11, 21, 10)
    B(A, (x, 1.28, -8), (x, 1.28, 8), .10, 21, 8); [B(A, (x, .1, z), (x, 1.3, z + 6), .035, 21, 6) or B(A, (x, 1.3, z), (x, .1, z + 6), .035, 21, 6) for z in (-6, 0)]
for i in range(6): K(A, (9.5 + (5 - i) * .28, .13 + i * .26, 2.0), (.30, .04, 1.0), 21, .005)
for z in (1.5, 2.5): B(A, (9.4, 2.55, z), (10.9, 1.1, z), .022, 21, 8); B(A, (9.4, 1.55, z), (9.4, 2.55, z), .022, 21, 8); B(A, (10.9, 0, z), (10.9, 1.1, z), .022, 21, 8)
B(A, (-8.6, 1.5, -6.4), (-8.6, 4.4, -6.4), .04, 21, 8); P(A, [(.02, 0), (.30, 1.2), (.285, 1.2), (0, 0)], 16, 34, 'x', (-8.6, 4.35, -6.4), tutup=(False, False))      # kantong angin
# totem papan nama 1,8 x 4,4 m
A = baru('SM_totem'); K(A, (0, .10, 0), (2.3, .20, .9), 30, .03); K(A, (0, 2.35, 0), (1.8, 4.3, .34), 20, .03); K(A, (0, 3.75, 0), (1.82, 1.45, .36), 28, .02); K(A, (.94, 2.35, 0), (.06, 4.3, .30), 38, .004); K(A, (0, 1.25, .175), (1.5, .015, .01), 21, 0); K(A, (0, .75, .175), (1.5, .015, .01), 21, 0)
# gawang 5 x 2 m dengan jaring, tribun lima tingkat 8 m
A = baru('SM_gawang'); r = .05
for s in (-1, 1): B(A, (s * 2.5, 0, 0), (s * 2.5, 2.0, 0), r, 20, 12); B(A, (s * 2.5, 2.0, 0), (s * 2.5, 1.9, -.7), .025, 20, 8); B(A, (s * 2.5, 1.9, -.7), (s * 2.5, 0, -1.4), .025, 20, 8); B(A, (s * 2.5, .03, 0), (s * 2.5, .03, -1.4), .025, 20, 8)
B(A, (-2.5, 2.0, 0), (2.5, 2.0, 0), r, 20, 12); B(A, (-2.5, .03, -1.4), (2.5, .03, -1.4), .025, 20, 8)
for i in range(26): x = -2.5 + i * .2; B(A, (x, 1.9, -.7), (x, .03, -1.4), .004, 33, 3); B(A, (x, 2.0, 0), (x, 1.9, -.7), .004, 33, 3)
for j in range(10): v = j / 10; B(A, (-2.5, 1.9 - 1.87 * v, -.7 - .7 * v), (2.5, 1.9 - 1.87 * v, -.7 - .7 * v), .004, 33, 3)
for s in (-1, 1):
    for j in range(1, 10): v = j / 10; B(A, (s * 2.5, 2.0 * v, 0), (s * 2.5, 2.0 * v, -1.4 + .7 * v), .004, 33, 3)
A = baru('SM_tribun')
for i in range(5):
    y, z = .42 + i * .36, i * .72; K(A, (0, y, -z), (8.0, .05, .30), 20 if i % 2 else 36, .008); K(A, (0, y - .30, -z - .36), (8.0, .035, .34), 21, .005)
for x in (-3.8, -1.3, 1.3, 3.8):
    B(A, (x, .10, .2), (x, 1.75, -3.1), .035, 21, 6); B(A, (x, 1.75, -3.1), (x, 0, -3.1), .035, 21, 6); B(A, (x, .04, .25), (x, .04, -3.2), .03, 21, 6); [B(A, (x, .1 + i * .36, -i * .72), (x, .42 + i * .36, -i * .72), .025, 21, 6) for i in range(5)]
for x in (-4, -2, 0, 2, 4): B(A, (x, 1.75, -3.2), (x, 2.9, -3.2), .022, 21, 6)
for y in (2.9, 2.5): B(A, (-4, y, -3.2), (4, y, -3.2), .022, 21, 6)
# rak sepeda enam tempat, dan garis lapangan 1 x 1 m
A = baru('SM_rak'); [B(A, (x, 0, -.35), (x, .80, -.35), .024, 21, 8) or B(A, (x, .80, -.35), (x, .80, .35), .024, 21, 8) or B(A, (x, .80, .35), (x, 0, .35), .024, 21, 8) for x in (-2, -1.2, -.4, .4, 1.2, 2)]
A = baru('SM_garis'); K(A, (0, 0, 0), (1, .012, 1), 20, 0)
if __name__ == '__main__':
    K_ = _a[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); x = 0
    for m in S: o = jadi2(m); print('%-20s %6d segitiga' % (m.nama, m.segitiga()))
    bpy.ops.export_scene.gltf(filepath=os.path.join(K_, 'Sipil.glb'), export_format='GLB', export_apply=True, export_yup=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
    for o in bpy.data.objects: o.location.x = x; x += o.dimensions.x + 2
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(K_, 'Sipil.blend'), compress=True)
