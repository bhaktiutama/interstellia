"""Bidang gambar (blueprint) KS-07S: sambungan panel, baut, palka, blok warna, digambar dalam meter.

Tiap bidang adalah proyeksi bagian pesawat (atas, bawah, sayap, sirip). Pelukis tekstur mengambil nilainya
menurut posisi 3D tiap teksel, jadi garis panel menyambung melewati batas UV.
"""
import math

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage, signal

import badan

PPM = 400          # piksel per meter hasil akhir
SS = 2             # supersampling


class Bidang:
    def __init__(self, x0, x1, v0, v1):
        self.x0, self.x1, self.v0, self.v1 = x0, x1, v0, v1
        self.w, self.h = int((x1 - x0) * PPM), int((v1 - v0) * PPM)
        self.L = {}
        self.cos = None            # tabel kemiringan kulit: baut di dinding curam digambar gepeng supaya bulat di badan

    def pasang_kemiringan(self, bawah=False):
        xs = np.linspace(self.x0, self.x1, 90)
        vs = np.linspace(self.v0, self.v1, 400)
        T = np.ones((90, 400))
        for i, x in enumerate(xs):
            x = float(np.clip(x, -4.55, 5.3))
            P = badan.penampang(badan.DEPAN if x > badan.X_BIBIR else badan.BELAKANG, x)
            P = P[8:][::-1] if bawah else P[:8]
            for a, b in zip(P[:-1], P[1:]):
                d = b - a
                q = (vs >= a[0]) & (vs <= b[0])
                T[i, q] = max(.3, abs(d[0]) / max(np.hypot(*d), 1e-6))
        self.cos = T

    def miring(self, c):
        if self.cos is None:
            return 1.0
        i = int(np.clip((c[0] - self.x0) / (self.x1 - self.x0) * 89, 0, 89))
        j = int(np.clip((c[1] - self.v0) / (self.v1 - self.v0) * 399, 0, 399))
        return self.cos[i, j]

    def lapis(self, n):
        if n not in self.L:
            im = Image.new("L", (self.w * SS, self.h * SS), 0)
            self.L[n] = (im, ImageDraw.Draw(im))
        return self.L[n][1]

    def p(self, q):
        return ((q[0] - self.x0) * PPM * SS, (q[1] - self.v0) * PPM * SS)

    def garis(self, pts, lebar=.009, lapis="alur", baut=None, jarak=.075, geser=.028, sisi=(1, -1), nilai=255):
        d = self.lapis(lapis)
        P = [self.p(q) for q in pts]
        d.line(P, fill=nilai, width=max(1, round(lebar * PPM * SS)), joint="curve")
        if baut:
            for a, b in zip(pts[:-1], pts[1:]):
                a, b = np.array(a, float), np.array(b, float)
                L = np.linalg.norm(b - a)
                if L < .08:
                    continue
                t = (b - a) / L
                n = np.array([-t[1], t[0]])
                k = max(2, int(L / jarak))
                for i in range(k):
                    c = a + t * L * (i + .5) / k
                    for s in sisi:
                        g = n * geser * s
                        self.baut(c + g * np.array([1, self.miring(c)]), baut)

    def baut(self, c, r=.006, lapis="baut"):
        x, y = self.p(c)
        q = r * PPM * SS
        k = q * self.miring(c)
        self.lapis(lapis).ellipse([x - q, y - k, x + q, y + k], fill=255)

    def poli(self, pts, lapis, nilai=255):
        self.lapis(lapis).polygon([self.p(q) for q in pts], fill=nilai)

    def palka(self, x, v, w, h, r=.03, baut=.007, naik=None, sorong=0, lebar=.008, jarak=.09):
        """Pintu servis persegi bersudut bulat dengan baut keliling."""
        d = self.lapis("alur")
        a, b = self.p((x - w / 2, v - h / 2)), self.p((x + w / 2, v + h / 2))
        d.rounded_rectangle([*a, *b], r * PPM * SS, outline=255, width=round(lebar * PPM * SS))
        if naik:
            self.lapis(naik).rounded_rectangle([*a, *b], r * PPM * SS, fill=255)
        if baut:
            m = .024
            kx, kv = max(1, round((w - 2 * m) / jarak)), max(1, round((h - 2 * m) / jarak))
            for i in range(kx + 1):
                for s in (-1, 1):
                    self.baut((x - w / 2 + m + (w - 2 * m) * i / kx, v + s * (h / 2 - m)), baut)
            for i in range(1, kv):
                for s in (-1, 1):
                    self.baut((x + s * (w / 2 - m), v - h / 2 + m + (h - 2 * m) * i / kv), baut)

    def lingkar(self, x, v, r, lebar=.008, lapis="alur", isi=False, baut=0):
        c = self.p((x, v))
        q = r * PPM * SS
        k = [c[0] - q, c[1] - q, c[0] + q, c[1] + q]
        d = self.lapis(lapis)
        d.ellipse(k, fill=255) if isi else d.ellipse(k, outline=255, width=round(lebar * PPM * SS))
        for i in range(baut):
            a = 2 * math.pi * i / baut
            self.baut((x + (r - .024) * math.cos(a), v + (r - .024) * math.sin(a)), .006)

    def busur(self, x, v, r, a0, a1, lebar=.009, baut=0):
        """Busur (derajat): dipakai bila lingkaran penuh akan naik ke dinding rumah mesin."""
        t = np.radians(np.linspace(a0, a1, 60))
        self.garis([(x + r * math.cos(q), v + r * math.sin(q)) for q in t], lebar)
        for q in np.radians(np.linspace(a0 + 4, a1 - 4, baut)):
            self.baut((x + (r - .026) * math.cos(q), v + (r - .026) * math.sin(q)), .006)

    def kisi(self, x, v, w, h, n, arah="x"):
        """Ventilasi berkisi: ceruk dengan bilah."""
        self.palka(x, v, w + .04, h + .04, .018, 0)
        for i in range(n):
            t = (i + .5) / n
            if arah == "x":
                xc = x - w / 2 + w * t
                self.poli([(xc - w / n * .30, v - h / 2), (xc + w / n * .30, v - h / 2), (xc + w / n * .30, v + h / 2), (xc - w / n * .30, v + h / 2)], "kisi")
            else:
                vc = v - h / 2 + h * t
                self.poli([(x - w / 2, vc - h / n * .30), (x + w / 2, vc - h / n * .30), (x + w / 2, vc + h / n * .30), (x - w / 2, vc + h / n * .30)], "kisi")

    def selesai(self, benih=1):
        """Turunkan ke PPM, beri nomor panel, hitung lelehan kotoran ke arah belakang (-x)."""
        out = {}
        for n, (im, _) in self.L.items():
            out[n] = np.asarray(im.resize((self.w, self.h), Image.BOX), np.float32) / 255
        nol = np.zeros((self.h, self.w), np.float32)
        for n in ("alur", "baut", "kisi", "gelap", "jingga", "abu", "naik", "injak", "ubin", "garis_putih"):
            out.setdefault(n, nol)
        lab, k = ndimage.label(np.maximum(out["alur"], out["ubin"]) < .30)
        out["panel"] = lab.astype(np.int32)
        self.n_panel = k
        r = np.random.default_rng(benih)
        der = ndimage.gaussian_filter(r.random((self.h, 1)).repeat(1, 1), (2.2, 0))
        der = (der - der.min()) / np.ptp(der)
        sumber = (out["alur"] * .5 + out["baut"] * 1.3 + out["kisi"] * .8) * (ndimage.gaussian_filter(r.random((self.h, self.w)).astype(np.float32), 5) > .5)
        a = math.exp(-1 / (.22 * PPM))
        leleh = signal.lfilter([1 - a], [1, -a], (sumber * der)[:, ::-1], axis=1)[:, ::-1]
        leleh = ndimage.gaussian_filter(leleh, (1.0, 0))
        out["leleh"] = np.clip(leleh * 9, 0, 1).astype(np.float32)
        out["rongga"] = ndimage.gaussian_filter(np.maximum(out["alur"], out["kisi"]), 4).astype(np.float32)
        self.L = {}
        self.out = out
        return self

    def ambil(self, n, x, v, order=1):
        c = np.stack([(v - self.v0) * PPM - .5, (x - self.x0) * PPM - .5])
        return ndimage.map_coordinates(self.out[n], c, order=order, mode="nearest")


