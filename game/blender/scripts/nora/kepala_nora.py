"""Kepala Nora: jaring wajah rapat (satu tingkat Catmull-Clark) dengan bentuk kunci ekspresi, bola mata, bulu mata, gigi, gusi, dan lidah; tekstur dari kulit_nora.py.
python -E -s kepala_nora.py folder_kerja  -> kepala.npz, T_Nora_Wajah_*.png"""
import os
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from scipy.spatial import cKDTree
from bentuk_nora import *
import kulit_nora as KN
from alat import sela, segi3, raster
from rambut import garis_rambut


def bola(E):
    """Pusat dan jari-jari bola mata tanpa tonjolan kornea."""
    A = np.c_[2 * E, np.ones(len(E))]; m = np.ones(len(E), bool)
    for _ in range(6):
        x = np.linalg.lstsq(A[m], (E[m] ** 2).sum(1), rcond=None)[0]; c = x[:3]; r = np.sqrt(x[3] + c @ c); m = np.abs(np.linalg.norm(E - c, axis=1) - r) < 0.0005
    return c, r


def warp(uv):
    d = uv[:, 1] - 0.4905; a = np.abs(d); w = np.where(a < 0.16, a * 2400, 384 + (a - 0.16) * 680); return np.stack([(uv[:, 0] - 0.6345) / 0.3605, 0.5 + np.sign(d) * w / 1024], 1)


class Kepala:
    def __init__(s, tingkat=1):
        _, VT, F, FT, G = dasar(); s.V0, s.V = tubuh_nora(); s.W = bobot22(); bd = G == 'body'; s.FB = F[bd]; s.FTB = FT[bd]; s.S = sendi(s.V0)
        s.mata = [bola(s.V[14670:14742]), bola(s.V[14598:14670])]                    # kiri tokoh (+X) dulu? diurutkan di bawah
        s.mata.sort(key=lambda q: -q[0][0]); t = (s.mata[0][0] + s.mata[1][0]) / 2; mk = s.W[:13380, 5] > 0.7; P = s.V[:13380][mk]
        s.K = {'mata': t[1], 'puncak': P[:, 1].max(), 'pusat': np.array([0, t[1] + 0.02, s.S['head'][0][2] - 0.012]), 'batas': [0.600, 0.580, 0.450, 0.200, -0.04, 0.10, -0.30, -0.62, -0.70]}
        # ekspresi: hitung dulu di jaring dasar, lalu belah semuanya dengan matriks yang sama
        s.D = {n: geser(s.V, K) for n, K in GERAK_MUKA.items()}; s._rapatkan_kelopak(); s.G = G; s.F = F
        cu = VT[s.FTB].mean(1); kp = (cu[:, 0] > 0.64) & (cu[:, 1] > 0.15) & (cu[:, 1] < 0.83); s.kp = kp; Sm, f1, u1 = belah(s.FB, len(s.V)); s.Sm = Sm
        ut = VT; e = np.sort(np.vstack([np.stack([s.FTB[:, i], s.FTB[:, (i + 1) % 4]], 1) for i in range(4)]), 1); uu, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(4, -1).T; n = len(VT); m = n + inv; c = n + len(uu) + np.arange(len(s.FTB))
        s.UT = np.vstack([ut, ut[uu].mean(1), ut[s.FTB].mean(1)]); s.f1 = f1; s.ft1 = np.vstack([np.stack([s.FTB[:, i], m[:, i], c, m[:, (i + 3) % 4]], 1) for i in range(4)]); s.kp1 = np.tile(kp, 4)
        s.V1 = Sm @ s.V; s.N1 = normal(s.V1, f1); s.W1 = Sm @ s.W; s.W1 = np.clip(s.W1, 0, 1); s.W1 /= np.maximum(s.W1.sum(1, keepdims=True), 1e-9)

    def _rapatkan_kelopak(s):
        """Kedip penuh: kelopak dibawa sampai rapat dan tidak menembus bola mata."""
        for n, (c, r) in zip(('kedip_l', 'kedip_r'), s.mata):
            D = s.D[n] * 1.13; q = s.V + D - c; j = np.linalg.norm(q, axis=1); dekat = (np.abs(s.D[n]).sum(1) > 1e-5) & (j < r * 1.035) & (q[:, 2] > 0); q[dekat] *= (r * 1.035 / j[dekat])[:, None]; D[dekat] = q[dekat] + c - s.V[dekat]; s.D[n] = D

    def jaring(s, segi, V, D, W, lain=None):
        """Potong segi terpilih (indeks titik + uv) jadi jaring sendiri."""
        f = s.f1[segi]; ft = s.ft1[segi]; k = f.astype(np.int64) * 200000 + ft; u, inv = np.unique(k, return_inverse=True); i = u // 200000; j = u % 200000
        return i, dict(v=V[i], n=s.N1[i], uv=s.UT[j], f=inv.reshape(f.shape), w=W[i], d={n: (s.Sm @ d)[i] for n, d in D.items()})


