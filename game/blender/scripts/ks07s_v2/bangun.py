"""Rakit geometri KS-07S (LOD0, belum bertekstur). Dipakai oleh buat.py dan siluet / uji lain."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy  # harus sebelum bmesh dan mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import badan
import kokpit
import mekanik
from util import *

# nomor bagian, untuk pelukis tekstur (bidang gambar mana yang dipakai)
BAG = {"badan": 1, "sayap": 2, "sirip": 3, "batang": 4, "kanopi": 5, "mekanik": 6, "kaki": 7, "kokpit": 8, "nosel": 9, "kipas": 10}
KH = (3.55, 0.0, 1.62)        # kaki hidung: x, y, z engsel
KU = (-2.30, 1.275, 1.68)     # kaki utama kiri


def tandai(obs, bag):
    for o in obs:
        a = o.data.attributes.get("bag") or o.data.attributes.new("bag", "INT", "FACE")
        a.data.foreach_set("value", [BAG[bag]] * len(o.data.polygons))
    return obs


def ruang(x0, x1, y0, y1, z0, z1, mid="baja"):
    return kotak("ruang", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mid)


def kupas_atas(ob, tebal, mid, mid_tepi):
    """Ambil hanya kulit luar dari potongan kanopi lalu beri tebal ke dalam."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < .03], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    m = ob.modifiers.new("s", "SOLIDIFY")
    m.thickness = tebal
    m.offset = -1
    m.use_even_offset = True
    apply_mods(ob)
    ob.data.attributes["mid"].data.foreach_set("value", [MID[mid]] * len(ob.data.polygons))
    return ob


def potong_y(poly, x0, x1):
    """Potong denah kanopi pada rentang x (poligon cembung sederhana)."""
    def clip(P, f):
        out = []
        for a, b in zip(P, P[1:] + P[:1]):
            fa, fb = f(a), f(b)
            if fa >= 0:
                out.append(a)
            if fa * fb < 0:
                t = fa / (fa - fb)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        return out
    return clip(clip(poly, lambda p: p[0] - x0), lambda p: x1 - p[0])


