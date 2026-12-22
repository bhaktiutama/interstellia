"""Kulit luar KS-07S: badan, pangkal sayap, dan rumah mesin sebagai SATU permukaan (loft longeron).

Tiap baris KUNCI adalah penampang setengah badan di posisi x: 12 titik dari tengah atas ke tengah bawah.
Titik yang sama antar penampang membentuk garis longeron yang mengalir dari hidung ke ekor.
"""
import math

import bpy  # harus sebelum bmesh dan mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector

from util import *

# x: [(y,z) P0 tengah atas, P1 bahu kanopi, P2 ambang, P3 lembah, P4 mesin dalam, P5 mesin luar, P6 kaki mesin,
#     P7 tepi sayap atas, P8 tepi sayap bawah, P9 lunas mesin, P10 tepi perut, P11 tengah perut]
DEPAN = {
    5.30: [(0, 1.865), (.20, 1.855), (.33, 1.815), (.375, 1.785), (.395, 1.77), (.41, 1.758), (.42, 1.75), (.44, 1.735), (.44, 1.675), (.33, 1.53), (.22, 1.485), (0, 1.48)],
    4.80: [(0, 2.01), (.215, 1.997), (.385, 1.925), (.465, 1.872), (.51, 1.845), (.545, 1.825), (.57, 1.81), (.61, 1.785), (.61, 1.73), (.46, 1.475), (.27, 1.385), (0, 1.375)],
    4.10: [(0, 2.195), (.235, 2.18), (.45, 2.065), (.57, 1.975), (.64, 1.93), (.695, 1.90), (.745, 1.878), (.81, 1.845), (.81, 1.79), (.59, 1.455), (.325, 1.305), (0, 1.295)],
    3.30: [(0, 2.415), (.25, 2.39), (.52, 2.205), (.665, 2.07), (.76, 2.005), (.84, 1.96), (.915, 1.93), (1.0, 1.885), (1.0, 1.825), (.71, 1.45), (.375, 1.265), (0, 1.255)],
    2.40: [(0, 2.745), (.27, 2.715), (.575, 2.32), (.755, 2.13), (.90, 2.05), (1.03, 1.995), (1.15, 1.955), (1.29, 1.91), (1.29, 1.85), (.84, 1.44), (.43, 1.22), (0, 1.21)],
    1.40: [(0, 2.92), (.285, 2.89), (.605, 2.42), (.80, 2.18), (1.03, 2.075), (1.24, 2.01), (1.45, 1.97), (1.72, 1.93), (1.72, 1.87), (.98, 1.42), (.48, 1.195), (0, 1.185)],
    0.55: [(0, 2.93), (.29, 2.90), (.605, 2.485), (.81, 2.23), (1.08, 2.10), (1.38, 2.03), (1.62, 1.995), (2.22, 1.965), (2.22, 1.885), (1.13, 1.41), (.52, 1.185), (0, 1.175)],
}
BELAKANG = {
    0.55: [(0, 2.93), (.29, 2.90), (.605, 2.485), (.665, 2.47), (.83, 2.70), (1.40, 2.64), (1.66, 2.12), (2.22, 1.965), (2.22, 1.885), (1.13, 1.41), (.52, 1.185), (0, 1.175)],
    -.30: [(0, 2.90), (.285, 2.875), (.56, 2.60), (.64, 2.545), (.82, 2.755), (1.39, 2.705), (1.69, 2.14), (2.74, 2.015), (2.74, 1.955), (1.28, 1.44), (.545, 1.18), (0, 1.17)],
    -.80: [(0, 2.875), (.28, 2.855), (.54, 2.60), (.63, 2.55), (.81, 2.765), (1.375, 2.72), (1.69, 2.145), (2.98, 2.03), (2.98, 1.95), (1.33, 1.46), (.56, 1.18), (0, 1.17)],
    -1.70: [(0, 2.81), (.265, 2.795), (.50, 2.575), (.595, 2.53), (.785, 2.755), (1.34, 2.72), (1.66, 2.16), (2.98, 2.12), (2.98, 1.83), (1.42, 1.52), (.59, 1.20), (0, 1.19)],
    -2.60: [(0, 2.73), (.245, 2.715), (.46, 2.52), (.56, 2.475), (.765, 2.715), (1.30, 2.695), (1.61, 2.17), (2.98, 2.09), (2.98, 1.86), (1.45, 1.58), (.61, 1.28), (0, 1.27)],
    -3.35: [(0, 2.64), (.225, 2.625), (.42, 2.46), (.52, 2.42), (.735, 2.70), (1.285, 2.695), (1.57, 2.19), (2.98, 2.0), (2.98, 1.955), (1.42, 1.65), (.63, 1.40), (0, 1.39)],
    -4.05: [(0, 2.53), (.20, 2.52), (.38, 2.40), (.49, 2.37), (.71, 2.695), (1.29, 2.695), (1.58, 2.215), (1.95, 2.05), (1.95, 2.005), (1.38, 1.645), (.65, 1.55), (0, 1.54)],
    -4.55: [(0, 2.45), (.18, 2.44), (.35, 2.36), (.465, 2.35), (.70, 2.665), (1.30, 2.665), (1.555, 2.24), (1.60, 2.12), (1.60, 2.06), (1.34, 1.665), (.68, 1.655), (0, 1.65)],
}
RADIUS = [0, .075, .05, .05, .085, .11, .12, .022, .022, .10, .085, 0]    # jari-jari sudut tiap longeron
LENGKUNG = [.010, .012, .004, 0, .016, .010, .008, 0, .012, .012, .006]   # kembung tiap bidang, supaya kilap bergulir

