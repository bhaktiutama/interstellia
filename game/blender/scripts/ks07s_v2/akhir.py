"""Langkah 4: bahan, stiker, layar, cermin, simpul animasi, LOD, tabrakan, lalu ekspor .glb.

python -I akhir.py <kerja> <folder tekstur> <keluar.glb>
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: harus sebelum bmesh dan mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import badan
import bangun
import gambar
import mekanik
from util import *

KERJA, TEK, GLB = sys.argv[1:4]
bpy.ops.wm.open_mainfile(filepath=os.path.join(KERJA, "uv.blend"))
S = bpy.context.scene
O = bpy.data.objects


# ---------- bahan ----------
def berkas(n):
    for e in (".jpg", ".png"):
        p = os.path.join(TEK, n + e)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(n)


def citra(n, warna=False):
    im = bpy.data.images.load(berkas(n))
    im.colorspace_settings.name = "sRGB" if warna else "Non-Color"
    return im


def simpul_ao(nt, soket):
    g = bpy.data.node_groups.get("glTF Material Output")
    if not g:
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
        g.nodes.new("NodeGroupInput")
    n = nt.nodes.new("ShaderNodeGroup")
    n.node_tree = g
    nt.links.new(soket, n.inputs["Occlusion"])


def bahan_pbr(s):
    m = bpy.data.materials.new(f"M_KS07S_{s}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = {}
    for k in ("BaseColor", "Normal", "ORM"):
        t[k] = nt.nodes.new("ShaderNodeTexImage")
        t[k].image = citra(f"T_KS07S_{s}_{k}", k == "BaseColor")
    nt.links.new(t["BaseColor"].outputs[0], b.inputs["Base Color"])
    sp = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(t["ORM"].outputs[0], sp.inputs[0])
    nt.links.new(sp.outputs[1], b.inputs["Roughness"])
    nt.links.new(sp.outputs[2], b.inputs["Metallic"])
    simpul_ao(nt, sp.outputs[0])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(t["Normal"].outputs[0], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    return m


def bahan_menyala(n, tek, kuat, dasar=(.02, .02, .02)):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = citra(tek, True)
    b.inputs["Base Color"].default_value = (*dasar, 1)
    b.inputs["Roughness"].default_value = .18
    nt.links.new(t.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = kuat
    return m


BHN = {s: bahan_pbr(s) for s in bangun.SET}
BHN["lampu"] = bahan_menyala("M_KS07S_Lampu", "T_KS07S_Lampu", 5.0)
BHN["layar"] = bahan_menyala("M_KS07S_Layar", "T_KS07S_Layar", 1.6)
m = BHN["kaca"] = bpy.data.materials.new("M_KS07S_Kaca")
m.use_nodes = True
b = m.node_tree.nodes["Principled BSDF"]
b.inputs["Base Color"].default_value = (.055, .050, .038, 1)
b.inputs["Roughness"].default_value = .035
b.inputs["Alpha"].default_value = .30
m.surface_render_method = "BLENDED"
m = BHN["stiker"] = bpy.data.materials.new("M_KS07S_Stiker")
m.use_nodes = True
nt = m.node_tree
b = nt.nodes["Principled BSDF"]
t = nt.nodes.new("ShaderNodeTexImage")
t.image = citra("T_KS07S_Stiker", True)
nt.links.new(t.outputs[0], b.inputs["Base Color"])
nt.links.new(t.outputs[1], b.inputs["Alpha"])
b.inputs["Roughness"].default_value = .5
m.surface_render_method = "BLENDED"


def pakai(o, bh):
    o.data.materials.clear()
    o.data.materials.append(BHN[bh])
    o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))


for s, nama in bangun.SET.items():
    for n in nama:
        pakai(O[n], s)

# lampu, layar, dan kaca kecil: pecah menurut mid
PAL = {k: ((i + .5) / 8, .5) for i, k in enumerate(gambar.PALET)}
NAMA_MID = {v: k for k, v in MID.items()}
LAYAR_Y = sorted([(.305, 0), (0.0, 1), (-.305, 2)])


def olah_khusus(x):
    me = x.data
    me.materials.clear()
    for k in ("lampu", "layar", "kaca"):
        me.materials.append(BHN[k])
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    bm = bmesh.new()
    bm.from_mesh(me)
    uv = bm.loops.layers.uv.active
    l = bm.faces.layers.int["mid"]
    buangan = []
    for f in bm.faces:
        k = NAMA_MID[f[l]]
        if k == "layar":
            if f.normal.x > -.5:
                buangan.append(f)
                continue
            f.material_index = 1
            c = f.calc_center_median()
            kol = min(((abs(c.y - y), i) for y, i in LAYAR_Y))[1]
            hor = Vector((0, 0, 1)).cross(f.normal).normalized()      # kanan bagi pilot
            atas = f.normal.cross(hor)
            w = max(abs((lp.vert.co - c).dot(hor)) for lp in f.loops)
            h = max(abs((lp.vert.co - c).dot(atas)) for lp in f.loops)
            for lp in f.loops:
                d = lp.vert.co - c
                lp[uv].uv = ((kol + .5 + .5 * d.dot(hor) / w) / 3, .5 + .5 * d.dot(atas) / h)
        elif k == "kaca":
            f.material_index = 2
        else:
            f.material_index = 0
            for lp in f.loops:
                lp[uv].uv = PAL[k]
    bmesh.ops.delete(bm, geom=buangan, context="FACES")
    bm.to_mesh(me)
    bm.free()


for o in list(O):
    if o.name.endswith("_x"):
        olah_khusus(o)
pakai(O["kaca"], "kaca")

# ---------- sisi kanan ----------
for k, v in bangun.CERMIN.items():
    cermin(O[k], v)
    if k + "_x" in O:
        x = cermin(O[k + "_x"], v + "_x")
        if k in ("sayapL",):                                       # navigasi: kiri merah, kanan hijau
            for lp in x.data.uv_layers.active.data:
                if abs(lp.uv.x - PAL["merah"][0]) < .01:
                    lp.uv = PAL["hijau"]


# ---------- stiker: petak kecil yang diproyeksikan ke kulit ----------
def pohon(nama):
    V, F = [], []
    for n in nama:
        me = O[n].data
        k = len(V)
        V += [v.co.copy() for v in me.vertices]
        F += [[i + k for i in p.vertices] for p in me.polygons]
    return BVHTree.FromPolygons(V, F)


ATL = gambar.atlas(os.path.join(TEK, "T_KS07S_Stiker.png"))
T_ALL = pohon(["badan", "sayapL", "sayapR", "siripL", "siripR", "batangL", "batangR"])
T_KAKI = pohon(["kakiL", "kakiR", "kakiH"])
SV, SF, SU = [], [], []


def tempel(k, c, arah, kanan, skala=1.0, pohon_=None, putar=0.0):
    """k: nama stiker; c: titik tengah; arah: sinar menuju kulit; kanan: arah baca tulisan."""
    u0, v0, u1, v1, w, h = ATL[k]
    w, h = w * skala, h * skala
    d = Vector(arah).normalized()
    r = Vector(kanan)
    r = (r - d * r.dot(d)).normalized()
    up = r.cross(d) * -1
    up = d.cross(r) * -1 if (r.cross(up)).dot(-d) < 0 else up
    if putar:
        R = Matrix.Rotation(putar, 3, -d)
        r, up = R @ r, R @ up
    nx, ny = max(3, int(w / .035)), max(2, int(h / .035))
    k0 = len(SV)
    P = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            o = Vector(c) + r * w * (i / nx - .5) + up * h * (j / ny - .5) - d * .6
            hit, n, _, _ = (pohon_ or T_ALL).ray_cast(o, d, 1.6)
            if hit is None:
                print("  stiker meleset:", k, tuple(round(q, 2) for q in c))
                return
            P.append((hit + n * (.0028 if n.dot(d) < 0 else -.0028), (u0 + (u1 - u0) * i / nx, v0 + (v1 - v0) * j / ny)))
    SV.extend(p for p, _ in P)
    SU.extend(q for _, q in P)
    for j in range(ny):
        for i in range(nx):
            a = k0 + j * (nx + 1) + i
            SF.append((a, a + 1, a + nx + 2, a + nx + 1))


for s in (1, -1):
    kn = (-s, 0, 0)                                    # arah baca bagi orang yang berdiri di samping pesawat
    turun = (0, 0, -1)
    sisi = (0, -s, -.55)
    tempel("nomor", (-1.10, s * 1.60, 2.42), sisi, kn, .92)
    tempel("nama", (-2.22, s * 1.60, 2.36), sisi, kn, .9)
    tempel("panas", (-3.95, s * 1.52, 2.40), sisi, kn, .9)
    tempel("wordmark_p", (2.72, s * 1.0, 1.66), (0, -s, 1.0), kn, .95)
    tempel("rescue", (1.775, s * .705, 2.29), (0, -s * .77, -.64), kn, .74)
    tempel("masuk", (.76, s * 1.22, 2.1), turun, kn, .74)
    tempel("injak", (-3.22, s * 2.05, 2.1), turun, kn)
    tempel("injak", (-3.22, s * 2.75, 2.1), turun, kn)
    tempel("kipas", (-.80, s * 2.42, 2.1), turun, kn, .9, putar=0)
    tempel("strip", (-2.73, s * 2.30, 2.1), turun, kn, .9)
    tempel("lox" if s > 0 else "ch4", (-.40, s * 2.13, 2.1), turun, kn, .8)
    tempel("listrik", (2.78, s * .84, 2.1), (0, -s * .5, -1), kn, .9)
    tempel("palka", (3.88, s * .42, 2.1), (0, -s * .5, -1), kn, .9)
    tempel("palka2", (-2.10, s * .97, 2.7), turun, kn, .9)
    tempel("hyd", (-2.72, s * 1.98, 2.1), turun, kn, .9)
    tempel("lambang_g" if s > 0 else "07", (-2.72, s * 3.92, 1.85), turun, kn, .92 if s > 0 else .8)
    tempel("lambang", (-4.02, s * 3.55, 3.44), (0, -s, 0), kn, .86)
    tempel("07", (-3.52, s * 3.25, 2.78), (0, -s, 0), kn, .82)
    tempel("lambang", (-4.02, s * 3.55, 3.44), (0, s, 0), (s, 0, 0), .86)
    tempel("07", (-3.52, s * 3.25, 2.78), (0, s, 0), (s, 0, 0), .82)
    tempel("strip", (-2.12, s * 1.62, 1.42), (0, -s, 0), kn, .9, T_KAKI)
    tempel("strip", (3.52, s * .32, 1.17), (0, -s, 0), kn, .75, T_KAKI)
    tempel("angkat", (3.40, s * .665, 2.0), (0, -s * .5, -1), kn, .9)
tempel("seri", (.34, .36, 2.9), (0, 0, -1), (-1, 0, 0), .9)
me = bpy.data.meshes.new("stiker")
me.from_pydata(SV, [], SF)
uvl = me.uv_layers.new(name="UVMap")
for lp, d in zip(me.loops, uvl.data):
    d.uv = SU[lp.vertex_index]
st = O.new("stiker", me)
S.collection.objects.link(st)
pakai(st, "stiker")
st.data.shade_smooth()

# ---------- bersihkan atribut bantu, normal akhir ----------
for o in O:
    if o.type == "MESH" and o.name != "stiker":
        o.data.validate()
        apply_mods(haluskan(o))
    for a in ("mid", "bag"):
        if o.type == "MESH" and a in o.data.attributes:
            o.data.attributes.remove(o.data.attributes[a])

# ---------- rakit simpul ----------
G = {
    "SM_KS07S_Badan": (["badan", "sayapL", "sayapR", "siripL", "siripR", "batangL", "batangR", "masukL", "masukR", "kipasL", "kipasR", "noselL", "noselR", "mek", "stiker",
                        "batangL_x", "batangR_x", "sayapL_x", "sayapR_x", "siripL_x", "siripR_x", "noselL_x", "noselR_x", "mek_x"], (0, 0, 0)),
    "SM_KS07S_Kokpit": (["kokpit", "kokpit_x"], (0, 0, 0)),
    "SM_KS07S_Kanopi": (["kanopi", "kaca"], (.74, 0, 2.52)),
    "SM_KS07S_RotorL": (["rotorL"], (mekanik.KIPAS[0], mekanik.KIPAS[1], 1.99)),
    "SM_KS07S_RotorR": (["rotorR"], (mekanik.KIPAS[0], -mekanik.KIPAS[1], 1.99)),
    "SM_KS07S_KakiL": (["kakiL"], bangun.KU),
    "SM_KS07S_KakiR": (["kakiR"], (bangun.KU[0], -bangun.KU[1], bangun.KU[2])),
    "SM_KS07S_KakiHidung": (["kakiH", "kakiH_x"], bangun.KH),
    "SM_KS07S_Tangga": (["tangga"], (1.79, 1.455, 1.945)),
}
akar = O.new("KS07S", None)
S.collection.objects.link(akar)
hasil = {}
for n, (isi, asal) in G.items():
    ada = [O[q] for q in isi if q in O]
    o = gabung(n, ada)
    ubah(o, Matrix.Translation(-Vector(asal)))
    o.location = asal
    o.parent = akar
    hasil[n] = o
    o.data.name = n
lebih = [o.name for o in O if o.type == "MESH" and o.name not in hasil]
assert not lebih, lebih
tot = {n: segitiga(o) for n, o in hasil.items()}
print("LOD0", sum(tot.values()), tot)

def tulisan_besar():
    o = salin(hasil["SM_KS07S_Badan"], "tulisan")
    o.parent = None
    bm = bmesh.new()
    bm.from_mesh(o.data)
    ix = [i for i, m in enumerate(o.data.materials) if m.name == "M_KS07S_Stiker"]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index not in ix], context="FACES")
    lihat, hapus = set(), []
    for v in bm.verts:
        if v in lihat:
            continue
        pulau, tp = [], [v]
        lihat.add(v)
        while tp:
            a = tp.pop()
            pulau.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in lihat:
                    lihat.add(b)
                    tp.append(b)
        if max((p.co - v.co).length for p in pulau) < .42:
            hapus += pulau
    bmesh.ops.delete(bm, geom=hapus, context="VERTS")
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * .006
    bm.to_mesh(o.data)
    bm.free()
    return o


# ---------- LOD: satu mesh gabungan per tingkat, memakai bahan yang sama ----------
def lod(nama, isi, target, tanpa_stiker=False):
    obs = []
    for n in isi:
        o = salin(hasil[n], "l")
        o.data.transform(Matrix.Translation(o.location))
        o.location = (0, 0, 0)
        o.parent = None
        obs.append(o)
    o = gabung(nama, obs)
    if tanpa_stiker:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        ix = [i for i, m in enumerate(o.data.materials) if m.name == "M_KS07S_Stiker"]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ix], context="FACES")
        # serpihan kecil (baut, selang) dibuang: tidak terlihat dari jarak LOD ini
        bm.verts.ensure_lookup_table()
        lihat = set()
        hapus = []
        batas = .14 if target > 12000 else .30          # .30: batang krom kaki harus tetap ada
        for v in bm.verts:
            if v in lihat:
                continue
            pulau, tp = [], [v]
            lihat.add(v)
            while tp:
                a = tp.pop()
                pulau.append(a)
                for e in a.link_edges:
                    b = e.other_vert(a)
                    if b not in lihat:
                        lihat.add(b)
                        tp.append(b)
            lo = [min(p.co[i] for p in pulau) for i in range(3)]
            hi = [max(p.co[i] for p in pulau) for i in range(3)]
            if max(h - l for h, l in zip(hi, lo)) < batas:
                hapus += pulau
        bmesh.ops.delete(bm, geom=hapus, context="VERTS")
        bm.to_mesh(o.data)
        bm.free()
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio = min(1, target / segitiga(o))
    m.use_collapse_triangulate = True
    apply_mods(o)
    o.data.validate()
    if target > 12000:
        o = gabung(nama, [o, tulisan_besar()])          # tulisan besar tidak ikut disederhanakan, supaya tidak hilang saat LOD berganti
    apply_mods(haluskan(o, 40))
    o.data.name = nama
    o.parent = akar
    print(nama, segitiga(o))
    return o


semua = list(hasil)
lod("SM_KS07S_LOD1", semua, 24000, True)
lod("SM_KS07S_LOD2", [n for n in semua if n not in ("SM_KS07S_Kokpit", "SM_KS07S_Tangga")], 7000, True)
lod("SM_KS07S_LOD3", [n for n in semua if n not in ("SM_KS07S_Kokpit", "SM_KS07S_Tangga")], 2200, True)

# ---------- tabrakan: bidang cembung sederhana, nama berakhiran -convcolonly dikenali impor Godot ----------
def cembung(n, titik):
    bm = bmesh.new()
    for p in titik:
        bm.verts.new(p)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    me = bpy.data.meshes.new(n)
    bm.to_mesh(me)
    bm.free()
    o = O.new(n, me)
    S.collection.objects.link(o)
    o.parent = akar


def irisan(x):
    t = badan.DEPAN if x > badan.X_BIBIR else badan.BELAKANG
    return [(x, s * p[0], p[1]) for p in badan.penampang(t, x) for s in (1, -1)]


cembung("KS07S_Hidung-convcolonly", irisan(5.3) + irisan(3.3))
cembung("KS07S_Tengah-convcolonly", irisan(3.3) + irisan(1.4) + irisan(.6))
cembung("KS07S_Belakang-convcolonly", irisan(.5) + irisan(-1.7) + irisan(-4.5))
for s, k in ((1, "L"), (-1, "R")):
    a = [Vector(p) for q in badan.SAYAP.values() for p in q]
    cembung(f"KS07S_Sayap{k}-convcolonly", [(p.x, s * p.y, p.z + d) for p in a for d in (.08, -.08)])
    a = [Vector(p) for q in badan.SIRIP.values() for p in q]
    cembung(f"KS07S_Sirip{k}-convcolonly", [(p.x, s * (p.y + d), p.z) for p in a for d in (.05, -.05)])
    cembung(f"KS07S_Kaki{k}-convcolonly", [(bangun.KU[0] + dx, s * (bangun.KU[1] + dy), dz) for dx in (-.37, .37) for dy in (-.23, .23) for dz in (0, .3)] + [(bangun.KU[0], s * bangun.KU[1], 1.6)])
cembung("KS07S_KakiH-convcolonly", [(bangun.KH[0] + dx, dy, dz) for dx in (-.32, .32) for dy in (-.2, .2) for dz in (0, .3)] + [(bangun.KH[0], 0, 1.5)])

for im in list(bpy.data.images):
    if im.users == 0:
        bpy.data.images.remove(im)
bpy.ops.export_scene.gltf(filepath=GLB, export_format="GLB", export_image_format="AUTO", export_yup=True, export_apply=True, export_tangents=False,
                          export_normals=True, export_texcoords=True, export_materials="EXPORT", export_animations=False)
print("GLB", round(os.path.getsize(GLB) / 1e6, 1), "MB")
