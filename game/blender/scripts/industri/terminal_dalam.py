"""Bagian dalam terminal spaceport (120 x 64 x 11 m, copper6.md 2.7), berupa modul yang dipasang satu per satu mengikuti lengkung lantai:
plafon bilah kayu berlampu, kolom bercabang, kursi tunggu, konter lapor, dinding merek, gerbang B1, kerangka pintu, tiang kaca,
kios lapor mandiri, bak tanaman, dan rumah papan keberangkatan. y = 0 di atas tanah, lantai jadi di y 0,10. Pakai: python terminal_dalam.py <folder hasil>"""
import sys, os, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'ladang')); _a = sys.argv
import mesin as Q
from mesin import *
Q.PAL.update({20: (11, (.60, .57, .52)), 21: (11, (.20, .20, .205)), 22: (9, (.72, .55, .30)), 23: (3, (.42, .26, .13)), 24: (3, (.30, .17, .08)), 25: (4, (.72, .71, .68)), 26: (7, (1.0, .93, .82)), 27: (8, (.05, .13, .15)), 28: (0, (.03, .28, .13)), 29: (0, (.68, .24, .03)),
    30: (0, (.78, .78, .76)), 31: (1, (.55, .56, .57)), 32: (6, (.03, .05, .06)), 33: (0, (.02, .10, .115)), 34: (13, (.13, .30, .075)), 39: (0, (.012, .045, .055)), 35: (7, (.10, .85, .70)), 36: (0, (.035, .038, .042)), 37: (7, (1.0, .50, .12)), 38: (4, (.40, .28, .19))})
S = []
def baru(n): m = M(n); S.append(m); return m
# plafon 4 x 4 m di y 10,2..11: rangka gelap, bilah kayu, dan talang lampu
A = baru('SM_plafon'); K(A, (0, 10.98, 0), (4.02, .06, 4.02), 36, .002)
for i in range(10):
    x = -1.8 + i * .4
    if i in (4, 5): continue
    K(A, (x, 10.42, 0), (.055, .34, 4.0), 23, 0)
for z in (-1.3, 1.3): K(A, (0, 10.90, z), (4.0, .08, .05), 36, 0)
K(A, (0, 10.60, 0), (.62, .10, 4.0), 36, .01); K(A, (0, 10.545, 0), (.40, .02, 3.9), 26, .002); [K(A, (x, 10.50, 0), (.02, .14, 4.0), 31, .002) for x in (-.30, .30)]
A = baru('SM_plafon_polos'); K(A, (0, 10.98, 0), (4.02, .06, 4.02), 36, .002); [K(A, (-1.8 + i * .4, 10.42, 0), (.055, .34, 4.0), 23, 0) for i in range(10)]; [K(A, (0, 10.90, z), (4.0, .08, .05), 36, 0) for z in (-1.3, 1.3)]
# kolom: alas baja, badan beton beralur, empat cabang baja ke plafon
A = baru('SM_kolom'); P(A, [(.52, .10), (.52, .16), (.46, .18), (.46, .55), (.43, .58)], 32, 31, 'y', tutup=(False, False)); n = 20; r0, r1 = .40, .34
for i in range(n):
    w0, w1, w2 = (i / n * T, (i + .5) / n * T, (i + 1) / n * T); q = []
    for y, r in ((.56, r0), (7.4, r1)):
        for w, rr in ((w0, r), (w1 - .06, r * .955), (w1 + .06, r * .955), (w2, r)): q.append((rr * math.cos(w), y, rr * math.sin(w)))
    A._t(np.zeros((8, 3)), q, [[0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3]], 25, False)
P(A, [(.36, 7.38), (.40, 7.42), (.40, 7.62), (.30, 7.72), (.12, 7.8)], 28, 31, 'y', tutup=(False, False))
for k in range(4):
    w = k * T / 4 + T / 8; a = (.20 * math.cos(w), 7.55, .20 * math.sin(w)); b = (2.1 * math.cos(w), 10.35, 2.1 * math.sin(w)); B(A, a, b, .085, 31, 12); P(A, [(.16, 0), (.16, .05), (0, .05)], 16, 31, 'y', (b[0], 10.33, b[2])); B(A, (.1 * math.cos(w), 7.6, .1 * math.sin(w)), (.95 * math.cos(w + .5), 9.0, .95 * math.sin(w + .5)), .02, 31, 6)
