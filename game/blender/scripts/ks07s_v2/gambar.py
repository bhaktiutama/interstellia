"""Gambar kecil KS-07S: atlas stiker (tulisan, tanda bahaya, lambang), isi layar kokpit, palet lampu. Semua digambar dari nol."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/truetype/"
F_TEBAL = FD + "liberation/LiberationSans-Bold.ttf"
F_MONO = FD + "dejavu/DejaVuSansMono-Bold.ttf"
GELAP, PUTIH, MERAH, KUNING, JINGGA = (38, 40, 43), (225, 223, 215), (186, 38, 28), (226, 164, 32), (204, 88, 22)


def huruf(f, s):
    return ImageFont.truetype(f, int(s))


def teks(t, tinggi, warna=GELAP, font=F_TEBAL, lebar=1.0, spasi=0, stensil=False):
    """Tulisan rapat menjadi gambar RGBA. lebar < 1 memampatkan huruf; stensil memberi celah tegak."""
    f = huruf(font, tinggi * 1.36)
    x, G = 0, []
    for c in t:
        G.append((x, c))
        x += f.getlength(c) + spasi
    b = f.getbbox("HX0")
    im = Image.new("RGBA", (int(x - spasi) + 8, b[3] - b[1] + 8), (*warna, 0))
    d = ImageDraw.Draw(im)
    for gx, c in G:
        d.text((gx + 4, 4 - b[1]), c, font=f, fill=(*warna, 255))
    if stensil:
        e = max(2, int(tinggi * .055))
        for gx, c in G:
            if c in "0689ABDOPQR":
                m = gx + 4 + f.getlength(c) / 2
                d.rectangle([m - e / 2, 0, m + e / 2, im.height], fill=(*warna, 0))
    return im.resize((max(1, int(im.width * lebar)), im.height), Image.LANCZOS) if lebar != 1 else im


def tumpuk(baris, jarak=6, rata="kiri"):
    w = max(b.width for b in baris)
    h = sum(b.height for b in baris) + jarak * (len(baris) - 1)
    im = Image.new("RGBA", (w, h), (*baris[0].getpixel((0, 0))[:3], 0))
    y = 0
    for b in baris:
        im.paste(b, ((0 if rata == "kiri" else (w - b.width) // 2), y), b)
        y += b.height + jarak
    return im


def lambang(s=520, warna=PUTIH):
    """Lambang orisinal: burung kestrel melayang di dalam cincin orbit."""
    k = 4
    S = s * k
    im = Image.new("RGBA", (S, S), (*warna, 0))
    d = ImageDraw.Draw(im)
    c = S / 2
    u = S / 2
    d.ellipse([c - u * .97, c - u * .97, c + u * .97, c + u * .97], outline=(*warna, 255), width=int(u * .055))
    d.arc([c - u * .84, c - u * .84, c + u * .84, c + u * .84], 205, 335, fill=(*warna, 255), width=int(u * .03))
    P = lambda *q: [(c + a * u, c + b * u) for a, b in q]
    sayap = [(0, -.10), (.16, -.26), (.40, -.40), (.80, -.36), (.62, -.24), (.66, -.17), (.48, -.12), (.50, -.05), (.32, -.03), (.12, .12)]
    d.polygon(P(*sayap), fill=(*warna, 255))
    d.polygon(P(*[(-a, b) for a, b in sayap]), fill=(*warna, 255))
    d.polygon(P((0, -.42), (.07, -.32), (.10, -.10), (.08, .18), (0, .30), (-.08, .18), (-.10, -.10), (-.07, -.32)), fill=(*warna, 255))
    for a in (-.17, 0, .17):
        d.polygon(P((a * .25 - .035, .20), (a * .25 + .035, .20), (a + .05, .62), (a, .68), (a - .05, .62)), fill=(*warna, 255))
    d.ellipse([c + u * .84 * math.cos(-.70) - u * .07, c + u * .84 * math.sin(-.70) - u * .07, c + u * .84 * math.cos(-.70) + u * .07, c + u * .84 * math.sin(-.70) + u * .07], fill=(*warna, 255))
    return im.resize((s, s), Image.LANCZOS)


def segitiga_bahaya(s, isi=KUNING):
    k = 4
    im = Image.new("RGBA", (s * k, s * k), (*GELAP, 0))
    d = ImageDraw.Draw(im)
    S = s * k
    d.polygon([(S * .5, S * .06), (S * .97, S * .90), (S * .03, S * .90)], fill=(*GELAP, 255))
    d.polygon([(S * .5, S * .20), (S * .86, S * .83), (S * .14, S * .83)], fill=(*isi, 255))
    d.polygon([(S * .46, S * .38), (S * .54, S * .38), (S * .525, S * .64), (S * .475, S * .64)], fill=(*GELAP, 255))
    d.ellipse([S * .465, S * .68, S * .535, S * .75], fill=(*GELAP, 255))
    return im.resize((s, s), Image.LANCZOS)


def garis_bahaya(w, h, a=KUNING, b=GELAP):
    k = 3
    im = Image.new("RGBA", (w * k, h * k), (*a, 255))
    d = ImageDraw.Draw(im)
    s = h * k
    for i in range(-2, w * k // s + 2):
        d.polygon([(i * s * 1.3, s), (i * s * 1.3 + s * .65, s), (i * s * 1.3 + s * 1.65, 0), (i * s * 1.3 + s, 0)], fill=(*b, 255))
    return im.resize((w, h), Image.LANCZOS)


def panah(w, h, warna):
    k = 4
    im = Image.new("RGBA", (w * k, h * k), (*warna, 0))
    d = ImageDraw.Draw(im)
    W, H = w * k, h * k
    d.polygon([(0, H * .5), (W * .34, 0), (W * .34, H * .28), (W, H * .28), (W, H * .72), (W * .34, H * .72), (W * .34, H)], fill=(*warna, 255))
    return im.resize((w, h), Image.LANCZOS)


def jajar(a, b, jarak=14):
    im = Image.new("RGBA", (a.width + b.width + jarak, max(a.height, b.height)), (*GELAP, 0))
    im.paste(a, (0, (im.height - a.height) // 2), a)
    im.paste(b, (a.width + jarak, (im.height - b.height) // 2), b)
    return im


def pelat(baris, w=170):
    b = tumpuk([teks(t, h, PUTIH, F_MONO) for t, h in baris], 5)
    im = Image.new("RGBA", (max(w, b.width + 24), b.height + 24), (*GELAP, 255))
    ImageDraw.Draw(im).rectangle([5, 5, im.width - 6, im.height - 6], outline=(*PUTIH, 255), width=2)
    im.paste(b, (12, 12), b)
    return im


def stiker():
    """nama -> (gambar, lebar dalam meter)"""
    T = teks
    dua = lambda a, b, h, w: tumpuk([T(a, h, w, lebar=.9), T(b, h * .62, w, lebar=.95)], 6)
    S = {
        "nomor": (T("KS-07S", 190, lebar=.88, stensil=True), .98),
        "nama": (T("KESTREL", 52, spasi=26, lebar=.9), .62),
        "wordmark": (T("INTERSTELLIA", 70, spasi=16, lebar=.92), .92),
        "wordmark_p": (T("INTERSTELLIA", 70, PUTIH, spasi=16, lebar=.92), 1.05),
        "07": (T("07", 330, lebar=.82, stensil=True), .46),
        "lambang": (lambang(), .50),
        "lambang_g": (lambang(warna=GELAP), .46),
        "rescue": (jajar(panah(120, 74, KUNING), dua("RESCUE", "CUT HERE", 44, GELAP)), .36),
        "injak": (dua("NO STEP", "KEEP OFF", 34, GELAP), .165),
        "masuk": (jajar(segitiga_bahaya(120, (214, 60, 36)), tumpuk([T("DANGER", 40, MERAH), T("ENGINE INTAKE", 26, MERAH), T("STAND CLEAR", 22, MERAH)], 6)), .34),
        "kipas": (jajar(segitiga_bahaya(120), tumpuk([T("LIFT FAN", 40, GELAP), T("KEEP CLEAR 3 M", 26, GELAP), T("ROTATING BLADES", 26, GELAP)], 6)), .34),
        "strip": (garis_bahaya(620, 44), .62),
        "panas": (jajar(segitiga_bahaya(100), tumpuk([T("HOT SURFACE", 28, GELAP), T("DO NOT TOUCH", 24, GELAP)], 6)), .30),
        "lox": (pelat([("LOX", 40), ("FILL 1.1 MPa", 13)]), .17),
        "ch4": (pelat([("CH4", 40), ("FILL 0.9 MPa", 13)]), .17),
        "listrik": (pelat([("28 V DC", 26), ("EXT POWER", 15)]), .14),
        "hyd": (pelat([("HYD 21 MPa", 20), ("CHECK BEFORE FLIGHT", 11)]), .16),
        "angkat": (jajar(panah(60, 44, GELAP).rotate(-90, expand=True), T("LIFT", 28)), .12),
        "seri": (tumpuk([T("KS-07S  S/N 0007", 24, font=F_MONO), T("BUILT COPPER YARD 3", 18, font=F_MONO), T("EMPTY MASS 6 400 kg", 18, font=F_MONO)], 5), .24),
        "palka": (T("AVIONICS 2", 24, font=F_MONO), .13),
        "palka2": (T("1/4 TURN TO OPEN", 20, font=F_MONO), .15),
        "putih07": (T("07S", 120, PUTIH, lebar=.88, stensil=True), .30),
    }
    return S


# ukuran tiap stiker di atlas (px), dibekukan: petak UV di KS07S_v2.glb mengikuti ukuran ini, jadi tulisan boleh berubah tanpa membangun ulang kapal
UKURAN = {'nomor': (801, 191), 'nama': (441, 58), 'wordmark': (794, 75), 'wordmark_p': (794, 75), '07': (414, 325), 'lambang': (520, 520), 'lambang_g': (520, 520), 'rescue': (434, 90), 'injak': (207, 73), 'masuk': (441, 120), 'kipas': (437, 123), 'strip': (620, 44), 'panas': (450, 100), 'lox': (216, 98), 'ch4': (216, 98), 'listrik': (179, 86), 'hyd': (194, 75), 'angkat': (146, 60), 'seri': (316, 93), 'palka': (181, 31), 'palka2': (235, 28), 'putih07': (262, 124)}


def pas(g, uk):
    """Muatkan gambar ke petak tetap, rata tengah, tanpa mengubah bentuk hurufnya."""
    if g.size == uk:
        return g
    k = min(uk[0] / g.width, uk[1] / g.height)
    q = g.resize((max(1, int(g.width * k)), max(1, int(g.height * k))), Image.LANCZOS)
    im = Image.new("RGBA", uk, (*GELAP, 0) if g.getpixel((0, 0))[3] == 0 else g.getpixel((0, 0)))
    im.paste(q, ((uk[0] - q.width) // 2, (uk[1] - q.height) // 2))
    return im


def atlas(path, sisi=(2048, 1024)):
    S = {k: (pas(g, UKURAN[k]), w) for k, (g, w) in stiker().items()}
    urut = sorted(S, key=lambda k: -S[k][0].height)
    im = Image.new("RGBA", sisi, (*GELAP, 0))
    x = y = 6
    hb = 0
    out = {}
    for k in urut:
        g, w = S[k]
        if x + g.width + 6 > sisi[0]:
            x, y, hb = 6, y + hb + 8, 0
        assert y + g.height < sisi[1], "atlas stiker penuh"
        im.paste(g, (x, y))
        out[k] = (x / sisi[0], 1 - (y + g.height) / sisi[1], (x + g.width) / sisi[0], 1 - y / sisi[1], w, w * g.height / g.width)
        x += g.width + 8
        hb = max(hb, g.height)
    # warna di piksel transparan disamakan supaya mipmap tidak berpinggiran gelap/terang
    im.save(path)
    return out


def layar(path):
    """Isi layar: kiri sikap terbang, tengah navigasi, kanan sistem. Atlas 1536 x 512."""
    im = Image.new("RGB", (1536, 512), (3, 6, 7))
    d = ImageDraw.Draw(im)
    f = lambda s: huruf(F_MONO, s)
    HJ, BR, KN, AB, MR = (96, 224, 178), (120, 190, 230), (240, 176, 64), (110, 128, 132), (235, 84, 60)
    # kiri: sikap terbang
    L = Image.new("RGB", (512, 512), (18, 52, 84))
    e = ImageDraw.Draw(L)
    e.polygon([(0, 285), (512, 235), (512, 512), (0, 512)], fill=(62, 46, 30))
    e.line([(0, 285), (512, 235)], fill=(225, 230, 228), width=4)
    for i in range(-3, 4):
        if i:
            yy = 260 - i * 52
            w = 46 if i % 2 else 78
            e.line([(256 - w, yy + w * .1), (256 + w, yy - w * .1)], fill=(210, 218, 215), width=3)
            e.text((256 + w + 10, yy - 20), f"{abs(i) * 10}", font=f(18), fill=(210, 218, 215))
    e.line([(170, 260), (226, 260), (256, 284), (286, 260), (342, 260)], fill=KN, width=7)
    for x0, v, t in ((0, 64, "m/s"), (424, 1420, "m")):
        e.rectangle([x0, 60, x0 + 88, 452], fill=(8, 14, 16))
        for i in range(9):
            e.line([(x0 + (70 if x0 == 0 else 0), 84 + i * 44), (x0 + (88 if x0 == 0 else 18), 84 + i * 44)], fill=AB, width=2)
        e.rectangle([x0 + 2, 238, x0 + 86, 280], fill=(3, 6, 7), outline=HJ, width=2)
        e.text((x0 + 44, 259), str(v), font=f(24), fill=HJ, anchor="mm")
        e.text((x0 + 44, 40), t, font=f(18), fill=AB, anchor="mm")
    e.text((256, 34), "HDG 274", font=f(24), fill=HJ, anchor="mm")
    e.text((256, 484), "HOVER ARM", font=f(22), fill=KN, anchor="mm")
    im.paste(L, (0, 0))
    # tengah: peta medan dan pendekatan
    ox = 512
    cx, cy = ox + 256, 290
    import random
    r = random.Random(3)
    for k in range(7):                                       # garis kontur
        pts = []
        for i in range(73):
            a = 2 * math.pi * i / 72
            q = 60 + k * 44 + 16 * math.sin(3 * a + k) + 9 * math.sin(5 * a + 2 * k)
            pts.append((cx + 70 + q * math.cos(a) * 1.15, cy - 60 + q * math.sin(a) * .8))
        d.line([(max(ox + 4, min(ox + 508, a)), max(4, min(508, b))) for a, b in pts], fill=(18, 66 + k * 5, 62), width=2)
    for q in (70, 140, 210):
        d.ellipse([cx - q, cy - q, cx + q, cy + q], outline=(34, 104, 90), width=2)
    d.line([(cx, cy - 226), (cx, cy + 210)], fill=(26, 82, 72), width=1)
    d.line([(cx - 226, cy), (cx + 226, cy)], fill=(26, 82, 72), width=1)
    d.line([(cx, cy), (cx + 40, cy - 86), (cx + 118, cy - 150)], fill=KN, width=4)
    d.polygon([(cx, cy - 18), (cx + 13, cy + 14), (cx, cy + 6), (cx - 13, cy + 14)], fill=(235, 240, 238))
    d.rectangle([cx + 106, cy - 162, cx + 130, cy - 138], outline=KN, width=4)
    d.text((cx + 60, cy - 192), "PAD 3  1.42 km", font=f(19), fill=KN)
    d.text((ox + 16, 12), "NAV", font=f(28), fill=BR)
    d.text((ox + 496, 12), "RNG 2 km", font=f(22), fill=AB, anchor="ra")
    d.text((ox + 16, 470), "WIND 210 / 14", font=f(22), fill=HJ)
    d.text((ox + 496, 470), "ETA 02:41", font=f(22), fill=HJ, anchor="ra")
    # kanan: sistem
    ox = 1024
    d.text((ox + 16, 12), "SYSTEMS", font=f(28), fill=BR)
    for i, (n, v, c) in enumerate((("ENGINE 1", .72, HJ), ("ENGINE 2", .70, HJ), ("FAN L", .41, HJ), ("FAN R", .43, HJ), ("LOX", .64, BR), ("CH4", .58, BR), ("BATTERY", .88, HJ), ("SKIN TEMP", .81, KN))):
        y = 66 + i * 46
        d.text((ox + 16, y), n, font=f(22), fill=AB)
        d.rectangle([ox + 196, y + 4, ox + 416, y + 22], outline=(50, 66, 68), width=2)
        d.rectangle([ox + 199, y + 7, ox + 199 + 214 * v, y + 19], fill=c)
        d.text((ox + 496, y), f"{round(v * 100)}", font=f(22), fill=c, anchor="ra")
    d.rectangle([ox + 16, 446, ox + 496, 496], outline=KN, width=3)
    d.text((ox + 256, 471), "GEAR DOWN  3 / 3", font=f(24), fill=KN, anchor="mm")
    im.resize((2048, 512), Image.LANCZOS).save(path)          # pangkat dua, supaya mipmap dan kompresi VRAM jalan


PALET = {"lampu": (255, 236, 205), "merah": (190, 6, 4), "hijau": (4, 150, 26), "panas": (92, 34, 16), "nyala": (44, 36, 22)}


def palet(path):
    im = Image.new("RGB", (128, 16))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(PALET.values()):
        d.rectangle([i * 16, 0, i * 16 + 15, 15], fill=c)
    im.save(path)


if __name__ == "__main__":
    import sys
    o = sys.argv[-1]
    os.makedirs(o, exist_ok=True)
    atlas(o + "/T_KS07S_Stiker.png")
    layar(o + "/T_KS07S_Layar.png")
    palet(o + "/T_KS07S_Lampu.png")
