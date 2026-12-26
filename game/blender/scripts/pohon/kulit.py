"""Kulit pohon 16 lapis, bisa diulang ke segala arah, 1 lapis = 1,05 m x 1,05 m: celah, bilah, sisik, lentisel, kulit kertas, dan lumut kerak.

python -I kulit.py <folder keluaran>      T_Kulit_Warna.png dan T_Kulit_Rinci.png (4 x 4 petak 1024; rinci = RG normal, B tinggi, A kekasaran)
"""
import math
import os
import sys

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

N = 1024
# lapis kulit dan warna rata-rata (sRGB, dipakai gambar jauh)
LAPIS = {"oak": 0, "elm": 1, "maple": 2, "birch": 3, "aspen": 4, "beech": 5, "ash": 6, "walnut": 7, "hickory": 8, "blacklocust": 9, "honeylocust": 10, "pine": 11, "hemlock": 12, "willow": 9, "fir": 13, "arborvitae": 14, "redcedar": 14,
         "bunga": 15, "basswood": 1, "chestnut": 7, "poplar": 6}
WARNA_KULIT = {"oak": (132, 124, 112), "elm": (112, 102, 90), "maple": (116, 108, 98), "birch": (206, 200, 190), "aspen": (176, 176, 154), "beech": (142, 142, 136), "ash": (128, 122, 110), "walnut": (84, 76, 68), "hickory": (124, 118, 108),
               "blacklocust": (104, 92, 76), "honeylocust": (94, 86, 78), "pine": (134, 98, 74), "hemlock": (104, 82, 66), "willow": (104, 92, 76), "fir": (126, 122, 114), "arborvitae": (128, 102, 80), "redcedar": (128, 102, 80),
               "bunga": (96, 80, 72), "basswood": (112, 102, 90), "chestnut": (84, 76, 68), "poplar": (128, 122, 110)}

Y, X = np.mgrid[0:N, 0:N] / N


def derau(rng, fx, fy=None, okt=4, turun=0.5):
    """Derau berulang (jumlah kosinus acak per oktaf lewat FFT), rata 0, simpangan 1."""
    fy = fy or fx
    kx, ky = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)
    out = np.zeros((N, N))
    for o in range(okt):
        k = np.hypot(kx / (fx * 2 ** o), ky / (fy * 2 ** o))
        F = np.exp(-((k - 1) / 0.35) ** 2) * np.exp(2j * np.pi * rng.random((N, N)))
        z = np.fft.ifft2(F).real
        out += z / z.std() * turun ** o
    return out / out.std()


def retak(rng, nx, ny, goyang=0.25, kisi=0.8):
    """Sel memanjang berulang: (jarak ke celah 0..1, nomor sel acak 0..1). nx, ny = jumlah sel mendatar dan tegak."""
    gx, gy = np.meshgrid(np.arange(nx), np.arange(ny))
    P = np.stack([(gx.ravel() + 0.5 * (gy.ravel() % 2) + rng.uniform(-0.5, 0.5, nx * ny) * kisi) % nx, (gy.ravel() + rng.uniform(-0.5, 0.5, nx * ny) * kisi) % ny], 1)
    wx, wy = derau(rng, nx * 0.35, ny * 0.35, 3, 0.36) * goyang, derau(rng, nx * 0.35, ny * 0.35, 3, 0.36) * goyang
    U = np.stack([((X * nx + wx) % nx).ravel(), ((Y * ny + wy) % ny).ravel()], 1)
    d, i = cKDTree(P, boxsize=[nx, ny]).query(U, 2)
    return (d[:, 1] - d[:, 0]).reshape(N, N), rng.random(nx * ny)[i[:, 0]].reshape(N, N)


sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
gs = lambda z, r: nd.gaussian_filter(z, r, mode="wrap")


def mdr(x):
    return (x - x.min()) / (x.max() - x.min())


def campur(a, b, t):
    return a * (1 - t[..., None]) + np.asarray(b, float) * t[..., None]


