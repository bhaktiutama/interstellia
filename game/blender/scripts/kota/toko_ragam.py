"""Toko pendek (dalam 3,4 m) dan toko sudut (4,2 x 4,2 m, dua sisi berkaca) untuk gedung yang tidak memuat toko sedalam 6 m; barang dan cahayanya sama dengan toko_nyata.py.

Toko pendek: pintu dan kaca di z = 0. Toko sudut: kaca di z = 0 dan di x = -2,1, jadi jalur 1,2 m di sepanjang kedua kaca itu selalu kosong untuk pintu mana pun.
"""
import math

import numpy as np

from toko_nyata import BUAH, H, ISI_TOPLES, KAYU, LAYAR, MENU, PALET, PLESTER, PUTIH, Ruang, TOKO, W, sel

RAK = {"pangan": ((226, 226, 220), PUTIH, ["dus", "kaleng", "dus", "botol", "toples"]), "perkakas": ((186, 146, 98), KAYU, ["dus", "kaleng", "dus", "campur"]), "apotek": ((244, 246, 244), PUTIH, ["botol", "dus", "botol", "toples"])}
BUNGA = [(226, 60, 70), (244, 190, 60), (240, 236, 230), (206, 110, 170), (240, 130, 60), (150, 100, 190)]


def ember(s, x, z, b, t=None):
    """Ember bunga potong setinggi b dari lantai."""
    r = s.r
    t = t or r.uniform(0.24, 0.34)
    s.bubut(x, z, [(0.095, b + 0.012), (0.13, b + t), (0.12, b + t)], [(168, 174, 176), (176, 96, 64), (70, 76, 74)][int(r.integers(3))], 10)
    s.catat("bunga", x - 0.17, x + 0.17, b, b + t + 0.42, z - 0.17, z + 0.17)
    c = BUNGA[int(r.integers(6))]
    for _ in range(14):
        a, q = r.uniform(0, 6.28), r.uniform(0.0, 0.16)
        px, pz, y = x + math.cos(a) * q, z + math.sin(a) * q, b + t + r.uniform(0.10, 0.38)
        s.segi([(x + math.cos(a) * 0.05 - 0.004, b + t - 0.02, z), (x + math.cos(a) * 0.05 + 0.004, b + t - 0.02, z), (px + 0.004, y, pz), (px - 0.004, y, pz)], PUTIH, (72, 112, 52))
        s.bubut(px, pz, [(0.010, y - 0.012), (0.042, y + 0.016), (0.030, y + 0.042), (0.001, y + 0.046)], np.clip(np.array(c) * r.uniform(0.8, 1.12), 0, 255) if r.random() < 0.8 else (86, 130, 66), 6)
        g = y - r.uniform(0.06, 0.15)
        s.segi([(px - 0.05, g, pz - 0.01), (px, g - 0.02, pz - 0.03), (px + 0.05, g + 0.03, pz - 0.01), (px, g + 0.03, pz + 0.01)], PUTIH, (80, 124, 58))