P(A, [(.418, 1.45), (.425, 1.45), (.425, 1.60), (.418, 1.60)], 32, 35, 'y', tutup=(False, False))
# kursi tunggu: balok baja, tiga dudukan berlapis kain, sandaran tangan, meja kecil
A = baru('SM_kursi'); K(A, (0, .42, 0), (2.02, .07, .07), 31, .01)
for x in (-.72, .72): K(A, (x, .26, 0), (.06, .32, .06), 31, .01); K(A, (x, .115, 0), (.08, .03, .56), 31, .01)
for x in (-.66, 0, .66):
    n4 = 7; pr = [(.24, .47), (.10, .455), (-.08, .445), (-.19, .47), (-.245, .56), (-.275, .72), (-.30, .90)]
    for (z0, y0), (z1, y1) in zip(pr[:-1], pr[1:]):
        t = .045; dz, dy = z1 - z0, y1 - y0; L = math.hypot(dz, dy); nz_, ny_ = dy / L * -t, -dz / L * -t
        A.pelat([(x - .285, y0, -z0), (x + .285, y0, -z0), (x + .285, y1, -z1), (x - .285, y1, -z1)], t, 27)
    K(A, (x, .43, -.02), (.40, .03, .34), 36, .008)
for x in (-.99, -.33, .33, .99): K(A, (x, .655, -.02), (.045, .025, .36), 24, .008); B(A, (x, .45, 0), (x, .65, 0), .014, 31, 6); 
# konter lapor 6 m: badan, daun meja batu, tiga layar, timbangan dan ban bagasi, alur lampu
A = baru('SM_konter'); K(A, (0, .55, .1), (6.0, .90, .8), 33, .02); K(A, (0, .13, .1), (5.9, .06, .74), 36, .005); K(A, (0, 1.02, .02), (6.1, .05, 1.0), 21, .012); K(A, (0, .985, -.315), (6.0, .02, .012), 26, .002)
for i in range(24): K(A, (-2.9 + i * .252, .56, -.315), (.10, .78, .03), 23, .006)
for x in (-2, 0, 2):
    K(A, (x + .25, 1.28, .12), (.56, .34, .03), 36, .008, rotX(-.12)); K(A, (x + .25, 1.28, .138), (.52, .30, .01), 35, .002, rotX(-.12)); B(A, (x + .25, 1.05, .14), (x + .25, 1.16, .14), .02, 31); K(A, (x + .25, 1.065, .30), (.42, .02, .15), 36, .004); K(A, (x - .5, 1.10, -.1), (.16, .12, .12), 36, .01)
    K(A, (x - .72, 1.95, .5), (.05, 1.9, .05), 36, .005); K(A, (x, 2.86, .45), (1.4, .34, .06), 36, .01); K(A, (x, 2.86, .415), (1.34, .28, .01), 39, .002); K(A, (x, 2.675, .42), (1.4, .02, .02), 35, .002); K(A, (x + .72, 1.95, .5), (.05, 1.9, .05), 36, .005)