def hasil(t, c, dalam, kasar, lumut, rng, kuatn=1.0):
    """t tinggi 0..1, c warna sRGB 0..255, dalam = beda tinggi nyata (m)."""
    if lumut:                                                     # lumut kerak kelabu kehijauan di punggung kulit
        z = sm(0.9, 1.7, derau(rng, 5, 5, 5, 0.75)) * sm(0.35, 0.7, t) * lumut
        c = campur(c, (150, 156, 134), z * 0.75)
        z = sm(1.5, 2.0, derau(rng, 9, 9, 5, 0.8)) * sm(0.3, 0.6, t) * lumut
        c = campur(c, (112, 124, 84), z * 0.6)
        t = t + z * 0.03
    c = c * (1 + 0.04 * derau(rng, 90, 90, 2)[..., None]) * (1 + 0.05 * derau(rng, 3, 2, 3)[..., None])
    s = dalam / (1.05 / N)
    gy, gx = (np.roll(t, -1, 0) - np.roll(t, 1, 0)) / 2 * s, (np.roll(t, -1, 1) - np.roll(t, 1, 1)) / 2 * s
    n = np.stack([-gx * kuatn, gy * kuatn], -1)
    n = n / np.sqrt(1 + (n ** 2).sum(-1, keepdims=True))
    ao = np.clip(0.5 + 0.5 * (t - gs(t, 9)) / 0.16 + 0.35, 0.18, 1)
    c = c * (0.62 + 0.38 * ao[..., None])
    q = lambda z: (np.clip(z, 0, 1) * 255 + 0.5).astype(np.uint8)
    return q(c / 255), np.dstack([q(n * 0.5 + 0.5), q(t), q(np.broadcast_to(kasar, (N, N)))])


def berbilah(rng, nx, ny, celah, silang, warna, lekuk, dalam, lumut, serat=0.12, potong=0.0, kasar=0.92, datar=0.0):
    """Kulit beralur: dua jaring alur tegak yang saling menyilang memecah kulit jadi bilah lonjong. nx = alur per lapis, ny = kelokan per lapis,
    silang = kuat jaring kedua, potong = retak mendatar yang memecah bilah jadi balok, `warna` = (celah, tengah, punggung)."""
    # tiap alur = garis tegak yang berkelok menurut tinggi (tidak pernah melingkar), lebarnya berubah, sebagian putus; dua kelompok saling menyilang
    ya = np.arange(N) / N
    j = np.full((N, N), 9.0)
    xw = X + (0.07 * derau(rng, nx * 1.2, ny * 5, 3, 0.42) + 0.025 * derau(rng, nx * 5, ny * 14, 2)) / nx

    def garis(f0, okt):
        z = np.zeros(N)
        for o in range(okt):
            for k in range(1, 4):
                z += rng.normal(0, 1) * np.sin(2 * np.pi * (max(1, round(f0 * k / 2 * 2 ** o)) * ya + rng.random())) * 0.36 ** o / k
        return z / 1.25
    m = int(round(nx * (1 + 0.5 * silang)))
    for i in range(m):
        xi = (i + 0.5 + rng.uniform(-0.25, 0.25)) / m + (0.40 + 0.55 * silang) / nx * garis(ny, 3)
        lb = np.clip(1.0 + 0.55 * garis(ny * 1.3, 2), 0.25, 2.2)
        d = np.abs((xw - xi[:, None] + 0.5) % 1 - 0.5) * nx * 1.25
        j = np.minimum(j, d / lb[:, None])
    j = np.maximum(j + 0.05 * derau(rng, 44, 20, 4, 0.75) * np.clip(j / 0.25, 0.3, 1), 0)      # tepi celah bergerigi halus
    a = sm(0.0, celah, j) ** 0.8
    bulat = np.clip(j / 1.1, 0, 1) ** 0.6
    if potong:                                                    # retak mendatar pendek
        n3 = np.abs(derau(rng, nx * 0.35, ny * 4.0, 3, 0.45))
        a = a * (1 - potong * (1 - sm(0.0, 0.22, n3)) * sm(-0.2, 0.6, derau(rng, nx * 0.8, ny * 3, 2)))
    besar = mdr(derau(rng, nx * 0.6, ny * 0.8, 2))
    t = a * (0.45 + 0.22 * besar + 0.33 * bulat) + a * lekuk * 0.6 * (mdr(derau(rng, nx * 2.5, ny * 4, 4)) - 0.5)
    h = np.abs(derau(rng, nx * 3.0, ny * 6, 3, 0.6))                # retak rambut di punggung
    t = t - 0.10 * a * (1 - sm(0.0, 0.10, h))
    t = t + serat * a * derau(rng, 56, 7, 4, 0.7) * 0.22
    k = derau(rng, nx * 4, ny * 9, 2)                             # keping tipis berlapis
    t = t + 0.05 * a * sm(0.0, 0.12, k)
    if datar:
        t = np.where(t > 0.66, 0.66 + (t - 0.66) * (1 - datar), t)
    t = np.clip((t - np.percentile(t, 0.3)) / (np.percentile(t, 99.7) - np.percentile(t, 0.3)), 0, 1)
    c0, c1, c2 = (np.array(w, float) for w in warna)
    c = np.broadcast_to(c0, (N, N, 3)).copy()
    c = campur(c, c1, sm(0.10, 0.42, t))
    c = campur(c, c2, sm(0.48, 0.92, t + 0.08 * derau(rng, 14, 5, 4)))
    c = c * (0.88 + 0.24 * besar[..., None])
    return hasil(t, c, dalam, kasar, lumut, rng)


