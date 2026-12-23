"""Rakit satu aset: panggang cahaya di Cycles, hitung lembar topeng, simpan .blend dan .glb dengan tiga tingkat detail.

python -I jadi.py <nama aset> <folder keluaran> [--topeng 4096] [--cahaya 2048] [--sampel 64] [--tanpa-panggang]
"""
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: harus sebelum mathutils
import numpy as np
from PIL import Image
from scipy import ndimage as nd

nama, keluar = sys.argv[1:3]
arg = lambda k, d: int(sys.argv[sys.argv.index(k) + 1]) if k in sys.argv else d
S, SC, SMP = arg("--topeng", 4096), arg("--cahaya", 2048), arg("--sampel", 64)
t0 = time.time()
if os.path.dirname(nama):                                    # modul dari folder lain, misalnya ../ladang/tangki
    sys.path.insert(0, os.path.abspath(os.path.dirname(nama)))
    nama = os.path.basename(nama)
mod = importlib.import_module(nama)
m = mod.buat()
m.kemas(S)
AREA_LOD = getattr(mod, "AREA_LOD", (0.0, 0.0, 0.10))
print("petak", len(m.p), "serong", len(m.serong), "kepadatan px/m", round(m.pxm), "detik", round(time.time() - t0, 1))
bpy.ops.wm.read_factory_settings(use_empty=True)
NM = getattr(mod, "NAMA", nama)


def bl(v):                                                    # sumbu Godot -> Blender
    return np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def jadikan(d, n, mat):
    me = bpy.data.meshes.new(n)
    nv, nf = len(d["V"]), len(d["F"])
    me.vertices.add(nv)
    me.vertices.foreach_set("co", bl(d["V"]).astype(np.float32).ravel())
    me.loops.add(nf * 3)
    F = d["F"].astype(np.int32)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(nf)
    me.polygons.foreach_set("loop_start", np.arange(nf, dtype=np.int32) * 3)
    me.polygons.foreach_set("loop_total", np.full(nf, 3, np.int32))
    for k, u in (("UVUbin", d["U"]), ("UVTopeng", d["U2"])) + ((("UVPanggang", d["U3"]),) if "U3" in d else ()):
        l = me.uv_layers.new(name=k)
        q = u[F.ravel()].copy()
        q[:, 1] = 1 - q[:, 1]                                 # pengekspor glTF membalik v lagi
        l.data.foreach_set("uv", q.astype(np.float32).ravel())
    a = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", d["C"].astype(np.float32).ravel())
    me.update()
    me.validate()
    me.normals_split_custom_set_from_vertices(bl(d["N"]).astype(np.float32))
    o = bpy.data.objects.new(n, me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    return o


def bahan(n):
    x = bpy.data.materials.new(n)
    x.use_nodes = True
    return x


M = bahan("M_Bangunan")
D0 = m.mesh(0)
D0["U3"] = m.mesh(0, penuh=True)["U2"]
LOD = [jadikan(D0 if k == 0 else m.mesh(k, AREA_LOD[k]), f"SM_{NM}_LOD{k}", M) for k in range(3)]
if "--tanpa-panggang" in sys.argv:
    LOD[0].data.uv_layers.remove(LOD[0].data.uv_layers["UVPanggang"])
for o in LOD:
    print(o.name, len(o.data.polygons), "segitiga")
KC = jadikan(m.mesh_kaca(), f"SM_{NM}_Kaca", bahan("M_Kaca")) if m.kaca else None

os.makedirs(keluar, exist_ok=True)
# ---------- cahaya terpanggang: langit putih merata + pantulan ----------
if "--tanpa-panggang" not in sys.argv:
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = SMP
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 5
    sc.render.threads_mode = "AUTO"
    w = bpy.data.worlds.new("W")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
    nt = M.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Specular IOR Level"].default_value = 0
    b.inputs["Roughness"].default_value = 1
    at = nt.nodes.new("ShaderNodeVertexColor")
    at.layer_name = "Warna"
    # bahan tanpa cat: warna rata-rata tekstur
    rata = {3: 0.13, 4: 0.20, 5: 0.14, 6: 0.60, 7: 0.68, 8: 0.27, 9: 0.33, 10: 0.03, 11: 0.5, 12: 0.02, 1: 0.24}
    d = D0
    k = np.round(d["C"][:, 3] * 255 / 8).astype(int)
    f = np.array([rata.get(i, 0.0 if i == 31 else 1.0) for i in k])
    ca = LOD[0].data.color_attributes.new("Pantul", "FLOAT_COLOR", "POINT")
    ca.data.foreach_set("color", np.hstack([d["C"][:, :3] * f[:, None], np.ones((len(f), 1))]).astype(np.float32).ravel())
    at.layer_name = "Pantul"
    nt.links.new(at.outputs["Color"], b.inputs["Base Color"])
    im = bpy.data.images.new("panggang", SC, SC, float_buffer=True, alpha=False)
    im.colorspace_settings.name = "Non-Color"
    tn = nt.nodes.new("ShaderNodeTexImage")
    tn.image = im
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVPanggang"
    nt.links.new(uv.outputs[0], tn.inputs[0])
    nt.nodes.active = tn
    tg = bpy.data.meshes.new("tanah")
    tg.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)])
    to = bpy.data.objects.new("tanah", tg)
    sc.collection.objects.link(to)
    tm = bahan("rumput")
    tm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.12, 0.17, 0.05, 1)
    tg.materials.append(tm)
    if hasattr(mod, "di_dalam_tanah"):
        to.hide_render = True
    for o in LOD[1:]:
        o.hide_render = True
    if KC:
        KC.hide_render = True
    bpy.context.view_layer.objects.active = LOD[0]
    LOD[0].select_set(True)
    LOD[0].data.uv_layers.active = LOD[0].data.uv_layers["UVPanggang"]
    sc.render.bake.use_pass_direct = True
    sc.render.bake.use_pass_indirect = True
    sc.render.bake.use_pass_color = False
    sc.render.bake.margin = 1
    t1 = time.time()
    bpy.ops.object.bake(type="DIFFUSE", uv_layer="UVPanggang")
    print("panggang", round(time.time() - t1), "detik")
    A = np.array(im.pixels[:], np.float32).reshape(SC, SC, -1)[::-1, :, :3]
    np.save(os.path.join(keluar, f"cahaya_{NM}.npy"), A.astype(np.float16))
    bpy.data.objects.remove(to)
    LOD[0].data.uv_layers.remove(LOD[0].data.uv_layers["UVPanggang"])
    LOD[0].data.color_attributes.remove(LOD[0].data.color_attributes["Pantul"])
