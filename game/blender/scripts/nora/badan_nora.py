"""Kulit badan Nora (leher, tangan, lengan, kaki): atlas 2048 di UV asli jaring dasar, senada dengan wajahnya. Kuku memakai topeng CC0 dari data yang sama. python badan_nora.py folder"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kepala_nora import *
from tubuh import DATA
from PIL import Image
from scipy import ndimage as nd

K_ = sys.argv[1]; N = 2048; s = Kepala(); f = segi3(s.f1); ft = segi3(s.ft1); k = f.astype(np.int64) * 200000 + ft; u, inv = np.unique(k, return_inverse=True); i = u // 200000; j = u % 200000; seg = inv.reshape(f.shape)
o, isi = raster(s.UT[j], seg, np.hstack([s.V1[i], s.N1[i], s.W1[i][:, [9, 13]].sum(1, keepdims=True)]).astype(np.float32), N, N); ada = isi > 0; P = o[..., :3].astype(np.float64); tangan = np.clip(o[..., 6], 0, 1); ss = KN.ss; ka = KN.ka
d = lambda sk, n=2, g=0.0: (derau(P, sk, n, g) - 0.5).astype(np.float32); from alat import derau
w = np.ones((N, N, 3), np.float32) * KN.DASAR; m = 0.55 * d(0.020) + 0.50 * d(0.0062, 2, 3.1) + 0.40 * d(0.0021, 2, 8.7) + 0.05; c = 0.42 * d(0.016, 2, 5.5) + 0.30 * d(0.0045, 2, 9.5) + 0.04; w = w * KN.MERAH ** ka(m + 0.35 * tangan) * KN.COKLAT ** ka(c)
r = np.random.default_rng(6); h = 0.05 * (nd.gaussian_filter(r.random((N, N)).astype(np.float32), 1.2) - 0.5) + 0.06 * d(0.0030, 2, 2.2)
S1 = {n: s.S[n] for n in s.S}                                     # lipatan di tiap ruas jari dan urat di punggung tangan
for sd in 'lr':
    for jr in ('index', 'middle', 'ring', 'pinky', 'thumb'):
        for q in (2, 3):
            a, b = np.array(S1[f'{jr}_0{q}_{sd}'][0]), np.array(S1[f'{jr}_0{q}_{sd}'][1]); ax = (b - a) / np.linalg.norm(b - a); t = (P - a) @ ax; e = np.linalg.norm(P - a, axis=2) < 0.016; g = sum(np.exp(-((t - z) / 0.00042) ** 2) * v for z, v in ((-0.0021, 0.6), (-0.0008, 1), (0.0006, 1), (0.0019, 0.7))) * e; h -= 0.20 * g; w = w * (1 - 0.12 * ka(g)) * KN.MERAH ** ka(0.7 * np.exp(-(t / 0.005) ** 2) * e)
ur = np.abs(np.sin(9 * derau(P * [1, 0.35, 1], 0.030, 1, 1.7) + 4 * derau(P, 0.014, 1, 2.2))); uk = ss(0.12, 0.0, ur) * tangan; w = w * (1 - 0.10 * ka(uk) * np.array([1.0, 0.45, 0.25])); h += 0.10 * uk
rg = 0.52 + 0.10 * d(0.010, 2, 1.1) + 0.10 * d(0.0025, 2, 4.1); ku = np.asarray(Image.open(DATA + '/textures/mpfb_fingernails.jpg').convert('L').resize((N, N), Image.LANCZOS), np.float32) / 255; ku = ku if ku.mean() < 0.5 else 1 - ku; ku = ss(0.35, 0.65, nd.gaussian_filter(ku, 0.8)) * ada; w = w * (1 - ka(ku * 0.9)) + KN.hexa('d9a091') * ka(ku * 0.9); rg = rg * (1 - ku) + 0.20 * ku; h = h * (1 - ku) + 0.25 * ku
px = np.maximum(np.linalg.norm(np.gradient(P, axis=1), axis=2), 1e-4); py = np.maximum(np.linalg.norm(np.gradient(P, axis=0), axis=2), 1e-4); tp = nd.binary_erosion(ada, iterations=3); q = nd.gaussian_filter(h.astype(np.float32), 0.6) * 1e-3; a = np.clip(-np.gradient(q, axis=1) / px, -1, 1) * tp; b = np.clip(np.gradient(q, axis=0) / py, -1, 1) * tp; l = np.sqrt(a * a + b * b + 1)
ii = nd.distance_transform_edt(~ada, return_distances=False, return_indices=True); g = lambda x: x[ii[0], ii[1]]; u8 = lambda x: (np.clip(x, 0, 1) * 255 + 0.5).astype('uint8'); Image.fromarray(np.dstack([u8(g(np.clip(w, 0, 1)) ** (1 / 2.2)), u8(g(1 - 0.7 * ku))]), 'RGBA').save(K_ + '/T_Nora_Badan_warna.png'); Image.fromarray(np.dstack([u8(g(a / l) * 0.5 + 0.5), u8(g(b / l) * 0.5 + 0.5), u8(g(rg))])).save(K_ + '/T_Nora_Badan_normal.png'); print('kuku', ku.mean())