def bulu_mata(s, H):
    """Helai bulu mata sungguhan (pita meruncing), berakar di tepi kelopak; ikut kedip dengan memutar bersama kelopak."""
    r = np.random.default_rng(4); out = dict(v=[], n=[], uv=[], f=[], d={n: [] for n in H['d']}); o = 0; x = H['uv'][:, 0] * 1024; y = (1 - H['uv'][:, 1]) * 1024 - KN.TENGAH; kd = {n: normal(H['v'] + d, H['f']) for n, d in H['d'].items() if n.startswith('kedip')}
    for e, (c, R) in enumerate(s.mata):
        sg = np.sign(np.median(y[np.linalg.norm(H['v'] - c, axis=1) < R * 1.25])); a = y * sg; j = np.linalg.norm(H['v'] - c, axis=1)
        for atas in (True, False):
            nn = 210 if atas else 60; T = np.linspace(0, 1, nn) ** 0.92; cand = np.flatnonzero((a > 58) & (a < 106) & (x > 545) & (x < 610) & (j < R * 1.16) & (H['v'][:, 2] > c[2])); q = H['v'][cand] - c; sisi = q[:, 1] > np.interp(q[:, 0] * (1 if c[0] > 0 else -1), [-R, R], [-0.0012, 0.0010]); cand = cand[sisi == atas]; q = H['v'][cand] - c
            hx = q[:, 0] * (1 if c[0] > 0 else -1); lo, hi = np.percentile(hx, 6), np.percentile(hx, 97)
            for t in T:                                          # hx dari dalam (hidung) ke luar
                tx = lo + (hi - lo) * t + r.normal(0, 0.0002); dk = np.abs(hx - tx) < 0.0011
                if dk.sum() < 2:
                    continue
                ii = cand[dk]; qq = H['v'][ii] - c; sk = np.abs(qq[:, 1]) + 3 * np.abs(np.linalg.norm(qq, axis=1) - R * 1.06); i = ii[np.argmin(sk)]; p = H['v'][i]; n = p - c; n /= np.linalg.norm(n); up = np.array([0, 1.0, 0]) if atas else np.array([0, -1.0, 0]); sm = np.array([1.0, 0, 0]) * (1 if c[0] > 0 else -1)
                pj = (0.0070 + 0.0038 * np.sin(np.pi * min(t * 0.72 + 0.12, 1))) * r.uniform(0.60, 1.1) if atas else (0.0036 + 0.0014 * t) * r.uniform(0.7, 1.1); kip = (t - 0.42) * (1.15 if atas else 0.9) + r.normal(0, 0.16); ruas = 5; tt = np.linspace(0, 1, ruas + 1)
                arah = np.array([0, 0, 1.0]) * 0.92 + n * 0.25 + sm * kip * 0.55 + up * (-0.12 if atas else 0.22); arah /= np.linalg.norm(arah); J = p + np.outer(tt * pj, arah) + np.outer((0.62 if atas else 0.20) * pj * tt ** 2.0, up); tg = np.gradient(J, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
                lb = (0.000092 if atas else 0.000050) * (1 - tt ** 1.4 * 0.90) * 5.0; sp_ = np.cross(tg, n); sp_ /= np.linalg.norm(sp_, axis=1, keepdims=True); V = np.stack([J - sp_ * lb[:, None], J + sp_ * lb[:, None]], 1).reshape(-1, 3); out['v'].append(V); out['n'].append(np.tile(0.5 * n + 0.5 * np.array([0, 0.3, 0.9]), (len(V), 1))); out['uv'].append(np.stack([np.tile([0, 1.0], ruas + 1), np.repeat(tt, 2)], 1))
                k = np.arange(ruas) * 2 + o; out['f'] += np.stack([k, k + 1, k + 3, k + 2], 1).tolist(); o += len(V)
                for m, d in H['d'].items():
                    p2 = p + d[i]; a1 = p - c; a2 = p2 - c; a1 = a1 / np.linalg.norm(a1); a2 = a2 / np.linalg.norm(a2); ax = np.cross(a1, a2); sn = np.linalg.norm(ax); L = V - p
                    if m.startswith('kedip') and sn > 1e-4 and np.linalg.norm(d[i]) > 2e-4:
                        ax /= sn; w = np.arctan2(sn, a1 @ a2) * (0.62 if atas else 0.4); L = L * np.cos(w) + np.cross(ax, L) * np.sin(w) + np.outer(L @ ax, ax) * (1 - np.cos(w))
                    out['d'][m].append(p2 + L - V)
    return dict(v=np.vstack(out['v']), n=np.vstack(out['n']), uv=np.vstack(out['uv']), f=np.array(out['f']), d={n: np.vstack(d) for n, d in out['d'].items()})


def gigi(s):
    """Dua baris gigi berbentuk satu per satu di sepanjang lengkung rahang, dengan gusi; rahang bawah ikut turun saat mulut terbuka."""
    G, F = s.G, s.F; out = []; bk = s.D['buka']
    for nm, atas in (('helper-upper-teeth', 1), ('helper-lower-teeth', -1)):
        i = np.unique(F[G == nm]); P = s.V[i]; m = {n: d[i].mean(0) for n, d in s.D.items()}; zd = P[:, 2].max(); yb = P[:, 1].min() if atas > 0 else P[:, 1].max(); lb = np.ptp(P[:, 0]) / 2 * 0.98; dl = np.ptp(P[:, 2]) * 0.95; L = np.linspace(-1.35, 1.35, 400); C = np.stack([lb * np.sin(L) / np.sin(1.35), 0 * L, zd - 0.0016 - dl * (1 - np.cos(L)) / (1 - np.cos(1.35))], 1)
        pj = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; tg_ = pj[-1] / 2; leb = [0.0086, 0.0068, 0.0078, 0.0070, 0.0068, 0.0098] if atas > 0 else [0.0054, 0.0059, 0.0068, 0.0070, 0.0071, 0.0102]; tin = [0.0098, 0.0088, 0.0096, 0.0080, 0.0074, 0.0070] if atas > 0 else [0.0086, 0.0088, 0.0098, 0.0082, 0.0076, 0.0070]
        r = np.random.default_rng(3 + atas)
        for sg in (-1, 1):
            u = 0.00004
            for k, (w, t) in enumerate(zip(leb, tin)):
                m_ = tg_ + sg * (u + w / 2); u += w * 0.985; c = np.array([np.interp(m_, pj, C[:, j]) for j in range(3)]); a = np.array([np.interp(m_ + 0.001, pj, C[:, j]) - np.interp(m_ - 0.001, pj, C[:, j]) for j in range(3)]); a /= np.linalg.norm(a); nr = np.cross(a, [0, 1, 0]); nr *= np.sign(nr[2] + 1e-9) if abs(nr[2]) > 0.05 else np.sign(nr[0] * c[0] + 1e-9)
                U, Vv = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(0, 1, 8)); tb = 0.0032 if k < 3 else 0.0045; sup = (1 - np.abs(U) ** 3.2) ** (1 / 2.6); lbr = np.interp(Vv, [0, 0.35, 0.8, 1], [0.97, 1.0, 0.86, 0.76]); x = U * lbr * w / 2 * 0.985; z = tb * sup * np.interp(Vv, [0, 0.12, 0.5, 1], [0.30, 0.62, 1.0, 0.95]) - (0.0011 * np.abs(U) ** 6 if k == 2 else 0); bw = (0.00045 if k in (0, 1) else 0.0011 if k == 2 else 0.0006 * np.cos(U * 7)) * np.abs(U) ** (5 if k < 2 else 1.5 if k == 2 else 0.1)
                y = yb + atas * (Vv * t + bw * (1 - Vv) + (0.0004 if k == 1 and atas > 0 else 0)) + r.normal(0, 0.00012); p = c[None, None] * [1, 0, 1] + a * x[..., None] + nr * (z[..., None] - tb * 0.4) + np.stack([0 * y, y, 0 * y], -1); q = np.arange(72).reshape(8, 9); f = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); v = p.reshape(-1, 3); n = normal(v, f)
                if (n @ nr).mean() < 0:
                    f = f[:, ::-1]; n = -n
                out.append((v, n, np.stack([0.05 + 0.4 * (U.ravel() * 0.5 + 0.5), Vv.ravel()], 1), f, atas))
        # gusi: pita bergelombang di pangkal gigi
        K = 90; sL = np.linspace(-1.28, 1.28, K); g = np.stack([lb * np.sin(sL) / np.sin(1.35), 0 * sL, zd - 0.0016 - dl * (1 - np.cos(sL)) / (1 - np.cos(1.35))], 1); nn = g * [1, 0, 1] - np.array([0, 0, zd - dl]); nn /= np.linalg.norm(nn, axis=1, keepdims=True); bar = [(0.0066, 0.0012), (0.0076, 0.0030), (0.0100, 0.0040), (0.0150, 0.0030)]
        v = np.vstack([g + nn * b + np.outer(yb + atas * (a + 0.0010 * np.cos(sL * 22) * (j < 2)), [0, 1, 0]) for j, (a, b) in enumerate(bar)]); q = np.arange(4 * K).reshape(4, K); f = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4); n = normal(v, f)
        if (n @ np.array([0, 0, 1.0])).mean() < 0:
            f = f[:, ::-1]; n = -n
        out.append((v, n, np.stack([np.full(len(v), 0.75), np.repeat(np.arange(4) / 3, K)], 1), f, atas))
    i = np.unique(F[G == 'helper-tongue']); f = F[G == 'helper-tongue']; mp = {a: b for b, a in enumerate(i)}; f = np.vectorize(mp.get)(f); v = s.V[i]; out.append((v, normal(v, f), np.stack([np.full(len(v), 0.92), np.full(len(v), 0.5)], 1), f, -1))
    V, N, U, FF, o = [], [], [], [], 0; D = {n: [] for n in s.D}; ib = np.unique(F[G == 'helper-lower-teeth']); ia = np.unique(F[G == 'helper-upper-teeth'])
    for v, n, uv, f, at in out:
        V.append(v); N.append(n); U.append(uv); FF.append(f + o); o += len(v)
        for m in s.D:
            j = ia if at > 0 else ib; X = np.c_[s.V[j], np.ones(len(j))]; M = np.linalg.lstsq(X, s.D[m][j], rcond=1e-6)[0]; D[m].append(np.c_[v, np.ones(len(v))] @ M)
    return dict(v=np.vstack(V), n=np.vstack(N), uv=np.vstack(U), f=np.vstack(FF), d={n: np.vstack(d) for n, d in D.items()})


