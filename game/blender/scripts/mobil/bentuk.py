"""Alat bentuk badan mobil: permukaan implisit yang mulus, dipotong jadi panel di bidang datar, lalu diangkat kembali ke permukaan.
Tiap panel punya tepi membulat dan celah sungguhan (3,5 mm). Kerangka: +x kiri, +y atas, +z depan, meter."""
import math
import os
import sys

import bpy  # noqa: harus sebelum mathutils
import numpy as np
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
from alat import Mo, jaring, lengkung, satuan  # noqa
from benda import lin  # noqa

CELAH, TEPI, DALAM = 0.0018, 0.0022, 0.014


class Sp:
    """Spline kubik alami lewat titik (x, y); di luar rentang diteruskan lurus."""
    def __init__(s, T):
        T = np.asarray(T, float)
        T = T[np.argsort(T[:, 0])]
        s.x, s.y = T[:, 0], T[:, 1]
        n = len(T)
        h = np.diff(s.x)
        A, b = np.eye(n), np.zeros(n)
        for i in range(1, n - 1):
            A[i, i - 1], A[i, i], A[i, i + 1] = h[i - 1], 2 * (h[i - 1] + h[i]), h[i]
            b[i] = 6 * ((s.y[i + 1] - s.y[i]) / h[i] - (s.y[i] - s.y[i - 1]) / h[i - 1])
        s.m, s.h = np.linalg.solve(A, b), h

    def __call__(s, q):
        q = np.asarray(q, float)
        c = np.clip(q, s.x[0], s.x[-1])
        i = np.clip(np.searchsorted(s.x, c) - 1, 0, len(s.h) - 1)
        h, a, b = s.h[i], s.x[i + 1] - c, c - s.x[i]
        r = (s.m[i] * a ** 3 + s.m[i + 1] * b ** 3) / (6 * h) + (s.y[i] / h - s.m[i] * h / 6) * a + (s.y[i + 1] / h - s.m[i + 1] * h / 6) * b
        k0 = (s.y[1] - s.y[0]) / s.h[0] - s.h[0] * s.m[1] / 6
        k1 = (s.y[-1] - s.y[-2]) / s.h[-1] + s.h[-1] * s.m[-2] / 6
        return r + np.where(q < s.x[0], (q - s.x[0]) * k0, 0) + np.where(q > s.x[-1], (q - s.x[-1]) * k1, 0)


def smax(a, b, r, p=2.4):
    """Gabungan maksimum dengan sudut bulat berjari-jari r; pangkat p > 2 membuat lengkungnya menyambung mulus."""
    u, v = np.maximum(a + r, 0), np.maximum(b + r, 0)
    return np.minimum(np.maximum(a, b), -r) + (u ** p + v ** p) ** (1 / p)


def smin(a, b, r, p=2.2):
    return -smax(-a, -b, r, p)


