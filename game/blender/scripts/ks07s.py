"""
KS-07S Kestrel (varian kecil, desain v5) sebagai aset game, dibangun ulang dari ukuran di shared/kestrel.js (buildV5).

Jalankan headless:
    blender -b -P game/blender/scripts/ks07s.py -- --out game/blender/ks07s [--render]
atau dengan modul bpy dari PyPI:
    python -I game/blender/scripts/ks07s.py --out game/blender/ks07s --render

Hasil: KS07S.blend, KS07S.fbx (Unreal), KS07S.glb (glTF, untuk Godot 4, mesin utama), dan render pratinjau.

Konvensi (supaya impor ke Unreal Engine 5 langsung benar):
- Satuan meter, skala adegan 1,0. FBX diekspor dengan FBX_SCALE_UNITS: 10,8 m di Blender = 1080 cm di Unreal.
- Hidung ke +X, atas +Z (sumbu maju Unreal). Titik asal di tanah, di tengah antara kaki pendarat.
- Nama mengikuti Unreal: SM_ untuk mesh, M_ untuk material, UCX_ untuk kotak tabrakan sederhana.
- Kaki pendarat (SM_KS07S_Gear) dan kaca (SM_KS07S_Glass) objek terpisah: kaki bisa dianimasikan masuk, kaca dirender tembus pandang.
- Tiap mesh punya UV (smart project) sebagai dasar tekstur; tekstur PBR dan pelapukan dibuat di tahap berikutnya.
"""
import math
import os
import sys

import bpy
import bmesh
from mathutils import Matrix, Vector

# ---------- argumen ----------
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = "ks07s_out"
RENDER = "--render" in argv
if "--out" in argv:
    OUT = argv[argv.index("--out") + 1]
OUT = os.path.abspath(OUT)
os.makedirs(OUT, exist_ok=True)

# ---------- adegan kosong ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0

# Sumbu: kestrel.js memakai x kanan, y atas, hidung ke -z (three.js).
# Blender di sini: hidung +X, atas +Z, kanan -Y.  (x, y, z)_three -> (-z, -x, y)_blender
def T(p):
    x, y, z = p
    return Vector((-z, -x, y))

PAD_Y = -1.9          # tinggi tapak kaki di kestrel.js; dipakai untuk menaruh titik asal di tanah
LIFT = -PAD_Y         # semua titik dinaikkan supaya tapak = Z 0

def TL(p):
    v = T(p)
    v.z += LIFT
    return v

# ---------- material PBR (Principled BSDF, ikut ekspor FBX dan glTF) ----------
def mat(name, color, rough=0.5, metal=0.0, emit=None, emit_str=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1.0)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1.0)
        b.inputs["Emission Strength"].default_value = emit_str
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    return m

def lin(c):  # warna sRGB (seperti di kestrel.js) ke linear
    return tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c)

M = {
    "beige": mat("M_KS07S_PaintBeige", lin((0.64, 0.64, 0.62)), 0.55),
    "pale": mat("M_KS07S_PaintPale", lin((0.76, 0.76, 0.74)), 0.5),
    "grey": mat("M_KS07S_PaintGrey", lin((0.49, 0.49, 0.49)), 0.6),
    "frame": mat("M_KS07S_Composite", lin((0.08, 0.08, 0.085)), 0.75),
    "metal": mat("M_KS07S_Metal", lin((0.55, 0.55, 0.56)), 0.35, 1.0),
    "burnt": mat("M_KS07S_NozzleBurnt", lin((0.30, 0.22, 0.15)), 0.4, 1.0),
    "orange": mat("M_KS07S_Orange", lin((0.80, 0.36, 0.10)), 0.5),
    "glass": mat("M_KS07S_Glass", lin((0.02, 0.045, 0.085)), 0.05, 0.0, alpha=0.55),
    "red": mat("M_KS07S_NavRed", (0.9, 0.05, 0.03), 0.3, emit=(1.0, 0.05, 0.02), emit_str=8.0),
    "green": mat("M_KS07S_NavGreen", (0.05, 0.8, 0.15), 0.3, emit=(0.05, 1.0, 0.2), emit_str=8.0),
    "lamp": mat("M_KS07S_Lamp", (1.0, 0.95, 0.8), 0.2, emit=(1.0, 0.95, 0.8), emit_str=6.0),
}

