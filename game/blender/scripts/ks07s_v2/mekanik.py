"""Bagian mekanis KS-07S: saluran masuk, kipas angkat, nosel, kaki pendarat, batang lipat, RCS, sensor, tangga.
Semua dibuat di sisi kiri (+Y); sisi kanan salinan cermin yang memakai UV yang sama."""
import math

import bpy  # harus sebelum bmesh dan mathutils
import bmesh
import numpy as np
from mathutils import Matrix, Vector

import badan
from util import *

KIPAS = (-1.72, 2.30)
R_KIPAS = .585
MESIN = (1.0, 2.165)
R_MESIN = .455
pi = math.pi


def saluran_masuk(k=3, ruas=(2, 2, 1, 1, 3, 2, 5, 1, 5, 2, 2)):
    x = badan.X_BIBIR
    A, tag = badan.setengah(badan.penampang(badan.DEPAN, x), x, k, ruas)
    B, _ = badan.setengah(badan.penampang(badan.BELAKANG, x), x, k, ruas)
    idx = [i for i, t in enumerate(tag) if 2.5 <= t <= 6]
    # ujung simpul: dari titik tag 2 terakhir sampai awal tag 6 berikut
    i0, i1 = min(idx) - 1, max(idx)
    up, lo = B[i0:i1 + 1], A[i0:i1 + 1]
    loop = [Vector(p) for p in up] + [Vector(p) for p in lo[::-1]]
    n = len(loop)
    c = sum(loop, Vector()) / n
    # titik lingkaran tujuan, disejajarkan menurut panjang busur
    L = [0]
    for i in range(n):
        L.append(L[-1] + (loop[(i + 1) % n] - loop[i]).length)
    s = [l / L[-1] for l in L[:-1]]
    a0 = math.atan2(loop[0].z - c.z, loop[0].y - c.y)
    lingk = lambda x, r: [Vector((x, MESIN[0] + .02 + r * math.cos(a0 - 2 * pi * t), 2.19 + r * math.sin(a0 - 2 * pi * t))) for t in s]

    def ciut(d, dx):
        out = []
        for i in range(n):
            e = (loop[(i + 1) % n] - loop[i - 1])
            e.x = 0
            nr = Vector((0, -e.z, e.y))
            if nr.length < 1e-6:
                nr = c - loop[i]
            nr.normalize()
            if nr.dot(Vector((0, c.y - loop[i].y, c.z - loop[i].z))) < 0:
                nr = -nr
            m = min(d, .42 * (Vector((0, c.y, c.z)) - Vector((0, loop[i].y, loop[i].z))).length)
            out.append(loop[i] + nr * m + Vector((dx, 0, 0)))
        return out
    r0 = ciut(0, 0)
    rings = [r0, ciut(.010, .022), ciut(.026, .022), ciut(.040, 0), ciut(.050, -.10)]
    akhir = lingk(-1.05, .43)
    base = rings[-1]
    for t in (.2, .45, .72, 1.0):
        q = t * t * (3 - 2 * t)
        rings.append([base[i].lerp(akhir[i], q) * 1 for i in range(n)])
        for i in range(n):
            rings[-1][i].x = base[i].x * (1 - t) + akhir[i].x * t
    ob = loft("saluran", rings, (False, False), mids=lambda i, kk: "gelap" if i < 4 else "baja")
    ob.data.flip_normals() if _menghadap_luar(ob, c) else None
    # muka kompresor
    parts = [ob]
    parts.append(bubut("kompresor", [(0, .43), (-.02, .43), (-.02, .14), (.16, .09), (.26, .02), (.27, 0)], (-1.05, 1.02, 2.19), (1, 0, 0), 28, "baja"))
    for i in range(15):
        a = 2 * pi * i / 15
        M = Matrix.Translation((-1.03, 1.02, 2.19)) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation((0, 0, .28)) @ Matrix.Rotation(.7, 4, "Z")
        parts.append(ubah(kotak("bk", (.012, .10, .29), mid="logam"), M))
    # sirip pemisah di mulut saluran
    for z in (2.25, 2.40, 2.55):
        yi = .69 + max(0, 2.47 - z) * .85 + max(0, z - 2.47) * .7
        yo = 1.40 + (2.64 - z) * .5 - .035
        fx = lambda y: .40 - .42 * (y - .68)
        parts.append(prisma("sirip", [(fx(yi), yi), (fx(yo), yo), (fx(yo) - .24, yo), (fx(yi) - .24, yi)], z - .007, z + .007, "z", "gelap", .003, 1))
    return parts


