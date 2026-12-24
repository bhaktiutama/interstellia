"""Mesin ladang: mesin panen (kombain) dengan kepala 6,4 m, traktor, bajak lima mata, dan penyemprot 8 m. Ukuran luar mengikuti versi web
(copper7.md: badan panen 3,0 x 2,4 x 6,5 m), rinciannya dari mesin sungguhan. Depan +z, atas +y, dasar roda y = 0. Bahan ikut perabot.gdshader:
warna titik = akar warna linear, alfa = nomor bahan x 16 / 255; UV = (AO, keterbukaan). Pakai: python mesin.py <folder hasil>"""
import sys, os, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(D, '..', 'luar'))
from alat import *
import numpy as np, bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
O3 = (0, 0, 0); T = math.pi * 2
#      bahan perabot, warna linear
PAL = {0: (10, (.62, .60, .54)), 1: (0, (.05, .055, .06)), 2: (1, (.42, .43, .44)), 3: (6, (.012, .016, .02)), 4: (0, (.55, .20, .03)), 5: (7, (1.0, .86, .62)), 6: (5, (.018, .018, .019)),
       7: (0, (.11, .115, .12)), 8: (0, (.72, .36, .02)), 9: (7, (.9, .03, .02)), 10: (9, (.6, .6, .6)), 11: (0, (.70, .69, .65)), 12: (0, (.025, .10, .12)), 13: (8, (.03, .03, .032)), 14: (13, (.50, .33, .10))}
def K(m, c, d, b=1, p=.02, R=None): return m.tetap(O3, c, d, b, p, R)
def P(m, prof, n=20, b=0, sumbu='z', t=O3, tutup=(True, True), halus=True, R=None): return m.putar([(0, r, 0, z) for r, z in prof], n, b, sumbu, O3, t, halus, tutup, R=R)
def B(m, a, b, r, bh=2, n=6): return m.batang(O3, a, O3, b, r, bh, n)
def baut(m, titik, r=.018, b=2, arah='x', sg=1):
    for q in titik: P(m, [(r, 0), (r, .012), (r * .6, .018)], 6, b, arah, q, tutup=(False, True), halus=False)
def selang(m, titik, r=.02, b=6, n=6, bagi=5):
    T_ = np.array(titik, float); Q = []
    for i in range(len(T_) - 1):
        p0, p1, p2, p3 = T_[max(i - 1, 0)], T_[i], T_[i + 1], T_[min(i + 2, len(T_) - 1)]
        for k in range(bagi):
            t = k / bagi; Q.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    Q.append(T_[-1])
    for a, b_ in zip(Q[:-1], Q[1:]): B(m, a, b_, r, b, n)
def okt(w, h, cy, ca, cb):
    a, b = w / 2, h / 2
    return [(-a + cb, cy - b), (a - cb, cy - b), (a, cy - b + cb), (a, cy + b - ca), (a - ca, cy + b), (-a + ca, cy + b), (-a, cy + b - ca), (-a, cy - b + cb)]
def kisi(m, x, y, z, w, h, sg, n=8, b=1):                                  # kisi udara di sisi badan
    K(m, (x, y, z), (.03, h, w), 1, .008)
    for i in range(n): K(m, (x + sg * .022, y - h / 2 + (i + .5) * h / n, z), (.04, h / n * .45, w * .92), 7, .004, rotZ(sg * .5))
