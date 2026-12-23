"""Bangun satu jenis pohon: ranting berdaun ukuran asli, pohon dari ribuan ranting, kartu ranting dan kartu dahan hasil panggang, dan gambar jauh segala arah.

python -I bangun.py <folder daun (hasil daun.py)> <folder hasil> <jenis>

<jenis>.bin           gzip: panjang kepala (u32), kepala JSON, larik (lihat `tulis`)
<jenis>_warna.png     lembar 2048 x 2048: atas helai daun, bawah 4 kartu ranting lalu 4 kartu dahan (RGB warna, A tembus)
<jenis>_rinci.png     RG normal, B tembus cahaya, A keterbukaan
<jenis>_jauh_*.png    1024 x 1024: 8 x 8 arah pandang setengah bola (hemi-oktahedral), warna dan normal ruang pohon (A = keterbukaan)
"""
import gzip
import json
import math
import os
import struct
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.cluster.vq import kmeans2

import ranting as RT
from daun import SEL
from kulit import WARNA_KULIT, LAPIS
from ranting import satuan
from tumbuh import Pohon, terbuka

DAUN, KELUAR, J = sys.argv[1:4]
D0 = RT.dasar(J)                                                 # nama jenis tanpa akhiran pohon hutan
KERJA = os.path.join(DAUN, "_r")
os.makedirs(KERJA, exist_ok=True)
t0 = time.time()
jam = lambda s: print("%s: %s %.0f s" % (J, s, time.time() - t0), flush=True)
lin = lambda c: np.where(np.asarray(c, float) / 255 < 0.04045, np.asarray(c, float) / 255 / 12.92, ((np.asarray(c, float) / 255 + 0.055) / 1.055) ** 2.4)
KAYU = RT.KAYU.get(D0, (108, 90, 72))
SISI = 512


# ---------- panggang lewat Blender ----------
def siap():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = "CYCLES"
    S.cycles.transparent_max_bounces = 64
    S.cycles.max_bounces = 2
    S.cycles.pixel_filter_type = "BOX"
    S.cycles.use_denoising = False
    S.render.use_persistent_data = True
    S.render.film_transparent = True
    S.view_settings.view_transform = "Raw"
    S.render.image_settings.file_format = "PNG"
    S.render.image_settings.color_mode = "RGBA"
    S.render.image_settings.color_depth = "16"
    cam = bpy.data.objects.new("K", bpy.data.cameras.new("K"))
    cam.data.type = "ORTHO"
    cam.data.clip_end = 400
    cam.location = (0, 0, 200)
    S.collection.objects.link(cam)
    S.camera = cam
    return S


