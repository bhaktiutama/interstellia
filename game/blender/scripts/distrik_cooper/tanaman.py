"""Rumpun rumput dan tanaman jagung (dekat, sedang, dan kartu baris untuk jarak jauh).

python -I tanaman.py <folder keluaran>
Tanaman.glb: SM_Rumput_LOD0..2 (tinggi 1, jari-jari 1), SM_Jagung_LOD0..1 (tinggi 1 = 2,2 sampai 2,65 m). T_Jagung_Baris_*.webp: 8 tanaman per 2 m.
Rumput: UV = (sisi, tinggi), COLOR = (acak helai, kering, 0, tinggi). Jagung: COLOR = (warna linear, tinggi), UV2.x = tembus cahaya.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np
from PIL import Image

from rangka import lin, satuan

KELUAR = sys.argv[1]


class M:
    def __init__(s):
        s.V, s.N, s.U, s.U2, s.C, s.F, s.n = [], [], [], [], [], [], 0

    def kisi(s, P, N, U, C, u2=0.0):
        P = np.asarray(P, float)
        a, b = P.shape[:2]
        s.V.append(P.reshape(-1, 3)), s.N.append(np.asarray(N, float).reshape(-1, 3)), s.U.append(np.asarray(U, float).reshape(-1, 2)), s.C.append(np.asarray(C, float).reshape(-1, 4))
        s.U2.append(np.tile([u2, 0.0], (a * b, 1)))
        i = (np.arange(a - 1)[:, None] * b + np.arange(b - 1)).ravel() + s.n
        s.F += [np.stack([i, i + 1, i + b + 1], 1), np.stack([i, i + b + 1, i + b], 1)]
        s.n += a * b

    def d(s):
        F = np.concatenate(s.F)
        V = np.concatenate(s.V)
        a = V[F]
        ok = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-10          # buang segitiga gepeng di ujung helai
        return [V, *[np.concatenate(x) for x in (s.N, s.U, s.U2, s.C)], F[ok]]


def rumput(helai, ruas, lebar, benih, sebar=1.0):
    rng = np.random.default_rng(benih)
    m = M()
    for h in range(helai):
        a, r = rng.random() * 2 * np.pi, sebar * math.sqrt(rng.random())
        o = np.array([math.cos(a) * r, 0, math.sin(a) * r])
        b = rng.random() * 2 * np.pi
        maju = np.array([math.cos(b), 0, math.sin(b)])
        sam = np.array([-maju[2], 0, maju[0]])
        T = rng.uniform(0.55, 1.0) if h % 5 else rng.uniform(0.9, 1.25)
        rebah = rng.uniform(0.15, 0.75) * T
        kr, ac = float(rng.random() < 0.10), rng.random()
        P, N, U, C = [], [], [], []
        for i in range(ruas + 1):
            t = i / ruas
            c = o + maju * rebah * t ** 2.0 + np.array([0, T * (t - 0.18 * t ** 3), 0])
            w = lebar * (1 - t ** 2.2) * (0.75 + 0.25 * min(1, t * 6))
            dT = satuan(maju * rebah * 2 * t + np.array([0, T * (1 - 0.54 * t * t), 0]))
            n = satuan(np.cross(sam, dT) * -1)
            P.append([c - sam * w, c + sam * w])
            N.append([satuan(n - sam * 0.5), satuan(n + sam * 0.5)])
            U.append([[0, t], [1, t]])
            C.append([[ac, kr, 0, t]] * 2)
        m.kisi(P, N, U, C)
    return m.d()


def jagung(m, rng, o=(0, 0, 0), lod=0, tinggi=1.0, putar=0.0):
    o = np.asarray(o, float)
    hijau_t = lin((112, 134, 68))
    # batang beruas
    seg = 6 if lod == 0 else 3
    ys = [0, 0.05, 0.3, 0.6, 0.93] if lod == 0 else [0, 0.45, 0.93]
    a = np.linspace(0, 2 * np.pi, seg + 1)
    miring = rng.normal(0, 0.012, 2)
    pos = lambda y: np.array([miring[0] * y * 2, y, miring[1] * y * 2])
    P = [[o + tinggi * (pos(y) + np.array([math.cos(t), 0, math.sin(t)]) * (0.0072 - 0.004 * y) * (1 if lod == 0 else 1.5)) for t in a] for y in ys]
    N = [[[math.cos(t), 0.1, math.sin(t)] for t in a] for y in ys]
    m.kisi(P, N, [[[i / seg, y] for i in range(seg + 1)] for y in ys], [[[*(hijau_t * (0.55 + 0.6 * y)), y]] * (seg + 1) for y in ys])
    # daun berselang dua sisi, melengkung dan bergelombang
    nd = 12 if lod == 0 else 9
    for i in range(nd):
        y0 = 0.10 + 0.74 * i / (nd - 1)
        L = (0.24 + 0.16 * math.sin(math.pi * min(1, (y0 + 0.15)))) * rng.uniform(0.85, 1.15)
        az = putar + (i % 2) * math.pi + rng.normal(0, 0.35)
        maju, up = np.array([math.cos(az), 0, math.sin(az)]), np.array([0, 1.0, 0])
        sam = np.array([-maju[2], 0, maju[0]])
        naik, kulai = rng.uniform(0.65, 1.0), rng.uniform(0.95, 1.7) * (1.0 if y0 < 0.7 else 0.55)
        k = 6 if lod == 0 else 2
        kering = i < 2 and rng.random() < 0.8
        c0 = lin((150, 128, 78)) if kering else lin((86, 122, 44)) * rng.uniform(0.85, 1.2) * np.array([rng.uniform(0.9, 1.15), 1, 1])
        lw = 0.0185 * rng.uniform(0.9, 1.15) * (1.0 if lod == 0 else 1.2)
        gl = rng.random() * 6
        P, N, U, C = [], [], [], []
        for j in range(k + 1):
            t = j / k
            c = pos(y0) + maju * L * (t - 0.12 * t * t) + up * L * (naik * t - kulai * t * t)
            dT = satuan(maju * (1 - 0.24 * t) + up * (naik - 2 * kulai * t))
            n = satuan(np.cross(sam, dT) * -1)
            n = n if n[1] > 0 or t > 0.6 else -n
            w = lw * min(1, 0.45 + 3.5 * t) * (1 - t ** 3) ** 0.8
            pil = sam * math.cos(0.5 * math.sin(gl + t * 3)) + n * math.sin(0.5 * math.sin(gl + t * 3))
            gel = 0.006 * math.sin(t * 17 + gl)
            tl = min(1.0, y0 + L * (naik * t - kulai * t * t) * 0.6)
            te = 0.62 + 0.38 * np.clip(y0 + 0.1, 0, 1)
            if lod == 0:
                P.append([o + tinggi * (c - pil * w + n * (0.006 + gel)), o + tinggi * c, o + tinggi * (c + pil * w + n * (0.006 - gel))])
                N.append([satuan(n + pil * 0.55), n, satuan(n - pil * 0.55)])
                U.append([[0, t], [0.5, t], [1, t]])
                C.append([[*(c0 * te), tl], [*(c0 * te * 1.35), tl], [*(c0 * te), tl]])
            else:
                P.append([o + tinggi * (c - pil * w), o + tinggi * (c + pil * w)])
                N.append([satuan(n + pil * 0.4), satuan(n - pil * 0.4)])
                U.append([[0, t], [1, t]])
                C.append([[*(c0 * te * 1.08), tl]] * 2)
        m.kisi(P, N, U, C, 0.0 if kering else 1.0)
    # malai
    for i in range(9 if lod == 0 else 3):
        az, el = rng.random() * 6.28, (1.5 if i == 0 else rng.uniform(0.75, 1.25))
        d = np.array([math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)])
        s_ = satuan(np.cross(d, (0.3, 0.2, 1)))
        L = 0.11 if i == 0 else rng.uniform(0.06, 0.09)
        b = pos(0.91 + 0.012 * (i % 3))
        c1 = lin((178, 154, 92))
        w = 0.0034 if lod == 0 else 0.009
        P = [[o + tinggi * (b - s_ * w * 0.4), o + tinggi * (b + s_ * w * 0.4)], [o + tinggi * (b + d * L * 0.6 - s_ * w), o + tinggi * (b + d * L * 0.6 + s_ * w)],
             [o + tinggi * (b + d * L + [0, -0.012, 0] - s_ * w * 0.3), o + tinggi * (b + d * L + [0, -0.012, 0] + s_ * w * 0.3)]]
        m.kisi(P, [[[0, 1, 0.2]] * 2] * 3, [[[0, t], [1, t]] for t in (0, 0.6, 1)], [[[*c1, 0.95]] * 2] * 3)
    # tongkol berkelobot dan rambutnya
    if lod == 0:
        for k_, y0 in enumerate((0.44, 0.52)[:1 + int(rng.random() < 0.6)]):
            az = putar + k_ * math.pi + 0.3
            maju = np.array([math.cos(az), 0, math.sin(az)])
            d = satuan(maju * 0.42 + np.array([0, 1, 0]))
            u = satuan(np.cross(d, (0, 0, 1.0)))
            v = np.cross(d, u)
            pr = [(0.004, 0), (0.0125, 0.025), (0.0135, 0.055), (0.008, 0.088), (0.002, 0.105)]
            t = np.linspace(0, 2 * np.pi, 7)
            P = [[o + tinggi * (pos(y0) + maju * 0.006 + d * h + (u * math.cos(q) + v * math.sin(q)) * r) for q in t] for r, h in pr]
            N = [[satuan(u * math.cos(q) + v * math.sin(q) + d * 0.2) for q in t] for _ in pr]
            m.kisi(P, N, [[[q / 6.28, h * 9] for q in t] for _, h in pr], [[[*(lin((134, 152, 84)) * (0.7 + 0.25 * (j % 2))), y0]] * 7 for j in range(5)])
            e = pos(y0) + maju * 0.006 + d * 0.105
            for q in range(3):
                s_ = satuan(rng.normal(0, 1, 3)) * 0.004
                P = [[o + tinggi * (e - s_), o + tinggi * (e + s_)], [o + tinggi * (e + d * 0.016 + maju * 0.012 - s_ * 1.6 - [0, 0.006, 0]), o + tinggi * (e + d * 0.016 + maju * 0.012 + s_ * 1.6 - [0, 0.006, 0])]]
                m.kisi(P, [[[0, 1, 0]] * 2] * 2, [[[0, 0], [1, 0]], [[0, 1], [1, 1]]], [[[*lin((120, 66, 36)), y0]] * 2] * 2)


# ---------- Blender ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
bl = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
bh = bpy.data.materials.new("M_Tanaman")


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
    print(n, "segitiga", len(F))
    return o


semua = [objek("SM_Rumput_LOD0", rumput(20, 3, 0.042, 1)), objek("SM_Rumput_LOD1", rumput(14, 2, 0.052, 2)), objek("SM_Rumput_LOD2", rumput(13, 1, 0.070, 3))]
for l in (0, 1):
    m = M()
    jagung(m, np.random.default_rng(5), lod=l)
    semua.append(objek(f"SM_Jagung_LOD{l}", m.d()))
# baris jagung untuk kartu: 8 tanaman per 2 m, dibuat bersambung kiri kanan (tinggi kartu 1,04 x tinggi tanaman)
rng = np.random.default_rng(9)
m = M()
T = 2.45
tan = [((i + 0.5) * 0.25 + rng.uniform(-0.05, 0.05), rng.uniform(0.92, 1.0) * T, rng.random() * 6.28, int(rng.integers(1e6))) for i in range(8)]
for x, t, p, b in tan:
    for g in (-2, 0, 2):
        jagung(m, np.random.default_rng(b), (x + g, 0, 0), 0, t, p)
br = objek("baris", m.d())
for o in semua:
    o.hide_render = True
bh.use_nodes = True
nt = bh.node_tree
nt.nodes.clear()
em, out, vc, na = [nt.nodes.new(t) for t in ("ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeVertexColor", "ShaderNodeAttribute")]
vc.layer_name, na.attribute_name = "Warna", "Nrm"
nt.links.new(em.outputs[0], out.inputs[0])
S.render.engine = "CYCLES"
S.cycles.samples = 24
S.cycles.pixel_filter_type = "BOX"
S.render.film_transparent = True
S.view_settings.view_transform = "Raw"
S.render.image_settings.color_mode, S.render.image_settings.color_depth = "RGBA", "16"
S.render.resolution_x, S.render.resolution_y = 1024, 1280
cam = bpy.data.objects.new("K", bpy.data.cameras.new("K"))
cam.data.type, cam.data.ortho_scale = "ORTHO", 2.5
S.collection.objects.link(cam)
S.camera = cam
cam.location, cam.rotation_euler = (1.0, -20, 1.25), (math.pi / 2, 0, 0)
from scipy import ndimage as ndi
g = []
for sumber in (vc.outputs[0], na.outputs[1]):
    for l in list(em.inputs[0].links):
        nt.links.remove(l)
    nt.links.new(sumber, em.inputs[0])
    S.render.filepath = os.path.join(KELUAR, "_r.png")
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(S.render.filepath)
    im.colorspace_settings.name = "Non-Color"
    g.append(np.array(im.pixels[:], np.float32).reshape(1280, 1024, 4)[::-1])
    bpy.data.images.remove(im)
a = g[0][..., 3]
q = ndi.distance_transform_edt(a < 0.5, return_distances=False, return_indices=True)
c = (g[0][..., :3] / np.maximum(a, 0.02)[..., None])[tuple(q)]
n = (g[1][..., :3] / np.maximum(a, 0.02)[..., None])[tuple(q)]
s8 = lambda z: (np.clip(z, 0, 1) * 255 + 0.5).astype(np.uint8)
srgb = np.where(c < 0.0031, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
A = np.dstack([s8(srgb), s8(a)])
Image.fromarray(A).resize((1024, 1024), 3).save(os.path.join(KELUAR, "T_Jagung_Baris_Warna.webp"), quality=92, exact=True)
Image.fromarray(s8(n)).resize((1024, 1024), 3).save(os.path.join(KELUAR, "T_Jagung_Baris_Normal.webp"), quality=92)
v = np.where(A[..., 3:] > 100, A[..., :3], 235).astype(np.uint8)
Image.fromarray(v).save(os.path.join(KELUAR, "lihat_jagung.jpg"))
bpy.data.objects.remove(cam)
bpy.data.objects.remove(br)
for o in semua:
    o.hide_render = False
    o.data.attributes.remove(o.data.attributes["Nrm"])
    o.data.color_attributes.active_color = o.data.color_attributes["Warna"]
nt.nodes.clear()
b = nt.nodes.new("ShaderNodeBsdfPrincipled")
nt.links.new(b.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KELUAR, "Tanaman.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(KELUAR, "Tanaman.glb"), export_format="GLB", export_yup=True, export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT")