def tepi(tabel, x, j):
    return float(badan.penampang(tabel, x)[j][0])


def longeron(j, x0, x1, n=40, geser=0.0):
    out = []
    for x in np.linspace(x0, x1, n):
        t = badan.DEPAN if x > badan.X_BIBIR else badan.BELAKANG
        out.append((x, tepi(t, x, j) + geser))
    return out


def _tepi_sayap(j_geser):
    """Tepi strake dan sayap dalam dari hidung sampai batang lipat, digeser ke dalam."""
    return [(x, y - j_geser) for x, y in longeron(7, 5.28, -.78, 60)]


def atas():
    B = Bidang(-5.0, 5.6, 0, 3.25)
    B.pasang_kemiringan()
    G = B.garis
    # blok warna: pelindung panas gelap di tepi depan, panel antisilau depan kanopi, tapak injak
    luar, dalam = _tepi_sayap(-.1), _tepi_sayap(.135)
    B.poli(luar + dalam[::-1], "gelap")
    G(dalam, .009)
    for x in np.arange(4.9, -.8, -.42):                       # ubin tepi depan
        t = badan.DEPAN if x > badan.X_BIBIR else badan.BELAKANG
        y = tepi(t, x, 7)
        G([(x, y - .135), (x - .05, y + .1)], .006)
    B.poli([(5.4, 0), (5.4, .19), (3.46, .262), (3.46, 0)], "gelap")
    G([(5.4, .19), (3.40, .262)], .007)
    G([(5.4, .5), (5.08, .5), (5.08, 0)], .007)
    w = [(2.42, .72), (2.42, 1.10), (1.30, 1.42), (1.12, 1.34), (1.12, .74)]
    B.poli(w, "injak")
    G(w + w[:1], .006)
    # hidung sampai kanopi
    for x in (4.72, 4.15, 3.62):
        G([(x, .20), (x, tepi(badan.DEPAN, x, 7) - .135)], baut=.006)
    G(longeron(4, 4.72, 3.62, 12), .008)
    B.palka(4.43, .37, .34, .20)
    B.palka(3.88, .42, .32, .20)
    B.palka(3.88, .655, .30, .13, naik="naik")
    # sisi kokpit
    K = badan.garis_kanopi(.075)
    G([p for p in K if p[1] > .05], .007, baut=.0055, sisi=(1,), geser=-.025, jarak=.085)
    for x in (3.05, 2.5, 1.95):
        G([(x, tepi(badan.DEPAN, x, 2) + .04), (x - .10, tepi(badan.DEPAN, x, 7) - .135)], baut=.006 if x != 1.95 else None)
    B.palka(2.78, .84, .30, .16, naik="abu")
    B.lingkar(2.66, 1.02, .040, .007)
    G([(.92, .62), (.86, 1.52)], baut=.006)
    G([(.62, 0), (.62, .62)], baut=.006)
    # punggung dan rumah mesin
    G([(x, y + .012) for x, y in longeron(3, .50, -4.5, 40)], .010)
    for x in (-.30, -1.35, -2.45, -3.46):
        G([(x, 0), (x, .60)], baut=.006)
    G([(-3.95, 0), (-3.95, .5)], .008)
    B.palka(-3.71, .19, .34, .20)
    G(longeron(6, .10, -4.5, 40, .04), .009, baut=.006, jarak=.09)
    for x in (-.05, -.62, -1.62, -2.62, -3.42, -4.12):
        G([(x, .64), (x, 1.70)], baut=.0065, jarak=.08)
    G([(-.05, 1.09), (-1.62, 1.07)], .007)
    G([(-2.62, 1.05), (-4.12, 1.0)], .007, baut=.0055)
    B.palka(-1.12, .86, .62, .22, naik="naik")
    B.palka(-1.16, 1.27, .50, .22)
    B.palka(-2.10, 1.05, .74, .46, .05, .0075, naik="abu")
    B.kisi(-3.02, .88, .44, .15, 8)
    B.kisi(-3.02, 1.18, .44, .15, 8)
    B.palka(-3.78, 1.13, .34, .20)
    B.poli([(-.12, .60), (-.12, 1.75), (-.24, 1.75), (-.24, .60)], "jingga")      # pita aksen melingkari rumah mesin
    B.poli([(-.28, .60), (-.28, 1.75), (-.31, 1.75), (-.31, .60)], "jingga")
    # sayap dalam dan kipas
    B.busur(-1.72, 2.30, .735, -46, 226, baut=20)
    G([(-.98, 1.72), (-.98, 2.80)], .008)
    G([(-2.47, 1.68), (-2.47, 2.96)], baut=.006)
    G([(-2.98, 1.64), (-2.98, 2.96)], .009, baut=.006, sisi=(1,))
    G([(-2.98, 2.30), (-3.75, 2.30)], .012)                    # flap dalam
    B.palka(-2.72, 1.98, .34, .30)
    B.palka(-2.72, 2.62, .30, .22, naik="abu")
    B.palka(-.62, 2.12, .34, .26)
    G([(.42, 1.74), (.42, 2.2)], .008)
    for y in (1.86, 2.55):
        B.lingkar(-3.18, y, .022, .006)
    # titik angkat dan lubang isi bahan bakar
    B.lingkar(-.40, 1.93, .075, .008, baut=6)
    for x, y in ((3.40, .74), (.30, 1.80), (-2.30, 1.72)):
        B.lingkar(x, y, .028, .006)
    return B.selesai(3)


