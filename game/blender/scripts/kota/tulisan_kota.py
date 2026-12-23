"""Lembar tulisan papan nama: 32 kata yang sama dengan versi web, 4 kolom x 16 baris (satu lembar hitam putih; warna di shader).

python -I tulisan_kota.py <folder>
Kata genap memakai huruf berkait, ganjil huruf tanpa kait, seperti campuran papan nama jalan sungguhan. Semua huruf bebas pakai (lisensi SIL OFL).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

KATA = "TOKO,ROTI,KOPI,DELI,BAKERY,APOTEK,BOOKS,24 JAM,CAFE,MARKET,WARUNG,FLORIST,BARBER,OPTIK,LAUNDRY,PIZZA,NOODLES,SUSHI,MIE,BENGKEL,TAILOR,HARDWARE,BANK,POS,SALON,GROCER,DINER,TEA,BAKSO,SEPATU,JEWELRY,MUSIK".split(",")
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
