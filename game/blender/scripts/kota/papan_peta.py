"""Papan dan layar bertulisan yang gambarnya berasal dari peta.bin (diekspor dari versi web), digambar ulang berbahasa Inggris dengan ukuran yang sama.

python3 -I papan_peta.py game/godot/assets/kota/papan_peta        peta.gd memakai gambar di sini menggantikan gambar bernama sama di peta.bin."""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

I = "/usr/share/fonts/opentype/inter/Inter-%s.otf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono%s.ttf"
HIJAU, JINGGA, PUTIH = (29, 122, 68), (199, 91, 14), (245, 247, 245)
K = 3
out = sys.argv[1]
os.makedirs(out, exist_ok=True)


def papan(nama, uk, latar, baris, warna=PUTIH, tebal="Bold", sisi=0.045):
    """baris = [(tulisan, tinggi huruf, letak tengah y)]; huruf mengecil sendiri bila lebih lebar dari papan."""
    W, H = uk
    im = Image.new("RGB", (W * K, H * K), latar)
    d = ImageDraw.Draw(im)
    for t, u, y in baris:
        f = ImageFont.truetype(I % tebal, int(u * K))
        while d.textlength(t, font=f) > W * K * (1 - 2 * sisi):
            f = ImageFont.truetype(I % tebal, f.size - 2)
        d.text((W * K / 2, y * K), t, warna, font=f, anchor="mm")
    im.resize((W, H), Image.LANCZOS).save(os.path.join(out, nama + ".png"))


papan("tex0", (512, 96), (24, 30, 36), [("AXIS LIFT · 994 m · 0 g", 40, 48)], (240, 180, 90), "SemiBold")
for n in ("tex15", "tex16"):
    papan(n, (512, 64), (14, 14, 14), [("> New York Market", 40, 32)], (255, 160, 40))
papan("tex35", (1024, 128), (20, 52, 62), [("SPACEPORT  ·  AXIS DOCK", 66, 64)])
for n, t in (("tex36", "EXIT · CITY"), ("tex37", "ENTRANCE · TERMINAL"), ("tex38", "EXIT · TRAM STOP"), ("tex39", "ENTRANCE · TERMINAL")):
    papan(n, (1024, 154), HIJAU, [(t, 116, 77)])
papan("tex40", (1024, 234), JINGGA, [("GATE B1", 134, 80), ("TO DOCK LIFT · 3 CRAFT", 62, 186)])
papan("tex41", (1024, 115), JINGGA, [("\u2191  GATE B1 · TO DOCK LIFT", 72, 57)])
papan("tex42", (1024, 115), HIJAU, [("\u2191  EXIT · CITY", 90, 57)])
papan("tex43", (1024, 115), JINGGA, [("\u2196  GATE B1 · TO DOCK LIFT", 72, 57)])
im = Image.new("RGB", (1024, 480), (14, 40, 48))                    # lima papan nama stasiun rel
d = ImageDraw.Draw(im)
for i, t in enumerate(["Skyway A", "Skyway Central", "Skyway B", "Cap B West", "Cap B Skyway"]):
    d.text((512, i * 96 + 45), t, PUTIH, font=ImageFont.truetype(I % "SemiBold", 54), anchor="mm")
    d.rectangle([0, i * 96 + 86, 1024, i * 96 + 95], fill=(32, 160, 164))
im.save(os.path.join(out, "tex55.png"))
im = Image.new("RGB", (1024, 352), (8, 10, 12))                     # papan keberangkatan dari kejauhan
d = ImageDraw.Draw(im)
f, g = ImageFont.truetype(MONO % "", 26), ImageFont.truetype(MONO % "-Bold", 26)
d.text((24, 28), "DEPARTURES", (240, 180, 70), font=g, anchor="lm"), d.text((1000, 28), "15:00", (150, 160, 165), font=f, anchor="rm")
for i, (a, b, c, e, w) in enumerate((("KS-07S", "Saturn orbit (free)", "B1", "READY · GATE B1", (125, 224, 125)), ("PR-11", "Scheduled · Mimas", "B2", "BOARDING · 2:00", (125, 224, 125)), ("CG-3", "Cargo · Enceladus", "B3", "LOADING", (150, 160, 165)),
                                     ("TG-1", "Tug · patrol", "-", "ON DUTY", (150, 160, 165)), ("GX-01", "Reserve craft · parked", "B4", "STANDBY", (150, 160, 165)))):
    y = 88 + i * 54
    d.rectangle([12, y - 24, 1012, y + 24], fill=(16, 20, 23))
    for x, t, q in ((24, a, (225, 230, 232)), (170, b, (225, 230, 232)), (640, c, (225, 230, 232)), (722, e, w)):
        d.text((x, y), t, q, font=f, anchor="lm")
im.save(os.path.join(out, "tex34.png"))