def roda(m, r, w, lug=22, bv=0, pelek=8):
    """Ban traktor: sirip miring berselang, dinding membulat, pelek cekung berbaut."""
    a = w / 2; rp = r * .56
    P(m, [(rp, -a * .80), (rp * 1.25, -a), (r * .86, -a * 1.02), (r * .945, -a * .86), (r * .95, 0), (r * .945, a * .86), (r * .86, a * 1.02), (rp * 1.25, a), (rp, a * .80)], 40, 6, 'x', tutup=(False, False))
    for k in range(lug):
        for sg in (-1, 1):
            w0 = (k + (.5 if sg > 0 else 0)) / lug * T
            n0 = 4; ring = []
            for i in range(n0 + 1):
                u = i / n0; x = sg * a * (.02 + 1.0 * u); g = w0 + u * .30 * (22 / lug); rr = r * (1.0 if u < .85 else .955)
                ring.append((x, g, rr))
            for (x0, g0, r0), (x1, g1, r1) in zip(ring[:-1], ring[1:]):
                q = []
                for x, g, rr in ((x0, g0, r0), (x1, g1, r1)):
                    for dg, rt in ((-.030, r * .93), (-.021, rr), (.021, rr), (.030, r * .93)): q.append((x, rt * math.cos(g + dg * 22 / lug), rt * math.sin(g + dg * 22 / lug)))
                f = [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6]]
                if sg < 0: f = [i[::-1] for i in f]
                m._t(np.zeros((8, 3)), q, [i[::-1] for i in f], 6, False)
    P(m, [(rp * 1.02, -a * .82), (rp * .96, -a * .5), (rp * .90, a * .45), (rp * .96, a * .72), (rp * 1.03, a * .83)], 36, bv, 'x', tutup=(False, False))
    P(m, [(rp * .92, a * .30), (rp * .60, a * .22), (rp * .52, a * .42), (rp * .30, a * .44), (rp * .26, a * .62), (0, a * .62)], 32, bv, 'x', tutup=(False, False))
    P(m, [(0, -a * .3), (rp * .92, -a * .3)], 28, 1, 'x', tutup=(False, False))
    baut(m, [(a * .43, rp * .42 * math.cos(k * T / pelek), rp * .42 * math.sin(k * T / pelek)) for k in range(pelek)], .020)

# ---------- mesin panen ----------
A = M('SM_panen')
A.lofi([(-3.25, okt(2.05, 1.05, 1.95, .28, .12)), (-3.05, okt(2.25, 1.45, 1.92, .30, .15)), (-1.2, okt(2.45, 1.75, 1.95, .22, .18)), (1.15, okt(2.45, 1.75, 1.95, .22, .18)), (1.35, okt(2.38, 1.65, 1.93, .22, .18))], [7, 0, 0, 0, 0, 0, 0, 0])
for sg in (-1, 1):                                                           # panel samping besar dengan sela, garis warna, engsel, kisi
    for z0, z1, y0, y1 in ((-3.0, -1.72, 1.42, 2.52), (-1.68, -.25, 1.22, 2.62), (-.21, 1.18, 1.22, 2.62)):
        A.lofi([(z0, [(sg * 1.235, y0), (sg * 1.27, y0 + .03), (sg * 1.27, y1 - .03), (sg * 1.235, y1)][::sg]), (z1, [(sg * 1.235, y0), (sg * 1.27, y0 + .03), (sg * 1.27, y1 - .03), (sg * 1.235, y1)][::sg])], 0)
        K(A, (sg * 1.275, y0 + .30, (z0 + z1) / 2), (.012, .16, z1 - z0 - .06), 4, .004); K(A, (sg * 1.275, y0 + .16, (z0 + z1) / 2), (.012, .035, z1 - z0 - .06), 12, .004)
        K(A, (sg * 1.29, y0 + .62, z1 - .13), (.03, .05, .16), 1, .01)
        for z in (z0 + .12, z1 - .12): K(A, (sg * 1.265, y1 + .01, z), (.05, .04, .10), 1, .01)
    kisi(A, sg * 1.268, 2.18, -2.36, .92, .50, sg, 9); kisi(A, sg * 1.268, 2.22, .52, .70, .34, sg, 6)
    K(A, (sg * 1.12, 1.02, -.3), (.10, .30, 3.2), 1, .02)                       # rangka bawah
    B(A, (sg * 1.30, 1.25, -2.9), (sg * 1.30, 1.25, -1.0), .022, 8)