# ---------- penyusun mesh lewat bmesh ----------
class Part:
    """Kumpulan geometri untuk satu objek; tiap bagian memakai slot material sendiri."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []

    def slot(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    def add_geo(self, verts, faces, m):
        s = self.slot(m)
        vs = [self.bm.verts.new(v) for v in verts]
        for f in faces:
            try:
                face = self.bm.faces.new([vs[i] for i in f])
                face.material_index = s
            except ValueError:
                pass

    def finish(self, smooth_angle=35.0, bevel=0.0):
        me = bpy.data.meshes.new(self.name)
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(ob)
        bpy.context.view_layer.objects.active = ob
        ob.select_set(True)
        if bevel > 0:
            bv = ob.modifiers.new("Bevel", "BEVEL")
            bv.width = bevel
            bv.segments = 2
            bv.limit_method = "ANGLE"
            bv.angle_limit = math.radians(30)
            bv.harden_normals = True
        me.shade_smooth()
        if hasattr(me, "set_sharp_from_angle"):
            me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        tri = ob.modifiers.new("TriangulateNgon", "TRIANGULATE")   # tutup segi banyak jadi segitiga: tangent space bisa diekspor
        tri.min_vertices = 5
        wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
        wn.keep_sharp = True
        ob.select_set(False)
        return ob


def box(part, w, h, d, x, y, z, m, rot=None):
    """Kotak dalam koordinat kestrel.js (w lebar x, h tinggi y, d panjang z). rot = (sumbu, sudut, pusat)."""
    hw, hh, hd = w / 2, h / 2, d / 2
    pts = [(x + sx * hw, y + sy * hh, z + sz * hd) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    if rot:
        pts = [rotate(p, *rot) for p in pts]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    part.add_geo([TL(p) for p in pts], faces, m)


def rotate(p, axis, ang, c):
    x, y, z = p[0] - c[0], p[1] - c[1], p[2] - c[2]
    ca, sa = math.cos(ang), math.sin(ang)
    if axis == "x":
        y, z = y * ca - z * sa, y * sa + z * ca
    elif axis == "y":
        x, z = x * ca + z * sa, -x * sa + z * ca
    else:
        x, y = x * ca - y * sa, x * sa + y * ca
    return (x + c[0], y + c[1], z + c[2])


def cyl(part, r0, r1, length, x, y, z, m, axis="z", seg=24, cap0=True, cap1=True):
    """Silinder / kerucut; r0 di ujung negatif sumbu, r1 di ujung positif (seperti CylinderGeometry setelah diputar)."""
    ring = []
    for end, r in ((-1, r0), (1, r1)):
        pts = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            u, v = r * math.cos(a), r * math.sin(a)
            if axis == "z":
                pts.append((x + u, y + v, z + end * length / 2))
            elif axis == "y":
                pts.append((x + u, y + end * length / 2, z + v))
            else:
                pts.append((x + end * length / 2, y + u, z + v))
        ring.append(pts)
    verts = [TL(p) for p in ring[0] + ring[1]]
    faces = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    if cap0:
        faces.append(tuple(reversed(range(seg))))
    if cap1:
        faces.append(tuple(range(seg, 2 * seg)))
    part.add_geo(verts, faces, m)


def torus(part, R, r, x, y, z, m, axis="y", seg=32, tseg=8):
    verts, faces = [], []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(tseg):
            b = 2 * math.pi * j / tseg
            rr = R + r * math.cos(b)
            h = r * math.sin(b)
            if axis == "y":
                p = (x + rr * math.cos(a), y + h, z + rr * math.sin(a))
            else:  # sumbu z
                p = (x + rr * math.cos(a), y + rr * math.sin(a), z + h)
            verts.append(TL(p))
    for i in range(seg):
        for j in range(tseg):
            a, b = i * tseg + j, i * tseg + (j + 1) % tseg
            c, d = ((i + 1) % seg) * tseg + (j + 1) % tseg, ((i + 1) % seg) * tseg + j
            faces.append((a, b, c, d))
    part.add_geo(verts, faces, m)


# ---------- penampang badan (sama dengan V5_RINGS / v5At di kestrel.js) ----------
V5_RINGS = [(-6.2, 1.5, 0.45, -0.15), (-5.4, 1.9, 0.7, -0.08), (-2.6, 2.2, 1.2, 0.1),
            (-0.6, 2.4, 1.6, 0.25), (3.0, 2.4, 1.6, 0.25), (4.6, 2.0, 1.2, 0.2)]

def v5_at(z):
    R = V5_RINGS
    k = 0
    while k < len(R) - 2 and z > R[k + 1][0]:
        k += 1
    a, b = R[k], R[k + 1]
    t = min(1, max(0, (z - a[0]) / (b[0] - a[0])))
    return [a[i] + (b[i] - a[i]) * t for i in (1, 2, 3)]

def octagon(w, h, cy, chT=0.35, chB=0.25):
    a, b = w / 2, h / 2
    return [(-a + chB, cy - b), (a - chB, cy - b), (a, cy - b + chB), (a, cy + b - chT),
            (a - chT, cy + b), (-a + chT, cy + b), (-a, cy + b - chT), (-a, cy - b + chB)]

# ===== objek 1: badan (lambung, sayap, mesin, kipas, sirip) =====
hull = Part("SM_KS07S_Hull")
glass = Part("SM_KS07S_Glass")

zs = sorted([r[0] for r in V5_RINGS] + [-3.6])
zr = []
for k in range(len(zs) - 1):
    n = max(1, math.ceil((zs[k + 1] - zs[k]) / 0.6))
    zr += [zs[k] + (zs[k + 1] - zs[k]) * j / n for j in range(n)]
zr.append(zs[-1])
rings = [[(x, y, z) for x, y in octagon(*v5_at(z))] for z in zr]
for r in range(len(rings) - 1):
    A, B = rings[r], rings[r + 1]
    zm = (A[0][2] + B[0][2]) / 2
    for i in range(8):
        j = (i + 1) % 8
        quad = [TL(A[i]), TL(A[j]), TL(B[j]), TL(B[i])]
        if -3.6 < zm < -0.6 and i in (3, 4, 5):
            glass.add_geo(quad, [(0, 1, 2, 3)], M["glass"])
        else:
            m = M["frame"] if i in (0, 1, 7) else (M["pale"] if zm < -0.6 else M["beige"])
            hull.add_geo(quad, [(0, 1, 2, 3)], m)
# tutup depan dan belakang
for R_, flip in ((rings[0], True), (rings[-1], False)):
    vs = [TL(p) for p in R_]
    hull.add_geo(vs, [tuple(reversed(range(8))) if flip else tuple(range(8))], M["frame"])

# hidung: bibir sensor dan lampu
box(hull, 1.3, 0.12, 0.1, 0, -0.18, -6.22, M["frame"])
for sx in (-1, 1):
    box(hull, 0.14, 0.08, 0.05, sx * 0.45, -0.1, -6.24, M["lamp"])
# panel berpola di punggung
for k in range(6):
    for sx in (-1, 1):
        z = 0.1 + k * 0.55
        w = 0.34 + 0.08 * (k % 2)
        x = sx * (0.35 + 0.2 * ((k + (1 if sx > 0 else 0)) % 2))
        box(hull, w, 0.04, 0.38, x, 1.06, z, M["frame"], rot=("y", sx * 0.3 * (1 if k % 2 else -1), (x, 1.06, z)))
box(hull, 0.5, 0.35, 1.8, 0, 1.1, 3.4, M["grey"])
box(hull, 0.12, 0.9, 1.3, 0, 1.6, 3.9, M["pale"])

# sayap menyapu: bentuk 2D (x, z) diekstrusi 0,22 m ke bawah, lalu dimiringkan 0,1 rad (dihedral turun)
for sx in (-1, 1):
    shape = [(0, -1.2), (3.9, 0.9), (3.9, 2.6), (0, 3.9)]
    top, bot = [], []
    for u, v in shape:
        for lst, yy in ((top, 0.0), (bot, -0.22)):
            p = (sx * u + sx * 1.1, yy - 0.05, v - 0.3)
            lst.append(rotate(p, "z", sx * -0.1, (sx * 1.1, 0, 0)))
    verts = [TL(p) for p in top + bot]
    faces = [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, 4 + i, 4 + (i + 1) % 4, (i + 1) % 4) for i in range(4)]
    if sx < 0:
        faces = [tuple(reversed(f)) for f in faces]
    hull.add_geo(verts, faces, M["beige"])
    # garis jingga di tepi depan sayap (identitas Kestrel)
    for t0, t1 in ((0.05, 0.95),):
        p0 = (sx * (1.1 + 3.9 * t0), 0.0, -1.2 + 2.1 * t0 - 0.3)
        p1 = (sx * (1.1 + 3.9 * t1), 0.0, -1.2 + 2.1 * t1 - 0.3)
        q = [p0, p1, (p1[0], p1[1], p1[2] + 0.18), (p0[0], p0[1], p0[2] + 0.18)]
        q = [rotate((x, y - 0.05 + 0.006, z), "z", sx * -0.1, (sx * 1.1, 0, 0)) for x, y, z in q]
        f = (0, 1, 2, 3) if sx > 0 else (3, 2, 1, 0)
        hull.add_geo([TL(p) for p in q], [f], M["orange"])
    # kipas angkat tertanam
    fx, fz = sx * 2.9, 1.3
    torus(hull, 0.72, 0.08, fx, -0.13, fz, M["frame"], axis="y")
    cyl(hull, 0.7, 0.7, 0.06, fx, -0.16, fz, M["frame"], axis="y", seg=32)
    for k in range(4):
        box(hull, 1.3, 0.03, 0.08, fx, -0.11, fz, M["metal"], rot=("y", k * math.pi / 4, (fx, -0.11, fz)))
    # sirip ujung sayap dan lampu navigasi
    box(hull, 0.12, 0.8, 1.2, sx * 5.0, 0.0, 1.7, M["pale"])
    box(hull, 0.14, 0.14, 0.14, sx * 5.0, 0.44, 1.3, M["red"] if sx < 0 else M["green"])

# mesin di pangkal sayap
for sx in (-1, 1):
    x, y = sx * 1.75, 0.45
    cyl(hull, 0.55, 0.6, 3.6, x, y, 2.0, M["grey"], seg=32)
    cyl(hull, 0.5, 0.5, 0.06, x, y, 0.18, M["frame"], seg=32)
    for k in range(3):
        box(hull, 0.9, 0.04, 0.05, x, y, 0.22, M["metal"], rot=("z", k * math.pi / 3, (x, y, 0.22)))
    torus(hull, 0.56, 0.07, x, y, 0.2, M["pale"], axis="z")
    cyl(hull, 0.45, 0.62, 0.8, x, y, 4.2, M["burnt"], seg=32, cap0=False, cap1=False)
    cyl(hull, 0.44, 0.44, 0.05, x, y, 3.82, M["frame"], seg=32)
    for k in range(4):
        box(hull, 0.03, 0.09, 0.3, x + sx * 0.6, y, 1.0 + k * 0.6, M["frame"])

ob_hull = hull.finish(bevel=0.015)
ob_glass = glass.finish(smooth_angle=20)

# ===== objek 2: kaki pendarat dan tangga =====
gear = Part("SM_KS07S_Gear")
for x, z, top in ((0, -3.8, -0.45), (-1.75, 2.4, -0.1), (1.75, 2.4, -0.1)):
    L = top - (PAD_Y + 0.3)
    cyl(gear, 0.1, 0.1, L, x, (top + PAD_Y + 0.3) / 2, z, M["metal"], axis="y", seg=16)
    cyl(gear, 0.13, 0.13, 0.12, x, top - 0.1, z, M["orange"], axis="y", seg=16)
    box(gear, 0.55, 0.08, 0.9, x, PAD_Y + 0.04, z, M["frame"])
    # batang penopang
    cyl(gear, 0.04, 0.04, 0.9, x, top - 0.45, z + 0.35, M["metal"], axis="y", seg=10)
for k in range(4):
    box(gear, 0.4, 0.04, 0.5, -1.45, -0.35 - k * 0.38, -1.6, M["metal"])
box(gear, 0.04, 1.6, 0.04, -1.62, -1.1, -1.85, M["metal"])
box(gear, 0.04, 1.6, 0.04, -1.62, -1.1, -1.35, M["metal"])
ob_gear = gear.finish(bevel=0.006)

# ===== kotak tabrakan sederhana (Unreal: UCX_<nama mesh>_NN) =====
def ucx(name, x0, x1, y0, y1, z0, z1):
    p = Part(name)
    box(p, x1 - x0, y1 - y0, z1 - z0, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, M["frame"])
    o = p.finish()
    o.modifiers.clear()
    o.display_type = "WIRE"
    o.hide_render = True
    return o

ucx_objs = [
    ucx("UCX_SM_KS07S_Hull_00", -1.25, 1.25, -0.55, 1.1, -6.3, 4.7),     # badan
    ucx("UCX_SM_KS07S_Hull_01", -5.1, 5.1, -0.35, 0.05, -1.4, 3.8),      # sayap
    ucx("UCX_SM_KS07S_Hull_02", -2.4, 2.4, -0.15, 1.05, 0.15, 4.6),      # mesin
]

# ===== UV: smart project per objek (dasar untuk tekstur PBR berikutnya) =====
for ob in (ob_hull, ob_glass, ob_gear):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003)
    bpy.ops.object.mode_set(mode="OBJECT")

# kelompokkan dalam koleksi
col = bpy.data.collections.new("KS07S")
scene.collection.children.link(col)
for ob in [ob_hull, ob_glass, ob_gear] + ucx_objs:
    scene.collection.objects.unlink(ob)
    col.objects.link(ob)

# ---------- simpan .blend dan ekspor ----------
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "KS07S.blend"))

def select_only(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)

select_only([ob_hull, ob_glass, ob_gear] + ucx_objs)
bpy.ops.export_scene.fbx(
    filepath=os.path.join(OUT, "KS07S.fbx"), use_selection=True, apply_scale_options="FBX_SCALE_UNITS",
    axis_forward="-Z", axis_up="Y", use_mesh_modifiers=True, mesh_smooth_type="FACE",
    use_tspace=True, add_leaf_bones=False, bake_anim=False, path_mode="AUTO",
)
select_only([ob_hull, ob_glass, ob_gear])
bpy.ops.export_scene.gltf(
    filepath=os.path.join(OUT, "KS07S.glb"), export_format="GLB", use_selection=True, export_apply=True,
)

# ---------- ringkasan ----------
dg = bpy.context.evaluated_depsgraph_get()
tot = 0
for ob in (ob_hull, ob_glass, ob_gear):
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    tot += n
    print(f"{ob.name}: {n} segitiga, material {[m.name for m in ob.data.materials]}")
    ob.evaluated_get(dg).to_mesh_clear()
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for ob in (ob_hull, ob_gear):
    for v in ob.data.vertices:
        mn = Vector(map(min, mn, v.co)); mx = Vector(map(max, mx, v.co))
print(f"total {tot} segitiga; ukuran X {mx.x - mn.x:.2f} m, Y {mx.y - mn.y:.2f} m, Z {mx.z - mn.z:.2f} m")

# ---------- render pratinjau (Cycles CPU) ----------
if RENDER:
    # manusia 1,8 m untuk skala, di sisi tangga
    bpy.ops.mesh.primitive_cylinder_add(radius=0.25, depth=1.55, location=(1.9, 2.9, 0.775))
    figure = bpy.context.active_object
    figure.data.materials.append(mat("M_Preview_Suit", lin((0.85, 0.4, 0.12)), 0.6))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.15, location=(1.9, 2.9, 1.68))
    bpy.context.active_object.data.materials.append(mat("M_Preview_Helmet", (0.9, 0.9, 0.9), 0.2))
    # lantai
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(mat("M_Preview_Floor", lin((0.42, 0.43, 0.45)), 0.85))
    # langit dan cahaya
    w = bpy.data.worlds.new("Sky")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.72, 1)
    bg.inputs["Strength"].default_value = 0.6
    scene.world = w
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy = 3.5
    sun.data.angle = math.radians(2.0)
    sun.rotation_euler = (math.radians(50), 0, math.radians(140))
    scene.collection.objects.link(sun)

    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 48
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = 1280, 720
    scene.view_settings.view_transform = "AgX"
    for o in ucx_objs:
        o.hide_render = True

    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    cam.data.lens = 50
    scene.collection.objects.link(cam)
    scene.camera = cam
    target = Vector((0.2, 0, 1.6))
    views = {
        "depan-kiri": Vector((13.0, 11.0, 5.0)),
        "belakang-kanan": Vector((-13.5, -10.0, 6.0)),
        "atas": Vector((0.01, 0.0, 26.0)),
        "samping": Vector((0.2, 20.0, 2.2)),
    }
    for name, pos in views.items():
        cam.location = pos
        d = target - pos
        cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        scene.render.filepath = os.path.join(OUT, f"render-{name}.png")
        bpy.ops.render.render(write_still=True)
        print("render", scene.render.filepath)
