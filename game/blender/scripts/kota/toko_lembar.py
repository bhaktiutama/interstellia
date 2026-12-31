"""Lembar gambar isi toko (T_Toko.webp, 2048): muka dus, kaleng, botol, punggung dan sampul buku, kain, papan menu, poster, kayu, ubin, plester, plafon.
Semua kemasan karangan sendiri dengan kata umum, tanpa merek. python toko_lembar.py berkas.webp"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

S, K = 2048, 128
R = np.random.default_rng(5)
HURUF = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"]
KATA = "RICE SUGAR SALT TEA COFFEE MILK HONEY BREAD PASTA SAUCE SOY SOUP OATS COCOA SOAP SHAMPOO TISSUE CHEESE CORN PEANUT TOMATO FISH VEGGIE BISCUIT WAFER POWDER OIL VINEGAR PEPPER CURRY NOODLE GRANOLA".split()
PASANGAN = [((196, 44, 38), (250, 236, 206)), ((28, 74, 128), (244, 240, 228)), ((238, 178, 44), (92, 38, 22)), ((34, 104, 66), (246, 238, 208)), ((244, 238, 224), (176, 40, 44)), ((92, 48, 30), (240, 206, 140)), ((222, 104, 40), (255, 246, 226)),
            ((112, 60, 122), (246, 230, 236)), ((66, 150, 170), (250, 250, 244)), ((250, 246, 238), (32, 80, 140)), ((24, 26, 32), (222, 184, 96)), ((206, 214, 120), (44, 78, 40)), ((236, 150, 160), (110, 26, 48)), ((250, 250, 250), (42, 130, 90))]
A = Image.new("RGB", (S, S), (255, 255, 255))
D = ImageDraw.Draw(A)


def huruf(t, w, h, jenis=0):
    f = ImageFont.truetype(HURUF[jenis], 60)
    b = f.getbbox(t)
    return ImageFont.truetype(HURUF[jenis], max(6, int(60 * min(w / (b[2] - b[0]), h / (b[3] - b[1])))))


def tulis(g, x, y, t, w, h, c, jenis=0):
    f = huruf(t, w, h, jenis)
    b = f.getbbox(t)
    g.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), t, c, font=f)


def tempel(im, cx, cy):
    A.paste(im, (int(cx * K), int(cy * K)))


def usang(im, k=5):
    a = np.asarray(im, float)
    return Image.fromarray(np.clip(a + R.normal(0, k, a.shape[:2])[..., None], 0, 255).astype("uint8"))


def dus(i):
    c, t = PASANGAN[i % len(PASANGAN)]
    im = Image.new("RGB", (K, K), c)
    g = ImageDraw.Draw(im)
    m = i % 5
    g.rectangle([0, 0, K, 5], fill=tuple(int(x * 0.75) for x in c))
    if m == 0:
        g.ellipse([22, 48, 106, 118], fill=t)
        g.ellipse([36, 60, 92, 108], fill=tuple(R.integers(90, 235, 3)))
    elif m == 1:
        g.rectangle([0, 58, K, 128], fill=t)
        for q in range(9):
            x, y = R.integers(6, 104), R.integers(66, 108)
            g.ellipse([x, y, x + 18, y + 14], fill=tuple(int(v) for v in np.array([198, 140, 70]) + R.integers(-40, 40, 3)))
    elif m == 2:
        g.polygon([(0, 128), (128, 52), (128, 128)], fill=t)
        g.ellipse([66, 74, 116, 118], fill=c)
    elif m == 3:
        for q in range(0, 128, 16):
            g.rectangle([q, 60, q + 8, 128], fill=t)
        g.rectangle([24, 72, 104, 112], fill=c)
    else:
        g.rectangle([12, 54, 116, 120], fill=t)
        g.pieslice([30, 62, 98, 130], 180, 360, fill=tuple(R.integers(70, 220, 3)))
    tulis(g, 64, 30, KATA[i % len(KATA)], 104, 26, t, i % 2)
    g.rectangle([90, 112, 122, 124], fill=(250, 250, 250))
    for x in range(92, 121, 3):
        g.line([x, 113, x, 122], fill=(20, 20, 20))
    return usang(im)


def kaleng(i):
    c, t = PASANGAN[(i * 5 + 2) % len(PASANGAN)]
    im = Image.new("RGB", (K, K), c)
    g = ImageDraw.Draw(im)
    g.rectangle([0, 0, K, 9], fill=(196, 198, 200)), g.rectangle([0, 119, K, 128], fill=(186, 188, 190))
    g.rectangle([0, 66 if i % 2 else 14, K, 104 if i % 2 else 46], fill=t)
    g.ellipse([42, 60, 86, 104], fill=tuple(R.integers(120, 230, 3)))
    tulis(g, 64, 32, KATA[(i * 7 + 3) % len(KATA)], 74, 20, c if not i % 2 else t)
    return usang(im)


def botol(i):
    c = [(70, 34, 16), (24, 66, 40), (214, 220, 218), (176, 206, 214), (120, 24, 20), (226, 190, 90), (236, 236, 230), (60, 90, 140)][i % 8]
    t = PASANGAN[(i * 3 + 1) % len(PASANGAN)]
    im = Image.new("RGB", (K, K), c)
    g = ImageDraw.Draw(im)
    g.rectangle([0, 0, K, 14], fill=[(30, 30, 32), (190, 160, 80), (200, 40, 36), (240, 240, 240)][i % 4])
    g.rectangle([0, 62, K, 112], fill=t[1])
    g.rectangle([0, 66, K, 72], fill=t[0])
    tulis(g, 64, 90, KATA[(i * 11 + 5) % len(KATA)], 70, 18, t[0], 1)
    return usang(im)


def punggung(i):
    im = Image.new("RGB", (K, K))
    g = ImageDraw.Draw(im)
    for j in range(4):
        c = np.array([(122, 34, 30), (30, 56, 92), (34, 74, 52), (196, 176, 138), (36, 34, 36), (150, 96, 44), (86, 48, 82), (212, 206, 194), (176, 82, 40), (60, 100, 112)][int(R.integers(10))]) * R.uniform(0.8, 1.15)
        x = j * 32
        g.rectangle([x, 0, x + 31, 127], fill=tuple(int(min(v, 255)) for v in c))
        t = (222, 190, 110) if c.mean() < 130 else (50, 34, 28)
        for y in ((8, 11), (20, 21), (104, 105), (116, 119)) if R.random() < 0.6 else ((14, 30),):
            g.rectangle([x + 3, y[0], x + 28, y[1]], fill=t)
        s = Image.new("L", (72, 16), 0)
        tulis(ImageDraw.Draw(s), 36, 8, " ".join(R.choice(["Garden", "Sea", "Map", "Star", "Rain", "City", "Night", "Wind", "Wheel", "Letter"], 2)), 68, 12, 255, 1)
        im.paste(t, (x + 8, 28), s.rotate(-90, expand=True))
    return usang(im, 6)


def sampul(i):
    c, t = PASANGAN[(i * 3) % len(PASANGAN)]
    im = Image.new("RGB", (K, K), c)
    g = ImageDraw.Draw(im)
    if i % 3 == 0:
        g.ellipse([30, 50, 98, 118], fill=t)
        g.ellipse([46, 44, 112, 110], fill=c)
    elif i % 3 == 1:
        for q in range(5):
            g.polygon([(q * 30 - 10, 128), (q * 30 + 14, 60 + int(R.integers(0, 30))), (q * 30 + 40, 128)], fill=tuple(int(v * R.uniform(0.5, 1)) for v in t))
    else:
        g.rectangle([18, 60, 110, 110], outline=t, width=4)
    tulis(g, 64, 24, ["SEA", "STARS", "GARDEN", "TRACES", "HOME", "WIND", "ATLAS", "SEASONS"][i % 8], 104, 24, t, 1)
    return usang(im, 4)


def kain(i):
    c = np.array([(62, 82, 112), (214, 206, 190), (150, 50, 46), (72, 90, 66), (38, 38, 42), (196, 150, 96), (168, 178, 190), (120, 84, 100), (232, 228, 220), (92, 104, 116), (176, 98, 60), (52, 60, 90), (206, 176, 170), (110, 118, 88), (84, 62, 50), (226, 196, 120)][i], float)
    y, x = np.mgrid[0:K, 0:K]
    a = np.ones((K, K, 3)) * c
    if i % 4 == 1:
        a *= np.where((y // 10) % 2, 1.0, 0.62)[..., None]
    elif i % 4 == 2:
        a *= (1 - 0.28 * ((x // 12) % 2) - 0.28 * ((y // 12) % 2))[..., None]
    a *= (0.93 + 0.07 * np.sin(x * 1.6) * np.sin(y * 1.6))[..., None]
    a *= (0.88 + 0.16 * np.sin(y / K * 9 + 2 * np.sin(x / K * 5)))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def poster(i):
    im = Image.new("RGB", (256, 256), [(236, 226, 204), (32, 52, 72), (226, 232, 230), (150, 42, 36)][i])
    g = ImageDraw.Draw(im)
    for q in range(6):
        c = tuple(int(v) for v in np.array([(214, 140, 60), (90, 130, 110), (190, 70, 50), (240, 220, 170)][(q + i) % 4]) * R.uniform(0.6, 1.0))
        y = 90 + q * 26
        g.polygon([(0, 256), (0, y + R.integers(-20, 20)), (80, y - R.integers(0, 36)), (170, y + R.integers(-10, 30)), (256, y - R.integers(0, 24)), (256, 256)], fill=c)
    g.ellipse([150, 30, 210, 90], fill=(246, 230, 180))
    tulis(g, 128, 232, ["HARVEST FAIR", "STAR CROSSING", "MORNING MARKET", "SPRINGTIME"][i], 210, 24, (250, 244, 230), 0)
    return usang(im, 4)


def menu():
    im = Image.new("RGB", (256, 256), (30, 36, 34))
    g = ImageDraw.Draw(im)
    tulis(g, 128, 24, "TODAY'S MENU", 200, 22, (240, 234, 214), 1)
    g.line([20, 44, 236, 44], fill=(200, 170, 90), width=2)
    for i, t in enumerate(["Black coffee", "Flat white", "Hot tea", "Cocoa", "Toast", "Corn soup", "Apple pie", "Honey cake"]):
        f = ImageFont.truetype(HURUF[1], 15)
        g.text((22, 54 + i * 24), t, (226, 222, 206), font=f)
        g.text((204, 54 + i * 24), str(3 + i * 2 % 7), (230, 196, 110), font=f)
    a = np.asarray(im.filter(ImageFilter.GaussianBlur(0.4)), float) + R.normal(0, 4, (256, 256, 1)) + 10 * np.sin(np.mgrid[0:256, 0:256][1] / 40)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype("uint8"))


def bidang(j):
    y, x = np.mgrid[0:512, 0:512]
    if j == "kayu":                                            # 1 m x 1 m: delapan bilah
        a = np.zeros((512, 512, 3))
        for b in range(8):
            c = np.array([176, 126, 82]) * R.uniform(0.80, 1.10)
            s = np.cumsum(R.normal(0, 1, 512))
            s = (s - s.mean()) / (np.ptp(s) + 1)
            u = y[:, :64]
            v = x[:, :64] + 7 * s[:, None]
            q = 0.88 + 0.10 * np.sin(v * 0.55 + 3 * np.sin(u * 0.013 + b)) + 0.05 * np.sin(v * 1.9 + b)
            p = c * q[..., None]
            p[:, :2] *= 0.45
            e = int(R.integers(80, 430))
            p[e:e + 2] *= 0.45
            a[:, b * 64:(b + 1) * 64] = p
    elif j == "ubin":                                          # 0,84 m: dua kali dua ubin catur
        k = ((x // 256) + (y // 256)) % 2
        a = np.where(k[..., None], np.array([216, 210, 196]), np.array([148, 144, 136])) * (1 + 0.05 * np.sin(x / 23.0 + 2 * np.sin(y / 31.0)))[..., None]
        a = np.where(((x % 256 < 3) | (y % 256 < 3))[..., None], 92.0, a)
    elif j == "plester":
        n = sum(np.asarray(Image.fromarray((R.random((2 ** o + 1, 2 ** o + 1)) * 255).astype("uint8")).resize((512, 512), Image.BICUBIC), float) / 255 * 0.5 ** (o - 2) for o in range(2, 7))
        a = np.ones((512, 512, 3)) * 246 * (0.955 + 0.045 * (n - n.min()) / np.ptp(n))[..., None]
    else:                                                      # plafon panel 0,6 m
        a = np.ones((512, 512, 3)) * 238 * (1 - 0.10 * (R.random((512, 512)) < 0.05))[..., None]
        a = np.where((np.minimum(x, 511 - x) < 6)[..., None] | (np.minimum(y, 511 - y) < 6)[..., None], 204.0, a)
    return Image.fromarray(np.clip(a + R.normal(0, 3, (512, 512, 1)), 0, 255).astype("uint8"))


for i in range(64):
    tempel(dus(i), i % 16, i // 16)
for i in range(16):
    tempel(kaleng(i), i, 4), tempel(botol(i), i, 5), tempel(sampul(i), i, 8), tempel(kain(i), i, 9)
for i in range(32):
    tempel(punggung(i), i % 16, 6 + i // 16)
for i in range(4):
    tempel(poster(i), i * 2, 10)
tempel(menu(), 8, 10)
lay = Image.new("RGB", (128, 128), (22, 34, 48))
g = ImageDraw.Draw(lay)
for y in range(12, 110, 14):
    g.rectangle([10, y, 10 + int(R.integers(30, 70)), y + 6], fill=(120, 190, 220))
    g.rectangle([92, y, 116, y + 6], fill=(230, 200, 110))
tempel(lay, 10, 10)
hrg = Image.new("RGB", (128, 128), (232, 230, 222))
g = ImageDraw.Draw(hrg)
for i in range(4):
    g.rectangle([4 + i * 32, 20, 28 + i * 32, 108], fill=(250, 250, 246) if i % 2 else (246, 214, 70))
    tulis(g, 16 + i * 32, 50, str(2 + i * 3), 14, 34, (180, 30, 28))
    g.rectangle([8 + i * 32, 80, 24 + i * 32, 84], fill=(60, 60, 60))
tempel(hrg, 11, 11)
for i, c in enumerate([(206, 138, 70), (168, 98, 48)]):        # kulit roti
    y, x = np.mgrid[0:K, 0:K]
    a = np.array(c) * (0.80 + 0.32 * np.exp(-((y - 50) / 34.0) ** 2) + 0.06 * np.sin(x / 5.0) * np.sin(y / 7.0))[..., None] + R.normal(0, 7, (K, K, 1))
    tempel(Image.fromarray(np.clip(a, 0, 255).astype("uint8")), 12 + i, 10)
for i in range(4):
    for j, b in enumerate(["kayu", "ubin", "plester", "plafon"]):
        if i == 0:
            tempel(bidang(b), j * 4, 12)
if __name__ == "__main__":
    A.save(sys.argv[1], quality=92)
