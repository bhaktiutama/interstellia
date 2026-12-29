"""Muka tokoh: atlas kepala sendiri 1024 piksel (sekitar 0,3 mm per piksel di wajah) dengan pori, kerut, alis dan janggut helai demi helai, bibir, dan bola mata.
   Tempat tiap bagian ditulis di piksel atlas: x ke bawah wajah (dahi ke dagu), a = jarak ke samping dari garis tengah. Letak itu sama untuk semua tokoh
   karena UV jaring dasar sama; bentuk tiap wajah datang dari target MakeHuman (K['muka'])."""
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from alat import *
from tubuh import *

S = 1024; TENGAH = 529.0; MATA_PX = (72, 490, 66)           # pusat dan jari-jari lukisan bola mata, di lekuk kosong atlas
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2
NADA = {'terang': 'dcae95', 'sedang': 'bd8765', 'sawo': '9a6847', 'gelap': '64402d', 'pekat': '432a1f'}
MERAH = np.array([1.00, 0.70, 0.64]); COKLAT = np.array([0.82, 0.70, 0.58]); BIRU = np.array([0.74, 0.80, 0.86])


# Raut tenang untuk semua tokoh: jaring dasar menunduk matanya dan cemberut mulutnya.
TENANG = {'expression/units/caucasian/eye-#-opened-up': 0.30, 'mouth/mouth-angles-up': 0.35, 'expression/units/caucasian/eyebrows-#-inner-up': 0.15}


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def warp(uv):
    """UV jaring dasar ke atlas kepala: sisi wajah dibesarkan, belakang kepala (tertutup rambut) dimampatkan."""
    d = uv[:, 1] - 0.4905; a = np.abs(d); w = np.where(a < 0.16, a * 2400, 384 + (a - 0.16) * 680); return np.stack([(uv[:, 0] - 0.6345) / 0.3605, 0.5 + np.sign(d) * w / S], 1)


yy, xx = np.mgrid[0:S, 0:S].astype(np.float64); X = xx; A = np.abs(yy - TENGAH); SG = np.sign(yy - TENGAH)
bul = lambda x, a, rx, ra: np.exp(-((X - x) / rx) ** 2 - ((A - a) / ra) ** 2)
gr = lambda d, w: np.exp(-(d / w) ** 2)


def bentuk_muka(V, K):
    """Tambahkan target wajah ke titik tubuh jadi (meter)."""
    V = V.copy()
    for n, w in K.items():
        for q in ([n.replace('@', 'l-'), n.replace('@', 'r-')] if '@' in n else [n.replace('#', 'left'), n.replace('#', 'right')] if '#' in n else [n]):
            i, d = target(q)
            if len(i):
                V[i] += d * w * 0.1
    return V


def sel(ukuran, bibit):
    """Jarak ke titik sel terdekat (piksel) dan nilai acak selnya: letak pori."""
    r = np.random.default_rng(bibit); n = int(S / ukuran) + 3; J = r.random((n, n, 3)); cx = np.floor(xx / ukuran).astype(int); cy = np.floor(yy / ukuran).astype(int); m = np.full((S, S), 1e9); v = np.zeros((S, S))
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            q = J[np.clip(cy + i, 0, n - 1), np.clip(cx + j, 0, n - 1)]; d = np.hypot((cx + j + 0.15 + 0.7 * q[..., 0]) * ukuran - xx, (cy + i + 0.15 + 0.7 * q[..., 1]) * ukuran - yy); k = d < m; m = np.where(k, d, m); v = np.where(k, q[..., 2], v)
    return m, v


def garisgaris(daftar, tebal=1.0):
    """Lukis helai: daftar (titik-titik (x, y) piksel, kuat 0..1). Dilukis 4x lalu dikecilkan supaya helai setipis rambut."""
    k = 4; g = Image.new('L', (S * k, S * k), 0); d = ImageDraw.Draw(g); w = max(1, int(round(k * tebal * 0.5)))
    for P, q in daftar:
        n = len(P) - 1
        for i in range(n):
            d.line([P[i][0] * k, P[i][1] * k, P[i + 1][0] * k, P[i + 1][1] * k], fill=int(255 * q * (1 - 0.55 * i / n)), width=w if i < n * 0.6 else max(1, w - 1))
    return np.asarray(g.resize((S, S), Image.BOX), dtype=np.float64) / 255