for x in (-3.55, 3.55): K(A, (x, .25, .3), (.80, .30, 1.8), 31, .02); K(A, (x, .41, .3), (.62, .02, 1.75), 6, .003); [K(A, (x + s * .36, .50, .3), (.04, .20, 1.8), 31, .008) for s in (-1, 1)]
A = baru('SM_dinding'); K(A, (0, 1.45, 0), (6.4, 2.7, .16), 33, .02)
for i in range(31): K(A, (-3.0 + i * .2, 1.55, -.10), (.06, 2.35, .05), 23, .006)
K(A, (0, 2.84, -.02), (6.5, .05, .26), 31, .008); K(A, (0, 2.80, -.10), (6.3, .02, .05), 26, .002); K(A, (0, .16, -.06), (6.4, .10, .10), 36, .005)
# gerbang B1: portal, pintu geser kaca, garis lampu jingga, tiga pintu putar
A = baru('SM_gerbang')
for s_ in (-1, 1):
    A.lofi([(-.42, [(s_ * 2.2, .1), (s_ * 2.95, .1), (s_ * 2.95, 4.15), (s_ * 2.2, 3.55)][::s_]), (.30, [(s_ * 2.2, .1), (s_ * 2.75, .1), (s_ * 2.75, 3.95), (s_ * 2.2, 3.55)][::s_])], 30); K(A, (s_ * 2.215, 1.85, .10), (.02, 3.4, .07), 37, .002); K(A, (s_ * 2.45, 1.25, .33), (.24, .36, .06), 36, .02); K(A, (s_ * 2.45, 1.29, .365), (.19, .22, .01), 35, .002)
A.lofi([(-.42, [(-2.95, 3.55), (2.95, 3.55), (2.95, 4.15), (-2.95, 4.15)]), (.30, [(-2.75, 3.55), (2.75, 3.55), (2.75, 3.95), (-2.75, 3.95)])], 30); K(A, (0, 3.54, .10), (4.4, .02, .07), 37, .002)
for s_ in (-1, 1): K(A, (s_ * 1.09, 1.82, -.05), (2.14, 3.36, .035), 32, .004); K(A, (s_ * .06, 1.82, -.05), (.06, 3.40, .06), 31, .006); K(A, (s_ * 1.09, .16, -.05), (2.14, .10, .06), 31, .006); K(A, (s_ * .20, 1.15, .0), (.03, .9, .03), 31, .008); K(A, (s_ * 1.09, 1.30, -.02), (2.05, .05, .01), 37, .002)
K(A, (0, .112, 1.6), (4.4, .02, 2.6), 21, .004); K(A, (0, .118, 2.92), (4.4, .02, .06), 37, .002)
for x in (-1.5, -.5, .5, 1.5):
    K(A, (x, .60, 2.0), (.22, .98, 1.3), 31, .05); K(A, (x, 1.10, 2.0), (.24, .03, 1.34), 36, .01); K(A, (x, 1.12, 2.45), (.12, .02, .18), 35, .004)
    if x < 1: K(A, (x + .26, .68, 2.0), (.28, .75, .02), 32, .004); K(A, (x + .74, .68, 2.0), (.28, .75, .02), 32, .004)
