"""Lembar tulisan papan nama: 32 kata Inggris, artinya sama dengan versi web, 2 kolom x 16 baris (satu lembar hitam putih; warna di shader).

python -I tulisan_kota.py <folder>
Kata genap memakai huruf berkait, ganjil huruf tanpa kait, seperti campuran papan nama jalan sungguhan. Semua huruf bebas pakai (lisensi SIL OFL).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

KATA = "STORE,BREAD,COFFEE,DELI,BAKERY,PHARMACY,BOOKS,OPEN 24H,CAFE,MARKET,BISTRO,FLORIST,BARBER,OPTICIAN,LAUNDRY,PIZZA,NOODLES,SUSHI,RAMEN,GARAGE,TAILOR,HARDWARE,BANK,POST,SALON,GROCER,DINER,TEA,GRILL,SHOES,JEWELRY,MUSIC".split(",")
W, H = 1024, 128
HURUF = [("/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf", 0.05), ("/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf", 0.02), ("/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf", 0.16),
         ("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf", 0.14)]
im = Image.new("L", (2 * W, 16 * H), 0)
d = ImageDraw.Draw(im)
for i, k in enumerate(KATA):
    f, jarak = HURUF[(i * 5 + i // 7) % 4]
    f = ImageFont.truetype(f, 104)
    jr = jarak * 104
    lebar = sum(f.getlength(c) + jr for c in k) - jr
    x, y = (i % 2) * W + (W - lebar) / 2, (i // 2) * H + H / 2
    for c in k:
        d.text((x, y), c, 255, font=f, anchor="lm")
        x += f.getlength(c) + jr
im.save(os.path.join(sys.argv[1], "T_Papan.png"))
