"""Gambar layar iklan kawasan cyberpunk: delapan iklan karangan sendiri yang dirender di Blender, dan dua pita teks berjalan.

python -E -s kawasan_iklan.py <folder>      menulis T_Iklan.webp (2048 x 2304)

Susunan: baris atas empat iklan tegak 512 x 1024; di bawahnya dua baris masing-masing dua iklan lebar 1024 x 512; paling bawah dua pita 2048 x 128.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector
from PIL import Image

H = "/home/claude/interstellia/game/godot/assets/huruf/"
TEBAL, BIASA = H + "InterDisplay-SemiBold.otf", H + "Inter-Medium.otf"


def lin(c):
    return tuple((x / 255) ** 2.2 for x in c)


def mulai(w, h, latar, latar2=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - High Contrast"
    c = bpy.data.cameras.new("c")
    c.type = "ORTHO"
    c.ortho_scale = max(w, h) / 512 * 2 if h > w else 4.0
    o = bpy.data.objects.new("c", c)
    o.location = (0, -12, 0)
    o.rotation_euler = (math.pi / 2, 0, 0)
    sc.collection.objects.link(o)
    sc.camera = o
    wo = bpy.data.worlds.new("w")
    sc.world = wo
    wo.use_nodes = True
    wo.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.025, 1)
    # latar bergradasi memancar
    m = bpy.data.materials.new("latar")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    g = t.nodes.new("ShaderNodeTexGradient")
    g.gradient_type = "SPHERICAL"
    tc = t.nodes.new("ShaderNodeTexCoord")
    mp = t.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.42, 1, 0.34 if h > w else 0.6)
    r = t.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*lin(latar), 1)
    r.color_ramp.elements[1].color = (*lin(latar2 or latar), 1)
    e = t.nodes.new("ShaderNodeEmission")
    u = t.nodes.new("ShaderNodeOutputMaterial")
    t.links.new(tc.outputs["Object"], mp.inputs[0])
    t.links.new(mp.outputs[0], g.inputs[0])
    t.links.new(g.outputs[0], r.inputs[0])
    t.links.new(r.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], u.inputs[0])
    me = bpy.data.meshes.new("l")
    me.from_pydata([(-6, 0, -6), (6, 0, -6), (6, 0, 6), (-6, 0, 6)], [], [(0, 1, 2, 3)])
    me.materials.append(m)
    b = bpy.data.objects.new("l", me)
    b.location.y = 5
    sc.collection.objects.link(b)
    return sc


def bahan(warna, kasar=0.4, logam=0.0, nyala=0.0, kaca=0.0, lapis=0.0):
    m = bpy.data.materials.new("b")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lin(warna), 1)
    b.inputs["Roughness"].default_value = kasar
    b.inputs["Metallic"].default_value = logam
    b.inputs["Emission Color"].default_value = (*lin(warna), 1)
    b.inputs["Emission Strength"].default_value = nyala
    b.inputs["Transmission Weight"].default_value = kaca
    b.inputs["Coat Weight"].default_value = lapis
    return m


def taruh(ob, m, o=(0, 0, 0), rot=(0, 0, 0), sk=1.0, halus=True):
    ob.location, ob.rotation_euler = o, rot
    ob.scale = sk if isinstance(sk, tuple) else (sk, sk, sk)
    if m:
        ob.data.materials.clear()
        ob.data.materials.append(m)
    if halus and ob.type == "MESH":
        ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    return ob


def prim(f, **k):
    getattr(bpy.ops.mesh, "primitive_" + f + "_add")(**k)
    return bpy.context.active_object


def bubut(prof, n=64):
    p = np.array(prof, float)
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    V = [(r * math.cos(t), r * math.sin(t), z) for r, z in p for t in a]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(p) - 1) for i in range(n)]
    me = bpy.data.meshes.new("v")
    me.from_pydata(V, [], F)
    o = bpy.data.objects.new("v", me)
    bpy.context.scene.collection.objects.link(o)
    return o


def kurva(P, r, m, siklik=False):
    c = bpy.data.curves.new("k", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, 3
    s = c.splines.new("NURBS" if len(P) > 3 else "POLY")
    s.points.add(len(P) - 1)
    for q, p in zip(s.points, P):
        q.co = (*p, 1)
    if len(P) > 3:
        s.order_u, s.use_endpoint_u, s.use_cyclic_u = 4, True, siklik
    c.materials.append(m)
    o = bpy.data.objects.new("k", c)
    bpy.context.scene.collection.objects.link(o)
    return o


def tulis(s, x, z, h, warna, fon=TEBAL, kuat=2.4, rata="CENTER", y=-6, jarak=1.0):
    c = bpy.data.curves.new("t", "FONT")
    c.font = bpy.data.fonts.load(fon)
    c.body, c.size, c.align_x, c.space_character = s, h / 0.727, rata, jarak
    m = bpy.data.materials.new("t")
    m.use_nodes = True
    m.node_tree.nodes.clear()
    e = m.node_tree.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value, e.inputs[1].default_value = (*lin(warna), 1), kuat
    m.node_tree.links.new(e.outputs[0], m.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    c.materials.append(m)
    o = bpy.data.objects.new("t", c)
    o.location, o.rotation_euler = (x, y, z), (math.pi / 2, 0, 0)
    bpy.context.scene.collection.objects.link(o)
    return o


def cahaya(o, warna, daya, ukuran=1.5, ke=(0, 0, 0)):
    l = bpy.data.lights.new("a", "AREA")
    l.energy, l.color, l.size = daya, lin(warna), ukuran
    b = bpy.data.objects.new("a", l)
    b.location = o
    b.rotation_euler = (Vector(ke) - Vector(o)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(b)


def mi(sc):
    rng = np.random.default_rng(3)
    cahaya((-2, -4, 3), (255, 220, 180), 260), cahaya((3, -1, 2), (255, 80, 40), 260)
    miring = (0.42, 0, 0)
    ob = [bubut([(0.30, -0.62), (0.36, -0.60), (0.40, -0.50), (0.75, -0.20), (0.93, 0.12), (0.97, 0.30), (0.93, 0.31), (0.88, 0.12), (0.70, -0.14), (0.0, -0.3)])]
    taruh(ob[0], bahan((24, 34, 70), 0.12, lapis=1), rot=miring)
    k = lambda p: tuple((np.array([[1, 0, 0], [0, math.cos(0.42), -math.sin(0.42)], [0, math.sin(0.42), math.cos(0.42)]]) @ np.array(p)))
    s = prim("circle", vertices=64, radius=0.90, fill_type="NGON")
    taruh(s, bahan((150, 60, 14), 0.08, lapis=1), k((0, 0, 0.13)), miring)
    mm = bahan((250, 214, 130), 0.35)
    for i in range(46):
        a, R = rng.uniform(0, 6.28), rng.uniform(0.10, 0.62)
        c = np.array([rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)])
        P = [k((c[0] + R * math.cos(a + t) * (0.8 + 0.2 * math.sin(3 * t + i)), c[1] + R * math.sin(a + t), 0.15 + 0.10 * rng.random() + 0.05 * math.sin(t * 3 + i))) for t in np.linspace(0, rng.uniform(2.5, 5.5), 12)]
        kurva(P, 0.024, mm)
    for x, y, r in ((-0.42, -0.30, 0.3), (-0.18, -0.52, -0.2)):
        taruh(prim("uv_sphere", segments=32, ring_count=16), bahan((250, 244, 232), 0.3), k((x, y, 0.27)), miring, (0.20, 0.15, 0.10))
        taruh(prim("uv_sphere", segments=32, ring_count=16), bahan((255, 140, 10), 0.15, lapis=1), k((x, y - 0.02, 0.33)), miring, (0.105, 0.085, 0.07))
    for i in range(16):
        taruh(prim("torus", major_radius=0.05, minor_radius=0.014), bahan((90, 170, 40), 0.4), k((rng.uniform(0.0, 0.55), rng.uniform(-0.35, 0.35), 0.31 + rng.uniform(0, 0.03))), (0.42 + rng.uniform(-.4, .4), rng.uniform(-.4, .4), 0))
    for d in (0, 0.16):
        kurva([(0.25 + d, -0.7, 0.05), (1.05 + d, -1.1, 1.5)], 0.035, bahan((170, 24, 16), 0.2, lapis=1))
    tulis("NIGHT OWL", 0, 1.42, 0.24, (255, 214, 150)), tulis("NOODLES", 0, 1.06, 0.27, (255, 90, 40))
    tulis("OPEN TILL THE", 0, -1.40, 0.12, (255, 230, 200), BIASA), tulis("LIGHTS COME ON", 0, -1.60, 0.12, (255, 230, 200), BIASA)


def hujan(sc):
    rng = np.random.default_rng(6)
    cahaya((-2.5, -3, 2), (180, 240, 255), 200), cahaya((2.5, 1, 1), (60, 255, 200), 400), cahaya((0, 3, -1), (40, 160, 255), 200)
    b = bubut([(0.0, -1.0), (0.42, -1.0), (0.48, -0.94), (0.48, -0.10), (0.44, 0.10), (0.20, 0.26), (0.17, 0.30), (0.17, 0.46), (0.0, 0.46)])
    taruh(b, bahan((190, 240, 235), 0.02, kaca=1.0))
    i = bubut([(0.0, -0.93), (0.40, -0.93), (0.42, -0.88), (0.42, -0.20), (0.0, -0.20)])
    taruh(i, bahan((20, 190, 170), 0.05, nyala=0.8, kaca=0.3))
    taruh(bubut([(0.0, 0.42), (0.20, 0.42), (0.22, 0.45), (0.22, 0.78), (0.20, 0.81), (0.0, 0.81)]), bahan((20, 24, 26), 0.25, 1.0))
    w = bahan((230, 255, 255), 0.02, kaca=1.0)
    for _ in range(150):
        x, z = rng.uniform(-1, 1), rng.uniform(-1.35, 1.3)
        taruh(prim("uv_sphere", segments=12, ring_count=8), w, (x, rng.uniform(-2.2, -0.8), z), (0, 0, 0), (0.012 + 0.018 * rng.random() ** 2, 0.02, 0.03 + 0.05 * rng.random()))
    tulis("PETRICHOR", 0, 1.38, 0.235, (190, 255, 240)), tulis("REMEMBER RAIN", 0, -1.55, 0.15, (150, 240, 230), BIASA)


def tangan(sc):
    cahaya((-2.5, -3, 2.5), (255, 230, 210), 320), cahaya((3, 0, 1), (255, 110, 30), 420), cahaya((-3, 1, -1), (60, 140, 255), 260)
    kr, ht, nl = bahan((210, 205, 200), 0.16, 1.0), bahan((24, 24, 28), 0.35, 0.6), bahan((255, 120, 20), 0.3, nyala=6)

    def ruas(p, q, r, m):
        p, q = Vector(p), Vector(q)
        d = q - p
        o = prim("cylinder", vertices=32, radius=1, depth=1)
        taruh(o, m, (p + q) / 2, d.to_track_quat("Z", "Y").to_euler(), (r, r, d.length * 0.80))
        taruh(prim("uv_sphere", segments=24, ring_count=12), ht, p, (0, 0, 0), r * 1.05)
        return q
    taruh(prim("cube"), kr, (0, 0, -0.55), (0, 0, 0), (0.42, 0.15, 0.42), False).modifiers.new("b", "BEVEL").width = 0.25
    taruh(prim("cylinder", vertices=48), ht, (0, 0, -1.10), (0, 0, 0), (0.24, 0.16, 0.22))
    for i, (x, l, a) in enumerate(((-0.33, 0.40, -0.16), (-0.12, 0.47, -0.05), (0.10, 0.45, 0.05), (0.31, 0.36, 0.17))):
        p = (x, 0, -0.12)
        for j, k in enumerate((1.0, 0.72, 0.55)):
            b = 0.10 + 0.24 * j + 0.03 * i
            q = (p[0] + math.sin(a) * l * k * math.cos(b), p[1] - l * k * math.sin(b), p[2] + l * k * math.cos(b))
            ruas(p, q, 0.082 - 0.010 * j, kr)
            p = q
        taruh(prim("uv_sphere", segments=24, ring_count=12), kr, p, (0, 0, 0), 0.066)
    p = (0.42, -0.05, -0.65)
    for q in ((0.72, -0.16, -0.38), (0.86, -0.30, -0.12)):
        ruas(p, q, 0.09, kr)
        p = q
    taruh(prim("uv_sphere", segments=24, ring_count=12), kr, p, (0, 0, 0), 0.075)
    taruh(prim("torus", major_radius=0.12, minor_radius=0.02), nl, (0, -0.17, -0.50), (math.pi / 2, 0, 0))
    tulis("CLASP", 0, 1.32, 0.36, (255, 190, 120)), tulis("HANDS THAT LISTEN", 0, -1.62, 0.125, (255, 220, 190), BIASA)


def ngengat(sc):
    from kawasan_cyber import lengkung
    A = [(0.05, 0.10), (0.35, 0.62), (0.95, 0.86), (1.20, 0.72), (0.98, 0.28), (0.55, 0.02), (0.05, 0.0)]
    B = [(0.05, -0.02), (0.60, -0.06), (0.80, -0.32), (0.62, -0.62), (0.70, -1.05), (0.58, -1.28), (0.48, -0.95), (0.30, -0.52), (0.05, -0.22)]
    for t in range(9):
        s = 0.72 * (1 - t * 0.10)
        w = [(170, 255, 90), (120, 255, 140), (80, 240, 200), (80, 200, 255), (120, 140, 255), (170, 100, 255), (220, 80, 240), (255, 80, 190), (255, 90, 120)][t]
        m = bahan(w, nyala=3.0 - t * 0.15)
        for sg in (-1, 1):
            for P in (A, B):
                q = lengkung(P, 0.14)
                kurva([(sg * x * s, -1 - t * 0.02, 0.10 + y * s) for x, y in q], 0.012, m)
    taruh(prim("uv_sphere"), bahan((255, 240, 220), nyala=2), (0, -1.4, 0.02), (0, 0, 0), (0.05, 0.05, 0.26))
    tulis("LUNA MOTH", 0, 1.36, 0.25, (210, 160, 255)), tulis("LIVE EVERY NIGHT", 0, -1.40, 0.135, (200, 255, 160), BIASA), tulis("FOURTH FLOOR, NO SIGN", 0, -1.62, 0.085, (160, 150, 200), BIASA)


def kapsul(sc):
    cahaya((-3, -4, 3), (200, 220, 255), 160)
    ck, dl = bahan((214, 220, 226), 0.3), bahan((255, 190, 110), nyala=2.6)
    for j in range(3):
        for i in range(5):
            x, z = -1.72 + i * 0.52, 0.62 - j * 0.56
            taruh(prim("cube"), ck, (x, 0.6, z), (0, 0, 0), (0.25, 0.5, 0.265), False).modifiers.new("b", "BEVEL").width = 0.12
            o = prim("cube")
            taruh(o, dl if (i * 3 + j * 5) % 4 else bahan((30, 40, 60), 0.2), (x, 0.09, z), (0, 0, 0), (0.17, 0.02, 0.17), False)
            o.modifiers.new("b", "BEVEL").width = 0.3
    tulis("CAPSULE", 1.32, 0.42, 0.21, (190, 226, 255)), tulis("INN", 1.32, 0.10, 0.21, (255, 120, 90))
    tulis("SLEEP SIX HOURS", 1.32, -0.28, 0.085, (230, 240, 255), BIASA), tulis("PAY FOR FOUR", 1.32, -0.44, 0.085, (230, 240, 255), BIASA)


def tenaga(sc):
    cahaya((-2, -4, 3), (255, 255, 255), 200), cahaya((2, 1, 2), (120, 255, 60), 300)
    for i, x in enumerate((-1.45, -1.05, -0.65)):
        taruh(prim("cylinder", vertices=48), bahan((30, 32, 36), 0.25, 0.8), (x, 0, -0.05), (0, 0.22, 0), (0.16, 0.16, 0.52))
        taruh(prim("cylinder", vertices=48), bahan((120, 230, 30), nyala=1.3), (x - 0.02, 0, -0.16 + 0.08 * i), (0, 0.22, 0), (0.165, 0.165, 0.14 + 0.07 * i))
        taruh(prim("cylinder", vertices=48), bahan((220, 220, 215), 0.2, 1.0), (x + 0.12, 0, 0.50), (0, 0.22, 0), (0.07, 0.07, 0.05))
    tulis("HALCYON", 0.80, 0.22, 0.34, (240, 255, 220)), tulis("POWER", 0.80, -0.20, 0.34, (170, 255, 60)), tulis("SWAP IN NINE SECONDS", 0.80, -0.56, 0.11, (220, 240, 210), BIASA)


def mata(sc):
    n = 512
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]
    r, a = np.hypot(x, y), np.arctan2(y, x)
    rng = np.random.default_rng(2)
    f = sum(rng.uniform(0.3, 1) * np.sin(a * k + rng.uniform(0, 6) + 2 * np.sin(r * 9 + k)) for k in rng.integers(20, 160, 26)) / 6
    c = np.stack([0.02 + 0.05 * r, 0.45 + 0.3 * f, 0.55 + 0.3 * f], -1) * np.clip((r - 0.30) * 6, 0, 1)[..., None]
    c += np.stack([1.0 + 0 * r, 0.55 + 0.2 * f, 0.10 + 0 * r], -1) * (np.exp(-((r - 0.44) / 0.10) ** 2))[..., None] * 0.9
    c *= np.clip((0.97 - r) * 9, 0, 1)[..., None]
    im = bpy.data.images.new("iris", n, n)
    im.pixels = np.dstack([np.clip(c, 0, 1), np.ones((n, n))]).astype(np.float32).ravel()
    m = bpy.data.materials.new("iris")
    m.use_nodes = True
    t = m.node_tree
    q = t.nodes.new("ShaderNodeTexImage")
    q.image = im
    e = t.nodes.new("ShaderNodeEmission")
    e.inputs[1].default_value = 1.8
    t.links.new(q.outputs[0], e.inputs[0])
    t.links.new(e.outputs[0], t.nodes["Material Output"].inputs[0])
    taruh(prim("uv_sphere", segments=64, ring_count=32), bahan((226, 214, 206), 0.15, lapis=1), (-0.95, 1.2, 0), (0, 0, 0), 1.25)
    p = prim("circle", vertices=96, radius=0.66, fill_type="NGON")
    taruh(p, m, (-0.95, -0.16, 0.02), (math.pi / 2, 0, 0))
    kl = bahan((120, 74, 56), 0.5)
    for sg, tt in ((1, 0.60), (-1, 0.46)):                    # kelopak
        P = np.linspace(-1.35, 1.35, 40)
        V, F = [], []
        for i, u in enumerate(P):
            zt = sg * tt * max(1 - (u / 1.28) ** 2, 0) ** 0.6
            V += [(-0.95 + u, -0.42, zt), (-0.95 + u, -0.52, zt + sg * 0.05), (-0.95 + u, -0.40, sg * 1.6)]
        for i in range(39):
            for j in range(2):
                F.append((i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j))
        me = bpy.data.meshes.new("k")
        me.from_pydata(V, [], F)
        o = bpy.data.objects.new("k", me)
        bpy.context.scene.collection.objects.link(o)
        taruh(o, kl)
        hb = bahan((8, 6, 6), 0.5)
        for u in np.linspace(-1.15, 1.15, 34 if sg > 0 else 22):
            zt = sg * tt * max(1 - (u / 1.28) ** 2, 0) ** 0.6
            l = 0.30 if sg > 0 else 0.13
            kurva([(-0.95 + u, -0.50, zt), (-0.95 + u * 1.06, -0.75, zt + sg * l * 0.35), (-0.95 + u * 1.16, -0.86, zt + sg * l * 0.9), (-0.95 + u * 1.20, -0.88, zt + sg * l)], 0.011, hb)
    cahaya((-2, -4, 2.5), (255, 200, 180), 160), cahaya((1.5, -2, 0.5), (150, 200, 255), 60, ke=(-0.9, 0, 0))
    tulis("SECOND", 1.12, 0.28, 0.24, (255, 220, 170)), tulis("SIGHT", 1.12, -0.06, 0.24, (120, 240, 255)), tulis("SEE IN THE DARK", 1.12, -0.40, 0.095, (230, 230, 230), BIASA)


def cuaca(sc):
    for i in range(9):
        r = 0.86 - i * 0.075
        w = [(60, 220, 255), (90, 160, 255)][i % 2]
        kurva([(-1.05 + r * math.cos(a), -1, r * math.sin(a)) for a in np.linspace(0, 2 * np.pi, 41)], 0.008 if i else 0.02, bahan(w, nyala=2.5 if i < 2 else 0.9))
    for a in np.linspace(0, 2 * np.pi, 25)[:-1]:
        kurva([(-1.05 + 0.26 * math.cos(a), -1, 0.26 * math.sin(a)), (-1.05 + 0.86 * math.cos(a), -1, 0.86 * math.sin(a))], 0.005, bahan((60, 120, 200), nyala=0.8))
    taruh(prim("uv_sphere"), bahan((255, 240, 200), nyala=8), (-1.05, -1.1, 0), (0, 0, 0), 0.06)
    kurva([(-1.05 + 0.70 * math.cos(a), -1.2, 0.70 * math.sin(a)) for a in np.linspace(3.6, 5.2, 16)], 0.05, bahan((255, 70, 140), nyala=3))
    tulis("SPIN WEATHER", 0.86, 0.36, 0.215, (190, 240, 255)), tulis("SHOWERS TONIGHT", 0.86, 0.02, 0.15, (255, 120, 180)), tulis("BRING A COAT", 0.86, -0.28, 0.15, (240, 240, 240), BIASA)


IKLAN = [(mi, 0, 0, (30, 4, 4), (170, 30, 10)), (hujan, 1, 0, (2, 16, 24), (10, 90, 100)), (tangan, 2, 0, (14, 10, 22), (90, 40, 30)), (ngengat, 3, 0, (6, 3, 18), (34, 12, 60)),
         (kapsul, 0, 1, (6, 14, 34), (30, 70, 120)), (tenaga, 1, 1, (4, 14, 8), (24, 70, 20)), (mata, 0, 2, (10, 6, 10), (40, 16, 20)), (cuaca, 1, 2, (3, 8, 24), (10, 30, 70))]
PITA = ["LANE 4 CLOSED FOR LAMP SERVICE   *   LOST: ONE GREY CAT, ANSWERS TO VOLTAGE   *   BATTERY SWAP HALF PRICE UNTIL SHIFT CHANGE",
        "THE AXIS LIGHT DIMS AT NINE   *   HOT BROTH ON LEVEL ONE   *   KEEP THE STEAM VENTS CLEAR   *   ROOMS FROM 11 A NIGHT"]

if __name__ == "__main__":
    folder = sys.argv[1]
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    pilih = sys.argv[2].split(",") if len(sys.argv) > 2 else None
    for f, k, b, w1, w2 in IKLAN:
        if pilih and f.__name__ not in pilih:
            continue
        sc = mulai(*((512, 1024) if b == 0 else (1024, 512)), w1, w2)
        f(sc)
        sc.render.filepath = f"/tmp/iklan/{f.__name__}.png"
        bpy.ops.render.render(write_still=True)
    A = Image.new("RGB", (2048, 2304))
    for f, k, b, *_ in IKLAN:
        A.paste(Image.open(f"/tmp/iklan/{f.__name__}.png").convert("RGB"), (k * 512, 0) if b == 0 else (k * 1024, 1024 + (b - 1) * 512))
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(A)
    for i, t in enumerate(PITA):
        y = 2048 + i * 128
        u = 72
        while d.textlength(t + "   *   ", font=ImageFont.truetype(TEBAL, u)) > 2048:
            u -= 1
        d.text((8, y + 64), t, font=ImageFont.truetype(TEBAL, u), fill=[(255, 170, 40), (90, 230, 255)][i], anchor="lm")
    A.save(os.path.join(folder, "T_Iklan.webp"), quality=93)
