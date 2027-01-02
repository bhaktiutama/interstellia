"""Lembar gambar dek bawah Skyway: bahan yang sama dengan gedung (kota/gedung_lembar.py), lukisan dan lambangnya diganti papan nama, papan keberangkatan, dan layar dek.

python -E dek_lembar.py <T_Dek.webp>
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kota"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import gedung_lembar as L

K = L.K
GELAP, PUTIH, HANGAT, HIJAU, BIRU = (16, 20, 27), (238, 240, 240), (255, 196, 110), (96, 220, 170), (110, 190, 255)


def kosong(c=GELAP):
    g = Image.new("RGB", (K, K), c)
    return g, ImageDraw.Draw(g)


def pita(baris):
    """Empat papan nama 4 : 1 dalam satu sel: (tulisan, warna, latar, tulisan kecil)."""
    g, d = kosong()
    for i, (t, c, l, k) in enumerate(baris):
        y = i * K // 4
        d.rectangle([0, y, K, y + K // 4], fill=l)
        d.rectangle([0, y, 7, y + K // 4], fill=c)
        L.tulis(d, K // 2, y + (48 if k else 62), t, K - 46, 62, c)
        if k:
            L.tulis(d, K // 2, y + 98, k, K - 60, 24, tuple(int(a * 0.72 + b * 0.28) for a, b in zip(c, l)))
    return np.array(g)


def berangkat():
    """Papan keberangkatan kapal."""
    g, d = kosong((9, 13, 19))
    d.rectangle([0, 0, K, 62], fill=(20, 52, 84))
    L.tulis(d, 130, 31, "DEPARTURES", 220, 40, PUTIH), L.tulis(d, 424, 31, "RING PORT", 140, 28, HANGAT)
    for i, (a, b, c, e, w) in enumerate((("06:40", "Titan Relay", "1", "BOARDING", HIJAU), ("07:15", "Ring Survey", "2", "ON TIME", PUTIH), ("08:05", "Enceladus Ice", "3", "ON TIME", PUTIH), ("09:30", "Hub Transfer", "1", "DELAYED", HANGAT), ("11:00", "Mimas Loop", "2", "ON TIME", PUTIH),
                                      ("12:20", "Lagoon Shuttle", "3", "ON TIME", PUTIH), ("14:45", "Cargo 88", "C", "LOADING", BIRU), ("16:10", "Titan Relay", "1", "ON TIME", PUTIH), ("18:00", "Night Ring Tour", "2", "FEW SEATS", HANGAT))):
        y = 92 + i * 47
        if i % 2:
            d.rectangle([0, y - 23, K, y + 23], fill=(15, 21, 30))
        for x, t, lb, ww in ((48, a, 70, HANGAT), (200, b, 190, PUTIH), (336, c, 30, BIRU), (432, e, 128, w)):
            L.tulis(d, x, y, t, lb, 26, ww)
    return np.array(g)


def petunjuk():
    g, d = kosong((24, 30, 38))
    d.rectangle([0, 0, K, 78], fill=(214, 120, 62))
    L.tulis(d, K // 2, 40, "SKYWAY LOWER DECKS", 440, 50, PUTIH)
    for i, (a, b, c) in enumerate((("S", "Skyway", "1 g, gardens above"), ("1", "Drift Deck", "pool, climbing wall, cafe"), ("2", "Hull Row", "homes and shared kitchen"), ("3", "Deep Window Labs", "greens, ice cores, telescope"), ("3", "Ring Port", "across the Star Bridge"))):
        y = 128 + i * 78
        d.rounded_rectangle([24, y - 28, 80, y + 28], 10, fill=(214, 120, 62) if i else (60, 72, 88))
        L.tulis(d, 52, y, a, 40, 42, PUTIH)
        L.tulis(d, 270, y - 13, b, 340, 34, PUTIH), L.tulis(d, 270, y + 19, c, 340, 21, (160, 174, 190))
    return np.array(g)


def air():
    """Air kolam di atas ubin biru: jala cahaya."""
    Y, X = np.mgrid[0:K, 0:K] / K
    a = np.zeros((K, K))
    for i, (fx, fy, p) in enumerate(((3, 2, 0.0), (-2, 4, 1.3), (4, -3, 2.1), (1, 5, 0.7), (-5, 1, 2.9))):
        a += np.sin(2 * np.pi * (fx * X + fy * Y) + p + 1.6 * np.sin(2 * np.pi * ((i + 1) * Y - X * (i % 2 + 1)) + i))
    k = np.exp(-np.abs(a) * 1.9)
    c = np.array([30, 132, 158.0]) + (L.derau(6, bibit=300)[..., None] - 0.5) * 20 + k[..., None] * np.array([120, 110, 88.0])
    u = np.minimum(X * 16 % 1, Y * 16 % 1)
    return c * np.where(u < 0.05, 0.86, 1.0)[..., None]


def selada():
    """Hamparan selada dan herba dilihat dari atas."""
    q = np.random.default_rng(11)
    g, d = kosong((26, 40, 20))
    for n in range(150):
        x, y, r = q.uniform(0, K), q.uniform(0, K), q.uniform(24, 46)
        c = [(96, 156, 60), (128, 184, 74), (70, 126, 52), (150, 96, 92), (110, 168, 70)][int(q.integers(5))]
        for k in range(3):
            for i in range(11):
                a = i * 0.571 + k * 0.3 + q.uniform(-0.1, 0.1)
                R = r * (1 - k * 0.3)
                px, py = x + math.cos(a) * R * 0.6, y + math.sin(a) * R * 0.6
                w = q.uniform(0.75, 1.05) * (0.72 + k * 0.2)
                d.ellipse([px - R * 0.36, py - R * 0.36, px + R * 0.36, py + R * 0.36], fill=tuple(int(min(255, v * w)) for v in c), outline=tuple(int(v * w * 0.7) for v in c))
    return np.array(g.filter(ImageFilter.GaussianBlur(0.8)))


def dinding_panjat():
    """Panel kayu lapis dengan lubang baut; pegangannya benda sungguhan."""
    a = L.kayu((206, 180, 140), 320, 2, 0.9).astype(float)
    Y, X = np.mgrid[0:K, 0:K]
    r = np.hypot(X % 64 - 32, Y % 64 - 32)
    return a * np.where(r < 3.2, 0.25, 1.0)[..., None] * np.where((X % 256 < 2) | (Y % 256 < 2), 0.5, 1.0)[..., None]


def saturnus():
    """Layar teleskop: Saturnus bercincin dengan data di tepinya."""
    Y, X = np.mgrid[0:K, 0:K].astype(float)
    a = np.zeros((K, K, 3)) + (6, 9, 16)
    cx, cy, R = 256, 268, 92
    dx, dy = X - cx, Y - cy
    t = 0.38
    u, v = dx * math.cos(t) + dy * math.sin(t), -dx * math.sin(t) + dy * math.cos(t)
    bola = u * u + (v * 1.08) ** 2 < R * R
    w = 0.5 + 0.5 * np.sin(v * 0.24) * 0.3 + 0.1 * np.sin(v * 0.9)
    sh = np.clip(0.25 + 0.95 * np.clip((-dx * 0.7 - dy * 0.35) / R * 0.6 + 0.62, 0, 1), 0, 1)
    planet = np.stack([226 * w + 60, 190 * w + 56, 130 * w + 48], -1) * sh[..., None]
    r = np.hypot(u, v * 3.1)
    cin = np.clip((r - 112) / 4, 0, 1) * np.clip((214 - r) / 4, 0, 1) * np.where((r > 172) & (r < 180), 0.12, 1) * (0.62 + 0.25 * np.sin(r * 0.55) + 0.12 * np.sin(r * 1.7))
    a = np.where(bola[..., None], planet, a)
    depan = ~bola | (v > 0)
    a = a * (1 - (cin * depan)[..., None] * 0.85) + (cin * depan)[..., None] * np.array([214, 192, 156.0]) * 0.95
    g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(g)
    q = np.random.default_rng(5)
    for i in range(140):
        x, y = q.integers(0, K, 2)
        if np.hypot(x - cx, y - cy) > 200:
            d.point((int(x), int(y)), fill=(int(q.integers(120, 255)),) * 3)
    for p in ([20, 20, 60, 20, 20, 20, 20, 60], [492, 20, 452, 20, 492, 20, 492, 60], [20, 492, 60, 492, 20, 492, 20, 452], [492, 492, 452, 492, 492, 492, 492, 452]):
        d.line(p[:4], fill=BIRU, width=3), d.line(p[4:], fill=BIRU, width=3)
    L.tulis(d, 130, 44, "SATURN LIVE", 180, 28, BIRU), L.tulis(d, 400, 470, "roll 63.4 s", 160, 24, (150, 170, 190))
    return np.array(g)


def kaki_loket():
    g, d = kosong((18, 30, 44))
    d.rectangle([0, 0, K, 110], fill=(214, 120, 62))
    L.tulis(d, K // 2, 56, "CHECK IN", 380, 74, PUTIH)
    L.tulis(d, K // 2, 200, "Titan Relay", 420, 70, PUTIH), L.tulis(d, K // 2, 280, "gate 1, 06:40", 380, 48, HANGAT)
    for i in range(3):
        d.rounded_rectangle([60 + i * 140, 360, 170 + i * 140, 450], 14, outline=BIRU, width=4)
    L.tulis(d, 115, 405, "bags", 80, 30, BIRU), L.tulis(d, 255, 405, "seat", 80, 30, BIRU), L.tulis(d, 395, 405, "suit", 80, 30, BIRU)
    return np.array(g)


def poster(no):
    g, d = kosong([(232, 220, 196), (30, 46, 70), (206, 92, 54), (40, 74, 66)][no])
    if no == 0:
        for i in range(9):
            d.ellipse([256 - 210 + i * 12, 200 - 70 + i * 4, 256 + 210 - i * 12, 200 + 70 - i * 4], outline=(206 - i * 9, 120, 70), width=5)
        d.ellipse([176, 120, 336, 280], fill=(214, 150, 84))
        L.tulis(d, 256, 380, "RIDE THE RINGS", 430, 70, (60, 44, 40)), L.tulis(d, 256, 446, "night tour, gate 2", 360, 36, (120, 84, 64))
    elif no == 1:
        for i in range(70):
            q = np.random.default_rng(i)
            x, y = q.integers(0, K), q.integers(0, 330)
            d.ellipse([x, y, x + 3, y + 3], fill=(230, 236, 250))
        d.polygon([(40, 340), (190, 150), (256, 240), (330, 120), (480, 340)], fill=(90, 120, 150))
        L.tulis(d, 256, 400, "CLIMB TOWARD THE STARS", 450, 46, PUTIH), L.tulis(d, 256, 455, "Drift Deck, daily", 340, 34, (160, 190, 220))
    elif no == 2:
        for i in range(6):
            d.pieslice([40 + i * 20, 60 + i * 20, 472 - i * 20, 492 - i * 20], 180, 360, fill=(206 + i * 8, 92 + i * 26, 54 + i * 20))
        L.tulis(d, 256, 360, "SHARED SUPPER", 420, 68, PUTIH), L.tulis(d, 256, 430, "Hull Row, every Sunday", 390, 36, (255, 226, 190))
    else:
        for i in range(7):
            x = 70 + i * 62
            d.line([(x, 320), (x, 150 + (i % 3) * 30)], fill=(150, 190, 120), width=8)
            for k in range(4):
                y = 300 - k * 34
                d.ellipse([x - 34, y - 12, x, y + 8], fill=(120, 176, 96)), d.ellipse([x, y - 22, x + 34, y - 2], fill=(150, 200, 110))
        L.tulis(d, 256, 400, "EAT WHAT WE GROW", 430, 56, PUTIH), L.tulis(d, 256, 456, "labs open to all", 320, 34, (190, 220, 190))
    return np.array(g)


def tangan(g, x, y, t, u, c=(40, 44, 70), miring=0.0, bibit=1):
    """Tulisan tangan: huruf miring yang goyang satu per satu."""
    q = np.random.default_rng(bibit + len(t))
    f = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", u * 2)
    for h in t:
        b = f.getbbox(h)
        w = int(f.getlength(h)) + 1
        m = Image.new("L", (w + 24, u * 3), 0)
        ImageDraw.Draw(m).text((12, u * 0.3), h, 255, font=f)
        m = m.rotate(miring + q.uniform(-5, 5), Image.BICUBIC).resize(((w + 24) // 2, u * 3 // 2), Image.LANCZOS)
        g.paste(c, (int(x) - 6, int(y + q.uniform(-1.2, 1.2))), m)
        x += w / 2 * q.uniform(0.92, 1.02)
    return x


def tiang_tinggi():
    """Kiri: papan tanda tinggi badan (selebar seperempat sel). Kanan: enam catatan berpin."""
    a = L.kayu((214, 196, 164), 410, 4, 0.8)
    g = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(g)
    B = (52, 60, 96)
    d.line([(8, 470), (76, 470)], fill=B, width=5), tangan(g, 78, 452, "S, 2", 26, B, bibit=2)
    for i in range(3, 10):                                       # tahun yang belum terjadi, hanya ditebak
        y = 470 - (i - 2) * 58 - i
        for x in range(8, 70, 12):
            d.line([(x, y), (x + 6, y)], fill=(150, 90, 70), width=3)
        tangan(g, 78, y - 18, "%d ?" % i, 24, (150, 90, 70), bibit=i)
    d.rectangle([128, 0, K, K], fill=(150, 116, 78))
    for i, (w, r) in enumerate((((250, 244, 220), ["ring them", "all at once", "so one is", "always near"]), ((226, 238, 244), ["eleven tries", "for rain.", "still too", "sweet"]), ((250, 232, 200), ["fold, throw,", "it turns left.", "aim right"]),
                                ((244, 226, 226), ["hearts first,", "then stars,", "then the", "arrow"]), ((232, 244, 222), ["sweep slowly.", "walk beside,", "never ahead"]), ((250, 244, 220), ["an hour there", "is seven", "years here"]))):
        x, y = 140 + i % 2 * 186, 10 + i // 2 * 168
        d.rectangle([x + 4, y + 5, x + 178, y + 158], fill=(112, 84, 56)), d.rectangle([x, y, x + 174, y + 153], fill=w), d.ellipse([x + 80, y + 4, x + 92, y + 16], fill=(200, 60, 40))
        for j, k in enumerate(r):
            tangan(g, x + 12, y + 20 + j * 31, k, 25, (44, 50, 84), bibit=i * 5 + j)
    return np.array(g)


def rancangan():
    """Gambar rancangan tujuh benda di kertas biru."""
    g, d = kosong((28, 62, 104))
    c, k = (206, 226, 244), (120, 160, 204)
    for i in range(0, K, 32):
        d.line([(i, 0), (i, K)], fill=(38, 76, 120)), d.line([(0, i), (K, i)], fill=(38, 76, 120))
    d.rectangle([40, 60, 120, 250], outline=c, width=3), d.rectangle([54, 84, 106, 150], outline=c, width=2), d.arc([62, 160, 98, 200], 0, 300, fill=c, width=3)
    d.rectangle([160, 80, 250, 250], outline=c, width=3)
    for i in range(6):
        d.ellipse([172 + i % 3 * 26, 96 + i // 3 * 34, 192 + i % 3 * 26, 116 + i // 3 * 34], outline=c, width=2)
    d.ellipse([300, 90, 350, 140], outline=c, width=3), d.ellipse([308, 100, 342, 126], outline=c, width=2), d.rounded_rectangle([296, 140, 354, 210], 12, outline=c, width=3), d.line([(354, 150), (380, 110)], fill=c, width=3)
    for a in (306, 334):
        d.rectangle([a, 210, a + 12, 244], outline=c, width=2)
    d.rectangle([410, 70, 480, 250], outline=c, width=4), d.ellipse([466, 156, 474, 164], fill=c), d.line([(410, 250), (380, 262)], fill=k, width=2)
    d.ellipse([40, 340, 140, 420], outline=c, width=3), d.ellipse([110, 300, 160, 350], outline=c, width=3), d.polygon([(156, 322), (182, 326), (156, 334)], outline=c)
    d.ellipse([220, 290, 300, 390], outline=c, width=3), d.line([(236, 378), (250, 420)], fill=c, width=2), d.line([(284, 378), (270, 420)], fill=c, width=2), d.rectangle([248, 420, 272, 440], outline=c, width=3)
    d.ellipse([350, 360, 460, 420], outline=c, width=3), d.polygon([(372, 362), (380, 336), (392, 360)], outline=c), d.polygon([(418, 360), (430, 336), (438, 362)], outline=c)
    for x, y, n in ((66, 256, "34"), (192, 256, "34"), (316, 250, "7"), (432, 256, "14"), (84, 426, "2"), (252, 446, "1"), (398, 426, "6")):
        tangan(g, x, y, n, 26, (255, 214, 130), bibit=x)
    tangan(g, 120, 14, "things to leave behind", 36, (238, 244, 250)), tangan(g, 40, 470, "for S. do not tell anyone they match.", 26, k)
    return np.array(g)


def foto_lama():
    """Atas: foto seorang penerbang menggendong anak kecil di depan jendela bercincin. Bawah: tulisan di baliknya."""
    g, d = kosong((240, 234, 220))
    d.rectangle([16, 14, 496, 240], fill=(28, 30, 44))
    for i in range(90):
        x, y = np.random.default_rng(i).integers(18, 494), np.random.default_rng(i + 99).integers(16, 238)
        d.point((x, y), fill=(220, 220, 230))
    d.ellipse([300, 50, 420, 170], fill=(214, 184, 130))
    for i in range(5):
        d.arc([240 - i * 7, 88 - i * 2, 480 + i * 7, 134 + i * 2], 150, 395, fill=(196 - i * 14, 170 - i * 12, 130 - i * 8), width=3)
    d.rectangle([16, 214, 496, 240], fill=(70, 60, 56))
    d.ellipse([150, 66, 192, 114], fill=(196, 146, 112)), d.pieslice([142, 54, 200, 120], 170, 372, fill=(54, 36, 30)), d.rounded_rectangle([126, 112, 214, 240], 24, fill=(232, 230, 224)), d.rectangle([140, 130, 166, 146], fill=(214, 120, 62))
    d.ellipse([206, 84, 238, 120], fill=(206, 158, 124)), d.pieslice([202, 76, 242, 118], 160, 380, fill=(70, 44, 32)), d.rounded_rectangle([196, 118, 244, 186], 16, fill=(226, 176, 92)), d.line([(140, 180), (220, 172)], fill=(214, 212, 206), width=18)
    d.rectangle([0, 256, K, K], fill=(232, 224, 204))
    for i, (x, r) in enumerate(((40, "S and me, the week before."), (40, "third ridge, red light,"), (40, "one tide after the door."), (40, "come when you are ready."), (40, "I will not have moved."))):
        tangan(g, x, 272 + i * 46, r, 34, (44, 50, 84), bibit=i + 30)
    return np.array(g)


def papan_sambung():
    """Papan sambungan telepon: 34 lubang bernomor dan lampunya."""
    a = L.kayu((120, 84, 56), 430, 2, 0.8)
    g = Image.fromarray(np.clip(a, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(g)
    d.rectangle([20, 20, 492, 74], fill=(28, 30, 34)), L.tulis(d, 256, 47, "34 LINES, ONE TABLE", 430, 34, HANGAT)
    for i in range(34):
        x, y = 50 + i % 7 * 69, 112 + i // 7 * 82
        d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(206, 176, 110)), d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(16, 16, 18))
        d.ellipse([x - 5, y + 22, x + 5, y + 32], fill=(255, 190, 90) if i % 5 == 2 else (90, 60, 40)), L.tulis(d, x + 20, y + 28, str(i + 1), 18, 15, (236, 226, 200))
    return np.array(g)


L.taruh(37, tiang_tinggi()), L.taruh(38, rancangan()), L.taruh(39, foto_lama()), L.taruh(59, papan_sambung())
for i in range(4):
    L.taruh(24 + i, poster(i))
L.taruh(28, petunjuk())
O, H_, B_, T_ = (214, 120, 62), (44, 92, 78), (30, 70, 110), (86, 58, 112)
L.taruh(47, pita([("DRIFT DECK", PUTIH, O, "pool, climbing wall, cafe"), ("HULL ROW", PUTIH, H_, "homes 1 to 24"), ("DEEP WINDOW LABS", PUTIH, B_, "greens, ice, telescope"), ("RING PORT", PUTIH, T_, "gates 1 to 3")]))
L.taruh(48, berangkat())
L.taruh(49, pita([("GATE 1", HANGAT, GELAP, "Titan Relay"), ("GATE 2", HANGAT, GELAP, "Ring Survey"), ("GATE 3", HANGAT, GELAP, "Enceladus Ice"), ("CARGO", BIRU, GELAP, "crew only")]))
L.taruh(50, pita([("LOW TIDE CAFE", HANGAT, (30, 24, 22), ""), ("SHARED KITCHEN", PUTIH, (70, 92, 70), ""), ("STAR BRIDGE", PUTIH, (20, 40, 66), "to Ring Port"), ("LIFT", PUTIH, O, "Skyway and all decks")]))
L.taruh(51, dinding_panjat()), L.taruh(52, air()), L.taruh(53, selada()), L.taruh(54, saturnus()), L.taruh(55, kaki_loket())
L.A.save(sys.argv[1], quality=92, method=6)
L.A.resize((1600, 1600), Image.LANCZOS).save("/tmp/gd/lembar_dek.png")
