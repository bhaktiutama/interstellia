"""Peta teduh tanah: seberapa tertutup tanah oleh gedung di sekitarnya, dari kotak bangunan peta web.

python -I ekspor/teduh.py     membaca godot/data/peta.bin, menulis godot/assets/kota/T_Teduh.webp (2 m per piksel)
R = kaki dinding (sebaran 2,6 m), G = gang dan jalan sempit di antara gedung tinggi (sebaran 11 m). Arah gambar sama dengan peta lahan: baris 0 = za 8.000.
"""
import json
import os
import struct
import zlib

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "godot")
f = open(os.path.join(D, "data", "peta.bin"), "rb")
f.read(4)
h = json.loads(f.read(struct.unpack("<I", f.read(4))[0]))
o0 = f.tell()
W, H, KEL = 3142, 4000, 2000 * np.pi
A = np.zeros((H, W), np.float32)
for q in h["set"]:
    if not q["custom"]:
        continue
    b = h["blok"][q["nama"] + ".b"]
    f.seek(o0 + b["o"])
    d = np.frombuffer(zlib.decompress(f.read(b["z"])), "<f4").reshape(-1, 20)
    s = np.arctan2(d[:, 7], d[:, 3]) * 1000 % KEL
    za = d[:, 11] + 4000
    dasar = 1000 - np.hypot(d[:, 3], d[:, 7])
    # setengah ukuran di arah s dan za (kotak bisa diputar 90 derajat)
    T = np.stack([-np.sin(s / 1000), np.cos(s / 1000)], 1)
    ax = [np.stack([d[:, i], d[:, 4 + i], d[:, 8 + i]], 1) for i in range(3)]
    hs = (np.abs((ax[0][:, :2] * T).sum(1)) + np.abs((ax[2][:, :2] * T).sum(1))) / 2
    hz = (np.abs(ax[0][:, 2]) + np.abs(ax[2][:, 2])) / 2
    t = np.linalg.norm(ax[1], axis=1)
    for i in np.where((dasar < 6) & (hs > 0.5))[0]:
        x0, x1 = int(round((s[i] - hs[i]) / KEL * W)), int(round((s[i] + hs[i]) / KEL * W))
        y0, y1 = int(round((8000 - za[i] - hz[i]) / 2)), int(round((8000 - za[i] + hz[i]) / 2))
        k = np.arange(x0, max(x1, x0 + 1)) % W
        y0, y1 = max(y0, 0), min(max(y1, y0 + 1), H)
        A[y0:y1, k] = np.maximum(A[y0:y1, k], t[i])
R = gaussian_filter(np.clip(A / 5.0, 0, 1), 1.3, mode=("nearest", "wrap"))
G = gaussian_filter(np.clip(A / 45.0, 0, 1), 5.5, mode=("nearest", "wrap"))
print("tertutup %.1f%%, R maks %.2f, G maks %.2f" % ((A > 0).mean() * 100, R.max(), G.max()))
im = np.stack([R, np.clip(G * 1.6, 0, 1), np.zeros_like(R)], -1)
Image.fromarray((im * 255 + 0.5).astype(np.uint8)).save(os.path.join(D, "assets", "kota", "T_Teduh.webp"), quality=88)
