"""Dermaga despun, kapal kargo, kapal tunda, kontainer. Ukuran dari versi web (docs/app/inventaris/copper6.md 2.3, 2.6), rinciannya dibuat ulang.
Titik nol dermaga = pusat cincin sandar (z dunia -4780); pangkal batang di z +40."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from alat import *
G = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')); T = math.pi * 2; O3 = (0, 0, 0)
Z0 = 40.0
def K(m, c, d, b=1, p=.05, R=None): return m.tetap(O3, c, d, b, p, R)
def P(m, prof, n=20, b=0, sumbu='z', t=O3, R=None, tutup=(True, True), halus=True): return m.putar([(0, r, 0, z) for r, z in prof], n, b, sumbu, O3, t, halus, tutup, R=R)
def B(m, a, b, r, bh=2, n=8): return m.batang(O3, a, O3, b, r, bh, n)
def di(m, f, a, z=0.0):                                                 # bangun potongan di sumbu +x lalu putar ke sudut a
    q = M('_', (1, 1, 1)); f(q); m.gabung(q, rotZ(a), (0, 0, z)); return m
def rangka_batang(m, a, b, l, r, n, bh=1, bd=2):                        # rangka batang persegi (truss) dari a ke b, lebar l
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; u = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u); s4 = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    t = lambda k, c: a + d * L * k / n + (u * c[0] + v * c[1]) * l / 2
    for c in s4: B(m, t(0, c), t(n, c), r, bh, 8)
    for k in range(n + 1):
        for e in range(4):
            c0, c1 = s4[e], s4[(e + 1) % 4]; B(m, t(k, c0), t(k, c1), r * .6, bd, 5)
            if k < n: B(m, t(k, c0 if k % 2 else c1), t(k + 1, c1 if k % 2 else c0), r * .55, bd, 5)
def jendela(q, x, y, z, w, h):                                         # jendela menghadap +x
    K(q, (x, y, z), (.24, w + .5, h + .5), 1, .08); K(q, (x + .06, y, z), (.24, w, h), 3, .04)

D = M('SM_dermaga'); d = D
# bantalan putar: rumah, sabuk, dan baut
P(d, [(16, 4.5), (20.4, 4.0), (20.9, 2.5), (20.9, .5), (20.4, -1.2), (18.6, -2.0), (17.4, -3.4), (14.2, -3.6)][::-1], 64, 1, 'z', (0, 0, Z0 - 1.5), tutup=(False, False)); P(d, [(21.1, -.6), (21.4, -.4), (21.4, .4), (21.1, .6)], 64, 8, 'z', (0, 0, Z0 + .5), tutup=(False, False))
for k in range(48): di(d, lambda q: P(q, [(.42, 0), (.42, .3), (.2, .45)], 6, 2, 'x', (20.8, 0, 0)), k * T / 48, Z0 - 1.6)
for k in range(12): di(d, lambda q: (K(q, (19.6, 0, 0), (2.6, 1.5, 3.4), 12, .2), K(q, (21, 0, .6), (.4, .7, .9), 5)), k * T / 12 + .13, Z0 - 4.6)
# modul pusat: 8 segmen, tiap segmen berpanel, jendela, pegangan, kotak peralatan
for k in range(8):
    zc = Z0 - 4.9 - k * 7.75; b = 11 if k % 2 == 0 else 0
    P(d, [(13.7, -3.75), (14, -3.45), (14, 3.45), (13.7, 3.75)], 72, b, 'z', (0, 0, zc), tutup=(False, False))
    P(d, [(13.7, -.42), (14.5, -.3), (14.5, .3), (13.7, .42)], 72, 1, 'z', (0, 0, zc + 3.875), tutup=(False, False))
    for w in range(12):
        a = w * T / 12 + (k % 2) * T / 24
        di(d, lambda q: jendela(q, 14.0, 0, 0, 1.5, 1.0), a, zc)
        if (w + k) % 3 == 0: di(d, lambda q: (K(q, (14.25, 0, 0), (.7, 2.2, 2.6), 12, .12), K(q, (14.6, 0, .5), (.2, 1.4, .3), 6), P(q, [(.3, 0), (.3, .5), (.22, .6)], 10, 2, 'x', (14.6, .5, -.8))), a + T / 24, zc - .4)
        if (w + k) % 4 == 1: di(d, lambda q: (B(q, (14.02, -.8, -2.2), (14.35, -.8, -2.2), .05, 8, 5), B(q, (14.35, -.8, -2.2), (14.35, .8, -2.2), .05, 8, 5), B(q, (14.35, .8, -2.2), (14.02, .8, -2.2), .05, 8, 5)), a, zc)
for w in range(4):                                                     # saluran memanjang di antara jendela
    a = w * T / 4 + .39
    di(d, lambda q: (K(q, (14.3, 0, Z0 - 32), (.7, 1.1, 58), 12, .15), B(q, (14.5, .9, Z0 - 3), (14.5, .9, Z0 - 61), .16, 2, 8), B(q, (14.45, 1.35, Z0 - 3), (14.45, 1.35, Z0 - 61), .12, 4, 8), B(q, (14.45, -.9, Z0 - 3), (14.45, -.9, Z0 - 61), .10, 11, 8)), a)
# muka depan dan port sumbu
P(d, [(0, -.9), (5.4, -.9), (5.6, -.5), (13.2, -.3), (13.9, 0)][::1], 72, 12, 'z', (0, 0, Z0 - 63), tutup=(False, False))
for w in range(16): di(d, lambda q: K(q, (9.4, 0, 0), (6.4, .35, .5), 1, .08), w * T / 16 + .1, Z0 - 63.4)
P(d, [(4.4, -72), (5.2, -72), (5.5, -71.4), (5.5, -70.4), (5.0, -70), (5.0, -63)], 40, 2, 'z', (0, 0, Z0), tutup=(False, False)); P(d, [(5.55, -71.3), (5.7, -71.1), (5.7, -70.7), (5.55, -70.5)], 40, 8, 'z', (0, 0, Z0), tutup=(False, False)); P(d, [(0, -70.6), (4.4, -70.6)], 40, 6, 'z', (0, 0, Z0), tutup=(False, False))
for k in range(8): di(d, lambda q: (K(q, (5.0, 0, Z0 - 73), (.5, 1.5, 2.2), 1, .1, None), P(q, [(.22, 0), (.22, 1.6)], 10, 2, 'z', (5.9, .9, Z0 - 71.2)), K(q, (5.6, -1.1, Z0 - 69), (.5, .5, .5), 13)), k * T / 8)
# radiator: 4 sayap, panel lipat dengan pipa pengumpul
for k in range(4):
    def sayap(q):
        zc = Z0 - 22
        for j in range(5): K(q, (20.2 + j * 6, 0, zc), (5.7, .16, 23), 7, .03); K(q, (17.1 + j * 6, 0, zc), (.34, .5, 24.6), 1, .06)
        K(q, (47.1, 0, zc), (.34, .5, 24.6), 1, .06)
        for s in (-1, 1): K(q, (32, 0, zc + s * 12), (30.4, .55, .5), 1, .08); B(q, (14, .5, zc + s * 11.4), (47, .5, zc + s * 11.4), .17, 2, 8); B(q, (14, 0, zc + s * 8), (17.2, 0, zc + s * 8), .55, 2, 12); B(q, (14, 2.2, zc + s * 4), (17.2, .2, zc + s * 8), .16, 1, 6)
    di(d, sayap, k * T / 4)
# panel surya: 4 sayap ganda pada tiang rangka
for k in range(4):
    def surya(q):
        zc = Z0 - 10; P(q, [(1.2, 0), (1.2, 1.4), (.9, 1.8)], 18, 1, 'x', (14, 0, zc)); rangka_batang(q, (15.6, 0, zc), (54.4, 0, zc), 1.0, .09, 26)
        for s in (-1, 1):
            zz = zc + s * 8.2
            for j in range(6): K(q, (22.85 + j * 5.7, 0, zz), (5.45, .1, 13.7), 10, .02); B(q, (20 + j * 5.7, 0, zz - 7), (20 + j * 5.7, 0, zz + 7), .07, 2, 6)
            for e in (-7, 7): K(q, (37.1, 0, zz + e), (34.6, .28, .22), 2, .04)
            K(q, (54.3, 0, zz), (.3, .34, 14.2), 2, .05)
            for j in range(6): B(q, (22.85 + j * 5.7, 0, zc), (22.85 + j * 5.7, 0, zz - s * 7), .06, 1, 5)
    di(d, surya, k * T / 4 + T / 8)
# tangki, rangka penjepit, pipa
for k in range(4):
    def tangki(q):
        zc = Z0 - 56; P(q, [(0, -6.9), (1.2, -6.75), (2.1, -6.1), (2.5, -5.1), (2.5, 5.1), (2.1, 6.1), (1.2, 6.75), (0, 6.9)], 28, 11, 'z', (18.4, 0, zc), tutup=(False, False))
        for s in (-4.5, 0, 4.5): P(q, [(2.5, -.25), (2.62, -.2), (2.62, .2), (2.5, .25)], 28, 4 if s == 0 else 1, 'z', (18.4, 0, zc + s), tutup=(False, False))
        for s in (-4.5, 4.5):
            for e in (-1.5, 1.5): B(q, (13.9, e, zc + s), (16.4, e * .9, zc + s), .2, 1, 8); B(q, (13.9, e, zc + s), (16.4, -e * .9, zc + s * .8), .1, 2, 6)
        B(q, (18.4, 0, zc + 6.8), (18.4, 0, zc + 8), .22, 2, 8); B(q, (18.4, 0, zc + 8), (14, 0, zc + 8), .22, 2, 8); P(q, [(.4, -.15), (.4, .15)], 12, 8, 'z', (18.4, 0, zc + 7.6))
    di(d, tangki, k * T / 4 + T / 8)
# antena
def ant(q):
    z = Z0 - 30; rangka_batang(q, (14, 0, z), (22, 0, z), .6, .05, 10); P(q, [(.35, 0), (.35, .5)], 12, 1, 'x', (22, 0, z)); pr = [(3.4 * x, 1.35 * x * x) for x in (0, .2, .4, .6, .8, 1)]
    P(q, pr, 36, 11, 'x', (22.5, 0, z), tutup=(False, False)); P(q, [(a, b - .06) for a, b in pr[::-1]], 36, 12, 'x', (22.5, 0, z), tutup=(False, False))
    for w in range(3): B(q, (23.6, 3 * math.cos(w * 2.094), z + 3 * math.sin(w * 2.094)), (25.2, 0, z), .05, 2, 5)
    P(q, [(.25, 0), (.25, .5), (.1, .7)][::1], 12, 1, 'x', (24.9, 0, z))
di(d, ant, T / 4)
for a, l, z in ((.31, 6, 45), (.2, 10, 15), (.775, 4, 52)): di(d, lambda q: (K(q, (14.2, 0, 0), (.6, .8, .8), 1), B(q, (14.3, 0, 0), (14 + l, 0, 0), .05, 2, 5), B(q, (14.3, .3, .2), (14 + l * .6, .3, .2), .035, 2, 5)), a * T, Z0 - z)
# cincin sandar: penampang segi enam lunak dengan jendela, pita rusuk, jalur luar
pf = lambda q: (4.5 * math.copysign(abs(math.cos(q)) ** .72, math.cos(q)), 4.5 * math.copysign(abs(math.sin(q)) ** .72, math.sin(q)))
d.torus(70, 0, 144, 24, 11, 0, bent=pf)
for k in range(48):
    a = k * T / 48
    d.torus(70, 0, 1, 24, 1, 0, a - .0032, a + .0032, bent=lambda q: tuple(1.05 * v for v in pf(q)))
    for f in (-1, 1): di(d, lambda q: K(q, (70, 0, f * 4.55), (5.2, .5, .35), 1, .06), a)
    di(d, lambda q: (jendela(q, 74.45, 0, 0, 2.6, 1.1) if k % 6 != 3 else (P(q, [(1.1, 0), (1.1, .35), (.95, .45), (0, .5)], 24, 12, 'x', (74.4, 0, 0)), P(q, [(1.25, 0), (1.25, .2)], 24, 8, 'x', (74.4, 0, 0)))), a + T / 96)
    di(d, lambda q: jendela(q, -65.55, 0, 0, 2.4, 1.0), a + T / 96 + math.pi)
    if k % 3 == 0:
        for f in (-1, 1): di(d, lambda q: (K(q, (70.6, 0, f * 4.7), (2.6, 3.4, .7), 12, .12), K(q, (69, .4, f * 4.95), (.9, 1.6, .5), 6, .05), P(q, [(.5, 0), (.5, .4 * 1)], 14, 2, 'z', (71.2, -.8, f * 4.95 + (0 if f > 0 else -.4)))), a + T / 96)
for f in (-1, 1): d.torus(72.4, .16, 144, 8, 2, f * 4.75); d.torus(68.0, .12, 144, 8, 4, f * 4.7)
for k in range(12): di(d, lambda q: (P(q, [(.6, 0), (.6, .25), (.42, .3)], 14, 1, 'x', (74.7, 0, 1.9)), P(q, [(.4, .3), (.4, .8), (.2, 1.0), (0, 1.05)], 14, 9, 'x', (74.7, 0, 1.9), tutup=(False, False))), k * T / 12)
# 8 lengan penghubung: terowongan, rusuk, nampan kabel, rangka penguat
for k in range(8):
    def lengan(q):
        P(q, [(2.6, 0), (2.6, 1.2), (1.75, 2.2), (1.7, 3), (1.7, 49.5), (1.9, 50.2), (2.7, 51.6)], 28, 0, 'x', (14, 0, 0), tutup=(False, False))
        for j in range(12): P(q, [(1.7, -.2), (1.95, -.14), (1.95, .14), (1.7, .2)], 28, 1, 'x', (18 + j * 4, 0, 0), tutup=(False, False))
        K(q, (40, 0, 2.05), (46, .7, .22), 8, .04); K(q, (40, 0, -2.05), (46, .8, .3), 12, .05)
        for e in (-.5, .5): B(q, (17, e * 3.2, 1.2), (64, e * 3.2, 1.2), .09, 2, 6)
        for j in range(4): di(q, lambda r: None, 0); K(q, (24 + j * 11, 1.75, 0), (1.2, .25, .7), 3, .04)
        for e in (-1, 1): B(q, (15, 0, e * 6), (33, 0, e * 1.8), .22, 2, 8); K(q, (14.3, 0, e * 6), (.7, 1.2, 1.2), 1, .1)
    di(d, lengan, k * T / 8 + T / 16)
# 4 tempat sandar: tabung, kerah, kelopak, lengan penjepit, selang, gantri, lampu kerja
for a in (45, 135, 225, 315):
    def sandar(q):
        P(q, [(2.3, 0), (2.3, .8), (1.45, 1.6), (1.4, 7.2), (1.9, 7.5), (2.35, 7.6), (2.35, 8.3), (2.1, 8.5), (1.55, 8.5)], 32, 2, 'x', (74.3, 0, 0), tutup=(False, False)); P(q, [(1.55, 8.5), (1.5, 7.6), (0, 7.6)], 32, 6, 'x', (74.3, 0, 0), tutup=(False, False))
        for j in range(5): P(q, [(1.4, -.18), (1.62, 0), (1.4, .18)], 32, 6, 'x', (76.6 + j * .85, 0, 0), tutup=(False, False))                                  # selongsong lentur
        P(q, [(2.36, 7.7), (2.5, 7.8), (2.5, 8.1), (2.36, 8.2)], 32, 8, 'x', (74.3, 0, 0), tutup=(False, False))
        for k in range(8): t = k * T / 8; K(q, (82.75, 2.42 * math.cos(t), 2.42 * math.sin(t)), (.7, .42, .42), 1, .05, None)
        for s in (-1, 1):
            K(q, (74.8, 0, s * 8.2), (1.5, 1.8, 1.8), 1, .15); P(q, [(.5, -1.1), (.5, 1.1)], 16, 2, 'y', (75.4, 0, s * 8.6)); rangka_batang(q, (75.4, 0, s * 8.8), (82.6, 0, s * 9.4), .62, .08, 7, 8, 2); K(q, (83.0, 0, s * 9.4), (.9, 1.1, .9), 1, .1); K(q, (83.5, 0, s * 9.0), (.35, .8, .5), 6, .05)
            B(q, (74.6, .9, s * 7.4), (79, .5, s * 8.9), .13, 2, 8); B(q, (79, .5, s * 8.9), (80.6, .3, s * 9.1), .08, 8, 8)
            pt = [(74.5, 1.2 * s, 2.2 * s), (76.5, 1.9 * s, 2.7 * s), (78.8, 1.8 * s, 2.5 * s), (81, 1.2 * s, 2.2 * s), (82.6, .8 * s, 2.3 * s)]
            for i in range(4): B(q, pt[i], pt[i + 1], .14, 4, 8); B(q, [pt[i][0], -pt[i][1], pt[i][2] + .3 * s], [pt[i + 1][0], -pt[i + 1][1], pt[i + 1][2] + .3 * s], .1, 6, 8)
            for e in (-1, 1): rangka_batang(q, (75, e * 3.4, s * 11), (82, e * 3.4, s * 11), .4, .05, 7); K(q, (82.3, e * 3.4, s * 11), (.5, .7, .7), 1, .05); K(q, (82.62, e * 3.4, s * 11 - s * .1), (.16, .5, .5), 13)
            rangka_batang(q, (81.5, -3.4, s * 11), (81.5, 3.4, s * 11), .4, .05, 7)
        for e in (-1, 1): rangka_batang(q, (81.5, e * 3.4, -11), (81.5, e * 3.4, 11), .4, .05, 22); B(q, (81.5, e * 3.62, -11), (81.5, e * 3.62, 11), .05, 8, 5)
        K(q, (83.3, 1.6, 2.2), (.5, .5, .5), 9, .1); K(q, (75.2, 3.0, 3.0), (1.2, 1.4, 2.2), 12, .12); K(q, (75.9, 3.0, 3.0), (.15, .9, 1.2), 3, .04)
    di(d, sandar, math.radians(a))
# batang penghubung ke stasiun: rangka luar, lampu terowongan dibuat di Godot
BT = M('SM_batang'); b = BT                                             # satu ruas 50 m, dipasang berulang; terowongan kaca r 3,6 di dalam rangka r 16
P(b, [(15.3, -25), (16, -24.6), (16, -23.4), (15.3, -23)], 48, 1, 'z', tutup=(False, False)); P(b, [(15.3, -23), (15.3, -25)], 48, 1, 'z', tutup=(False, False))
for w in range(12):
    a = w * T / 12; di(b, lambda q: (K(q, (15.6, 0, 0), (.8, .8, 50), 1, .1), B(q, (4.2, 0, -24), (15.4, 0, -24), .2, 2, 8)), a)
    c0 = [15.6 * math.cos(a), 15.6 * math.sin(a)]; c1 = [15.6 * math.cos(a + T / 12), 15.6 * math.sin(a + T / 12)]
    for z0, z1 in ((-24, 0), (0, 25)): s = (z0 < 0) ^ (w % 2 == 0); B(b, (*(c0 if s else c1), z0), (*(c1 if s else c0), z1), .22, 2, 8)
    B(b, (*c0, 0), (*c1, 0), .26, 1, 8)
    if w % 3 == 0: di(b, lambda q: (P(q, [(.75, -24.9), (.75, 25)], 14, 2, 'z', (13.8, 0, 0), tutup=(False, False)), P(q, [(.4, -24.9), (.4, 25)], 12, 4, 'z', (13.6, 1.6, 0), tutup=(False, False)), K(q, (15.9, 0, 12), (1.6, 5.2, 7), 11, .2), K(q, (16.8, 0, 12), (.4, 3.0, 4.6), 12, .1), K(q, (16.4, 0, 16.2), (.5, .8, .8), 5)), a + T / 24)
P(b, [(4.0, -.5), (4.25, -.4), (4.25, .4), (4.0, .5)], 32, 2, 'z', (0, 0, -24), tutup=(False, False)); P(b, [(4.0, -.3), (4.2, -.2), (4.2, .2), (4.0, .3)], 32, 1, 'z', (0, 0, 0), tutup=(False, False))
for w in range(6): di(b, lambda q: K(q, (4.05, 0, 0), (.2, .24, 50), 2, .04), w * T / 6)
# cincin tengah batang (R 55, tabung 6): habitat kecil dengan 6 jari-jari
CT = M('SM_cincin'); c = CT; c.torus(55, 0, 96, 20, 0, 0, bent=lambda q: (6 * math.copysign(abs(math.cos(q)) ** .8, math.cos(q)), 6 * math.copysign(abs(math.sin(q)) ** .8, math.sin(q))))
for k in range(36):
    a = k * T / 36; c.torus(55, 0, 1, 20, 1, 0, a - .006, a + .006, bent=lambda q: (6.35 * math.copysign(abs(math.cos(q)) ** .8, math.cos(q)), 6.35 * math.copysign(abs(math.sin(q)) ** .8, math.sin(q))))
    di(c, lambda q: (jendela(q, 61.0, 0, 1.6, 3.4, 1.2), jendela(q, 61.0, 0, -1.6, 3.4, 1.2)), a + T / 72)
for k in range(6): di(c, lambda q: (P(q, [(2.4, 0), (2.0, 1.5), (2.0, 33), (3, 35)], 24, 12, 'x', (15, 0, 0), tutup=(False, False)), [P(q, [(2, -.2), (2.3, 0), (2, .2)], 24, 1, 'x', (20 + j * 5, 0, 0), tutup=(False, False)) for j in range(6)], B(q, (17, 0, 9), (46, 0, 3), .3, 2, 8), B(q, (17, 0, -9), (46, 0, -3), .3, 2, 8)), k * T / 6)

# ---- kapal kargo 72 m ----
KG = M('SM_kargo'); g = KG
P(g, [(0, -40.2), (1.8, -39.9), (3.1, -39.0), (3.9, -37.6), (4.2, -36), (4.2, -24.4), (3.6, -24)], 40, 11, 'z', tutup=(False, False)); P(g, [(4.2, -.3), (4.38, -.2), (4.38, .2), (4.2, .3)], 40, 1, 'z', (0, 0, -36), tutup=(False, False)); P(g, [(4.2, -.3), (4.38, -.2), (4.38, .2), (4.2, .3)], 40, 1, 'z', (0, 0, -30), tutup=(False, False)); P(g, [(4.2, -.6), (4.42, -.5), (4.42, .5), (4.2, .6)], 40, 8, 'z', (0, 0, -25.2), tutup=(False, False))
for k in range(5): w = (k - 2) * .34; g.gabung((lambda q: (jendela(q, 3.02, 0, 0, 1.1, .8), q)[1])(M('_')), (np.array(rotZ(math.pi / 2)) @ np.eye(3) @ np.array(rotY(0.62))) if False else rotZ(math.pi / 2 + w), (0, 0, -38.4))
for k in range(10): di(g, lambda q: jendela(q, 4.2, 0, 0, .9, .7), k * T / 10 + .3, -33)
for k in range(8): di(g, lambda q: (K(q, (4.4, 0, 0), (.6, 1.4, 2.4), 12, .1), K(q, (4.75, 0, .4), (.15, .9, .9), 6, .02)), k * T / 8 + .1, -27.6)
P(g, [(1.9, 0), (1.9, .6), (1.35, 1.1), (1.3, 2.4), (1.7, 2.7), (1.7, 3.1), (1.2, 3.1)], 28, 2, 'y', (0, 3.6, -30.5), tutup=(False, False)); P(g, [(0, 2.8), (1.25, 2.8)][::-1], 28, 6, 'y', (0, 3.6, -30.5), tutup=(False, False))
rangka_batang(g, (0, 0, -24), (0, 0, 24), 2.2, .16, 20); 
for e in (-.6, .6): P(g, [(.3, -24), (.3, 24)], 12, 2 if e < 0 else 4, 'z', (e, 0, 0), tutup=(False, False))
for k in range(7):
    z = -20.3 + k * 6.6
    for s in (-1, 1): K(g, (0, s * 1.25, z), (7.8, .22, .3), 1, .05); K(g, (s * 1.25, 0, z), (.22, 7.8, .3), 1, .05)
    for x in (-3.85, 3.85):
        for y in (-3.85, 3.85): K(g, (x, y, z), (.3, .3, .5), 8, .05)
for s in (-1, 1):
    for j in range(4): K(g, (0, s * (3.6 + 3.4 * j), 17), (.12, 3.2, 8.8), 7, .02); K(g, (0, s * (1.9 + 3.4 * j), 17), (.34, .2, 9.2), 1, .04)
    K(g, (0, s * 15.4, 17), (.34, .2, 9.2), 1, .04); 
    for e in (-4.4, 4.4): K(g, (0, s * 8.6, 17 + e), (.3, 13.8, .2), 1, .04); B(g, (.35, s * 1.2, 17 + e * .8), (.35, s * 15.2, 17 + e * .8), .1, 2, 6)
P(g, [(2.2, 23.4), (3.2, 24.2), (3.2, 33.2), (2.6, 34)], 32, 0, 'z', tutup=(True, True))
for z in (25.5, 28.5, 31.5): P(g, [(3.2, -.25), (3.4, -.16), (3.4, .16), (3.2, .25)], 32, 1, 'z', (0, 0, z), tutup=(False, False))
for k in range(4): di(g, lambda q: (P(q, [(0, -2.6), (.9, -2.4), (1.2, -1.8), (1.2, 1.8), (.9, 2.4), (0, 2.6)], 18, 4, 'z', (4.3, 0, 28.5), tutup=(False, False)), K(q, (3.6, 0, 28.5), (.8, .5, .5), 1)), k * T / 4 + T / 8)
for x in (-1.6, 1.6): P(g, [(.5, 33.8), (1.0, 34.3), (.62, 34.9), (.95, 35.6), (1.45, 36.4), (1.85, 37.2), (1.80, 37.2), (1.38, 36.4), (.88, 35.6), (.5, 34.9)], 28, 1, 'z', (x, 0, 0), tutup=(False, False)); P(g, [(0, 35.0), (.86, 35.6)][::-1], 28, 14, 'z', (x, 0, 0), tutup=(False, False)); [P(g, [(r, -.05), (r + .06, 0), (r, .05)], 28, 2, 'z', (x, 0, z), tutup=(False, False)) for r, z in ((1.0, 35.7), (1.45, 36.4), (1.85, 37.15))]
for s in (-1, 1): K(g, (s * 4.35, 0, -30), (.3, .4, .5), 13 if s > 0 else 9, .05)
KT = M('SM_kontainer'); k = KT                                           # kontainer 2,5 x 2,5 x 6,1 m bergelombang
K(k, O3, (2.36, 2.36, 5.96), 0, .02)
for z in np.arange(-2.7, 2.8, .45):
    for s in (-1, 1): K(k, (s * 1.18, 0, z), (.08, 2.2, .22), 0, 0); K(k, (0, s * 1.18, z), (2.2, .08, .22), 0, 0)
for x in (-1.2, 1.2):
    for y in (-1.2, 1.2): K(k, (x, y, 0), (.12, .12, 6.08), 0, .02); [K(k, (x, y, z), (.2, .2, .2), 2, .02) for z in (-2.96, 2.96)]
for s in (-1, 1): K(k, (0, 0, s * 2.99), (2.2, 2.2, .06), 0, .01); [B(k, (x, -1.1, s * 3.05), (x, 1.1, s * 3.05), .025, 2, 5) for x in (-.75, -.35, .35, .75)]; K(k, (.55, -.1, s * 3.06), (.3, .16, .05), 2)

# ---- kapal tunda 12 m ----
TD = M('SM_tunda'); u = TD
q0 = [(-2.5, -1.3), (-1.8, -2), (1.8, -2), (2.5, -1.3), (2.5, 1.2), (1.7, 2), (-1.7, 2), (-2.5, 1.2)]
def lofi(m, ring, b):                                                    # selubung antar penampang (x, y) di z tertentu
    n = len(ring[0][1]); V = [(x, y, z) for z, r in ring for x, y in r]; F = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(ring) - 1) for i in range(n)]
    F += [list(range(n))[::-1], [(len(ring) - 1) * n + i for i in range(n)]]; m._t(np.zeros((len(V), 3)), V, F, b, False)
sk = lambda f, dy=0: [(x * f, y * f + dy) for x, y in q0]
lofi(u, [(-4.0, sk(.72, .1)), (-2.9, sk(.98)), (-2.6, sk(1.0)), (2.6, sk(1.0)), (3.3, sk(.92)), (4.0, sk(.74))], 0)
for z in (-2.2, .2, 2.4): lofi(u, [(z - .12, sk(1.02)), (z + .12, sk(1.02))], 1)
K(u, (0, 1.0, -3.72), (2.9, 1.15, 1.0), 1, .2); K(u, (0, 1.05, -4.2), (2.5, .85, .16), 3, .05); [K(u, (s * 1.5, 1.05, -3.75), (.14, .8, .8), 3, .04) for s in (-1, 1)]
for x, y in ((-2.64, 1.92), (2.64, 1.92), (-2.64, -1.92), (2.64, -1.92)):   # lengan penjepit dua ruas
    P(u, [(.42, -.4), (.42, .4)], 14, 1, 'x', (x * .86, y * .86, -2.8)); B(u, (x * .9, y * .9, -2.9), (x * 1.1, y * 1.15, -5.6), .2, 8, 10); P(u, [(.28, -.28), (.28, .28)], 12, 2, 'x', (x * 1.1, y * 1.15, -5.6)); B(u, (x * 1.1, y * 1.15, -5.6), (x * .96, y * .98, -7.8), .15, 8, 10); K(u, (x * .93, y * .95, -7.95), (.55, .55, .5), 1, .08); K(u, (x * .88, y * .9, -8.2), (.3, .3, .3), 6, .05); B(u, (x * .95, y * .7, -3.0), (x * 1.06, y * 1.0, -4.8), .07, 2, 6)
for s in (-1, 1):
    P(u, [(0, -2.2), (.5, -2.05), (.72, -1.6), (.72, 1.6), (.5, 2.05), (0, 2.2)], 18, 11, 'z', (s * 2.9, -.3, .4), tutup=(False, False)); K(u, (s * 2.62, -.3, .4), (.5, .5, 2.6), 1, .06)
    K(u, (s * 1.2, 2.12, .8), (1.2, .4, 2.4), 12, .08); K(u, (s * .9, -.7, -4.0), (.5, .4, .3), 13, .05); K(u, (s * 2.62, .95, -1), (.2, .3, .3), 13 if s > 0 else 9, .04)
    for z in (-2.4, 3.0): [P(u, [(.1, 0), (.2, .35), (.17, .35), (.08, .05)], 12, 6, 'y', (s * 1.9, 1.75, z), tutup=(False, False)), P(u, [(.1, 0), (.2, .35), (.17, .35), (.08, .05)], 12, 6, 'x' , (2.35 if s > 0 else -2.7, .9, z), tutup=(False, False))]
P(u, [(.6, 3.9), (.55, 4.3), (.78, 4.8), (1.1, 5.4), (1.06, 5.4), (.72, 4.8), (.48, 4.3)], 24, 1, 'z', tutup=(False, False)); P(u, [(.47, 4.3), (0, 4.3)][::-1], 24, 14, 'z', tutup=(False, False)); K(u, (0, 2.3, 3), (.4, .4, .4), 9, .08); B(u, (.6, 2, 1.8), (.6, 3.4, 1.8), .03, 2, 5)
# kapsul penumpang terowongan (lihat ke -z) dan lorong menembus hub end cap A (44 m)
KP = M('SM_kapsul'); k = KP
for z in (-1.4, 0, 1.4): k.torus(1.7, .07, 40, 8, 2, z)
for w in range(6): a = w * T / 6 + T / 12; di(k, lambda q: (B(q, (1.7, 0, -1.4), (1.7, 0, 1.4), .05, 1, 8), K(q, (1.62, 0, 0), (.05, .5, 2.4), 12, .02)), a)
P(k, [(1.66, 1.38), (1.66, 1.46), (.5, 1.5), (0, 1.5)], 40, 12, 'z', tutup=(False, False)); K(k, (0, -.98, .1), (1.3, .08, 2.4), 1, .02)
for s in (-1, 1): B(k, (s * .55, -.9, -1.25), (s * .55, .15, -1.25), .025, 2, 6); K(k, (s * 1.35, .1, -.9), (.12, .3, .3), 12, .03); K(k, (s * 1.28, .12, -.9), (.02, .2, .2), 3, .01)
B(k, (-.55, .15, -1.25), (.55, .15, -1.25), .03, 8, 8); K(k, (0, .22, -1.3), (.42, .24, .05), 1, .02); K(k, (0, .22, -1.27), (.36, .18, .02), 6, 0)
for s in (-1, 1): K(k, (s * .9, 1.2, -1.3), (.22, .1, .14), 13, .02); di(k, lambda q: P(q, [(.16, -.06), (.16, .06)], 14, 6, 'z', (1.86, 0, s * 1.2)), T / 4); di(k, lambda q: P(q, [(.16, -.06), (.16, .06)], 14, 6, 'z', (1.86, 0, s * 1.2)), -T / 4)
LR = M('SM_lorong'); q = LR; P(q, [(3.6, 22), (3.6, -22)], 48, 12, 'z', tutup=(False, False))
for j in range(12): P(q, [(3.6, .2), (3.35, .16), (3.35, -.16), (3.6, -.2)], 48, 1, 'z', (0, 0, -21 + j * 3.82), tutup=(False, False))
for w in range(4): di(q, lambda m: (K(m, (3.5, 0, 0), (.12, .5, 44), 13 if w % 2 == 0 else 1, .03), B(m, (3.4, .8, -22), (3.4, .8, 22), .08, 2, 8), B(m, (3.42, 1.05, -22), (3.42, 1.05, 22), .05, 4, 8)), w * T / 4 + T / 8)
P(q, [(3.6, 22), (4.6, 22), (4.8, 21.8), (4.8, 21)][::-1], 48, 8, 'z', tutup=(False, False))
ekspor([D, BT, CT, KG, KT, TD, KP, LR], G + '/godot/assets/luar/Dermaga.glb', G + '/blender/luar/Dermaga.blend')