def birch(rng):
    """Birch kertas: putih kapur berpita kelabu dan krem tipis, lentisel mendatar banyak ukuran, tepi kertas yang menggulung, bekas dahan berbentuk V terbalik yang melebar."""
    t = 0.60 + 0.022 * derau(rng, 3, 18, 4) + 0.010 * derau(rng, 8, 110, 3)
    c = np.broadcast_to(np.array([233, 230, 223.0]), (N, N, 3)).copy()
    c = campur(c, (214, 200, 178), sm(0.3, 2.0, derau(rng, 2, 16, 4)) * 0.70)
    c = campur(c, (168, 163, 156), sm(0.8, 2.2, derau(rng, 3, 30, 4)) * 0.60)
    c = campur(c, (246, 244, 238), sm(0.6, 2.0, derau(rng, 4, 22, 3)) * 0.6)
    n = derau(rng, 60, 60, 2)
    for k in range(520):                                          # lentisel: banyak yang pendek, sedikit yang panjang
        x, y, w = rng.random(), rng.random(), 0.006 + 0.050 * rng.random() ** 3.2
        h = rng.uniform(0.0011, 0.0021) * (1 + w * 9)
        dx, dy = (X - x + 0.5) % 1 - 0.5, (Y - y + 0.5) % 1 - 0.5
        z = np.exp(-((dx / w) ** 4 + (dy / h) ** 2)) * np.clip(0.85 + 0.25 * n, 0, 1)
        c = campur(c, (66, 56, 49) if k % 3 else (112, 90, 72), z * rng.uniform(0.6, 1.0))
        t = t + 0.045 * z
    # kertas tipis yang lepas: pita mendatar pendek; sisi atasnya menggulung keluar, bawahnya kulit muda merah muda pucat
    z0 = derau(rng, 2, 20, 4, 0.55)
    kelupas = sm(1.62, 1.80, z0)
    c = campur(c, (206, 160, 126), kelupas * 0.75)
    gulung = np.clip(kelupas - np.roll(kelupas, 5, 0), 0, 1)
    c = campur(c, (238, 233, 224), gs(gulung, 1.2) * 0.8)
    c = campur(c, (120, 102, 88), gs(np.roll(gulung, 7, 0), 1.5) * 0.55)
    t = t - 0.05 * kelupas + 0.16 * gs(gulung, 1.5)
    for _ in range(4):                                            # bekas dahan: lengan panjang menipis ke dua sisi, tengahnya kasar dan retak
        x, y, w = rng.random(), rng.random(), rng.uniform(0.07, 0.13)
        dx, dy = (X - x + 0.5) % 1 - 0.5, (Y - y + 0.5) % 1 - 0.5
        u = np.abs(dx) / w
        tebal = w * (0.030 + 0.16 * np.clip(1 - u, 0, 1) ** 1.6)
        z = sm(1.15, 0.35, np.abs(dy - dx * dx / w * 0.45 - 0.02 * w) / tebal + 0.16 * derau(rng, 30, 46, 3)) * sm(1.05, 0.80, u + 0.05 * n)
        c = campur(c, (40, 36, 33), z * 0.95)
        c = campur(c, (150, 143, 134), sm(1.9, 0.7, np.hypot(dx / w, dy / (w * 0.5))) * (1 - z) * 0.35)
        t = t + 0.10 * z * (1 + 0.5 * derau(rng, 46, 46, 2))
    return hasil(np.clip(t, 0, 1), c, 0.016, 0.60, 0.12, rng)