# tangki gandum dengan dinding tambahan dan isi biji
A.lofi([(-1.45, okt(2.30, .50, 2.98, .05, .10)), (.95, okt(2.30, .50, 2.98, .05, .10))], 0, (True, True))
for sg in (-1, 1): A.pelat([(sg * 1.15, 3.20, -1.42), (sg * 1.32, 3.56, -1.55), (sg * 1.32, 3.56, 1.05), (sg * 1.15, 3.20, .92)][::sg], .03, 7)
A.pelat([(1.15, 3.20, -1.42), (1.32, 3.56, -1.55), (-1.32, 3.56, -1.55), (-1.15, 3.20, -1.42)][::-1], .03, 7); A.pelat([(1.15, 3.20, .92), (1.32, 3.56, 1.05), (-1.32, 3.56, 1.05), (-1.15, 3.20, .92)], .03, 7)
n0 = 14; V = []; F = []                                                       # gundukan gandum di tangki
for i in range(n0 + 1):
    for j in range(n0 + 1):
        x, z = -1.18 + 2.36 * i / n0, -1.44 + 2.40 * j / n0; r = math.hypot(x / 1.18, (z + .24) / 1.2); V.append((x, 3.24 + .34 * max(0, 1 - r) + .02 * math.sin(x * 9 + z * 7), z))
for i in range(n0):
    for j in range(n0): a = i * (n0 + 1) + j; F.append([a, a + 1, a + n0 + 2, a + n0 + 1])
A._t(np.zeros((len(V), 3)), V, F, 14, True)
# kabin kaca dan kursi
A.lofi([(1.30, okt(1.72, 1.62, 2.42, .10, .08)), (1.95, okt(1.76, 1.66, 2.40, .10, .08)), (2.42, okt(1.70, 1.40, 2.46, .12, .10))], 3)
A.lofi([(1.22, okt(1.92, .20, 3.30, .08, .03)), (2.62, okt(1.88, .17, 3.29, .08, .03))], 0); K(A, (0, 3.42, 1.75), (.9, .10, .7), 1, .03)
for sg in (-1, 1):
    B(A, (sg * .86, 1.62, 2.40), (sg * .84, 3.22, 2.46), .035, 1); B(A, (sg * .88, 1.60, 1.34), (sg * .88, 3.22, 1.34), .045, 1); B(A, (sg * .89, 1.62, 1.86), (sg * .89, 3.22, 1.86), .022, 1)
    for x in (.30, .52, .74): P(A, [(.055, 0), (.065, .03), (.065, .05), (0, .05)], 14, 5, 'z', (sg * x, 3.29, 2.62)); P(A, [(.075, -.02), (.075, .045)], 14, 1, 'z', (sg * x, 3.29, 2.60), tutup=(True, False))
    B(A, (sg * .90, 2.98, 2.42), (sg * 1.38, 2.92, 2.62), .016, 1); K(A, (sg * 1.42, 2.74, 2.63), (.20, .40, .05), 1, .02, rotY(-sg * .2)); K(A, (sg * 1.42, 2.74, 2.60), (.17, .36, .012), 10, .004, rotY(-sg * .2))
    P(A, [(.05, 0), (.05, .10), (.035, .13), (0, .13)], 12, 8, 'y', (sg * .82, 3.40, 1.40))
K(A, (0, 1.56, 1.95), (1.9, .08, 1.1), 1, .02)
# tangga, pagar, mesin di belakang, knalpot, tabung udara
for sg in (1,):
    for i in range(6): K(A, (sg * 1.36, .62 + i * .22, 1.62 - i * .02), (.30, .035, .40), 2, .008)
    for z in (1.42, 1.82): B(A, (sg * 1.50, .56, z), (sg * 1.44, 1.74, z - .1), .022, 8)
    selang(A, [(sg * 1.50, 1.70, 1.72), (sg * 1.52, 2.4, 1.70), (sg * 1.40, 2.66, 1.60), (sg * 1.30, 2.66, 1.44)], .020, 8)
for x0, z0, x1, z1 in ((-1.1, -3.05, 1.1, -3.05), (1.1, -3.05, 1.1, -1.7), (-1.1, -3.05, -1.1, -1.7)):
    for y in (2.98, 3.24): B(A, (x0, y, z0), (x1, y, z1), .016, 8)
    for t in (0, .5, 1): B(A, (x0 + (x1 - x0) * t, 2.62, z0 + (z1 - z0) * t), (x0 + (x1 - x0) * t, 3.24, z0 + (z1 - z0) * t), .016, 8)