# kerangka pintu: bukaan 2 m kiri kanan dipasang lewat setengah lebar; badan 1 m yang diulang
A = baru('SM_kusen'); K(A, (0, 1.85, 0), (.50, 3.6, .50), 28, .03); K(A, (0, .20, 0), (.56, .22, .56), 31, .02); K(A, (0, 2.0, .255), (.06, 3.0, .01), 26, .002); K(A, (0, 2.0, -.255), (.06, 3.0, .01), 26, .002)
A = baru('SM_ambang'); K(A, (0, 3.85, 0), (1.002, .50, .50), 28, .02); K(A, (0, 3.59, 0), (1.0, .02, .10), 26, .002)
# tiang kaca tiap 5 m: sirip kaca-baja, dudukan laba-laba, balok bawah dan tengah
A = baru('SM_tiang_kaca'); K(A, (0, 5.4, .16), (.07, 10.6, .30), 31, .012); K(A, (0, 5.4, 0), (.11, 10.6, .10), 36, .012); K(A, (0, .22, .12), (.22, .26, .44), 31, .02)
for y in (1.9, 3.8, 5.7, 7.6, 9.5): [B(A, (0, y, .06), (s_ * .20, y + q * .16, -.02), .012, 31, 6) for s_ in (-1, 1) for q in (-1, 1)]; [P(A, [(.03, 0), (.03, .02), (0, .024)], 10, 31, 'z', (s_ * .20, y + q * .16, -.02)) for s_ in (-1, 1) for q in (-1, 1)]
A = baru('SM_balok_kaca'); K(A, (0, .17, 0), (5.0, .16, .22), 36, .01); K(A, (0, 3.80, 0), (5.0, .10, .12), 36, .01); K(A, (0, 7.4, 0), (5.0, .07, .10), 36, .01); K(A, (0, 10.86, 0), (5.0, .24, .34), 31, .02); K(A, (0, .27, .18), (4.6, .05, .10), 26, .004)
# kios lapor mandiri, bak tanaman, tempat sampah pilah
A = baru('SM_kios'); K(A, (0, .13, 0), (.62, .06, .50), 31, .02); K(A, (0, .62, -.04), (.42, .96, .26), 30, .04); K(A, (0, 1.36, .02), (.56, .72, .09), 36, .03, rotX(-.28)); K(A, (0, 1.375, .068), (.49, .62, .01), 35, .003, rotX(-.28)); K(A, (0, .88, .12), (.30, .10, .05), 36, .01); K(A, (0, 1.80, -.10), (.56, .12, .12), 33, .02)
A = baru('SM_bak_tanaman'); K(A, (0, .38, 0), (2.4, .56, .90), 25, .03); K(A, (0, .68, 0), (2.46, .05, .96), 23, .01); K(A, (0, .70, 0), (2.2, .03, .70), 38, .005); rn = np.random.default_rng(5)
for i in range(90):                                                         # helai daun lebar melengkung
    a, h, x, z = rn.random() * T, rn.uniform(.5, 1.25), rn.uniform(-1.0, 1.0), rn.uniform(-.28, .28); V = []; n5 = 6; w5 = rn.uniform(.022, .055); jt = rn.uniform(.18, .55)
    for k in range(n5 + 1):
        u = k / n5; r = jt * u ** 1.5; y = .70 + h * math.sin(u * 1.9) / math.sin(1.57); lb = w5 * math.sin(math.pi * min(1, .12 + u * .88)) ** .8; c, s_ = math.cos(a), math.sin(a); V += [(x + r * c - lb * s_, y, z + r * s_ + lb * c), (x + r * c, y - .25 * lb, z + r * s_), (x + r * c + lb * s_, y, z + r * s_ - lb * c)]
    F = [[k * 3 + j, k * 3 + j + 1, k * 3 + j + 4, k * 3 + j + 3] for k in range(n5) for j in range(2)]; A._t(np.zeros((len(V), 3)), V, F + [f[::-1] for f in F], 34, True)
A = baru('SM_sampah'); [(K(A, (x, .52, 0), (.42, .84, .42), 30, .03), K(A, (x, .97, 0), (.44, .06, .44), 36, .01), K(A, (x, .78, .213), (.26, .10, .01), 36, .003), K(A, (x, .60, .213), (.26, .16, .008), b, .002)) for x, b in ((-.45, 28), (0, 29), (.45, 33))]
# rumah papan keberangkatan 11 x 3,8 dengan rangka gantung
A = baru('SM_papan'); K(A, (0, 6.6, 0), (11.0, 3.8, .34), 36, .04); [K(A, (0, 6.6 + s_ * 1.86, .10), (10.9, .05, .20), 31, .008) for s_ in (-1, 1)]; [K(A, (s_ * 5.46, 6.6, .10), (.05, 3.7, .20), 31, .008) for s_ in (-1, 1)]
for x in (-4, 4): [B(A, (x + q, 8.4, 0), (x + q, 10.6, 0), .035, 31, 8) for q in (-.18, .18)]; [B(A, (x - .18, 8.6 + i * .36, 0), (x + .18, 8.78 + i * .36, 0), .014, 31, 5) for i in range(5)]
if __name__ == '__main__':
    K_ = _a[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); x = 0
    for m in S: o = jadi2(m); print('%-20s %6d segitiga' % (m.nama, m.segitiga()))
    bpy.ops.export_scene.gltf(filepath=os.path.join(K_, 'Terminal_dalam.glb'), export_format='GLB', export_apply=True, export_yup=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
    for o in bpy.data.objects: o.location.x = x; x += o.dimensions.x + 2
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(K_, 'Terminal_dalam.blend'), compress=True)
