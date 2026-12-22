"""Interior kokpit KS-07S: jok, dasbor tiga layar, konsol samping, tongkat, tuas, rangka kanopi."""
import math

import bpy  # noqa: harus sebelum mathutils
from mathutils import Matrix, Vector

import badan
from util import *

MATA = (1.52, 0, 2.55)


def jok():
    P = []
    R = Matrix.Rotation(math.radians(-17), 4, "Y")
    asal = Matrix.Translation((1.22, 0, 1.78))
    P.append(kotak("rangka_jok", (.50, .46, .05), (1.44, 0, 1.70), "komposit", Matrix.Rotation(-.09, 3, "Y"), .012))
    P.append(kotak("rel_jok", (.62, .06, .16), (1.42, .16, 1.60), "logam", bev=.008, seg=1))
    P.append(kotak("rel_jok", (.62, .06, .16), (1.42, -.16, 1.60), "logam", bev=.008, seg=1))
    for i, (x, l) in enumerate(((1.33, .17), (1.515, .17), (1.68, .13))):     # bantalan duduk berlajur
        P.append(kotak("bantal", (l, .30, .085), (x, 0, 1.765 + i * .014), "kain", Matrix.Rotation(-.09, 3, "Y"), .028, 3))
    for sg in (-1, 1):
        P.append(kotak("sayap_jok", (.47, .075, .12), (1.47, sg * .195, 1.785), "kain", Matrix.Rotation(-.09, 3, "Y"), .028, 3))
        P.append(ubah(kotak("sayap_punggung", (.12, .075, .56), (.03, sg * .20, .35), "kain", bev=.028, seg=3), asal @ R))
    P.append(ubah(kotak("cangkang", (.055, .50, .86), (-.075, 0, .40), "komposit", bev=.02), asal @ R))
    for i in range(4):
        P.append(ubah(kotak("punggung", (.085, .30, .145), (0, 0, .10 + i * .152), "kain", bev=.028, seg=3), asal @ R))
    P.append(ubah(kotak("kepala", (.10, .27, .20), (.0, 0, .76), "kain", bev=.035, seg=3), asal @ R))
    for sg in (-1, 1):
        P.append(ubah(kotak("sisi_kepala", (.16, .035, .17), (.05, sg * .15, .76), "komposit", bev=.012), asal @ R))
        P.append(ubah(kotak("sabuk", (.008, .045, .60), (.048, sg * .075, .37), "sabuk", Matrix.Rotation(sg * .06, 3, "X"), .002, 1), asal @ R))
    P.append(kotak("gesper", (.035, .09, .07), (1.39, 0, 1.855), "logam", Matrix.Rotation(-.5, 3, "Y"), .012))
    P.append(kotak("tarik", (.03, .10, .04), (1.755, 0, 1.76), "jingga", bev=.012))
    return P


def layar(c, w, h, miring, toleh, tombol=5):
    """MFD: bingkai, kaca menyala, tombol tepi. Muka menghadap pilot (-X)."""
    M = Matrix.Translation(c) @ Matrix.Rotation(toleh, 4, "Z") @ Matrix.Rotation(miring, 4, "Y")
    P = [kotak("bingkai", (.045, w + .05, h + .06), (.012, 0, 0), "komposit", bev=.010)]
    P.append(kotak("muka", (.004, w, h), (-.013, 0, .006), "layar"))
    for i in range(tombol):
        yy = (i - (tombol - 1) / 2) * w / tombol
        P.append(kotak("tb", (.012, .026, .014), (-.014, yy, -h / 2 - .012), "tombol", bev=.003, seg=1))
    return [ubah(p, M) for p in P]


def dasbor():
    P = []
    # penutup silau
    prof = [(2.20, 2.27), (2.30, 2.335), (2.78, 2.285), (2.95, 2.20), (2.95, 2.14), (2.28, 2.235)]
    P.append(prisma("silau", prof, -.445, .445, "y", "komposit", .016, 2))
    badan_d = [(2.29, 2.24), (2.90, 2.16), (2.90, 1.60), (2.62, 1.60), (2.42, 1.93)]
    P.append(prisma("badan_dasbor", badan_d, -.43, .43, "y", "interior", .012, 2))
    m = math.radians(-24)
    P += layar((2.318, 0, 2.105), .30, .205, m, 0)
    P += layar((2.29, .305, 2.105), .215, .175, m, math.radians(-14), 4)
    P += layar((2.29, -.305, 2.105), .215, .175, m, math.radians(14), 4)
    # panel sakelar bawah
    M = Matrix.Translation((2.405, 0, 1.952)) @ Matrix.Rotation(m, 4, "Y")
    P.append(ubah(kotak("panel_s", (.02, .60, .07), mid="komposit", bev=.006, seg=1), M))
    for i in range(11):
        P.append(ubah(silinder("sk", (-.01, -.26 + i * .052, 0), (-.030, -.26 + i * .052, .008), .0055, n=8, mid="jingga" if i == 5 else "logam"), M))
        if i % 3 == 0:
            P.append(ubah(kotak("tb", (.008, .03, .014), (-.012, -.26 + i * .052, .024), "tombol", bev=.002, seg=1), M))
    P.append(kotak("lampu_dasbor", (.012, .78, .006), (2.30, 0, 2.228), "nyala"))
    # tiang HUD dan kaca pemadu
    P.append(kotak("hud", (.16, .12, .05), (2.44, 0, 2.345), "komposit", bev=.012))
    P.append(ubah(kotak("hud_kaca", (.005, .17, .13), (0, 0, .075), "kaca", bev=.002, seg=1), Matrix.Translation((2.45, 0, 2.355)) @ Matrix.Rotation(.45, 4, "Y")))
    for sg in (-1, 1):
        P.append(ubah(kotak("hud_t", (.012, .008, .14), (0, sg * .09, .07), "logam"), Matrix.Translation((2.45, 0, 2.355)) @ Matrix.Rotation(.45, 4, "Y")))
    # pedal
    for sg in (-1, 1):
        P.append(kotak("pedal", (.02, .11, .15), (2.52, sg * .14, 1.66), "logam", Matrix.Rotation(-.5, 3, "Y"), .008, 1))
        P.append(silinder("btg_pedal", (2.55, sg * .14, 1.64), (2.72, sg * .14, 1.78), .014, n=8, mid="baja"))
    return P