def helai(x, a, sg, arah, pj, lengkung, n=5):
    """Satu helai dari akar (x, a) di sisi sg; arah dalam radian (0 = ke bawah wajah, pi/2 = ke samping luar)."""
    P = [(x, TENGAH + sg * a)]; t = arah
    for i in range(n):
        x += np.cos(t) * pj / n; a += np.sin(t) * pj / n; t += lengkung / n; P.append((x, TENGAH + sg * a))
    return P


def alis(K, r):
    """Lengkung alis: pangkal tegak ke atas, tengah rebah ke luar, ujung menurun."""
    k = K.get('alis', 1.0); pr = K['tubuh']['jk'] < 0.5; ac = np.array([44, 60, 80, 98, 114, 128]); c = np.array([531, 526, 520.5, 517, 521, 529]) - (4 if pr else 0) - 6 * K.get('alis_naik', 0); hb = np.array([5.5, 8.5, 8.0, 6.2, 4.0, 1.2]) * (0.20 + 0.80 * k); out = []; pd = np.zeros((S, S))
    pd = ss(1.25, 0.55, np.abs(X - np.interp(A, ac, c)) / np.interp(A, ac, hb)) * ss(40, 50, A) * ss(131, 116, A)
    for sg in (-1, 1):
        for _ in range(int(430 * (0.25 + 0.75 * k))):
            a = 44 + 80 * r.random() ** 0.9; u = r.uniform(-1, 1) * (0.6 + 0.4 * r.random()); x = np.interp(a, ac, c) + u * np.interp(a, ac, hb); t = np.interp(a, [44, 54, 74, 100, 128], [2.95, 2.35, 1.85, 1.55, 1.05]) - 0.38 * u + r.normal(0, 0.13); out.append((helai(x, a, sg, t, r.uniform(13, 25) * np.interp(a, [44, 70, 128], [0.8, 1.05, 0.7]), -0.45 * r.random()), r.uniform(0.55, 1.0)))
    return out, pd


def rapat_janggut():
    """Tempat tumbuh janggut 0..1: kumis, dagu, rahang, dan cambang."""
    at = np.interp(A, [0, 40, 60, 75, 120, 180, 235, 262, 285], [812, 812, 806, 790, 776, 742, 690, 560, 545]); bw = np.interp(A, [0, 60, 120, 180, 240, 285], [925, 915, 890, 850, 775, 740]); at = at + 16 * (nd.gaussian_filter(np.random.default_rng(3).random((S, S)), 5) - 0.5) * 8; d = ss(-24, 26, X - at) * ss(14, -14, X - bw) * ss(300, 278, A) * (1 - 0.45 * ss(225, 265, A))
    kumis = ss(722, 732, X) * ss(766, 752, X - 0.05 * A) * ss(66, 48, A) * (1 - 0.6 * bul(735, 0, 14, 5)); kait = gr(A - 62, 11) * ss(745, 760, X) * ss(830, 800, X); d = np.maximum(np.maximum(d, kumis), kait); d *= 1 - 0.85 * bul(838, 40, 14, 18); return np.clip(d, 0, 1)


def bibir():
    """Topeng bibir atas dan bawah (0..1) dan garis tengah."""
    t = np.clip(A / 50, 0, 1); q = np.sqrt(np.clip(1 - t ** 1.9, 0, 1)); at = 781 - (27 - 4.5 * gr(A, 7) + 2.5 * gr(A - 13, 8)) * q; bw = 783 + 36 * np.sqrt(np.clip(1 - t ** 2.4, 0, 1)); m = A < 50
    return ss(-3.5, 3.0, X - at) * ss(3, -1, X - 782) * m, ss(3.5, -4.0, X - bw) * ss(-1, 3, X - 782) * m


