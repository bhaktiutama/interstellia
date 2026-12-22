"""
Aset vertical slice "menanam sampai panen": jagung 4 tahap tumbuh, tongkol hasil panen, dan petak tani (bedeng) stasiun.

Jalankan headless:
    blender -b -P game/blender/scripts/tani.py -- --out game/blender/tani [--render]
atau: python -I game/blender/scripts/tani.py --out game/blender/tani --render

Konvensi sama dengan ks07s.py: meter, +X maju, +Z atas, titik asal di tanah, nama SM_ / M_.
Tiap tahap jagung objek sendiri (SM_Corn_S1 ... SM_Corn_S4) supaya di Godot cukup ganti mesh saat tahap naik,
dan semuanya bisa digambar dengan MultiMesh (ribuan batang di ladang). Daun berupa pita melengkung bergeometri
(tanpa tekstur alpha), jadi murah untuk GPU lama dan tidak butuh alpha test.
"""
import math
import os
import random
import sys

import bpy
import bmesh
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = os.path.abspath(argv[argv.index("--out") + 1] if "--out" in argv else "tani_out")
RENDER = "--render" in argv
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"


def lin(c):
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)


def mat(name, color, rough=0.6, metal=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(color), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    return m


M = {
    "leaf": mat("M_Corn_Leaf", (0.30, 0.52, 0.16), 0.55, sss=0.15),
    "leaf_dry": mat("M_Corn_LeafDry", (0.62, 0.55, 0.30), 0.7),
    "stalk": mat("M_Corn_Stalk", (0.42, 0.58, 0.22), 0.5),
    "tassel": mat("M_Corn_Tassel", (0.78, 0.66, 0.38), 0.7),
    "husk": mat("M_Corn_Husk", (0.55, 0.66, 0.32), 0.6),
    "silk": mat("M_Corn_Silk", (0.55, 0.30, 0.16), 0.7),
    "kernel": mat("M_Corn_Kernel", (0.95, 0.74, 0.20), 0.35),
    "soil": mat("M_Plot_Soil", (0.24, 0.17, 0.11), 0.95),
    "soil_wet": mat("M_Plot_SoilWet", (0.13, 0.09, 0.06), 0.45),
    "frame": mat("M_Plot_Frame", (0.55, 0.55, 0.53), 0.6),
    "frame_dark": mat("M_Plot_FrameDark", (0.10, 0.10, 0.11), 0.7),
    "pipe": mat("M_Plot_Pipe", (0.12, 0.13, 0.14), 0.4),
    "valve": mat("M_Plot_Valve", (0.80, 0.36, 0.10), 0.5),
    "sensor": mat("M_Plot_Sensor", (0.85, 0.85, 0.82), 0.4),
}


class Part:
    def __init__(self, name):
        self.name, self.bm, self.mats = name, bmesh.new(), []

    def add(self, verts, faces, m):
        if m not in self.mats:
            self.mats.append(m)
        s = self.mats.index(m)
        vs = [self.bm.verts.new(v) for v in verts]
        for f in faces:
            try:
                self.bm.faces.new([vs[i] for i in f]).material_index = s
            except ValueError:
                pass

    def finish(self, smooth=True, bevel=0.0):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-6)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(ob)
        if smooth:
            me.shade_smooth()
        if bevel:
            bv = ob.modifiers.new("Bevel", "BEVEL")
            bv.width, bv.segments, bv.limit_method = bevel, 2, "ANGLE"
        tri = ob.modifiers.new("TriangulateNgon", "TRIANGULATE")
        tri.min_vertices = 5
        return ob