if __name__ == '__main__':
    t0 = time.time(); K_ = sys.argv[1]; os.makedirs(K_, exist_ok=True); s = Kepala(); i, H = s.jaring(s.kp1, s.V1, s.D, s.W1); H['uv'] = warp(H['uv']); print('segi wajah', len(H['f']), 'titik', len(H['v']), round(time.time() - t0, 1))
    np.savez_compressed(K_ + '/kepala.npz', **{f'{b}_{k}': v for b, q in (('wajah', H),) for k, v in q.items() if k != 'd'}, **{f'wajah_d_{n}': d.astype('f4') for n, d in H['d'].items()})
    B = bulu_mata(s, H); print('bulu', len(B['f'])); T = gigi(s); print('gigi', len(T['f'])); import pickle; pickle.dump(dict(H=H, B=B, T=T, mata=s.mata, K=s.K, S=s.S), open(K_ + '/kepala.pkl', 'wb'))
    if '--tanpa-tekstur' not in sys.argv:
        f3 = segi3(H['f']); m = np.abs(s.V1[:, 1] - s.K['mata']) < 0.5; ff = segi3(s.f1[np.tile(m[s.FB].all(1), 4)]) if False else segi3(s.f1); badan = s.V1; ao = sela(H['v'], H['n'], badan, ff, 24, 0.10); ao = 0.25 + 0.75 * np.clip(ao * 1.15, 0, 1); print('ao', round(time.time() - t0, 1))
        Tg = np.zeros_like(H['v']); D = KN.lukis(H['uv'], f3, H['v'], H['n'], Tg, ao, lambda p: garis_rambut(p, s.K)); KN.simpan(D, K_ + '/T_Nora_Wajah'); print('tekstur', round(time.time() - t0, 1))
