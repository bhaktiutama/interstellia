"""Profil cincin dan pita lintang Saturnus: python saturnus.py <folder aset>. Data radius dan kedalaman optik dari lembar fakta NASA, rumus sama dengan versi web.
T_Cincin.png 4096 x 2 (RGB = warna kali albedo, A = akar(tau / 2,5)); T_Pita.png 1024 x 2 (warna linear, akar)."""
import sys
import numpy as np
from PIL import Image

sm = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
def h1(i):
    x = np.sin(i * 127.1 + 311.7) * 43758.5453
    return x - np.floor(x)
def n1(x):
    i = np.floor(x); f = x - i; u = f * f * (3 - 2 * f)
    return h1(i) * (1 - u) + h1(i + 1) * u
fbm = lambda x: 0.5 * n1(x) + 0.3 * n1(x * 2.7 + 13) + 0.2 * n1(x * 7.3 + 71)
N = 4096
r = 66.9 + (np.arange(N) + 0.5) / N * (141.0 - 66.9)
tau, alb, c = np.zeros(N), np.full(N, 0.3), np.tile([0.8, 0.75, 0.7], (N, 1))
def isi(m, t, a, w):
    tau[m], alb[m], c[m] = t[m], a[m], w
C = (r >= 74.658) & (r < 91.975)
t = 0.05 + 0.09 * fbm(r * 9) + np.where(fbm(r * 1.3 + 5) > 0.68, 0.2, 0)
t = np.where(np.abs(r - 77.871) < 0.025, 0.35, t)
t = np.where((r > 87.34) & (r < 87.61), np.where(np.abs(r - 87.491) < 0.03, 0.35, 0.005), t)
isi(C, t, 0.16 + 0.12 * fbm(r * 3), [0.78, 0.72, 0.66])
B = (r >= 91.975) & (r < 117.507)
x = (r - 91.975) / (117.507 - 91.975)
isi(B, np.clip(np.where(x < 0.27, 0.8 + 0.7 * x / 0.27, np.where(x < 0.72, 2.5, 1.8)) * (0.72 + 0.56 * fbm(r * 14)), 0.4, 2.5), 0.42 + 0.16 * fbm(r * 5 + 2), [1.0, 0.9, 0.76])
D = (r >= 117.507) & (r < 122.34)
isi(D, np.where(r < 117.8, 0.004, 0.06 + 0.1 * fbm(r * 20)), np.full(N, 0.22), [0.74, 0.7, 0.66])
A = (r >= 122.34) & (r < 136.78)
x = (r - 122.34) / (136.78 - 122.34)
t = np.clip((1.0 - 0.45 * x) * (0.85 + 0.3 * fbm(r * 12)), 0.4, 1.0)
t = np.where(((r > 133.41) & (r < 133.735)) | ((r > 136.487) & (r < 136.529)), 0.01, t)
isi(A, t, 0.47 + 0.08 * fbm(r * 4), [0.96, 0.88, 0.78])
F = np.abs(r - 139.826) < 0.25
isi(F, 0.1 * np.exp(-((r - 139.826) / 0.08) ** 2), np.full(N, 0.6), [0.95, 0.92, 0.88])
q = np.concatenate([np.clip(c * np.minimum(1, alb * 1.7)[:, None], 0, 1), np.sqrt(np.minimum(1, tau / 2.5))[:, None]], 1)
Image.fromarray(np.repeat(np.round(q * 255).astype(np.uint8)[None], 2, 0), "RGBA").save(sys.argv[1] + "/T_Cincin.png")
P = [(-78, '9c8c6e'), (-62, 'b39a73'), (-52, 'c9ae80'), (-40, 'd6bf8e'), (-30, 'c4a372'), (-20, 'e0c996'), (-9, 'c8a676'), (9, 'ecdcb2'), (20, 'c9a878'), (30, 'e2cc98'), (40, 'c6a574'), (52, 'd5bd8c'), (62, 'b59d74'), (76, 'a3a192'), (91, '8e979b')]
W = np.array([[int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)] for _, h in P]) ** 2.2
lat = -90 + (np.arange(1024) + 0.5) / 1024 * 180
k = np.searchsorted([p[0] for p in P], lat, side='right')
b = W[k].copy()
for i in range(len(P) - 1):                                       # peralihan 2 derajat
    m = np.abs(lat - P[i][0]) < 2
    b[m] = W[i] + (W[i + 1] - W[i]) * sm(-2, 2, lat[m] - P[i][0])[:, None]
b *= (0.94 + 0.12 * fbm(lat * 1.9 + 40))[:, None]
Image.fromarray(np.repeat(np.round(np.sqrt(np.clip(b, 0, 1)) * 255).astype(np.uint8)[None], 2, 0), "RGB").save(sys.argv[1] + "/T_Pita.png")
