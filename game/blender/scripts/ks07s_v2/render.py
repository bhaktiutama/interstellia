"""Langkah 5: impor kembali .glb (bukti ekspor benar) lalu render di landasan. python -I render.py <glb> <folder> <sudut,..> [lebar] [sampel]"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np
from mathutils import Vector

from util import *

GLB, OUT, PILIH = sys.argv[1:4]
LEBAR = int(sys.argv[4]) if len(sys.argv) > 4 else 960
SPP = int(sys.argv[5]) if len(sys.argv) > 5 else 40
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
LOD = os.environ.get("LOD")
for o in list(bpy.data.objects):
    if "-convcolonly" in o.name:
        o.hide_render = True
    elif "_LOD" in o.name:
        o.hide_render = not (LOD and o.name.endswith("LOD" + LOD))
    elif LOD and o.type == "MESH":
        o.hide_render = True


def simpul(nt, tipe, **k):
    n = nt.nodes.new(tipe)
    for a, v in k.items():
        if isinstance(v, tuple) and a.startswith("i_"):
            n.inputs[a[2:]].default_value = v
        elif a.startswith("i_"):
            n.inputs[a[2:].replace("_", " ")].default_value = v
        else:
            setattr(n, a, v)
    return n


def landasan():
    """Beton landasan: petak cor, noda, retak halus, genangan tipis, garis cat. Hanya untuk render."""
    m = bpy.data.materials.new("landasan")
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    g = nt.nodes.new("ShaderNodeNewGeometry")
    n1 = simpul(nt, "ShaderNodeTexNoise", i_Scale=.16, i_Detail=7.0)
    n2 = simpul(nt, "ShaderNodeTexNoise", i_Scale=9.0, i_Detail=8.0, i_Roughness=.7)
    n3 = simpul(nt, "ShaderNodeTexNoise", i_Scale=160.0, i_Detail=3.0)
    for n in (n1, n2, n3):
        L(g.outputs["Position"], n.inputs["Vector"])
    bt = simpul(nt, "ShaderNodeTexBrick", offset=0.0, i_Scale=1.0)
    bt.inputs["Mortar Size"].default_value = .012
    bt.inputs["Brick Width"].default_value = 4.0
    bt.inputs["Row Height"].default_value = 4.0
    bt.inputs["Color1"].default_value = (.20, .195, .185, 1)
    bt.inputs["Color2"].default_value = (.165, .162, .155, 1)
    bt.inputs["Mortar"].default_value = (.045, .043, .04, 1)
    off = simpul(nt, "ShaderNodeVectorMath", operation="ADD")
    off.inputs[1].default_value = (1.3, 1.1, 0)
    L(g.outputs["Position"], off.inputs[0])
    L(off.outputs[0], bt.inputs["Vector"])
    r1 = nt.nodes.new("ShaderNodeMapRange")
    r1.inputs[1].default_value, r1.inputs[2].default_value, r1.inputs[3].default_value, r1.inputs[4].default_value = .3, .7, .62, 1.25
    L(n2.outputs[0], r1.inputs[0])
    k = simpul(nt, "ShaderNodeVectorMath", operation="SCALE")
    L(bt.outputs["Color"], k.inputs[0])
    L(r1.outputs[0], k.inputs["Scale"])
    # cincin cat landasan
    d = simpul(nt, "ShaderNodeVectorMath", operation="LENGTH")
    L(g.outputs["Position"], d.inputs[0])
    warna = k.outputs[0]
    for r, w, c in ((8.6, .16, (.62, .36, .05, 1)), (9.05, .05, (.55, .55, .52, 1))):
        a = simpul(nt, "ShaderNodeMath", operation="SUBTRACT")
        a.inputs[1].default_value = r
        L(d.outputs["Value"], a.inputs[0])
        a2 = simpul(nt, "ShaderNodeMath", operation="ABSOLUTE")
        L(a.outputs[0], a2.inputs[0])
        a3 = simpul(nt, "ShaderNodeMath", operation="LESS_THAN")
        a3.inputs[1].default_value = w
        L(a2.outputs[0], a3.inputs[0])
        aus = nt.nodes.new("ShaderNodeMapRange")
        aus.inputs[1].default_value, aus.inputs[2].default_value = .62, .44
        L(n2.outputs[0], aus.inputs[0])
        a4 = simpul(nt, "ShaderNodeMath", operation="MULTIPLY")
        L(a3.outputs[0], a4.inputs[0])
        L(aus.outputs[0], a4.inputs[1])
        mx = simpul(nt, "ShaderNodeMix", data_type="RGBA")
        L(a4.outputs[0], mx.inputs["Factor"])
        L(warna, mx.inputs[6])
        mx.inputs[7].default_value = c
        warna = mx.outputs[2]
    # basah
    ba = nt.nodes.new("ShaderNodeMapRange")
    ba.inputs[1].default_value, ba.inputs[2].default_value = .53, .66
    L(n1.outputs[0], ba.inputs[0])
    gelap = simpul(nt, "ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    L(ba.outputs[0], gelap.inputs["Factor"])
    L(warna, gelap.inputs[6])
    gelap.inputs[7].default_value = (.45, .46, .48, 1)
    L(gelap.outputs[2], b.inputs["Base Color"])
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs[3].default_value, rr.inputs[4].default_value = .82, .10
    L(ba.outputs[0], rr.inputs[0])
    L(rr.outputs[0], b.inputs["Roughness"])
    bu = simpul(nt, "ShaderNodeBump")
    bu.inputs["Distance"].default_value = .004
    h = simpul(nt, "ShaderNodeMath", operation="ADD")
    L(n3.outputs[0], h.inputs[0])
    L(n2.outputs[0], h.inputs[1])
    L(h.outputs[0], bu.inputs["Height"])
    st = nt.nodes.new("ShaderNodeMapRange")
    st.inputs[3].default_value, st.inputs[4].default_value = .8, .05
    L(ba.outputs[0], st.inputs[0])
    L(st.outputs[0], bu.inputs["Strength"])
    L(bu.outputs[0], b.inputs["Normal"])
    # memudar ke kabut di kejauhan
    kab = simpul(nt, "ShaderNodeEmission")
    kab.inputs[0].default_value = (.50, .47, .45, 1)
    kab.inputs[1].default_value = .55
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs[1].default_value, mr.inputs[2].default_value = 14, 95
    L(d.outputs["Value"], mr.inputs[0])
    ms = nt.nodes.new("ShaderNodeMixShader")
    L(mr.outputs[0], ms.inputs[0])
    L(b.outputs[0], ms.inputs[1])
    L(kab.outputs[0], ms.inputs[2])
    L(ms.outputs[0], nt.nodes["Material Output"].inputs[0])
    o = kotak("tanah", (900, 900, .1), (0, 0, -.05))
    o.data.materials.append(m)


def dunia():
    """Langit gradien hangat ke biru; cukup untuk pantulan yang terbaca, tanpa HDRI luar."""
    w = bpy.data.worlds.new("w")
    S.world = w
    w.use_nodes = True
    nt = w.node_tree
    t = nt.nodes.new("ShaderNodeTexCoord")
    s = nt.nodes.new("ShaderNodeSeparateXYZ")
    r = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(t.outputs["Generated"], s.inputs[0])
    nt.links.new(s.outputs[2], r.inputs[0])
    e = r.color_ramp.elements
    e[0].position, e[0].color = 0.0, (.50, .47, .45, 1)
    e[1].position, e[1].color = 1.0, (.055, .10, .20, 1)
    for p, c in ((.06, (.62, .54, .47, 1)), (.20, (.36, .42, .50, 1)), (.45, (.13, .21, .35, 1))):
        q = e.new(p)
        q.color = c
    nw = simpul(nt, "ShaderNodeTexNoise", i_Scale=2.2, i_Detail=7.0, i_Roughness=.62)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1, 1, 4)
    nt.links.new(t.outputs["Generated"], mp.inputs[0])
    nt.links.new(mp.outputs[0], nw.inputs["Vector"])
    aw = nt.nodes.new("ShaderNodeMapRange")
    aw.inputs[1].default_value, aw.inputs[2].default_value, aw.inputs[4].default_value = .50, .72, .75
    nt.links.new(nw.outputs[0], aw.inputs[0])
    mx = simpul(nt, "ShaderNodeMix", data_type="RGBA")
    nt.links.new(aw.outputs[0], mx.inputs["Factor"])
    nt.links.new(r.outputs[0], mx.inputs[6])
    mx.inputs[7].default_value = (.78, .73, .68, 1)
    nt.links.new(mx.outputs[2], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = .62


landasan()
dunia()


def cahaya(tipe, p, ke, daya, warna, ukuran):
    l = bpy.data.lights.new("l", tipe)
    l.energy = daya
    l.color = warna
    if tipe == "SUN":
        l.angle = ukuran
    else:
        l.shape = "RECTANGLE"
        l.size, l.size_y = ukuran
    o = bpy.data.objects.new("l", l)
    S.collection.objects.link(o)
    o.location = p
    o.visible_glossy = tipe == "SUN"          # lampu isi tidak boleh terlihat sebagai pantulan putih di kaca
    o.rotation_euler = (Vector(ke) - Vector(p)).to_track_quat("-Z", "Y").to_euler()


mat = os.environ.get("MATAHARI", "8,14,8")
cahaya("SUN", tuple(float(q) for q in mat.split(",")), (0, 0, 0), 4.6, (1, .86, .70), math.radians(.9))
cahaya("AREA", (-14, -10, 9), (0, 0, 1.5), 1500, (.72, .84, 1), (8, 5))
# skala manusia: tidak ada tokoh; kotak peralatan 1 m sebagai pembanding hanya di sudut "skala"
S.render.engine = "CYCLES"
S.cycles.samples = SPP
S.cycles.use_adaptive_sampling = True
S.cycles.adaptive_threshold = .03
S.cycles.use_denoising = True
S.cycles.max_bounces = 6
S.cycles.transparent_max_bounces = 12
S.cycles.sample_clamp_indirect = 6
S.view_settings.view_transform = "AgX"
S.view_settings.look = "AgX - Medium High Contrast"
S.view_settings.exposure = .25
S.render.resolution_x, S.render.resolution_y = LEBAR, LEBAR * 9 // 16
S.render.use_persistent_data = True
cam = bpy.data.cameras.new("c")
cam.clip_start = .02
co = bpy.data.objects.new("c", cam)
S.collection.objects.link(co)
S.camera = co
A = dict(
    dk=((10.8, 7.6, 2.5), (.15, .25, 1.72), 41), bk=((-10.8, 7.8, 4.2), (-.55, .25, 1.75), 42), dp=((13.5, -1.2, 1.6), (0, 0, 1.85), 52), bw=((8.6, 6.2, .55), (-.2, 0, 1.75), 32),
    sp=((.4, 17, 2.1), (.35, 0, 1.85), 50), at=((-.6, 7.5, 14.5), (.2, .4, 1.5), 45),
    kanopi=((4.9, 2.5, 3.5), (1.9, .1, 2.35), 50), nosel=((-7.4, 2.7, 2.9), (-4.5, .55, 2.2), 50), kaki=((-.1, 4.7, 1.0), (-2.15, 1.2, .78), 46), kipas=((.1, 4.9, 4.0), (-1.7, 2.35, 2.0), 50),
    hidung=((8.0, 2.4, 1.5), (4.3, .1, 1.55), 50), masuk=((3.5, 3.5, 2.9), (.1, 1.1, 2.25), 50), pilot=((1.42, 0, 2.55), (2.5, 0, 2.16), 17), sirip=((-2.2, 8.6, 3.3), (-3.3, 3.2, 2.8), 60),
    panel=((-.9, 3.6, 3.5), (-1.5, 1.35, 2.5), 60))
for k in PILIH.split(","):
    p, t, l = A[k]
    for o in bpy.data.objects:
        if o.name.startswith("SM_KS07S_Kanopi"):
            o.visible_glossy = True
    co.location = p
    co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    cam.lens = l
    S.view_settings.exposure = 1.3 if k == "pilot" else .25
    S.render.filepath = f"{OUT}/{k}.png"
    bpy.ops.render.render(write_still=True)
