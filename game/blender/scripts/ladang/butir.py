"""Isi kotak panen selain jagung: karung goni pelapis kotak dengan bibir terlipat, dan permukaan biji-bijian.
python -E -s butir.py /tmp/out  ->  Butir.glb, T_Butir_{Gandum,Kedelai,Sorgum}_{Warna,Rinci}.webp
Tekstur bijinya dibuat dari ribuan biji 3D yang ditaburkan berlapis di ubin 10 cm yang menyambung, lalu dipotret tegak lurus.
Rinci: rg = normal, b = oklusi."""
import os
import sys

import bpy
import numpy as np
from PIL import Image

OUT = sys.argv[1]
UB = 0.10
os.makedirs(OUT, exist_ok=True)
BIJI = {   # setengah ukuran (panjang, lebar, tebal) m, warna sRGB, ragam, lapis
    "Gandum": ((0.0033, 0.00165, 0.0015), [(201, 152, 92), (184, 130, 72), (214, 170, 112), (168, 112, 60)], 1.35),
    "Kedelai": ((0.0040, 0.0036, 0.0034), [(222, 196, 142), (212, 182, 124), (230, 208, 160), (200, 172, 112)], 1.15),
    "Sorgum": ((0.0022, 0.0021, 0.0018), [(176, 98, 58), (154, 78, 46), (194, 122, 78), (206, 150, 108)], 1.15),
}


def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def bentuk(nama):
    """Satu biji di kerangkanya, dengan warna titik (alur gandum, mata kedelai, ujung sorgum)."""
    a, b, c = BIJI[nama][0]
    nu, nv = 24, 14
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    v = np.linspace(0, np.pi, nv + 1)
    X = np.array([[np.cos(q), np.sin(q) * np.cos(p), np.sin(q) * np.sin(p)] for q in v for p in u])
    P = X * (a, b, c)
    W = np.ones((len(X), 3))
    if nama == "Gandum":
        P[:, 1:] *= (1 - 0.22 * np.clip(X[:, :1], 0, 1) ** 2)
        al = np.exp(-(X[:, 1] / 0.20) ** 2) * (X[:, 2] > 0) * (1 - np.abs(X[:, 0]) ** 4)
        P[:, 2] -= 0.55 * c * al
        W *= (1 - 0.45 * al)[:, None]
        W *= (1 - 0.35 * np.clip((X[:, 0] - 0.80) / 0.2, 0, 1))[:, None]
    elif nama == "Kedelai":
        m = np.exp(-((X[:, 0] / 0.30) ** 2 + ((X[:, 2] - 0.15) / 0.12) ** 2)) * (X[:, 1] > 0)
        W = W * (1 - m[:, None]) + m[:, None] * np.array([0.22, 0.13, 0.08])
    else:
        m = np.clip((X[:, 0] - 0.86) / 0.10, 0, 1)
        W = W * (1 - m[:, None]) + m[:, None] * np.array([0.16, 0.10, 0.08])
    F = [(i * nu + j, i * nu + (j + 1) % nu, (i + 1) * nu + (j + 1) % nu, (i + 1) * nu + j) for i in range(nv) for j in range(nu)]
    return P, W, np.array(F)


def putar(g, n, rebah):
    q = g.normal(size=(n, 4))
    q[:, 1:3] *= rebah
    q /= np.linalg.norm(q, axis=1)[:, None]
    w, x, y, z = q.T
    return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], -1).reshape(n, 3, 3)


def tabur(nama, g):
    (a, b, c), warna, rapat = BIJI[nama]
    P, W, F = bentuk(nama)
    n = int(rapat * UB * UB / (np.pi * a * b))
    jr = 2 * np.sqrt(a * b) * 0.94
    V, C, Q = [], [], []
    k = 0
    for lap in range(4):
        p = g.random((n, 2)) * UB
        for _ in range(60):                                   # saling dorong supaya tidak bertumpuk, menyambung di tepi ubin
            d = p[:, None] - p[None]
            d -= UB * np.round(d / UB)
            r = np.linalg.norm(d, axis=-1) + np.eye(n)
            p += (d / r[..., None] * (np.clip(jr - r, 0, None) * 0.25 * (1 - np.eye(n)))[..., None]).sum(1)
        p %= UB
        R = putar(g, n, 0.42)
        z = lap * c * 1.35 + g.normal(0, c * 0.40, n)
        w = lin(np.array(warna)[g.integers(0, len(warna), n)]) * g.uniform(0.78, 1.16, (n, 1))
        sk = g.uniform(0.86, 1.10, n)
        for i in range(n):
            A = (P * sk[i]) @ R[i].T
            for dx in (-UB, 0, UB):
                for dy in (-UB, 0, UB):
                    x, y = p[i] + (dx, dy)
                    if -a < x < UB + a and -a < y < UB + a:
                        V.append(A + (x, y, z[i]))
                        C.append(W * w[i])
                        Q.append(F + k)
                        k += len(P)
    return np.concatenate(V), np.concatenate(C), np.concatenate(Q)


