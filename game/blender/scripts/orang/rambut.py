"""Rambut dari helai berkartu: akar disebar di kulit kepala, tiap kartu mengikuti arah sisir, berat, dan bentuk kepala."""
import numpy as np
from scipy.spatial import cKDTree
from alat import *


def garis_rambut(p, K):
    """> 0 di dalam batas rambut. K = {mata, puncak, telinga(x,y,z), pusat}."""
    q = p - K['pusat']; az = np.degrees(np.arctan2(np.abs(q[:, 0]), q[:, 2])); h = (p[:, 1] - K['mata']) / (K['puncak'] - K['mata'])
    b = np.interp(az, [0, 25, 48, 62, 78, 92, 105, 130, 180], K.get('batas', [0.60, 0.60, 0.50, 0.36, 0.02, 0.10, -0.30, -0.62, -0.70]))
    return h - b


def kulit_kepala(V, F, N, K, lebih=0.0):
    c = V[F].mean(1); return F[(garis_rambut(c, K) > -lebih) & (c[:, 1] > K['mata'] - 0.14)]


def sebar(V, F, N, n, bibit=1):
    r = np.random.default_rng(bibit); a = V[F]; A = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1); m = n * 6; t = r.choice(len(F), m, p=A / A.sum())
    u = r.random((m, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); B = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1)
    P = np.einsum('ij,ijk->ik', B, a[t]); Q = np.einsum('ij,ijk->ik', B, N[F[t]]); jr = np.sqrt(A.sum() / 2 / n) * 0.80; ambil = []; T = cKDTree(P); mati = np.zeros(m, bool)
    for i in range(m):
        if not mati[i]:
            ambil.append(i); mati[T.query_ball_point(P[i], jr)] = True
    return P[ambil], Q[ambil] / np.linalg.norm(Q[ambil], axis=1, keepdims=True)


def kartu(P, N, arah, panjang, lebar, ruas, tebal, badan, badan_n, berat=0.3, ikal=0.0, bibit=2, kepala=None, anak=1, rekat=0.0):
    """P akar, N normal, arah(p, n, t) -> arah tumbuh, panjang per akar. Kembali v, n, uv (petak 4 jenis), f, t (0 akar..1 ujung)."""
    r = np.random.default_rng(bibit); M = len(P); T = cKDTree(badan); p = P + N * 0.001; jal = [p]; d = arah(p, N, 0.0); g = np.array([0, -1.0, 0]); ln = N.copy(); nr = [N]; fz = r.random((M, 3)) * 6.28
    lyr = tebal * (0.35 + 0.65 * r.random(M))[:, None]
    for k_ in range(1, ruas * anak + 1):                     # anak: langkah antara, supaya helai panjang membelok mengikuti kepala dan tidak terlempar keluar
        k = k_ / anak; t = k / ruas; s = (panjang / ruas / anak)[:, None]; e = arah(p, ln, t); d = d * 0.45 + e * 0.55 + g * berat * t
        if ikal:
            d = d + ikal * np.stack([np.sin(fz[:, 0] + k * 1.9), np.sin(fz[:, 1] + k * 2.3), np.sin(fz[:, 2] + k * 2.1)], 1)
        d /= np.linalg.norm(d, axis=1, keepdims=True); q = p + d * s
        _, i = T.query(q, k=3); sd = np.einsum('ijk,ijk->ij', q[:, None] - badan[i], badan_n[i]).max(1); bn = badan_n[i[:, 0]]; mau = lyr[:, 0] * min(1.0, k * 0.8)
        q = q + bn * np.where(sd < mau, mau - sd, -(sd - mau) * rekat * np.clip(1 - (sd - mau) / 0.05, 0, 1))[:, None]; dekat = np.clip(1 - (sd - mau) / 0.04, 0, 1)[:, None]
        ln = ln * 0.4 + bn * 0.6 * dekat + ln * 0.6 * (1 - dekat); ln /= np.linalg.norm(ln, axis=1, keepdims=True); p = q
        if k_ % anak == 0:
            jal.append(p); nr.append(ln)
    J = np.stack(jal, 1); NN = np.stack(nr, 1); tg = np.gradient(J, axis=1); sm = np.cross(tg, NN); sm /= np.linalg.norm(sm, axis=2, keepdims=True) + 1e-9
    sm = sm + 0.25 * NN * (r.random((M, 1, 1)) - 0.5) * 2; lb = lebar * (0.75 + 0.5 * r.random(M))[:, None, None] * np.interp(np.linspace(0, 1, ruas + 1), [0, 0.3, 0.8, 1], [0.8, 1, 0.9, 0.55])[None, :, None]
    a, b = J - sm * lb / 2, J + sm * lb / 2; V = np.stack([a, b], 2).reshape(M, -1, 3); n = np.repeat(NN, 2, 1); j = r.integers(0, 4, M); tt = np.repeat(np.linspace(0, 1, ruas + 1), 2)
    uv = np.stack([(j[:, None] + 0.04 + 0.92 * np.tile([0, 1], ruas + 1)[None]) / 4, np.repeat((1 - tt)[None], M, 0)], 2); o = np.arange(ruas) * 2
    f = np.vstack([np.stack([o, o + 1, o + 3], 1), np.stack([o, o + 3, o + 2], 1)]); K = 2 * (ruas + 1); f = (f[None] + np.arange(M)[:, None, None] * K).reshape(-1, 3)
    return V.reshape(-1, 3), n.reshape(-1, 3), uv.reshape(-1, 2), f, np.tile(tt, M)


