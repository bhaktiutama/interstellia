"""Langkah 1 dan 2 pipa tekstur KS-07S.

python -I uv_bake.py uv   <kerja>              : rakit geometri, UV per set, simpan <kerja>/uv.blend
python -I uv_bake.py bake <kerja> <Set> <res>  : bake peta bantu (posisi, normal, nomor bahan, tepi, AO) ke .npy
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa: harus sebelum bmesh dan mathutils
import bmesh
import numpy as np

import bangun
from util import *

KHUSUS = (12, 13, 14, 15, 16, 19, 20)       # layar, lampu, kaca: bahan sendiri, tidak masuk atlas


def pilih(obs):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]


def pisah_khusus(o):
    """Muka lampu / layar / kaca dijadikan objek sendiri (<nama>_x) supaya tidak memakan atlas."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    l = bm.faces.layers.int["mid"]
    kh = [f for f in bm.faces if f[l] in KHUSUS]
    if not kh:
        bm.free()
        return None
    x = salin(o, o.name + "_x")
    bmesh.ops.delete(bm, geom=kh, context="FACES")
    bm.to_mesh(o.data)
    bm.free()
    bm = bmesh.new()
    bm.from_mesh(x.data)
    l = bm.faces.layers.int["mid"]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[l] not in KHUSUS], context="FACES")
    bm.to_mesh(x.data)
    bm.free()
    return x


def uv_set(obs, res, skala):
    for o in obs:
        if not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")
    pilih(obs)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=0, area_weight=.4)
    bpy.ops.uv.seams_from_islands()
    bpy.ops.uv.unwrap(method="ANGLE_BASED", margin=0)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode="OBJECT")
    # kepadatan teksel per area: bagian yang jarang terlihat dikecilkan
    for o in obs:
        f = skala(o)
        if f is None:
            continue
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uv = bm.loops.layers.uv.active
        lihat = set()
        for f0 in bm.faces:
            if f0.index in lihat:
                continue
            pulau, tumpuk = [], [f0]
            lihat.add(f0.index)
            while tumpuk:
                a = tumpuk.pop()
                pulau.append(a)
                for e in a.edges:
                    if e.seam:
                        continue
                    for b in e.link_faces:
                        if b.index not in lihat:
                            lihat.add(b.index)
                            tumpuk.append(b)
            s = f(pulau, bm)
            if s != 1:
                for a in pulau:
                    for lp in a.loops:
                        lp[uv].uv *= s
        bm.to_mesh(o.data)
        bm.free()
    pilih(obs)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(rotate=True, rotate_method="ANY", scale=True, margin_method="FRACTION", margin=3.0 / res, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    pilih(obs)


def skala_badan(o):
    if o.name not in ("badan", "sayapL", "siripL"):
        return None

    def f(pulau, bm):
        l = bm.faces.layers.int["mid"]
        A = sum(p.calc_area() for p in pulau)
        nz = sum(p.normal.z * p.calc_area() for p in pulau) / max(A, 1e-9)
        m = pulau[0][l]
        if o.name != "badan":
            return .22 if m == MID["gelap"] and A > .3 else 1      # inti di balik celah kemudi, hampir tidak terlihat
        if m in (MID["baja"], MID["interior"]):                    # dinding ruang kaki, ceruk
            return .40
        return .72 if nz < -.3 else 1
    return f


def langkah_uv(kerja):
    bangun.kosongkan()
    H = bangun.rakit()
    for k in list(H):
        if k == "kaca":
            continue
        x = pisah_khusus(H[k])
        if x:
            H[k + "_x"] = x
    res = {"Badan": 4096, "Mekanik": 4096, "Kokpit": 2048}
    for s, nama in bangun.SET.items():
        obs = [H[n] for n in nama]
        t = time.time()
        uv_set(obs, res[s], skala_badan)
        A = sum(p.area for o in obs for p in o.data.polygons)
        U = 0
        for o in obs:
            uv = np.zeros(len(o.data.loops) * 2)
            o.data.uv_layers.active.data.foreach_get("uv", uv)
            uv = uv.reshape(-1, 2)
            o.data.calc_loop_triangles()
            tr = np.zeros(len(o.data.loop_triangles) * 3, int)
            o.data.loop_triangles.foreach_get("loops", tr)
            q = uv[tr.reshape(-1, 3)]
            a, b = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]
            U += np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2
        print(f"{s}: luas {A:.1f} m2, isi UV {U:.2f}, kepadatan rata-rata {res[s] * math.sqrt(U / A):.0f} px/m, {time.time() - t:.0f} s", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(kerja, "uv.blend"))


