"""Uji siluet: badan, sayap, sirip, kanopi, nosel; tanpa detail. python -I siluet.py <folder>"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from util import *
import badan
OUT = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

def mat(n, c, r=.5, m=0):
    M = bpy.data.materials.new(n); M.use_nodes = True
    b = M.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = m
    return M
clay = mat("clay", (.42, .41, .39), .45); dark = mat("dark", (.02, .025, .03), .12); ora = mat("o", (.7, .2, .03), .4); gnd = mat("g", (.18, .18, .19), .7); met = mat("m", (.3, .25, .2), .3, 1)

ob = badan.kulit()
poly = badan.garis_kanopi()
c = prisma("kan", poly, 2.0, 3.5)
g = salin(ob, "kaca"); boolean(g, c, "INTERSECT", hapus=False); boolean(ob, c)
for f in g.data.polygons: pass
for y in (1, -1):
    boolean(ob, silinder("kipas", (-1.72, y * 2.30, 1), (-1.72, y * 2.30, 3), .56, n=48))
# buka saluran masuk
bm = bmesh.new(); bm.from_mesh(ob.data); l = bm.faces.layers.int["mid"]
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[l] == 100], context="FACES"); bm.to_mesh(ob.data); bm.free()
parts = [(ob, clay), (g, dark)]
parts.append((badan.bilah("s", *badan.SAYAP.values(), tebal=(.12, .09)), clay)); parts.append((cermin(parts[-1][0], "s2"), clay))
parts.append((badan.bilah("f", *badan.SIRIP.values(), tebal=(.085, .07)), clay)); parts.append((cermin(parts[-1][0], "f2"), clay))
parts.append((badan.batang(), clay)); parts.append((cermin(parts[-1][0], "b2"), clay))
for y in (1, -1):
    parts.append((bubut("n", [(0, .43), (.35, .44), (.75, .36), (.72, .33), (.3, .4), (0, .38)], (-4.4, y * 1.0, 2.17), (-1, 0, 0), 40), met))
    parts.append((silinder("kd", (-1.72, y * 2.30, 1.9), (-1.72, y * 2.30, 1.95), .56, n=48), dark))
    parts.append((silinder("mg", (-2.3, y * 1.3, .08), (-2.3, y * 1.3, 1.7), .07), met)); parts.append((kotak("p", (.8, .5, .08), (-2.3, y * 1.3, .04)), dark))
parts.append((silinder("ng", (3.0, 0, .08), (3.0, 0, 1.4), .06), met)); parts.append((kotak("p", (.6, .4, .08), (3.0, 0, .04)), dark))
parts.append((silinder("o", (3.4, 2.2, 0), (3.4, 2.2, 1.8), .2, bev=.1), ora))
parts.append((kotak("g", (200, 200, .1), (0, 0, -.05)), gnd))
for o, m in parts:
    o.data.materials.clear(); o.data.materials.append(m)
    if o.name != "g": haluskan(o)
print("tri badan", segitiga(ob))
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .6, .75, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .55
su = bpy.data.lights.new("s", "SUN"); su.energy = 4; su.angle = .05; so = bpy.data.objects.new("s", su); S.collection.objects.link(so); so.rotation_euler = (math.radians(50), math.radians(10), math.radians(150))
S.render.engine = "CYCLES"; S.cycles.samples = 16; S.cycles.use_denoising = True
S.view_settings.view_transform = "AgX"
S.render.resolution_x, S.render.resolution_y = 800, 450
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); S.camera = co
def shot(n, p, t, lens=50, ortho=0):
    co.location = p; d = Vector(t) - Vector(p); co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.type = "ORTHO" if ortho else "PERSP"; cam.ortho_scale = ortho or 1; cam.lens = lens
    S.render.filepath = f"{OUT}/{n}.png"; bpy.ops.render.render(write_still=True)
pick = os.environ.get("SHOT", "").split(",")
A = dict(dk=((13, 9, 4.2), (.3, 0, 1.7), 45), bk=((-12, -9, 5.5), (-.8, 0, 1.7), 45), sp=((0, 40, 2), (.4, 0, 1.9), 50, 13), at=((.6, 0, 40), (.5, 0, 0), 50, 18.5), dp=((40, 0, 2.2), (0, 0, 2.0), 50, 11.5), r=((12, 5, 9), (.3, 0, 1.9), 45))
for k in A:
    if pick == [""] or k in pick: shot(k, *A[k])
