"""Alat bentuk untuk motor: tabung bernormal halus, badan putar ke arah bebas, bola lebur untuk sarung tangan, dan pemanggangan AO antar bagian.
Kerangka: +x kiri, +y atas, +z depan, meter. Dijalankan dengan python -I dari motor.py."""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kota"))
from benda import Benda, lin  # noqa

CAT, KROM, COR, POLES, HITAM, KARET, KULIT, KACA, DIAL, LAMPU, REM, BAN, CAKRAM, KAIN, SARUNG, JAKET = range(16)
WARNA = {CAT: (120, 16, 12), KROM: (205, 208, 212), COR: (150, 152, 154), POLES: (186, 188, 190), HITAM: (20, 20, 21), KARET: (22, 22, 22), KULIT: (94, 57, 34), KACA: (200, 210, 212),
         DIAL: (235, 232, 222), LAMPU: (240, 240, 236), REM: (170, 14, 10), BAN: (26, 26, 27), CAKRAM: (150, 150, 152), KAIN: (32, 44, 66), SARUNG: (112, 72, 42), JAKET: (52, 50, 44)}


def satuan(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-12)


def lengkung(T, n=24):
    """Kurva Catmull-Rom lewat titik T, jarak antar titik kira-kira rata."""
    T = np.asarray(T, float)
    Q = np.concatenate([[2 * T[0] - T[1]], T, [2 * T[-1] - T[-2]]])
    H = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1:i + 3]
        for t in np.linspace(0, 1, 16, endpoint=False):
            H.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    H = np.array(H + [T[-1]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(H[:, :3], axis=0), axis=1))])
    u = np.linspace(0, d[-1], n)
    return np.stack([np.interp(u, d, H[:, j]) for j in range(H.shape[1])], 1)


