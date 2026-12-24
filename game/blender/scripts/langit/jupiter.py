"""Peta permukaan Jupiter buatan sendiri (bukan foto): pita awan menurut lintang, pusaran dari aliran bebas-divergensi, dan Bintik Merah Besar.

python -I jupiter.py <keluaran.jpg> [lebar]      gambar silinder sama jarak, kiri = bujur 0, atas = utara
"""
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

W = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
H = W // 2
RNG = np.random.default_rng(5)

# lintang, warna sRGB rata pita (sabuk cokelat, zona krem, kutub kelabu kebiruan)
PITA = [(-90, 112, 112, 116), (-72, 124, 121, 120), (-62, 138, 131, 125), (-54, 156, 145, 134), (-49, 143, 126, 111), (-44, 176, 163, 147), (-39, 163, 145, 126), (-35, 202, 190, 171),
        (-30, 192, 175, 152), (-27, 216, 205, 186), (-21, 206, 188, 162), (-19, 158, 116, 82), (-15, 142, 96, 64), (-11, 168, 124, 88), (-8, 150, 106, 74), (-6, 206, 186, 156), (-2, 226, 214, 192),
        (3, 222, 208, 184), (6, 196, 172, 140), (8, 164, 118, 82), (12, 146, 98, 64), (16, 160, 112, 78), (19, 196, 172, 142), (23, 218, 206, 184), (27, 206, 190, 166), (30, 168, 138, 110),
        (33, 200, 184, 160), (38, 186, 170, 149), (43, 160, 142, 124), (48, 172, 159, 143), (56, 150, 142, 133), (66, 132, 129, 127), (78, 118, 118, 121), (90, 106, 108, 114)]


def derau(sx, sy, h=H, w=W):
    """Derau halus berulang mendatar, sx x sy sel."""
    g = RNG.normal(size=(sy + 3, sx))
    y, x = np.linspace(0, sy, h), np.arange(w) * sx / w
    a = nd.map_coordinates(np.pad(g, ((0, 0), (3, 4)), mode="wrap"), np.meshgrid(y + 1, x + 3, indexing="ij"), order=3, mode="nearest")
    return a / a.std()


def aliran(h, w):
    """Kecepatan (x, y) dalam piksel: angin pita, ditambah pusaran kecil dari fungsi arus."""
    lat = np.linspace(90, -90, h)[:, None]
    psi = 0
    for sx, sy, am in ((14, 10, 0.9), (36, 26, 0.75), (84, 64, 0.42), (190, 140, 0.20)):
        psi = psi + am * derau(sx, sy, h, w) * (w / sx) * 0.085
    psi = psi * (0.45 + 0.75 * np.exp(-((np.abs(lat) - 15) / 9.0) ** 2) + 0.55 * np.exp(-((lat + 24) / 7.0) ** 2) + 0.35 * (np.abs(lat) > 42))
    vy, vx = np.gradient(psi)
    zonal = np.interp(-lat[:, 0], [-90, -60, -48, -40, -33, -27, -20, -14, -7, 0, 6, 9, 16, 20, 24, 30, 38, 46, 60, 90], [0, 1, -1, 2, -1, 2, -5, 1, 5, 3, 6, 4, -3, -5, 4, -1, 2, -1, 1, 0])
    u, v = vy + zonal[:, None] * w / 4096 * 0.55, -vx
    for lo, la, rx, ry, k in [(248, -22.3, 11.0, 6.8, 7.5)] + [(20 + 41 * i + RNG.uniform(-8, 8), -33.4, 3.0, 2.1, 1.5) for i in range(8)] + [(RNG.uniform(0, 360), RNG.choice([-41, 41, 17, -52, 52]), 1.8, 1.3, 1.0) for _ in range(16)]:
        x = (np.arange(w) * 360.0 / w - lo + 180) % 360 - 180
        r = np.sqrt((x[None, :] / rx) ** 2 + ((lat - la) / ry) ** 2)
        g = np.exp(-np.maximum(r - 0.75, 0) ** 2 * 6) * np.minimum(r / 0.5, 1) * k * w / 4096
        s = 1.0 if la < 0 else -1.0
        redup = 1 - np.exp(-(r / 1.5) ** 4)                                 # di dalam pusaran angin pita hilang
        u, v = u * redup + s * g * (lat - la) / ry / np.maximum(r, 0.05) * 1.5, v * redup + s * g * x[None, :] / rx / np.maximum(r, 0.05) * ry / rx * 1.5
    return u, v


