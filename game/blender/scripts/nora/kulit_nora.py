"""Kulit wajah Nora: atlas 2048 (sekitar 0,15 mm per piksel di wajah). Koordinat lukisan memakai satuan atlas kepala warga kota (0..1024): X ke bawah wajah,
A = jarak ke samping dari garis tengah. Keluar: warna + topeng tembus cahaya, normal singgung + kasar, dan peta kerut ekspresi."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'orang'))
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from alat import derau, raster

HR = 2; S = 1024; N = S * HR; TENGAH = 529.0
yy, xx = (np.mgrid[0:N, 0:N].astype(np.float32) + 0.5) / HR; X = xx; A = np.abs(yy - TENGAH); SG = np.sign(yy - TENGAH)
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2
bul = lambda x, a, rx, ra: np.exp(-((X - x) / rx) ** 2 - ((A - a) / ra) ** 2)
gr = lambda d, w: np.exp(-(d / w) ** 2)
ka = lambda k: k[..., None]
MERAH = np.array([1.00, 0.72, 0.66]); COKLAT = np.array([0.80, 0.66, 0.54]); UNGU = np.array([0.88, 0.80, 0.90]); PUCAT = np.array([1.06, 1.05, 1.02])
DASAR = hexa('deb4a1')


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def sel(uk, bibit):
    """Jarak ke titik sel terdekat (satuan atlas) dan nilai acak sel: letak pori dan bintik."""
    r = np.random.default_rng(bibit); n = int(S / uk) + 3; J = r.random((n, n, 3)).astype(np.float32); cx = np.floor(xx / uk).astype(int); cy = np.floor(yy / uk).astype(int); m = np.full((N, N), 1e9, np.float32); v = np.zeros((N, N), np.float32)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            a = np.clip(cy + i, 0, n - 1); b = np.clip(cx + j, 0, n - 1); q = J[a, b]; d = np.hypot((cx + j + 0.1 + 0.8 * q[..., 0]) * uk - xx, (cy + i + 0.1 + 0.8 * q[..., 1]) * uk - yy); k = d < m; m = np.where(k, d, m); v = np.where(k, q[..., 2], v)
    return m, v


def helai2(L, tebal=1.0, lebih=2):
    """Lukis helai meruncing: daftar (titik (x, y) satuan atlas, kuat)."""
    k = HR * lebih; g = Image.new('L', (S * k, S * k), 0); d = ImageDraw.Draw(g)
    for P, q in L:
        n = len(P) - 1
        for i in range(n):
            w = tebal * k * (1.0 - 0.75 * i / n); d.line([P[i][0] * k, P[i][1] * k, P[i + 1][0] * k, P[i + 1][1] * k], fill=int(255 * min(q * (0.55 + 0.45 * min(w, 1.0)), 1) * (1 - 0.35 * i / n)), width=max(1, int(round(w))))
    return np.asarray(g.resize((N, N), Image.BOX), dtype=np.float32) / 255


def helai(x, a, sg, arah, pj, lk, n=6):
    P = [(x, TENGAH + sg * a)]; t = arah
    for i in range(n):
        x += np.cos(t) * pj / n; a += np.sin(t) * pj / n; t += lk / n; P.append((x, TENGAH + sg * a))
    return P


def alis():
    """Alis rapi tetapi alami: pangkal tegak dan jarang, badan rebah berlapis atas-bawah, ujung meruncing. Alis kiri terbelah tipis oleh bekas luka."""
    r = np.random.default_rng(28); ac = np.array([42, 56, 78, 98, 118, 138]); c = np.array([523, 520.5, 516.5, 514, 515.5, 522]); hb = np.array([2.4, 4.2, 4.6, 3.9, 2.7, 0.8]); L = []
    for sg in (-1, 1):
        for i in range(760):
            a = 39 + 92 * r.random() ** 0.85; u = r.uniform(-1, 1); u = np.sign(u) * abs(u) ** 0.8; x = np.interp(a, ac, c) + u * np.interp(a, ac, hb); t = np.interp(a, [39, 50, 70, 98, 130], [3.05, 2.55, 2.0, 1.62, 1.12]) - 0.42 * u * np.interp(a, [40, 60], [0.3, 1]) + r.normal(0, 0.10)
            if sg == 1 and abs((a - 97) - 0.55 * (x - 512)) < 1.7:          # bekas luka
                continue
            L.append((helai(x, a, sg, t, r.uniform(9, 16) * np.interp(a, [39, 70, 134], [0.75, 1.05, 0.6]), -0.42 * r.random()), r.uniform(0.40, 0.90) * np.interp(a, [38, 62], [0.35, 1])))
    pd = ss(1.35, 0.35, np.abs(X - np.interp(A, ac, c)) / np.interp(A, ac, hb)) * ss(40, 66, A) * ss(138, 118, A); return helai2(L, 0.62), pd


def bibir():
    """Topeng bibir atas dan bawah."""
    t = np.clip(A / 51, 0, 1); q = np.sqrt(np.clip(1 - t ** 1.9, 0, 1)); at = 781 - (38 - 3.5 * gr(A, 6) + 2.0 * gr(A - 13, 8)) * q; bw = 783 + 33.5 * np.sqrt(np.clip(1 - t ** 2.4, 0, 1)); m = A < 51
    return ss(-3.2, 3.2, X - at) * ss(3, -1, X - 782) * m, ss(3.4, -4.4, X - bw) * ss(-1, 3, X - 782) * m


def lukis(uv, f, V, Nr, Tg, ao, garis_rambut):
    """uv (atlas), f segitiga, V titik, Nr normal, Tg singgung, ao per titik. garis_rambut(P) > 0 di dalam batas rambut."""
    r = np.random.default_rng(1998); o, isi = raster(uv, f, np.hstack([V, Nr, ao[:, None]]).astype(np.float32), N, N); ada = isi > 0; P = o[..., :3].astype(np.float64); peneduh = np.clip(o[..., 6], 0, 1)
    d3 = lambda s, k=2, g=0.0: (derau(P, s, k, g) - 0.5).astype(np.float32); w = np.ones((N, N, 3), np.float32) * DASAR
    # ---------- darah, pigmen, dan pembuluh ----------
    pipi = bul(664, 122, 50, 48); hid = bul(690, 0, 20, 27) + 0.7 * bul(700, 32, 15, 12); tl = bul(600, 345, 95, 62); lid = bul(558, 82, 15, 34); bwm = bul(604, 78, 11, 30); dagu = bul(872, 0, 28, 40); dahi = bul(430, 0, 80, 150); kum = bul(745, 0, 18, 40)
    pipi = bul(655, 138, 44, 52); m = 0.40 * pipi + 0.26 * hid + 0.55 * tl + 0.10 * lid + 0.05 * bwm + 0.16 * dagu - 0.15 * dahi + 0.05 * kum + 0.34 * d3(0.020) + 0.28 * d3(0.0062, 2, 3.1) + 0.22 * d3(0.0021, 2, 8.7) + 0.02
    c = 0.38 * lid + 0.06 * bwm + 0.45 * gr(X - 553, 7) * ss(56, 66, A) * ss(122, 104, A) + 0.42 * d3(0.016, 2, 5.5) + 0.30 * d3(0.0045, 2, 9.5) + 0.12 * bul(560, 170, 200, 60) + 0.04; w = w * MERAH ** ka(m) * COKLAT ** ka(c) * UNGU ** ka(0.25 * bwm + 0.10 * lid) * PUCAT ** ka(0.6 * bul(600, 118, 26, 30) + 0.5 * bul(800, 80, 40, 30))
    ur = np.abs(np.sin(11 * derau(P, 0.030, 2, 1.7) + 6 * derau(P, 0.012, 1, 2.2))); w = w * (1 - 0.055 * ka(ss(0.10, 0.0, ur) * (bul(520, 215, 90, 40) + 0.6 * bul(575, 80, 30, 45))) * np.array([1.0, 0.45, 0.15]))
    for uk, bb, kuat, jr in ((8.0, 21, 0.30, 1.7), (13.0, 22, 0.42, 2.1), (5.0, 23, 0.22, 1.1)):                     # bintik matahari halus di hidung dan tulang pipi
        d, v = sel(uk, bb); t = ss(jr, jr * 0.30, d + 1.4 * d3(0.0016, 1)) * (v > 0.52) * (0.4 + 0.6 * v); w = w * COKLAT ** ka(kuat * t * (bul(652, 62, 46, 85) + 0.40 * bul(628, 0, 40, 40) + 0.20 * bul(450, 0, 80, 140)))
    for x0, a0, jr in ((741, 86, 1.5), (905, 118, 1.6)):                           # tahi lalat
        t = ss(jr, jr * 0.45, np.hypot(X - x0, yy - TENGAH - a0)); w = w * COKLAT ** ka(4.2 * t)
    # ---------- tinggi permukaan (mm) ----------
    zona = np.clip(0.95 * bul(682, 0, 38, 46) + 0.85 * bul(678, 72, 55, 40) + 0.50 * bul(440, 0, 90, 130) + 0.60 * dagu + 0.24, 0, 1.0); d1, v1 = sel(3.1, 31); d2, v2 = sel(4.6, 32); pori = gr(d1, 0.62) * (0.35 + 0.65 * v1) + 0.9 * gr(d2, 0.80) * (v2 > 0.45)
    h = -0.036 * pori * zona; w = w * (1 - 0.07 * ka(pori * zona)); d4, v4 = sel(2.0, 33); retak = nd.gaussian_filter(r.random((N, N)).astype(np.float32), 1.3) - 0.5; h += 0.055 * retak * (0.6 + 0.6 * zona) + 0.05 * d3(0.0030, 2, 2.2) + 0.010 * (d4 - 1.0)
    cf = np.arctan2(X - 578, A - 104); rf = np.hypot(X - 578, A - 104); halus_ = sum(gr(X - (596 + 5.5 * j + 5 * np.cos((A - 80) / 30)), 0.9) for j in range(3)) * ss(55, 65, A) * ss(122, 95, A); lp = gr(A - np.interp(X, [688, 715, 745, 775, 800], [44, 54, 63, 70, 72]), 5.0) * ss(684, 700, X) * ss(805, 770, X)
    ker = 0.05 * halus_ + 0.10 * lp; h -= ker; w = w * MERAH ** ka(0.5 * np.clip(ker, 0, 1))
    luka = gr((A - 97) - 0.55 * (X - 512), 1.5) * ss(494, 500, X) * ss(532, 524, X) * (SG > 0); w = w * (1 - 0.35 * ka(luka)) + np.array([0.70, 0.47, 0.40]) * 0.35 * ka(luka); h += 0.05 * luka      # bekas luka di alis kiri
    # ---------- bibir ----------
    ba, bb = bibir(); mb = np.maximum(ba, bb); lb = hexa('bb5660'); al1 = np.sin(yy * 1.35 + 7 * derau(P, 0.004, 2, 4.0)) * 0.5 + 0.5; al2 = np.sin(yy * 2.9 + 9 * derau(P, 0.0025, 2, 6.0)) * 0.5 + 0.5; lk = np.clip(0.65 * al1 ** 3 + 0.45 * al2 ** 4, 0, 1) * (0.4 + 0.6 * derau(P, 0.003, 1, 1.7))
    lw = lb * (0.92 + 0.16 * bb - 0.12 * ba + 0.30 * d3(0.003, 2, 6.0))[..., None] * (1 - 0.24 * ka(lk)); w = w * (1 - ka(0.86 * mb)) + lw * ka(0.86 * mb); h += mb * (0.06 - 0.13 * lk) + 0.10 * gr(X - (751 + 0.1 * A), 3.5) * ss(38, 15, A)
    sela_ = gr(X - 782, 2.2) * ss(51, 45, A); w = w * (1 - 0.70 * ka(sela_)); w = w * (1 + 0.09 * ka(gr(X - (750 + 0.1 * A), 3) * ss(34, 15, A)))
    # ---------- tepi mata, lubang hidung ----------
    lub = bul(694, 23, 8.0, 9.0); w = w * (1 - 0.72 * ka(np.clip(lub * 1.3, 0, 1))); sud = ss(57, 65, A) * ss(108, 100, A); at_ = gr(X - (571 - 2.5 * np.sin((A - 62) / 40 * np.pi)), 2.6) * sud; bw_ = gr(X - 587, 2.6) * sud
    at2 = 1.15 * gr(X - (567.5 - 3.6 * np.sin((A - 62) / 40 * np.pi)), 4.2) * ss(60, 74, A) * ss(117, 108, A); w = w * (1 - 0.93 * ka(np.clip(np.maximum(at_, at2), 0, 1))) * MERAH ** ka(0.5 * bw_ + 1.2 * bul(577, 60, 7, 5)) * (1 - 0.12 * ka(bw_))
    rg = 0.47 - 0.085 * hid - 0.055 * dahi - 0.05 * dagu + 0.04 * pipi + 0.10 * d3(0.010, 2, 1.1) + 0.10 * d3(0.0025, 2, 4.1) + 0.10 * pori * zona; rg = rg * (1 - mb) + (0.27 + 0.16 * lk) * mb; rg = rg - 0.24 * np.clip(bw_, 0, 1); tembus = np.ones((N, N), np.float32) * (1 - 0.35 * mb)
    # ---------- alis dan bulu tepi rambut ----------
    ram = hexa('33241b'); g, pd = alis(); ab = np.clip(1.10 * g + 0.34 * pd, 0, 0.90); w = w * (1 - ka(ab)) + ram * ka(ab); h += 0.05 * g; rg = rg + 0.12 * ab; tembus *= 1 - ab
    gk = garis_rambut(P.reshape(-1, 3)).reshape(N, N) * ada - 1.0 * ~ada; gk = gk + 0.075 * d3(0.012, 2, 3.3) + 0.030 * d3(0.004, 2, 1.3); R = ss(-0.030, 0.170, gk); ii = np.flatnonzero((R > 0.03) & (R < 0.98)); L = []
    q = r.choice(ii, 15000, p=(R.ravel()[ii] ** 1.3 + 0.012) / (R.ravel()[ii] ** 1.3 + 0.012).sum()); x0 = (q % N) / HR; y0 = (q // N) / HR
    for i in range(len(q)):
        a = abs(y0[i] - TENGAH); L.append((helai(x0[i], a, np.sign(y0[i] - TENGAH), np.pi - np.interp(a, [0, 150, 260, 330], [0.1, 0.8, 1.7, 2.2]) + r.normal(0, 0.25), r.uniform(7, 17), r.normal(0, 0.35), 4), r.uniform(0.15, 0.62)))
    g = helai2(L, 0.42); kr = np.clip(0.72 * g + 0.97 * ss(0.12, 0.85, R), 0, 0.97); w = w * (1 - ka(kr)) + hexa('20150f') * ka(kr); rg = rg + 0.15 * kr; tembus *= 1 - 0.8 * kr
    pn = np.clip(peneduh * 1.08, 0, 1); w = w * np.stack([pn ** 0.55, pn ** 0.80, pn ** 0.88], -1)
    # ---------- kerut ekspresi (tinggi terpisah): R senyum, G alis naik, B alis turun ----------
    kk = sum(gr((cf - t) * rf, 1.8) * k for t, k in ((-0.80, 0.7), (-0.42, 1.0), (-0.06, 1.0), (0.34, 0.9), (0.72, 0.6))) * ss(5, 14, rf) * ss(58, 22, rf) * (A > 104); y1 = 12 * np.sin(A * 0.030 + 0.6)
    ks = 0.22 * kk + 0.38 * lp + 0.20 * gr(A - np.interp(X, [745, 800], [72, 84]), 3.0) * ss(742, 756, X) * ss(812, 795, X) + 0.16 * halus_; kn = 0.22 * sum(gr(X - (q0 + y1 * z + 4 * np.sin(yy * 0.05 + q0)), 3.0) * z2 for q0, z, z2 in ((398, 0.6, 0.6), (428, 0.5, 1.0), (456, 0.4, 0.9), (482, 0.25, 0.5))) * ss(150, 95, A)
    kt = 0.32 * gr(A - 19 - 0.06 * (X - 520), 2.6) * ss(488, 505, X) * ss(552, 532, X) + 0.16 * gr(X - 566, 2.6) * ss(26, 14, A)
    px = np.maximum(np.linalg.norm(np.gradient(P, axis=1), axis=2), 4e-5); py = np.maximum(np.linalg.norm(np.gradient(P, axis=0), axis=2), 4e-5); batas = nd.binary_erosion(ada, iterations=3)
    def norm_(q, hal=0.6):
        q = nd.gaussian_filter(q.astype(np.float32), hal) * 1e-3; a = np.clip(-np.gradient(q, axis=1) / px, -1.2, 1.2) * batas; b = np.clip(np.gradient(q, axis=0) / py, -1.2, 1.2) * batas; l = np.sqrt(a * a + b * b + 1); return a / l, b / l
    i = nd.distance_transform_edt(~ada, return_distances=False, return_indices=True); isi_ = lambda a: a[i[0], i[1]]; nx, ny = norm_(h); s1 = norm_(-ks, 1.0); s2 = norm_(-kn, 1.0); s3 = norm_(-kt, 1.0)
    return dict(warna=isi_(np.clip(w, 0, 1)), tembus=isi_(np.clip(tembus, 0, 1)), nx=isi_(nx), ny=isi_(ny), kasar=isi_(np.clip(rg, 0.12, 1)), senyum=(isi_(s1[0]), isi_(s1[1])), naik=(isi_(s2[0]), isi_(s2[1])), turun=(isi_(s3[0]), isi_(s3[1])), ada=ada)


def simpan(D, p):
    u8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype('uint8'); Image.fromarray(np.dstack([u8(D['warna'] ** (1 / 2.2)), u8(0.12 + 0.88 * D['tembus'])]), 'RGBA').save(p + '_warna.png')
    Image.fromarray(np.dstack([u8(D['nx'] * 0.5 + 0.5), u8(D['ny'] * 0.5 + 0.5), u8(D['kasar'])])).save(p + '_normal.png'); k = lambda a: Image.fromarray(u8(a * 0.5 + 0.5)).resize((N // 2, N // 2), Image.BOX)
    Image.merge('RGBA', [k(D['senyum'][0]), k(D['senyum'][1]), k(D['naik'][0] + D['turun'][0]), k(D['naik'][1] + D['turun'][1])]).save(p + '_kerut.png')
