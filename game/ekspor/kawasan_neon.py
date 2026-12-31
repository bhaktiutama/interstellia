"""Panggang cahaya papan neon dua kawasan New York ke jalan (assets/kota/T_Neon.webp, 2048 x 1024).

python3 -I kawasan_neon.py <cahaya.json> <T_Neon.webp>

cahaya.json dari tests/kawasan_cahaya.tscn: [s, za, tinggi, nx, nz, r, g, b, daya]. Paruh kiri = cyberpunk, kanan = modern future, masing-masing 400 x 400 m di
sekitar pusatnya (shaders/kawasan.gdshaderinc). Nilai = iradian di tanah, disimpan sebagai sRGB; dikalikan 2,2 di shader.
"""
import json
import sys

import numpy as np
from PIL import Image

PUSAT, S, N = [(-121.0, 375.0), (362.0, 375.0)], 200.0, 1024
L = np.array(json.load(open(sys.argv[1])), float).reshape(-1, 9)
hasil = []
for cs, cz in PUSAT:
    A = np.zeros((N, N, 3), np.float32)
    px = 2 * S / N
    xs = cs - S + (np.arange(N) + 0.5) * px
    ys = cz - S + (np.arange(N) + 0.5) * px
    for s, za, h, nx, nz, r, g, b, d in L:
        R = 9.0 + 2.2 * h ** 0.5 * 2.0
        i0, i1 = np.searchsorted(xs, [s - R, s + R])
        j0, j1 = np.searchsorted(ys, [za - R, za + R])
        if i0 >= i1 or j0 >= j1:
            continue
        x, y = xs[i0:i1] - s, ys[j0:j1, None] - za
        hh = min(max(h, 1.0), 5.5) + 0.12 * h                  # papan tinggi: kolamnya melebar dan melemah, tidak hilang
        q = x * x + y * y + hh * hh
        c = d * hh / q ** 1.5
        if nx or nz:
            c = c * np.clip(0.5 + (x * nx + y * nz) * 0.5, 0.12, 1.0)
        c = c * np.clip((R - np.sqrt(x * x + y * y)) / (R * 0.4), 0, 1)
        A[j0:j1, i0:i1] += (c[..., None] * np.array([r, g, b])).astype(np.float32)
    print("terang rata, p99, maks:", A.mean(), np.percentile(A, 99), A.max())
    hasil.append(A)
A = np.hstack(hasil) / 2.2 * 1.6
ab = A.mean(-1, keepdims=True)
A = np.clip(ab + (A - ab) * 1.7, 0, None)                    # warna-warna yang bertumpuk tidak memutih
A = A / (1 + 0.35 * A)                                       # lunakkan puncak
s = np.where(A <= 0.0031308, A * 12.92, 1.055 * np.clip(A, 0, 1) ** (1 / 2.4) - 0.055)
s += (np.random.default_rng(1).random(s.shape) - 0.5) / 255   # tanpa garis tingkat
import hashlib  # noqa
open(sys.argv[2].replace("T_Neon.webp", "neon.md5.txt"), "w").write(hashlib.md5(open(sys.argv[1], "rb").read()).hexdigest() + "\n")      # uji_kawasan memeriksa peta ini masih cocok dengan letak papan
Image.fromarray((np.clip(s, 0, 1) * 255 + 0.5).astype(np.uint8)).save(sys.argv[2], quality=95)