def tangga(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def gauss(x, l):
    return np.exp(-(x / l) ** 2)


class Medan:
    """Permukaan F(x, y, z) = 0 dengan tiga cara proyeksi: samping (t, y), atas (x, z), belakang/depan (x, y)."""
    def __init__(s, F, zb, za, rho=0.75):
        s.F, s.zb, s.za, s.rho = F, zb, za, rho

    def normal(s, P):
        e = 0.0006
        g = np.stack([s.F(P + d) - s.F(P - d) for d in np.eye(3) * e], -1)
        return g / np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-12)

    def belah(s, O, D, a, b):
        a, b = np.full(len(O), a, float), np.full(len(O), b, float)
        for _ in range(34):
            c = (a + b) / 2
            d = s.F(O + D * c[:, None]) < 0
            a, b = np.where(d, c, a), np.where(d, b, c)
        return O + D * ((a + b) / 2)[:, None]

    def samping(s, Q):
        Q = np.asarray(Q, float).reshape(-1, 2)
        t, y = Q[:, 0], Q[:, 1]
        f = np.where(t > s.za, (t - s.za) / s.rho, np.where(t < s.zb, (t - s.zb) / s.rho, 0))
        O = np.stack([0 * t, y, np.clip(t, s.zb, s.za)], -1)
        return s.belah(O, np.stack([np.cos(f), 0 * t, np.sin(f)], -1), 0.0, 2.2)

    def dari_samping(s, P):
        z = P[:, 2]
        f = np.where(z > s.za, np.arctan2(z - s.za, np.maximum(P[:, 0], 0)), np.where(z < s.zb, np.arctan2(z - s.zb, np.maximum(P[:, 0], 0)), 0))
        return np.stack([np.clip(z, s.zb, s.za) + f * s.rho, P[:, 1]], -1)

    def atas(s, Q, y0=0.35):
        Q = np.asarray(Q, float).reshape(-1, 2)
        O = np.stack([Q[:, 0], np.full(len(Q), y0), Q[:, 1]], -1)
        return s.belah(O, np.tile([0, 1.0, 0], (len(Q), 1)), 0.0, 2.6)

    dari_atas = staticmethod(lambda P: P[:, [0, 2]])

    def muka(s, Q, sg=-1, z0=0.0):
        Q = np.asarray(Q, float).reshape(-1, 2)
        O = np.stack([Q[:, 0], Q[:, 1], np.full(len(Q), z0)], -1)
        return s.belah(O, np.tile([0, 0, float(sg)], (len(Q), 1)), 0.0, 3.2)

    dari_muka = staticmethod(lambda P: P[:, :2])