def bahan(warna, rinci, pakai_ao=True):
    """Bahan pancar tiga keluaran: 0 warna, 1 normal (ruang benda asal), 2 (tembus, keterbukaan)."""
    m = bpy.data.materials.new("M")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    nw, L = lambda k: t.nodes.new(k), t.links.new
    at = {}
    for k in ("T", "B", "N", "K"):
        at[k] = nw("ShaderNodeAttribute")
        at[k].attribute_name = k
    uv = nw("ShaderNodeUVMap")
    uv.uv_map = "UV"
    tx = [nw("ShaderNodeTexImage") for _ in range(2)]
    for x, f in zip(tx, (warna, rinci)):
        x.image = bpy.data.images.load(f)
        x.extension = "CLIP"
        L(uv.outputs[0], x.inputs[0])
    tx[1].image.colorspace_settings.name = "Non-Color"
    k = nw("ShaderNodeSeparateXYZ")
    L(at["K"].outputs[1], k.inputs[0])                           # K = (daun, keterbukaan, 0)

    def mat(op, a, b, sk=False):
        n = nw("ShaderNodeMath")
        n.operation = op
        for i, x in enumerate((a, b)):
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            elif x is not None:
                L(x, n.inputs[i])
        return n.outputs[0]

    def vek(op, a, b):
        n = nw("ShaderNodeVectorMath")
        n.operation = op
        L(a, n.inputs[0])
        if op == "SCALE":
            L(b, n.inputs["Scale"])
        elif isinstance(b, tuple):
            n.inputs[1].default_value = b
        elif b is not None:
            L(b, n.inputs[1])
        return n.outputs[0]

    def campur(f, a, b):
        n = nw("ShaderNodeMix")
        n.data_type = "RGBA"
        L(f, n.inputs["Factor"])
        for i, x in ((6, a), (7, b)):
            if isinstance(x, tuple):
                n.inputs[i].default_value = (*x, 1)
            else:
                L(x, n.inputs[i])
        return n.outputs[2]
    gm = nw("ShaderNodeNewGeometry")
    bk = gm.outputs["Backfacing"]
    d = SEL[D0]
    bw = lin(d["bawah"]) / lin(d["atas"])
    n = nw("ShaderNodeVectorMath")
    n.operation = "MULTIPLY"
    L(tx[0].outputs[0], n.inputs[0])
    n.inputs[1].default_value = tuple(np.clip(bw, 0.6, 3.0))
    c = campur(k.outputs[0], tuple(lin(KAYU)), campur(bk, tx[0].outputs[0], n.outputs[0]))
    ck = nw("ShaderNodeAttribute")
    ck.attribute_name = "C"
    # kulit pohon berwarna sendiri: C > 0 menandai batang pohon (bukan tangkai ranting)
    pj = nw("ShaderNodeVectorMath")
    pj.operation = "LENGTH"
    L(ck.outputs[1], pj.inputs[0])
    c = campur(mat("GREATER_THAN", pj.outputs[1], 0.001), c, ck.outputs[0])
    s = nw("ShaderNodeSeparateColor")
    L(tx[1].outputs[0], s.inputs[0])
    nx, ny = mat("SUBTRACT", mat("MULTIPLY", s.outputs[0], 2.0), 1.0), mat("SUBTRACT", mat("MULTIPLY", s.outputs[1], 2.0), 1.0)
    nz = mat("SQRT", mat("MAXIMUM", mat("SUBTRACT", 1.0, mat("ADD", mat("MULTIPLY", nx, nx), mat("MULTIPLY", ny, ny))), 0.05), None)
    v = vek("ADD", vek("ADD", vek("SCALE", at["T"].outputs[1], mat("MULTIPLY", nx, k.outputs[0])), vek("SCALE", at["B"].outputs[1], mat("MULTIPLY", ny, k.outputs[0]))), vek("SCALE", at["N"].outputs[1], nz))
    v = vek("ADD", vek("SCALE", vek("NORMALIZE", v, None), _nilai(t, 0.5)), (0.5, 0.5, 0.5))
    ao = nw("ShaderNodeAmbientOcclusion")
    ao.samples = 1
    ao.inputs["Distance"].default_value = 0.16
    g = nw("ShaderNodeCombineXYZ")
    L(mat("MULTIPLY", s.outputs[2], k.outputs[0]), g.inputs[0])
    L(mat("MULTIPLY", ao.outputs[1] if pakai_ao else 1.0, k.outputs[1]), g.inputs[1])
    al = mat("MAXIMUM", mat("SUBTRACT", 1.0, k.outputs[0]), mat("GREATER_THAN", tx[0].outputs[1], 0.45))
    em, tr, mx, out = nw("ShaderNodeEmission"), nw("ShaderNodeBsdfTransparent"), nw("ShaderNodeMixShader"), nw("ShaderNodeOutputMaterial")
    L(al, mx.inputs[0]), L(tr.outputs[0], mx.inputs[1]), L(em.outputs[0], mx.inputs[2]), L(mx.outputs[0], out.inputs[0])
    return m, em, (c, v, g.outputs[0])


def _nilai(t, x):
    n = t.nodes.new("ShaderNodeValue")
    n.outputs[0].default_value = x
    return n.outputs[0]


