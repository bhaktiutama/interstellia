"""Tekstur panel lambung 16 m x 16 m, 2048 piksel, menyambung di semua sisi: sambungan, tutup akses, kisi, baut, noda.
T_Lambung_N.png (normal), T_Lambung_M.png (R alur/AO, G kasar, B beda warna panel, A noda goresan)."""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter
rn = np.random.default_rng(71); N = 2048; S = 16.0; px = S / N
H = np.zeros((N, N), 'f4'); AO = np.ones((N, N), 'f4'); K = np.full((N, N), .5, 'f4'); T = np.full((N, N), .5, 'f4')
def bagi(x0, y0, x1, y1, d, out):
    w, h = x1 - x0, y1 - y0
    if d == 0 or (max(w, h) < 3.2 and rn.random() < .5) or max(w, h) < 1.3: out.append((x0, y0, x1, y1)); return
    f = rn.choice([.25, .33, .5, .5, .5, .67, .75])
    if w > h * rn.uniform(.8, 1.3): m = round((x0 + w * f) * 8) / 8; bagi(x0, y0, m, y1, d - 1, out); bagi(m, y0, x1, y1, d - 1, out)
    else: m = round((y0 + h * f) * 8) / 8; bagi(x0, y0, x1, m, d - 1, out); bagi(x0, m, x1, y1, d - 1, out)
P = []; 
for i in range(2):
    for j in range(2): bagi(i * 8, j * 8, i * 8 + 8, j * 8 + 8, 5, P)
g = lambda v: int(round(v / px))
def isi(a, x0, y0, x1, y1, v, tambah=False):
    s = np.s_[max(g(y0), 0):g(y1), max(g(x0), 0):g(x1)]
    if tambah: a[s] += v
    else: a[s] = v
al = .016
for (x0, y0, x1, y1) in P:
    w, h = x1 - x0, y1 - y0; q = rn.random()
    isi(H, x0, y0, x1, y1, -.02); isi(AO, x0, y0, x1, y1, .25)
    t = rn.choice([0, .004, .008, .014]); isi(H, x0 + al, y0 + al, x1 - al, y1 - al, t); isi(AO, x0 + al, y0 + al, x1 - al, y1 - al, 1)
    isi(K, x0, y0, x1, y1, .5 + rn.uniform(-.12, .12)); isi(T, x0, y0, x1, y1, np.clip(rn.normal(.5, .16), .1, .95))
    if min(w, h) < .7: continue
    n = max(2, int(w / .22)); r = .011                                 # baut di tepi panel
    for yy in (y0 + .06, y1 - .06):
        for x in np.linspace(x0 + .07, x1 - .07, n): isi(H, x - r, yy - r, x + r, yy + r, t + .006)
    n = max(2, int(h / .22))
    for xx in (x0 + .06, x1 - .06):
        for y in np.linspace(y0 + .07, y1 - .07, n): isi(H, xx - r, y - r, xx + r, y + r, t + .006)
    a = (x0 + .16, y0 + .16, x1 - .16, y1 - .16)
    if q < .14 and w > 1:                                              # kisi pembuang panas
        isi(H, *a, t - .03); isi(AO, *a, .5); y = a[1] + .03
        while y < a[3] - .05: isi(H, a[0] + .03, y, a[2] - .03, y + .05, t + .004); isi(AO, a[0] + .03, y, a[2] - .03, y + .05, 1); y += .1
    elif q < .34 and min(w, h) > .9:                                   # tutup akses
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; s = min(w, h) * rn.uniform(.22, .33)
        isi(H, cx - s, cy - s, cx + s, cy + s, t - .014); isi(AO, cx - s, cy - s, cx + s, cy + s, .4); isi(H, cx - s + .014, cy - s + .014, cx + s - .014, cy + s - .014, t + .003); isi(AO, cx - s + .014, cy - s + .014, cx + s - .014, cy + s - .014, 1)
        isi(T, cx - s, cy - s, cx + s, cy + s, rn.uniform(.25, .75))
        for sx in (-1, 1): isi(H, cx + sx * s * .7 - .03, cy - .07, cx + sx * s * .7 + .03, cy + .07, t + .02)
    elif q < .46:                                                      # rusuk penguat
        nr = rn.integers(2, 5)
        for k in range(nr):
            if w > h: x = a[0] + (a[2] - a[0]) * (k + .5) / nr; isi(H, x - .035, a[1], x + .035, a[3], t + .025)
            else: y = a[1] + (a[3] - a[1]) * (k + .5) / nr; isi(H, a[0], y - .035, a[2], y + .035, t + .025)
    elif q < .54:                                                      # saluran kabel
        y = a[1] + (a[3] - a[1]) * rn.random(); isi(H, x0 + .1, y, x1 - .1, y + .05, t + .03); isi(H, x0 + .1, y + .08, x1 - .1, y + .11, t + .02); isi(K, x0 + .1, y, x1 - .1, y + .11, .3)
def derau(sg, b=1): z = gaussian_filter(rn.normal(size=(N, N)).astype('f4'), sg, mode='wrap'); return z / z.std() * b
Hh = gaussian_filter(H, .8, mode='wrap') + derau(40, .0016) + derau(6, .00025)
gx = (np.roll(Hh, -1, 1) - np.roll(Hh, 1, 1)) / (2 * px); gy = (np.roll(Hh, -1, 0) - np.roll(Hh, 1, 0)) / (2 * px)
k = 1.0; n = np.stack([-gx * k, gy * k, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
ao = np.clip(gaussian_filter(AO, 1.2, mode='wrap') * .6 + gaussian_filter(AO, 7, mode='wrap') * .4, 0, 1)
noda = np.clip(.5 + derau(3, .1) + derau(30, .12) + gaussian_filter(rn.normal(size=(N, N)).astype('f4'), (60, 1.4), mode='wrap') * 9 * .35, 0, 1)
kasar = np.clip(K + derau(12, .05) + (1 - ao) * .3, 0, 1)
G = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../godot/assets/luar'))
Image.fromarray(((n * .5 + .5) * 255).astype('u1')).save(G + '/T_Lambung_N.png')
Image.fromarray((np.stack([ao, kasar, gaussian_filter(T, .7, mode='wrap'), noda], -1) * 255).astype('u1')).save(G + '/T_Lambung_M.png')
Image.fromarray((np.stack([ao * (.6 + .4 * T)] * 3, -1) * 255).astype('u1')).resize((900, 900)).save('/tmp/lam.jpg')
