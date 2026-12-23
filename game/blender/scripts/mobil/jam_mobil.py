"""Gambar panel instrumen dan bingkai layar tengah (T_Panel.webp, 2048 x 1024). Pakai: python jam_mobil.py <hasil>
Seperempat kiri atas: jam laju dan putaran. Kanan bawah: bingkai layar peta (petanya diisi shader). Kiri bawah: delapan huruf gigi P R 1 2 3 4 5 6."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
S = 3
W, H = 1024 * S, 512 * S                                     # satu seperempat; bidang aslinya 352 x 160 mm
HURUF = next(p for p in ("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(p))
F = lambda z: ImageFont.truetype(HURUF, int(z * S))
PX, PY = W / 0.352, H / 0.160                                # piksel per meter, beda arah x dan y
KREM, REDUP, MERAH, HIJAU = (232, 228, 214), (120, 122, 122), (222, 44, 26), (70, 200, 110)


def teks(im, x, y, t, z, w):                                   # tulisan diregangkan supaya bentuknya benar di bidang yang tidak persegi
    f = F(z)
    b = f.getbbox(t, anchor="mm")
    k = Image.new("L", (int(b[2] - b[0]) + 8, int(b[3] - b[1]) + 8), 0)
    ImageDraw.Draw(k).text((k.width / 2, k.height / 2), t, font=f, fill=255, anchor="mm")
    k = k.resize((max(1, int(k.width * PX / PY)), k.height), Image.LANCZOS)
    im.paste(Image.new("RGB", k.size, w), (int(x - k.width / 2), int(y - k.height / 2)), k)


def jam(im, xm, maks, tiap, kecil, merah, tulis, satuan):
    d = ImageDraw.Draw(im)
    cx, cy = W / 2 + xm * PX, H / 2 + 0.0 * PY
    sud = lambda v: 0.75 * math.pi + 1.5 * math.pi * v / maks
    p = lambda v, r: (cx + math.cos(sud(v)) * r * PX, cy + math.sin(sud(v)) * r * PY)
    kotak = lambda r: (cx - r * PX, cy - r * PY, cx + r * PX, cy + r * PY)
    d.ellipse(kotak(0.064), fill=(13, 14, 15))
    d.ellipse(kotak(0.034), fill=(8, 8, 9), outline=(46, 47, 48), width=S * 2)
    n = int(round(maks / kecil))
    for i in range(n + 1):
        v = i * kecil
        besar = abs(v / tiap - round(v / tiap)) < 1e-6
        r0 = 0.0535 if besar else 0.0572
        w = MERAH if v >= merah else KREM
        a = sud(v)
        t = 0.00075 if besar else 0.0004
        nx, ny = -math.sin(a) * t, math.cos(a) * t
        q = [(cx + (math.cos(a) * r + g * nx) * PX, cy + (math.sin(a) * r + g * ny) * PY) for r, g in ((r0, 1), (0.0612, 1), (0.0612, -1), (r0, -1))]
        d.polygon(q, fill=w)
        if besar:
            x, y = p(v, 0.0445)
            teks(im, x, y, tulis(v), 31, w)
    teks(im, cx, cy + 0.020 * PY, satuan, 19, REDUP)


a = Image.new("RGB", (W, H), (5, 5, 6))
jam(a, -0.086, 200, 20, 5, 1e9, lambda v: "%d" % v, "km/h")
jam(a, 0.086, 8, 1, 0.25, 6.5, lambda v: "%d" % v, "x1000")
d = ImageDraw.Draw(a)
for i in range(8):                                            # bensin dan suhu di tengah bawah
    for sg, w in ((-1, KREM), (1, KREM)):
        x = W / 2 + sg * (0.0035 + i * 0.0021) * PX
        hid = i < (6 if sg < 0 else 4)
        d.rectangle((x - 0.0007 * PX, H / 2 + 0.044 * PY, x + 0.0007 * PX, H / 2 + 0.049 * PY), fill=w if hid else (44, 45, 46))
teks(a, W / 2, H / 2 - 0.046 * PY, "18 402 km", 17, REDUP)
# bingkai layar peta: kanal merah = tulisan dan garis, sisanya diisi shader
b = Image.new("RGB", (W, H), (0, 0, 0))
PX, PY = W / 0.238, H / 0.130
d = ImageDraw.Draw(b)
d.rectangle((0, 0, W, 0.0165 * PY), fill=(0, 90, 0))
teks(b, 0.040 * PX, 0.0085 * PY, "Copper Corn", 26, (255, 90, 0))
teks(b, W - 0.026 * PX, 0.0085 * PY, "24 C", 26, (255, 90, 0))
d.rectangle((0, H - 0.0205 * PY, W, H), fill=(0, 90, 0))
for i, t in enumerate(("Peta", "Radio", "Suhu", "Mobil")):
    teks(b, W * (i + 0.5) / 4, H - 0.0100 * PY, t, 25, (255 if i == 0 else 130, 90, 0))
c = Image.new("RGB", (W, H), (0, 0, 0))
PX, PY = W / 8, H
for i, t in enumerate("PR123456"):
    k = Image.new("L", (W // 8, H), 0)
    ImageDraw.Draw(k).text((k.width / 2, H / 2), t, font=ImageFont.truetype(HURUF, int(H * 0.145)), fill=255, anchor="mm")
    c.paste(Image.merge("RGB", (k, k, k)), (i * (W // 8), 0))
im = Image.new("RGB", (2 * W, 2 * H), (0, 0, 0))
im.paste(a, (0, 0)); im.paste(b, (W, H)); im.paste(c, (0, H))
im.resize((2048, 1024), Image.LANCZOS).save(os.path.join(sys.argv[1], "T_Panel.webp"), quality=94)