def jala_bpy(nama, V, F, U, at, m):
    me = bpy.data.meshes.new(nama)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", np.asarray(V, np.float32).ravel())
    me.loops.add(len(F) * 3)
    me.loops.foreach_set("vertex_index", np.asarray(F, np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 3)
    me.polygons.foreach_set("loop_total", np.full(len(F), 3, np.int32))
    l = me.uv_layers.new(name="UV")
    q = np.asarray(U)[np.asarray(F).ravel()].copy()
    q[:, 1] = 1 - q[:, 1]
    l.data.foreach_set("uv", q.astype(np.float32).ravel())
    for k, v in at.items():
        a = me.attributes.new(k, "FLOAT_VECTOR", "POINT")
        a.data.foreach_set("vector", np.asarray(v, np.float32).ravel())
    me.update()
    me.materials.append(m)
    return me


def rekam(S, em, keluaran, w, h, skala, spp):
    """Potret ketiga keluaran; hasil larik float (h, w, 4) belum dibagi tembus."""
    S.cycles.samples = spp
    S.render.resolution_x, S.render.resolution_y = w, h
    S.camera.data.ortho_scale = skala
    out = []
    t = em.id_data
    for i, x in enumerate(keluaran):
        for l in list(em.inputs[0].links):
            t.links.remove(l)
        t.links.new(x, em.inputs[0])
        S.render.filepath = os.path.join(KERJA, "%s_%d.png" % (J, i))
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(S.render.filepath)
        im.colorspace_settings.name = "Non-Color"
        q = np.empty(w * h * 4, np.float32)
        im.pixels.foreach_get(q)
        bpy.data.images.remove(im)
        out.append(q.reshape(h, w, 4)[::-1])
    return out


def rapikan(G, sel, balik):
    """Bagi tembus, isi warna ke luar tepi per sel, dan ubah ke gambar 8 bit."""
    a = G[0][..., 3]
    ks = [g[..., :3] / np.maximum(g[..., 3:], 0.02) for g in G]
    H_, W_ = a.shape
    for y in range(0, H_, sel):
        for x in range(0, W_, sel):
            t = np.s_[y:y + sel, x:x + sel]
            m = a[t] > 0.35
            if not m.any():
                continue
            i = nd.distance_transform_edt(~m, return_distances=False, return_indices=True)
            for q in ks:
                q[t] = q[t][tuple(i)]
    n = ks[1] * 2 - 1
    if balik:
        n = np.where(n[..., 2:] < 0, -n, n)
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    c = ks[0]
    c = np.where(c < 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
    return a, c, n, ks[2]


q8 = lambda z: (np.clip(z, 0, 1) * 255 + 0.5).astype(np.uint8)

# ---------- ranting, dahan contoh, dan lembar kartu ----------
h = RT.Helai(DAUN, D0)
rt = [RT.ranting(J, h, v) for v in (0, 1)]
p = Pohon(J)
ao = terbuka(p)
TP = p.tempat
O = np.array([t[0] for t in TP])
EY = np.array([t[1] for t in TP])
EZ = np.array([t[2] for t in TP])
EX = np.cross(EY, EZ)
SK = np.array([t[3] for t in TP])
VR = np.array([t[4] for t in TP])
Bs = np.stack([EX, EY, EZ], -1)                                  # kolom = sumbu ranting di ruang pohon
pusat = np.array([0, p.y0 + 0.36 * p.T, 0])
luar = satuan((O + EY * 0.15 - pusat) / [p.W, p.T * 0.62, p.W])
luar = satuan(luar + [0, 0.12, 0])
jam("tumbuh, %d ranting, %d daun" % (len(TP), sum((rt[v][4][:, 0] > 0.5).sum() for v in VR) // 15))


# kelompok dahan untuk jarak menengah
ng = int(np.clip(len(TP) // 8, 40, 520))
np.random.seed(5)
Cg, lb = kmeans2(O + EY * RT.R[J]["L"] * 0.4, ng, minit="++", seed=5)
klp = [np.where(lb == i)[0] for i in range(ng)]
klp = [k for k in klp if len(k) > 1]
kr = []
for k in klp:
    asal = (O[k] + EY[k] * RT.R[J]["L"] * 0.4 * SK[k][:, None]).mean(0)
    ez = satuan(EZ[k].mean(0) * 0.6 + luar[k].mean(0) * 0.7)
    ey = EY[k].mean(0) + luar[k].mean(0) * 0.3
    ey = satuan(ey - ez * (ey @ ez))
    kr.append((asal, np.stack([np.cross(ey, ez), ey, ez], -1)))


def dahan(v):
    """Dahan contoh untuk kartu jarak menengah: poros melengkung dengan ranting selang-seling, padat seperti ujung dahan sungguhan."""
    g = np.random.default_rng(31 + v)
    Lr = RT.R[J]["L"]
    ju = p.c.get("juntai")
    jarang = D0 in ("elm", "birch", "beech", "aspen", "poplar", "bunga", "blacklocust", "honeylocust")      # ranting berdaun kecil: lebih rapat
    n = 15 if ju else (20 if jarang else 12) if Lr < 0.5 else 11
    Ld = Lr * (1.6 if ju else (0.17 if jarang else 0.28) * n if Lr < 0.5 else 2.4)
    m = RT.Jala()
    t = np.linspace(0, 1, 9)
    U = np.stack([g.normal(0, 0.06) * Ld * t ** 2, t * Ld, -0.10 * Ld * t ** 2], 1)
    RT.batang(m, U if not ju else U * [1, 0.2, 1], 0.012 if not ju else 0.003, 0.004 if not ju else 0.002, 5)
    out = [[x] for x in m.d()]
    k = len(out[0][0])
    for i in range(n + 1):
        f = 0.12 + 0.88 * i / n
        o = np.array([np.interp(f, t, U[:, q]) for q in range(3)])
        sg = 0 if i == n else (1 if i % 2 else -1)
        ey = satuan([sg * g.uniform(0.35, 1.1), 0.75, g.normal(0, 0.55)])
        if ju:
            ey = satuan([g.normal(0, 0.10), 1.0, g.normal(0, 0.10)])
            o = np.array([g.uniform(-0.75, 0.75) * Lr, g.uniform(0, 1.0) * Lr, g.uniform(-0.55, 0.55) * Lr])
        ez = satuan(np.array([0, 0, 1.0]) + g.normal(0, 0.25, 3))
        ez = satuan(ez - ey * (ez @ ey))
        M = np.stack([np.cross(ey, ez), ey, ez], -1)
        V, N, T, U_, K, F = rt[i % 2]
        for q, x in enumerate((V @ M.T + o, N @ M.T, T @ M.T, U_, K, F + k)):
            out[q].append(x)
        k += len(V)
    out = [np.concatenate(x) for x in out]
    out[0] = out[0] - (out[0].min(0) + out[0].max(0)) / 2
    return out


benda = [rt[0], rt[1], dahan(0), dahan(1)]
BB = []
kum = [[] for _ in range(6)]
nv = 0
for b, (V, N, T, U, K, F) in enumerate(benda):
    lo, hi = V.min(0), V.max(0)
    pad = (hi - lo) * 0.01 + 0.002
    lo, hi = lo - pad, hi + pad
    BB.append((lo.tolist(), hi.tolist()))
    for sd in (0, 1):                                            # 0 dari atas (kanan x, atas y), 1 dari samping (kanan z, atas y)
        ax = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]]) if sd == 0 else np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
        q = V @ ax.T
        a, z = lo @ ax.T, hi @ ax.T
        a, z = np.minimum(a, z), np.maximum(a, z)
        kol, brs = (b % 2) * 2 + sd, b // 2
        X = np.stack([(q[:, 0] - a[0]) / (z[0] - a[0]) + kol - 2, (q[:, 1] - a[1]) / (z[1] - a[1]) + (1 - brs) - 1, q[:, 2]], 1)
        kum[0].append(X), kum[1].append(N @ ax.T), kum[2].append(T @ ax.T), kum[3].append(U * [1, 1]), kum[4].append(np.stack([K[:, 0], np.ones(len(K)), 0 * K[:, 0]], 1)), kum[5].append(F + nv)
        nv += len(V)
kum = [np.concatenate(x) for x in kum]
S = siap()
mt, em, kel = bahan(os.path.join(DAUN, D0 + "_warna.png"), os.path.join(DAUN, D0 + "_rinci.png"))
ob = bpy.data.objects.new("lembar", jala_bpy("lembar", kum[0], kum[5], kum[3], dict(N=kum[1], T=kum[2], B=np.cross(kum[1], kum[2]), K=kum[4], C=np.zeros((nv, 3))), mt))
S.collection.objects.link(ob)
G = rekam(S, em, kel, SISI * 4, SISI * 2, 4.0, 16)
bpy.data.objects.remove(ob)
a, c, n, g = rapikan(G, SISI, True)
dA, dB = np.asarray(Image.open(os.path.join(DAUN, D0 + "_warna.png"))), np.asarray(Image.open(os.path.join(DAUN, D0 + "_rinci.png")))
A = np.vstack([dA, np.dstack([q8(c), q8(a)])])
B = np.vstack([dB, np.dstack([q8(n[..., :2] * 0.5 + 0.5), q8(g[..., :1]), q8(g[..., 1:2])])])
fA, fB = os.path.join(KELUAR, J + "_warna.png"), os.path.join(KELUAR, J + "_rinci.png")
Image.fromarray(A).save(fA)
Image.fromarray(B).save(fB)
jam("kartu, luas daun kartu %.2f" % (a > 0.5).mean())


# ---------- jala pohon ----------
class Pohonan:
    def __init__(s):
        s.a = [[] for _ in range(7)]                              # titik, normal, uv, uv2 (keterbukaan, fase), pivot + jenis, warna u8, indeks
        s.n = 0

    def tambah(s, V, N, U, U2, P4, C, F):
        k = len(V)
        for i, x in enumerate((V, N, U, np.broadcast_to(U2, (k, 2)), np.broadcast_to(P4, (k, 4)), np.broadcast_to(C, (k, 4)), np.asarray(F) + s.n)):
            s.a[i].append(np.asarray(x))
        s.n += k

    def d(s):
        return [np.concatenate(x) for x in s.a]


def sederhanakan(J_, r, tol):
    """Buang titik yang hampir segaris (jarak < tol x jari-jari)."""
    n = len(J_)
    simpan = {0, n - 1}
    tum = [(0, n - 1)]
    while tum:
        a, b = tum.pop()
        if b - a < 2:
            continue
        d = J_[b] - J_[a]
        l = max(np.linalg.norm(d), 1e-9)
        e = np.linalg.norm(np.cross(J_[a + 1:b] - J_[a], d / l), axis=1)
        k = int(e.argmax())
        if e[k] > tol * max(r[a], 0.012) + 0.004 or (b - a) * 0.17 > 1.6:
            k = k + a + 1 if e[k] > 1e-4 else (a + b) // 2
            simpan.add(k)
            tum += [(a, k), (k, b)]
    return sorted(simpan)


def keterbukaan_di(X):
    from scipy.spatial import cKDTree
    d, i = cKDTree(O).query(X, 6)
    w = 1 / (d + 0.2)
    q = (ao[i] * w).sum(1) / w.sum(1)
    return q * np.exp(-0 * d[:, 0]) + (1 - q) * np.clip((d[:, 0] - 0.9) / 1.6, 0, 1) * 0.75


def kayu(M, lod):
    bsr = 1.6 if J.endswith("_b") else 1.0
    bts = [(0.12, 22), (0.05, 9), (0.018, 5), (0.0065 * bsr, 3)] if lod == 1 else [(0.12, 9), (0.05, 5), (0.022 * bsr, 3)]
    fz = p.rng.random(4096)
    for no, ch in enumerate(p.rantai()):
        X, r = p.X[ch].copy(), p.Rj[ch].copy()
        akar = no == 0
        if not akar:
            r[0] = min(r[1] * 1.45, r[0] * 0.9)                   # pangkal dahan melebar masuk ke induknya
            if len(r) > 2:
                r[1] *= 1.12
        k = r[1:].max() if len(r) > 1 else r[0]
        sg = next((s for b, s in bts if k > b), 0)
        if not sg:
            continue
        if akar:
            y = np.array([-0.20, 0.22, 0.32, 0.42, 0.55, 0.72, 0.95, 1.3, 1.8])      # peta web menanam pohon 0,30 m di bawah muka tanah
            q = X[:, 1] > 2.1
            f = lambda i: np.interp(y, X[:, 1], X[:, i])
            X, r = np.vstack([np.stack([f(0), y, f(2)], 1), X[q]]), np.concatenate([np.interp(y, p.X[ch][:, 1], r), r[q]])
        id_ = sederhanakan(X, r, 0.35 if lod == 1 else 1.2)
        if akar:
            id_ = sorted(set(id_) | set(range(0, 9, 1 if lod == 1 else 3)))
        # ujung yang lebih tipis dari batas tidak digambar
        id_ = [i for i in id_ if r[i] > bts[-1][0] * 0.75 or i <= 1] or [0, 1]
        if len(id_) < 2:
            continue
        X, r = X[id_], r[id_]
        T = satuan(np.gradient(X, axis=0))
        a = np.linspace(0, 2 * np.pi, sg + 1)
        s0 = np.array([0.0, 0, 1]) if abs(T[0][2]) < 0.9 else np.array([1.0, 0, 0])
        kel = max(1, round(2 * np.pi * r[0 if not akar else min(6, len(r) - 1)] / 1.05))
        sv = 1.0 if 2 * np.pi * r[0] > 0.8 else 1.0 / max(2 * np.pi * r[min(1, len(r) - 1)], 0.10)
        pj = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))])
        ko = keterbukaan_di(X)
        V, N, U, U2, C = [], [], [], [], []
        ph = p.rng.uniform(0, 6.28, 3)
        for i in range(len(X)):
            b = satuan(np.cross(s0, T[i]))
            u = np.cross(T[i], b)
            s0 = u
            ri = np.full(sg + 1, r[i])
            if akar:                                              # pangkal melebar, akar banir, dan batang tidak bulat sempurna
                y = X[i][1]
                e = math.exp(-max(y - 0.28, 0) / 0.30)
                ri = ri * (1 + 0.70 * e * (0.75 + 0.55 * np.cos(a * 5 + ph[0]) + 0.25 * np.cos(a * 3 + ph[1])) + 0.035 * np.sin(a * 2 + ph[1] + y * 0.6) + 0.030 * np.sin(a * 3 + ph[2] - y * 0.9))
                ri[-1] = ri[0]
            d = np.cos(a)[:, None] * b + np.sin(a)[:, None] * u
            V.append(X[i] + d * ri[:, None]), N.append(d), U.append(np.stack([a / (2 * np.pi) * kel + no * 0.37, np.full(sg + 1, pj[i] * sv)], 1))
            o = ko[i] * (0.45 + 0.55 * min(1, max(X[i][1] - 0.25, 0) / 0.35)) if akar else ko[i]
            U2.append(np.tile([o, fz[no % 4096]], (sg + 1, 1)))
            lt = min(1.0, (max(X[i][1], 0) / p.H) ** 1.6 * 0.5 + 0.5 * np.clip(0.03 / max(r[i], 0.004) - 0.3, 0, 1) * min(1, X[i][1] / p.H * 1.5))
            C.append(np.tile([LAPIS[D0] * 8, int(lt * 255), int(np.clip(1 - (r[i] - 0.03) / 0.10, 0, 1) * 255), 255], (sg + 1, 1)))
        m = sg + 1
        i = (np.arange(len(X) - 1)[:, None] * m + np.arange(sg)).ravel()
        F = np.concatenate([np.stack([i, i + 1, i + m + 1], 1), np.stack([i, i + m + 1, i + m], 1)])
        M.tambah(np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(U2), (0, 0, 0, 0), np.concatenate(C), F)


