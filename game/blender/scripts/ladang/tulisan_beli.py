"""Lembar T_Beli 1024 x 1024: papan kapur pasar (kiri), papan kapur pabrik (kanan), papan nama pabrik (bawah). Huruf bebas pakai (Caladea, Inter). Tulisan dunia selalu Inggris.

python3 tulisan_beli.py <folder>
Letak (piksel): pasar 0,0 sampai 504,736; pabrik 520,0 sampai 1024,736; nama pabrik 0,760 sampai 1024,1016.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

K = 3
C = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
I = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
rng = np.random.default_rng(9)


def teks(d, x, y, s, n, u, w, jr=0.0):
    h = ImageFont.truetype(n, int(u * K))
    x = x * K - (sum(h.getlength(c) + jr * u * K for c in s) - jr * u * K) / 2
    for c in s:
        d.text((x, y * K), c, w, font=h, anchor="lm")
        x += h.getlength(c) + jr * u * K


def kapur(baris, garis):
    kp = Image.new("L", (504 * K, 736 * K), 0)
    q = ImageDraw.Draw(kp)
    for s, n, u, y, w, jr in baris:
        teks(q, 252, y, s, n, u, w, jr)
    for y in garis:
        q.line([(74 * K, (y + 3) * K), (430 * K, (y - 3) * K)], fill=230, width=5 * K)
    kp = np.asarray(kp.resize((504, 736), Image.LANCZOS)).astype(np.float32) / 255
    b = np.asarray(Image.fromarray((rng.random((368, 252)) * 255).astype(np.uint8)).resize((504, 736), Image.BICUBIC)).astype(np.float32) / 255
    kp = np.clip(kp * (0.42 + b), 0, 1)
    sm = np.asarray(Image.fromarray((rng.random((20, 9)) * 255).astype(np.uint8)).resize((504, 736), Image.BICUBIC)).astype(np.float32) / 255
    latar = np.array([27, 34, 32], np.float32) * (1 + 0.55 * np.clip(sm - 0.35, 0, 1))[..., None] + 5 * b[..., None]
    return latar * (1 - kp[..., None]) + np.array([232, 230, 218], np.float32) * kp[..., None]


a = np.zeros((1024, 1024, 3), np.float32) + 40
a[0:736, 0:504] = kapur([("GROWERS' TABLE", I, 38, 74, 235, 0.06), ("WE BUY", C, 96, 176, 255, 0.02), ("CORN", C, 62, 310, 240, 0.04), ("WHEAT", C, 62, 380, 240, 0.04), ("SOYBEANS", C, 62, 450, 240, 0.04), ("SORGHUM", C, 62, 520, 240, 0.04), ("eight crates of each, every day", C, 29, 640, 225, 0)], [238, 588])
a[0:736, 520:1024] = kapur([("GRAIN RECEIVING", I, 38, 74, 235, 0.06), ("WEIGH IN", C, 84, 170, 255, 0.02), ("CORN", C, 62, 310, 240, 0.04), ("WHEAT", C, 62, 380, 240, 0.04), ("SOYBEANS", C, 62, 450, 240, 0.04), ("SORGHUM", C, 62, 520, 240, 0.04), ("any amount, any hour", C, 42, 640, 225, 0)], [238, 588])
im = Image.new("RGB", (1024 * K, 256 * K), (30, 58, 70))
d = ImageDraw.Draw(im)
d.rectangle([12 * K, 12 * K, 1012 * K, 244 * K], outline=(226, 214, 176), width=5 * K)
teks(d, 512, 108, "HARVEST MILL", C, 118, (240, 230, 200), 0.05)
teks(d, 512, 198, "FLOUR · MEAL · OIL", I, 40, (222, 176, 92), 0.20)
p = np.asarray(im.resize((1024, 256), Image.LANCZOS)).astype(np.float32)
n = np.asarray(Image.fromarray((rng.random((64, 256)) * 255).astype(np.uint8)).resize((1024, 256), Image.BICUBIC)).astype(np.float32) / 255
a[760:1016] = p * (0.93 + 0.10 * n)[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(sys.argv[1], "T_Beli.webp"), quality=94, method=6)