def aspen(rng):
    t = 0.60 + 0.030 * derau(rng, 5, 5, 4) + 0.010 * derau(rng, 60, 30, 3)
    c = np.broadcast_to(np.array([188, 187, 168.0]), (N, N, 3)).copy()
    c = campur(c, (158, 162, 132), sm(-0.4, 1.6, derau(rng, 2, 3, 4)) * 0.8)
    c = campur(c, (212, 208, 194), sm(0.4, 1.8, derau(rng, 4, 5, 5)) * 0.7)
    for i in range(90):
        x, y, w, h = rng.random(), rng.random(), rng.uniform(0.006, 0.035), rng.uniform(0.002, 0.005)
        dx, dy = (X - x + 0.5) % 1 - 0.5, (Y - y + 0.5) % 1 - 0.5
        z = np.exp(-((dx / w) ** 2 + (dy / h) ** 2))
        c, t = campur(c, (74, 68, 56), z * 0.7), t + 0.06 * z
    for _ in range(5):                                            # mata bekas dahan: lonjong kasar beralis tipis
        x, y, w = rng.random(), rng.random(), rng.uniform(0.028, 0.055)
        dx, dy = (X - x + 0.5) % 1 - 0.5, (Y - y + 0.5) % 1 - 0.5
        r = np.hypot(dx / w, dy / (w * 0.50)) + 0.16 * derau(rng, 30, 22, 4, 0.7)
        z = sm(1.05, 0.65, r)
        c = campur(c, (46, 42, 37), z * (0.55 + 0.45 * sm(0.25, 0.6, r)))
        t = t + 0.14 * z * (0.3 + 0.7 * np.clip(r, 0, 1))
        z = sm(1.0, 0.3, np.hypot(dx / (w * 2.0), (dy + w * 0.75 - dx ** 2 / w * 0.35) / (w * 0.13)) + 0.18 * derau(rng, 34, 20, 3))
        c, t = campur(c, (64, 58, 48), z * 0.65), t + 0.04 * z
    k = sm(1.3, 1.9, derau(rng, 3, 8, 4, 0.6))                    # pita kasar gelap mendatar
    c, t = campur(c, (96, 90, 74), k * 0.6), t + 0.06 * k * derau(rng, 40, 30, 3)
    return hasil(np.clip(t, 0, 1), c, 0.022, 0.70, 0.10, rng)


def beech(rng):
    t = 0.60 + 0.035 * derau(rng, 3, 5, 4) + 0.010 * derau(rng, 70, 70, 3)
    c = np.broadcast_to(np.array([148, 148, 141.0]), (N, N, 3)).copy()
    c = campur(c, (112, 113, 106), sm(-0.2, 1.5, derau(rng, 3, 4, 5, 0.7)) * 0.7)
    c = campur(c, (182, 184, 174), sm(0.7, 1.4, derau(rng, 5, 6, 5, 0.75)) * 0.7)
    for i in range(60):
        x, y, w, h = rng.random(), rng.random(), rng.uniform(0.01, 0.05), rng.uniform(0.0012, 0.003)
        dx, dy = (X - x + 0.5) % 1 - 0.5, (Y - y + 0.5) % 1 - 0.5
        z = np.exp(-((dx / w) ** 2 + (dy / h) ** 2))
        c, t = campur(c, (92, 92, 86), z * 0.45), t - 0.03 * z
    return hasil(np.clip(t, 0, 1), c, 0.016, 0.74, 0.8, rng)