K(A, (0, 2.72, -2.3), (1.6, .26, 1.0), 1, .05); [K(A, (0, 2.86, -2.70 + i * .10), (1.45, .02, .05), 7, .006, rotX(.4)) for i in range(9)]
P(A, [(.07, 0), (.07, .62), (.085, .64), (.085, .70), (.06, .70), (.06, .5)], 16, 2, 'y', (.78, 2.7, -1.75), tutup=(False, True)); P(A, [(.16, 0), (.16, .30), (.10, .36), (.10, .44), (.20, .46), (.20, .52), (0, .54)], 18, 1, 'y', (-.72, 2.7, -1.75))
P(A, [(.62, 0), (.62, .03), (.58, .04), (0, .04)], 36, 7, 'x', (1.27, 1.98, -2.36)) if False else None
# pipa bongkar terlipat ke belakang
B(A, (-1.12, 2.62, .9), (-1.36, 3.05, .82), .17, 0, 18); B(A, (-1.36, 3.02, .95), (-1.40, 3.12, -4.05), .155, 0, 20); B(A, (-1.40, 3.12, -4.0), (-1.38, 2.86, -4.30), .165, 6, 18)
for z in (-.6, -2.2, -3.6): P(A, [(.165, -.03), (.175, -.02), (.175, .02), (.165, .03)], 20, 1, 'z', (-1.38, 3.06 - z * .02, z), tutup=(False, False))
# penyebar jerami dan penutup belakang
A.lofi([(-3.72, okt(1.55, .42, 1.18, .05, .05)), (-3.10, okt(1.85, .95, 1.50, .10, .10))], 7)
for sg in (-1, 1): P(A, [(.34, 0), (.34, .03), (.05, .05), (.05, .12)], 20, 1, 'y', (sg * .42, .92, -3.55)); [B(A, (sg * .42, .95, -3.55), (sg * .42 + .33 * math.cos(k * T / 5), .95, -3.55 + .33 * math.sin(k * T / 5)), .02, 2, 4) for k in range(5)]
for sg in (-1, 1): K(A, (sg * .92, 2.12, -3.27), (.16, .10, .05), 9, .01); K(A, (sg * .70, 2.12, -3.27), (.16, .10, .05), 8, .01)
K(A, (0, 1.72, -3.28), (.62, .30, .03), 8, .01, rotX(-.1))
# poros roda
B(A, (-1.35, .86, 1.10), (1.35, .86, 1.10), .16, 1, 12); B(A, (-1.2, .60, -2.35), (1.2, .60, -2.35), .10, 1, 10); K(A, (0, .95, 1.1), (.8, .5, .55), 1, .06)
for sg in (-1, 1): K(A, (sg * 1.0, .72, -2.35), (.2, .34, .26), 1, .04); selang(A, [(sg * .5, 1.1, .7), (sg * .8, .9, .9), (sg * 1.1, 1.0, 1.1)], .018)
# rumah pengumpan ke kepala panen
A.lofi([(1.35, [(-.66, 1.02), (.66, 1.02), (.66, 1.60), (-.66, 1.60)]), (3.05, [(-.70, .34), (.70, .34), (.70, .98), (-.70, .98)])], 7)
for sg in (-1, 1): B(A, (sg * .74, .72, 1.2), (sg * .74, .50, 2.7), .05, 10, 10); B(A, (sg * .74, .74, 1.05), (sg * .74, .66, 1.75), .075, 1, 12); selang(A, [(sg * .74, 1.2, 1.4), (sg * .80, 1.1, 2.1), (sg * .74, .9, 3.0)], .016)
# kepala panen 6,4 m: palung, ulir, pisau, pemisah ujung
W = 3.2
A.pelat([(W, .30, 3.10), (-W, .30, 3.10), (-W, 1.12, 3.02), (W, 1.12, 3.02)], .05, 0); A.pelat([(W, .24, 3.10), (W, .14, 4.05), (-W, .14, 4.05), (-W, .24, 3.10)], .04, 2)
K(A, (0, 1.14, 3.03), (2 * W, .12, .14), 1, .02); K(A, (0, .72, 2.99), (2 * W, .16, .02), 4, .005); K(A, (0, .56, 2.99), (2 * W, .035, .02), 12, .004)
B(A, (-W, .50, 3.42), (W, .50, 3.42), .15, 2, 16)
for sg in (-1, 1):                                                           # sirip ulir menuju tengah
    n1 = 84; V = []; F = []
    for i in range(n1 + 1):
        u = i / n1; x = sg * (W - .03 - u * (W - .72)); w0 = sg * u * T * 5.2
        for r in (.15, .29): V.append((x, .50 + r * math.cos(w0), 3.42 + r * math.sin(w0)))
        for r in (.29, .15): V.append((x + .012, .50 + r * math.cos(w0), 3.42 + r * math.sin(w0)))
    for i in range(n1): a = i * 4; F += [[a, a + 4, a + 5, a + 1], [a + 1, a + 5, a + 6, a + 2], [a + 2, a + 6, a + 7, a + 3]]; F = F
    A._t(np.zeros((len(V), 3)), V, F + [f[::-1] for f in F], 2, True)