class Mo(Benda):
    def __init__(s, nama, tk):
        super().__init__(nama, True)
        s.tk = tk                                              # 0 dekat, 1 sedang, 2 jauh
        s.U_ = []
        s.uv = None

    def bahan(s, k, warna=None):
        s.warna = WARNA[k] if warna is None else warna
        return k

    def segi(s, P, k, N=None, uv=None):
        n0 = len(s.V)
        super().segi(P, k, N)
        n = len(s.V) - n0
        s.U_ += [tuple(q) for q in uv] if uv is not None else [(0.0, 0.0)] * n

    def n(s, a, kecil=5):
        return max(kecil, int(round(a * (1.0, 0.5, 0.25)[s.tk])))

    def ke(s, o, y, x=None):
        """Kerangka lokal: titik nol o, sumbu y lokal searah y."""
        y = satuan(y)
        x = np.array([1.0, 0, 0]) if x is None else np.asarray(x, float)
        if abs(np.dot(satuan(x), y)) > 0.95:
            x = np.array([0, 0, 1.0])
        x = satuan(x - y * np.dot(x, y))
        s.R, s.o = np.stack([x, y, np.cross(x, y)], 1), np.asarray(o, float)
        return s

    def kulit(s, P, k, putar=True, keras=40.0, tutup=(False, False), uv=None, balik=False):
        """Kisi cincin P (baris, titik, 3); putar = tiap baris tertutup. Normal halus kecuali di lipatan lebih tajam dari keras derajat (antar baris)."""
        P = np.asarray(P, float)
        if putar:
            P = np.concatenate([P, P[:, :1]], 1)
        if balik:
            P = P[:, ::-1]
        nb, nt = P.shape[:2]
        dt = np.zeros_like(P)
        dt[:, 1:-1] = P[:, 2:] - P[:, :-2]
        if putar:
            dt[:, 0] = dt[:, -1] = P[:, 1] - P[:, -2]
        else:
            dt[:, 0], dt[:, -1] = P[:, 1] - P[:, 0], P[:, -1] - P[:, -2]
        kecil = np.linalg.norm(dt, axis=2) < 1e-7
        if kecil.any():
            for j in range(nb):
                if kecil[j].all():
                    dt[j] = dt[j - 1] if j else dt[1]
        db = np.diff(P, axis=0)
        F = np.stack([np.cross(dt[j] + dt[j + 1], db[j]) for j in range(nb - 1)])
        F /= np.maximum(np.linalg.norm(F, axis=2, keepdims=True), 1e-12)
        c = math.cos(math.radians(keras))
        for j in range(nb - 1):
            a, b = F[j], F[j]
            if j > 0:
                a = np.where((F[j] * F[j - 1]).sum(1, keepdims=True) > c, F[j] + F[j - 1], F[j])
            if j < nb - 2:
                b = np.where((F[j] * F[j + 1]).sum(1, keepdims=True) > c, F[j] + F[j + 1], F[j])
            for i in range(nt - 1):
                q = np.array([P[j, i], P[j, i + 1], P[j + 1, i + 1], P[j + 1, i]])
                nn = np.array([a[i], a[i + 1], b[i + 1], b[i]])
                nn = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12)
                u = None if uv is None else [uv(j, i), uv(j, i + 1), uv(j + 1, i + 1), uv(j + 1, i)]
                if np.linalg.norm(q[0] - q[1]) < 1e-7:
                    q, nn, u = q[1:], nn[1:], None if u is None else u[1:]
                elif np.linalg.norm(q[2] - q[3]) < 1e-7:
                    q, nn, u = q[:3], nn[:3], None if u is None else u[:3]
                if np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) < 1e-13:
                    continue
                s.segi(q, k, nn, u)
        for e, ya in ((0, tutup[0]), (-1, tutup[1])):
            if ya:
                r = P[e][:-1] if putar else P[e]
                s.segi(r[::-1] if e == 0 else r, k)

    def putar(s, prof, k, n=32, o=None, y=None, uv=None):
        """Badan putar pada sumbu y lokal; prof = [(jari, tinggi)] urut bawah ke atas."""
        simpan = s.R, s.o
        if o is not None:
            s.ke(o, y)
        prof = np.asarray(prof, float)
        if s.tk == 2 and len(prof) > 6:
            prof = np.concatenate([prof[:1], prof[1:-1][::3], prof[-1:]])
        a = -np.linspace(0, 2 * np.pi, s.n(n, 6), endpoint=False)
        s.kulit(np.stack([prof[:, :1] * np.cos(a), np.repeat(prof[:, 1:], len(a), 1), prof[:, :1] * np.sin(a)], -1), k, keras=35.0, uv=uv)
        s.R, s.o = simpan

    def pipa(s, J, r, k, n=16, tutup=True, titik=None):
        """Pipa mengikuti kurva lewat J; r tunggal atau per titik J."""
        J = np.asarray(J, float)
        r = np.broadcast_to(np.asarray(r, float), (len(J),))
        if len(J) > 2:
            Q = lengkung(np.concatenate([J, r[:, None]], 1), s.n(titik or 6 * len(J), 4))
            J, r = Q[:, :3], Q[:, 3]
        T = np.gradient(J, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        u = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0])
        a = np.linspace(0, 2 * np.pi, s.n(n, 4), endpoint=False)
        P = []
        for i in range(len(J)):
            b = satuan(np.cross(u, T[i]))
            u = np.cross(T[i], b)
            P.append(J[i] + r[i] * (np.cos(a)[:, None] * b + np.sin(a)[:, None] * u))
        s.kulit(P, k, keras=60.0, tutup=(tutup, tutup))

    def batang(s, p, q, r, k, n=10):
        s.pipa([p, q], r, k, n)

    def pelat(s, w, d, y0, y1, k, e=5.0, serong=0.0015, n=40, geser=(0, 0)):
        """Pelat bersudut bulat (superelips) di bidang xz lokal, setebal y0..y1."""
        a = -np.linspace(0, 2 * np.pi, s.n(n, 10), endpoint=False)
        f = lambda c: np.sign(c) * np.abs(c) ** (2 / e)
        b = min(serong, (y1 - y0) * 0.45)
        rr = [(b, y0), (0, y0 + b), (0, y1 - b), (b, y1)] if s.tk == 0 else [(0, y0), (0, y1)]
        P = [np.stack([(w / 2 - q) * f(np.cos(a)) + geser[0], np.full(len(a), y), (d / 2 - q) * f(np.sin(a)) + geser[1]], -1) for q, y in rr]
        s.kulit(P, k, keras=30.0, tutup=(True, True))

    def balok(s, x0, x1, y0, y1, z0, z1, k, b=0.003):
        s.rinci = s.tk < 2
        super().kotak(x0, x1, y0, y1, z0, z1, k, b, "")
        s.rinci = True

    def baut(s, o, y, r=0.005, k=KROM, t=0.004):
        if s.tk:
            return
        s.putar([(r * 1.5, 0), (r * 1.5, t * 0.3), (r, t * 0.3), (r, t), (r * 0.55, t), (r * 0.5, t * 0.5), (0.0, t * 0.5)], k, 12, o, y)

    def lebur(s, E, k, sel=0.004, halus=0):
        """Bola lebur: E = [(titik, jari)], jadi satu permukaan mulus."""
        sel = sel * (1.0, 1.9, 3.6)[s.tk]
        D = np.array([p for p, _ in E], float)
        R = np.array([r for _, r in E], float)
        lo, hi = (D - R[:, None]).min(0) - 3 * sel, (D + R[:, None]).max(0) + 3 * sel
        n = np.ceil((hi - lo) / sel).astype(int) + 1
        G = np.stack(np.meshgrid(*[lo[i] + sel * np.arange(n[i]) for i in range(3)], indexing="ij"), -1)
        kk = 0.0035                                                  # gabungan jarak halus
        S = np.zeros(G.shape[:3])
        for p, r in E:
            S += np.exp(-(np.linalg.norm(G - p, axis=3) - r) / kk)
        S = -kk * np.log(S + 1e-300)
        V, F = jaring(S, lo, sel)
        g = np.stack(np.gradient(S, sel), -1)
        q = np.clip(np.round((V - lo) / sel).astype(int), 0, n - 1)
        N = g[q[:, 0], q[:, 1], q[:, 2]]
        for _ in range(2):                                            # rapatkan titik ke permukaan nol lalu haluskan normal
            N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        c = lin(s.warna)
        o = len(s.V)
        V, N = V @ s.R.T + s.o, N @ s.R.T
        s.V += list(V)
        s.N += list(N)
        s.K += [k] * len(V)
        s.W_ += [c] * len(V)
        s.U_ += [(0.0, 0.0)] * len(V)
        s.F += [tuple(o + i for i in f) for f in F]


