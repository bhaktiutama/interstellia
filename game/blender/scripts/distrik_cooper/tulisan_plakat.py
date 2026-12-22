"""Tulisan plakat museum (isi sama dengan plakat versi web, tanpa kalimat rak buku). python -I tulisan_plakat.py keluar.png"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1024, 872
F = "/usr/share/fonts/truetype/liberation/LiberationSerif-%s.ttf"
m = Image.new("L", (W, H), 0)
d = ImageDraw.Draw(m)


def tengah(y, t, f):
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=255)


tengah(120, "MUSEUM", ImageFont.truetype(F % "Bold", 64))
tengah(190, "COOPER FARM", ImageFont.truetype(F % "Bold", 104))
d.rectangle((262, 330, 762, 335), fill=255)
f = ImageFont.truetype(F % "Regular", 50)
for i, t in enumerate(("Replika rumah pertanian", "keluarga Cooper, dipindahkan", "ke stasiun sebagai museum.")):
    tengah(376 + i * 66, t, f)
f = ImageFont.truetype(F % "Italic", 38)
for i, t in enumerate(("A replica of the Cooper family farmhouse,", "moved to the station as a museum.")):
    tengah(618 + i * 50, t, f)
a = np.asarray(m, float) / 255
b = np.asarray(m.filter(ImageFilter.GaussianBlur(2.2)), float) / 255
g = np.roll(b, 2, 0) - np.roll(b, -2, 0)                       # sisi atas huruf terang, sisi bawah gelap
c = np.array([222, 176, 112])[None, None] * (1 - 0.9 * g[..., None])
al = np.maximum(a, np.clip(b * 1.6, 0, 1) * 0.0)
im = np.dstack([np.clip(c, 0, 255), al * 255]).astype(np.uint8)
Image.fromarray(im).save(sys.argv[1])