def bawah():
    """Perut: ubin pelindung panas bersusun bata, dengan pintu kaki dan palka servis."""
    B = Bidang(-5.0, 5.6, 0, 3.25)
    B.pasang_kemiringan(True)
    G = B.garis
    luas = [(5.4, 0)] + longeron(9, 5.25, -4.5, 50, -.02) + [(-4.5, 0)]
    u = B.lapis("ubin")
    px = PPM * SS
    tx, tv = .27, .18
    for j in range(int(3.25 / tv) + 1):
        y = j * tv
        u.line([B.p((-5, y)), B.p((5.6, y))], fill=150, width=round(.005 * px))
        for i in range(int(10.6 / tx) + 2):
            x = 5.6 - i * tx - (j % 2) * tx / 2
            u.line([B.p((x, y)), B.p((x, y + tv))], fill=150, width=round(.005 * px))
    # di luar lunas mesin: bukan ubin, kulit logam bercat gelap berpanel besar
    ubin = Image.new("L", B.L["ubin"][0].size, 0)
    from PIL import ImageChops
    ImageDraw.Draw(ubin).polygon([B.p(q) for q in luas], fill=255)
    im = ImageChops.multiply(B.L["ubin"][0], ubin)
    B.L["ubin"] = (im, ImageDraw.Draw(im))
    B.poli(luas, "naik")
    G(longeron(9, 5.25, -4.5, 50, -.02), .010, baut=.006, sisi=(1,), jarak=.10)
    for x in (4.2, 3.0, 1.8, .6, -.6, -1.05, -2.45, -3.3):
        a = tepi(badan.DEPAN if x > badan.X_BIBIR else badan.BELAKANG, x, 9)
        c = tepi(badan.DEPAN if x > badan.X_BIBIR else badan.BELAKANG, x, 7)
        if c - a > .15:
            G([(x, a), (x - .08, c)], baut=.006)
    B.lingkar(-1.72, 2.30, .735, .009, baut=26)
    B.palka(.05, .30, .60, .40, .04, .008, naik="abu")
    B.palka(1.25, .30, .50, .34, .04, .008)
    B.palka(-3.35, .33, .56, .36, .04, .008)
    B.palka(.1, 1.95, .40, .22, naik="abu")
    B.palka(-2.70, 2.2, .30, .34)
    B.lingkar(-.65, 1.62, .09, .009, baut=8)
    for x in (2.2, -.9):
        B.lingkar(x, .62, .035, .007)
    return B.selesai(5)


