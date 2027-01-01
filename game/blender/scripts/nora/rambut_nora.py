"""Rambut Nora: helai pemandu ditumbuhkan dari kulit kepala mengikuti belahan, berat, dan bentuk kepala, lalu tiap pemandu menjadi kartu berisi puluhan helai halus.
Dua tatanan: 'urai' (bergelombang sampai tulang selangka, belahan kiri) dan 'ikat' (cepol rendah longgar dengan anak rambut lepas)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'orang'))
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from alat import derau, segi3
from rambut import garis_rambut, sebar

sat = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Penumbuh:
    def __init__(s, V, F, N, K, jarak):
        """V, F, N jaring kepala dan badan (sudah berbusana); K ukuran kepala."""
        s.V, s.N, s.K, s.c = V, N, K, K['pusat']; s.T = cKDTree(V); f = segi3(F); s.kulit = f[(garis_rambut(V[f].mean(1), K) > -0.045) & (V[f].mean(1)[:, 1] > K['mata'] - 0.14)]; s.F = f; s.jarak = jarak

    def akar(s, n, bibit, tepi=None, utama=False):
        P, Q = sebar(s.V, s.kulit, s.N, n, bibit)
        if utama:                                            # daerah poni (poni()) tidak ikut rambut utama
            m = (garis_rambut(P, s.K) < 0.14) & (P[:, 1] > s.K['mata'] + 0.060) & (P[:, 2] > s.c[2] + 0.030) & (np.abs(P[:, 0] - 0.02) < 0.050); 
            if utama != 'ikat': m |= (P[:, 2] > s.c[2] + 0.046) & (P[:, 1] < s.K['mata'] + 0.058)
            P, Q = P[~m], Q[~m]      # pelipis depan ditutup poni, tidak ada pangkal helai yang rebah ke belakang di sana
        if tepi:
            g = garis_rambut(P, s.K); m = tepi(P, g) if callable(tepi) else (g > tepi[0]) & (g < tepi[1]); P, Q = P[m], Q[m]
        return P, Q

    def luar(s, p, d):
        """Dorong titik supaya berjarak minimal d dari permukaan."""
        _, i = s.T.query(p, k=4); sd = np.einsum('ijk,ijk->ij', p[:, None] - s.V[i], s.N[i]).max(1); n = s.N[i[:, 0]]; return p + n * np.maximum(d - sd, 0)[:, None], sd, n

    def tumbuh(s, P, N, pj, arah, tebal, ruas=18, luwes=0.45, muka=True):
        """Kembali titik (M, ruas+1, 3) dan normal kartu."""
        M = len(P); s.sd = np.zeros(M); s.busur = np.zeros(M); p = P - N * 0.0015; J = [p]; NN = [N]; d = sat(N * 0.6 + arah(P, N, np.zeros(M), P) * 0.8); L = (pj / ruas)[:, None]; ln = N.copy()
        for k in range(1, ruas + 1):
            t = k / ruas; q = p; s.busur = pj * t
            for _ in range(2):                               # dua langkah halus per ruas
                e = arah(q, ln, np.full(M, t), P); d = sat(d * luwes + e * (1 - luwes)); q = q + d * L * 0.5; q, sd, n = s.luar(q, tebal * min(1.0, 0.25 + k * 0.45)); s.sd = sd; ln = sat(ln * 0.5 + n * 0.5 * ss(0.05, 0.0, sd)[:, None] + ln * 0.5 * ss(0.0, 0.05, sd)[:, None])
                if muka:                                     # wajah tetap terbuka
                    r = q - s.c; dp = ss(0.030, 0.050, r[:, 2]) * ss(s.K['mata'] + 0.050, s.K['mata'] + 0.020, q[:, 1]) * ss(s.K['mata'] - 0.20, s.K['mata'] - 0.13, q[:, 1]); mau = 0.066 + 0.004 * np.sin(P[:, 0] * 900); kur = np.maximum(mau - np.abs(q[:, 0]), 0) * dp; q[:, 0] += np.sign(P[:, 0] + 1e-6 if False else q[:, 0]) * kur
            d = sat(q - p) * 0.6 + d * 0.4; p = q; J.append(p); NN.append(ln)
        return np.stack(J, 1), np.stack(NN, 1)


def gelombang(J, NN, amp, panjang, mulai, fase, acak):
    """Gelombang yang menyebar bersama gumpalnya."""
    s = np.concatenate([np.zeros((len(J), 1)), np.cumsum(np.linalg.norm(np.diff(J, axis=1), axis=2), 1)], 1); t = s / s[:, -1:]; tg = sat(np.gradient(J, axis=1)); sm = sat(np.cross(tg, NN)); k = amp[:, None] * ss(mulai, mulai + 0.35, t); f = fase[:, None] + s * 2 * np.pi / panjang[:, None]
    return J + sm * (k * np.sin(f))[..., None] + sat(np.cross(sm, tg)) * (k * 0.75 * np.sin(f + 1.35 + acak[:, None]))[..., None]


def kartu(J, NN, lebar, jenis, r, miring=0.35, t0=0.0):
    """Pita segi empat berpenampang melengkung (3 titik) sepanjang J."""
    M, R = J.shape[:2]; tg = sat(np.gradient(J, axis=1)); sm = sat(np.cross(tg, NN)); up = sat(np.cross(sm, tg)); a = (r.random((M, 1, 1)) - 0.5) * 2 * miring; sm2 = sm * np.cos(a) + up * np.sin(a); up2 = up * np.cos(a) - sm * np.sin(a); t = np.linspace(0, 1, R)
    lb = lebar[:, None, None] * np.interp(t, [0, 0.12, 0.55, 1], [0.70, 1.0, 1.0, 0.55])[None, :, None]; V = np.stack([J - sm2 * lb / 2, J + up2 * lb * 0.16, J + sm2 * lb / 2], 2); hl = sat(NN + up * 0.15); n = np.stack([sat(hl - sm2 * 0.30), hl, sat(hl + sm2 * 0.30)], 2)      # arah permukaan mengikuti kepala, bukan kemiringan tiap kartu, supaya kilapnya menyambung
    u = (jenis[:, None, None] + np.array([0.02, 0.5, 0.98])[None, None]) / 8 * np.ones((M, R, 3)); v = np.broadcast_to(1 - t[None, :, None], (M, R, 3)); o = np.arange(R - 1)[:, None] * 3 + np.arange(2)[None]; f = np.stack([o, o + 1, o + 4, o + 3], -1).reshape(-1, 4); f = (f[None] + np.arange(M)[:, None, None] * R * 3).reshape(-1, 4)
    return dict(v=V.reshape(-1, 3), n=n.reshape(-1, 3), uv=np.stack([u, v], -1).reshape(-1, 2), f=f, t=np.broadcast_to(np.maximum(t, t0)[None, :, None], (M, R, 3)).ravel(), id=np.repeat(r.random(M), R * 3), tg=np.repeat(tg[:, :, None], 3, 2).reshape(-1, 3))


def lengkung(T, n):
    """Kurva Catmull-Rom (M, k, 3) menjadi n titik berjarak rata."""
    k = T.shape[1]; Q = np.concatenate([2 * T[:, :1] - T[:, 1:2], T, 2 * T[:, -1:] - T[:, -2:-1]], 1); u = np.linspace(0, k - 1 - 1e-6, n * 4); i = u.astype(int); f = (u - i)[None, :, None]; a, b, c, d = (Q[:, i + j] for j in range(4))
    p = 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3); s = np.concatenate([np.zeros((len(p), 1)), np.cumsum(np.linalg.norm(np.diff(p, axis=1), axis=2), 1)], 1); out = np.empty((len(p), n, 3))
    for m in range(len(p)):
        t = np.linspace(0, s[m, -1], n)
        for j in range(3):
            out[m, :, j] = np.interp(t, s[m], p[m, :, j])
    return out


def poni(G, bel, r, banyak=(150, 150, 150, 260), panjang=1.0):
    """Poni tirai: terbelah di belahan, melambung sedikit di dahi, menyapu ke samping melewati ekor alis, lalu jatuh membingkai tulang pipi."""
    K, c = G.K, G.c; my = K['mata']; out = []
    for lapis, nk in enumerate(banyak):
        P, N = G.akar(5200, 31 + lapis, lambda P, g: (g > (0.02 if lapis < 3 else -0.05)) & (g < (0.30 if lapis < 3 else 0.05)) & (P[:, 1] > K['mata'] + 0.056) & (P[:, 2] > c[2] + 0.030) & (np.abs(P[:, 0] - bel) < 0.062)); i = r.permutation(len(P))[:nk]; P, N = P[i], N[i]; M = len(P)
        sg = np.where(P[:, 0] > bel, 1.0, -1.0); u = np.clip(np.abs(P[:, 0] - bel) / 0.060, 0, 1); a = r.random(M); gm = np.round(u * 5 + 0.5 * a) / 5; u2 = 0.35 * u + 0.65 * gm; zm = c[2] + 0.095; o = np.zeros(M)
        samping = np.stack([sg * (0.55 + 0.45 * u), -0.25 - 0.35 * u, 0.75 - 0.55 * u], 1); samping = sat(samping - N * np.einsum('ij,ij->i', samping, N)[:, None]); s1 = P + N * (0.0042 + 0.0016 * lapis) + samping * 0.016
        kn = np.where(sg < 0, 1.0, 0.0)                         # sisi kanan lebih jauh dari belahan: diangkat supaya lewat di atas ekor alis, tidak menutup mata
        s2 = np.stack([bel + sg * (0.022 + 0.034 * u2 + 0.014 * kn), my + 0.036 + 0.018 * kn + 0.012 * (1 - u2) + 0.005 * a, zm + 0.004 - 0.026 * u2], 1)
        s3 = np.stack([sg * (0.050 + 0.020 * u2 + 0.005 * a) + bel * 0.5, my + 0.008 + 0.020 * kn - 0.006 * u2, zm - 0.010 - 0.032 * u2], 1)
        s4 = np.stack([sg * (0.0685 + 0.010 * u2 + 0.004 * a), my - 0.022 + 0.010 * kn - 0.014 * u2, zm - 0.048 - 0.034 * u2], 1)
        s5 = np.stack([sg * (0.0700 + 0.012 * u2 + 0.006 * a), my - (0.052 + 0.030 * u2 + 0.020 * a) * panjang, zm - 0.048 - 0.034 * u2], 1)
        s6 = np.stack([sg * (0.0760 + 0.012 * u2 + 0.010 * a), my - (0.074 + 0.045 * u2 + 0.028 * a) * panjang, zm - 0.044 - 0.034 * u2], 1)
        J = lengkung(np.stack([P - N * 0.0040, s1, s2, s3, s4, s5, s6], 1), 19); ac = r.normal(size=(M, 1, 3)) * np.array([0.0030, 0.0022, 0.0030]) * (1 + lapis * 0.5); J = J + ac * ss(0.0, 0.5, np.linspace(0, 1, 19))[None, :, None]
        for _ in range(14):                                    # kendurkan di permukaan: tanpa ini ruas di ekor alis menembus tulang pelipis dan poninya tampak terpotong rata
            q, _, _ = G.luar(J[:, 3:].reshape(-1, 3), 0.0055); J[:, 3:] = q.reshape(M, -1, 3); J[:, 3:-1] += 0.5 * ((J[:, 2:-2] + J[:, 4:]) / 2 - J[:, 3:-1])
            d = np.concatenate([np.zeros((M, 1)), np.cumsum(np.linalg.norm(np.diff(J[:, 2:], axis=1), axis=2), 1)], 1); d /= d[:, -1:]; tt = np.linspace(0, 1, 17); J[:, 2:] = np.stack([np.stack([np.interp(tt, d[i], J[i, 2:, k]) for k in range(3)], 1) for i in range(M)])
        q = J.reshape(-1, 3); q, _, n = G.luar(q, np.tile(np.interp(np.arange(19), [0, 1, 4, 18], [0.0, 0.0022, 0.0055, 0.0065]) + 0.0012 * lapis, M) + np.repeat(0.018 * np.clip(garis_rambut(P, K), 0, 0.3), 19) * np.tile(ss(0, 3, np.arange(19)), M)); J[:, 1:] = q.reshape(J.shape)[:, 1:]; n = n.reshape(J.shape); tg = sat(np.gradient(J, axis=1)); NN = n.copy()
        for k in range(17, -1, -1):                            # normal dibawa dari ujung ke akar supaya kartu tidak terpuntir saat helai berdiri di akarnya
            a_ = n[:, k] * 0.35 + NN[:, k + 1] * 0.65; NN[:, k] = sat(a_ - tg[:, k] * np.einsum('ij,ij->i', a_, tg[:, k])[:, None])
        ok = ~((np.abs(J[..., 0]) < 0.0600) & (J[..., 1] < my + 0.024) & (J[..., 2] > c[2] + 0.030)).any(1); J, NN, gm, o = J[ok], NN[ok], gm[ok], o[ok]; M = len(J)      # helai yang tersangkut di sudut mata dibuang
        J = gelombang(J, NN, 0.0009 * np.ones(M), 0.085 * np.ones(M), 0.2, gm * 7, 0 * o); out.append(kartu(J, NN, np.array([0.0120, 0.0080, 0.0045, 0.0028])[lapis] * (0.75 + 0.5 * r.random(M)), np.array([[1, 2, 3], [2, 3, 4], [4, 5, 6], [5, 6, 7]][lapis])[r.integers(0, 3, M)], r, 0.30))
    return out


def belah_rapat(G, bel, r, n=900):
    """Lapis pendek yang rebah tepat di kedua sisi belahan, supaya belahannya segaris tipis dan bukan pita kulit kepala."""
    K, c = G.K, G.c; P, N = G.akar(16000, 41, lambda P, g: (g > -0.02) & (P[:, 2] > c[2] - 0.055) & (np.abs(P[:, 0] - bel) < 0.0055)); i = r.permutation(len(P))[:n]; P, N = P[i], N[i]; M = len(P); sg = np.where(P[:, 0] + 0.0012 * np.sin(P[:, 2] * 260) > bel, 1.0, -1.0); t = np.linspace(0, 1, 11); pj = 0.030 + 0.030 * r.random(M)
    mk = np.stack([sg, -0.10 + 0 * sg, 0.35 * r.normal(size=M) + 0.25 * ss(0.0, 0.08, P[:, 2] - c[2])], 1); mk = sat(mk - N * np.einsum('ij,ij->i', mk, N)[:, None]); J = P[:, None] - N[:, None] * 0.001 + mk[:, None] * (pj[:, None] * t[None])[..., None]; q, _, nn = G.luar(J.reshape(-1, 3), 0.0016 + 0.0011 * np.repeat(r.random(M), 11)); n0 = nn.reshape(J.shape); J = q.reshape(J.shape); J[:, 0] = P - N * 0.0008
    return [kartu(J, n0, 0.0062 * (0.7 + 0.6 * r.random(M)), r.integers(0, 3, M), r, 0.08, 0.11)]


def gabung(L):
    o = 0; d = {k: [] for k in L[0]}
    for q in L:
        for k in q:
            d[k].append(q[k] + o if k == 'f' else q[k])
        o += len(q['v'])
    return {k: np.concatenate(v) for k, v in d.items()}


def urai(G, leher_y, rapat=1.0):
    """Terurai bergelombang: belahan di sisi kiri Nora, sisi kanan diselipkan ke belakang telinga."""
    K, c = G.K, G.c; r = np.random.default_rng(12); out = []; bel = 0.020; datar = lambda d, n: sat(d - n * np.einsum('ij,ij->i', d, n)[:, None])

    belahan = lambda P, g: (np.abs(P[:, 0] - bel) < 0.014) & (P[:, 2] > c[2] - 0.05) & (g > 0.0)

    def arah(p, n, t, P):
        """Disisir ke samping di beberapa sentimeter pertama, sesudah itu jatuh oleh beratnya sendiri: menyusuri kepala selama menempel, lurus ke bawah begitu lepas."""
        q = p - c; sg = np.where(P[:, 0] > bel, 1.0, -1.0); dpn = ss(-0.03, 0.055, P[:, 2] - c[2]); atas_ = ss(K['mata'] + 0.030, K['puncak'] - 0.015, P[:, 1]); sisir = np.stack([sg * (0.30 + 0.90 * dpn), 0 * sg, -0.75 + 0.45 * dpn], 1); cw = 1.7 * ss(0.075, 0.015, G.busur) * (0.35 + 0.65 * atas_)
        lekat = ss(0.030, 0.012, G.sd)[:, None]; lr = np.hypot(q[:, 0], q[:, 2] + 0.02); masuk = 0.10 + 0.10 * ss(0.095, 0.125, lr); kanan = (sg < 0) * ss(0.0, 0.05, P[:, 2] - c[2]) * ss(K['mata'] - 0.10, K['mata'] + 0.01, p[:, 1]) * ss(0.055, 0.075, np.abs(q[:, 0]))
        turun = np.stack([-q[:, 0] / (lr + 1e-6) * masuk, -1 + 0 * lr, -(q[:, 2] + 0.02) / (lr + 1e-6) * masuk - 0.45 * kanan], 1); e = turun + sisir * cw[:, None]; return sat(datar(e, n) * lekat + e * (1 - lekat) + 1e-6)
    for nk, bb, tb, lbr, jns, tepi, amp in ((420, 1, 0.0030, 0.0210, (0, 1), (0.05, 9), 0.0030), (420, 2, 0.0060, 0.0160, (1, 2, 3), (0.04, 9), 0.0042), (330, 3, 0.0090, 0.0115, (3, 4), (0.02, 9), 0.0055), (520, 4, 0.0034, 0.0080, (3, 4, 5), (-0.01, 0.12), 0.0040), (420, 6, 0.0024, 0.0050, (5, 6), (-0.035, 0.05), 0.0030), (110, 5, 0.0125, 0.0055, (6, 7), None, 0.0070), (2600, 8, 0.0026, 0.0075, (2, 3, 4), belahan, 0.0030)):
        P, N = G.akar(int(nk * rapat), bb, tepi, not callable(tepi)); uj = leher_y - 0.070 + 0.030 * r.random(len(P)) + 0.030 * ss(-0.02, 0.08, P[:, 2] - c[2]); pj = np.maximum(P[:, 1] - uj, 0.06) * 1.10 + 0.055 * ss(K['mata'], K['puncak'], P[:, 1]); pj = pj * (0.90 + 0.14 * r.random(len(P))); J, NN = G.tumbuh(P, N, pj, arah, tb + 0.002 * r.random(), 18)
        gm = derau(P, 0.028, 1, 3.0) * 9 + (P[:, 0] > bel) * 2.0; J = gelombang(J, NN, 1.9 * amp * (0.7 + 0.6 * r.random(len(P))), 0.104 + 0.020 * derau(P, 0.05, 1, 1.0), 0.26, gm + 0.35 * r.normal(size=len(P)), 0.4 * r.normal(size=len(P))); s0 = J.shape; Q, _, _ = G.luar(J.reshape(-1, 3), 0.0018); J = Q.reshape(s0)
        out.append(kartu(J, NN, lbr * (0.75 + 0.5 * r.random(len(P))), np.array(jns)[r.integers(0, len(jns), len(P))], r, 0.35, 0.11 if callable(tepi) else 0.0))
    return gabung(out + poni(G, bel, r, panjang=1.10) + belah_rapat(G, bel, r))


def ikat(G, leher_y, rapat=1.0):
    """Cepol rendah di tengkuk: semua helai ditarik longgar ke ikatan, cepol dililit, anak rambut lepas di pelipis dan tengkuk."""
    K, c = G.K, G.c; r = np.random.default_rng(13); out = []; ik = c + np.array([0.0, -0.040, -0.106]); datar = lambda d, n: sat(d - n * np.einsum('ij,ij->i', d, n)[:, None]); bel = 0.020

    belahan = lambda P, g: (np.abs(P[:, 0] - bel) < 0.014) & (P[:, 2] > c[2] - 0.02) & (g > 0.0)

    pelipis = lambda P, g: (g > -0.095) & (g < 0.060) & (np.abs(P[:, 0]) > 0.045) & (P[:, 1] > K['mata'] + 0.006) & (P[:, 2] > c[2] - 0.045)

    def arah(p, n, t, P):
        dpn = ss(0.02, 0.09, P[:, 2] - c[2]) * ss(0.090, 0.020, G.busur); sg = np.where(P[:, 0] > bel, 1.0, -1.0); e = sat(ik - p) + np.stack([sg * 0.9 * dpn, 0 * dpn, -0.35 * dpn], 1); lekat = ss(0.020, 0.008, G.sd)[:, None]
        return sat(datar(e, n) * lekat + (e - n * 0.5) * (1 - lekat) + 1e-6)
    for nk, bb, tb, lbr, jns, tepi in ((460, 1, 0.0028, 0.0200, (0, 1), (0.05, 9)), (420, 2, 0.0050, 0.0155, (1, 2), (0.03, 9)), (260, 3, 0.0085, 0.0100, (3, 4), None), (420, 4, 0.0034, 0.0075, (3, 4, 5), (-0.01, 0.12)), (380, 7, 0.0022, 0.0048, (5, 6), (-0.035, 0.05)), (2600, 8, 0.0024, 0.0070, (2, 3, 4), belahan), (6000, 9, 0.0030, 0.0130, (1, 2, 3), pelipis)):
        P, N = G.akar(int(nk * rapat), bb, tepi, False if callable(tepi) else 'ikat'); jr = np.linalg.norm(P - ik, axis=1); m = jr > 0.018; P, N, jr = P[m], N[m], jr[m]; pj = jr * (1.04 + 0.42 * (jr / 0.2) ** 2); J, NN = G.tumbuh(P, N, pj, arah, tb, 14, 0.35, False); w = ss(0.55, 1.0, np.linspace(0, 1, 15))[None, :, None]; tuju = ik + sat(J[:, -1:] - ik) * 0.010; J = J * (1 - w) + (J + (tuju - J[:, -1:])) * w
        J = gelombang(J, NN, 0.0016 * np.ones(len(P)), 0.07 * np.ones(len(P)), 0.1, derau(P, 0.02, 1, 3.0) * 9, 0 * P[:, 0]); s0 = J.shape; Q, _, _ = G.luar(J.reshape(-1, 3), 0.0014); J = Q.reshape(s0); out.append(kartu(J, NN, lbr * (0.8 + 0.4 * r.random(len(P))), np.array(jns)[r.integers(0, len(jns), len(P))], r, 0.2, 0.11 if callable(tepi) else 0.0))
    # cepol: dua lilitan tali rambut
    pus = ik + [0, -0.004, -0.026]; n = 210; th0 = r.random(n) * 2 * np.pi; ph = r.random(n) * 2 * np.pi; R0, r0 = 0.0200, 0.0165; t = np.linspace(0, 1, 15); a = th0[:, None] + t * 3.6; b = ph[:, None] + t * 2.4; rr = r0 * (0.80 + 0.28 * r.random(n))[:, None]; e1 = np.array([1.0, 0, 0]); e2 = np.array([0, 0.94, 0.34]); e3 = np.cross(e1, e2)
    rad = np.cos(a)[..., None] * e1 + np.sin(a)[..., None] * e2 * 0.86; J = pus + rad * (R0 + rr * np.cos(b))[..., None] + e3 * (rr * np.sin(b))[..., None] * -1; NN = sat(rad * np.cos(b)[..., None] - e3 * np.sin(b)[..., None]); out.append(kartu(J, NN, 0.0125 * (0.7 + 0.5 * r.random(n)), r.integers(0, 4, n), r, 0.25))
    # anak rambut: pelipis, depan telinga, tengkuk
    P, N = G.akar(1500, 6, (-0.02, 0.07)); az = np.abs(np.arctan2(P[:, 0], P[:, 2] - c[2])); m = ((az > 0.55) & (az < 1.25) & (P[:, 1] > K['mata'] + 0.0)) | (P[:, 1] < K['mata'] - 0.055); P, N = P[m], N[m]; i = r.permutation(len(P))[:40]; P, N = P[i], N[i]; depan = P[:, 2] > c[2]; pj = np.where(depan, 0.050 + 0.050 * r.random(len(P)), 0.030 + 0.03 * r.random(len(P)))
    ar = lambda p, n, t, P: sat(np.stack([np.sign(P[:, 0]) * (0.10 - 0.35 * t), 0.10 - 1.5 * t - 0.3, np.where(P[:, 2] > c[2], 0.30 - 0.35 * t, -0.35)], 1) + n * 0.25); J, NN = G.tumbuh(P, N, pj, ar, 0.004, 14, 0.6); J = gelombang(J, NN, 0.0055 * np.ones(len(P)), 0.075 * np.ones(len(P)), 0.15, derau(P, 0.02, 1, 5.0) * 9, 0 * P[:, 0]); out.append(kartu(J, NN, 0.0062 * (0.6 + 0.6 * r.random(len(P))), r.integers(5, 8, len(P)), r))
    return gabung(out + poni(G, bel, r, (120, 130, 130, 240)) + belah_rapat(G, bel, r))


def gambar_helai(p, W=2048, H=1024):
    """Delapan jenis kartu dari rapat ke jarang. R terang helai, G kedalaman (helai belakang gelap), B arah gumpal, A tembus."""
    from PIL import Image
    r = np.random.default_rng(5); y = np.arange(H) / H; w8 = W // 8; al = np.zeros((H, W), np.float32); tr = np.full((H, W), 0.5, np.float32); dl = np.zeros((H, W), np.float32)
    for j in range(8):
        n = [170, 130, 95, 70, 46, 30, 14, 7][j]; gum = np.sort(r.random([5, 6, 7, 6, 5, 4, 3, 2][j])); X = np.arange(w8)[None] + 0.5
        for i in np.arange(n):
            z = i / n; g = gum[r.integers(len(gum))]; c0 = r.uniform(0.05, 0.95); c1 = g * 0.80 + 0.10 + r.normal(0, 0.035); c = (c0 + (c1 - c0) * ss(0.05, 0.75, y) * (0.75 if j < 3 else 0.55)) * w8 + r.uniform(2, 6) * np.sin(y * r.uniform(3, 9) + r.random() * 6) + r.normal(0, 7) * y ** 2; lb = r.uniform(0.75, 1.35) * np.interp(y, [0, 0.06, 0.7, 1.0], [0.6, 1, 0.9, 0.25]); uj = 1 - 0.22 * r.random() ** 2.0; aw = (0.016 if j < 3 else 0.035) * r.random()
            a = np.clip(lb[:, None] - np.abs(X - c[:, None]) + 0.5, 0, 1) * ((y < uj) & (y >= aw))[:, None] * np.clip((uj - y) / 0.05, 0, 1)[:, None] * np.clip((y - aw) / 0.02, 0.35, 1)[:, None]; s = np.s_[:, j * w8:(j + 1) * w8]; v = np.clip(0.5 + 0.17 * r.normal() + 0.08 * np.sin(y * 11 + i), 0.05, 1)[:, None]; al[s] = np.maximum(al[s], a); tr[s] = tr[s] * (1 - a) + v * a; dl[s] = dl[s] * (1 - a) + z * a
    i = nd.distance_transform_edt(al < 0.05, return_distances=False, return_indices=True); tr = tr[i[0], i[1]]; dl = dl[i[0], i[1]]; u8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype('uint8'); Image.fromarray(np.dstack([u8(tr), u8(dl), u8(dl * 0), u8(al)]), 'RGBA').save(p)


if __name__ == '__main__':
    import pickle, time
    from kepala_nora import *
    from bentuk_nora import normal
    t0 = time.time(); K_ = sys.argv[1]; s = Kepala(); q = normal(s.V, s.FB); m = s.V[:13380]; G = Penumbuh(s.V[:13380], s.FB, q[:13380], s.K, 0.003); ly = s.S['neck_01'][0][1]
    R = {'urai': urai(G, ly, 0.85), 'ikat': ikat(G, ly, 0.85)}; pickle.dump(R, open(K_ + '/rambut.pkl', 'wb')); print({k: len(v['f']) * 2 for k, v in R.items()}, round(time.time() - t0, 1)); gambar_helai(K_ + '/T_Nora_Rambut.png'); print(round(time.time() - t0, 1))
