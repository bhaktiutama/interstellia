"""Render cepat .blend tanpa tekstur (warna menurut mid) untuk memeriksa bentuk. python -I lihat.py file.blend out shot,shot"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from util import *
import bangun
src, OUT, pick = sys.argv[-3:]
bpy.ops.wm.open_mainfile(filepath=src)
S = bpy.context.scene
W = {1: ((.45, .44, .41), .45, 0), 2: ((.035, .037, .04), .5, 0), 3: ((.65, .17, .03), .4, 0), 4: ((.5, .5, .5), .35, 1), 5: ((.12, .12, .13), .4, 1), 6: ((.8, .8, .8), .12, 1),
     7: ((.25, .2, .17), .35, 1), 8: ((.015, .015, .015), .8, 0), 9: ((.03, .03, .032), .6, 0), 10: ((.10, .09, .075), .9, 0), 11: ((.13, .14, .145), .6, 0), 12: ((.05, .3, .35), .2, 0),
     13: ((1, .95, .85), .2, 0), 14: ((.9, .05, .03), .2, 0), 15: ((.05, .8, .2), .2, 0), 16: ((1, .35, .05), .4, 0), 17: ((.45, .16, .03), .8, 0), 18: ((.25, .25, .23), .5, 0), 19: ((.01, .015, .02), .05, 0)}
mats = {}
for k, (c, r, m) in W.items():
    M = bpy.data.materials.new(f"m{k}"); M.use_nodes = True; b = M.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m
    if k in (12, 13, 14, 15, 16): b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 3
    if k == 19: b.inputs["Alpha"].default_value = .35
    mats[k] = M
for o in list(bpy.data.objects):
    if o.name in bangun.CERMIN: cermin(o, bangun.CERMIN[o.name])
for o in bpy.data.objects:
    me = o.data; n = len(me.polygons); v = np.zeros(n, int); me.attributes["mid"].data.foreach_get("value", v)
    me.materials.clear()
    for k in range(1, 20): me.materials.append(mats[k])
    me.polygons.foreach_set("material_index", np.clip(v - 1, 0, 18))
    haluskan(o)
g = kotak("g", (200, 200, .1), (0, 0, -.05)); M = bpy.data.materials.new("g"); M.use_nodes = True; M.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .16, .165, 1); g.data.materials.append(M)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .6, .75, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .6
su = bpy.data.lights.new("s", "SUN"); su.energy = 4; su.angle = .03; so = bpy.data.objects.new("s", su); S.collection.objects.link(so); so.rotation_euler = (math.radians(48), math.radians(8), math.radians(150))
S.render.engine = "CYCLES"; S.cycles.samples = 14; S.cycles.use_denoising = True; S.view_settings.view_transform = "AgX"
S.render.resolution_x, S.render.resolution_y = 880, 495
cam = bpy.data.cameras.new("c"); cam.clip_start = .02; co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); S.camera = co
A = dict(dk=((11, 8, 4.0), (.3, 0, 1.7), 45), bk=((-11, -8, 5.0), (-.8, 0, 1.7), 45), dp=((14, 0, 2.2), (0, 0, 1.8), 50), pr=((5, 5, .7), (-.5, 0, 1.5), 28),
         kanopi=((5.2, 2.6, 3.7), (1.9, 0, 2.3), 45), nosel=((-7.6, 3.0, 2.8), (-4.4, 0.4, 2.1), 45), kaki=((.6, 4.2, 1.0), (-2.2, 1.3, .8), 45), kipas=((-.2, 4.8, 4.3), (-1.8, 2.3, 2.0), 45),
         kh=((5.8, 2.0, .9), (3.9, 0, 1.2), 40), masuk=((3.4, 3.6, 2.9), (.2, 1.0, 2.2), 45), pilot=((1.50, 0, 2.55), (2.4, 0, 2.2), 17), jok=((2.9, .9, 3.6), (1.5, 0, 1.9), 35))
for k in pick.split(","):
    p, t, l = A[k]
    if k in ("pilot", "jok"):
        for n in ("kaca",) + (("kanopi",) if k == "jok" else ()): bpy.data.objects[n].hide_render = True
    co.location = p; co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); cam.lens = l
    S.render.filepath = f"{OUT}/{k}.png"; bpy.ops.render.render(write_still=True)
