"""Alat bantu geometri untuk aset hard-surface Interstellia (dipakai ulang oleh aset lain).

Sumbu: hidung +X, kiri +Y, atas +Z, satuan meter, tanah di Z = 0.
Tiap muka membawa nomor bahan (atribut "mid"), dipakai pelukis tekstur untuk memilih cat, logam, karet, dan seterusnya.
"""
import math

import bpy  # harus sebelum bmesh dan mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector

# Nomor bahan (mid). Pelukis tekstur (tekstur.py) memakai nomor yang sama.
MID = {
    "cat": 1,        # cat badan terang
    "gelap": 2,      # panel pelindung panas gelap
    "jingga": 3,     # cat aksen
    "logam": 4,      # logam polos (titanium)
    "baja": 5,       # logam gelap mesin
    "krom": 6,       # batang hidrolik
    "nosel": 7,      # logam terbakar
    "karet": 8,      # karet, selang
    "komposit": 9,   # komposit hitam doff
    "kain": 10,      # jok, sabuk
    "interior": 11,  # cat dalam kokpit
    "layar": 12,     # layar menyala
    "lampu": 13,     # lampu putih
    "merah": 14,
    "hijau": 15,
    "panas": 16,     # cincin pembakar menyala
    "sabuk": 17,
    "tombol": 18,
    "kaca": 19,
    "nyala": 20,     # tombol dan garis lampu kokpit yang redup
}


def pchip(xs, ys, x):
    """Interpolasi monoton (tanpa lonjakan). xs naik."""
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(xs, ys)(x)


def new_obj(name, verts, faces, mid=1, mids=None, col=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    a = me.attributes.new("mid", "INT", "FACE")
    if mids is None:
        mids = [MID[mid] if isinstance(mid, str) else mid] * len(me.polygons)
    else:
        mids = [MID[m] if isinstance(m, str) else m for m in mids]
    a.data.foreach_set("value", mids)
    ob = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(ob)
    return ob


def fix_normals(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def apply_mods(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    old = ob.data
    ob.modifiers.clear()
    ob.data = me
    bpy.data.meshes.remove(old)
    return ob


def bevel(ob, w, seg=2, angle=30):
    if w > 0:
        m = ob.modifiers.new("b", "BEVEL")
        m.width = w
        m.segments = seg
        m.limit_method = "ANGLE"
        m.angle_limit = math.radians(angle)
        m.use_clamp_overlap = True
        m.miter_outer = "MITER_ARC"
        apply_mods(ob)
    return ob


def luas(me):
    return sum(p.area for p in me.polygons)


def boolean(ob, cutter, op="DIFFERENCE", hapus=True):
    """Boolean dengan pemeriksaan: bila hasilnya runtuh, coba solver lain atau geser pemotong sepersekian milimeter."""
    awal = luas(ob.data)
    dg = bpy.context.evaluated_depsgraph_get
    for solver, geser in (("EXACT", 0), ("MANIFOLD", 0), ("EXACT", .0004), ("EXACT", -.0007), ("MANIFOLD", .0004)):
        cutter.data.transform(Matrix.Translation((geser, geser * .7, geser * .5)))
        m = ob.modifiers.new("bool", "BOOLEAN")
        m.object = cutter
        m.operation = op
        m.solver = solver
        d = dg()
        d.update()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(d), preserve_all_data_layers=True, depsgraph=d)
        ob.modifiers.clear()
        ok = luas(me) > awal * .85 if op == "DIFFERENCE" and ob.name.startswith("badan") else luas(me) > 1e-4
        if ok:
            lama = ob.data
            ob.data = me
            bpy.data.meshes.remove(lama)
            break
        bpy.data.meshes.remove(me)
    else:
        raise RuntimeError(f"boolean gagal: {ob.name} dengan {cutter.name}")
    if hapus:
        buang(cutter)
    return ob


def buang(ob):
    me = ob.data
    bpy.data.objects.remove(ob)
    if me.users == 0:
        bpy.data.meshes.remove(me)


def salin(ob, name):
    o = ob.copy()
    o.data = ob.data.copy()
    o.name = name
    bpy.context.scene.collection.objects.link(o)
    return o


def ubah(ob, M):
    ob.data.transform(M)
    if M.determinant() < 0:
        ob.data.flip_normals()
    return ob


def cermin(ob, name):
    """Salinan cermin kiri ke kanan (Y dibalik). UV ikut sama, jadi tekstur dipakai bersama."""
    return ubah(salin(ob, name), Matrix.Scale(-1, 4, Vector((0, 1, 0))))


def gabung(name, obs):
    """Satukan beberapa objek menjadi satu (atribut mid dan UV dipertahankan)."""
    obs = [o for o in obs if o]
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    with bpy.context.temp_override(active_object=obs[0], selected_editable_objects=obs, object=obs[0]):
        bpy.ops.object.join()
    obs[0].name = name
    obs[0].data.name = name
    obs[0].select_set(False)
    return obs[0]


# ---------- bentuk dasar ----------
def basis(d, up=None):
    d = Vector(d).normalized()
    up = Vector(up) if up else (Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0)))
    a = d.cross(up).normalized()
    b = a.cross(d).normalized()
    return a, b, d