def gambar_helai(keluar, W=1024, H=1024):
    """Tekstur empat jenis kartu, dari rapat ke jarang: RGB = terang helai, A = tembus. Pangkal dan ujung tiap helai tidak rata, jadi garis rambut tidak terpotong lurus."""
    from PIL import Image
    r = np.random.default_rng(5); a = np.zeros((H, W)); l = np.zeros((H, W)) + 0.5; z = np.zeros((H, W)) - 1; y = np.arange(H) / H; X = np.arange(W)[None]
    for j in range(4):
        x0 = j * W / 4; n = [120, 92, 64, 34][j]; gp = np.sort(r.random(7))                   # helai berkumpul dalam untai kecil
        for i in range(n):
            g = gp[r.integers(7)]; c = x0 + W / 8 + (0.55 * (r.random() - 0.5) + 0.45 * (g - 0.5)) * W / 4 * 0.88; geser = (r.random() - 0.5) * 40 * y ** 2 + 7 * np.sin(y * (2 + 4 * r.random()) + 6 * g) * y + (g - 0.5) * 26 * y ** 1.5; uj = 0.66 + 0.33 * r.random(); aw = 0.16 * r.random() ** 1.5; lb = 1.3 + 1.5 * r.random(); t = 0.42 + 0.50 * r.random() + 0.10 * (g - 0.5); k = r.random()
            q = np.abs(X - (c + geser)[:, None]) / (lb * np.clip((uj - y) / 0.30, 0, 1) * np.clip((y - aw) / 0.03 + 0.4, 0, 1) + 1e-6)[:, None]; m = (q < 1) & ((y < uj) & (y >= aw))[:, None] & (X >= x0 + 2) & (X < x0 + W / 4 - 2) & (k > z); l[m] = (t * (1 - 0.35 * q ** 2))[m]; a[m] = 1; z[m] = k
    i = nd.distance_transform_edt(a == 0, return_distances=False, return_indices=True); l = l[i[0], i[1]]; ha = nd.gaussian_filter(a, 0.6)                          # warna diisi ke tepi kosong supaya mip tidak gelap
    Image.fromarray((np.dstack([l, l, l, np.clip(ha * 1.15, 0, 1)]) * 255).astype('uint8'), 'RGBA').save(keluar)