def lukis_mata(K, C, NM, RG, AL, ada):
    cx, cy, R = MATA_PX; r = np.random.default_rng(11); qx = (xx - cx) / R; qy = (yy - cy) / R; q = np.hypot(qx, qy); th = np.arctan2(qy, qx); m = q < 1.0; ir = hexa(K.get('mata', '3a2416')); ri = 0.47
    putih = np.array([0.50, 0.455, 0.42]) * (1 - 0.30 * ss(0.55, 1.0, np.abs(qx)))[..., None] * np.stack([np.ones_like(q), 1 - 0.16 * ss(0.55, 0.95, np.abs(qx)), 1 - 0.20 * ss(0.55, 0.95, np.abs(qx))], -1)
    urat = nd.gaussian_filter(r.random((S, S)), 1.2); urat = ss(0.62, 0.74, (np.abs(np.sin(th * 13 + 9 * urat + 3 * q)) ** 14) * ss(0.55, 0.95, q)); putih = putih * (1 - 0.35 * urat[..., None] * np.array([0.1, 1, 1]))
    s1 = np.interp(th, np.linspace(-np.pi, np.pi, 400), nd.gaussian_filter1d(r.random(400), 0.9, mode='wrap')); s2 = np.interp(th, np.linspace(-np.pi, np.pi, 140), nd.gaussian_filter1d(r.random(140), 1.0, mode='wrap')); t = np.clip(q / ri, 0, 1); serat = 0.55 + 1.1 * (0.6 * s1 + 0.4 * s2) * (0.6 + 0.4 * np.sin(t * 14 + 6 * s2)); wi = ir[None, None] * serat[..., None] * (1.0 + 1.1 * ss(0.62, 0.42, t) * (0.4 + s2))[..., None] * 0.85
    wi = wi * (1 - 0.75 * ss(0.80, 1.0, t))[..., None]; wi = wi * (1 + 0.55 * np.clip(qy, -1, 1) / ri)[..., None]; pupil = ss(0.195, 0.165, q)[..., None]; wi = wi * (1 - pupil) + 0.004 * pupil; k = ss(ri + 0.025, ri - 0.035, q)[..., None]; w = putih * (1 - k) + wi * k; w = w * (1 - 0.72 * ss(0.02, -0.46, qy))[..., None]
    nx = qx * 0.98; ny = -qy * 0.98; tb = 1 + 0.55 * ss(ri + 0.05, ri - 0.1, q); nx, ny = nx * tb, ny * tb; nz = np.sqrt(np.clip(1 - np.minimum(nx ** 2 + ny ** 2, 0.98), 0.02, 1)); n = np.stack([nx, ny, nz], -1)
    C[m] = w[m]; NM[m] = n[m] / np.linalg.norm(n[m], axis=1, keepdims=True); RG[m] = 0.06; AL[m] = 0.35; ada |= m