def halus(T, ds=0.02, tutup=False):
    """Kurva mulus lewat titik-titik, disampel tiap ds."""
    T = np.asarray(T, float)
    if tutup:
        T = np.concatenate([T, T[:1]])
    d = np.linalg.norm(np.diff(T, axis=0), axis=1).sum()
    n = max(3, int(d / ds) + 1)
    if tutup:
        Q = np.concatenate([T[-3:-1], T, T[1:3]])
        L = lengkung(Q, 6 * n)
        i0, i1 = np.argmin(np.linalg.norm(L[:len(L) // 2] - T[0], axis=1)), len(L) // 2 + np.argmin(np.linalg.norm(L[len(L) // 2:] - T[0], axis=1))
        return lurus(np.concatenate([L[i0:i1], L[i0:i0 + 1]]), ds)
    return lengkung(T, n)


def lurus(T, ds=0.02):
    """Garis patah lewat titik T; sudutnya tetap, ruas panjang dibagi."""
    T = np.asarray(T, float)
    H = [T[0]]
    for a, b in zip(T[:-1], T[1:]):
        n = max(1, int(round(np.linalg.norm(b - a) / ds)))
        H += [a + (b - a) * (i + 1) / n for i in range(n)]
    return np.array(H)


def sudut(T, r, ds=0.02, m=5):
    """Garis tertutup bersudut bulat; r satu nilai atau per titik."""
    T = np.asarray(T, float)
    n = len(T)
    r = np.broadcast_to(r, (n,))
    H = []
    for i in range(n):
        a, b, c = T[i - 1], T[i], T[(i + 1) % n]
        u, v = satuan(a - b), satuan(c - b)
        th = math.acos(np.clip(u @ v, -1, 1))
        d = min(r[i] / math.tan(th / 2), 0.45 * np.linalg.norm(a - b), 0.45 * np.linalg.norm(c - b))
        p, q = b + u * d, b + v * d
        H += [(1 - t) ** 2 * p + 2 * t * (1 - t) * (b * 0.8 + (p + q) * 0.1) + t * t * q for t in np.linspace(0, 1, m)]
    return lurus(np.array(H + [H[0]]), ds)


def di_dalam(Q, L):
    """Titik Q di dalam garis tertutup L (n, 2)."""
    x, y = Q[:, 0], Q[:, 1]
    r = np.zeros(len(Q), bool)
    a, b = L, np.roll(L, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        if y0 != y1:
            r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r


def cdt(V, E):
    v, e, f, ov, oe, of = delaunay_2d_cdt([Vector((float(a), float(b))) for a, b in V], [tuple(map(int, q)) for q in E], [], 0, 1e-6)
    return np.array([(p.x, p.y) for p in v]), np.array(e), np.array(f), oe


def peta(kurva, benih):
    """Bidang dipotong oleh kurva [(titik, jenis)]; tiap benih {nama: (u, v)} mengambil satu daerah. Hasil {nama: [lingkar (titik, jenis per ruas)]}; lingkar pertama = luar."""
    V, E, J = [], [], []
    for T, j in kurva:
        o = len(V)
        V += list(np.asarray(T, float))
        E += [(o + i, o + i + 1) for i in range(len(T) - 1)]
        J += [j] * (len(T) - 1)
    v, e, f, oe = cdt(V, E)
    ruas = {}
    for i, q in enumerate(e):
        if oe[i]:
            ruas[tuple(sorted(q))] = max((J[k] for k in oe[i] if k < len(J)), key=lambda a: a == "celah")
    sisi = {}
    for i, t in enumerate(f):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            sisi.setdefault(tuple(sorted((t[a], t[b]))), []).append(i)
    hasil = {}
    P = v[f]
    for nm, s in benih.items():
        s = np.asarray(s, float)
        d = lambda a, b: (b[:, 0] - a[:, 0]) * (s[1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (s[0] - a[:, 0])
        w = np.stack([d(P[:, 0], P[:, 1]), d(P[:, 1], P[:, 2]), d(P[:, 2], P[:, 0])], 1)
        i0 = np.where((w >= -1e-12).all(1) | (w <= 1e-12).all(1))[0]
        if len(i0) == 0:
            print("benih di luar:", nm, s)
            continue
        ada, antre = {int(i0[0])}, [int(i0[0])]
        while antre:
            t = f[antre.pop()]
            for a, b in ((0, 1), (1, 2), (2, 0)):
                k = tuple(sorted((t[a], t[b])))
                if k in ruas:
                    continue
                for q in sisi[k]:
                    if q not in ada:
                        ada.add(q)
                        antre.append(q)
        tepi = {}
        bocor = False
        for i in ada:
            t = f[i]
            A = v[t]
            if (A[1] - A[0])[0] * (A[2] - A[0])[1] - (A[1] - A[0])[1] * (A[2] - A[0])[0] < 0:
                t = t[::-1]
            for a, b in ((0, 1), (1, 2), (2, 0)):
                k = tuple(sorted((t[a], t[b])))
                if k in ruas and sum(q in ada for q in sisi[k]) == 1:
                    tepi.setdefault(t[a], []).append((t[b], ruas[k]))
                elif len(sisi[k]) == 1:
                    bocor = True
        if bocor:
            print("daerah bocor:", nm)
        L = []
        while tepi:
            a0 = next(iter(tepi))
            a, l, jj = a0, [], []
            pv = None
            while a in tepi:
                c = tepi[a]
                if len(c) > 1 and pv is not None:                # simpul bercabang: ambil belokan paling kiri
                    dr = v[a] - v[pv]
                    c.sort(key=lambda q: -math.atan2(dr[0] * (v[q[0]] - v[a])[1] - dr[1] * (v[q[0]] - v[a])[0], dr @ (v[q[0]] - v[a])))
                b, j = c.pop(0)
                if not c:
                    del tepi[a]
                l.append(v[a])
                jj.append(j)
                pv, a = a, b
                if a == a0:
                    break
            if len(l) > 2:
                L.append((np.array(l), jj))
        ls = lambda l: 0.5 * np.sum(l[:, 0] * np.roll(l[:, 1], -1) - l[:, 1] * np.roll(l[:, 0], -1))
        L.sort(key=lambda q: -ls(q[0]))
        hasil[nm] = L
    return hasil


def rapikan(l, j, dmin):
    """Buang titik yang terlalu rapat, kecuali di sudut tajam atau pergantian jenis tepi."""
    n = len(l)
    simpan = []
    for i in range(n):
        a, b, c = l[i - 1], l[i], l[(i + 1) % n]
        u, v = satuan(b - a), satuan(c - b)
        sdt = (u @ v) < 0.85 or j[i - 1] != j[i]
        if simpan and np.linalg.norm(b - l[simpan[-1][0]]) < dmin and not sdt:
            continue
        if simpan and np.linalg.norm(b - l[simpan[-1][0]]) < dmin * 0.6 and sdt and not simpan[-1][1]:
            simpan.pop()
        elif simpan and np.linalg.norm(b - l[simpan[-1][0]]) < dmin * 0.3:
            continue
        simpan.append((i, sdt))
    if len(simpan) > 3 and np.linalg.norm(l[simpan[0][0]] - l[simpan[-1][0]]) < dmin * 0.4:
        simpan.pop()
    i = [q for q, _ in simpan]
    return l[i], [j[q] for q in i]


def tambah(m, V, N, F, k, uv=None):
    """Masukkan larik titik ke Mo; arah segitiga mengikuti normal."""
    V, N, F = np.asarray(V, float), np.asarray(N, float), np.asarray(F, int).reshape(-1, 3)
    if len(F) == 0:
        return
    c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    F = np.where(((c * N[F].mean(1)).sum(1) < 0)[:, None], F[:, ::-1], F)
    F = F[np.linalg.norm(c, axis=1) > 1e-11]
    o = len(m.V)
    m.V += list(V @ m.R.T + m.o)
    m.N += list(N @ m.R.T)
    m.K += [k] * len(V)
    m.W_ += [lin(m.warna)] * len(V)
    m.U_ += [(0.0, 0.0)] * len(V) if uv is None else [tuple(q) for q in uv]
    m.F += [tuple(q) for q in (F + o)]


def panel(m, angkat, balik, medan, lingkar, k, sel=0.06, celah=CELAH, tepi=TEPI, dalam=DALAM, turun=0.0, garis_y=(), garis_x=(), cermin=True, hitam=None, uv=None, tutup_celah=True, balik_n=False, padat=()):
    """Satu panel: lingkar dari peta(); angkat = uv -> titik 3D, balik = titik 3D -> uv. turun = seluruh panel digeser ke dalam. hitam = bahan bibir celah."""
    G, E = [], []
    rim = []
    faktor = (1.0, 1.9, 4.0)[m.tk]
    for l, j in lingkar:
        l, j = rapikan(l, j, (0.007, 0.022, 0.06)[m.tk])
        n = len(l)
        if n < 3:
            continue
        P = angkat(l)
        N = medan.normal(P)
        ruas = np.roll(P, -1, 0) - P
        ruas /= np.maximum(np.linalg.norm(ruas, axis=1, keepdims=True), 1e-9)
        B = np.cross(ruas, N + np.roll(N, -1, 0))                 # arah keluar tiap ruas (lingkar berlawanan jarum jam di uv)
        B /= np.maximum(np.linalg.norm(B, axis=1, keepdims=True), 1e-9)
        # tanda: keluar = menjauhi isi daerah, diperiksa di uv
        tg = np.roll(l, -1, 0) - l
        kel = np.stack([tg[:, 1], -tg[:, 0]], -1)
        U1 = balik(P + 0.004 * B) - l
        if np.sum((U1 * kel).sum(1) > 0) < n / 2:
            B = -B
        c = np.array([q == "celah" for q in j])
        o = np.zeros((n, 3))
        ada = np.zeros(n, bool)
        for i in range(n):
            b = [B[q] for q in (i - 1, i) if c[q]]
            if b:
                ada[i] = True
                o[i] = b[0] if len(b) == 1 else (b[0] + b[1]) / max(1 + b[0] @ b[1], 0.45)
        w = celah + tepi
        P1 = P - o * w
        u1 = np.where(ada[:, None], balik(P1), l)
        a = len(G)
        G += list(u1)
        E += [(a + i, a + (i + 1) % n) for i in range(n)]
        rim.append((a, n, P, N, o, c, ada, u1))
    if not G:
        return
    G = np.array(G)
    lo, hi = G.min(0), G.max(0)
    ds = sel * faktor
    xs = np.unique(np.concatenate([np.arange(lo[0] + ds / 2, hi[0], ds), [q for q in garis_x if lo[0] < q < hi[0]]]))
    ys = np.unique(np.concatenate([np.arange(lo[1] + ds / 2, hi[1], ds), [q for q in garis_y if lo[1] < q < hi[1]] if m.tk == 0 else []]))
    Q = np.stack(np.meshgrid(xs, ys), -1).reshape(-1, 2) if len(xs) and len(ys) else np.zeros((0, 2))
    for (a0, b0), (a1, b1), d in (padat if m.tk == 0 else ()):       # titik tambahan di daerah yang lekuknya rapat
        dl = (Q[:, 0] > a0) & (Q[:, 0] < a1) & (Q[:, 1] > b0) & (Q[:, 1] < b1)
        Q = np.concatenate([Q[~dl], np.stack(np.meshgrid(np.arange(a0, a1, d), np.arange(b0, b1, d)), -1).reshape(-1, 2)])
    lingk = [r[7] for r in rim]
    isi = lambda Q: np.logical_xor.reduce([di_dalam(Q, l) for l in lingk]) if len(Q) else np.zeros(0, bool)
    if len(Q):
        Q = Q[isi(Q)]
        if len(Q):
            A, B_ = G[[e[0] for e in E]], G[[e[1] for e in E]]
            d = np.full(len(Q), 9.0)
            for a, b in zip(A, B_):
                t = np.clip(((Q - a) @ (b - a)) / max((b - a) @ (b - a), 1e-12), 0, 1)
                d = np.minimum(d, np.linalg.norm(Q - a - t[:, None] * (b - a), axis=1))
            Q = Q[d > 0.35 * min(ds, 0.05)]
    v, e, f, oe = cdt(np.concatenate([G, Q]), E)
    f = f[isi(v[f].mean(1))]
    pk = np.unique(f)
    no = -np.ones(len(v), int)
    no[pk] = np.arange(len(pk))
    P = angkat(v[pk])
    N = medan.normal(P)
    P = P - N * turun
    sg = -1 if balik_n else 1
    U = None if uv is None else uv(v[pk], P)
    cr = [(1,)] if not cermin else [(1,), (-1,)]
    for (s,) in cr:
        S = np.array([s, 1, 1.0])
        tambah(m, P * S, N * S * sg, no[f], k, U)
    for a, n, P0, N0, o, c, ada, u1 in rim:                       # bibir: lengkung kecil, dinding celah, lalu dasar gelap
        P1 = angkat(u1)
        N1 = medan.normal(P1)
        R1 = P1 - N1 * turun
        R2 = P0 - o * celah - N0 * (tepi + turun)
        R3 = R2 - N0 * dalam
        R4 = R3 + o * (celah + 0.004)
        for (s,) in cr:
            S = np.array([s, 1, 1.0])
            for i in range(n):
                if not c[i]:
                    continue
                i2 = (i + 1) % n
                b0, b1 = satuan(o[i]), satuan(o[i2])
                q = lambda A, NA, B2, NB, kk: tambah(m, np.array([A[i], A[i2], B2[i2], B2[i]]) * S, np.array([NA[0], NA[1], NB[1], NB[0]]) * S, [(0, 1, 2), (0, 2, 3)], kk)
                q(R1, (N1[i], N1[i2]), R2, (satuan(b0 + 0.25 * N0[i]), satuan(b1 + 0.25 * N0[i2])), k)
                if m.tk == 0:
                    w = m.warna
                    if hitam is not None:
                        m.warna = (12, 12, 12)
                    q(R2, (b0, b1), R3, (b0, b1), k if hitam is None else hitam)
                    if tutup_celah:
                        m.warna = (5, 5, 5)
                        q(R3, (N0[i], N0[i2]), R4, (N0[i], N0[i2]), 6)
                    m.warna = w


def sdf(m, f, lo, hi, sel, k, sisa=1.0):
    """Benda dari fungsi jarak f(P); titik dirapatkan ke permukaan, normal dari gradien. sisa < 1 menipiskan segitiga."""
    sel = sel * (1.0, 1.8, 3.5)[m.tk]
    lo, hi = np.asarray(lo, float) - 2 * sel, np.asarray(hi, float) + 2 * sel
    n = np.ceil((hi - lo) / sel).astype(int) + 1
    G = np.stack(np.meshgrid(*[lo[i] + sel * np.arange(n[i]) for i in range(3)], indexing="ij"), -1)
    S = f(G)
    V, F = jaring(S, lo, sel)
    if len(F) == 0:
        print("sdf kosong")
        return
    e = 0.0008
    grad = lambda P: np.stack([f(P + d) - f(P - d) for d in np.eye(3) * e], -1) / (2 * e)
    for _ in range(3):
        g = grad(V)
        V = V - np.clip(f(V) / np.maximum((g ** 2).sum(-1), 0.2), -sel * 0.6, sel * 0.6)[:, None] * g
    F = np.array(F)
    if sisa < 1:
        me = bpy.data.meshes.new("t")
        me.from_pydata(V.tolist(), [], F.tolist())
        ob = bpy.data.objects.new("t", me)
        bpy.context.scene.collection.objects.link(ob)
        md = ob.modifiers.new("d", "DECIMATE")
        md.ratio = sisa
        dg = bpy.context.evaluated_depsgraph_get()
        ev = ob.evaluated_get(dg).to_mesh()
        V = np.zeros(len(ev.vertices) * 3)
        ev.vertices.foreach_get("co", V)
        V = V.reshape(-1, 3)
        F = np.array([tuple(p.vertices) for p in ev.polygons if len(p.vertices) == 3])
        bpy.data.objects.remove(ob)
    N = grad(V)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    tambah(m, V, N, F, k)


# ---- fungsi jarak dasar ----
def pjg(q):
    return np.linalg.norm(q, axis=-1)


def kotak(P, c, h, r=0.02):
    q = np.abs(P - np.asarray(c, float)) - (np.asarray(h, float) - r)
    return pjg(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r


def putarx(P, c, a):
    """Titik dunia ke kerangka yang diputar a radian pada sumbu x di titik c (positif = puncak condong ke belakang)."""
    q = P - np.asarray(c, float)
    ca, sa = math.cos(a), math.sin(a)
    return np.stack([q[..., 0], q[..., 1] * ca - q[..., 2] * sa, q[..., 1] * sa + q[..., 2] * ca], -1)


def poligon(Q, T):
    """Jarak bertanda ke segi banyak T di bidang datar."""
    T = np.asarray(T, float)
    d = np.full(Q.shape[:-1], 1e9)
    s = np.ones(Q.shape[:-1])
    for i in range(len(T)):
        a, b = T[i], T[i - 1]
        e, w = b - a, Q - a
        t = np.clip((w @ e) / (e @ e), 0, 1)
        d = np.minimum(d, ((w - t[..., None] * e) ** 2).sum(-1))
        c1, c2, c3 = Q[..., 1] >= a[1], Q[..., 1] < b[1], e[0] * w[..., 1] > e[1] * w[..., 0]
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
