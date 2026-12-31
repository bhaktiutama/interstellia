"""Barang kecil Nora: kantong alat dan penguji lampu di sabuk, lencana, senter kepala yang dikalungkan (kerja), kalung kawat lampu (kencan, harian), anting titik.
Tiap barang menempel di permukaan baju terdekat dan ikut satu tulang. pasang(nama, V, N, W, K) -> daftar dict(v, n, f, c, w)."""
import numpy as np
from scipy.spatial import cKDTree
from bentuk_nora import normal

sat = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def kotak(a, b, c, e=0.25, n=14):
    """Balok bersudut bulat (superelipsoid) setengah ukuran a, b, c."""
    u = np.linspace(-np.pi, np.pi, 2 * n + 1)[:-1]; v = np.linspace(-np.pi / 2, np.pi / 2, n + 1); p = lambda x, m: np.sign(x) * np.abs(x) ** m; U, Vv = np.meshgrid(u, v); q = np.stack([a * p(np.cos(Vv), e) * p(np.cos(U), e), c * p(np.sin(Vv), e), b * p(np.cos(Vv), e) * p(np.sin(U), e)], -1).reshape(-1, 3)
    m = 2 * n; i = np.arange(n)[:, None] * m; j = np.arange(m); k = (j + 1) % m; f = np.stack([i + j, i + m + j, i + m + k, i + k], -1).reshape(-1, 4); return q, f


def pipa(P, r, n=8, tutup=False):
    """Pipa sepanjang garis P (R, 3), jari-jari r (angka atau larik)."""
    P = np.asarray(P, float); t = sat(np.gradient(P, axis=0) if not tutup else np.roll(P, -1, 0) - np.roll(P, 1, 0)); a = sat(np.cross(t, [0.3, 1, 0.2])); b = np.cross(t, a); w = np.linspace(0, 2 * np.pi, n + 1)[:-1]; r = np.ones(len(P)) * r; q = (P[:, None] + (a[:, None] * np.cos(w)[:, None] + b[:, None] * np.sin(w)[:, None]) * r[:, None, None]).reshape(-1, 3)
    R = len(P); i = np.arange(R if tutup else R - 1)[:, None]; j = np.arange(n); k = (j + 1) % n; i2 = (i + 1) % R; return q, np.stack([i * n + j, i * n + k, i2 * n + k, i2 * n + j], -1).reshape(-1, 4)


