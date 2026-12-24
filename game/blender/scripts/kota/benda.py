"""Alat susun benda kecil (perabot jalan, mobil): balok serong, benda putar, pipa, dan AO per titik.

COLOR = (warna cat linear, bahan x 16 / 255), UV = (AO, keterbukaan ke atas). Dipakai shaders/perabot.gdshader.
"""
import math

import bpy  # noqa: harus sebelum mathutils
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from modul import Modul, bl

CAT, BAJA, TUANG, KAYU, BETON, KARET, KACA, NYALA, KAIN, KROM, CATMOBIL, GRANIT = range(12)


def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


class Benda(Modul):
    def __init__(s, nama, rinci=True):
        super().__init__(nama, 1, 1, None, rinci)
        s.W_ = []
        s.warna, s.R, s.o = (200, 200, 200), np.eye(3), np.zeros(3)

    def segi(s, P, k, N=None):
        n0 = len(s.V)
        super().segi(P, k, N)
        for i in range(n0, len(s.V)):
            s.V[i] = s.R @ s.V[i] + s.o
            s.N[i] = s.R @ s.N[i]
        s.W_ += [lin(s.warna)] * (len(s.V) - n0)

    def di(s, o=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0):
        cy, sy, cp, sp, cr, sr = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
        Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
        X = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
        Z = np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
        s.R, s.o = Y @ X @ Z, np.asarray(o, float)
        return s

    def grid(s, P, k, N=None, halus=True, balik=False):
        """Petak titik (v, u, 3); muka depan = du x dv."""
        P = np.asarray(P, float)
        if balik:
            P = P[:, ::-1]
            N = None if N is None else np.asarray(N)[:, ::-1]
        if N is None and halus:
            N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
            N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
        for j in range(P.shape[0] - 1):
            for i in range(P.shape[1] - 1):
                q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                p = np.array([P[a] for a in q])
                if np.linalg.norm(np.cross(p[2] - p[0], p[3] - p[1])) < 1e-10:
                    continue
                s.segi(p, k, None if N is None else np.array([N[a] for a in q]))

    def bubut(s, prof, k, n=20, c=(0, 0, 0), sumbu="y", sisi=False):
        """Benda putar, prof = [(jari, tinggi)] dari bawah ke atas. sisi = muka datar (segi n)."""
        if not s.rinci:
            n = max(6, n // 3)
            if len(prof) > 5:
                prof = [prof[0]] + prof[1:-1][::max(1, (len(prof) - 2) // 3 + 1)] + [prof[-1]]
        prof = np.asarray(prof, float)
        a = np.linspace(0, 2 * np.pi, n + 1)
        P = np.stack([prof[:, :1] * np.cos(-a), np.broadcast_to(prof[:, 1:], (len(prof), n + 1)), prof[:, :1] * np.sin(-a)], -1)
        d = np.diff(prof, axis=0)
        fn = np.stack([d[:, 1], -d[:, 0]], 1)
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
        if sumbu == "z":
            f = lambda q: np.stack([q[..., 0], -q[..., 2], q[..., 1]], -1)
        elif sumbu == "x":
            f = lambda q: np.stack([q[..., 1], -q[..., 0], q[..., 2]], -1)
        else:
            f = lambda q: q
        for j in range(len(prof) - 1):                       # normal halus antar ruas yang sudutnya < 40 derajat
            na = fn[j] if j == 0 or fn[j] @ fn[j - 1] < 0.77 else fn[j] + fn[j - 1]
            nb = fn[j] if j == len(fn) - 1 or fn[j] @ fn[j + 1] < 0.77 else fn[j] + fn[j + 1]
            na, nb = na / np.linalg.norm(na), nb / np.linalg.norm(nb)
            aa = a if not sisi else None
            NN = np.stack([np.stack([w[0] * np.cos(-a), 0 * a + w[1], w[0] * np.sin(-a)], -1) for w in (na, nb)])
            s.grid(f(P[j:j + 2]) + np.asarray(c, float), k, None if sisi else f(NN), halus=not sisi)

    def pipa(s, J, r, k, n=8, tutup=True):
        J = np.asarray(J, float)
        if not s.rinci:
            n = max(4, n // 2)
        T = np.gradient(J, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        u = np.array([0, 1.0, 0]) if abs(T[0][1]) < 0.9 else np.array([1.0, 0, 0])
        r = np.broadcast_to(np.asarray(r, float), (len(J),))
        a = np.linspace(0, 2 * np.pi, n + 1)
        P, N = [], []
        for i in range(len(J)):
            b = np.cross(u, T[i])
            b /= np.linalg.norm(b)
            u = np.cross(T[i], b)
            d = np.cos(a)[:, None] * b + np.sin(a)[:, None] * u
            P.append(J[i] + r[i] * d)
            N.append(d)
        P, N = np.array(P), np.array(N)
        s.grid(P, k, N)
        if tutup:
            for i, sg in ((0, -1), (-1, 1)):
                q = P[i][:-1]
                s.segi(q if sg > 0 else q[::-1], k, T[i] * sg)

    def batang(s, p, q, r, k, n=6):
        s.pipa([p, q], r, k, n)


def panggang(m, nr=64, tanah=True):
    V, N, F = np.array(m.V), np.array(m.N), np.array(m.F)
    VV, FF = V, F
    if tanah:
        o = len(V)
        VV = np.concatenate([V, [(-30, 0, 30), (30, 0, 30), (30, 0, -30), (-30, 0, -30)]])
        FF = np.concatenate([F, [(o, o + 1, o + 2), (o, o + 2, o + 3)]])
    bv = BVHTree.FromPolygons([tuple(p) for p in VV], [tuple(int(i) for i in f) for f in FF])
    rng = np.random.default_rng(5)
    D = rng.normal(size=(nr, 3))
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    th = np.linspace(0.05, math.pi - 0.05, 14)
    G = np.concatenate([np.stack([np.cos(th), np.sin(th), 0 * th], 1), np.stack([0 * th, np.sin(th), np.cos(th)], 1)])
    S = V                                                      # titik cuplik; m.geser (meter) menariknya ke tengah muka supaya sudut yang tertanam di balok lain tidak hitam
    gs = getattr(m, "geser", 0.0)
    if gs > 0:
        C, nc = np.zeros_like(V), np.zeros(len(V))
        for k in range(3):
            np.add.at(C, F[:, k], V[F].mean(1))
            np.add.at(nc, F[:, k], 1)
        d = C / np.maximum(nc, 1)[:, None] - V
        j = np.linalg.norm(d, axis=1, keepdims=True)
        S = V + d * np.minimum(gs / np.maximum(j, 1e-9), 0.6)
    if getattr(m, "gali", True):                              # titik yang tertanam di benda lain (sinarnya kena sisi dalam) dicuplik dari tengah segitiganya
        arah = [Vector(q) for q in D[:14]]
        def tertanam(p, n):
            q0 = Vector(p + n * 0.004)
            dlm = 0
            for q in arah:
                if q @ Vector(n) < 0:
                    q = -q
                h = bv.ray_cast(q0, q, 60.0)
                dlm += h[0] is not None and h[1] @ q > 0
            return dlm >= 5
        S, buta = S.copy(), np.zeros(len(V), bool)
        for f in F:
            c = V[f].mean(0)
            for i in f:
                if tertanam(S[i], N[i]):
                    for t in (0.25, 0.5, 0.8, 1.0):
                        p = V[i] + (c - V[i]) * t
                        if not tertanam(p, N[i]):
                            S[i] = p
                            break
                    else:
                        buta[i] = True
    kunci, hasil = {}, np.zeros((len(V), 2))
    for i in range(len(V)):
        kk = (tuple(np.round(S[i], 3)), tuple(np.round(N[i], 1)))
        if kk not in kunci:
            n = N[i] / max(np.linalg.norm(N[i]), 1e-9)
            p = Vector(S[i] + n * 0.004)
            d = D * np.where(D @ n < 0, -1, 1)[:, None]
            w = d @ n
            ao = sum(c for q, c in zip(d, w) if bv.ray_cast(p, Vector(q), 2.5)[0] is None) / w.sum()
            c = G @ n
            ada = [(q, x + 0.1) for q, x in zip(G, c) if x > 0]
            bk = sum(x for q, x in ada if bv.ray_cast(p, Vector(q), 6.0)[0] is None) / max(sum(x for q, x in ada), 1e-6) if ada else 0.0
            kunci[kk] = (max(min(ao * 1.15, 1), getattr(m, "ao_min", 0.0)), bk)
        hasil[i] = kunci[kk]
    if getattr(m, "gali", True):                               # yang tetap tertutup (di balik bingkai jendela) ikut tetangganya yang terlihat
        jml, n = np.zeros((len(V), 2)), np.zeros(len(V))
        for f in F:
            lihat = [i for i in f if not buta[i]]
            for i in f:
                if buta[i] and lihat:
                    jml[i] += hasil[lihat].sum(0)
                    n[i] += len(lihat)
        hasil[n > 0] = jml[n > 0] / n[n > 0][:, None]
    return hasil


def jadikan(m, nama, mat, nr=64):
    V, N, F, K = np.array(m.V), np.array(m.N), np.array(m.F), np.array(m.K)
    H = panggang(m, nr)
    me = bpy.data.meshes.new(nama)
    me.from_pydata(bl(V).tolist(), [], F.tolist())
    a = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([np.sqrt(np.array(m.W_)), K[:, None] * 16 / 255.0], 1).astype(np.float32).ravel())   # akar supaya 8 bit cukup halus
    u = me.uv_layers.new(name="AO")
    q = H[F.ravel()].copy()
    q[:, 1] = 1 - q[:, 1]
    u.data.foreach_set("uv", q.astype(np.float32).ravel())
    me.update()
    me.normals_split_custom_set_from_vertices(bl(N).astype(np.float32))
    ob = bpy.data.objects.new(nama, me)
    bpy.context.scene.collection.objects.link(ob)
    me.materials.append(mat)
    return ob, len(F)


def simpan(folder, nama, daftar, nr=64, lod=2):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    M = bpy.data.materials.new("M_" + nama)
    import os
    for f in daftar:
        tri = []
        for l in range(lod):
            m = f(l == 0) if lod == 2 else f(l)
            tri.append(jadikan(m, f"SM_{m.nama}_LOD{l}", M, nr if l == 0 else nr // 2)[1])
        print(m.nama, tri, flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, nama + ".blend"), compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(folder, nama + ".glb"), export_format="GLB", export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)