def dinding(s, k, sisi, a, L, no=0):
    """Isi sepanjang satu dinding (kerangka rak: sepanjang, atas, keluar)."""
    r = s.r
    s.rangka(sisi, a, L)
    if k == "makan":
        s.kotak(0, L, 0.012, 0.92, 0, 0.42, (112, 76, 50), KAYU, sisi="fkbt", bagi=0.5)
        s.rak(L, 1.30, 2.62, 0.28, ["botol", "toples", "toples"], (92, 62, 42), tingkat=3, harga=False)
        for x in np.arange(0.16, L - 0.1, 0.24):
            if r.random() < 0.7:
                s.cangkir(x, 0.92, 0.24)
    elif k == "roti":
        s.rak(L, 0.0, 2.55, 0.40, "roti", (166, 120, 78), tingkat=6, harga=True)
    elif k in RAK:
        c, tx, isi = RAK[k]
        s.rak(L, 0.0, 2.30, 0.38, isi, c, tx, 6, 1.0)
    elif k == "buku":
        s.rak(L, 0.0, 2.75, 0.30, "buku", (124, 82, 54), tingkat=8, ruas=0.9, harga=False)
    elif k == "busana":
        s.rak(L, 0.30, 2.30, 0.36, "lipat", (214, 188, 152), tingkat=6, harga=False)
        for q in np.arange(0.10, L - 0.28, 0.42):
            s.kotak(q, q + 0.26, 2.30, 2.30 + r.uniform(0.10, 0.24), 0.06, 0.26, PALET[int(r.integers(14))], sel(int(r.integers(16)), 9), sisi="fkbt")
    elif k == "bunga":
        s.kotak(0, L, 0.012, 0.40, 0, 0.36, (150, 112, 74), KAYU, sisi="fkbt", bagi=0.5)
        for x in np.arange(0.22, L - 0.12, 0.40):
            ember(s, x, 0.19, 0.40)
        s.rak(L, 1.35, 2.45, 0.24, "toples", (170, 128, 84), tingkat=3, harga=False)
    elif k == "cukur":
        n = max(1, int(L / 1.15))
        for i in range(n):
            x = (i + 0.5) * L / n - 0.48
            s.kotak(x, x + 0.96, 1.10, 2.15, 0, 0.03, (60, 44, 34), KAYU, sisi="fkbtu")
            s.segi([(x + 0.05, 1.15, 0.032), (x + 0.91, 1.15, 0.032), (x + 0.91, 2.10, 0.032), (x + 0.05, 2.10, 0.032)], PLESTER, (150, 170, 178), bagi=0.3)
            s.kotak(x + 0.10, x + 0.86, 2.20, 2.28, 0.01, 0.07, (255, 244, 224), sisi="fkbtu", nyala=2.6)
            s.kotak(x - 0.06, x + 1.02, 0.80, 0.86, 0, 0.36, (232, 230, 226), PLESTER, sisi="fkbt"), s.kotak(x, x + 0.96, 0.40, 0.80, 0, 0.32, (92, 64, 46), KAYU, sisi="fkb")
            s.isi_rak(x + 0.05, x + 0.55, 0.86, 0.2, 0.20, "botol")
            if no == 0:                                                                                 # kursi cukur menghadap cermin
                c, o = x + 0.48, 0.92
                s.bubut(c, o, [(0.27, 0.012), (0.27, 0.035), (0.05, 0.05), (0.05, 0.40)], (196, 198, 202), 14)
                s.kotak(c - 0.26, c + 0.26, 0.42, 0.57, o - 0.27, o + 0.27, (132, 32, 28), sisi="fkbtu")
                s.kotak(c - 0.24, c + 0.24, 0.55, 1.20, o + 0.21, o + 0.33, (132, 32, 28), sisi="fkbt"), s.kotak(c - 0.13, c + 0.13, 1.24, 1.40, o + 0.225, o + 0.315, (132, 32, 28), sisi="fkbt")
                s.segi([(c + 0.24, 0.55, o + 0.21), (c - 0.24, 0.55, o + 0.21), (c - 0.24, 1.20, o + 0.21), (c + 0.24, 1.20, o + 0.21)], PUTIH, (132, 32, 28))
                for d in (-0.29, 0.29):
                    s.kotak(c + d - 0.03, c + d + 0.03, 0.72, 0.77, o - 0.22, o + 0.22, (34, 32, 32), sisi="fkbt"), s.kotak(c + d - 0.015, c + d + 0.015, 0.50, 0.72, o - 0.02, o + 0.02, (196, 198, 202), sisi="fkb")
    elif k == "cuci":
        n = max(1, int(L / 0.71))
        for i in range(n):
            for y in (0.06, 1.02):
                a = i * L / n
                s.kotak(a, a + 0.69, y, y + 0.92, 0, 0.62, (232, 234, 234), sisi="fkbt", bagi=0.5)
                s.kotak(a + 0.02, a + 0.67, y + 0.76, y + 0.90, 0.62, 0.628, (196, 202, 206), sisi="fkbt")
                s.kotak(a + 0.42, a + 0.62, y + 0.79, y + 0.87, 0.628, 0.632, muka=LAYAR, sisi="f")
                s.kotak(a + 0.06, a + 0.12, y + 0.80, y + 0.86, 0.628, 0.65, (60, 64, 70), sisi="fkbt")
                for ro, c, e in ((0.235, (168, 172, 176), 0.640), (0.195, (40, 48, 56), 0.655), (0.17, (96, 112, 124), 0.650)):
                    m = 16
                    q = [(a + 0.345 + ro * math.cos(t), y + 0.40 + ro * math.sin(t), e) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
                    for j in range(0, m // 2 - 1):
                        s.segi([q[j], q[j + 1], q[m - 2 - j], q[m - 1 - j]], PUTIH, c)
                i2 = int(r.integers(16))
                s.segi([(a + 0.21, y + 0.27, 0.657), (a + 0.48, y + 0.27, 0.657), (a + 0.44, y + 0.42, 0.657), (a + 0.24, y + 0.38, 0.657)], sel(i2, 9))
    else:
        s.rak(L, 0.5, 2.4, 0.34, ["dus", "buku", "campur"], (166, 124, 82), tingkat=5, harga=False)
    s.k = None


def pulau(s, k, x, z):
    """Benda di tengah ruangan, sekitar 1,0 x 0,6 m."""
    r = s.r
    if k == "makan":
        s.meja_bundar(x, z)
        s.kursi(x, z + 0.55, 1), s.kursi(x, z - 0.55, -1)
        s.cangkir(x + 0.12, 0.745, z - 0.08), s.cangkir(x - 0.12, 0.745, z + 0.10)
        s.bubut(x, z, [(0.03, 0.745), (0.035, 0.84), (0.02, 0.86)], (214, 220, 216), 8)
    elif k == "roti":
        s.meja(x, z, 0.95, 0.62, 0.78)
        for a in np.arange(-0.38, 0.40, 0.17):
            for b in (-0.18, 0.02, 0.20):
                s.roti(x + a, 0.785, z + b, 0.072, int(r.integers(2)))
    elif k == "pangan":
        for i, a in enumerate((-0.62, -0.20, 0.22)):
            s.peti_buah(x + a, z - 0.42, 0.58, BUAH[(i + 2) % 6]), s.peti_buah(x + a, z, 0.74, BUAH[i])
        s.kotak(x - 0.64, x + 0.64, 0.012, 0.44, z - 0.40, z, (150, 112, 74), KAYU, sisi="fkb", bagi=0.5), s.kotak(x - 0.64, x + 0.64, 0.012, 0.60, z, z + 0.42, (150, 112, 74), KAYU, sisi="fkb", bagi=0.5)
    elif k in RAK:
        c, tx, isi = RAK[k]
        for o, e, f in (((x - 0.5, 0, z), (1.0, 0, 0), (0, 0, -1.0)), ((x + 0.5, 0, z), (-1.0, 0, 0), (0, 0, 1.0))):
            s.k = (np.array(o), np.array(e), np.array(f))
            s.rak(1.0, 0.0, 1.38, 0.30, isi, c, tx, 4, 1.0)
        s.k = None
    elif k == "buku":
        s.meja(x, z, 1.15, 0.72, 0.78, (150, 100, 66))
        for a in np.arange(-0.50, 0.40, 0.205):
            for d in (-0.26, 0.02):
                q, n = int(r.integers(16)), int(r.integers(1, 7))
                for u in range(n):
                    s.kotak(x + a, x + a + 0.165, 0.78 + u * 0.026, 0.805 + u * 0.026, z + d, z + d + 0.23, PALET[(q * 3) % 14], sisi="fkb")
                y = 0.7805 + n * 0.026
                s.catat("buku", x + a, x + a + 0.165, 0.78, y + 0.03, z + d, z + d + 0.23)
                s.segi([(x + a, y, z + d), (x + a + 0.165, y, z + d), (x + a + 0.165, y, z + d + 0.23), (x + a, y, z + d + 0.23)], sel(q, 8))
    elif k == "busana":
        s.boneka(x - 0.34, z, 2, 4), s.boneka(x + 0.34, z + 0.05, 8, 0)
    elif k == "bunga":
        for i, a in enumerate((-0.36, 0.04, 0.42)):
            ember(s, x + a, z - 0.2, 0.0), ember(s, x + a - 0.05, z + 0.2, 0.0)
    elif k == "cukur":
        for a in (-0.42, 0.10):
            s.kursi(x + a, z, 1, (70, 52, 40))
    elif k == "cuci":
        s.kotak(x - 0.50, x + 0.50, 0.012, 0.86, z - 0.32, z + 0.32, (206, 212, 214), PLESTER, sisi="fkbt", bagi=0.45)
        s.kotak(x - 0.30, x + 0.16, 0.86, 1.08, z - 0.20, z + 0.22, (74, 122, 176), sisi="fkb")
        s.catat("lipat", x - 0.30, x + 0.16, 0.95, 1.18, z - 0.2, z + 0.22)
        for u in range(4):
            s.kotak(x - 0.29 + 0.02 * u, x + 0.15, 1.02 + u * 0.034, 1.05 + u * 0.034, z - 0.19, z + 0.20, tx=sel(int(r.integers(16)), 9), sisi="fkbt")
    else:
        s.kotak(x - 0.55, x + 0.55, 0.012, 0.80, z - 0.30, z + 0.30, (124, 86, 58), KAYU, sisi="fkb", bagi=0.5)
        s.kotak(x - 0.53, x + 0.53, 0.80, 0.81, z - 0.28, z + 0.28, (44, 40, 60), sel(4, 9), sisi="t")
        s.catat("cincin", x - 0.5, x + 0.5, 0.80, 0.95, z - 0.28, z + 0.28)
        for a in np.arange(-0.46, 0.5, 0.115):
            for d in (-0.18, -0.02, 0.14):
                s.kotak(x + a - 0.03, x + a + 0.03, 0.81, 0.835, z + d, z + d + 0.06, (236, 232, 224), sisi="fkbt")
                s.bubut(x + a, z + d + 0.03, [(0.022, 0.836), (0.018, 0.85), (0.001, 0.852)], (228, 186, 84) if r.random() < 0.55 else (214, 220, 226), 6)
        for a in (-0.55, 0.538):
            for d in (-0.30, 0.288):
                s.kotak(x + a, x + a + 0.012, 0.80, 1.05, z + d, z + d + 0.012, (190, 164, 104), sisi="fkbt")
        s.kotak(x - 0.55, x + 0.55, 1.05, 1.062, z - 0.30, z - 0.288, (190, 164, 104), sisi="fkbt"), s.kotak(x - 0.55, x + 0.55, 1.05, 1.062, z + 0.288, z + 0.30, (190, 164, 104), sisi="fkbt")


def meja_kasir(s, k, x0, x1, z0):
    """Konter dengan mesin kasir dan barang khas toko itu."""
    c, tx = {"roti": ((226, 216, 194), KAYU), "makan": ((112, 76, 50), KAYU), "buku": ((110, 72, 48), KAYU), "perkakas": ((120, 84, 56), KAYU), "bunga": ((150, 110, 74), KAYU), "busana": ((214, 206, 194), PUTIH), "cukur": ((92, 64, 46), KAYU), "layanan": ((124, 86, 58), KAYU)}.get(k, ((96, 108, 104), PUTIH))
    s.konter(x0, x1, z0, z0 + 0.44, 1.0, c, tx=tx)
    s.kasir(x1 - 0.42, 1.0, z0 + 0.06)
    if k == "makan":
        s.kotak(x0 + 0.06, x0 + 0.58, 1.0, 1.42, z0 + 0.05, z0 + 0.40, (188, 192, 196), sisi="fkbt")
        s.kotak(x0 + 0.10, x0 + 0.54, 1.04, 1.24, z0 + 0.035, z0 + 0.06, (44, 46, 50), sisi="fkb")
        for a in (0.16, 0.32, 0.48):
            s.cangkir(x0 + a, 1.42, z0 + 0.22)
    elif k == "roti":
        for a in np.arange(x0 + 0.12, x1 - 0.72, 0.155):
            for d in (0.12, 0.30):
                c2 = [(214, 150, 84), (176, 106, 54), (246, 226, 206), (118, 62, 38)][int(s.r.integers(4))]
                s.catat("kue", a - 0.07, a + 0.07, 1.0, 1.14, z0 + d - 0.08, z0 + d + 0.08)
                s.bubut(a, z0 + d, [(0.050, 1.001), (0.062, 1.035), (0.040, 1.075), (0.001, 1.085)], c2, 8)
    elif k == "bunga":
        for i in range(3):
            s.kotak(x0 + 0.10 + i * 0.12, x0 + 0.19 + i * 0.12, 1.0, 1.32, z0 + 0.15, z0 + 0.24, BUNGA[i], sisi="fkbt")
    else:
        s.kotak(x0 + 0.08, x0 + 0.46, 1.0, 1.20, z0 + 0.10, z0 + 0.36, (238, 200, 80), muka=sel(20), sisi="fkbt")
        s.catat("dus", x0 + 0.08, x0 + 0.46, 1.0, 1.2, z0 + 0.1, z0 + 0.36)


def lampu(s, k, D):
    if k in ("pangan", "perkakas", "apotek", "cuci", "layanan", "cukur"):
        s.panel_lampu(xs=(-0.95, 0.95), zs=(D * 0.34, D * 0.76), watt=44)
    elif k == "busana":
        for x in (-1.2, 0.1, 1.3):
            for z in (D * 0.36, D * 0.76):
                s.sorot(x, z, 28)
    else:
        w = {"makan": (120, 44, 34), "roti": (232, 224, 208), "buku": (58, 82, 66), "bunga": (74, 82, 70)}[k]
        for x in (-1.05, 0.15, 1.25):
            for z in (D * 0.36, D * 0.72):
                s.gantung(x, 2.38, z, w, 26, 0.15)


KULIT = {"makan": ((214, 190, 152), "kayu", (255, 255, 255), "gelap", (96, 68, 46)), "roti": ((240, 228, 204), "kayu", (255, 255, 255), "kayu", (232, 224, 206)), "pangan": ((236, 234, 224), "ubin", (255, 255, 255), "panel", None),
         "buku": ((126, 80, 58), "kayu", (226, 206, 190), "plester", (92, 58, 38)), "apotek": ((238, 244, 242), "ubin", (255, 255, 255), "panel", None), "perkakas": ((206, 196, 172), "ubin", (196, 180, 160), "panel", None),
         "busana": ((232, 226, 218), "kayu", (255, 255, 255), "gelap", None), "bunga": ((206, 214, 194), "kayu", (214, 208, 196), "kayu", None), "cukur": ((226, 230, 230), "ubin", (255, 255, 255), "panel", (70, 96, 104)),
         "cuci": ((210, 226, 232), "ubin", (255, 255, 255), "panel", None), "layanan": ((214, 204, 186), "ubin", (255, 255, 255), "panel", (104, 74, 50))}


def pendek(k):
    D = 3.4
    s = Ruang(500 + TOKO.index(k), D)
    s.kulit(*KULIT[k])
    lampu(s, k, D)
    L = -W / 2
    dinding(s, k, "belakang", L + 0.50, W - 1.0, 1)
    for i, sisi in enumerate(("kiri", "kanan")):
        a = 1.62 if k == "cuci" and i else 1.10
        dinding(s, k, sisi, a, D - a - (0.75 if k == "cuci" else 0.55), 1)
    if k == "cukur":                                                                                    # kursi cukur di kedua dinding samping, tanpa konter tengah
        for sx in (-1, 1):
            s.k = (np.array([sx * (W / 2 - 0.03), 0, 1.5 if sx < 0 else 2.6]), np.array([0, 0, -float(sx)]), np.array([-float(sx), 0, 0]))
            c, o = 0.55, 0.90
            s.bubut(c, o, [(0.27, 0.012), (0.27, 0.035), (0.05, 0.05), (0.05, 0.40)], (196, 198, 202), 14)
            s.kotak(c - 0.26, c + 0.26, 0.42, 0.57, o - 0.27, o + 0.27, (132, 32, 28), sisi="fkbtu")
            s.kotak(c - 0.24, c + 0.24, 0.55, 1.20, o + 0.21, o + 0.33, (132, 32, 28), sisi="fkbt")
            s.k = None
    else:
        meja_kasir(s, k, -0.62, 0.78, D - 1.38 if k == "cuci" else D - 1.22)
    s.gambar("kiri", 0.36, 1.35, 0.6, 0.8, MENU if k in ("makan", "roti") else (2, 10, 4, 12))
    s.gambar("kanan", 0.36, 1.35, 0.6, 0.8, (0, 10, 2, 12))
    s.tanaman(L + 0.24, D - 0.24, 1.3) if k not in ("cuci",) else None
    return s


def sudut(k):
    D = 4.2
    s = Ruang(700 + TOKO.index(k), D, True)
    s.kulit(*KULIT[k])
    lampu(s, k, D)
    R = W / 2
    a = 1.70 if k == "cuci" else 1.15
    dinding(s, k, "kanan", a, D - a - (0.75 if k == "cuci" else 0.50), 0)
    dinding(s, k, "belakang", -0.85, R + 0.85 - 0.55, 1)
    pulau(s, k, -0.15 if k == "cukur" else 0.20, 1.75 if k != "makan" else 1.95)
    if k == "makan":
        pulau(s, k, -0.50, 3.15)
    meja_kasir(s, k, -0.30 if k != "makan" else 0.25, 1.05 if k != "makan" else 1.40, D - 1.32 if k == "cuci" else D - 1.18)
    s.gambar("kanan", 0.36, 1.35, 0.6, 0.8, MENU if k in ("makan", "roti") else (6, 10, 8, 12))
    s.tanaman(R - 0.24, D - 0.24, 1.3) if k != "cuci" else None
    return s


RUPA = ["apel", "jeruk", "pir", "lemon", "anggur", "kopi", "roti", "kue", "botol", "dus", "kaleng", "toples", "buku", "baju", "bunga", "alat", "cincin", "obat"]


def rupa(k):
    """Satu barang yang diambil pemain, berdiri di titik nol dan tampil di tangan."""
    s = Ruang(900 + RUPA.index(k))
    s.D = 99.0
    if k in ("apel", "jeruk", "pir", "lemon", "anggur"):
        c = {"apel": (196, 40, 32), "jeruk": (232, 140, 36), "pir": (150, 172, 62), "lemon": (236, 206, 70), "anggur": (110, 40, 84)}[k]
        if k == "anggur":
            for i in range(26):
                a, h = i * 2.4, 0.012 + (i % 7) * 0.016
                q = 0.034 * (0.35 + h / 0.11)
                s.bubut(q * math.cos(a), q * math.sin(a), [(0.001, h), (0.010, h + 0.004), (0.012, h + 0.012), (0.009, h + 0.021), (0.001, h + 0.024)], np.clip(np.array(c) * s.r.uniform(0.8, 1.3), 0, 255), 8)
            s.bubut(0, 0, [(0.003, 0.11), (0.002, 0.15)], (92, 74, 40), 6)
        else:
            t = 0.050 if k == "pir" else 0.040
            s.bubut(0, 0, [(0.004, 0.004), (0.022, 0.001), (0.036, 0.016), (0.040, 0.034), (0.030 if k == "pir" else 0.036, 0.054), (0.018 if k == "pir" else 0.022, 0.030 + t), (0.006, 0.026 + t), (0.001, 0.022 + t)], c, 18)
            s.bubut(0, 0, [(0.002, 0.024 + t), (0.0016, 0.044 + t)], (84, 62, 36), 6)
            s.segi([(0, 0.032 + t, 0), (0.016, 0.040 + t, -0.006), (0.034, 0.036 + t, 0), (0.016, 0.034 + t, 0.008)], PUTIH, (74, 120, 56)), s.segi([(0.034, 0.036 + t, 0), (0.016, 0.040 + t, -0.006), (0, 0.032 + t, 0), (0.016, 0.034 + t, 0.008)], PUTIH, (74, 120, 56))
    elif k == "kopi":
        s.bubut(0, 0, [(0.001, 0.0), (0.030, 0.0), (0.040, 0.095), (0.042, 0.098), (0.042, 0.104), (0.036, 0.106), (0.034, 0.116), (0.001, 0.116)], (244, 242, 236), 20, warna=[(244, 242, 236)] * 2 + [(60, 42, 30)] * 5)
        s.bubut(0, 0, [(0.0345, 0.032), (0.0385, 0.074)], (150, 100, 62), 20, tx=KAYU)
    elif k == "roti":
        s.bubut(0, 0, [(0.001, 0.0), (0.066, 0.0), (0.080, 0.022), (0.070, 0.050), (0.036, 0.066), (0.001, 0.069)], (255, 250, 240), 18, tx=(12, 10, 13, 11))
    elif k == "kue":
        s.bubut(0, 0, [(0.034, 0.0), (0.046, 0.045)], (176, 106, 54), 18), s.bubut(0, 0, [(0.050, 0.045), (0.054, 0.056), (0.040, 0.076), (0.018, 0.092), (0.001, 0.095)], (246, 226, 206), 18), s.bubut(0, 0, [(0.006, 0.090), (0.011, 0.098), (0.007, 0.108), (0.001, 0.110)], (196, 40, 44), 10)
    elif k == "botol":
        s.bubut(0, 0, [(0.001, 0.0), (0.034, 0.0), (0.035, 0.155), (0.013, 0.195), (0.013, 0.225)], n=18, tx=sel(3, 5)), s.bubut(0, 0, [(0.0145, 0.222), (0.0145, 0.243), (0.001, 0.243)], (190, 160, 90), 12)
    elif k == "dus":
        s.kotak(-0.065, 0.065, 0.0, 0.18, -0.028, 0.028, PALET[1], muka=sel(9), sisi="fkbt")
    elif k == "obat":
        s.kotak(-0.05, 0.05, 0.0, 0.065, -0.018, 0.018, (246, 248, 248), muka=sel(37), sisi="fkbt")
    elif k == "kaleng":
        s.bubut(0, 0, [(0.036, 0.0), (0.036, 0.110)], n=20, tx=sel(5, 4)), s.bubut(0, 0, [(0.0375, 0.108), (0.0375, 0.113), (0.033, 0.111), (0.001, 0.110)], (178, 180, 184), 20)
    elif k == "toples":
        s.bubut(0, 0, [(0.001, 0.0), (0.042, 0.0), (0.045, 0.095), (0.036, 0.108)], (150, 40, 34), 18), s.bubut(0, 0, [(0.040, 0.106), (0.040, 0.126), (0.001, 0.128)], (186, 160, 96), 18)
    elif k == "buku":
        s.kotak(-0.070, 0.070, 0.0, 0.205, -0.016, 0.016, PALET[2], muka=sel(6, 8), sisi="fkbt")
        s.kotak(0.0705, 0.071, 0.004, 0.201, -0.013, 0.013, (232, 224, 206), sisi="b")
    elif k == "baju":
        for i in range(2):
            s.kotak(-0.13, 0.13, i * 0.034, i * 0.034 + 0.031, -0.10, 0.10, tx=sel(4 + i * 5, 9), sisi="fkbt")
    elif k == "bunga":
        for i in range(9):
            a, q = i * 2.4, 0.016 * math.sqrt(i)
            x, z, y = 1.6 * q * math.cos(a), 1.6 * q * math.sin(a), 0.27 + 0.02 * (i % 3)
            s.bubut(x * 0.7, z * 0.7, [(0.0022, 0.0), (0.0018, y)], (72, 112, 52), 5)
            s.bubut(x, z, [(0.006, y - 0.010), (0.026, y + 0.010), (0.020, y + 0.026), (0.001, y + 0.029)], BUNGA[i % 3], 10)
        s.bubut(0, 0, [(0.018, 0.03), (0.052, 0.23)], (226, 214, 188), 14)
    elif k == "alat":
        s.kotak(-0.011, 0.011, 0.0, 0.24, -0.008, 0.008, (176, 128, 84), KAYU, sisi="fkbt"), s.kotak(-0.05, 0.036, 0.23, 0.262, -0.013, 0.013, (120, 124, 130), sisi="fkbtu"), s.kotak(0.036, 0.062, 0.238, 0.254, -0.010, 0.010, (150, 154, 160), sisi="fkbtu")
    else:                                                        # kotak cincin terbuka
        s.kotak(-0.026, 0.026, 0.0, 0.026, -0.026, 0.026, (60, 26, 40), sisi="fkbt")
        n = 20
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            for z0, z1 in ((-0.002, 0.002),):
                p = [(math.cos(t) * q, 0.036 + math.sin(t) * q, z) for t, q, z in ((a, 0.0115, z0), (b, 0.0115, z0), (b, 0.0115, z1), (a, 0.0115, z1))]
                s.segi(p, PUTIH, (228, 186, 84)), s.segi([(math.cos(t) * q, 0.036 + math.sin(t) * q, z0) for t, q in ((b, 0.0095), (a, 0.0095), (a, 0.0115), (b, 0.0115))], PUTIH, (228, 186, 84))
        s.bubut(0, 0, [(0.0045, 0.0475), (0.0055, 0.051), (0.003, 0.054), (0.001, 0.0542)], (210, 236, 250), 8, nyala=0.4)
    return s


def ringan(s):
    """Cahaya sederhana tanpa Cycles untuk barang kecil di tangan: terang dari atas, sisi sedikit lebih gelap."""
    P, U, C, N = np.array(s.P), np.array(s.U), np.repeat(np.array(s.C)[:, None], 4, 1), np.array(s.N)
    n = len(P)
    nm = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0])
    nm /= np.linalg.norm(nm, axis=1, keepdims=True) + 1e-12
    q = (0.50 + 0.28 * nm[:, 1] + 0.16 * nm[:, 0] - 0.10 * nm[:, 2])[:, None, None]
    ny = N[:, None, None]
    A, B = C * np.where(ny > 0, ny + q, q), C * q
    f = lambda a: (np.sqrt(np.clip(a / 4.0, 0, 1)) * 255 + 0.5).astype(np.uint8)
    pos = np.stack([P[..., 0], P[..., 1], -P[..., 2]], -1)
    t = np.arange(4 * n).reshape(-1, 4)
    t = np.stack([t[:, [0, 2, 1]], t[:, [0, 3, 2]]], 1).reshape(-1, 3)
    m = n * 6
    return dict(v=pos.reshape(-1, 3), uv=U.reshape(-1, 2), a=f(A).reshape(-1, 3), b=f(B).reshape(-1, 3), f=t, pajang=m, belakang=m, halang=np.zeros((1, 42), np.uint8), barang="[]", D=0.0, sudut=False)