def kartu(M, b, asal, bas, sk, ls, ao_, fase, lt):
    """Dua kartu bersilang bergambar benda b (0, 1 ranting; 2, 3 dahan): dari atas (dua ruas) dan dari samping."""
    lo, hi = np.array(BB[b][0]), np.array(BB[b][1])
    V0 = benda[b][0]
    e = 0.004
    P4 = (*asal, 1.0)
    for sd in (0, 1):
        kol, brs = (b % 2) * 2 + sd, b // 2
        uu = lambda s, t: np.stack([(kol + e + s * (1 - 2 * e)) / 4, 0.5 + (brs + e + (1 - t) * (1 - 2 * e)) / 4], 1)
        if sd == 0:
            yy = np.linspace(lo[1], hi[1], 3 if b < 2 else 2)
            zz = [np.median(V0[np.abs(V0[:, 1] - y) < (hi[1] - lo[1]) * 0.3][:, 2]) for y in yy]
            Q = np.array([[x, y, z] for y, z in zip(yy, zz) for x in (lo[0], hi[0])])
            uv = uu(np.tile([0.0, 1.0], len(yy)), np.repeat(np.linspace(0, 1, len(yy)), 2))
            n0 = np.array([0, 0, 1.0])
        else:
            xm = float(np.median(V0[:, 0]))
            yy = [lo[1], hi[1]]
            Q = np.array([[xm, y, z] for y in yy for z in (lo[2], hi[2])])
            uv = uu(np.tile([0.0, 1.0], 2), np.repeat([0.0, 1.0], 2))
            n0 = np.array([-1.0, 0, 0])
        F = [f for k in range(len(yy) - 1) for f in ((2 * k, 2 * k + 1, 2 * k + 3), (2 * k, 2 * k + 3, 2 * k + 2))]
        nn = bas @ n0
        if nn @ ls < 0:
            nn = -nn
        N = satuan(nn * 0.55 + ls * 0.75)
        lk = lt * (0.6 + 0.4 * (Q[:, 1] - lo[1]) / (hi[1] - lo[1]))
        M.tambah((Q * sk) @ bas.T + asal, np.tile(N, (len(Q), 1)), uv, (ao_, fase), P4, np.stack([0 * lk, lk * 255, np.full(len(Q), sd * 255), 0 * lk + 255], 1).astype(int), F)