for k in range(8): w = k * T / 8; B(A, (-.5 + k / 7, .5, 3.42), (-.5 + k / 7, .5 + .33 * math.cos(w), 3.42 + .33 * math.sin(w)), .012, 2, 5)
n2 = 84
for i in range(n2):                                                          # jari pelindung dan gigi pisau
    x = -W + (i + .5) * 2 * W / n2; A.pelat([(x - .016, .150, 4.03), (x, .160, 4.17), (x + .016, .150, 4.03)][::-1], .022, 1); A.pelat([(x + .004, .166, 4.02), (x + .038, .166, 4.10), (x + .072, .166, 4.02)][::-1], .006, 2)
for sg in (-1, 1):
    x = sg * W; A.pelat([(x, .12, 3.0), (x, .12, 4.15), (x, .32, 4.85), (x, .52, 4.55), (x, 1.02, 3.75), (x, 1.18, 3.0)][::sg], .09 * 1, 0)
    A.pelat([(x + sg * .012, .60, 3.1), (x + sg * .012, .60, 4.2), (x + sg * .012, .74, 4.0), (x + sg * .012, .74, 3.1)][::sg], .02, 4); K(A, (x + sg * .06, .86, 3.42), (.10, .42, .52), 1, .03); P(A, [(.17, 0), (.17, .05), (.05, .07), (0, .07)], 20, 7, 'x', (x + (.10 if sg > 0 else -.17), .50, 3.42))
    B(A, (x - sg * .08, 1.10, 3.05), (x - sg * .08, 1.18, 4.0), .045, 1, 8); B(A, (x - sg * .08, .72, 3.10), (x - sg * .08, 1.08, 3.62), .03, 10, 8)
# rol gulung (berputar sendiri): poros di (0, 1,14, 3,95), jari-jari 0,55
G = M('SM_panen_gulung'); B(G, (-W + .1, 0, 0), (W - .1, 0, 0), .07, 1, 14)
for x in np.linspace(-W + .14, W - .14, 7):
    for k in range(6): w = k * T / 6; B(G, (x, 0, 0), (x, .52 * math.cos(w), .52 * math.sin(w)), .014, 8, 5); B(G, (x, .52 * math.cos(w), .52 * math.sin(w)), (x, .52 * math.cos(w + T / 6), .52 * math.sin(w + T / 6)), .010, 8, 4)
for k in range(6):
    w = k * T / 6; y, z = .52 * math.cos(w), .52 * math.sin(w); B(G, (-W + .12, y, z), (W - .12, y, z), .022, 2, 7)
    for i in range(44): x = -W + .18 + i * (2 * W - .36) / 43; B(G, (x, y, z), (x, y - .16 * math.cos(.0) * (1 if True else 1) * .9, z - .05), .0055, 13, 3)