def _menghadap_luar(ob, c):
    f = ob.data.polygons[len(ob.data.polygons) // 2]
    d = f.center - Vector((f.center.x, c.y, c.z))
    return f.normal.dot(d) > 0


def kipas():
    x, y = KIPAS
    tetap, putar = [], []
    # permukaan sayap di sini miring tipis; saluran dibuat sedikit melebihi kulit atas dan bawah
    zt, zb = 2.105, 1.72
    R = R_KIPAS
    prof = [(zt - 2.0 + .004, R + .075), (zt - 2.0 + .022, R + .062), (zt - 2.0 + .024, R + .035), (zt - 2.0 + .012, R + .012), (zt - 2.0 - .03, R), (zb - 2.0 + .03, R),
            (zb - 2.0 - .012, R + .012), (zb - 2.0 - .022, R + .04), (zb - 2.0 - .004, R + .075), (zb - 2 + .06, R + .08), (zt - 2 - .06, R + .08)]
    tetap.append(bubut("saluran_kipas", prof, (x, y, 2.0), (0, 0, 1), 48, tertutup=True,
                       mids=["gelap", "gelap", "logam", "baja", "baja", "baja", "logam", "gelap", "gelap", "gelap", "gelap"]))
    tetap.append(bubut("sarung", [(-.17, 0), (-.17, .10), (-.12, .135), (-.04, .14), (-.04, 0)], (x, y, 2.0), (0, 0, 1), 24, "baja"))
    for i in range(5):                                          # penyangga + pengarah aliran
        a = 2 * pi * i / 5 + .3
        M = Matrix.Translation((x, y, 1.90)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((.355, 0, 0)) @ Matrix.Rotation(.35, 4, "X")
        tetap.append(ubah(kotak("stator", (.47, .016, .11), mid="logam", bev=.004, seg=1), M))
    for i in range(7):                                          # kisi pengarah gaya dorong di bawah
        yy = (i - 3) * .15
        w = 2 * math.sqrt(max(R * R - yy * yy, 0)) - .02
        tetap.append(kotak("kisi", (w, .012, .085), (x, y + yy, 1.755), "gelap", Matrix.Rotation(.15, 3, "X")))
    for i in range(3):                                          # rangka pelindung atas, ramping
        a = 2 * pi * i / 3 + .5
        M = Matrix.Translation((x, y, 2.095)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((.34, 0, 0))
        tetap.append(ubah(kotak("rangka", (.52, .022, .026), mid="gelap", bev=.005, seg=1), M))
    tetap.append(bubut("topi", [(0, .115), (.035, .105), (.055, .06), (.06, 0)], (x, y, 2.085), (0, 0, 1), 24, "gelap"))
    tetap.append(bubut("topi2", [(0, .115), (-.02, .112), (-.02, 0)], (x, y, 2.085), (0, 0, 1), 24, "gelap"))
    nb = 13
    putar.append(bubut("naf", [(-.055, 0), (-.055, .12), (.03, .115), (.075, .06), (.08, 0)], (x, y, 1.99), (0, 0, 1), 24, "logam"))
    for i in range(nb):
        a = 2 * pi * i / nb
        rings = []
        for t in (0, .3, .62, .94, 1):
            r = .11 + t * (R - .012 - .11)
            c = .135 + .05 * math.sin(pi * t * .9)
            pit = 1.02 - .62 * t
            sw = .10 * t * t
            pr = []
            for u, th in ((-.5, .001), (-.2, .010), (.15, .010), (.5, .002)):
                pr.append((u, th * (1 - .5 * t)))
            pts = [(u * c, th) for u, th in pr] + [(u * c, -th) for u, th in pr[::-1]]
            rings.append([(r, sw + p * math.cos(pit) - q * math.sin(pit), p * math.sin(pit) + q * math.cos(pit)) for p, q in pts])
        b = loft("bilah", rings, mid="komposit", mids=lambda k, q: "jingga" if k == 3 else "komposit")
        putar.append(ubah(b, Matrix.Translation((x, y, 1.99)) @ Matrix.Rotation(a, 4, "Z")))
    return tetap, putar


def nosel():
    y, z = MESIN
    o = (-4.46, y, z)
    P = []
    d = (-1, 0, 0)
    P.append(bubut("leher", [(-.45, .43), (.0, .445), (.02, .455), (.07, .455), (.085, .44), (.085, .40), (-.45, .36)], o, d, 40, "nosel"))
    P.append(bubut("cincin", [(-.02, .462), (.0, .47), (.035, .47), (.05, .46)], o, d, 40, "logam"))
    n = 14
    for i in range(n):                    # daun nosel luar, masing-masing pelat bertepi
        a0, a1 = 2 * pi * (i + .035) / n, 2 * pi * (i + .965) / n
        rings = []
        for s, r in ((.075, .447), (.26, .462), (.50, .425), (.72, .355)):
            ang = [a0 + (a1 - a0) * t for t in (0, .5, 1)]
            luar = [(r + (.012 if t == 1 else 0), a) for t, a in enumerate(ang)]
            dalam = [(r - .022, a) for a in ang[::-1]]
            rings.append([(o[0] - s, y + q * math.cos(a), z + q * math.sin(a)) for q, a in luar + dalam])
        P.append(loft("daun", rings, mid="nosel"))
        am = (a0 + a1) / 2                # batang penggerak daun
        c, s_ = math.cos(am), math.sin(am)
        P.append(silinder("btg", (o[0] - .03, y + .468 * c, z + .468 * s_), (o[0] - .24, y + .482 * c, z + .482 * s_), .009, n=6, mid="krom"))
        P.append(ubah(kotak("bkt", (.05, .05, .03), mid="logam", bev=.006, seg=1), Matrix.Translation((o[0] - .25, y + .478 * c, z + .478 * s_)) @ Matrix.Rotation(am - pi / 2, 4, "X")))
    P.append(bubut("dalam", [(.70, .335), (.45, .39), (.15, .40), (.02, .30), (-.05, .27), (-.30, .33), (-.30, 0)], o, d, 40,
                   mids=["nosel", "nosel", "nosel", "baja", "baja", "baja"]))
    P.append(bubut("pembakar", [(-.27, .25), (-.24, .262), (-.21, .25), (-.24, .238)], o, d, 32, "panas", tertutup=True))
    P.append(bubut("pembakar2", [(-.27, .14), (-.24, .152), (-.21, .14), (-.24, .128)], o, d, 24, "panas", tertutup=True))
    for i in range(8):
        a = 2 * pi * i / 8
        P.append(silinder("jari", (o[0] + .25, y + .05 * math.cos(a), z + .05 * math.sin(a)), (o[0] + .25, y + .32 * math.cos(a), z + .32 * math.sin(a)), .011, n=6, mid="nosel"))
    P.append(bubut("kerucut", [(-.29, .09), (-.16, .06), (-.08, 0)], o, d, 20, "nosel"))
    return P


def kaki(x, y, z_atas, z_engsel, skala=1.0, depan=False):
    """Kaki pendarat: tabung luar, batang krom, gunting torsi, penopang diagonal berhidrolik, telapak lebar berengsel."""
    P = []
    s = skala
    zt = .62 * s + .02
    P.append(silinder("poros", (x, y - .20 * s, z_engsel), (x, y + .20 * s, z_engsel), .055 * s, n=20, mid="logam", bev=.008))
    P.append(bubut("tabung", [(0, .0), (0, .062), (.03, .085), (.12, .085), (.14, .075), (.42, .075), (.44, .092), (.50, .092), (.52, .070), (.52, .045)],
                   (x, y, zt + .52), (0, 0, -1), 28, "cat"))
    if z_engsel > zt + .5:
        P.append(silinder("batang_atas", (x, y, z_engsel), (x, y, zt + .5), .07 * s, n=24, mid="cat"))
    P.append(silinder("piston", (x, y, zt + .02), (x, y, .20), .046 * s + .004, n=24, mid="krom"))
    P.append(bubut("pita", [(0, .0765), (.05, .0765)], (x, y, zt + .22), (0, 0, 1), 28, "jingga"))
    # gunting torsi, di sisi belakang
    zb = .27
    dx = -.20 * s
    zm = (zt + .08 + zb) / 2
    for a, b in (((x - .07, zt + .06), (x + dx, zm)), ((x + dx, zm), (x - .06, zb))):
        va, vb = Vector((a[0], y, a[1])), Vector((b[0], y, b[1]))
        d = (vb - va)
        M = Matrix.Translation((va + vb) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        for sg in (-1, 1):
            P.append(ubah(kotak("gunting", (.026, .022, d.length + .02), (0, sg * .034, 0), "logam", bev=.006, seg=1), M))
        P.append(ubah(kotak("gunting2", (.018, .055, d.length * .35), (0, 0, 0), "logam", bev=.004, seg=1), M))
    P.append(silinder("pin", (x + dx, y - .06, zm), (x + dx, y + .06, zm), .02, n=12, mid="baja", bev=.004, seg=1))
    # penopang diagonal berhidrolik ke depan (kaki belakang) atau ke belakang (hidung)
    q = -1 if depan else 1
    A, B = Vector((x + q * .62, y, z_engsel + .02)), Vector((x + q * .08, y, zt + .30))
    C = A.lerp(B, .55)
    P.append(silinder("dorong", A, C, .042, n=18, mid="cat", bev=.006))
    P.append(silinder("dorong2", C, B, .024, n=14, mid="krom"))
    P.append(kotak("kuping", (.07, .07, .09), B, "logam", bev=.01))
    P.append(silinder("kerah", C.lerp(A, .06), C.lerp(B, .03), .050, n=18, mid="baja", bev=.005, seg=1))
    # selang hidrolik
    for sg in (-1, 1):
        P.append(pipa("selang", [(x + q * .05, y + sg * .07, z_engsel - .05), (x + q * .12, y + sg * .09, zt + .42), (x + q * .085, y + sg * .075, zt + .15), (x - .10, y + sg * .10, zm + .05), (x - .02, y + sg * .08, .22)], .009, 6, "karet", 4))
    P.append(kotak("klem", (.05, .19, .03), (x + q * .07, y, zt + .40), "baja", bev=.005, seg=1))
    # pergelangan dan telapak
    w, l = .46 * s, .74 * s
    P.append(bubut("mata", [(-.09, 0), (-.09, .055), (-.07, .068), (.07, .068), (.09, .055), (.09, 0)], (x, y, .20), (0, 1, 0), 20, "logam"))
    for sg in (-1, 1):
        P.append(prisma("garpu", [(-.13, .09), (.13, .09), (.055, .25), (-.055, .25)], y + sg * .115 - .014, y + sg * .115 + .014, "y", "logam", .006, 1, (x, 0, 0)))
        P.append(silinder("baut", (x, y + sg * .13, .20), (x, y + sg * .15, .20), .032, n=6, mid="baja", bev=.003, seg=1))
    c = .13 * s
    luar = [(-l / 2, -w / 2 + c), (-l / 2 + c, -w / 2), (l / 2 - c, -w / 2), (l / 2, -w / 2 + c), (l / 2, w / 2 - c), (l / 2 - c, w / 2), (-l / 2 + c, w / 2), (-l / 2, w / 2 - c)]
    P.append(prisma("telapak", luar, .035, .085, "z", "cat", .014, 2, (x, y, 0)))
    P.append(prisma("sol", [(a * 1.03, b * 1.04) for a, b in luar], .0, .036, "z", "karet", .008, 1, (x, y, 0)))
    P.append(prisma("dudukan", [(a * .45, b * .62) for a, b in luar], .08, .115, "z", "logam", .01, 1, (x, y, 0)))
    for sx in (-1, 1):
        P.append(kotak("rusuk", (.16 * s, .035, .03), (x + sx * .25 * s, y, .095), "logam", bev=.006, seg=1))
        for sg in (-1, 1):
            P.append(silinder("bt", (x + sx * .27 * s, y + sg * .13 * s, .084), (x + sx * .27 * s, y + sg * .13 * s, .096), .016, n=6, mid="baja"))
            P.append(silinder("redam", (x + sx * .24 * s, y + sg * .075, .10), (x + sx * .06, y + sg * .06, .23), .013, n=8, mid="krom"))
    if depan:                              # lampu pendaratan di kaki hidung
        for sg in (-1, 1):
            o = Vector((x + .10, y + sg * .12, zt + .36))
            P.append(bubut("rumah", [(-.07, 0), (-.07, .035), (-.03, .062), (.035, .066), (.035, .056)], o, (1, 0, -.12), 20, "gelap"))
            P.append(bubut("lensa", [(.022, .057), (.030, .03), (.032, 0)], o, (1, 0, -.12), 20, "lampu"))
        P.append(kotak("braket", (.04, .30, .035), (x + .07, y, zt + .36), "baja", bev=.006, seg=1))
    return P


def pintu(x0, x1, y, z, lebar, buka, name="pintu", mid="cat"):
    """Pintu ruang kaki: pelat berbingkai rusuk, engsel di tepi (y,z), dibuka sebesar sudut buka."""
    L = x1 - x0
    P = [prisma(name, [(-L / 2, 0), (L / 2, 0), (L / 2, -lebar + .06), (L / 2 - .06, -lebar), (-L / 2 + .06, -lebar), (-L / 2, -lebar + .06)], -.011, .011, "z", mid, .004, 1)]
    P.append(kotak("rk", (L - .08, .022, .024), (0, -.05, .02), "gelap", bev=.004, seg=1))
    P.append(kotak("rk", (L - .16, .022, .024), (0, -lebar + .06, .02), "gelap", bev=.004, seg=1))
    for i in range(4):
        P.append(kotak("rs", (.02, lebar - .10, .022), (-L / 2 + .10 + i * (L - .20) / 3, -lebar / 2, .02), "gelap", bev=.004, seg=1))
    for i in (-1, 1):
        P.append(kotak("eng", (.07, .05, .035), (i * L * .3, -.005, .02), "logam", bev=.006, seg=1))
    M = Matrix.Translation(((x0 + x1) / 2, y, z)) @ Matrix.Rotation(buka, 4, "X")
    return [ubah(p, M) for p in P]


def rcs(c, n, up=(1, 0, 0), s=1.0):
    """Blok pendorong RCS: pelat dudukan dan empat corong kecil."""
    a, b, d = basis(n, up)
    M = Matrix((a, b, d)).transposed().to_4x4()
    M.translation = Vector(c)
    P = [kotak("dud", (.20 * s, .20 * s, .03), (0, 0, .004), "gelap", bev=.012)]
    for ix, iy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        o = Vector((ix * .055 * s, iy * .055 * s, .012))
        dd = Vector((ix * .5, iy * .5, 1)).normalized()
        P.append(bubut("cor", [(-.01, .016 * s), (.008, .016 * s), (.045 * s, .032 * s), (.045 * s, .027 * s), (.008, .010 * s), (.0, 0)], o, dd, 14, "nosel"))
    return [ubah(p, M) for p in P]


def batang_lipat():
    """Batang lipat dengan alur sambungan, engsel ke sayap luar, RCS, dan lampu ekor."""
    y0 = badan.AKAR_Y
    P = []
    b = badan.batang()
    for x in (-.52, -1.25, -3.2):
        c = bubut("alur", [(-.009, .30), (.009, .30), (.009, .165), (-.009, .165)], (x, y0, 1.995), (1, 0, 0), 24, "baja", tertutup=True)
        b = boolean(b, c)
    P.append(b)
    for x in (-1.05, -2.0, -2.95):                              # engsel lipat
        P.append(silinder("engsel", (x - .11, y0 + .16, 2.06), (x + .11, y0 + .16, 2.06), .042, n=18, mid="logam", bev=.008))
        P.append(silinder("engsel2", (x - .035, y0 + .16, 2.06), (x + .035, y0 + .16, 2.06), .052, n=18, mid="baja", bev=.006, seg=1))
        P.append(kotak("lidah", (.12, .16, .03), (x, y0 + .23, 2.035), "logam", Matrix.Rotation(-.28, 3, "X"), .008, 1))
    P += rcs((-.86, y0 + .165, 2.05), (0, .75, .65), s=.85)
    P += rcs((-3.72, y0 + .02, 1.845), (0, .1, -1), s=.8)
    P.append(bubut("ekor", [(0, .108), (.03, .10), (.05, .07), (.05, 0)], (-4.215, y0, 2.005), (-1, 0, 0), 20, "gelap"))
    P.append(bubut("lampu_ekor", [(.05, .055), (.075, .045), (.085, 0)], (-4.215, y0, 2.005), (-1, 0, 0), 16, "lampu"))
    return P


def celah(ob, garis, z0, z1, lebar=.012):
    """Potong celah nyata (kemudi, flap) mengikuti garis di denah (x,y)."""
    for a, b in zip(garis[:-1], garis[1:]):
        a, b = Vector((*a, 0)), Vector((*b, 0))
        d = (b - a).normalized() * .004
        n = Vector((-d.y, d.x, 0)).normalized() * lebar / 2
        p = [a - d + n, b + d + n, b + d - n, a - d - n]
        boolean(ob, prisma("cl", [(q.x, q.y) for q in p], z0, z1, "z", "gelap"))
    return ob


def sayap_luar():
    P = []
    s = badan.bilah("sayap", *badan.SAYAP.values(), n_span=3, tebal=(.115, .085))
    (l0, t0), (l1, t1) = badan.SAYAP["akar"], badan.SAYAP["ujung"]
    f = lambda c, q: tuple(l0[i] * (1 - c) * (1 - q) + t0[i] * c * (1 - q) + l1[i] * (1 - c) * q + t1[i] * c * q for i in range(2))
    inti = badan.bilah("inti", *badan.SAYAP.values(), n_span=2, tebal=(.115 * .35, .085 * .35), mid="gelap", tumpul=.001)
    celah(s, [f(1.05, .10), f(.74, .10), f(.74, .86), f(1.05, .86)], 1.2, 2.5)
    P += [s, inti]
    for q in (.28, .66):                                      # rumah aktuator flap di bawah
        x, y = f(.72, q)
        z = l0[2] * (1 - q) + l1[2] * q - .055 * (1 - .45 * q)
        P.append(bubut("akt", [(-.34, 0), (-.28, .018), (-.1, .038), (.12, .036), (.33, .015), (.38, 0)], (x, y, z), (-1, 0, 0), 12, "cat"))
    # ujung sayap: rumah lampu navigasi
    P.append(bubut("ujung", [(-.10, 0), (-.05, .022), (.15, .046), (.9, .048), (1.22, .034), (1.30, .02), (1.30, 0)], (-2.40, 5.07, 1.468), (-1, 0, 0), 16, "gelap"))
    P.append(bubut("nav", [(-.02, .0475), (.0, .053), (.15, .053), (.17, .0475)], (-2.72, 5.07, 1.468), (-1, 0, 0), 16, "merah"))
    # sumbat listrik statis
    for q in (.2, .4, .6, .8):
        x, y = f(1.0, q)
        z = t0[2] * (1 - q) + t1[2] * q
        P.append(silinder("st", (x + .02, y, z), (x - .13, y, z), .004, .002, 5, "gelap"))
    return P


def sirip():
    s = badan.bilah("sirip", *badan.SIRIP.values(), n_span=3, tebal=(.085, .065))
    (l0, t0), (l1, t1) = badan.SIRIP["akar"], badan.SIRIP["ujung"]
    # celah kemudi: potong di koordinat (x,z)
    f = lambda c, q: (l0[0] * (1 - c) * (1 - q) + t0[0] * c * (1 - q) + l1[0] * (1 - c) * q + t1[0] * c * q, l0[2] * (1 - q) + l1[2] * q)
    G = [f(1.1, .14), f(.70, .14), f(.70, .88), f(1.1, .88)]
    for a, b in zip(G[:-1], G[1:]):
        a, b = Vector((a[0], 0, a[1])), Vector((b[0], 0, b[1]))
        d = (b - a).normalized() * .004
        n = Vector((-d.z, 0, d.x)).normalized() * .006
        p = [a - d + n, b + d + n, b + d - n, a - d - n]
        boolean(s, prisma("cl", [(q.x, q.z) for q in p], 2.7, 4.2, "y", "gelap"))
    P = [s, badan.bilah("inti", *badan.SIRIP.values(), n_span=2, tebal=(.085 * .35, .065 * .35), mid="gelap", tumpul=.001)]
    P.append(prisma("akar_sirip", sudut_bulat([(-1.95, -.05), (-4.0, -.05), (-3.85, .075), (-2.45, .075)], .03, 2, True), -.055, .055, "y", "cat", .012, 2, (0, 3.035, 2.19)))
    P.append(kotak("ujung_sirip", (.95, .035, .06), (-4.18, 3.625, 3.735), "gelap", bev=.014))
    P.append(kotak("lampu_sirip", (.10, .04, .03), (-4.60, 3.627, 3.735), "merah", bev=.01, seg=1))
    return P


def bola_sensor():
    """Bola sensor di dagu, berputar dua sumbu."""
    x, z = 4.42, 1.315
    P = [bubut("kerah", [(-.05, .16), (.0, .165), (.03, .15), (.035, .12)], (x, 0, z), (0, 0, -1), 28, "gelap")]
    P.append(bubut("yoke", [(.02, .125), (.07, .13), (.075, .0)], (x, 0, z), (0, 0, -1), 24, "baja"))
    o = (x, 0, z - .12)
    r = .115
    P.append(bubut("bola", [(-r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, pi, 11)], o, (0, 1, 0), 24, "gelap"))
    a = Vector((1, 0, -.18)).normalized()
    P.append(bubut("mata", [(.095, .062), (.122, .062), (.122, .050), (.112, .048)], o, a, 24, "logam"))
    P.append(bubut("mata_k", [(.112, .049), (.118, .025), (.120, 0)], o, a, 20, "kaca"))
    P.append(bubut("mata2", [(.09, .02), (.119, .02), (.119, .0)], Vector(o) + Vector((0, .065, .035)), a, 12, "kaca"))
    return P


def hidung():
    """Celah sensor di paruh: rumah gelap, dua lampu, jendela lidar."""
    P = []
    for sg in (-1, 1):
        P.append(kotak("lampu_h", (.05, .15, .042), (5.265, sg * .245, 1.728), "lampu", bev=.008, seg=1))
        P.append(kotak("rlampu", (.09, .175, .062), (5.235, sg * .245, 1.728), "krom", bev=.008, seg=1))
    P.append(kotak("lidar", (.05, .24, .05), (5.27, 0, 1.728), "kaca", bev=.012))
    P.append(kotak("rlidar", (.08, .28, .07), (5.235, 0, 1.728), "baja", bev=.01, seg=1))
    for sg in (-1, 1):                                       # tabung pitot
        P.append(silinder("pitot", (4.55, sg * .635, 1.705), (4.98, sg * .66, 1.70), .012, .009, 8, "logam"))
        P.append(silinder("pitot2", (4.98, sg * .66, 1.70), (5.10, sg * .667, 1.698), .006, .004, 6, "krom"))
        P.append(kotak("pitot3", (.14, .07, .03), (4.55, sg * .60, 1.715), "gelap", bev=.008, seg=1))
    return P


def tangga():
    """Tangga lipat di sisi kiri kokpit, turun dari tepi strake."""
    P = []
    x0, x1 = 1.60, 1.98
    a, b = Vector((0, 1.50, 1.93)), Vector((0, 1.86, .30))
    for x in (x0, x1):
        d = b - a
        M = Matrix.Translation(a.lerp(b, .5) + Vector((x, 0, 0))) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        P.append(ubah(kotak("rel", (.022, .048, d.length), mid="logam", bev=.006, seg=1), M))
        c = a.lerp(b, .30)
        M2 = Matrix.Translation(a.lerp(c, .5) + Vector((x, 0, 0))) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
        P.append(ubah(kotak("rel2", (.034, .062, (c - a).length), mid="gelap", bev=.006, seg=1), M2))
        P.append(kotak("kaki_t", (.05, .09, .03), (x, 1.863, .295), "karet", bev=.008, seg=1))
    for i in range(5):
        p = a.lerp(b, .13 + i * .195)
        P.append(kotak("anak", (x1 - x0, .055, .024), (x1 / 2 + x0 / 2, p.y, p.z), "jingga" if i in (0, 4) else "logam", bev=.006, seg=1))
        P.append(kotak("grip", (x1 - x0 - .06, .036, .006), (x1 / 2 + x0 / 2, p.y, p.z + .014), "karet"))
    P.append(kotak("engsel_t", (x1 - x0 + .10, .12, .035), ((x0 + x1) / 2, 1.455, 1.945), "gelap", bev=.01))
    return P


def aksesori():
    """Antena, pegangan, dan lubang alir. Hanya di tempat yang ada fungsinya."""
    P = []
    P.append(badan.bilah("antena", ((-.05, 0, 2.90), (-.42, 0, 2.885)), ((-.32, 0, 3.13), (-.46, 0, 3.13)), 1, (.09, .09), mid="gelap", tumpul=.1))
    P.append(badan.bilah("antena_b", ((-.6, .0, 1.18), (-.95, .0, 1.18)), ((-.82, .0, .99), (-.98, .0, .99)), 1, (.09, .09), mid="gelap", tumpul=.1))
    P.append(bubut("gps", [(0, .075), (.012, .072), (.022, .05), (.025, 0)], (-.72, 0, 2.878), (.03, 0, 1), 20, "gelap"))
    for sg in (-1, 1):
        for x0, x1 in ((1.15, 1.55), (2.0, 2.4)):            # pegangan di ambang kanopi
            yy = lambda x: badan.penampang(badan.DEPAN, x)[2]
            a, b = yy(x0), yy(x1)
            pts = [(x0, sg * (a[0] + .045), a[1] - .055), (x0 + .02, sg * (a[0] + .10), a[1] - .045), (x1 - .02, sg * (b[0] + .10), b[1] - .045), (x1, sg * (b[0] + .045), b[1] - .055)]
            P.append(pipa("pegangan", pts, .011, 8, "jingga", 3))
    return P