A = np.load(os.path.join(keluar, f"cahaya_{NM}.npy")).astype(np.float32)
L = A @ np.array([0.3, 0.55, 0.15], np.float32)
L = m.rapikan(L)
k = S // L.shape[0]
L = np.repeat(np.repeat(L, k, 0), k, 1)
G = m.topeng(getattr(mod, "kotoran", None))
q = lambda x: (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
T = np.dstack([q(np.sqrt(np.clip(L, 0, 1))), q(G[..., 0]), q(G[..., 1]), q(G[..., 2])])
Image.fromarray(T).save(os.path.join(keluar, f"T_{NM}_Topeng.png"))
nt = M.node_tree
for n in list(nt.nodes):
    if n.type in ("TEX_IMAGE", "VERTEX_COLOR", "UVMAP"):
        nt.nodes.remove(n)
for o in LOD:
    o.hide_render = False
    o.data.color_attributes.active_color = o.data.color_attributes["Warna"]
    o.data.uv_layers.active = o.data.uv_layers["UVUbin"]
    o.data.uv_layers["UVUbin"].active_render = True
if KC:
    KC.hide_render = False
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(keluar, f"{NM}.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(keluar, f"{NM}.glb"), export_format="GLB", export_yup=True, export_texcoords=True, export_normals=True, export_tangents=False,
                          export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT", export_apply=False)
print("selesai", round(time.time() - t0), "detik", {f: os.path.getsize(os.path.join(keluar, f)) // 1024 for f in os.listdir(keluar) if NM in f})