def tube(part, path, radii, m, seg=8, cap=True):
    """Tabung mengikuti titik-titik path (Vector) dengan jari-jari per titik."""
    verts, faces = [], []
    n = len(path)
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        a = Vector((1, 0, 0)) if abs(t.x) < 0.9 else Vector((0, 1, 0))
        u = t.cross(a).normalized()
        v = t.cross(u).normalized()
        for k in range(seg):
            ang = 2 * math.pi * k / seg
            verts.append(p + radii[i] * (math.cos(ang) * u + math.sin(ang) * v))
    for i in range(n - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    if cap:
        verts.append(path[-1])
        c = len(verts) - 1
        for k in range(seg):
            faces.append(((n - 1) * seg + k, (n - 1) * seg + (k + 1) % seg, c))
    part.add(verts, faces, m)


def leaf(part, base, yaw, length, width, droop, m, segs=7, twist=0.25):
    """Daun jagung: pita melengkung (lebar 3 titik, lipatan tulang daun di tengah), ujung meruncing dan menunduk."""
    d = Vector((math.cos(yaw), math.sin(yaw), 0))
    side = Vector((-d.y, d.x, 0))
    verts, faces = [], []
    for i in range(segs + 1):
        t = i / segs
        # lengkung: naik dulu lalu menunduk
        p = base + d * (length * t) + Vector((0, 0, length * (0.55 * t - droop * t * t)))
        w = width * math.sin(math.pi * min(1, 0.15 + t * 0.95)) * (1 - 0.85 * t ** 3)
        s = side * math.cos(twist * t) + Vector((0, 0, math.sin(twist * t)))
        mid = p + Vector((0, 0, w * 0.18))       # tulang daun sedikit terangkat (lipatan V)
        verts += [p - s * w / 2, mid, p + s * w / 2]
    for i in range(segs):
        a = i * 3
        faces += [(a, a + 3, a + 4, a + 1), (a + 1, a + 4, a + 5, a + 2)]
    # sisi belakang (dua sisi tanpa material dua muka)
    n0 = len(verts)
    verts2 = [v - Vector((0, 0, 0.002)) for v in verts]
    faces2 = [tuple(reversed([n0 + j for j in f])) for f in faces]
    part.add(verts + verts2, faces + faces2, m)


def stalk_path(h, lean, rng):
    pts = []
    for i in range(7):
        t = i / 6
        pts.append(Vector((lean[0] * t * t * h, lean[1] * t * t * h, h * t)))
    return pts


def corn(stage, seed=3):
    """stage 1 bibit, 2 vegetatif, 3 berbunga, 4 siap panen."""
    rng = random.Random(seed)
    p = Part(f"SM_Corn_S{stage}")
    H = {1: 0.22, 2: 0.95, 3: 2.15, 4: 2.3}[stage]
    nleaf = {1: 3, 2: 8, 3: 12, 4: 12}[stage]
    r0 = {1: 0.006, 2: 0.014, 3: 0.022, 4: 0.022}[stage]
    lean = (rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04))
    path = stalk_path(H * (0.75 if stage < 3 else 0.86), lean, rng)
    tube(p, path, [r0 * (1 - 0.6 * i / 6) for i in range(7)], M["stalk"], seg=6)
    yaw = rng.uniform(0, 6.28)
    for i in range(nleaf):
        t = (i + 1) / (nleaf + 1)
        z = H * (0.04 + 0.7 * t) if stage > 1 else 0.02 + 0.05 * i
        base = Vector((lean[0] * t * t * H, lean[1] * t * t * H, z))
        yaw += math.pi + rng.uniform(-0.35, 0.35)          # berselang-seling dua arah
        L = {1: 0.16, 2: 0.55, 3: 0.85, 4: 0.85}[stage] * (1.05 - 0.45 * abs(t - 0.45))
        W = {1: 0.025, 2: 0.06, 3: 0.08, 4: 0.08}[stage]
        dry = stage == 4 and (t < 0.35 or rng.random() < 0.25)
        leaf(p, base, yaw, L, W, 0.9 + rng.uniform(-0.2, 0.3), M["leaf_dry"] if dry else M["leaf"])
    top = path[-1]
    if stage >= 3:                                          # malai (tassel) di pucuk
        tube(p, [top, top + Vector((0, 0, 0.32))], [0.008, 0.004], M["tassel"], seg=5)
        for k in range(7):
            a = k / 7 * 6.28 + rng.uniform(-0.2, 0.2)
            b0 = top + Vector((0, 0, 0.08 + 0.03 * k))
            b1 = b0 + Vector((math.cos(a) * 0.16, math.sin(a) * 0.16, 0.05))
            b2 = b1 + Vector((math.cos(a) * 0.08, math.sin(a) * 0.08, -0.08))
            tube(p, [b0, b1, b2], [0.004, 0.003, 0.0015], M["tassel"], seg=4, cap=False)
    if stage >= 3:                                          # tongkol berkelobot di batang
        for k, zt in enumerate((0.48, 0.58) if stage == 4 else (0.5,)):
            z = H * zt
            a = yaw + 1.3 + k * 2.6
            c = Vector((lean[0] * zt * zt * H, lean[1] * zt * zt * H, z))
            d = Vector((math.cos(a) * 0.35, math.sin(a) * 0.35, 1)).normalized()
            L = 0.2 if stage == 4 else 0.13
            pts = [c + d * (L * i / 5) + Vector((math.cos(a), math.sin(a), 0)) * 0.03 for i in range(6)]
            tube(p, pts, [0.018, 0.03, 0.033, 0.03, 0.022, 0.008], M["husk"], seg=8)
            tube(p, [pts[-1], pts[-1] + d * 0.05 + Vector((0, 0, -0.02))], [0.006, 0.002], M["silk"], seg=4, cap=False)
    return p.finish()