lentur = lambda y: min(1.0, 0.25 + 0.75 * (max(y, 0) / p.H) ** 1.4)
L1, L2 = Pohonan(), Pohonan()
kayu(L1, 1)
n1 = sum(len(f) for f in L1.a[6])
fs = p.rng.random(len(TP))
for i in range(len(TP)):
    kartu(L1, VR[i], O[i], Bs[i], SK[i], luar[i], ao[i], fs[i], lentur(O[i][1]))
kayu(L2, 2)
n2 = sum(len(f) for f in L2.a[6])
for i, k in enumerate(klp):
    b = 2 + i % 2
    V = np.concatenate([(np.array([BB[VR[q]][0], BB[VR[q]][1]]) * SK[q]) @ Bs[q].T + O[q] for q in k])
    Lk = (V - kr[i][0]) @ kr[i][1]
    lo, hi = np.array(BB[b][0]), np.array(BB[b][1])
    sk = np.clip(np.percentile(np.abs(Lk), 90, 0) / np.maximum(np.maximum(-lo, hi) * 0.80, 0.05), 0.5, 2.6)
    kartu(L2, b, kr[i][0], kr[i][1], sk, satuan(luar[k].mean(0)), float(ao[k].mean()), fs[i], lentur(kr[i][0][1]))
