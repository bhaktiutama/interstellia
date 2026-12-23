"""Muka jam laju 0 sampai 200 km/h untuk motor (T_Jam.webp) dan angka gigi (atlas di baris bawah). Pakai: python jam.py <hasil>"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont
S = 4
W = 1024 * S
im = Image.new("RGB", (W, W), (236, 232, 220)); d = ImageDraw.Draw(im)
c = W / 2
HURUF = next(p for p in ("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if os.path.exists(p))
F = lambda z: ImageFont.truetype(HURUF, int(z * S))
sud = lambda v: 0.75 * math.pi + 1.5 * math.pi * v / 200                      # sama dengan versi web: searah jarum jam dari kiri bawah
p = lambda v, r: (c + math.cos(sud(v)) * r * W / 2, c + math.sin(sud(v)) * r * W / 2)
d.ellipse((W * .01, W * .01, W * .99, W * .99), outline=(24, 24, 26), width=int(W * .006))
d.arc((W * .055, W * .055, W * .945, W * .945), math.degrees(sud(160)), math.degrees(sud(200)), fill=(186, 30, 16), width=int(W * .022))
for v in range(0, 201, 5):
    b = 0.80 if v % 20 == 0 else 0.84 if v % 10 == 0 else 0.87
    d.line([p(v, 0.93), p(v, b)], fill=(24, 24, 26), width=int(W * (.008 if v % 20 == 0 else .0045)))
for v in range(0, 201, 20):
    d.text(p(v, 0.655), str(v), font=F(66), fill=(24, 24, 26), anchor="mm")
d.text((c, c - W * .155), "km/h", font=F(46), fill=(24, 24, 26), anchor="mm")
d.rounded_rectangle((c - W * .155, c + W * .20, c + W * .155, c + W * .30), W * .012, fill=(16, 17, 18))
d.text((c, c + W * .25), "0 2 7 4 1 8", font=F(50), fill=(226, 224, 214), anchor="mm")
d.rounded_rectangle((c - W * .06, c + W * .345, c + W * .06, c + W * .455), W * .012, fill=(16, 17, 18))      # jendela gigi, angkanya diisi shader
im = im.resize((1024, 1024), Image.LANCZOS)
im.save(os.path.join(sys.argv[1], "T_Jam.webp"), quality=94)
g = Image.new("L", (7 * 64, 64), 0); d = ImageDraw.Draw(g)
for i, t in enumerate("N123456"):
    d.text((i * 64 + 32, 33), t, font=ImageFont.truetype(HURUF, 52), fill=255, anchor="mm")
g.save(os.path.join(sys.argv[1], "T_Gigi.png"))