def simpul_bahan(nama, isi):
    m = bpy.data.materials.new(nama)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    o = t.nodes.new("ShaderNodeOutputMaterial")
    e = t.nodes.new("ShaderNodeEmission")
    t.links.new(e.outputs[0], o.inputs[0])
    isi(t, e.inputs[0])
    return m


def b_warna(t, ke):
    a = t.nodes.new("ShaderNodeVertexColor")
    a.layer_name = "C"
    t.links.new(a.outputs[0], ke)


def b_rinci(t, ke):
    g = t.nodes.new("ShaderNodeNewGeometry")
    s = t.nodes.new("ShaderNodeSeparateXYZ")
    k = t.nodes.new("ShaderNodeCombineXYZ")
    ao = t.nodes.new("ShaderNodeAmbientOcclusion")
    ao.inputs["Distance"].default_value = 0.012
    ao.samples = 4
    t.links.new(g.outputs["Normal"], s.inputs[0])
    for i in range(2):
        q = t.nodes.new("ShaderNodeMath")
        q.operation = "MULTIPLY_ADD"
        q.inputs[1].default_value = q.inputs[2].default_value = 0.5
        t.links.new(s.outputs[i], q.inputs[0])
        t.links.new(q.outputs[0], k.inputs[i])
    t.links.new(ao.outputs["AO"], k.inputs[2])
    t.links.new(k.outputs[0], ke)


def tekstur():
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 12
    sc.cycles.use_denoising = False
    sc.render.resolution_x = sc.render.resolution_y = 1024
    sc.render.film_transparent = False
    sc.render.image_settings.file_format = "PNG"
    kam = bpy.data.objects.new("K", bpy.data.cameras.new("K"))
    kam.data.type = "ORTHO"
    kam.data.ortho_scale = UB
    kam.location = (UB / 2, UB / 2, 0.2)
    kam.data.clip_start = 0.001
    sc.collection.objects.link(kam)
    sc.camera = kam
    b = {"Warna": simpul_bahan("w", b_warna), "Rinci": simpul_bahan("r", b_rinci)}
    for i, nama in enumerate(BIJI):
        V, C, F = tabur(nama, np.random.default_rng(40 + i))
        me = bpy.data.meshes.new(nama)
        me.vertices.add(len(V))
        me.vertices.foreach_set("co", V.ravel())
        me.loops.add(F.size)
        me.loops.foreach_set("vertex_index", F.ravel())
        me.polygons.add(len(F))
        me.polygons.foreach_set("loop_start", np.arange(len(F)) * 4)
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        me.update()
        ca = me.color_attributes.new("C", "FLOAT_COLOR", "POINT")
        ca.data.foreach_set("color", np.c_[C, np.ones(len(C))].ravel())
        o = bpy.data.objects.new(nama, me)
        sc.collection.objects.link(o)
        for j, bn in b.items():
            me.materials.clear()
            me.materials.append(bn)
            sc.view_settings.view_transform = "Standard" if j == "Warna" else "Raw"
            sc.render.filepath = f"{OUT}/x.png"
            bpy.ops.render.render(write_still=True)
            Image.open(f"{OUT}/x.png").convert("RGB").save(f"{OUT}/T_Butir_{nama}_{j}.webp", quality=92, method=6)
        bpy.data.objects.remove(o)
        print(nama, len(V))


def lingkar(hx, hz, r, n):
    """Persegi bersudut tumpul (dalam kotak, memutari tiang sudut)."""
    P = []
    for k, (sx, sz) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)]):
        for a in np.linspace(0, np.pi / 2, n):
            w = a + k * np.pi / 2
            P.append((sx * (hx - r) + r * np.cos(w), sz * (hz - r) + r * np.sin(w)))
    P = np.array(P)
    Q = []                                                    # sisi lurus dibagi supaya lipatannya halus
    for i in range(len(P)):
        a, b = P[i], P[(i + 1) % len(P)]
        m = max(1, int(np.linalg.norm(b - a) / (0.016 if n > 4 else 0.06)))
        Q += [a + (b - a) * j / m for j in range(m)]
    return np.array(Q)