X_BIBIR = 0.55
X_HIDUNG = 5.30


def geser_x(j, x):
    """Bibir saluran masuk miring: makin ke luar dan ke bawah makin mundur. Pengaruhnya memudar menjauhi bibir."""
    d = [0, 0, 0, .06, .10, -.22, -.42, -.30, -.30, 0, 0, 0][j]
    w = max(0.0, 1 - abs(x - X_BIBIR) / 0.8)
    # paruh: atas menjorok, dagu mundur (tempat bola sensor)
    h = [.10, .09, .05, .02, 0, 0, 0, 0, -.02, -.20, -.30, -.32][j]
    u = max(0.0, 1 - (X_HIDUNG - x) / 0.9)
    return d * w * w * (3 - 2 * w) + h * u * u


def penampang(tabel, x):
    ks = sorted(tabel)
    A = np.array([tabel[k] for k in ks])
    if len(ks) == 1:
        return A[0]
    out = np.zeros((12, 2))
    for j in range(12):
        for c in range(2):
            out[j, c] = pchip(ks, A[:, j, c], x)
    return out


def setengah(P, x, k, ruas):
    """Penampang halus: busur di tiap longeron, bidang dengan kembung tipis di antaranya. Hasil 3D (x,y,z)."""
    Q = [np.array([x + geser_x(j, x), P[j][0], P[j][1]]) for j in range(12)]
    n = len(Q)
    sud = []
    for i in range(n):
        if i in (0, n - 1):
            sud.append([Q[i]])
            continue
        a, b, c = Q[i - 1], Q[i], Q[i + 1]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        r = min(RADIUS[i], .46 * la, .46 * lc)
        A, C = b + (a - b) / max(la, 1e-9) * r, b + (c - b) / max(lc, 1e-9) * r
        kk = 1 if RADIUS[i] < .05 else k
        sud.append([(1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C for t in np.linspace(0, 1, kk + 1)])
    out, tag = [], []
    for i in range(n):
        for q in sud[i]:
            out.append(q)
            tag.append(i)
        if i < n - 1:
            a, b = sud[i][-1], sud[i + 1][0]
            d = b - a
            L = np.hypot(d[1], d[2])
            nrm = np.array([0, -d[2], d[1]]) / max(L, 1e-9)      # ke luar (urutan atas ke bawah lewat luar)
            nrm = -nrm
            for s in range(1, ruas[i]):
                t = s / ruas[i]
                out.append(a + d * t + nrm * (LENGKUNG[i] * L * 4 * t * (1 - t)))
                tag.append(i + .5)
    return np.array(out), tag


def stasiun(xs, langkah):
    out = [xs[0]]
    for a, b in zip(xs[:-1], xs[1:]):
        m = max(1, round(abs(b - a) / langkah))
        out += [a + (b - a) * i / m for i in range(1, m + 1)]
    return out


def kulit(langkah=.22, k=3, ruas=(2, 2, 1, 1, 3, 2, 5, 1, 5, 2, 2)):
    """Badan tertutup (ring penuh). Muka depan rumah mesin diberi mid khusus 100 agar bisa dibuka setelah boolean."""
    XF = stasiun([5.30, 4.80, 4.10, 3.3, 2.4, 1.4, X_BIBIR], langkah)
    XB = stasiun([X_BIBIR, -.30, -.80, -1.70, -2.60, -3.35, -4.05, -4.55], langkah)
    rings = []
    for x in XF:
        rings.append(setengah(penampang(DEPAN, x), x, k, ruas))
    n_dep = len(rings)
    for x in XB:
        rings.append(setengah(penampang(BELAKANG, x), x, k, ruas))
    tag = rings[0][1]
    m = len(tag)
    V = []
    for pts, _ in rings:
        L = [tuple(p) for p in pts]
        R = [(p[0], -p[1], p[2]) for p in pts[1:-1]][::-1]
        V.append(L + R)
    N = len(V[0])

    def sisi(kk):
        # tag longeron rata-rata untuk ruas kk (kiri maupun cermin kanan)
        a, b = kk, (kk + 1) % N
        a = a if a < m else N - a
        b = b if b < m else N - b
        return (tag[a] + tag[b]) / 2

    faces, mids = [], []
    for i in range(len(V) - 1):
        for q in range(N):
            r = (q + 1) % N
            t = sisi(q)
            f = (i * N + q, i * N + r, (i + 1) * N + r, (i + 1) * N + q)
            if i == n_dep - 1:
                mids.append(100 if 2.4 < t < 6.1 else 1)
            else:
                mids.append(1)
            faces.append(f)
    faces.append(tuple(range(N - 1, -1, -1)))
    mids.append(2)
    faces.append(tuple(range((len(V) - 1) * N, len(V) * N)))
    mids.append(101)
    ob = new_obj("badan", [p for r in V for p in r], faces, mids=mids)
    fix_normals(ob)
    return ob


def garis_kanopi(jarak=0.0):
    """Denah kanopi mengikuti ambang (longeron P2), depan dan belakang dipancung menyudut."""
    xs = np.linspace(3.02, .98, 18)
    kiri = [(3.40 + jarak, .245 + jarak * .4)]
    for x in xs:
        kiri.append((x, penampang(DEPAN, x)[2][0] * .955 + jarak))
    kiri += [(.74 - jarak, .285 + jarak * .4)]
    return [(float(x), float(y)) for x, y in kiri] + [(float(x), -float(y)) for x, y in kiri[::-1]]


# ---------- sayap luar, sirip, dan batang lipat ----------
def bilah(name, akar, ujung, n_span=4, tebal=(.13, .10), k=5, mid="cat", tumpul=.006):
    """Bilah airfoil: akar dan ujung = (titik tepi depan, titik tepi belakang); tebal relatif terhadap chord.
    Penampang diamond bulat: tepi depan runcing kecil, puncak tebal di 38 persen."""
    (l0, t0), (l1, t1) = akar, ujung
    l0, t0, l1, t1 = map(Vector, (l0, t0, l1, t1))
    span = ((l1 + t1) / 2 - (l0 + t0) / 2)
    ch = (t0 - l0).normalized()
    nrm = ch.cross(span).normalized()
    s_ch = [0, .012, .05, .13, .24, .38, .55, .72, .86, .985, 1]
    tb = [tumpul, .16, .40, .70, .92, 1, .90, .62, .32, .05, .03]
    rings = []
    for i in range(n_span + 1):
        f = i / n_span
        a, b = l0.lerp(l1, f), t0.lerp(t1, f)
        c = (b - a).length
        h = c * (tebal[0] * (1 - f) + tebal[1] * f) / 2
        at = [a.lerp(b, s) + nrm * h * q for s, q in zip(s_ch, tb)]
        bw = [a.lerp(b, s) - nrm * h * q for s, q in zip(s_ch, tb)][::-1]
        rings.append(at + bw)
    return loft(name, rings, mid=mid)


AKAR_Y = 3.02
SUDUT_TURUN = math.radians(17)
SAYAP = dict(akar=((-.78, 3.10, 2.0), (-3.28, 3.10, 1.985)), ujung=((-2.45, 5.05, 1.47), (-3.62, 5.05, 1.47)))
SIRIP = dict(akar=((-2.15, 3.02, 2.20), (-3.95, 3.02, 2.17)), ujung=((-3.75, 3.62, 3.72), (-4.62, 3.62, 3.72)))


def batang(name="batang", n=6):
    """Batang lipat sayap (rumah engsel, pendorong RCS, lampu navigasi), segi delapan membulat, meruncing ke depan."""
    st = [(.35, .035, .035), (.05, .10, .09), (-.45, .165, .15), (-1.1, .20, .19), (-2.4, .205, .195), (-3.4, .185, .175), (-4.05, .14, .13), (-4.22, .125, .115)]
    rings = []
    for x, w, h in st:
        P = [(w, h * .45), (w * .5, h), (-w * .5, h), (-w, h * .45), (-w, -h * .45), (-w * .5, -h), (w * .5, -h), (w, -h * .45)]
        R = sudut_bulat(P, min(w, h) * .28, 2, True)
        zc = 1.985 + (.02 if x < -1 else 0)
        rings.append([(x, AKAR_Y + p[0], zc + p[1]) for p in R])
    return loft(name, rings)