def lukis(s, b, ao):
    """b = potongan jaring kepala (UV sudah di atlas kepala), ao per titik. Kembali warna (linear), topeng kulit, normal ruang benda, kasar."""
    K = s.K; r = np.random.default_rng(sum(map(ord, s.nama))); ka = lambda k: k[..., None]; o_, isi_ = raster(b.uv, segi3(b.f), np.hstack([b.v, b.n0, ao[:, None]]).astype(np.float32), S, S); ada = isi_ > 0; o_ = o_.astype(np.float64); P = o_[..., :3]; N = o_[..., 3:6]; N = N / (np.linalg.norm(N, axis=2, keepdims=True) + 1e-9); peneduh = np.clip(o_[..., 6], 0, 1)
    tua = K.get('tua', 0.0); jk = K['tubuh']['jk']; anak = K['tubuh']['umur'] < 0.3; dasar_ = hexa(NADA[K['kulit']]); terang = dasar_ @ [0.3, 0.6, 0.1]; w = np.ones((S, S, 3)) * dasar_
    # ---------- darah dan pigmen ----------
    pipi = bul(668, 118, 46, 46); hid = bul(690, 0, 22, 30) + 0.8 * bul(700, 33, 16, 12); tl = bul(600, 345, 95, 62); lid = bul(560, 82, 16, 34); bwm = bul(604, 80, 13, 30); dagu = bul(872, 0, 28, 40); dahi = bul(430, 0, 80, 150)
    m1 = derau(P, 0.022, 2) - 0.5; m2 = derau(P, 0.0065, 2, 3.1) - 0.5; m3 = derau(P, 0.0022, 2, 8.7) - 0.5; merah = 0.62 * pipi + 0.75 * hid + 0.8 * tl + 0.35 * lid + 0.30 * bwm + 0.30 * dagu - 0.18 * dahi + 0.55 * m1 + 0.55 * m2 + 0.35 * m3; merah = merah * (0.55 + 0.45 * min(terang / 0.25, 1.0)) + 0.10
    coklat = 0.30 * lid + 0.45 * bwm * (1 - 0.5 * anak) + 0.5 * (derau(P, 0.016, 2, 5.5) - 0.5) + 0.35 * (derau(P, 0.004, 1, 9.5) - 0.5) + 0.15 * bul(560, 170, 200, 60); w = w * MERAH ** ka(merah) * COKLAT ** ka(coklat)
    if K.get('bintik'):
        d, v = sel(9.0, 21); f = ss(2.6, 0.9, d + 2.2 * (derau(P, 0.002, 1) - 0.5)) * (v > 0.45) * (bul(655, 60, 60, 95) + 0.35 * bul(470, 0, 90, 130)); w = w * COKLAT ** ka(1.7 * K['bintik'] * f)
    if tua:
        d, v = sel(46.0, 22); f = ss(9, 3, d + 7 * (derau(P, 0.006, 2) - 0.5)) * (v > 0.55); w = w * COKLAT ** ka(0.9 * tua * f * (0.3 + 0.7 * (X < 640)))
    for _ in range(3 if not anak else 1):                    # tahi lalat
        x0, a0 = r.uniform(590, 860), r.uniform(-170, 170) + TENGAH; w = w * COKLAT ** ka(3.0 * ss(2.4, 1.0, np.hypot(X - x0, yy - a0)))
    # ---------- tinggi permukaan (mm) ----------
    zona = np.clip(0.9 * bul(680, 0, 40, 48) + 0.9 * bul(680, 75, 60, 42) + 0.55 * bul(440, 0, 90, 130) + 0.6 * dagu + 0.22, 0, 1.1) * (0.35 if anak else 1.0) * (1.25 if jk > 0.5 else 0.85); d1, v1 = sel(4.6, 31); d2, v2 = sel(7.5, 32); pori = gr(d1, 1.0) * (0.4 + 0.6 * v1) + 0.9 * gr(d2, 1.25) * (v2 > 0.35); h = -0.050 * pori * zona; w = w * (1 - 0.16 * ka(pori * zona))
    hl = nd.gaussian_filter(r.random((S, S)), 1.1) - 0.5; h += 0.10 * hl * (0.5 + 0.5 * zona) + 0.05 * (derau(P, 0.0035, 2, 2.2) - 0.5) + 0.10 * tua * (derau(P, 0.005, 2, 7.0) - 0.5)
    y1 = 14 * np.sin(A * 0.030 + 0.6); ker = sum(gr(X - (x0 + y1 * z + 4 * np.sin(yy * 0.05 + x0)), 3.4) * z2 for x0, z, z2 in ((392, 0.6, 0.7), (424, 0.5, 1.0), (455, 0.4, 0.9), (484, 0.25, 0.6))) * ss(150, 95, A); kd = (0.10 + 0.55 * tua) * (0 if anak else 1) * (1.0 if jk > 0.5 or tua else 0.4)
    cf = np.arctan2(X - 578, A - 104); rf = np.hypot(X - 578, A - 104); kaki = sum(gr((cf - t) * rf, 2.2) for t in (-0.85, -0.45, -0.08, 0.32, 0.70)) * ss(6, 16, rf) * ss(62, 26, rf) * (A > 104); kr = 0 if anak else 0.06 + 0.42 * tua
    kantung = gr(X - (603 + 9 * np.cos((A - 80) / 34 * 1.4)), 3.6) * ss(50, 60, A) * ss(118, 100, A); kt = 0.05 if anak else 0.12 + 0.35 * tua
    lp = gr(A - np.interp(X, [688, 715, 745, 775, 800], [44, 54, 63, 70, 72]), 5.5) * ss(684, 700, X) * ss(805, 770, X); kl = 0.05 if anak else 0.22 + 0.75 * tua; mr = gr(A - np.interp(X, [785, 860], [56, 68]), 4.0) * ss(785, 800, X) * ss(868, 835, X); alur = gr(A - 20, 3.0) * ss(498, 510, X) * ss(545, 530, X)
    halus_ = sum(gr(X - (596 + 6.5 * j + 5 * np.cos((A - 80) / 30)), 1.3) for j in range(3)) * ss(55, 65, A) * ss(125, 95, A); ker_ = kd * ker + kr * kaki + kt * kantung + kl * lp + 0.45 * tua * mr + 0.35 * tua * alur + 0.05 * (0.3 + tua) * halus_; h -= ker_; w = w * MERAH ** ka(0.7 * np.clip(ker_, 0, 1)) * (1 - 0.28 * ka(np.clip(ker_, 0, 1)))
    # ---------- bibir ----------
    ba, bb = bibir(); m = np.maximum(ba, bb); pr = jk < 0.5; tb = np.array([0.94, 0.56, 0.54]) if terang > 0.12 else np.array([0.90, 0.68, 0.66]); lb = dasar_ * tb * (1.06 if pr else 0.98); lb = lb if not K.get('gincu') else hexa(K['gincu']) * 0.85 + lb * 0.15
    lk = np.sin(yy * 0.95 + 5 * derau(P, 0.004, 1, 4.0) * 2) * 0.5 + 0.5; lk = lk ** 2 * (0.5 + 0.5 * derau(P, 0.003, 1, 1.7)); lw = lb * (0.90 + 0.18 * bb - 0.12 * ba + 0.22 * (derau(P, 0.003, 2, 6.0) - 0.5))[..., None] * (1 - 0.20 * ka(lk)); mm = m * (0.62 if not pr and not K.get('gincu') else 0.80); w = w * (1 - ka(mm)) + lw * ka(mm); h += m * (0.05 - 0.10 * lk); w = w * (1 - 0.72 * ka(gr(X - 782, 2.6) * ss(50, 44, A))) * (1 + 0.10 * ka(gr(X - (751 + 0.1 * A), 3) * ss(30, 15, A)))
    # ---------- lubang hidung, tepi mata ----------
    lub = bul(694, 23, 8.5, 9.5); w = w * (1 - 0.80 * ka(np.clip(lub * 1.3, 0, 1))); sud = ss(58, 66, A) * ss(108, 99, A); atas_ = gr(X - (571 - 2.5 * np.sin((A - 62) / 40 * np.pi)), 3.4) * sud; bw_ = gr(X - 587, 2.6) * sud; w = w * (1 - (0.70 if pr else 0.55) * ka(atas_)) * MERAH ** ka(1.3 * bw_ + 2.2 * bul(577, 61, 7, 5)); w = w * (1 - 0.22 * ka(bw_))
    rg = 0.50 - 0.10 * hid - 0.07 * dahi - 0.05 * dagu + 0.08 * (derau(P, 0.010, 2, 1.1) - 0.5) + 0.05 * tua + 0.10 * pori * zona; rg = rg * (1 - m) + (0.34 + 0.10 * lk) * m; rg = rg - 0.22 * np.clip(bw_, 0, 1); kul = np.ones((S, S)) * (1 - 0.4 * m)
    # ---------- rambut di muka ----------
    ram = np.clip(hexa(K['rambut'].get('warna_alis', K['rambut']['warna'])) * 1.1, 0.010, 1); L, pd = alis(K, r); g = garisgaris(L, 0.95); al = np.clip((0.95 + 0.25 * K.get('alis', 1.0)) * g + 0.26 * pd * K.get('alis', 1.0), 0, 0.94); w = w * (1 - ka(al)) + ram * ka(al); h += 0.05 * g; rg = rg + 0.12 * al; kul *= 1 - al
    if K.get('janggut'):
        k = K['janggut']; R = rapat_janggut() * (1 - m) * ada; ii = np.flatnonzero(R > 0.02); pj = 3.2 + 15 * max(k - 0.35, 0); n = int(5200 + 5200 * k); q = r.choice(ii, n, p=R.ravel()[ii] / R.ravel()[ii].sum()); x0 = q % S + r.random(n); y0 = q // S + r.random(n); a0 = np.abs(y0 - TENGAH); s0 = np.sign(y0 - TENGAH); t = np.interp(a0, [0, 60, 200, 280], [0.0, 0.25, -0.25, 0.0]) + r.normal(0, 0.30, n) + np.where((x0 < 770) & (a0 < 60), 0.75, 0)
        L = [(helai(x0[i], a0[i], s0[i], t[i], pj * r.uniform(0.6, 1.25), r.normal(0, 0.25), 3), r.uniform(0.5, 1.0)) for i in range(n)]; g = garisgaris(L, 0.9); w = w * BIRU ** ka(0.75 * R * min(k * 1.6, 1.0) * (1.0 if terang > 0.12 else 0.3)); jg = np.clip(g * (0.75 + 0.5 * k) + R * 0.42 * ss(0.45, 1.0, k), 0, 0.95); w = w * (1 - ka(jg)) + ram * ka(jg); h += 0.07 * g; rg = rg + 0.16 * jg; kul *= 1 - 0.8 * jg
    s._kr = np.zeros((S, S))
    if K['rambut']['jenis'] not in ('hijab', 'botak'):
        import rambut as RB
        g0 = RB.garis_rambut(P.reshape(-1, 3), s.kep).reshape(S, S) * ada - 1.0 * ~ada; g0 = g0 - 2.0 * (ss(268, 285, A) * ss(520, 545, X) * ss(760, 700, X) * ss(420, 400, A)); R = ss(-0.075, 0.075, g0 + 0.09 * (derau(P, 0.008, 2) - 0.5)); tepi_ = ss(-0.11, -0.03, g0) * ss(0.20, 0.06, g0); ii = np.flatnonzero(tepi_ > 0.03); n = 6500; q = r.choice(ii, n, p=tepi_.ravel()[ii] / tepi_.ravel()[ii].sum()); x0 = q % S; y0 = q // S; a0 = np.abs(y0 - TENGAH); s0 = np.sign(y0 - TENGAH + 1e-3)
        L = [(helai(x0[i], a0[i], s0[i], (np.pi - np.interp(a0[i], [0, 150, 260], [0.0, 0.7, 1.5])) * 1.0 + r.normal(0, 0.3), r.uniform(8, 20), r.normal(0, 0.3), 3), r.uniform(0.4, 0.9)) for i in range(n)]; g = garisgaris(L, 0.9); warna_r = np.clip(hexa(K['rambut']['warna']), 0.008, 1); hr = np.clip(0.93 * ss(0.25, 0.95, R) + 0.85 * g * ss(-0.12, 0.0, g0), 0, 0.96); hw = warna_r * (0.55 + 0.6 * derau(P * [1, 0.35, 0.35], 0.0032, 2))[..., None]; w = w * (1 - ka(hr)) + hw * ka(hr); rg = rg + 0.14 * hr; kul *= 1 - 0.9 * hr; s._kr = hr
    # ---------- peneduhan sela, normal ----------
    pn = np.clip(peneduh * 1.10, 0, 1); pn = np.maximum(pn, 0.72 * s._kr); w = w * np.stack([pn ** 0.72, pn ** 0.98, pn ** 1.05], -1)
    h = nd.gaussian_filter(h, 0.45) * 1e-3; Tx = np.gradient(P, axis=1); Ty = np.gradient(P, axis=0); hx = np.gradient(h, axis=1); hy = np.gradient(h, axis=0); g = Tx * ka(hx / np.maximum((Tx ** 2).sum(2), 2.5e-8)) + Ty * ka(hy / np.maximum((Ty ** 2).sum(2), 2.5e-8)); pj = np.linalg.norm(g, axis=2, keepdims=True); g = g * np.minimum(1, 0.7 / (pj + 1e-9)); dl = nd.binary_erosion(ada, iterations=3); g[~dl] = 0; n = N - g; n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    C = np.clip(w, 0, 1); lukis_mata(K, C, n, rg, kul, ada); i = nd.distance_transform_edt(~ada, return_distances=False, return_indices=True); return C[i[0], i[1]], np.clip(kul, 0, 1)[i[0], i[1]], n[i[0], i[1]], np.clip(rg, 0.05, 1)[i[0], i[1]]