def kotak(name, size, center=(0, 0, 0), mid="logam", rot=None, bev=0.0, seg=2):
    sx, sy, sz = (s / 2 for s in size)
    v = [(x * sx, y * sy, z * sz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    ob = new_obj(name, v, f, mid)
    fix_normals(ob)
    if bev:
        bevel(ob, bev, seg)
    M = Matrix.Translation(Vector(center))
    if rot is not None:
        M = M @ (rot.to_4x4() if hasattr(rot, "to_4x4") else rot)
    return ubah(ob, M)


def prisma(name, poly, h0, h1, axis="z", mid="logam", bev=0.0, seg=2, origin=None):
    """Poligon 2D ditarik lurus. axis z: (x,y), axis y: (x,z), axis x: (y,z)."""
    def p3(p, h):
        return {"z": (p[0], p[1], h), "y": (p[0], h, p[1]), "x": (h, p[0], p[1])}[axis]
    n = len(poly)
    v = [p3(p, h0) for p in poly] + [p3(p, h1) for p in poly]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    f += [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    ob = fix_normals(new_obj(name, v, f, mid))
    if bev:
        bevel(ob, bev, seg)
    if origin is not None:
        ubah(ob, Matrix.Translation(Vector(origin)))
    return ob


def silinder(name, p0, p1, r0, r1=None, n=24, mid="logam", bev=0.0, seg=2, tutup=True):
    r1 = r0 if r1 is None else r1
    p0, p1 = Vector(p0), Vector(p1)
    a, b, d = basis(p1 - p0)
    v = []
    for p, r in ((p0, r0), (p1, r1)):
        for i in range(n):
            t = 2 * math.pi * i / n
            v.append(p + a * (r * math.cos(t)) + b * (r * math.sin(t)))
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    if tutup:
        f += [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    ob = fix_normals(new_obj(name, v, f, mid))
    if bev:
        bevel(ob, bev, seg)
    return ob


def bubut(name, prof, p0=(0, 0, 0), d=(1, 0, 0), n=32, mid="logam", tertutup=False, mids=None):
    """Benda putar: prof = [(jarak sepanjang d, jari-jari)], tertutup = cincin (profil melingkar tertutup)."""
    a, b, d = basis(d)
    p0 = Vector(p0)
    v = []
    for s, r in prof:
        for i in range(n):
            t = 2 * math.pi * i / n
            v.append(p0 + d * s + a * (r * math.cos(t)) + b * (r * math.sin(t)))
    f, fm = [], []
    m = len(prof)
    for k in range(m if tertutup else m - 1):
        k2 = (k + 1) % m
        for i in range(n):
            j = (i + 1) % n
            f.append((k * n + i, k * n + j, k2 * n + j, k2 * n + i))
            fm.append(mids[k] if mids else mid)
    ob = new_obj(name, v, f, mids=fm)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def pipa(name, pts, r, n=10, mid="karet", halus=6):
    """Selang / pipa mengikuti titik, dihaluskan dengan Catmull-Rom."""
    P = [Vector(p) for p in pts]
    if halus > 1 and len(P) > 2:
        Q = []
        E = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
        for i in range(1, len(E) - 2):
            for k in range(halus):
                t = k / halus
                a, b, c, d = E[i - 1], E[i], E[i + 1], E[i + 2]
                Q.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
        P = Q + [P[-1]]
    v, f = [], []
    a = None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        if a is None:
            a, b, _ = basis(d)
        else:
            a = (a - d * a.dot(d)).normalized()
            b = d.cross(a)
        for k in range(n):
            t = 2 * math.pi * k / n
            v.append(p + a * (r * math.cos(t)) + b * (r * math.sin(t)))
    m = len(P)
    for i in range(m - 1):
        for k in range(n):
            j = (k + 1) % n
            f.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
    f += [tuple(range(n - 1, -1, -1)), tuple(range((m - 1) * n, m * n))]
    return fix_normals(new_obj(name, v, f, mid))


def loft(name, rings, tutup=(True, True), mid="cat", mids=None):
    """Sambungkan cincin titik (jumlah sama) menjadi kulit tertutup keliling."""
    n = len(rings[0])
    v = [p for r in rings for p in r]
    f, fm = [], []
    for i in range(len(rings) - 1):
        for k in range(n):
            j = (k + 1) % n
            f.append((i * n + k, i * n + j, (i + 1) * n + j, (i + 1) * n + k))
            fm.append(mids(i, k) if mids else mid)
    if tutup[0]:
        f.append(tuple(range(n - 1, -1, -1)))
        fm.append(mid)
    if tutup[1]:
        f.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
        fm.append(mid)
    return fix_normals(new_obj(name, v, f, mids=fm))


def sudut_bulat(P, R, k=3, tertutup=False):
    """Poligon 2D / 3D dengan sudut dibulatkan (busur Bezier kuadrat, k ruas per sudut)."""
    P = [np.asarray(p, float) for p in P]
    n = len(P)
    out = []
    for i in range(n):
        if not tertutup and i in (0, n - 1):
            out.append(P[i])
            continue
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b)
        r = min(R[i] if hasattr(R, "__len__") else R, 0.48 * la, 0.48 * lc)
        if r < 1e-6:
            out += [b] * (k + 1)
            continue
        A, C = b + (a - b) / la * r, b + (c - b) / lc * r
        for t in np.linspace(0, 1, k + 1):
            out.append((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * C)
    return out


def haluskan(ob, sudut=32):
    """Bayangan halus dengan tepi tajam menurut sudut, lalu weighted normal."""
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=math.radians(sudut))
    m = ob.modifiers.new("wn", "WEIGHTED_NORMAL")
    m.keep_sharp = True
    m.weight = 50
    return ob


def segitiga(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)