def bahan_emisi(fn, img):
    m = bpy.data.materials.new("bake")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs[0], out.inputs[0])
    nt.links.new(fn(nt), em.inputs[0])
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img
    nt.nodes.active = t
    return m


def langkah_bake(kerja, s, res):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(kerja, "uv.blend"))
    S = bpy.context.scene
    S.render.engine = "CYCLES"
    S.cycles.use_denoising = False
    S.render.threads_mode = "AUTO"
    nama = bangun.SET[s]
    sasaran = gabung("sasaran", [salin(bpy.data.objects[n], n + "_b") for n in nama])
    # lingkungan untuk AO: seluruh pesawat kecuali bagian set ini sendiri (sisi cermin tetap ada)
    for o in list(bpy.data.objects):
        if o.name in bangun.CERMIN:
            cermin(o, bangun.CERMIN[o.name])
    for n in nama:
        buang(bpy.data.objects[n])
    if s != "Kokpit":
        haluskan(sasaran)
    apply_mods(haluskan(sasaran))
    bpy.data.objects["kaca"].hide_render = True
    for n in ("rotorL", "rotorR"):
        if n in bpy.data.objects and s == "Badan":
            bpy.data.objects[n].hide_render = True

    def emisi(nama_f, fn, spp):
        t = time.time()
        img = bpy.data.images.new("b", res, res, float_buffer=True, alpha=False)
        img.colorspace_settings.name = "Non-Color"
        img.generated_color = (0, 0, 0, 0)
        sasaran.data.materials.clear()
        sasaran.data.materials.append(bahan_emisi(fn, img))
        sasaran.data.polygons.foreach_set("material_index", [0] * len(sasaran.data.polygons))
        pilih([sasaran])
        S.cycles.samples = spp
        bpy.ops.object.bake(type="EMIT", margin=0, use_clear=True)
        a = np.zeros(res * res * 4, np.float32)
        img.pixels.foreach_get(a)
        np.save(os.path.join(kerja, f"{s}_{nama_f}.npy"), a.reshape(res, res, 4)[..., :3])
        bpy.data.images.remove(img)
        print(s, nama_f, f"{time.time() - t:.0f} s", flush=True)

    def geo(keluaran):
        def fn(nt):
            return nt.nodes.new("ShaderNodeNewGeometry").outputs[keluaran]
        return fn

    def nomor(nt):
        c = nt.nodes.new("ShaderNodeCombineXYZ")
        for i, a in enumerate(("mid", "bag")):
            n = nt.nodes.new("ShaderNodeAttribute")
            n.attribute_name = a
            nt.links.new(n.outputs["Fac"], c.inputs[i])
        c.inputs[2].default_value = 1
        return c.outputs[0]

    def tepi(nt):
        # beda normal asli dan normal "bevel": besar di tepi cembung maupun cekung
        g = nt.nodes.new("ShaderNodeNewGeometry")
        b = nt.nodes.new("ShaderNodeBevel")
        b.samples = 6
        b.inputs["Radius"].default_value = .016 if s == "Badan" else .009
        d = nt.nodes.new("ShaderNodeVectorMath")
        d.operation = "DOT_PRODUCT"
        nt.links.new(b.outputs[0], d.inputs[0])
        nt.links.new(g.outputs["Normal"], d.inputs[1])
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion")       # AO jarak pendek: rongga untuk kotoran
        ao.samples = 5
        ao.inputs["Distance"].default_value = .12
        c = nt.nodes.new("ShaderNodeCombineXYZ")
        nt.links.new(d.outputs["Value"], c.inputs[0])
        nt.links.new(ao.outputs["AO"], c.inputs[1])
        ao2 = nt.nodes.new("ShaderNodeAmbientOcclusion")      # AO jarak panjang untuk peta AO
        ao2.samples = 7
        ao2.inputs["Distance"].default_value = 1.2 if s != "Kokpit" else .5
        nt.links.new(ao2.outputs["AO"], c.inputs[2])
        return c.outputs[0]

    emisi("pos", geo("Position"), 1)
    emisi("nor", geo("Normal"), 1)
    emisi("id", nomor, 1)
    emisi("tepi", tepi, 3)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "uv":
        langkah_uv(a[1])
    else:
        langkah_bake(a[1], a[2], int(a[3]))