def bola_mata(s):
    """Dua bola mata dengan UV datar ke lukisan mata di atlas kepala."""
    F0 = dasar()[2]; out = []; cx, cy, R = MATA_PX
    for i0, sg in ((14598, 1), (14670, -1)):
        E = s.V[i0:i0 + 72]; f = F0[(F0.min(1) >= i0) & (F0.max(1) < i0 + 72)] - i0; c = (E.max(0) + E.min(0)) / 2; rr = np.ptp(E[:, 1]) / 2; q = (E - c) / rr; k = np.linalg.norm(q[:, :2], axis=1, keepdims=True); d = q[:, :2] * np.where(q[:, 2:3] < 0, 0.985 / np.maximum(k, 1e-6), 0.985); uv = np.stack([(cx + d[:, 0] * R) / S, 1 - (cy - d[:, 1] * R) / S], 1); out.append([E, segi3(f), uv, np.tile(np.eye(22)[5], (len(E), 1)), None, q])
    return out


def bulu_mata(s, n=26):
    """Kartu bulu mata: pangkal di tepi kelopak atas, melengkung ke depan lalu ke atas. Kembali larik seperti rambut.kartu."""
    from tokoh import FB, FTB, VT, normal
    uv = warp(VT); k = {}
    for f, t in zip(FB.ravel(), FTB.ravel()):
        k[f] = uv[t]
    idx = np.array(list(k)); q = np.array([k[i] for i in idx]); x = q[:, 0] * S; y = (1 - q[:, 1]) * S - TENGAH; V, NN, UV, FF, TT = [], [], [], [], []; pr = s.K['tubuh']['jk'] < 0.5; r = np.random.default_rng(9)
    for sg, E in ((-1, s.V[14598:14670]), (1, s.V[14670:14742])):
        a = y * sg; m = (a > 60) & (a < 103) & (x > 548) & (x < 580); c = (E.max(0) + E.min(0)) / 2; p = s.V[idx[m]]; a = a[m]; rr = np.ptp(E[:, 1]) / 2; depan = p[:, 2] > c[2]; p, a = p[depan], a[depan]; T = np.linspace(64, 101, n)
        for t in T:                                          # titik tepi: yang paling dekat ke bola mata di lajur itu
            j = np.argsort(np.abs(a - t))[:10]; e = np.abs(np.linalg.norm(p[j] - c, axis=1) - rr) + 0.5 * np.abs(a[j] - t) * 2e-4 - 0.35 * (p[j, 1] - c[1]); b = p[j[np.argmin(e)]]; w = np.exp(-((a - t) / 3.0) ** 2) * (np.abs(p[:, 1] - b[1]) < 0.0025); b = (p * w[:, None]).sum(0) / w.sum(); u = (t - 82) / 20; ke = np.array([(-sg) * 0.42 * u, 0.10, 1.0]); ke /= np.linalg.norm(ke); L = (0.0082 if pr else 0.0062) * (1 - 0.35 * u * u) * r.uniform(0.85, 1.1); sm = np.array([1.0, 0, -ke[0]]); sm /= np.linalg.norm(sm); o = len(V)
            for i in range(4):
                z = i / 3; pp = b + ke * L * (z - 0.25 * z * z) + np.array([0, 1, 0]) * L * (-0.10 * z + (0.62 if pr else 0.38) * z * z); lb = 0.0021 * (1 + 0.6 * z)
                for g in (-1, 1):
                    V.append(pp + sm * g * lb); NN.append([0, 0.6, 0.8]); UV.append([(3 + 0.5 + 0.42 * g) / 4, 1 - z]); TT.append(0.75)
            for i in range(3):
                q0 = o + i * 2; FF += [[q0, q0 + 1, q0 + 3], [q0, q0 + 3, q0 + 2]]
    return np.array(V), np.array(NN, float), np.array(UV), np.array(FF), np.array(TT)