def pasang(nama, V, N, W, K, S, naik=0.0):
    T = cKDTree(V); out = []; pg = S['pelvis'][0][1]; lh = S['neck_01'][0][1]; ly = lh; ped = S['head'][0]

    def tambah(q, f, warna, kasar, w, m=None, o=None):
        v = q if m is None else q @ np.array(m) + o; n = normal(v, f)
        if ((v - v.mean(0)) * n).sum() < 0 and m is not None:
            f = f[:, ::-1]; n = -n
        out.append(dict(v=v, n=n, f=f, c=np.tile([*hx(warna), kasar], (len(v), 1)), w=np.tile(w, (len(v), 1))))

    def muka(x, y, depan=True, sudut=None):
        """Titik permukaan terluar pada (x, y), menghadap depan atau menurut sudut (radian dari depan ke kiri Nora)."""
        a = 0.0 if sudut is None else sudut; d = np.array([np.sin(a), 0, np.cos(a)]); m = (np.abs(V[:, 1] - y) < 0.012) & (W[:, [7, 8, 9, 11, 12, 13]].sum(1) < 0.4); q = V[m]; tg = np.array([np.cos(a), 0, -np.sin(a)]); s = np.abs(q @ tg - x) < 0.012; q = q[s]; i = np.flatnonzero(m)[s][np.argmax(q @ d)]; n = sat(N[i] * [1, 0.3, 1]); e = sat(np.cross([0, 1, 0], n)); return V[i], np.array([e, np.cross(n, e), n]), W[i]

    # anting titik kecil di cuping
    for sg in (1, -1):
        m = np.flatnonzero((V[:, 0] * sg > 0.062) & (V[:, 1] > ped[1] - 0.02) & (np.abs(V[:, 2] - ped[2]) < 0.05) & (W[:, 5] > 0.8))
        if len(m):
            i = m[np.argmin(V[m][:, 1] + 0.5 * np.maximum(0.068 - V[m][:, 0] * sg, 0) * 10)]; q, f = kotak(0.0022, 0.0022, 0.0022, 1.0, 6); tambah(q, f, 'd8b26a', 0.22, W[i], np.eye(3), V[i] + N[i] * 0.0012 + [0, 0.004, 0])
    if nama == 'kerja':
        for sd, x in ((1.45, 'k'), (-1.45, 'u')):
            p, B, w = muka(0.0, pg + 0.075, sudut=sd)
            if x == 'k':
                q, f = kotak(0.052, 0.022, 0.066, 0.22); tambah(q, f, '4a2f1c', 0.62, w, B, p + B[2] * 0.021 - [0, 0.030, 0]); q, f = kotak(0.054, 0.0245, 0.022, 0.24); tambah(q, f, '3a2415', 0.55, w, B, p + B[2] * 0.022 + [0, 0.020, 0]); q, f = kotak(0.006, 0.003, 0.006, 0.8, 8); tambah(q, f, 'b8a27a', 0.30, w, B, p + B[2] * 0.046 + [0, 0.008, 0])
                for dx, wr, h in ((-0.030, 'c2502a', 0.030), (-0.006, '20242a', 0.036), (0.020, 'd6a62c', 0.026)):
                    q, f = kotak(0.0075, 0.0075, h, 0.55, 10); tambah(q, f, wr, 0.38, w, B, p + B[0] * dx + B[2] * 0.014 + [0, 0.046 + h * 0.5, 0])
            else:
                q, f = kotak(0.024, 0.014, 0.048, 0.28); tambah(q, f, 'c98f1e', 0.42, w, B, p + B[2] * 0.016 - [0, 0.012, 0]); q, f = kotak(0.0165, 0.003, 0.013, 0.25); tambah(q, f, '27332c', 0.12, w, B, p + B[2] * 0.0295 + [0, 0.014, 0]); q, f = kotak(0.008, 0.004, 0.008, 0.9, 10); tambah(q, f, '1b1d20', 0.4, w, B, p + B[2] * 0.0295 - [0, 0.020, 0])
        p, B, w = muka(0.062, pg + 0.345); q, f = kotak(0.021, 0.0016, 0.030, 0.18); tambah(q, f, 'e9e7df', 0.28, w, B, p + B[2] * 0.004 - [0, 0.004, 0]); q, f = kotak(0.0205, 0.0008, 0.0065, 0.18); tambah(q, f, '1f5a73', 0.28, w, B, p + B[2] * 0.0055 + [0, 0.018, 0]); q, f = kotak(0.0075, 0.0008, 0.0095, 0.35); tambah(q, f, '6d4a38', 0.4, w, B, p + B[2] * 0.0055 - B[0] * 0.009 - [0, 0.002, 0])
        for k in range(3):
            q, f = kotak(0.0062 - 0.001 * k, 0.0006, 0.0010, 0.4, 6); tambah(q, f, '6c737a', 0.5, w, B, p + B[2] * 0.0056 + B[0] * 0.007 + [0, 0.004 - 0.0055 * k, 0])
        q, f = kotak(0.0035, 0.0030, 0.0075, 0.4, 8); tambah(q, f, 'a9adb0', 0.25, w, B, p + B[2] * 0.0052 + [0, 0.033, 0])
    if nama in ('kerja', 'kencan', 'harian'):
        # kalung mengikuti permukaan leher dan dada
        c = np.array([0, ly + (0.010 if nama != 'kencan' else -0.004), S['neck_01'][0][2] + 0.012]); a = np.linspace(0, 2 * np.pi, 121)[:-1]; turun = {'kerja': 0.050, 'kencan': 0.052, 'harian': 0.120}[nama]; g = []
        for t in a:
            d = np.array([np.sin(t), 0, np.cos(t)]); y = c[1] - turun * max(np.cos(t), 0) ** (1.6 if nama != 'harian' else 1.2) + 0.020 * max(-np.cos(t), 0); m = (np.abs(V[:, 1] - y) < 0.014) & (np.abs(np.cross(V - c, d)[:, 1]) < 0.012) & ((V - c) @ d > 0) & (np.abs(V[:, 0]) < 0.12) & ((V - c) @ d < 0.16); r = np.percentile((V[m] - c) @ d, 92) if m.sum() > 2 else np.nan; g.append([r, y])
        g = np.array(g); ok = np.isfinite(g[:, 0]); g[:, 0] = np.interp(a, a[ok], g[ok, 0], period=2 * np.pi); kf = np.exp(-0.5 * (np.arange(-6, 7) / 2.2) ** 2); kf /= kf.sum(); g[:, 0] = np.maximum(np.convolve(np.r_[g[-6:, 0], g[:, 0], g[:6, 0]], kf, 'valid'), 0); P = c + np.stack([np.sin(a) * (g[:, 0] + 0.0016), g[:, 1] - c[1], np.cos(a) * (g[:, 0] + 0.0016)], 1)
        if nama == 'kerja':                               # senter kepala digantung di leher: tali lebar dan kotak lampu
            q, f = pipa(P + sat((P - c) * [1, 0, 1]) * 0.004, 0.0042, 8, True); tambah(q, f, '23262b', 0.8, np.eye(22)[3] * 0.7 + np.eye(22)[4] * 0.3); p = P[0]; B = np.eye(3); w = np.eye(22)[3]; q, f = kotak(0.027, 0.013, 0.017, 0.35); tambah(q, f, '2c3036', 0.45, w, B, p + [0, -0.010, 0.014]); q, f = kotak(0.0125, 0.006, 0.0125, 0.95, 14); tambah(q, f, 'c7cbd0', 0.20, w, B, p + [0, -0.010, 0.025]); q, f = kotak(0.0095, 0.004, 0.0095, 0.95, 14); tambah(q, f, 'f3efdc', 0.12, w, B, p + [0, -0.010, 0.0285])
        else:
            q, f = pipa(P, 0.00055, 6, True); tambah(q, f, 'd2a95c', 0.24, np.eye(22)[3] * 0.75 + np.eye(22)[4] * 0.25); p = P[0] + [0, -0.012, 0.003]; t = np.linspace(0, 1, 90); q, f = pipa(p + np.stack([0.0024 * np.cos(t * 2 * np.pi * 7), (t - 0.5) * 0.015, 0.0024 * np.sin(t * 2 * np.pi * 7)], 1), 0.00042, 5); tambah(q, f, 'e0a24a', 0.20, np.eye(22)[3])      # gulungan kawat pijar dari lampu pertama yang ia betulkan
            for y in (-0.0085, 0.0085):
                q, f = kotak(0.0033, 0.0033, 0.0012, 0.8, 8); tambah(q, f, 'c79a4e', 0.22, np.eye(22)[3], np.eye(3), p + [0, y, 0])
    return out
