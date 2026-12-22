"""Sembilan bentuk pohon untuk 42 templat pohon versi web: batang dan cabang bercabang sungguhan, tajuk dari kartu ranting.

python -I pohon.py <folder berisi T_Ranting_*.webp> <folder keluaran>
Hasil: Pohon.glb (SM_Pohon_<nama>_LOD0 / _LOD1, tinggi 1 satuan = 12 m) dan T_Pohon_Jauh_*.webp (gambar dari dua sisi dan atas untuk jarak jauh).
UV = kulit (meter) atau sel ranting; UV2 = (0 kulit / 1 daun, fase goyang); COLOR = (keterbukaan, lapis kulit, lentur, 1).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np
from PIL import Image

from rangka import satuan

TEK, KELUAR = sys.argv[1:3]
H = 12.0
# nama: (bentuk tajuk, pangkal tajuk / H, jari-jari / H, sel ranting, lapis kulit, jari-jari batang, jumlah dahan, ukuran kartu, kerapatan)
JENIS = {
    "oval": ("oval", 0.22, 0.40, 0, 13, 0.30, 15, 1.25, 1.0), "oak": ("oval", 0.24, 0.46, 1, 13, 0.36, 14, 1.35, 1.0), "vas": ("vas", 0.28, 0.40, 0, 13, 0.30, 14, 1.25, 1.0),
    "kolom": ("kolom", 0.08, 0.13, 2, 13, 0.22, 26, 0.95, 0.9), "ramping": ("oval", 0.28, 0.24, 3, 14, 0.17, 18, 1.05, 0.85), "majemuk": ("kubah", 0.30, 0.42, 6, 13, 0.28, 13, 1.30, 0.9),
    "pinus": ("payung", 0.38, 0.28, 4, 13, 0.26, 24, 1.20, 0.9), "cemara": ("kerucut", 0.05, 0.24, 5, 13, 0.24, 78, 1.25, 1.0), "willow": ("juntai", 0.22, 0.48, 7, 13, 0.36, 13, 1.6, 1.0),
}


def amplop(b, t):
    t = np.clip(t, 0, 1)
    u = lambda c: np.where(t < c, (t - c) / c, (t - c) / (1 - c))
    f = {"oval": lambda: np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)), "kubah": lambda: np.sqrt(np.clip(1 - u(0.38) ** 2, 0, 1)), "vas": lambda: np.sqrt(np.clip(1 - u(0.66) ** 2, 0, 1)),
         "payung": lambda: np.sqrt(np.clip(1 - u(0.6) ** 2, 0, 1)) * (0.55 + 0.45 * np.minimum(1, 2 * t)), "kolom": lambda: (1 - np.abs(2 * t - 1) ** 4) ** 0.25 * (1 - 0.3 * t),
         "kerucut": lambda: (1 - t) ** 0.95 * np.minimum(1, 0.35 + 5 * t), "juntai": lambda: np.sqrt(np.clip(1 - u(0.32) ** 2, 0, 1))}[b]
    return f()


class Mesh:
    def __init__(s):
        s.V, s.N, s.U, s.U2, s.C, s.F, s.n = [], [], [], [], [], [], 0

    def tambah(s, V, N, U, U2, C, F):
        V = np.asarray(V, float)
        s.V.append(V), s.N.append(np.broadcast_to(N, V.shape)), s.U.append(U), s.U2.append(np.broadcast_to(U2, (len(V), 2))), s.C.append(np.broadcast_to(C, (len(V), 4))), s.F.append(np.asarray(F) + s.n)
        s.n += len(V)

    def tabung(s, J, r, seg, lapis, ao, fase, akar=False):
        J = np.asarray(J, float)
        T = satuan(np.gradient(J, axis=0))
        a = np.linspace(0, 2 * np.pi, seg + 1)
        s0 = np.array([0.0, 0, 1])
        V, N, U, C = [], [], [], []
        pj = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))])
        kel = max(1, round(2 * np.pi * r[0] / 0.9))
        for i in range(len(J)):
            b = satuan(np.cross(s0, T[i]))
            u = np.cross(T[i], b)
            s0 = u
            ri = np.full(seg + 1, r[i])
            if akar:                                            # pangkal melebar dengan akar banir
                ri = ri * (1 + 0.55 * math.exp(-max(pj[i] - 0.3, 0) / 0.35) * (1 + 0.35 * np.cos(a * 5 + 0.8)) + 0.04 * np.sin(a * 3 + pj[i]))
            d = np.cos(a)[:, None] * b + np.sin(a)[:, None] * u
            V.append(J[i] + d * ri[:, None]), N.append(d), U.append(np.stack([a / (2 * np.pi) * kel, np.full(seg + 1, pj[i] / 1.0)], 1))
            C.append(np.tile([ao[i], lapis * 8 / 255, min(1, max(J[i][1] / H, 0) ** 1.5 + (0.0 if akar else 0.10)), 1], (seg + 1, 1)))
        m = seg + 1
        i = (np.arange(len(J) - 1)[:, None] * m + np.arange(seg)).ravel()
        s.tambah(np.concatenate(V), np.concatenate(N), np.concatenate(U), (0, fase), np.concatenate(C), np.concatenate([np.stack([i, i + 1, i + m + 1], 1), np.stack([i, i + m + 1, i + m], 1)]))

    def kartu(s, p, arah, lebar, uk, sel, pusat, ao, fase, ruas, lengkung, bola):
        """Kartu ranting dari pangkal p ke arah, melengkung ke bawah; normal dicampur ke arah luar tajuk."""
        ey, ex = arah, lebar
        c, r = sel % 4, sel // 4
        V, N, U = [], [], []
        q = np.array(p, float)
        e = ey.copy()
        for i in range(ruas + 1):
            v = i / ruas
            for sx in (-0.5, 0.5):
                V.append(q + ex * sx * uk)
                U.append([(c + 0.5 + sx * 0.985) / 4, (r + 1 - 0.004 - v * 0.99) / 2])
            nk = np.cross(ex, e)
            keluar = satuan(q + e * uk * 0.4 - pusat)
            nn = satuan(nk * (1 if nk @ keluar > 0 else -1) * (1 - bola) + keluar * bola + np.array([0, 0.18, 0]))
            N += [nn, nn]
            q = q + e * uk / ruas
            e = satuan(e + np.array([0, -lengkung / ruas, 0]))
        F = [f for i in range(ruas) for f in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]
        y = np.array(V)[:, 1]
        C = np.stack([np.full(len(V), ao), np.zeros(len(V)), np.clip(y / H, 0, 1) ** 1.5 * 0.7 + 0.3 * np.repeat(np.arange(ruas + 1) / ruas, 2), np.ones(len(V))], 1)
        s.tambah(V, np.array(N), np.array(U), (1, fase), C, F)

    def d(s):
        return [np.concatenate(x) for x in (s.V, s.N, s.U, s.U2, s.C, s.F)]


def pohon(nama):
    bt, cb, W, sel, kulit, rb, nd, uk, rapat = JENIS[nama]
    rng = np.random.default_rng(sum(map(ord, nama)))
    R, y0 = W * H, cb * H
    TC = H - y0
    env = lambda y: float(amplop(bt, (y - y0) / TC)) * R
    kon = bt == "kerucut"
    # batang
    n = 16
    yy = np.linspace(-0.4, H * (0.97 if kon or bt == "kolom" else 0.84), n)
    g = np.cumsum(rng.normal(0, 0.05, (n, 2)), 0) * (0.35 if kon or bt == "kolom" else 1.0)
    g -= g[0]
    B = np.stack([g[:, 0], yy, g[:, 1]], 1)
    f = np.linspace(0, 1, n)
    rB = rb * 0.8 * (1 - f) ** 0.75 * 1.0 + 0.018
    cabang, kartu = [(B, rB, 12, True)], []
    pusat = np.array([0, y0 + TC * 0.42, 0])
    titik = lambda J, t: J[min(int(t * (len(J) - 1)), len(J) - 2)] + (J[min(int(t * (len(J) - 1)), len(J) - 2) + 1] - J[min(int(t * (len(J) - 1)), len(J) - 2)]) * (t * (len(J) - 1) - min(int(t * (len(J) - 1)), len(J) - 2))

    def lengkungkan(p, d, L, naik, k, acak=0.10):
        J = [np.array(p, float)]
        d = satuan(d)
        for _ in range(k):
            d = satuan(d + np.array([0, naik / k, 0]) + rng.normal(0, acak, 3))
            J.append(J[-1] + d * L / k)
        return np.array(J)

    for i in range(nd):
        fr = (i + 0.5) / nd
        yb = y0 * 0.92 + (yy[-1] - y0) * (fr ** (0.9 if kon else 0.8)) * 0.98
        p = titik(B, (yb - yy[0]) / (yy[-1] - yy[0]))
        a = i * 2.39996 + rng.normal(0, 0.25)
        if kon:
            el = 0.18 - 0.42 * (1 - fr) + rng.normal(0, 0.05)
            L = env(yb) * rng.uniform(0.86, 1.05) + 0.12
        elif bt == "kolom":
            el, L = rng.uniform(1.05, 1.25), (env(min(yb + 1.5, H)) * 2.2 + 0.7) * rng.uniform(0.8, 1.1)
        else:
            el = {"vas": 0.95, "payung": 0.40, "juntai": 0.75}.get(bt, 0.60) + 0.45 * fr + rng.normal(0, 0.09)
            # panjang sampai menyentuh amplop
            L = 0.4
            while L < R * 1.8:
                q = p + np.array([math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)]) * L
                if q[1] > H * 0.985 or math.hypot(q[0], q[2]) > env(min(max(q[1], y0 + 0.03 * TC), H)):
                    break
                L += 0.15
            L *= rng.uniform(0.80, 1.0)
        d = np.array([math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)])
        J = lengkungkan(p, d, L, {"kerucut": 0.30, "kolom": 0.25, "vas": -0.10, "juntai": -0.55}.get(bt, 0.12), 7, 0.05 if kon else 0.09)
        for _ in range(12):                                     # dahan tidak boleh keluar dari amplop tajuk
            if kon or bt == "kolom" or math.hypot(J[-1][0], J[-1][2]) <= env(min(max(J[-1][1], y0 + 0.10 * TC), H * 0.99)) * 0.95:
                break
            J = J[0] + (J - J[0]) * 0.90
        L = float(np.linalg.norm(np.diff(J, axis=0), axis=1).sum())
        r0 = max(0.012, float(np.interp(yb, yy, rB)) * (0.30 if kon else 0.50))
        cabang.append((J, np.linspace(r0, 0.010, len(J)), 5 if kon else 6, False))
        # anak cabang
        m = max(2, int(L / (0.42 if not kon else 0.36)))
        for k in range(m):
            t = 0.22 + 0.76 * (k + rng.random() * 0.6) / m if not kon else 0.12 + 0.86 * (k + 0.5) / m
            pp = titik(J, t)
            dj = satuan(J[min(int(t * 7) + 1, 7)] - J[int(min(t, 0.99) * 7)])
            sg = 1 if k % 2 else -1
            sam = satuan(np.cross(dj, (0, 1, 0))) * sg
            if kon:                                             # tirus: ranting pipih ke dua sisi dan ke ujung
                for s_ in (-1, 1):
                    kartu.append((pp, satuan(dj * 0.75 + sam * s_ * sg * 0.65 + [0, -0.12, 0]), uk * (0.62 + 0.45 * (1 - t)) * min(1, 0.45 + L / 2.6), 0.0))
                continue
            Ls = L * rng.uniform(0.30, 0.50) * (1.1 - 0.5 * t)
            Js = lengkungkan(pp, dj * 0.75 + sam * rng.uniform(0.5, 0.95) + rng.normal(0, 0.28, 3) + [0, 0.12, 0], Ls, 0.1 if bt != "juntai" else -0.9, 4, 0.13)
            if Ls > 0.35:
                cabang.append((Js, np.linspace(max(0.008, r0 * 0.42 * (1 - 0.6 * t)), 0.005, 5), 4, False))
            nk = max(2, int(round((2.2 + Ls * 2.0) * rapat)))
            for z in range(nk):
                q = titik(Js, min(0.15 + 0.85 * (z + rng.random()) / nk, 0.999))
                dl = satuan(satuan(Js[-1] - Js[0]) * 0.55 + satuan(q - pusat) * 0.55 + rng.normal(0, 0.50, 3) + [0, 0.10 if bt != "juntai" else -1.6, 0])
                kartu.append((q - dl * uk * 0.12, dl, uk * rng.uniform(0.75, 1.15), 0.5 if bt != "juntai" else 0.9))
        for z in range(2):
            kartu.append((J[-1 - z] - d * 0.1, satuan(J[-1] - J[-2] + rng.normal(0, 0.25, 3)), uk * rng.uniform(0.8, 1.1), 0.4))
    if kon or bt == "kolom":
        for z in range(5):
            a = z * 1.3
            kartu.append((B[-1] - [0, 0.3 + 0.1 * z, 0], satuan(np.array([math.cos(a) * 0.35, 1.0, math.sin(a) * 0.35])), uk * 0.7, 0.0))
    def buka(p):
        t = (p[1] - y0) / TC
        rho = np.linalg.norm((p - pusat) / np.array([R, TC * 0.55, R]))
        return float(np.clip((0.30 + 0.70 * min(rho, 1.0) ** 1.6) * (0.74 + 0.30 * np.clip(t, 0, 1)), 0, 1))
    hasil = []
    for lod in (0, 1):
        M = Mesh()
        for k, (J, r, sg, akar) in enumerate(cabang):
            if lod and (sg == 4 or r[0] < 0.02):
                continue
            if lod:
                J, r, sg = J[::3] if len(J) > 8 else J[[0, 3, -1]], r[::3] if len(r) > 8 else r[[0, 3, -1]], 6 if akar else 3
            ao = [min(1.0, 0.95 if p[1] < y0 else 0.35 + 0.6 * buka(p)) for p in J]
            M.tabung(J, r, sg, kulit, ao, 0.0, akar)
        ambil = kartu if lod == 0 else [kartu[i] for i in rng.choice(len(kartu), int(len(kartu) * 0.36), replace=False)]
        for (p, d, u, lk) in ambil:
            u = u if lod == 0 else u * 1.55
            sp = satuan(np.cross(d, satuan(rng.normal(0, 1, 3) + (np.array([0, 2.2, 0]) if kon else 0))))
            if kon:
                sp = satuan(np.cross(d, (0, 1, 0))) if abs(d[1]) < 0.9 else sp
                sp = satuan(sp + np.array([0, rng.uniform(-0.9, 0.9), 0]) + rng.normal(0, 0.2, 3))
                sp = satuan(sp - d * (sp @ d))
            M.kartu(p, d, sp, u, sel, pusat, buka(p + d * u * 0.5), rng.random(), 2 if lod == 0 else 1, lk, 0.62 if not kon else 0.45)
        hasil.append(M.d())
    print(nama, "dahan", len(cabang), "kartu", len(kartu), "segitiga", [len(h[5]) for h in hasil])
    return hasil


# ---------- Blender ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
bl = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
bh = bpy.data.materials.new("M_Pohon")


def objek(n, d):
    V, N, U, U2, C, F = d
    me = bpy.data.meshes.new(n)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", bl(V).astype(np.float32).ravel())
    me.loops.add(len(F) * 3)
    me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 3)
    me.polygons.foreach_set("loop_total", np.full(len(F), 3, np.int32))
    for k, u in (("UV", U), ("UV2", U2)):
        l = me.uv_layers.new(name=k)
        q = u[F.ravel()].copy()
        q[:, 1] = 1 - q[:, 1]
        l.data.foreach_set("uv", q.astype(np.float32).ravel())
    a = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", C.astype(np.float32).ravel())
    a = me.attributes.new("Nrm", "FLOAT_VECTOR", "POINT")
    a.data.foreach_set("vector", (N * 0.5 + 0.5).astype(np.float32).ravel())
    me.update()
    me.validate()
    me.normals_split_custom_set_from_vertices(bl(N).astype(np.float32))
    o = bpy.data.objects.new(n, me)
    S.collection.objects.link(o)
    me.materials.append(bh)
    return o


obj = {}
for nm in JENIS:
    a, b = pohon(nm)
    obj[nm] = [objek(f"SM_Pohon_{nm}_LOD{k}", d) for k, d in enumerate((a, b))]

# gambar jarak jauh: dua sisi dan atas, warna x keterbukaan dan normal tajuk
bh.use_nodes = True
nt = bh.node_tree
nt.nodes.clear()
nd = lambda t: nt.nodes.new(t)
out, em, tr, mix = nd("ShaderNodeOutputMaterial"), nd("ShaderNodeEmission"), nd("ShaderNodeBsdfTransparent"), nd("ShaderNodeMixShader")
uv1, uv2 = nd("ShaderNodeUVMap"), nd("ShaderNodeUVMap")
uv1.uv_map, uv2.uv_map = "UV", "UV2"
tx = nd("ShaderNodeTexImage")
tx.image = bpy.data.images.load(os.path.join(TEK, "T_Ranting_Warna.webp"))
sp = nd("ShaderNodeSeparateXYZ")
vc = nd("ShaderNodeVertexColor")
vc.layer_name = "Warna"
sc = nd("ShaderNodeSeparateColor")
na = nd("ShaderNodeAttribute")
na.attribute_name = "Nrm"
kulit = nd("ShaderNodeRGB")
kulit.outputs[0].default_value = (0.10, 0.08, 0.06, 1)
pilih, kali, al, gt = nd("ShaderNodeMix"), nd("ShaderNodeVectorMath"), nd("ShaderNodeMath"), nd("ShaderNodeMath")
pilih.data_type = "RGBA"
kali.operation = "SCALE"
al.operation, gt.operation = "MAXIMUM", "GREATER_THAN"
L = nt.links.new
L(uv1.outputs[0], tx.inputs[0]), L(uv2.outputs[0], sp.inputs[0]), L(vc.outputs[0], sc.inputs[0])
L(sp.outputs[0], pilih.inputs["Factor"]), L(kulit.outputs[0], pilih.inputs[6]), L(tx.outputs[0], pilih.inputs[7])
L(pilih.outputs[2], kali.inputs[0]), L(sc.outputs[0], kali.inputs["Scale"])
L(tx.outputs[1], gt.inputs[0])
gt.inputs[1].default_value = 0.4
inv = nd("ShaderNodeMath")
inv.operation = "SUBTRACT"
inv.inputs[0].default_value = 1.0
L(sp.outputs[0], inv.inputs[1]), L(inv.outputs[0], al.inputs[0]), L(gt.outputs[0], al.inputs[1])
L(al.outputs[0], mix.inputs[0]), L(tr.outputs[0], mix.inputs[1]), L(em.outputs[0], mix.inputs[2]), L(mix.outputs[0], out.inputs[0])
S.render.engine = "CYCLES"
S.cycles.samples = 12
S.cycles.transparent_max_bounces = 48
S.cycles.pixel_filter_type = "BOX"
S.render.film_transparent = True
S.view_settings.view_transform = "Raw"
S.render.image_settings.file_format = "PNG"
S.render.image_settings.color_mode = "RGBA"
S.render.image_settings.color_depth = "16"
P = 384
S.render.resolution_x = S.render.resolution_y = P
cam = bpy.data.objects.new("K", bpy.data.cameras.new("K"))
cam.data.type = "ORTHO"
cam.data.clip_end = 100
S.collection.objects.link(cam)
S.camera = cam
UK = {}
AW, AN = np.zeros((P * 3, P * len(JENIS), 4), np.uint8), np.zeros((P * 3, P * len(JENIS), 4), np.uint8)
from scipy import ndimage as ndi
for i, nm in enumerate(JENIS):
    for k in JENIS:
        obj[k][0].hide_render = k != nm
        obj[k][1].hide_render = True
    V = np.array([v.co for v in obj[nm][0].data.vertices])
    r = float(np.abs(V[:, :2]).max()) * 1.02
    t = float(V[:, 2].max()) * 1.01
    UK[nm] = (r, t)
    for j in range(3):
        if j < 2:
            cam.data.ortho_scale = max(2 * r, t)
            cam.location = ((0, -50, t / 2), (50, 0, t / 2))[j]
            cam.rotation_euler = ((math.pi / 2, 0, 0), (math.pi / 2, 0, math.pi / 2))[j]
        else:
            cam.data.ortho_scale = 2 * r
            cam.location, cam.rotation_euler = (0, 0, 60), (0, 0, 0)
        g = []
        for n in (0, 1):
            for l in list(em.inputs[0].links):
                nt.links.remove(l)
            L(kali.outputs[0] if n == 0 else na.outputs[1], em.inputs[0])
            S.render.filepath = "/tmp/dc/pohon/_r.png"
            bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(S.render.filepath)
            im.colorspace_settings.name = "Non-Color"
            x = np.array(im.pixels[:], np.float32).reshape(P, P, 4)[::-1]
            bpy.data.images.remove(im)
            g.append(x)
        if j < 2 and 2 * r < t:                              # sisi: regangkan supaya petak penuh
            w = int(P * 2 * r / t / 2)
            g = [np.array(ndi.zoom(x[:, P // 2 - w:P // 2 + w], (1, P / (2 * w), 1), order=1)) for x in g]
        elif j < 2:
            w = int(P * t / (2 * r) / 2)
            g = [np.array(ndi.zoom(x[P // 2 - w:P // 2 + w], (P / (2 * w), 1, 1), order=1)) for x in g]
        a = g[0][..., 3]
        c = g[0][..., :3] / np.maximum(a, 0.02)[..., None]
        m = g[1][..., :3] / np.maximum(a, 0.02)[..., None]
        q = ndi.distance_transform_edt(a < 0.5, return_distances=False, return_indices=True)
        c, m = c[tuple(q)], m[tuple(q)]
        s8 = lambda z: (np.clip(z, 0, 1) * 255 + 0.5).astype(np.uint8)
        AW[j * P:(j + 1) * P, i * P:(i + 1) * P] = np.dstack([s8(np.where(c < 0.0031, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)), s8(a)])
        AN[j * P:(j + 1) * P, i * P:(i + 1) * P] = np.dstack([s8(m), s8(a)])
Image.fromarray(AW).save(os.path.join(KELUAR, "T_Pohon_Jauh_Warna.webp"), quality=92, exact=True)
Image.fromarray(AN[..., :3]).save(os.path.join(KELUAR, "T_Pohon_Jauh_Normal.webp"), quality=92)
v = np.where(AW[..., 3:] > 100, AW[..., :3], 235).astype(np.uint8)
Image.fromarray(v).resize((1728, 576), 3).save(os.path.join(KELUAR, "lihat_jauh.jpg"))
import json
json.dump([[round(a, 3), round(b, 3)] for a, b in UK.values()], open(os.path.join(KELUAR, "T_Pohon_Ukuran.json"), "w"))
print("UKURAN", {k: (round(a, 2), round(b, 2)) for k, (a, b) in UK.items()})
bpy.data.objects.remove(cam)
for k in obj:
    for o in obj[k]:
        o.hide_render = False
        o.data.attributes.remove(o.data.attributes["Nrm"])
        o.data.color_attributes.active_color = o.data.color_attributes["Warna"]
nt.nodes.clear()
b = nt.nodes.new("ShaderNodeBsdfPrincipled")
L(b.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
for im in list(bpy.data.images):
    bpy.data.images.remove(im)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KELUAR, "Pohon.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(KELUAR, "Pohon.glb"), export_format="GLB", export_yup=True, export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT")
