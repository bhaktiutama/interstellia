"""Lembar T_Tani 1024 x 1024: bungkus benih (kiri atas), papan kepala rak benih (bawah), papan tulis kapur (kanan). Digambar dari nol, huruf bebas pakai (Caladea, Inter).

python3 tulisan_tani.py <folder>
Letak (piksel): bungkus 0,0 sampai 512,704; papan kapur 520,0 sampai 1024,736; kepala rak 0,768 sampai 1024,1000.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

K = 3
C = "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf"
I = "/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf"
rng = np.random.default_rng(4)
f = lambda n, u: ImageFont.truetype(n, int(u * K))


def teks(d, x, y, s, n, u, w, jr=0.0):
    h = f(n, u)
    l = sum(h.getlength(c) + jr * u * K for c in s) - jr * u * K
    x = x * K - l / 2
    for c in s:
        d.text((x, y * K), c, w, font=h, anchor="lm")
        x += h.getlength(c) + jr * u * K


def tongkol(im, cx, cy, pj, lb, a):
    """Tongkol dengan biji berbaris, dua kelobot terbuka, bayangan lembut."""
    L = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(L)
    for i in range(34):
        t = i / 33
        y = (t - 0.5) * pj
        r = lb * (1 - max(0, 0.5 - t) ** 2.6 * 5.0) * (1 - max(0, t - 0.7) ** 2 * 1.2)
        for j in range(9):
            q = (j - 4) / 4.3 + (0.11 if i % 2 else 0)
            if abs(q) > 1:
                continue
            x = math.sin(q * 1.45) * r
            b = math.cos(q * 1.3)
            w = np.array([246, 190, 54]) * (0.62 + 0.42 * b) + rng.normal(0, 7, 3)
            rx, ry = lb * 0.17 * (0.45 + 0.55 * b), pj * 0.0185
            d.ellipse([(cx + x - rx) * K, (cy + y - ry) * K, (cx + x + rx) * K, (cy + y + ry) * K], fill=tuple(int(v) for v in np.clip(w, 0, 255)) + (255,))
            d.ellipse([(cx + x - rx * 0.5) * K, (cy + y - ry * 0.7) * K, (cx + x + rx * 0.1) * K, (cy + y - ry * 0.1) * K], fill=(255, 232, 150, 120))
    for s, h0, w in ((-1, 0.66, (104, 142, 62)), (1, 0.58, (86, 124, 52)), (-1, 0.34, (138, 170, 84)), (1, 0.30, (122, 156, 74))):
        t = np.linspace(0, 1, 40)
        ax = s * (lb * 0.2 + lb * 1.25 * np.sin(t * math.pi * 0.62) * (0.9 if h0 > 0.5 else 0.7))
        ay = pj * 0.52 - t * pj * h0
        tb = lb * 0.62 * np.sin(np.clip(t * 1.02, 0, 1) * math.pi) ** 0.8
        ki = [((cx + x - s * b * 0.8) * K, (cy + y) * K) for x, y, b in zip(ax, ay, tb)]
        ka = [((cx + x + s * b * 0.4) * K, (cy + y) * K) for x, y, b in zip(ax, ay, tb)]
        d.polygon(ki + ka[::-1], fill=w + (255,))
        for g in np.linspace(0.1, 0.9, 7):
            d.line([(p[0] * (1 - g) + q[0] * g, p[1]) for p, q in zip(ki, ka)], fill=tuple(int(c * (0.78 if int(g * 10) % 2 else 1.18)) for c in w) + (190,), width=K)
    d.polygon([((cx - lb * 0.16) * K, (cy + pj * 0.48) * K), ((cx + lb * 0.16) * K, (cy + pj * 0.48) * K), ((cx + lb * 0.11) * K, (cy + pj * 0.62) * K), ((cx - lb * 0.11) * K, (cy + pj * 0.62) * K)], fill=(126, 150, 76, 255))
    L = L.rotate(a, Image.BICUBIC, center=(cx * K, cy * K))
    b = Image.new("RGBA", im.size, (40, 26, 8, 0))
    b.putalpha(L.getchannel("A").filter(ImageFilter.GaussianBlur(9 * K)).point(lambda v: int(v * 0.45)))
    im.alpha_composite(ImageChops.offset(b, 5 * K, 9 * K))
    im.alpha_composite(L)


im = Image.new("RGBA", (1024 * K, 1024 * K), (238, 230, 208, 255))
d = ImageDraw.Draw(im)
# ---------- bungkus benih ----------
R = lambda x0, y0, x1, y1, w, t=None, g=0, r=0: d.rounded_rectangle([x0 * K, y0 * K, x1 * K, y1 * K], r * K, fill=w, outline=t, width=g * K)
R(0, 0, 512, 704, (236, 226, 198))
R(18, 18, 494, 686, None, (52, 92, 64), 5, 10)
R(28, 28, 484, 676, None, (52, 92, 64), 2, 6)
for i in range(60):                                          # langit pucat di belakang tongkol
    t = i / 59
    d.rectangle([44 * K, (196 + i * 5) * K, 468 * K, (202 + i * 5) * K], fill=tuple(int(a * (1 - t) + b * t) for a, b in zip((206, 220, 206), (244, 226, 176))))
for i in range(9):                                           # baris ladang
    x0 = 256 + (i - 4) * 14
    x1 = 256 + (i - 4) * 92
    d.polygon([(min(max(x, 44), 468) * K, y * K) for x, y in ((x0 - 3, 414), (x0 + 3, 414), (x1 + 20, 496), (x1 - 20, 496))], fill=(96, 122, 58) if i % 2 else (150, 112, 66))
tongkol(im, 256, 338, 268, 46, -9)
d = ImageDraw.Draw(im)
R(44, 58, 468, 176, (52, 92, 64), None, 0, 6)
teks(d, 256, 100, "JAGUNG", C, 74, (246, 236, 206), 0.03)
teks(d, 256, 150, "MANIS KUNING", I, 23, (232, 196, 104), 0.16)
teks(d, 256, 540, "12 BENIH PILIHAN", I, 27, (52, 72, 52), 0.05)
teks(d, 256, 580, "panen setelah tiga pagi", C, 28, (128, 70, 34))
d.line([(120 * K, 612 * K), (392 * K, 612 * K)], fill=(52, 92, 64), width=2 * K)
teks(d, 256, 642, "KOPERASI TANI", I, 22, (52, 92, 64), 0.14)
# ---------- kepala rak ----------
R(0, 760, 1024, 1010, (58, 96, 66))
R(14, 776, 1010, 994, None, (232, 206, 140), 4, 8)
teks(d, 512, 886, "BENIH JAGUNG", C, 116, (246, 234, 200), 0.05)
a = np.asarray(im.convert("RGB").resize((1024, 1024), Image.LANCZOS)).astype(np.float32)
# serat dan noda kertas
n = np.asarray(Image.fromarray((rng.random((256, 256)) * 255).astype(np.uint8)).resize((1024, 1024), Image.BICUBIC)).astype(np.float32) / 255
a *= (0.955 + 0.06 * n + 0.02 * rng.random((1024, 1024)))[..., None]
# ---------- papan kapur ----------
kp = Image.new("L", (504 * K, 736 * K), 0)
q = ImageDraw.Draw(kp)
teks(q, 252, 92, "KAMI BELI", I, 50, 235, 0.06)
teks(q, 252, 186, "JAGUNG", C, 104, 255, 0.02)
teks(q, 252, 268, "segar dari ladang", C, 42, 225)
q.line([(70 * K, 322 * K), (434 * K, 316 * K)], fill=230, width=5 * K)
for s, x in ((-1, 252 - 8), (1, 252 + 8)):                   # gambar tongkol bergaris kapur
    t = np.linspace(0, 1, 30)
    q.line([((x + s * 44 * math.sin(math.pi * min(1, u * 0.94 + 0.03)) ** 0.6) * K, (354 + u * 150) * K) for u in t], fill=235, width=5 * K)
    q.line([((252 + s * (20 + 62 * math.sin(u * 1.9))) * K, (508 - u * 104) * K) for u in t], fill=215, width=5 * K)
for i in range(7):
    for j in range(3):
        x, y = 252 + (j - 1) * 25, 380 + i * 17
        q.arc([(x - 9) * K, (y - 7) * K, (x + 9) * K, (y + 7) * K], 20, 200, fill=205, width=4 * K)
teks(q, 252, 590, "BENIH", I, 58, 245, 0.08)
teks(q, 252, 656, "tanya di kasir", C, 42, 225)
kp = np.asarray(kp.resize((504, 736), Image.LANCZOS)).astype(np.float32) / 255
b = np.asarray(Image.fromarray((rng.random((368, 252)) * 255).astype(np.uint8)).resize((504, 736), Image.BICUBIC)).astype(np.float32) / 255
kp = np.clip(kp * (0.42 + 1.0 * b) , 0, 1)                    # kapur putus-putus
sm = np.asarray(Image.fromarray((rng.random((20, 9)) * 255).astype(np.uint8)).resize((504, 736), Image.BICUBIC)).astype(np.float32) / 255
latar = np.array([27, 34, 32], np.float32) * (1 + 0.55 * np.clip(sm - 0.35, 0, 1))[..., None] + 5 * b[..., None]
a[0:736, 520:1024] = latar * (1 - kp[..., None]) + np.array([232, 230, 218], np.float32) * kp[..., None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(sys.argv[1], "T_Tani.webp"), quality=94, method=6)