def konsol():
    P = []
    for sg in (-1, 1):
        prof = [(.245, 1.50), (.245, 1.86), (.30, 1.925), (.475, 1.96), (.475, 1.50)]
        P.append(prisma("konsol", [(sg * y, z) for y, z in prof], 1.12, 2.36, "x", "interior", .014, 2))
        M = Matrix.Translation((0, sg * .385, 1.945)) @ Matrix.Rotation(sg * .20, 4, "X")
        for x, l, w in ((2.18, .24, .15), (1.62, .20, .15), (1.32, .26, .15)):
            P.append(ubah(kotak("plat", (l, w, .014), (x, 0, .006), "komposit", bev=.004, seg=1), M))
        for ix in range(5):
            for iy in range(3):
                if (ix * 7 + iy * 3 + (sg > 0)) % 4 == 0:
                    continue
                P.append(ubah(kotak("tb", (.022, .026, .014), (2.095 + ix * .042, -.045 + iy * .045, .018), "nyala" if (ix * 5 + iy * 2) % 3 == 0 else "tombol", bev=.003, seg=1), M))
        for ix in range(4):
            P.append(ubah(silinder("knop", (1.23 + ix * .06, -.035, .01), (1.23 + ix * .06, -.035, .036), .015, .013, 14, "komposit", .002, 1), M))
            P.append(ubah(silinder("sk", (1.23 + ix * .06, .035, .01), (1.235 + ix * .06, .035, .036), .005, n=8, mid="logam"), M))
        # tongkat (kanan) dan tuas gas (kiri)
        if sg < 0:
            P.append(ubah(bubut("sepatu", [(0, .05), (.02, .045), (.045, .022), (.05, 0)], (1.86, 0, .008), (0, 0, 1), 18, "karet"), M))
            P.append(ubah(pipa("gagang", [(1.86, 0, .03), (1.862, 0, .08), (1.875, 0, .13), (1.87, 0, .175)], .019, 12, "komposit", 4), M))
            P.append(ubah(kotak("kepala_t", (.05, .046, .05), (1.876, 0, .19), "komposit", Matrix.Rotation(-.2, 3, "Y"), .014), M))
            P.append(ubah(silinder("topi_t", (1.862, 0, .20), (1.855, 0, .226), .008, n=10, mid="jingga"), M))
        else:
            P.append(ubah(kotak("alur_g", (.30, .06, .012), (1.86, 0, .008), "karet", bev=.004, seg=1), M))
            for yy in (-.018, .018):
                P.append(ubah(kotak("tuas", (.014, .010, .12), (1.90, yy, .06), "logam", Matrix.Rotation(.25, 3, "Y"), .002, 1), M))
                P.append(ubah(kotak("knob_g", (.055, .031, .035), (1.918, yy, .125), "komposit" if yy < 0 else "jingga", bev=.010), M))
    return P


def bak():
    """Panel dinding dalam, sekat belakang, dan detail di belakang jok."""
    P = []
    P.append(kotak("sekat", (.03, .84, .62), (.92, 0, 1.92), "interior", Matrix.Rotation(-.12, 3, "Y"), .01, 1))
    for sg in (-1, 1):
        P.append(kotak("kotak_a", (.10, .20, .26), (.98, sg * .29, 2.02), "komposit", bev=.012))
        P.append(silinder("botol", (1.0, sg * .30, 1.55), (1.0, sg * .30, 1.84), .055, n=18, mid="jingga" if sg > 0 else "logam", bev=.018))
        P.append(pipa("kabel", [(1.0, sg * .30, 1.84), (1.02, sg * .22, 1.92), (.98, sg * .24, 2.1), (.95, sg * .33, 2.25)], .010, 6, "karet", 4))
        for x in (1.10, 1.42, 1.74, 2.06, 2.38, 2.68):             # rusuk dinding dan pipa kabel di bawah ambang
            yy = badan.penampang(badan.DEPAN, x)[2][0] * .955
            P.append(kotak("rusuk_d", (.035, .030, .30), (x, sg * (yy - .012), 2.07), "komposit", bev=.006, seg=1))
        for z in (2.02, 2.06):
            P.append(pipa("jalur", [(x, sg * (badan.penampang(badan.DEPAN, x)[2][0] * .955 - .032), z) for x in (1.0, 1.4, 1.8, 2.2, 2.7)], .010, 6, "karet" if z < 2.05 else "baja", 2))
    P.append(kotak("lantai", (1.7, .48, .02), (1.85, 0, 1.515), "karet", bev=.004, seg=1))
    return P