def sayap():
    (l0, t0), (l1, t1) = badan.SAYAP["akar"], badan.SAYAP["ujung"]
    f = lambda c, q: tuple(l0[i] * (1 - c) * (1 - q) + t0[i] * c * (1 - q) + l1[i] * (1 - c) * q + t1[i] * c * q for i in range(2))
    B = Bidang(-4.1, -.5, 2.8, 5.3)
    G = B.garis
    B.poli([f(-.1, -.1), f(-.1, 1.1), f(.085, 1.1), f(.085, -.1)], "gelap")
    G([f(.085, 0), f(.085, 1)], .008)
    for q in (.2, .4, .6, .8):
        G([f(0, q), f(.085, q)], .006)
    G([f(.42, 0), f(.42, 1)], .008, baut=.006, jarak=.085)
    G([f(.70, 0), f(.70, 1)], .008, baut=.0055, sisi=(-1,), jarak=.085)
    for q in (.07, .36, .66, .92):
        G([f(.085, q), f(.70, q)], .008, baut=.006 if q in (.36, .66) else None)
    a, b = f(.25, .21), f(.56, .21)
    B.palka(a[0], a[1], .26, .18)
    B.palka(b[0], b[1], .24, .26, naik="abu")
    c = f(.55, .52)
    B.palka(c[0], c[1], .20, .20)
    B.poli([f(-.1, .80), f(1.1, .80), f(1.1, .865), f(-.1, .865)], "jingga")
    B.poli([f(-.1, .885), f(1.1, .885), f(1.1, .90), f(-.1, .90)], "jingga")
    G([f(.80, .12), f(.80, .84)], .006)
    return B.selesai(7)


