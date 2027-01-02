"""Lembar gambar isi gedung kantor dan menara (T_Gedung.webp, 4096): batu, kayu, karpet, logam, plafon, kain, layar komputer, lukisan, papan, rak server.
Semua tulisan dan lambang karangan sendiri. python gedung_lembar.py berkas.webp"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S, K = 4096, 512
R = np.random.default_rng(11)
F = "/usr/share/fonts/truetype/dejavu/"
HURUF = [F + "DejaVuSans-Bold.ttf", F + "DejaVuSerif-Bold.ttf", F + "DejaVuSansMono.ttf", F + "DejaVuSans.ttf"]
A = Image.new("RGB", (S, S), (255, 255, 255))
Y, X = np.mgrid[0:K, 0:K].astype(float)


def derau(fx, fy=None, oktaf=5, bibit=0, susut=0.5):
    """Derau bertingkat yang bersambung di tepi, 0..1."""
    fy = fy or fx
    r = np.random.default_rng(1000 + bibit)
    h = np.zeros((K, K))
    k = 1.0
    for o in range(oktaf):
        nx, ny = int(fx * 2 ** o), int(fy * 2 ** o)
        if nx > K or ny > K:
            break
        g = r.random((ny, nx))
        u, v = X / K * nx, Y / K * ny
        i, j = u.astype(int), v.astype(int)
        a, b = u - i, v - j
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        q = lambda y, x: g[y % ny, x % nx]
        h += k * ((q(j, i) * (1 - a) + q(j, i + 1) * a) * (1 - b) + (q(j + 1, i) * (1 - a) + q(j + 1, i + 1) * a) * b)
        k *= susut
    return (h - h.min()) / (h.max() - h.min())


def campur(a, b, t):
    return np.asarray(a, float) * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]


def taruh(no, a):
    if not isinstance(a, Image.Image):
        a = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    A.paste(a.convert("RGB").resize((K, K), Image.LANCZOS) if a.size != (K, K) else a.convert("RGB"), (no % 8 * K, no // 8 * K))


def huruf(t, w, h, j=0):
    f = ImageFont.truetype(HURUF[j], 100)
    b = f.getbbox(t)
    return ImageFont.truetype(HURUF[j], max(7, int(100 * min(w / max(b[2] - b[0], 1), h / max(b[3] - b[1], 1)))))


def tulis(g, x, y, t, w, h, c, j=0):
    f = huruf(t, w, h, j)
    b = f.getbbox(t)
    g.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), t, c, font=f)


def nat(a, n, lebar=2, k=0.72):
    """Garis sambungan ubin n x n."""
    p = K / n
    m = np.minimum(np.minimum(X % p, p - X % p), np.minimum(Y % p, p - Y % p))
    return a * (1 - (1 - k) * np.clip(1.5 - m / lebar, 0, 1))[..., None]


def batu(dasar, urat, bibit, rapat=3, kuat=0.8, tipis=26):
    n = derau(rapat, bibit=bibit)
    m = derau(rapat * 2, bibit=bibit + 1)
    w = np.abs(np.sin((X / K * 2 + n * 3.2 + m * 0.8) * np.pi))
    v = np.exp(-w * tipis) * derau(4, bibit=bibit + 2) ** 0.8
    v2 = np.exp(-np.abs(np.sin((Y / K * 2 - X / K + m * 3.6) * np.pi)) * tipis * 1.7) * 0.5 * derau(5, bibit=bibit + 3)
    a = campur(dasar, np.array(dasar) * 0.90, derau(4, bibit=bibit + 4) * 0.9)
    a = campur(a, urat, np.clip((v + v2) * kuat, 0, 1))
    return a + (derau(128, oktaf=2, bibit=bibit + 5)[..., None] - 0.5) * 7


def kayu(c, bibit, papan=4, gelap=0.62):
    """Papan kayu: serat lurus halus, lingkar tahun yang samar dan memanjang, pori pendek, tiap papan berbeda nada."""
    a = np.zeros((K, K, 3))
    p = K // papan
    q_ = np.random.default_rng(bibit + 900)
    for i in range(papan):
        n = derau(2, 1, 3, bibit + i * 7)
        serat = derau(150, 2, 2, bibit + i * 7 + 1, 0.6) * 0.6 + derau(48, 1, 2, bibit + i * 7 + 2, 0.6) * 0.4
        pori = np.clip(derau(230, 14, 1, bibit + i * 7 + 3) - 0.78, 0, 1) * 4.0
        u = (X % p) / p - q_.uniform(0.2, 0.8) + (n - 0.5) * 0.5
        busur = 0.5 + 0.5 * np.sin((np.abs(u) * q_.uniform(9, 13) + (Y / K) ** 2 * q_.uniform(-1.4, 1.4) + n * 1.2) * np.pi * 2)
        t = np.clip(busur ** 2 * 0.16 + (serat - 0.5) * 0.75 + 0.22 + pori * 0.35, 0, 1)
        nada = 1 + q_.uniform(-0.13, 0.11)
        q = campur(np.array(c) * nada * [1.0, 1 + q_.uniform(-0.02, 0.02), 1 + q_.uniform(-0.05, 0.03)], np.array(c) * gelap, t)
        a[:, i * p:(i + 1) * p] = q[:, i * p:(i + 1) * p]
    d = np.minimum(X % p, p - X % p)
    return a * (1 - 0.55 * np.clip(1.6 - d / 1.4, 0, 1))[..., None]


def kain(c, pola=0, bibit=0):
    a = np.ones((K, K, 3)) * c
    b = (np.sin(X * np.pi / 2) * np.sin(Y * np.pi / 2)) if pola == 0 else np.sin((X + Y) * np.pi / 3)
    return a * (0.93 + 0.09 * b + 0.10 * (derau(8, bibit=bibit) - 0.5) + 0.10 * (R.random((K, K)) - 0.5))[..., None]


def karpet(c1, c2, bibit):
    n = derau(160, oktaf=2, bibit=bibit)
    g = derau(5, 30, 4, bibit + 1)
    a = campur(c1, c2, np.clip(g * 1.3 - 0.25, 0, 1)) * (0.74 + 0.5 * n)[..., None]
    a[:, K // 2:] = a[:, K // 2:] * 0.95
    a[K // 2:, :K // 2] = np.rot90(a[K // 2:, :K // 2]) * 0.97
    a[:K // 2, K // 2:] = np.rot90(a[:K // 2, K // 2:])
    return nat(a, 2, 1.2, 0.86)


def polos(c, kasar=3.0, bibit=0):
    return np.ones((K, K, 3)) * c + (derau(64, oktaf=3, bibit=bibit)[..., None] - 0.5) * kasar * 2 + (derau(3, bibit=bibit + 1)[..., None] - 0.5) * kasar * 1.5


def beton(bibit=70):
    n, m = derau(3, bibit=bibit), derau(90, oktaf=3, bibit=bibit + 1)
    a = campur((150, 148, 144), (118, 117, 115), n) + (m[..., None] - 0.5) * 22
    for q in range(8):
        y = q * 64
        a[y:y + 2] *= 0.80
        a[y:y + 64] *= 1 + 0.05 * np.sin(q * 2.3)
    for x in (128, 384):
        for y in (96, 352):
            d = np.hypot(X - x, Y - y)
            a = campur(a, (52, 52, 52), np.clip(8 - d, 0, 1))
    return a


def sikat(c, bibit):
    n = derau(2, 200, 2, bibit)
    return np.ones((K, K, 3)) * c * (0.88 + 0.22 * n + 0.05 * np.sin(X / K * 2 * np.pi))[..., None]


# ---------- layar ----------
def layar(no, latar=(14, 18, 26)):
    im = Image.new("RGB", (K, K), latar)
    return im, ImageDraw.Draw(im)


def jendela(g, x0, y0, x1, y1, judul, c=(38, 46, 62), isi=(22, 27, 38)):
    g.rectangle([x0, y0, x1, y1], fill=isi)
    g.rectangle([x0, y0, x1, y0 + 20], fill=c)
    f = ImageFont.truetype(HURUF[3], 13)
    g.text((x0 + 8, y0 + 2), judul, (214, 222, 234), font=f)
    for i, q in enumerate(((226, 96, 84), (232, 186, 74), (104, 190, 104))):
        g.ellipse([x1 - 50 + i * 15, y0 + 5, x1 - 41 + i * 15, y0 + 14], fill=q)


def kode():
    im, g = layar(0)
    jendela(g, 0, 0, 511, 511, "attitude_control.py  station guidance")
    f = ImageFont.truetype(HURUF[2], 14)
    baris = ["def hold_spin(ring, target):", "    rate = ring.sensor.read()", "    error = target - rate", "    if abs(error) < 1e-6:", "        return ring.idle()", "    torque = GAIN * error", "    ring.wheel.apply(torque)", "",
             "class Shade:", "    def __init__(self, axis):", "        self.axis = axis", "        self.angle = 0.0", "", "    def turn(self, hours):", "        self.angle = hours * 15.0", "        return self.angle % 360", ""]
    C = [(198, 120, 221), (97, 175, 239), (152, 195, 121), (209, 154, 102), (171, 178, 191)]
    for i in range(27):
        t = baris[i % len(baris)]
        g.text((10, 30 + i * 17.6), "%3d" % (i + 41), (82, 92, 112), font=f)
        x = 48
        for w in t.replace("    ", "  ¬ ").split(" "):
            if w == "¬" or w == "":
                x += 16
                continue
            g.text((x, 30 + i * 17.6), w, C[(len(w) * 3 + i) % 5], font=f)
            x += 8.6 * (len(w) + 1)
    return im


def dasbor():
    im, g = layar(1, (16, 20, 30))
    jendela(g, 0, 0, 511, 511, "Ring operations  live", (30, 40, 58), (16, 20, 30))
    for i in range(4):
        x = 12 + i * 124
        g.rounded_rectangle([x, 32, x + 114, 100], 6, fill=(28, 35, 50))
        tulis(g, x + 57, 74, ["98.2%", "1.00 g", "412 MW", "21.4 C"][i], 92, 22, [(110, 220, 170), (110, 190, 250), (250, 190, 90), (240, 130, 120)][i])
        tulis(g, x + 57, 46, ["UPTIME", "GRAVITY", "LOAD", "CABIN"][i], 64, 9, (140, 152, 172), 3)
    g.rounded_rectangle([12, 110, 330, 300], 6, fill=(28, 35, 50))
    for q, c in enumerate(((110, 190, 250), (250, 190, 90), (110, 220, 170))):
        h = derau(6, bibit=300 + q)[0, ::16]
        g.line([(24 + i * 9.4, 286 - v * 130 - q * 12) for i, v in enumerate(h)], fill=c, width=3)
    for i in range(5):
        g.line([(24, 130 + i * 38), (320, 130 + i * 38)], fill=(44, 52, 70))
    g.rounded_rectangle([340, 110, 500, 300], 6, fill=(28, 35, 50))
    g.pieslice([362, 136, 478, 252], -90, 130, fill=(110, 190, 250)), g.pieslice([362, 136, 478, 252], 130, 210, fill=(250, 190, 90)), g.pieslice([362, 136, 478, 252], 210, 270, fill=(110, 220, 170))
    g.ellipse([392, 166, 448, 222], fill=(28, 35, 50))
    g.rounded_rectangle([12, 310, 500, 500], 6, fill=(28, 35, 50))
    for i in range(30):
        h = 30 + 120 * R.random()
        g.rectangle([26 + i * 15.6, 490 - h, 36 + i * 15.6, 490], fill=(74, 132, 200) if i % 5 else (250, 190, 90))
    return im


def tabel():
    im, g = layar(2, (244, 246, 249))
    g.rectangle([0, 0, 511, 42], fill=(34, 110, 76))
    f, fb = ImageFont.truetype(HURUF[3], 13), ImageFont.truetype(HURUF[0], 13)
    g.text((12, 12), "Harvest ledger  Q3", (255, 255, 255), font=fb)
    for i in range(25):
        y = 46 + i * 18.6
        g.rectangle([0, y, 511, y + 18], fill=(255, 255, 255) if i % 2 else (236, 241, 246))
        for j in range(6):
            t = ["Sector", "Crop", "Tons", "Price", "Change", "Status"][j] if i == 0 else ["%s-%02d" % ("ABCD"[i % 4], i), ["Corn", "Wheat", "Soy", "Oats"][i % 4], "%d" % R.integers(80, 900), "%.2f" % (R.random() * 9), "%+.1f%%" % (R.random() * 8 - 4), ["Shipped", "Open", "Milled"][i % 3]][j]
            g.text((10 + j * 84, y + 1), t, (30, 36, 46) if i else (34, 110, 76), font=f if i else fb)
    for j in range(1, 6):
        g.line([(4 + j * 84, 46), (4 + j * 84, 511)], fill=(212, 218, 226))
    return im


def gambar_teknik(c=(120, 190, 240), latar=(18, 40, 66)):
    im, g = layar(3, latar)
    for i in range(0, 512, 32):
        g.line([(i, 0), (i, 511)], fill=tuple(int(v * 1.25) for v in latar)), g.line([(0, i), (511, i)], fill=tuple(int(v * 1.25) for v in latar))
    for r in (200, 184, 130, 60, 22):
        g.ellipse([256 - r, 240 - r, 256 + r, 240 + r], outline=c, width=2)
    for i in range(12):
        a = i * np.pi / 6
        g.line([(256 + 22 * np.cos(a), 240 + 22 * np.sin(a)), (256 + 200 * np.cos(a), 240 + 200 * np.sin(a))], fill=c, width=1)
    g.line([(30, 470), (482, 470)], fill=c, width=2)
    for x in (30, 256, 482):
        g.line([(x, 458), (x, 482)], fill=c, width=2)
    tulis(g, 256, 488, "SPOKE SECTION C  R 1000 m", 260, 14, c, 3)
    return im


def rapat_layar():
    im, g = layar(4, (28, 30, 36))
    for i in range(4):
        x, y = (i % 2) * 254 + 6, (i // 2) * 236 + 6
        l = [(92, 110, 128), (128, 108, 92), (90, 118, 98), (112, 96, 122)][i]
        g.rectangle([x, y, x + 246, y + 228], fill=l)
        g.rectangle([x + 150, y + 12, x + 234, y + 110], fill=tuple(int(v * 1.35) for v in l))
        k = [(196, 150, 122), (120, 82, 62), (226, 184, 152), (160, 112, 84)][i]
        g.ellipse([x + 48, y + 150, x + 198, y + 330], fill=[(44, 58, 88), (150, 60, 52), (228, 224, 214), (52, 88, 78)][i])
        g.rectangle([x, y + 229, x + 246, y + 236], fill=(28, 30, 36))
        g.rectangle([x + 110, y + 126, x + 136, y + 166], fill=tuple(int(v * 0.86) for v in k))
        g.ellipse([x + 88, y + 52, x + 158, y + 146], fill=k)
        g.pieslice([x + 82, y + 40, x + 164, y + 130], 180, 360, fill=[(40, 30, 26), (20, 18, 18), (150, 104, 56), (70, 48, 36)][i])
    im.paste((28, 30, 36), (0, 470, 512, 512))
    for i, c in enumerate(((226, 70, 60), (90, 96, 108), (90, 96, 108))):
        g.ellipse([212 + i * 34, 478, 236 + i * 34, 502], fill=c)
    return im


def peta_stasiun():
    im, g = layar(5, (12, 26, 34))
    for i in range(70):
        x, y = R.integers(0, 32) * 16, R.integers(3, 30) * 16
        w, h = R.integers(1, 5) * 16 - 4, R.integers(1, 4) * 16 - 4
        g.rectangle([x, y, x + w, y + h], fill=[(28, 74, 66), (40, 96, 70), (54, 70, 92), (30, 58, 84)][i % 4])
    g.line([(0, 250 + 30 * np.sin(0))] + [(x, 250 + 34 * np.sin(x / 50)) for x in range(0, 520, 8)], fill=(70, 150, 200), width=14)
    for i in range(9):
        x, y = R.integers(30, 480, 2)
        g.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(250, 190, 90)), g.ellipse([x - 14, y - 14, x + 14, y + 14], outline=(250, 190, 90), width=2)
    g.rectangle([0, 0, 511, 34], fill=(18, 44, 56))
    tulis(g, 120, 17, "STATION MAP  RING VIEW", 210, 15, (200, 236, 240), 0)
    return im


def holo(c=(70, 240, 250), c2=(255, 60, 170)):
    im, g = layar(6, (4, 8, 16))
    for i in range(0, 512, 8):
        g.line([(0, i), (511, i)], fill=(6, 14, 26))
    for r in range(40, 210, 22):
        g.arc([180 - r, 220 - r, 180 + r, 220 + r], int(R.integers(0, 360)), int(R.integers(360, 700)), fill=c if r % 44 else c2, width=3)
    for i in range(11):
        y = 40 + i * 30
        g.rectangle([404, y, 404 + int(R.integers(20, 96)), y + 12], fill=c if i % 3 else c2)
        g.text((404, y + 13), "%04X %02d" % (R.integers(0, 65535), i), (60, 130, 150), font=ImageFont.truetype(HURUF[2], 10))
    h = derau(7, bibit=400)[0, ::8]
    g.line([(8 + i * 7.8, 500 - v * 84) for i, v in enumerate(h)], fill=c2, width=3)
    tulis(g, 120, 24, "NET//TRACE 7", 190, 20, c, 2)
    return im.filter(ImageFilter.GaussianBlur(0.6))


def paparan():
    im, g = layar(7, (250, 250, 248))
    g.rectangle([0, 0, 511, 512], fill=(250, 250, 248)), g.rectangle([0, 0, 16, 511], fill=(222, 104, 52))
    tulis(g, 230, 60, "Feeding the next ring", 390, 34, (34, 40, 52), 0)
    for i in range(4):
        g.ellipse([46, 130 + i * 42, 58, 142 + i * 42], fill=(222, 104, 52))
        g.rectangle([72, 130 + i * 42, 72 + [170, 140, 190, 120][i], 141 + i * 42], fill=(120, 128, 142))
    for i in range(6):
        h = 40 + i * 34
        g.rectangle([300 + i * 32, 420 - h, 324 + i * 32, 420], fill=(74, 132, 200) if i < 5 else (222, 104, 52))
    g.line([(290, 422), (498, 422)], fill=(60, 66, 78), width=3)
    return im


# ---------- lukisan, papan ----------
def lukisan(i):
    im = Image.new("RGB", (K, K), [(232, 224, 208), (30, 44, 60), (222, 226, 222), (236, 214, 190)][i])
    g = ImageDraw.Draw(im, "RGBA")
    P = [[(190, 74, 48), (226, 160, 70), (52, 72, 92), (240, 214, 160)], [(232, 186, 92), (210, 90, 60), (110, 160, 180), (240, 232, 214)], [(60, 92, 84), (150, 170, 140), (214, 150, 110), (40, 48, 52)], [(150, 60, 60), (70, 70, 96), (230, 170, 100), (250, 240, 224)]][i]
    if i % 2 == 0:
        for q in range(16):
            x, y, w, h = R.integers(-60, 460), R.integers(-60, 460), R.integers(60, 280), R.integers(50, 260)
            g.rectangle([x, y, x + w, y + h], fill=P[q % 4] + (205,))
    else:
        for q in range(9):
            y = 120 + q * 44
            g.polygon([(0, 512)] + [(x, y + 40 * np.sin(x / 90 + q * 1.3) + 16 * np.sin(x / 31 + q)) for x in range(0, 520, 8)] + [(512, 512)], fill=tuple(int(v * (1 - q * 0.05)) for v in P[q % 3]) + (235,))
        g.ellipse([320, 50, 420, 150], fill=P[3] + (255,))
    a = np.asarray(im, float)
    a = a * (0.90 + 0.18 * derau(3, 120, 3, 500 + i))[..., None] + (derau(90, oktaf=3, bibit=510 + i)[..., None] - 0.5) * 20
    return a


def penunjuk():
    im = Image.new("RGB", (K, K), (30, 33, 38))
    g = ImageDraw.Draw(im)
    tulis(g, 256, 50, "DIRECTORY", 300, 40, (240, 236, 226), 0)
    g.line([(40, 92), (472, 92)], fill=(200, 160, 96), width=4)
    for i, (l, n) in enumerate((("L", "Lobby  Cafe"), ("2", "Ridgeway Seed Trust"), ("4", "Holloway Engineering"), ("6", "Ring Transit Office"), ("8", "Pryce and Dunn Law"), ("10", "Larkspur Studio"), ("12", "Meridian Research"), ("R", "Sky Terrace"))):
        y = 128 + i * 46
        g.text((48, y - 14), l, (200, 160, 96), font=ImageFont.truetype(HURUF[0], 28))
        g.text((120, y - 12), n, (236, 232, 222), font=ImageFont.truetype(HURUF[3], 24))
    return im


def papan_tulis():
    a = Image.fromarray(np.clip(polos((246, 247, 247), 2, 600), 0, 255).astype("uint8"))
    g = ImageDraw.Draw(a)
    f = ImageFont.truetype(HURUF[3], 24)
    for i, (x, y, t, c) in enumerate(((36, 30, "This week", (30, 60, 150)), (36, 72, "1. water loop", (40, 44, 52)), (36, 106, "2. shade timing", (40, 44, 52)), (36, 140, "3. seed trial B", (40, 44, 52)), (300, 330, "why not both?", (190, 40, 40)))):
        g.text((x, y), t, c, font=f)
    for q, c in ((((320, 60), (470, 180)), (30, 60, 150)), (((340, 210), (460, 290)), (30, 130, 80)), (((60, 230), (240, 320)), (190, 40, 40))):
        g.rounded_rectangle([q[0][0], q[0][1], q[1][0], q[1][1]], 10, outline=c, width=4)
    g.line([(395, 180), (398, 210)], fill=(40, 44, 52), width=4), g.line([(340, 250), (240, 276)], fill=(40, 44, 52), width=4)
    g.line([(40, 470)] + [(40 + i * 9, 470 - 90 * (1 - np.exp(-i / 9)) + 6 * np.sin(i)) for i in range(26)], fill=(30, 130, 80), width=4)
    g.line([(40, 360), (40, 474), (290, 474)], fill=(40, 44, 52), width=4)
    return a


def punggung():
    im = Image.new("RGB", (K, K), (24, 20, 18))
    g = ImageDraw.Draw(im)
    W = [(122, 34, 30), (30, 56, 92), (34, 74, 52), (196, 176, 138), (36, 34, 36), (150, 96, 44), (86, 48, 82), (212, 206, 194), (176, 82, 40), (60, 100, 112), (230, 226, 216)]
    for b in range(2):
        x = 0
        while x < 508:
            w = int(R.integers(13, 34))
            h = int(R.integers(188, 246))
            c = W[int(R.integers(len(W)))]
            y1 = 255 + b * 256
            g.rectangle([x, y1 - h, min(x + w - 2, 511), y1], fill=c)
            g.line([(x + 1, y1 - h), (x + 1, y1)], fill=tuple(min(255, int(v * 1.25)) for v in c), width=2)
            t = (222, 190, 110) if sum(c) < 380 else (60, 44, 34)
            g.rectangle([x + 3, y1 - h + 18, x + w - 5, y1 - h + 22], fill=t), g.rectangle([x + 3, y1 - 30, x + w - 5, y1 - 26], fill=t)
            if w > 20:
                g.rectangle([x + w // 2 - 3, y1 - h + 50, x + w // 2 + 2, y1 - 70], fill=t)
            x += w
    return im


def papan_ketik():
    im = Image.new("RGB", (K, K), (44, 46, 50))
    g = ImageDraw.Draw(im)
    for j in range(5):
        x = 10
        while x < 490:
            w = 30 if j < 4 else [44, 44, 190, 44, 44, 44][min(5, (x - 10) // 48 if x < 100 else 2 + (x > 300) + (x > 350) + (x > 400))]
            g.rounded_rectangle([x, 14 + j * 98, x + w, 14 + j * 98 + 86], 5, fill=(70, 73, 78))
            g.rounded_rectangle([x + 2, 14 + j * 98, x + w - 2, 14 + j * 98 + 72], 4, fill=(84, 87, 93))
            x += w + 6
    return im


def lumut():
    n, m = derau(18, bibit=620), derau(70, oktaf=3, bibit=630)
    a = campur((36, 70, 30), (118, 150, 62), np.clip(n * 0.7 + m * 0.5 - 0.15, 0, 1))
    return campur(a, (16, 30, 14), np.clip(0.34 - m, 0, 1) * 2.2)


def kisi():
    a = np.ones((K, K, 3)) * (92, 95, 99)
    d = (Y % 32) / 32
    return a * np.where(d < 0.55, 0.9 + 0.3 * d, 0.24)[..., None] * (0.9 + 0.1 * derau(3, bibit=640))[..., None]


def panel_cyber():
    n = derau(4, bibit=650)
    a = campur((44, 47, 54), (28, 30, 36), n)
    im = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    g = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in ((0, 0, 255, 190), (255, 0, 511, 300), (0, 190, 255, 511), (255, 300, 511, 511)):
        g.rectangle([x0 + 3, y0 + 3, x1 - 3, y1 - 3], outline=(66, 70, 80), width=3), g.rectangle([x0, y0, x1, y1], outline=(12, 13, 16), width=3)
        for x in (x0 + 14, x1 - 14):
            for y in (y0 + 14, y1 - 14):
                g.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(94, 98, 108))
    for i in range(7):
        g.rectangle([282, 40 + i * 20, 480, 48 + i * 20], fill=(16, 17, 20))
    g.rectangle([30, 230, 220, 246], fill=(250, 196, 40))
    for i in range(0, 190, 26):
        g.polygon([(30 + i, 246), (43 + i, 230), (56 + i, 230), (43 + i, 246)], fill=(20, 20, 20))
    tulis(g, 380, 420, "SEC 07", 150, 44, (196, 200, 210), 2)
    return im


def pipa():
    a = np.ones((K, K, 3)) * (26, 28, 34)
    for i, (x, r, c) in enumerate(((40, 26, (110, 74, 48)), (110, 34, (74, 80, 92)), (190, 18, (150, 54, 40)), (236, 18, (52, 92, 110)), (320, 46, (90, 94, 102)), (410, 24, (120, 96, 60)), (470, 30, (62, 66, 76)))):
        d = (X - x) / r
        m = np.abs(d) < 1
        q = np.sqrt(np.clip(1 - d * d, 0, 1))
        sambung = 1 - 0.35 * (np.abs((Y + i * 90) % 256 - 128) < 9)
        a = np.where(m[..., None], np.array(c) * (0.28 + 0.9 * np.clip(q * 0.7 - d * 0.4, 0, 1.2))[..., None] * sambung[..., None], a * (1 - 0.5 * np.clip(1.5 - np.abs(d), 0, 1) * ~m)[..., None])
    return a * (0.85 + 0.25 * derau(6, bibit=660))[..., None]


def poster_cyber():
    im = Image.new("RGB", (K, K), (10, 10, 20))
    g = ImageDraw.Draw(im)
    for i, (x, t, c, d) in enumerate(((0, "NOODLE RUN", (255, 70, 150), (30, 8, 40)), (256, "SLEEP LESS", (70, 230, 250), (6, 30, 46)))):
        g.rectangle([x, 0, x + 255, 511], fill=d)
        for q in range(7):
            g.polygon([(x + R.integers(0, 256), R.integers(90, 420)) for _ in range(3)], fill=tuple(int(v * R.uniform(0.15, 0.75)) for v in c))
        tulis(g, x + 128, 60, t, 220, 40, c, 0)
        tulis(g, x + 128, 466, ["open all cycles", "glow tonic"][i], 180, 22, (244, 244, 250), 3)
    return im


def permadani(i):
    c = [[(120, 48, 42), (206, 176, 132), (38, 52, 74)], [(92, 104, 112), (196, 198, 194), (222, 160, 84)]][i]
    a = np.ones((K, K, 3)) * c[0]
    if i == 0:
        d = np.minimum(np.minimum(X, K - 1 - X), np.minimum(Y, K - 1 - Y))
        a = np.where(((d > 26) & (d < 40) | (d > 78) & (d < 86))[..., None], c[1], a)
        a = np.where(((d >= 40) & (d <= 78) & ((X + Y) % 44 < 22))[..., None], c[2], a)
        w = (np.abs(((X - 256) % 96) - 48) + np.abs(((Y - 256) % 128) - 64) * 0.8)
        a = np.where(((d > 92) & (w < 30))[..., None], c[1], a)
        a = np.where(((d > 92) & (w < 18))[..., None], c[2], a)
    else:
        n = derau(3, bibit=670)
        a = np.where((n > 0.52)[..., None], c[1], a)
        a = np.where((np.abs(n - 0.52) < 0.03)[..., None], c[2], a)
    return a * (0.72 + 0.42 * derau(170, oktaf=2, bibit=672 + i))[..., None]


def tanda(t, c=(244, 242, 236), d=(34, 37, 42), k="", kecil=""):
    im = Image.new("RGB", (K, K), d)
    g = ImageDraw.Draw(im)
    tulis(g, 256, 230 if kecil else 256, t, 400, 150, c, 0)
    if kecil:
        tulis(g, 256, 380, kecil, 360, 40, c, 3)
    if k:
        tulis(g, 256, 110, k, 90, 90, c, 0)
    return im


def mesin_jual():
    im = Image.new("RGB", (K, K), (150, 30, 36))
    g = ImageDraw.Draw(im)
    g.rectangle([26, 60, 370, 440], fill=(236, 240, 244))
    W = [(216, 60, 48), (48, 120, 190), (240, 180, 50), (60, 150, 84), (230, 120, 50), (140, 80, 160)]
    for j in range(5):
        y = 70 + j * 74
        g.rectangle([26, y + 60, 370, y + 68], fill=(150, 154, 160))
        for i in range(8):
            c = W[(i * 2 + j * 3) % 6]
            g.rounded_rectangle([36 + i * 41, y, 66 + i * 41, y + 58], 6, fill=c), g.rectangle([36 + i * 41, y + 20, 66 + i * 41, y + 36], fill=(250, 250, 246))
    g.rectangle([392, 80, 488, 200], fill=(20, 24, 30)), tulis(g, 440, 110, "1.00", 76, 26, (110, 240, 170), 2)
    for i in range(12):
        g.rectangle([398 + i % 3 * 30, 220 + i // 3 * 30, 422 + i % 3 * 30, 244 + i // 3 * 30], fill=(210, 212, 216))
    g.rectangle([60, 456, 340, 500], fill=(30, 12, 14)), tulis(g, 198, 32, "COLD DRINKS", 300, 34, (255, 244, 230), 0)
    return im


def mesin_kopi():
    im = Image.fromarray(np.clip(sikat((176, 178, 182), 680), 0, 255).astype("uint8"))
    g = ImageDraw.Draw(im)
    g.rectangle([40, 40, 472, 170], fill=(24, 26, 30)), tulis(g, 170, 104, "93 C", 130, 40, (250, 190, 90), 2)
    for i in range(4):
        g.ellipse([290 + i * 44, 84, 322 + i * 44, 116], fill=(210, 214, 220) if i else (110, 220, 150))
    g.rectangle([80, 220, 432, 440], fill=(14, 15, 18))
    for x in (176, 336):
        g.rectangle([x - 30, 220, x + 30, 262], fill=(196, 200, 206)), g.rectangle([x - 8, 262, x + 8, 292], fill=(150, 154, 160))
    g.rectangle([60, 446, 452, 486], fill=(60, 62, 66))
    for i in range(20):
        g.line([(70 + i * 19, 450), (70 + i * 19, 482)], fill=(28, 30, 32), width=5)
    return im


def rak_server():
    im = Image.new("RGB", (K, K), (20, 22, 26))
    g = ImageDraw.Draw(im)
    for j in range(16):
        y = j * 32
        g.rectangle([14, y + 2, 498, y + 29], fill=(38, 41, 47)), g.line([(14, y + 2), (498, y + 2)], fill=(72, 76, 84), width=1)
        for i in range(14):
            g.rectangle([30 + i * 22, y + 8, 46 + i * 22, y + 23], fill=(22, 24, 28))
        for i in range(8):
            c = [(70, 230, 130), (70, 230, 130), (70, 180, 250), (250, 180, 60), (40, 50, 48)][int(R.integers(5))]
            g.ellipse([366 + i * 15, y + 12, 373 + i * 15, y + 19], fill=c)
    return im


def lambang(i):
    n, c, d = [("RIDGEWAY", (226, 178, 86), (34, 54, 44)), ("HOLLOWAY", (236, 240, 244), (26, 48, 84)), ("PRYCE & DUNN", (214, 190, 140), (44, 32, 30)), ("LARKSPUR", (250, 246, 240), (112, 72, 138)),
               ("MERIDIAN", (70, 214, 224), (16, 26, 38)), ("RING TRANSIT", (250, 250, 250), (196, 62, 40)), ("KITE & CO", (30, 34, 40), (238, 196, 72)), ("HALDEN", (240, 236, 228), (52, 58, 66))][i]
    im = Image.new("RGB", (K, K), d)
    g = ImageDraw.Draw(im)
    x, y = 256, 200
    if i == 0:
        for q in range(3):
            g.polygon([(x - 90 + q * 60, y + 60), (x - 60 + q * 60, y - 50 - q * 14), (x - 30 + q * 60, y + 60)], fill=c)
    elif i == 1:
        g.ellipse([x - 80, y - 80, x + 80, y + 80], outline=c, width=16), g.rectangle([x - 9, y - 80, x + 9, y + 80], fill=c), g.rectangle([x - 80, y - 9, x + 80, y + 9], fill=c)
    elif i == 2:
        g.polygon([(x - 90, y - 40), (x, y - 84), (x + 90, y - 40)], fill=c)
        for q in range(4):
            g.rectangle([x - 76 + q * 44, y - 30, x - 56 + q * 44, y + 50], fill=c)
        g.rectangle([x - 90, y + 56, x + 90, y + 72], fill=c)
    elif i == 3:
        for q in range(5):
            a = q * 2 * np.pi / 5 - np.pi / 2
            g.ellipse([x + 50 * np.cos(a) - 36, y + 50 * np.sin(a) - 36, x + 50 * np.cos(a) + 36, y + 50 * np.sin(a) + 36], fill=c)
        g.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(250, 200, 90))
    elif i == 4:
        g.ellipse([x - 84, y - 84, x + 84, y + 84], outline=c, width=10), g.ellipse([x - 34, y - 84, x + 34, y + 84], outline=c, width=8), g.line([(x - 84, y), (x + 84, y)], fill=c, width=8)
    elif i == 5:
        g.ellipse([x - 84, y - 84, x + 84, y + 84], outline=c, width=24), g.rectangle([x - 110, y - 16, x + 110, y + 16], fill=c)
    elif i == 6:
        g.polygon([(x, y - 90), (x + 64, y - 10), (x, y + 84), (x - 64, y - 10)], fill=c), g.line([(x, y - 90), (x, y + 84)], fill=d, width=6), g.line([(x - 64, y - 10), (x + 64, y - 10)], fill=d, width=6)
    else:
        for q in (-70, 30):
            g.rectangle([x + q, y - 80, x + q + 40, y + 80], fill=c)
        g.rectangle([x - 70, y - 18, x + 70, y + 18], fill=c)
    tulis(g, 256, 390, n, 420, 62, c, 1 if i in (2, 3) else 0)
    return im


def susun():
    taruh(0, nat(batu((226, 221, 212), (150, 140, 128), 10), 1, 1.6, 0.80))
    taruh(1, nat(batu((44, 46, 50), (190, 184, 170), 20, 3, 0.7, 34), 1, 1.6, 0.55))
    a = polos((214, 210, 202), 3, 30)
    for q in range(5200):
        x, y = R.integers(0, K, 2)
        r = R.uniform(1.0, 4.4)
        c = [(168, 160, 150), (196, 172, 144), (150, 154, 156), (236, 234, 228), (184, 150, 134)][int(R.integers(5))]
        x0, x1, y0, y1 = max(0, int(x - r - 1)), int(x + r + 2), max(0, int(y - r - 1)), int(y + r + 2)
        sd, dx, dy = R.uniform(0, 6.3), X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y
        d = np.max([(dx * np.cos(sd + j * 1.257) + dy * np.sin(sd + j * 1.257)) * R.uniform(1.0, 1.6) for j in range(5)], 0)
        a[y0:y1, x0:x1] = np.where((d < r)[..., None], c, a[y0:y1, x0:x1])
    taruh(2, nat(a, 1, 1.6, 0.8))
    taruh(3, kayu((112, 74, 48), 40)), taruh(4, kayu((196, 158, 112), 48, 4, 0.76))
    b = kayu((168, 118, 74), 56, 8, 0.7)
    d = (X % 64) / 64
    taruh(5, b * np.where(d < 0.66, 0.78 + 0.34 * np.sin(np.clip(d / 0.66, 0, 1) * np.pi), 0.10)[..., None])
    taruh(6, karpet((98, 102, 108), (70, 74, 80), 60)), taruh(7, karpet((58, 92, 100), (36, 58, 70), 64))
    taruh(8, polos((240, 238, 233), 2.2, 66)), taruh(9, beton()), taruh(10, sikat((190, 192, 196), 72)), taruh(11, nat(sikat((72, 75, 82), 74), 2, 2.2, 0.35))
    p = polos((238, 238, 236), 2, 76)
    q = np.hypot((X % 16) - 8, (Y % 16) - 8)
    taruh(12, nat(p * (1 - 0.28 * np.clip(3.4 - q, 0, 1))[..., None], 1, 5, 0.66))
    b = kayu((190, 146, 98), 80, 8, 0.74)
    taruh(13, b * np.where(((Y % 51.2) / 51.2 < 0.62), 1.0, 0.08)[..., None])
    taruh(14, kain((236, 234, 230), 0, 84))
    n = derau(40, bibit=86)
    taruh(15, np.ones((K, K, 3)) * (232, 228, 222) * (0.84 + 0.24 * n)[..., None])
    for i, f in enumerate((kode, dasbor, tabel, gambar_teknik, rapat_layar, peta_stasiun, holo, paparan)):
        taruh(16 + i, f())
    for i in range(4):
        taruh(24 + i, lukisan(i))
    taruh(28, penunjuk()), taruh(29, papan_tulis()), taruh(30, punggung())
    taruh(31, polos((244, 242, 236), 2, 88))
    taruh(32, papan_ketik())
    taruh(33, polos((96, 128, 62), 14, 90))
    br = np.ones((K, K, 3)) * (150, 84, 62)
    by = (Y // 32).astype(int)
    bx = (X + (by % 2) * 32)
    br = br * (0.78 + 0.4 * np.random.default_rng(7).random((16, 9))[by, (bx // 64).astype(int) % 8])[..., None]
    m = np.minimum(np.minimum(Y % 32, 32 - Y % 32), np.minimum(bx % 64, 64 - bx % 64))
    br = campur(br, (176, 168, 156), np.clip(3.2 - m, 0, 1)) + (derau(100, oktaf=3, bibit=92)[..., None] - 0.5) * 34
    taruh(34, br)
    taruh(35, lumut()), taruh(36, kisi()), taruh(37, panel_cyber()), taruh(38, pipa()), taruh(39, poster_cyber())
    taruh(40, permadani(0)), taruh(41, permadani(1))
    taruh(42, tanda("LIFTS", kecil="Lobby  Offices  Terrace")), taruh(43, tanda("EXIT", (240, 255, 244), (20, 130, 70)))
    taruh(44, mesin_jual()), taruh(45, mesin_kopi()), taruh(46, rak_server()), taruh(47, tanda("OPEN LATE", (255, 90, 170), (12, 10, 20)))
    for i in range(8):
        taruh(48 + i, lambang(i))
    taruh(56, gambar_teknik((60, 70, 84), (240, 240, 236)))
    taruh(57, tanda("QUIET ZONE", (60, 66, 76), (226, 230, 226))), taruh(58, sikat((214, 190, 140), 94)), taruh(59, nat(beton(96) * 0.52, 1, 2.0, 0.6))
    taruh(60, nat(polos((232, 234, 236), 1.5, 98), 2, 1.6, 0.86)), taruh(61, kain((236, 234, 230), 1, 99)), taruh(62, polos((60, 62, 66), 4, 101)), taruh(63, np.ones((K, K, 3)) * 255)


susun()
A.save(sys.argv[1], quality=92, method=6)
A.resize((1600, 1600), Image.LANCZOS).save("/tmp/gd/lembar.png")