def jaring(S, lo, h):
    """Permukaan S = 0 dengan cara surface nets: satu titik per sel yang dilewati permukaan."""
    n = np.array(S.shape)
    neg = S < 0
    jml = np.zeros(n - 1)
    pos = np.zeros((*(n - 1), 3))
    sud = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    ambil = lambda A, q: A[q[0]:n[0] - 1 + q[0], q[1]:n[1] - 1 + q[1], q[2]:n[2] - 1 + q[2]]
    for a in sud:
        for ax in range(3):
            if a[ax]:
                continue
            b = tuple(1 if i == ax else a[i] for i in range(3))
            sa, sb = ambil(S, a), ambil(S, b)
            c = (sa < 0) != (sb < 0)
            t = np.where(c, sa / np.where(sa == sb, 1, sa - sb), 0)
            for i in range(3):
                pos[..., i] += c * (a[i] + (t if i == ax else 0))
            jml += c
    ada = jml > 0
    no = -np.ones(n - 1, int)
    no[ada] = np.arange(ada.sum())
    I = np.argwhere(ada)
    V = lo + h * (I + pos[ada] / jml[ada][:, None])
    F = []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3
        d = np.eye(3, dtype=int)
        A = neg[tuple(slice(0, n[i] - 1) if i == ax else slice(1, n[i] - 1) for i in range(3))]
        B = neg[tuple(slice(1, n[i]) if i == ax else slice(1, n[i] - 1) for i in range(3))]
        for q in np.argwhere(A != B):
            c = q + np.array([0 if i == ax else 1 for i in range(3)])
            r = [no[tuple(c - d[u] - d[v])], no[tuple(c - d[v])], no[tuple(c)], no[tuple(c - d[u])]]
            if min(r) < 0:
                continue
            if not A[tuple(q)]:
                r = r[::-1]
            F += [(r[0], r[1], r[2]), (r[0], r[2], r[3])]
    return V, F


def bl(P):
    P = np.asarray(P, float)
    return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1)