def karung(n, g):
    """Profil dari dasar, naik di dalam papan, melipat lewat bibir kotak, lalu menjuntai di luar."""
    A = lingkar(0.292, 0.192, 0.046, n)
    B = lingkar(0.3175, 0.2175, 0.016, n)
    s = np.linspace(0, 1, len(A), endpoint=False)
    s2 = np.linspace(0, 1, len(B), endpoint=False)
    # B disamakan jumlah titiknya dengan A menurut sudut
    ang = lambda P: np.unwrap(np.arctan2(P[:, 1] / 0.2, P[:, 0] / 0.3))
    a, b = ang(A), ang(B)
    Bx = np.stack([np.interp(a, np.r_[b - 2 * np.pi, b, b + 2 * np.pi], np.tile(B[:, i], 3)) for i in range(2)], -1)
    ph = g.random(4) * 6.28
    gel = 0.5 * np.sin(2 * np.pi * 9 * s + ph[0]) + 0.3 * np.sin(2 * np.pi * 17 * s + ph[1]) + 0.2 * np.sin(2 * np.pi * 31 * s + ph[2])
    ke = A / np.linalg.norm(A, axis=1)[:, None]
    bar = []
    for y, f, lip in [(0.022, 0, 0.0), (0.07, 0, 0.4), (0.12, 0, 0.6), (0.165, 0, 0.8), (0.190, 0.02, 0.7), (0.2005, 0.30, 0.5), (0.2030, 0.62, 0.4), (0.1985, 0.96, 0.5), (0.185, 1.0, 0.8), (0.165, 1.0, 1.0), (0.148, 1.0, 1.3)]:
        P = A * (1 - f) + Bx * f
        dalam = f < 0.5
        P = P + ke * (gel * 0.0028 * lip * (-1 if dalam else 1) + (0.0 if dalam else 0.0026 * lip))[:, None]
        yy = y + (gel * 0.0015 * lip if 0.19 < y else 0) + (0.007 * gel if y < 0.15 and f == 1.0 else 0)
        bar.append(np.c_[P[:, 0], np.broadcast_to(yy, len(P)), P[:, 1]])
    V = np.concatenate(bar)
    m = len(A)
    F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(bar) - 1) for j in range(m)]
    pj = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]
    ti = np.r_[0, np.cumsum([np.linalg.norm(bar[i + 1] - bar[i], axis=1).mean() for i in range(len(bar) - 1)])]
    uv = np.c_[np.tile(pj, len(bar)), np.repeat(ti, m)]
    return V, np.array(F), uv, np.zeros((len(V), 2))


def gunduk(n, g):
    A = lingkar(0.290, 0.190, 0.044, n)
    m = len(A)
    V, uv2 = [], []
    k = [0.0, 0.25, 0.5, 0.75, 0.92, 1.0] if n > 4 else [0.0, 0.55, 1.0]
    ph = g.random(6) * 6.28
    for r in k:
        P = A * r
        d = (1 - r ** 2.2) * (1 + 0.14 * np.sin(P[:, 0] * 21 + ph[0]) * np.cos(P[:, 1] * 27 + ph[1]) + 0.08 * np.sin(P[:, 0] * 47 + P[:, 1] * 38 + ph[2]))
        V.append(np.c_[P[:, 0], np.zeros(m), P[:, 1]])
        uv2.append(np.c_[np.ones(m), 1 - np.clip(d, 0, 1.3)])      # UV2.y glTF dibalik jadi d di Godot
    V, uv2 = np.concatenate(V), np.concatenate(uv2)
    F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m)[::-1] for i in range(len(k) - 1) for j in range(m)]
    return V, np.array(F), V[:, [0, 2]], uv2


def model():
    bpy.ops.object.select_all(action="SELECT")
    for l, n in enumerate((7, 3)):
        g = np.random.default_rng(5)
        a, b = karung(n, g), gunduk(n, g)
        V = np.concatenate([a[0], b[0]])
        F = np.concatenate([a[1], b[1] + len(a[0])])
        uv, uv2 = np.concatenate([a[2], b[2]]), np.concatenate([a[3], b[3]])
        me = bpy.data.meshes.new(f"Butir_LOD{l}")
        me.from_pydata(np.c_[V[:, 0], -V[:, 2], V[:, 1]].tolist(), [], F.tolist())
        me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
        for nm, q in (("UVMap", uv), ("UV2", uv2)):
            la = me.uv_layers.new(name=nm)
            la.data.foreach_set("uv", q[F.ravel()].ravel())
        me.update()
        o = bpy.data.objects.new(f"Butir_LOD{l}", me)
        bpy.context.scene.collection.objects.link(o)
        print(o.name, len(F) * 2)
    for o in bpy.context.scene.objects:
        o.select_set(o.name.startswith("Butir"))
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/Butir.glb", use_selection=True, export_yup=True, export_materials="NONE", export_normals=True)
    bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/Butir.blend")


bpy.ops.wm.read_factory_settings(use_empty=True)
if "model" not in sys.argv:
    tekstur()
model()