def sirip():
    (l0, t0), (l1, t1) = badan.SIRIP["akar"], badan.SIRIP["ujung"]
    f = lambda c, q: (l0[0] * (1 - c) * (1 - q) + t0[0] * c * (1 - q) + l1[0] * (1 - c) * q + t1[0] * c * q, l0[2] * (1 - q) + l1[2] * q)
    B = Bidang(-5.0, -1.7, 2.0, 3.9)
    G = B.garis
    B.poli([f(-.1, -.1), f(-.1, 1.1), f(.10, 1.1), f(.10, -.1)], "gelap")
    G([f(.10, 0), f(.10, 1)], .008)
    for q in (.25, .5, .75):
        G([f(0, q), f(.10, q)], .006)
    B.poli([f(-.1, .70), f(1.1, .70), f(1.1, 1.1), f(-.1, 1.1)], "jingga")
    B.poli([f(-.1, .655), f(1.1, .655), f(1.1, .675), f(-.1, .675)], "jingga")
    G([f(.10, .70), f(1, .70)], .008, baut=.006)
    G([f(.45, .0), f(.45, .70)], .008, baut=.006, jarak=.085)
    G([f(.10, .16), f(.70, .16)], .008, baut=.006)
    G([f(.10, .42), f(.45, .42)], .008)
    c = f(.27, .29)
    B.palka(c[0], c[1], .28, .18, naik="abu")
    c = f(.57, .30)
    B.palka(c[0], c[1], .16, .22)
    return B.selesai(9)