RB = M('SM_roda_besar'); roda(RB, .86, .62, 22); RK = M('SM_roda_kecil'); roda(RK, .60, .42, 18, 0, 6)

# ---------- traktor ----------
C = M('SM_traktor')
C.lofi([(2.32, okt(.70, .62, 1.24, .16, .06)), (2.22, okt(.84, .82, 1.25, .20, .08)), (1.2, okt(.92, .92, 1.28, .20, .06)), (.28, okt(.98, 1.00, 1.32, .18, .06))][::-1], [1, 0, 0, 0, 0, 0, 0, 0])
K(C, (0, 1.22, 2.335), (.60, .50, .03), 1, .01); [K(C, (0, 1.02 + i * .05, 2.352), (.56, .018, .02), 7, .004) for i in range(9)]
for sg in (-1, 1):
    C.pelat([(sg * .30, 1.47, 2.29), (sg * .12, 1.47, 2.32), (sg * .12, 1.38, 2.35), (sg * .33, 1.36, 2.31)][::-sg], .03, 5); kisi(C, sg * .468, 1.30, 1.55, .85, .42, sg, 8)
    K(C, (sg * .488, 1.56, .95), (.012, .07, 1.35), 4, .004); K(C, (sg * .488, 1.50, .95), (.012, .02, 1.35), 12, .003)
    K(C, (sg * .40, .78, .9), (.10, .26, 2.6), 1, .02)
    for i in range(4): K(C, (sg * .80, .46 + i * .24, .12), (.34, .03, .30), 2, .008)
    B(C, (sg * .95, .42, .02), (sg * .92, 1.26, -.02), .018, 1); B(C, (sg * .95, .42, .24), (sg * .92, 1.26, .22), .018, 1)
    # sayap roda belakang
    n3 = 12; V = []; F = []
    for i in range(n3 + 1):
        w = -.35 + 2.3 * i / n3
        for x in (.70, 1.22, 1.24, 1.24): V.append((sg * x, .92 + (1.03 if x < 1.23 else (.99 if len(V) % 4 == 2 else .94)) * math.sin(w), -.98 + (1.03 if x < 1.23 else (.99 if len(V) % 4 == 2 else .94)) * math.cos(w)))
    for i in range(n3):
        for j in range(3): a = i * 4 + j; q = [a, a + 1, a + 5, a + 4]; F += [q, q[::-1]]
    C._t(np.zeros((len(V), 3)), V, F, 0, True)
    K(C, (sg * 1.05, 1.98, -1.32), (.20, .10, .05), 9, .01); K(C, (sg * .82, 1.98, -1.32), (.16, .10, .05), 8, .01)
C.lofi([(-1.32, okt(1.36, 1.42, 2.02, .08, .10)), (-.55, okt(1.46, 1.50, 2.00, .08, .10)), (.30, okt(1.38, 1.44, 2.02, .08, .12))], 3)          # kabin
C.lofi([(-1.48, okt(1.54, .16, 2.80, .06, .02)), (.46, okt(1.50, .15, 2.80, .06, .02))], 0); K(C, (0, 2.90, -.5), (.8, .07, .8), 1, .02); K(C, (0, 1.30, -.52), (1.4, .16, 1.8), 1, .03)
for sg in (-1, 1):
    for z0, z1 in ((.28, .30), (-.42, -.42), (-1.30, -1.34)): B(C, (sg * .70, 1.36, z0), (sg * .68, 2.74, z1), .030, 1, 8)
    for x in (.35, .60): P(C, [(.05, 0), (.06, .03), (.06, .05), (0, .05)], 12, 5, 'z', (sg * x, 2.80, .46)); P(C, [(.05, 0), (.06, .03), (0, .05)], 12, 5, 'z', (sg * x, 2.80, -1.48), R=rotY(math.pi))
    B(C, (sg * .74, 2.45, .28), (sg * 1.12, 2.42, .40), .014, 1); K(C, (sg * 1.16, 2.26, .41), (.17, .34, .045), 1, .015); K(C, (sg * 1.16, 2.26, .385), (.145, .31, .012), 10, .004)