def rakit(kasar=False):
    """Hasil: dict nama -> objek (sisi kiri dan tengah saja; cermin dibuat setelah UV)."""
    lk = .22 if not kasar else .35
    kul = badan.kulit(langkah=lk)

    # ---------- kanopi ----------
    utuh = salin(kul, "utuh")
    luar = badan.garis_kanopi(-.005)
    sol = boolean(utuh, prisma("k", luar, 2.02, 3.6, "z"), "INTERSECT")
    kaca = []
    rangka = salin(sol, "rangka_kanopi")
    dalam = badan.garis_kanopi(-.058)
    for x0, x1 in ((2.66, 3.34), (1.46, 2.60), (.83, 1.40)):
        p = potong_y(dalam, x0, x1)
        kc = prisma("kc", p, 1.9, 3.7, "z")
        g = boolean(salin(sol, "g"), kc, "INTERSECT", hapus=False)
        boolean(rangka, kc)
        kaca.append(kupas_atas(g, .012, "kaca", "kaca"))
    buang(sol)
    kupas_atas(rangka, .038, "gelap", "gelap")
    # bibir bahan jingga tipis di tengah rangka belakang: tuas buka darurat
    kaca = gabung("kaca", kaca)

    # ---------- lubang pada badan ----------
    boolean(kul, prisma("k", badan.garis_kanopi(.004), 1.92, 3.6, "z", "interior"))
    bak = [(2.86, .34), (2.4, .47), (1.0, .47), (.90, .44)]
    boolean(kul, prisma("b", bak + [(x, -y) for x, y in bak[::-1]], 1.50, 1.96, "z", "interior"))
    for s in (1, -1):
        x, y = mekanik.KIPAS
        boolean(kul, silinder("f", (x, s * y, 1.2), (x, s * y, 2.6), mekanik.R_KIPAS + .055, n=48, mid="gelap"))
        ry = sorted((s * 1.03, s * 1.52))
        boolean(kul, ruang(-2.78, -1.46, ry[0], ry[1], .9, 1.74))
        y, z = mekanik.MESIN
        boolean(kul, silinder("n", (-5.2, s * y, z), (-4.12, s * y, z), .485, n=40, mid="baja"))
        # ceruk radiator di punggung, mengikuti kemiringan dek
        for (x0, x1) in ((-1.25, -.35), (-2.35, -1.45), (-3.35, -2.55)):
            xm = (x0 + x1) / 2
            P = badan.penampang(badan.BELAKANG, xm)
            zc = (P[0][1] + P[1][1]) / 2 - .002
            mir = math.atan2(badan.penampang(badan.BELAKANG, x0)[0][1] - badan.penampang(badan.BELAKANG, x1)[0][1], x0 - x1)
            hw = P[1][0] - .055
            M = Matrix.Translation((xm, s * (hw / 2 + .018), zc)) @ Matrix.Rotation(-mir, 4, "Y") @ Matrix.Rotation(-s * .06, 4, "X")
            c = ubah(prisma("rad", sudut_bulat([(-(x1 - x0) / 2, -hw / 2 + .012), ((x1 - x0) / 2, -hw / 2 + .012), ((x1 - x0) / 2, hw / 2 - .012), (-(x1 - x0) / 2, hw / 2 - .012)], .03, 2, True), -.045, .2, "z", "baja"), M)
            boolean(kul, c)
    ruang_h = ruang(2.92, 4.12, -.235, .235, .8, 1.66)
    boolean(kul, ruang_h)
    # celah sensor di paruh
    boolean(kul, kotak("ps", (.5, .70, .085), (5.42, 0, 1.728), "gelap", bev=.012, seg=1))
    # buka mulut saluran masuk, lalu tutup ekor jadi sekat gelap
    bm = bmesh.new()
    bm.from_mesh(kul.data)
    l = bm.faces.layers.int["mid"]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[l] == 100], context="FACES")
    for f in bm.faces:
        if f[l] == 101:
            f[l] = MID["gelap"]
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-4)
    bm.to_mesh(kul.data)
    bm.free()

    assert luas(kul.data) > 90, 'kulit badan runtuh'
    # sirip radiator
    rad = []
    for (x0, x1) in ((-1.25, -.35), (-2.35, -1.45), (-3.35, -2.55)):
        n = 13
        for s in (1, -1):
            for i in range(n):
                x = x0 + .05 + (x1 - x0 - .1) * i / (n - 1)
                P = badan.penampang(badan.BELAKANG, x)
                hw = P[1][0] - .055
                zc = (P[0][1] + P[1][1]) / 2 - .030
                rad.append(kotak("rs", (.012, hw - .03, .040), (x, s * (hw / 2 + .018), zc), "baja", Matrix.Rotation(-s * .06, 3, "X") @ Matrix.Rotation(.45, 3, "Y")))

    B = {}
    B["badan"] = tandai([kul], "badan")
    B["badan"] += tandai(rad, "mekanik")
    B["kanopi"] = tandai([rangka], "kanopi")
    B["kaca"] = tandai([kaca], "kanopi")
    B["sayapL"] = tandai(mekanik.sayap_luar(), "sayap")
    B["siripL"] = tandai(mekanik.sirip(), "sirip")
    B["batangL"] = tandai(mekanik.batang_lipat(), "batang")
    B["masukL"] = tandai(mekanik.saluran_masuk(), "mekanik")
    t, p = mekanik.kipas()
    B["kipasL"], B["rotorL"] = tandai(t, "kipas"), tandai(p, "kipas")
    B["noselL"] = tandai(mekanik.nosel(), "nosel")
    ku = mekanik.kaki(KU[0], KU[1], 0, KU[2], 1.0)
    ku += mekanik.pintu(-2.77, -1.47, 1.525, 1.545, .27, math.radians(103))
    ku += [ubah(p, Matrix.Scale(-1, 4, (0, 1, 0))) for p in mekanik.pintu(-2.77, -1.47, -1.025, 1.375, .21, math.radians(98))]
    B["kakiL"] = tandai(ku, "kaki")
    kh = mekanik.kaki(KH[0], KH[1], 0, KH[2], .85, True)
    pd = mekanik.pintu(2.94, 4.10, .238, 1.285, .225, math.radians(98))
    kh += pd + [cermin(q, "pd") for q in pd]
    B["kakiH"] = tandai(kh, "kaki")
    B["mek"] = tandai(mekanik.bola_sensor() + mekanik.hidung() + mekanik.aksesori(), "mekanik")
    for s in (1, -1):
        P = badan.penampang(badan.DEPAN, 4.45)
        B["mek"] += tandai(mekanik.rcs((4.45, s * .60, 1.955), (.12, s * .62, .78), s=.72), "mekanik")
    B["tangga"] = tandai(mekanik.tangga(), "mekanik")
    B["kokpit"] = tandai(kokpit.jok() + kokpit.dasbor() + kokpit.konsol() + kokpit.bak(), "kokpit")
    H = {k: gabung(k, v) for k, v in B.items()}
    return H


def kosongkan():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    return s


SET = {                       # pembagian set tekstur
    "Badan": ["badan", "kanopi", "sayapL", "siripL", "batangL"],
    "Mekanik": ["masukL", "kipasL", "rotorL", "noselL", "kakiL", "kakiH", "mek", "tangga"],
    "Kokpit": ["kokpit"],
}
CERMIN = {"sayapL": "sayapR", "siripL": "siripR", "batangL": "batangR", "masukL": "masukR", "kipasL": "kipasR", "rotorL": "rotorR", "noselL": "noselR", "kakiL": "kakiR"}

if __name__ == "__main__":
    import sys
    kosongkan()
    H = rakit()
    tot = 0
    for k, o in H.items():
        n = segitiga(o) * (2 if k in CERMIN else 1)
        tot += n
        print(f"{k:10s} {n:7d}")
    print("total", tot)
    if len(sys.argv) > 1:
        bpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])