def simpan(folder, nama, bagian, titik):
    """bagian = [(nama, tingkat, Mo, pusat)]; AO dihitung dengan bagian setingkat sebagai penghalang; titik = Empty untuk Godot."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = bpy.data.materials.new("M_" + nama)
    halang = {}
    for tk in sorted({b[1] for b in bagian}):
        V, F, o = [], [], 0
        for n, t, m, c in bagian:
            if t == tk and not n.startswith(("tangan", "lengan", "kaki", "kaca", "orang")):
                V += [tuple(v) for v in m.V]
                F += [tuple(int(i) + o for i in f) for f in m.F]
                o = len(V)
        V += [(-9, 0, 9), (9, 0, 9), (9, 0, -9), (-9, 0, -9)]
        F += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        halang[tk] = BVHTree.FromPolygons(V, F)
        for n, t, m, c in bagian:                                # bagian tubuh menaungi dirinya sendiri; lengan bergerak, jadi tanpa motor
            if t == tk and n.startswith(("tangan", "lengan", "kaki")):
                k = 0 if n.startswith("lengan") else len(V)
                halang[n, tk] = BVHTree.FromPolygons(V[:k] + [tuple(v) for v in m.V], (F if k else []) + [tuple(int(i) + k for i in f) for f in m.F])
    rng = np.random.default_rng(5)
    D = rng.normal(size=(36, 3))
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    th = np.linspace(0.1, math.pi - 0.1, 8)
    G = np.concatenate([np.stack([np.cos(th), np.sin(th), 0 * th], 1), np.stack([0 * th, np.sin(th), np.cos(th)], 1)])
    for n, tk, m, c in bagian:
        V, N, F, K = np.array(m.V), np.array(m.N), np.array(m.F), np.array(m.K)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        # titik kembar (letak, normal, warna, bahan, uv sama) disatukan
        Q = np.concatenate([np.round(V * 2e4), np.round(N * 600), np.round(np.array(m.W_) * 500), K[:, None], np.round(np.array(m.U_) * 4000)], 1).astype(np.int64)
        _, satu, balik = np.unique(Q, axis=0, return_index=True, return_inverse=True)
        balik = balik.ravel()
        V, N, K, F = V[satu], N[satu], K[satu], balik[F]
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        F = F[np.sort(np.unique(np.sort(F, 1), axis=0, return_index=True)[1])]           # segitiga rangkap dibuang
        W, U2 = np.array(m.W_)[satu], np.array(m.U_)[satu]
        kunci, H = {}, np.zeros((len(V), 2))
        bv = halang.get((n, tk), halang[tk])
        for i in range(len(V)):
            kk = (*(V[i] * (250, 160, 60)[tk]).round().astype(int), *(N[i] * 2).round().astype(int))
            h = kunci.get(kk)
            if h is None:
                nn = N[i] / max(np.linalg.norm(N[i]), 1e-9)
                p = Vector(V[i] + nn * 0.0025)
                d = D * np.where(D @ nn < 0, -1, 1)[:, None]
                w = d @ nn
                ao = sum(a for q, a in zip(d, w) if bv.ray_cast(p, q, 0.7)[0] is None) / w.sum()
                x = G @ nn + 0.1
                ada = [(q, a) for q, a in zip(G, x) if a > 0.1]
                bk = sum(a for q, a in ada if bv.ray_cast(p, q, 2.0)[0] is None) / max(sum(a for q, a in ada), 1e-6) if ada else 0.0
                h = kunci[kk] = (min(ao * 1.12, 1), bk)
            H[i] = h
        me = bpy.data.meshes.new(f"{n}_LOD{tk}")
        me.from_pydata(bl(V - c).tolist(), [], F.tolist())
        a = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([np.sqrt(W), K[:, None] * 16 / 255.0], 1).astype(np.float32).ravel())
        for nu, U in (("AO", H), ("Rinci", U2)):
            q = U[F.ravel()].copy()
            q[:, 1] = 1 - q[:, 1]
            me.uv_layers.new(name=nu).data.foreach_set("uv", q.astype(np.float32).ravel())
        me.update()
        me.normals_split_custom_set_from_vertices(bl(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)).astype(np.float32))
        ob = bpy.data.objects.new(f"SM_{n}_LOD{tk}", me)
        ob.location = bl(c)
        bpy.context.scene.collection.objects.link(ob)
        me.materials.append(M)
        print(n, tk, len(F), len(V), flush=True)
    for n, p in titik.items():
        e = bpy.data.objects.new("T_" + n, None)
        e.location = bl(p)
        bpy.context.scene.collection.objects.link(e)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, nama + ".blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, nama + ".glb"), export_format="GLB", export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)