D1, D2 = L1.d(), L2.d()
jam("jala: LOD1 %d segitiga (kayu %d), LOD2 %d (kayu %d), ranting %d dan %d" % (len(D1[6]), n1, len(D2[6]), n2, len(rt[0][5]), len(rt[1][5])))


# ---------- gambar jauh ----------
def arah_okta(n):
    g = np.linspace(-1, 1, n)
    out = []
    for v in g:
        for u in g:
            x, z = (u + v) / 2, (u - v) / 2
            out.append(satuan([x, 1 - abs(x) - abs(z), z]))
    return out


Nq, PX = 8, 128
tengah = np.array([0, p.H / 2, 0])
Vk = D1[0]
Sj = float(max(np.linalg.norm((Vk - tengah)[:, [0, 2]], axis=1).max(), (p.H / 2), np.percentile(np.linalg.norm(Vk - tengah, axis=1), 99.5)) * 1.01)
K = np.stack([D1[4][:, 3], D1[3][:, 0], 0 * D1[3][:, 0]], 1)
Tn = satuan(np.cross([0, 1, 0], D1[1]) + 1e-6)
wk = lin(WARNA_KULIT[D0])
C = np.where(D1[4][:, 3:] > 0.5, 0, 1) * wk
mt2, em2, kel2 = bahan(fA, fB, False)
me = jala_bpy("jauh", D1[0] - tengah, D1[6], D1[2], dict(N=D1[1], T=Tn, B=np.cross(D1[1], Tn), K=K, C=C), mt2)
import mathutils
for i, d in enumerate(arah_okta(Nq)):
    kn = satuan(np.cross([0, 1, 0], d)) if abs(d[1]) < 0.999 else np.array([1.0, 0, 0])
    at_ = np.cross(d, kn)
    M = np.eye(4)
    M[:3, :3] = np.stack([kn, at_, d]) / (2 * Sj)
    M[:3, 3] = [(i % Nq) + 0.5 - Nq / 2, Nq / 2 - (i // Nq) - 0.5, 0]
    o = bpy.data.objects.new("a%d" % i, me)
    o.matrix_world = mathutils.Matrix(M.tolist())
    S.collection.objects.link(o)
G = rekam(S, em2, kel2, Nq * PX, Nq * PX, float(Nq), 14)
a, c, n, g = rapikan(G, PX, False)
Image.fromarray(np.dstack([q8(c), q8(a)])).save(os.path.join(KELUAR, J + "_jauh_warna.png"))
Image.fromarray(np.dstack([q8(n * 0.5 + 0.5), q8(g[..., 1:2])])).save(os.path.join(KELUAR, J + "_jauh_normal.png"))
jam("gambar jauh, setengah sisi %.2f" % Sj)

# ---------- sel ranting dekat dan berkas ----------
GS = 2.4
kc = np.floor((O + EY * RT.R[J]["L"] * 0.4) / GS).astype(int)
urut = np.lexsort((VR, kc[:, 2], kc[:, 1], kc[:, 0]))
sel = []
tr = np.zeros((len(TP), 16), np.float32)
for no, i in enumerate(urut):
    M = Bs[i] * SK[i]
    tr[no] = [M[0, 0], M[0, 1], M[0, 2], O[i][0], M[1, 0], M[1, 1], M[1, 2], O[i][1], M[2, 0], M[2, 1], M[2, 2], O[i][2], *luar[i], ao[i]]
    k = [*kc[i].tolist(), int(VR[i])]
    if sel and sel[-1][:4] == k:
        sel[-1][5] += 1
    else:
        sel.append(k + [no, 1])
arr, kep = [], dict(jenis=J, skala=p.c["skala"], H=p.H, W=p.W, sel_ukuran=GS, L=RT.R[J]["L"], jauh=Sj, sel=sel, bagian=[], kilap=SEL[D0]["kilap"], bawah=[round(float(x), 4) for x in lin(SEL[D0]["bawah"]) / lin(SEL[D0]["atas"])], segitiga=[len(rt[0][5]), len(D1[6]), len(D2[6])])


def tulis(nama, **L):
    b = dict(nama=nama, isi=[])
    for k, v in L.items():
        b["isi"].append([k, int(v.size), str(v.dtype)])
        arr.append(v.tobytes())
    kep["bagian"].append(b)


f32, u8 = (lambda x: np.ascontiguousarray(x, np.float32)), (lambda x: np.ascontiguousarray(x, np.uint8))
for v in (0, 1):
    V, N, T, U, Kk, F = rt[v]
    U = np.where(Kk[:, :1] > 0.5, U * [1, 0.5], U)
    tulis("ranting%d" % v, titik=f32(V), normal=f32(N), uv=f32(U), uv2=f32(np.stack([np.ones(len(V)), Kk[:, 1]], 1)), pivot=f32(np.stack([0 * Kk[:, 0], 0 * Kk[:, 0], 0 * Kk[:, 0], Kk[:, 0]], 1)),
          warna=u8(np.stack([np.zeros(len(V)), 255 * np.ones(len(V)), Kk[:, 2] * 255, np.full(len(V), 255)], 1)), indeks=np.ascontiguousarray(F, np.uint32))
for nm, D in (("pohon1", D1), ("pohon2", D2)):
    tulis(nm, titik=f32(D[0]), normal=f32(D[1]), uv=f32(D[2]), uv2=f32(D[3]), pivot=f32(D[4]), warna=u8(D[5]), indeks=np.ascontiguousarray(D[6], np.uint32))
tulis("tempat", data=tr)
kj = json.dumps(kep).encode()
kj += b" " * (-len(kj) % 4)
with open(os.path.join(KELUAR, J + ".bin"), "wb") as f:
    f.write(gzip.compress(struct.pack("<I", len(kj)) + kj + b"".join(arr), 6))
jam("selesai, %.1f MB" % (os.path.getsize(os.path.join(KELUAR, J + ".bin")) / 1e6))