P(C, [(.045, 0), (.045, .95), (.055, .97), (.055, 1.02), (.04, 1.02), (.04, .8)], 14, 2, 'y', (.52, 1.5, .42), tutup=(False, True)); P(C, [(.075, .12), (.075, .62)], 14, 1, 'y', (.52, 1.5, .42))
P(C, [(.05, 0), (.05, .10), (.035, .13), (0, .13)], 12, 8, 'y', (-.55, 2.88, -1.0)); K(C, (0, 2.99, -.5), (.26, .10, .26), 11, .04)
B(C, (-1.0, .92, -.98), (1.0, .92, -.98), .15, 1, 12); B(C, (-.95, .62, 1.72), (.95, .62, 1.72), .09, 1, 10); K(C, (0, .86, -.6), (.72, .62, 1.6), 1, .06); K(C, (0, .74, 1.2), (.52, .40, 1.5), 1, .05)
for i in range(7): K(C, (0, .74 + (i % 2) * .30, 2.55), (.62, .28, .10), 7, .03) if i < 2 else None
for sg in (-1, 1):                                                           # tiga titik gandeng
    B(C, (sg * .42, .62, -1.5), (sg * .46, .52, -2.35), .035, 1, 8); B(C, (sg * .44, 1.20, -1.42), (sg * .45, .56, -1.95), .022, 10, 8); selang(C, [(sg * .15, 1.25, -1.45), (sg * .25, 1.05, -1.75), (sg * .20, .95, -2.2)], .014)
B(C, (0, 1.05, -1.45), (0, .98, -2.3), .028, 1, 8)
TB = M('SM_traktor_belakang'); roda(TB, .92, .52, 22, 0); TD = M('SM_traktor_depan'); roda(TD, .62, .40, 18, 0, 6)
# bajak lima mata dan penyemprot, titik gandeng di z = 0
J = M('SM_bajak'); K(J, (0, .60, -.08), (1.0, .10, .10), 4, .02); B(J, (0, .60, -.08), (0, 1.02, -.02), .04, 4, 8); B(J, (0, 1.0, -.03), (0, .66, -.9), .03, 4, 8); B(J, (.95, .62, -.1), (-1.15, .62, -2.6), .07, 4, 4)
for i in range(5):
    x, z = .85 - i * .47, -.25 - i * .56; B(J, (x, .62, z), (x + .02, .20, z + .10), .05, 4, 4)
    n4 = 8; V = []; F = []
    for a in range(n4 + 1):                                                    # papan balik melengkung
        for b in range(5): u, v = a / n4, b / 4; V.append((x + .05 - u * (.10 + .34 * v * v) - .10 * v, .02 + .42 * v, z + .28 - u * .62 - .10 * v))
    for a in range(n4):
        for b in range(4): q = [a * 5 + b, a * 5 + b + 1, (a + 1) * 5 + b + 1, (a + 1) * 5 + b]; F += [q, q[::-1]]
    J._t(np.zeros((len(V), 3)), V, F, 10, True); J.pelat([(x + .09, .03, z + .46), (x - .02, .03, z - .05), (x - .16, .05, z + .06)], .02, 2); P(J, [(.20, -.004), (.21, 0), (.20, .004)], 22, 2, 'x', (x + .12, .20, z + .62)); B(J, (x + .12, .20, z + .62), (x + .06, .62, z + .30), .022, 4, 6)