def fir(rng):
    t = 0.55 + 0.05 * derau(rng, 6, 10, 4) + 0.012 * derau(rng, 60, 60, 3)
    c = np.broadcast_to(np.array([128, 124, 115.0]), (N, N, 3)).copy()
    c = campur(c, (98, 92, 82), sm(0.0, 1.6, derau(rng, 5, 7, 5)) * 0.7)
    for i in range(170):                                          # gelembung damar
        x, y, w = rng.random(), rng.random(), rng.uniform(0.005, 0.014)
        dx, dy = (X - x + 0.5) % 1 - 0.5, (Y - y + 0.5) % 1 - 0.5
        z = np.exp(-((dx / (w * 1.5)) ** 2 + (dy / w) ** 2) ** 1.5)
        c, t = campur(c, (146, 140, 126), z * 0.5), t + 0.16 * z
    e, no = retak(rng, 7, 6, 0.3)
    k = (1 - sm(0, 0.05, e)) * sm(0.0, 0.8, derau(rng, 3, 3, 3))
    c, t = campur(c, (72, 62, 52), k * 0.7), t - 0.2 * k
    return hasil(np.clip(t, 0, 1), c, 0.022, 0.78, 0.7, rng)


def ceri(rng):
    t = 0.60 + 0.03 * derau(rng, 4, 8, 4) + 0.012 * derau(rng, 14, 90, 3)
    c = np.broadcast_to(np.array([104, 84, 76.0]), (N, N, 3)).copy()
    c = campur(c, (138, 126, 118), sm(0.0, 1.6, derau(rng, 2, 6, 4)) * 0.6)
    for i in range(230):
        x, y, w, h = rng.random(), rng.random(), rng.uniform(0.010, 0.045), rng.uniform(0.0025, 0.0060)
        dx, dy = (X - x + 0.5) % 1 - 0.5, (Y - y + 0.5) % 1 - 0.5
        z = np.exp(-((dx / w) ** 4 + (dy / h) ** 2)) * (1 + 0.25 * derau(rng, 60, 60, 1) if i % 9 == 0 else 1)
        c, t = campur(c, (152, 122, 98), np.clip(z, 0, 1) * 0.75), t + 0.13 * z
    k = sm(1.4, 1.6, derau(rng, 3, 5, 4))
    c, t = campur(c, (66, 52, 46), k * 0.8), t - 0.12 * k + 0.05 * k * derau(rng, 30, 30, 2)
    return hasil(np.clip(t, 0, 1), c, 0.018, 0.55, 0.35, rng)


def bersisik(rng, nx, ny, warna, dalam, lumut, lapis=3, celah=0.26, gelap=1.0):
    """Sisik bertumpuk seperti keping (pinus, hemlock)."""
    t = np.zeros((N, N))
    e, no = retak(rng, nx, ny, 0.13, 0.95)
    e = np.maximum(e + 0.05 * derau(rng, 36, 24, 4, 0.75), 0)
    a = sm(0, celah, e)
    t += a * (0.45 + 0.15 * no)
    for k in range(1, lapis + 1):
        e2, n2 = retak(rng, int(nx * (1 + 0.8 * k)), int(ny * (1 + 0.9 * k)), 0.35, 0.95)
        t += a * 0.15 * (n2 > 0.45) * sm(0.0, 0.10, e2) / k ** 0.5
        if k == 1:
            nw = n2
    t += 0.03 * derau(rng, 40, 24, 4, 0.7) * a
    t = np.clip(mdr(t), 0, 1)
    c0, c1, c2 = warna
    c = np.broadcast_to(np.array(c0, float), (N, N, 3)).copy()
    c = campur(c, c1, sm(0.18 - 0.16 * (1 - gelap), 0.45, t))
    c = campur(c, c2, sm(0.55, 0.95, t) * (0.4 + 0.6 * nw))
    c = c * (0.86 + 0.28 * nw[..., None])
    return hasil(t, c, dalam, 0.90, lumut, rng)