def ear():
    """Tongkol hasil panen (item yang dipegang dan disimpan)."""
    p = Part("SM_Corn_Ear")
    L, seg, rows = 0.2, 14, 12
    path = [Vector((L * i / 10 - L / 2, 0, 0.035)) for i in range(11)]
    radii = [0.022 + 0.012 * math.sin(math.pi * min(1, 0.2 + i / 10 * 0.95)) for i in range(11)]
    tube(p, path, radii, M["kernel"], seg=seg)
    # kelobot terbuka di pangkal
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        base = Vector((-L / 2, 0, 0.035))
        d = Vector((0.6, math.cos(a) * 0.5, math.sin(a) * 0.5 + 0.2))
        leaf(p, base, math.atan2(d.y, d.x) + math.pi, 0.14, 0.05, 0.3, M["husk"], segs=4)
    return p.finish()


def plot():
    """Bedeng tani 3 m x 1,2 m, bingkai komposit stasiun, tanah bergulud, pipa tetes, katup, sensor kelembapan."""
    p = Part("SM_FarmPlot")
    W, D, H = 3.0, 1.2, 0.3

    def box(x0, x1, y0, y1, z0, z1, m):
        v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
        f = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        p.add(v, f, m)

    t = 0.08
    box(-W / 2, W / 2, -D / 2, -D / 2 + t, 0, H, M["frame"])
    box(-W / 2, W / 2, D / 2 - t, D / 2, 0, H, M["frame"])
    box(-W / 2, -W / 2 + t, -D / 2, D / 2, 0, H, M["frame"])
    box(W / 2 - t, W / 2, -D / 2, D / 2, 0, H, M["frame"])
    for x0, x1, y0, y1 in ((-W / 2 - 0.01, W / 2 + 0.01, -D / 2 - 0.01, -D / 2 + t + 0.01),     # list atas (hanya di bingkai)
                           (-W / 2 - 0.01, W / 2 + 0.01, D / 2 - t - 0.01, D / 2 + 0.01),
                           (-W / 2 - 0.01, -W / 2 + t + 0.01, -D / 2, D / 2),
                           (W / 2 - t - 0.01, W / 2 + 0.01, -D / 2, D / 2)):
        box(x0, x1, y0, y1, H, H + 0.025, M["frame_dark"])
    # tanah bergulud: kisi dengan 2 gundukan memanjang
    nx, ny = 24, 12
    verts, faces = [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            x = -W / 2 + t + (W - 2 * t) * i / nx
            y = -D / 2 + t + (D - 2 * t) * j / ny
            v = (y + D / 2 - t) / (D - 2 * t)
            z = H - 0.05 + 0.045 * (0.5 + 0.5 * math.cos(v * 2 * math.pi * 2 - math.pi)) + 0.004 * math.sin(x * 23) * math.cos(y * 31)
            verts.append((x, y, z))
    for i in range(nx):
        for j in range(ny):
            a = i * (ny + 1) + j
            faces.append((a, a + ny + 1, a + ny + 2, a + 1))
    p.add(verts, faces, M["soil"])
    # pipa tetes di tiap gulud + manifold dan katup
    for yy in (-0.27, 0.27):
        tube(p, [Vector((-W / 2 + 0.1, yy, H + 0.02)), Vector((W / 2 - 0.1, yy, H + 0.02))], [0.012, 0.012], M["pipe"], seg=8)
    tube(p, [Vector((-W / 2 + 0.1, -0.3, H + 0.02)), Vector((-W / 2 + 0.1, 0.3, H + 0.02))], [0.016, 0.016], M["pipe"], seg=8)
    tube(p, [Vector((-W / 2 - 0.12, 0, H + 0.02)), Vector((-W / 2 + 0.1, 0, H + 0.02))], [0.02, 0.02], M["pipe"], seg=8)
    box(-W / 2 - 0.2, -W / 2 - 0.08, -0.05, 0.05, H - 0.04, H + 0.08, M["valve"])
    # sensor kelembapan (tiang + kepala) di sudut
    tube(p, [Vector((W / 2 - 0.25, D / 2 - 0.2, H - 0.05)), Vector((W / 2 - 0.25, D / 2 - 0.2, H + 0.35))], [0.012, 0.012], M["frame_dark"], seg=6)
    box(W / 2 - 0.31, W / 2 - 0.19, D / 2 - 0.24, D / 2 - 0.16, H + 0.35, H + 0.43, M["sensor"])
    return p.finish(smooth=False, bevel=0.006)


objs = [corn(1), corn(2), corn(3), corn(4), ear(), plot()]
col = bpy.data.collections.new("Tani")
scene.collection.children.link(col)
for ob in objs:
    scene.collection.objects.unlink(ob)
    col.objects.link(ob)
# UV
for ob in objs:
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "Tani.blend"))
# ekspor: satu .glb per aset supaya Godot bisa memuat tiap tahap sebagai mesh terpisah
for ob in objs:
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    loc = ob.location.copy()
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f"{ob.name}.glb"), export_format="GLB",
                              use_selection=True, export_apply=True)