P(J, [(.20, -.07), (.28, -.05), (.28, .05), (.20, .07)], 24, 6, 'x', (-1.25, .28, -2.75), tutup=(True, True)); B(J, (-1.25, .28, -2.75), (-1.12, .62, -2.55), .03, 4, 6)
E_ = M('SM_semprot'); P(E_, [(.30, -.62), (.44, -.56), (.44, .56), (.30, .62)], 26, 11, 'x', (0, 1.02, -.55)); K(E_, (0, .50, -.4), (1.2, .10, .5), 1, .02); [K(E_, (x, .74, -.5), (.06, .5, .7), 1, .01) for x in (-.5, .5)]; P(E_, [(.13, 0), (.13, .06), (0, .07)], 16, 1, 'y', (0, 1.45, -.55)); P(E_, [(.10, 0), (.10, .26), (0, .28)], 14, 4, 'y', (.35, .55, -.15))
for y in (.62, .92): B(E_, (-4.0, y if y < .7 else .74, -1.05), (0, y, -1.0), .022, 4, 6); B(E_, (4.0, y if y < .7 else .74, -1.05), (0, y, -1.0), .022, 4, 6)
for i in range(-8, 8): x0, x1 = i * .5, (i + 1) * .5; f = lambda x, s: (.62 if s else .92 - .18 * abs(x) / 4); B(E_, (x0, f(x0, i % 2 == 0), -1.02), (x1, f(x1, i % 2 != 0), -1.02), .012, 4, 5)
for i in range(17): x = -4 + i * .5; B(E_, (x, .60, -1.04), (x, .50, -1.04), .014, 1, 6); P(E_, [(.022, 0), (.014, -.05)], 8, 12, 'y', (x, .50, -1.04))
selang(E_, [(.35, .62, -.15), (.2, .5, -.6), (0, .6, -1.0), (-1.5, .64, -1.06), (-4, .64, -1.08)], .012); selang(E_, [(0, .6, -1.0), (1.5, .64, -1.06), (4, .64, -1.08)], .012)

SEMUA = [A, G, RB, RK, C, TB, TD, J, E_]
def jadi2(m):
    P_ = np.vstack(m.O); me = bpy.data.meshes.new(m.nama); me.from_pydata([tuple(p) for p in P_[:, [0, 2, 1]] * (1, -1, 1)], [], m.F)
    me.polygons.foreach_set('use_smooth', np.array(m.H, bool)); me.update()
    bv = BVHTree.FromPolygons([v.co[:] for v in me.vertices], m.F); rng = np.random.default_rng(1)
    ar = rng.normal(size=(20, 3)); ar /= np.linalg.norm(ar, axis=1)[:, None]
    ca = me.color_attributes.new('Warna', 'FLOAT_COLOR', 'CORNER'); uv = me.uv_layers.new(name='UVMap')
    L = len(me.loops); C_ = np.ones((L, 4), 'f4'); U = np.ones((L, 2), 'f4'); lama = {}
    for f, b in zip(me.polygons, m.B):
        k, w = PAL[b]; q = np.array([*np.sqrt(w), k * 16 / 255])
        nf = f.normal
        for li in f.loop_indices:
            vi = me.loops[li].vertex_index; C_[li] = q; kunci = (vi, tuple(round(x, 1) for x in nf))
            if kunci not in lama:
                n_ = nf; o = me.vertices[vi].co * .98 + f.center * .02 + n_ * .015; kena = 0; tot = 0
                for d in ar:
                    d = Vector(d); d = -d if d.dot(n_) < 0 else d; w_ = d.dot(n_); tot += w_; h = bv.ray_cast(o, d, 1.2); kena += w_ * (0 if h[0] is None else max(0, 1 - h[3] / 1.2) ** .5)
                lama[kunci] = 1 - kena / tot
            U[li] = (lama[kunci], 1 - max(0.0, nf.z * .5 + .5))
    ca.data.foreach_set('color', C_.ravel()); uv.data.foreach_set('uv', U.ravel()); me.validate(); me.update(); me.color_attributes.active_color = ca
    ob = bpy.data.objects.new(m.nama, me); bpy.context.collection.objects.link(ob); return ob
if __name__ == '__main__':
    K_ = sys.argv[-1]; bpy.ops.wm.read_factory_settings(use_empty=True); x = 0
    for m in SEMUA: o = jadi2(m); print('%-20s %6d segitiga' % (m.nama, m.segitiga()))
    bpy.ops.export_scene.gltf(filepath=os.path.join(K_, 'Mesin.glb'), export_format='GLB', export_apply=True, export_yup=True, export_materials='NONE', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False)
    for o in bpy.data.objects: o.location.x = x; x += o.dimensions.x + 2
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(K_, 'Mesin.blend'), compress=True)