def main(keluar):
    from PIL import Image
    Rg = np.random.default_rng
    L = [
        berbilah(Rg(1), 13, 3, 0.34, 0.35, ((70, 60, 50), (118, 107, 93), (158, 150, 137)), 0.28, 0.030, 0.9, 0.22, 0.70),            # oak: balok pendek kelabu muda
        berbilah(Rg(2), 11, 2, 0.42, 0.75, ((62, 51, 42), (102, 90, 76), (138, 128, 113)), 0.26, 0.034, 0.7, 0.22, 0.20),              # elm: alur bersilang
        berbilah(Rg(3), 7, 2, 0.15, 0.20, ((58, 51, 45), (108, 100, 91), (144, 136, 124)), 0.24, 0.028, 0.9, 0.28, 0.35, datar=0.4),   # maple: lempeng panjang
        birch(Rg(4)), aspen(Rg(5)), beech(Rg(6)),
        berbilah(Rg(7), 15, 3, 0.45, 1.00, ((74, 66, 55), (117, 109, 95), (152, 146, 131)), 0.14, 0.028, 0.6, 0.14),                  # ash: jala belah ketupat rapat
        berbilah(Rg(8), 11, 2, 0.46, 0.90, ((44, 37, 32), (76, 68, 59), (112, 104, 94)), 0.20, 0.038, 0.5, 0.18, 0.15),                # walnut: gelap, alur dalam
        berbilah(Rg(9), 6, 1, 0.12, 0.25, ((54, 48, 42), (112, 106, 96), (150, 144, 133)), 0.40, 0.040, 0.6, 0.36, 0.30, datar=0.2),   # hickory: keping panjang terangkat
        berbilah(Rg(10), 8, 2, 0.60, 0.95, ((52, 42, 32), (98, 86, 68), (136, 125, 104)), 0.26, 0.046, 0.4, 0.28),                     # locust: tali berkelok
        berbilah(Rg(11), 6, 2, 0.12, 0.30, ((46, 41, 37), (88, 80, 72), (118, 109, 99)), 0.26, 0.024, 0.5, 0.16, 0.45, datar=0.5),     # honeylocust: lempeng bertepi
        bersisik(Rg(12), 9, 2, ((74, 54, 43), (126, 93, 72), (168, 134, 108)), 0.034, 0.15, 4, 0.17, 0.5),                                           # pinus: keping merah bata
        bersisik(Rg(13), 11, 5, ((58, 45, 37), (100, 81, 65), (131, 114, 97)), 0.028, 0.6, 2),                                         # hemlock
        fir(Rg(14)),
        berbilah(Rg(15), 30, 1, 0.42, 0.45, ((78, 58, 46), (126, 103, 83), (163, 148, 131)), 0.34, 0.018, 0.3, 0.50),                  # aras: serat panjang
        ceri(Rg(16)),
    ]
    A, B = np.zeros((4 * N, 4 * N, 3), np.uint8), np.zeros((4 * N, 4 * N, 4), np.uint8)
    for i, (a, b) in enumerate(L):
        r, c = divmod(i, 4)
        A[r * N:(r + 1) * N, c * N:(c + 1) * N], B[r * N:(r + 1) * N, c * N:(c + 1) * N] = a, b
    Image.fromarray(A).save(os.path.join(keluar, "T_Kulit_Warna.png"))
    Image.fromarray(B).save(os.path.join(keluar, "T_Kulit_Rinci.png"))


if __name__ == "__main__":
    main(sys.argv[1])