def main():
    h, w = H // 2, W // 2
    u, v = aliran(h, w)
    Y, X = np.meshgrid(np.arange(h, dtype=np.float32), np.arange(w, dtype=np.float32), indexing="ij")
    px, py = X.copy(), Y.copy()
    U, V = np.pad(u, ((0, 0), (0, 1)), mode="wrap"), np.pad(v, ((0, 0), (0, 1)), mode="wrap")
    for i in range(46):                                                       # telusur mundur sepanjang aliran
        c = [np.clip(py, 0, h - 1), np.mod(px, w)]
        px -= nd.map_coordinates(U, c, order=1, mode="nearest") * 0.55
        py -= nd.map_coordinates(V, c, order=1, mode="nearest") * 0.55
    dx, dy = nd.zoom(px - X, 2, order=1), nd.zoom(py - Y, 2, order=1)
    Y, X = np.meshgrid(np.arange(H, dtype=np.float32), np.arange(W, dtype=np.float32), indexing="ij")
    lx, ly = np.mod(X + 2 * dx, W), np.clip(Y + 2 * dy, 0, H - 1)

    def tarik(a):
        return nd.map_coordinates(np.pad(a, ((0, 0), (0, 1)), mode="wrap"), [ly, lx], order=1, mode="nearest")
    lat0 = 90 - 180 * ly / H
    lat0 = lat0 + tarik(0.9 * derau(30, 60) + 0.55 * derau(120, 130))
    P = np.array(PITA, float)
    col = np.stack([np.interp(lat0, P[:, 0], P[:, k]) for k in (1, 2, 3)], -1) / 255
    halus = tarik(0.55 * derau(60, 220) + 0.45 * derau(220, 420) + 0.35 * derau(700, 700))
    besar = tarik(derau(10, 24))
    garis = np.interp(lat0, np.linspace(-90, 90, 181), nd.gaussian_filter1d(RNG.normal(size=181), 0.8))      # pita tipis
    col *= (1 + 0.045 * halus + 0.075 * garis * np.clip(np.abs(lat0) / 25, 0.3, 1))[..., None]
    col += 0.018 * besar[..., None] * np.array([1.0, 0.75, 0.45])
    lat = 90 - 180 * Y / H
    kbr = np.clip(tarik(derau(26, 40)) - 1.35, 0, 1) * np.exp(-((lat - 7) / 4.0) ** 2)      # celah kebiruan di tepi khatulistiwa
    col = col * (1 - 0.55 * kbr[..., None]) + 0.55 * kbr[..., None] * np.array([0.40, 0.45, 0.52])
    lon = X * 360.0 / W
    for lo, la, rx, ry, w_, k in [(248, -22.3, 9.2, 5.6, (0.70, 0.41, 0.28), 0.80)]:
        r = np.sqrt((((lon - lo + 180) % 360 - 180) / rx) ** 2 + ((lat - la) / ry) ** 2)
        a = np.arctan2((lat - la) / ry, ((lon - lo + 180) % 360 - 180) / rx)
        ul = 0.5 + 0.5 * np.sin(a * 2 + r * 9 + 0.5 * halus)
        ling = np.exp(-((r - 1.22) / 0.17) ** 2)
        col += ling[..., None] * 0.55 * (np.array([0.90, 0.86, 0.77]) - col)
        m = np.clip((1.05 - r) / 0.14, 0, 1) * k
        isi = np.array(w_) * (0.86 + 0.16 * ul[..., None] + 0.12 * np.clip(r, 0, 1)[..., None] + 0.03 * halus[..., None])
        col = col * (1 - m[..., None]) + isi * m[..., None]
    out = np.clip(nd.gaussian_filter(col, (0.5, 0.5, 0)), 0, 1)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(sys.argv[1], quality=93, subsampling=0)


main()