dg = bpy.context.evaluated_depsgraph_get()
for ob in objs:
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    print(f"{ob.name}: {len(me.loop_triangles)} segitiga; tinggi {ob.dimensions.z:.2f} m")
    ob.evaluated_get(dg).to_mesh_clear()

if RENDER:
    # adegan pratinjau: bedeng dengan 4 tahap tumbuh berjajar + deret tahap di sebelahnya
    plot_ob = bpy.data.objects["SM_FarmPlot"]
    def inst(name, x, y, z=0.0, rz=0.0):
        o = bpy.data.objects.new(name + "_inst", bpy.data.objects[name].data)
        o.location = (x, y, z); o.rotation_euler = (0, 0, rz)
        for mdf in bpy.data.objects[name].modifiers:
            pass
        scene.collection.objects.link(o)
        return o
    for k, st in enumerate((1, 2, 3, 4)):
        bpy.data.objects[f"SM_Corn_S{st}"].hide_render = True
        for j in range(3):
            inst(f"SM_Corn_S{st}", -1.1 + 0.73 * k, -0.27 + 0.27 * (j % 2) * 2 - 0.27 * (j == 2) * 0, 0.3, j * 1.9 + k)
    for k, st in enumerate((1, 2, 3, 4)):
        inst(f"SM_Corn_S{st}", -1.1 + 0.73 * k, 1.5, 0.0, 0.4 * k)
    e = bpy.data.objects["SM_Corn_Ear"]; e.location = (2.0, 1.4, 0.0)
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, -0.001))
    bpy.context.active_object.data.materials.append(mat("M_Preview_Ground", (0.33, 0.36, 0.28), 0.9))
    w = bpy.data.worlds.new("Sky"); w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.62, 0.68, 0.76, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.7
    scene.world = w
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle = 3.2, math.radians(3)
    sun.rotation_euler = (math.radians(45), 0, math.radians(200))
    scene.collection.objects.link(sun)
    scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 64; scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.view_settings.view_transform = "AgX"
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); cam.data.lens = 40
    scene.collection.objects.link(cam); scene.camera = cam
    for name, pos, tgt in (("bedeng", Vector((3.6, -4.2, 2.6)), Vector((0.2, 0.4, 0.7))),
                           ("tahap", Vector((0.8, 5.6, 1.4)), Vector((0.6, 1.5, 0.9)))):
        cam.location = pos
        cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, f"render-{name}.png")
        bpy.ops.render.render(write_still=True)
