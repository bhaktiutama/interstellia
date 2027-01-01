"""Tiga baju Nora: kerja (jaket teknisi, celana kargo, bot, sabuk alat), harian (sweter rajut, denim, kets), kencan (gaun midi hijau tua, sepatu datar, kalung kawat lampu).
Kain dipotong dari permukaan tubuh dan dijatuhkan dengan simulasi kain Blender (orang/busana.py). python -E -s busana_nora.py folder kerja|harian|kencan"""
import os
import pickle
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'orang'))
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import tekstur as TX
from tokoh import Tokoh, FB, W22
from busana import satukan, Bagian
from alat import raster, segi3, sela, derau
from bentuk_nora import *

NB = 2048
BOT = dict(tinggi=0.150, warna='4a3524', warna_sol='17120e', sol=0.030, kasar=0.55, tebal=0.0055, segi=1500); KETS = dict(tinggi=0.080, warna='e6e2d8', warna_sol='f2efe6', sol=0.026, jari=0.002, segi=1500); DATAR = dict(tinggi=0.058, warna='33201a', warna_sol='15100d', sol=0.014, kasar=0.32, tebal=0.0026, segi=1500)
BAJU = {
    'kerja': dict(rambut={'jenis': 'ikat'}, atas=dict(bahan='jaket', hem=-0.030, lengan=1.95, leher=0.030, longgar=0.021, kerut=0.075, kerah='jaket', manset=True, karet=True, kaku=11.0, lentur=0.9, warna='33485a'), bawah=dict(bahan='katun', kaki=2, longgar=0.017, kerut=0.065, ujung=1.25, kaku=10.0, lentur=0.7, warna='3a352c', sabuk='2a1d13'), sepatu=BOT),
    'harian': dict(rambut={'jenis': 'urai'}, atas=dict(bahan='rajut', hem=-0.045, lengan=1.96, leher=0.026, longgar=0.024, kerut=0.085, kerah='turtle', manset=True, karet=True, kaku=5.0, lentur=0.6, warna='d8c9b0'), bawah=dict(bahan='denim', kaki=2, longgar=0.0065, kerut=0.045, ujung=1.05, warna='3b5270'), sepatu=KETS),
    'kencan': dict(rambut={'jenis': 'urai'}, atas=dict(bahan='polos', hem=0.055, lengan=0.80, leher=0.004, longgar=0.0085, kerut=0.035, kerah='kaos', kaku=6.0, lentur=0.25, warna='17443f'), rok=dict(bahan='polos', kaki=1.18, pinggang=0.085, longgar=0.0095, lebar=0.52, kerut=0.085, ikut_atas=True, kaku=5.0, lentur=0.15, warna='17443f'), sepatu=DATAR),
}


def tambahan_cat(nama, r, p, w, rg, tn, ek):
    """Rincian yang tidak ada di baju warga: panel, pita pantul, kantong, dan tulisan kecil."""
    ka = lambda k: k[..., None]; hx = TX.hexa; g = lambda d, l: np.exp(-(d / l) ** 2); la, wl, lh = ek[..., 0], ek[..., 1], ek[..., 2]; badan = wl < 0.5; h = np.zeros(p.shape[:-1])
    if nama == 'kerja' and r.jenis == 'atas':
        cat = lambda k, c, w, tn: (w * ka(1 - k) + hx(c) * ka(k), tn * (1 - k)); ss = TX.ss
        yk = badan * ss(-0.112, -0.108, lh); w, tn = cat(yk * 0.96, '1d2933', w, tn); h += 0.25 * g(lh + 0.110, 0.0022) * badan                          # pundak lebih gelap
        sg = (~badan) * ss(0.02, 0.0, np.abs(la - 0.62) - 0.0); pt = (~badan) * ss(0.075, 0.068, np.abs(la - 0.62)); w, tn = cat(pt, 'c9cdc9', w, tn); rg = np.where(pt > 0.5, 0.30, rg)      # pita pantul lengan
        pd = badan * ss(0.013, 0.0115, np.abs(p[..., 1] - r.pg - 0.215)); w, tn = cat(pd, 'c9cdc9', w, tn); rg = np.where(pd > 0.5, 0.30, rg)
        kx = np.abs(p[..., 0] - 0.080) - 0.040; ky = np.abs(p[..., 1] - r.pg - 0.300) - 0.042; dp = badan * (p[..., 2] > 0); k = np.maximum(kx, ky); h -= 0.45 * g(k, 0.0018) * dp; w = w * ka(1 - 0.35 * g(k, 0.0016) * dp); h += 0.5 * ss(0.001, -0.002, k) * dp
        lg = np.hypot(p[..., 0] + 0.080, p[..., 1] - r.pg - 0.305); w, tn = cat(badan * (p[..., 2] > 0) * ss(0.0165, 0.0155, lg) * ss(0.0125, 0.0135, lg), 'd98a2b', w, tn); w, tn = cat(badan * (p[..., 2] > 0) * ss(0.0062, 0.0054, lg), 'd98a2b', w, tn)
    if nama == 'kerja' and r.jenis == 'bawah':
        ss = TX.ss; sis = np.abs(p[..., 0]); y0 = r.lutut + 0.115; ks = np.maximum(np.abs(p[..., 1] - y0) - 0.075, np.abs(p[..., 2] - r.zp) - 0.062) ; sa = ss(0.0, 0.02, sis - r.xp - 0.02); h += 1.6 * ss(0.001, -0.003, ks) * sa; w = w * ka(1 - 0.45 * g(ks, 0.0022) * sa); fl = np.abs(p[..., 1] - y0 - 0.050); w = w * ka(1 - 0.40 * g(fl, 0.0020) * sa * (ks < 0))      # kantong kargo
        lt = np.maximum(np.abs(p[..., 1] - r.lutut) - 0.075, 0.0) + 9 * (p[..., 2] < r.zp - 0.005); w = w * ka(1 - 0.16 * ss(0.002, 0.0, lt)); h += 0.7 * ss(0.002, 0.0, lt)
    return w, rg, tn, h


def licin_dada(s, r, sela_, badan=False):
    """Kain di dada membentang dari puncak ke puncak seperti kain sungguhan, tidak mencetak bentuk tubuh: dihaluskan di sana lalu didorong keluar dari kulit."""
    from scipy.spatial import cKDTree
    a, inv = satukan(r); v = r.v[a].copy(); f = inv[r.f]; n = len(v); e = np.unique(np.sort(np.vstack([np.stack([f[:, i], f[:, (i + 1) % f.shape[1]]], 1) for i in range(f.shape[1])]), 1), axis=0); e = e[e[:, 0] != e[:, 1]]
    import scipy.sparse as sp
    w = 1 / np.maximum(np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1), 1e-4) * 0 + 1; A = sp.csr_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)); A = sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1e-9)) @ A
    ss = TX.ss; y = v[:, 1] - s.pg; wl = r.w[a][:, [7, 8, 9, 11, 12, 13]].sum(1); nr = normal(v, f); m = ss(0.150, 0.225, y) * ss(0.420, 0.350, y) * ss(-0.1, 0.35, nr[:, 2]) * ss(0.5, 0.15, wl) * ss(0.150, 0.115, np.abs(v[:, 0]))
    kul = s.V[:13380]; nk = normal(s.V, FB)[:13380]; dada = kul[:, 1] - s.pg; T = cKDTree(kul)
    for k in range(9):
        for _ in range(28):
            v = v + (A @ v - v) * (m * 0.7)[:, None]
        # bentangkan: titik dada depan tidak boleh lebih cekung daripada rata-rata kiri kanannya
        _, i = T.query(v, k=3); d = np.einsum('ijk,ijk->ij', v[:, None] - kul[i], nk[i]).min(1); v = v + nk[i[:, 0]] * (np.maximum(sela_ - d, 0) * (m > 0.02))[:, None]
    for _ in range(6):
        v = v + (A @ v - v) * (m * 0.6)[:, None]
    if badan:                                                # rajutan tebal tidak melipat tajam: lipatan kecil di bawah dada, pinggang, dan di atas karet diluruskan
        tp, jm = np.unique(np.sort(np.vstack([np.stack([f[:, i], f[:, (i + 1) % f.shape[1]]], 1) for i in range(f.shape[1])]), 1), axis=0, return_counts=True); m2 = ss(-0.040, 0.050, y) * ss(0.440, 0.360, y) * ss(0.55, 0.20, wl); m2[tp[jm == 1].ravel()] = 0      # tepi kain tetap, tempat karetnya menempel
        for k in range(8):
            for _ in range(22):
                v = v + (A @ v - v) * (m2 * 0.65)[:, None]
            _, i = T.query(v, k=3); d = np.einsum('ijk,ijk->ij', v[:, None] - kul[i], nk[i]).min(1); v = v + nk[i[:, 0]] * (np.maximum(sela_ - d, 0) * (m2 > 0.02))[:, None]
        for _ in range(22):
            v = v + (A @ v - v) * (m2 * 0.6)[:, None]
    return v[inv]


def koor_kain(s, v, f, w):
    """Koordinat kain dalam meter per sudut segi: mengelilingi badan, lengan, atau tungkai dan sepanjang sumbunya, supaya rajutan dan tenunannya rata
    di mana pun jaring tubuhnya rapat. Kembali (F, 4, 2)."""
    pc = v[f].mean(1); wb = w[f].mean(1); out = np.zeros((*f.shape, 2)); sisi = np.where(pc[:, 0] > 0, 'l', 'r'); bag = np.zeros(len(f), int); T_ = list(TULANG); ln = [i for i, n in enumerate(T_) if n.startswith(('upperarm', 'lowerarm', 'hand'))]; kk = [i for i, n in enumerate(T_) if n.startswith(('thigh', 'calf', 'foot'))]
    bag[wb[:, ln].sum(1) > 0.5] = 1; bag[(wb[:, kk].sum(1) > 0.62) & (pc[:, 1] < s.pg - 0.055)] = 2
    for b in (0, 1, 2):
        for sd in 'lr':
            m = (bag == b) & (sisi == sd) if b else (bag == 0) & (sd == 'l')
            if not m.any():
                continue
            q = v[f[m]]
            if b == 0:
                o, ax, R = np.array([0, 0, s.S['spine_02'][0][2]]), np.array([0, 1.0, 0]), 0.135
            else:
                a0, a1 = (np.array(s.S['upperarm_' + sd][0]), np.array(s.S['lowerarm_' + sd][1])) if b == 1 else (np.array(s.S['thigh_' + sd][0]), np.array(s.S['calf_' + sd][1])); o, ax, R = a0, -(a1 - a0) / np.linalg.norm(a1 - a0), 0.050 if b == 1 else 0.078
            e1 = np.array([1.0, 0, 0]) - ax * ax[0]; e1 = e1 / np.linalg.norm(e1); e2 = np.cross(e1, ax); d = q - o; a = np.arctan2(d @ e1, d @ e2); tg = np.arctan2(np.sin(a).mean(1), np.cos(a).mean(1))[:, None]; a = tg + np.arctan2(np.sin(a - tg), np.cos(a - tg)); out[m] = np.stack([a * R, d @ ax], -1)
    return out




def bangun(nama, folder):
    t0 = time.time(); K = dict(BAJU[nama], tubuh=TUBUH, nama='nora', kulit='terang'); sim = f'{folder}/sim_{nama}.pkl'; TX.UT = NB
    s = Tokoh('nora', K); s.siap_kepala()
    if os.path.exists(sim):
        s.bagian, s.keras, s.pasang, s.naik = pickle.load(open(sim, 'rb'))
    else:
        for j in ('bawah', 'rok', 'atas'):
            if K.get(j):
                getattr(s, j)(K[j]); print(j, round(time.time() - t0, 1), flush=True)
        for r in s.bagian:
            s.lapis_tepi(r)
        s.sepatu(K['sepatu']); pickle.dump((s.bagian, s.keras, s.pasang, s.naik), open(sim, 'wb')); print('kain', round(time.time() - t0, 1), flush=True)
    for r in s.bagian:
        if r.jenis == 'atas':
            r.v = licin_dada(s, r, {'kerja': 0.012, 'harian': 0.018, 'kencan': 0.004}[nama], nama == 'harian')
    s.V = s.V + geser(s.V, RAUT); lut = s.S['calf_l'][0]; out = []; C = np.zeros((NB, NB, 3), np.float32); NX = np.zeros((NB, NB, 2), np.float32); RG = np.full((NB, NB), 0.85, np.float32); ada = np.zeros((NB, NB), bool); BH = np.zeros((NB, NB), np.float32)
    VA = np.vstack([s.V[:13380]] + [r.v for r in s.bagian]); of = np.cumsum([13380] + [len(r.v) for r in s.bagian]); FA = np.vstack([segi3(FB)] + [segi3(r.f) + of[i] for i, r in enumerate(s.bagian)])
    kode = {'jaket': 0.25, 'katun': 0.25, 'denim': 0.5, 'rajut': 0.75, 'polos': 1.0}

    def tempel(uv, f, at, fn, bhn):
        o, isi = raster(uv, f, at.astype(np.float32), NB, NB); m = isi > 0; ys, xs = np.where(m); y0, y1, x0, x1 = max(ys.min() - 2, 0), ys.max() + 3, max(xs.min() - 2, 0), xs.max() + 3; q = o[y0:y1, x0:x1].astype(np.float64); mm = m[y0:y1, x0:x1]; P = q[..., :3]; w, rg, h = fn(P, q[..., 3:6], q[..., 6:9], q[..., 10:12]); w = w * np.clip(0.35 + 0.65 * q[..., 9:10], 0.05, 1) ** np.array([0.9, 1.0, 1.0])
        px = np.maximum(np.linalg.norm(np.gradient(P, axis=1), axis=2), 1.2e-4); py = np.maximum(np.linalg.norm(np.gradient(P, axis=0), axis=2), 1.2e-4); h = nd.gaussian_filter(h, 0.7) * 1e-3; tp = nd.binary_erosion(mm, iterations=2); a = np.clip(-np.gradient(h, axis=1) / px, -1, 1) * tp; b = np.clip(np.gradient(h, axis=0) / py, -1, 1) * tp; l = np.sqrt(a * a + b * b + 1)
        C[y0:y1, x0:x1][mm] = w[mm]; RG[y0:y1, x0:x1][mm] = rg[mm]; NX[y0:y1, x0:x1][mm] = np.stack([a / l, b / l], -1)[mm]; ada[y0:y1, x0:x1] |= mm; BH[y0:y1, x0:x1][mm] = bhn
    baris = 0
    for i, r in enumerate(s.bagian):
        a, inv = satukan(r); nh = normal(r.v[a], inv[r.f])[inv]; ao = sela(r.v[a] + nh[a] * 0.001, nh[a], VA, FA, 20, 0.12)[inv]; ao = np.clip(ao * 1.2, 0, 1); r.pg = s.pg; r.lutut = lut[1]; r.zp = lut[2]; r.xp = abs(lut[0]); wr = TX.hexa(r.B['warna'])
        def fn(p, n, ek, uv, r=r, u=None):
            bh = r.bahan; r.bahan = 'polos_' if bh == 'polos' else bh; w, rg, tn = TX.lukis_kain(s, r, p, n, ek, uv, u); r.bahan = bh; lum = nd.gaussian_filter(np.clip(w.mean(-1), 0, 2), 0.6); h = 0.55 * np.clip(lum / np.maximum(nd.gaussian_filter(lum, 9), 0.02) - 1, -0.6, 0.3) * (0 if bh == 'polos' else 1); tn = np.asarray(tn, float) * np.ones(w.shape[:2]); w, rg, tn, h2 = tambahan_cat(nama, r, p, w, rg, tn, ek)
            return w * (tn[..., None] * wr + (1 - tn[..., None])), rg, h + h2
        tempel(r.uv, segi3(r.f), np.hstack([r.v0, nh, r.ek, ao[:, None], r.uv]), fn, kode[r.bahan]); out.append(dict(v=r.v, n=nh, uv=r.uv, f=r.f, w=r.w, nama=r.jenis, uk=koor_kain(s, r.v0, r.f, r.w)))
        for t in r.trim:
            t.uv = t.uv.copy(); lo, hi = t.uv.min(0), t.uv.max(0); t.uv = (t.uv - lo) / (hi - lo + 1e-9) * [0.17, 0.020] + [0.425 + 0.19 * (baris % 3), 0.006 + 0.0235 * (baris // 3)]; baris += 1; nt = normal(t.v, t.f); at = np.hstack([t.v, nt, np.zeros((len(t.v), 3)) + [1.9 if t.ujung == 'lengan' else 0, 1.0 if t.ujung == 'lengan' else 0, 0], np.full((len(t.v), 1), 0.85), t.uv])
            tempel(t.uv, segi3(t.f), at, lambda p, n, ek, uv, r=r, t=t, fn=fn: fn(p, n, ek - [0, 0, 1.0 * (t.ujung != 'leher')], uv, r, t.ujung), kode[r.bahan]); out.append(dict(v=t.v, n=nt, uv=t.uv, f=t.f, w=t.w, nama='tepi', uk=koor_kain(s, t.v, t.f, t.w)))
    ii = nd.distance_transform_edt(~ada, return_distances=False, return_indices=True); f_ = lambda a: a[ii[0], ii[1]]; C, NX, RG, BH = f_(C), f_(NX), f_(RG), f_(BH); u8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype('uint8'); NM = nama.capitalize()
    Image.fromarray(np.dstack([u8(np.clip(C, 0, 1) ** (1 / 2.2)), u8(BH)]), 'RGBA').save(f'{folder}/T_Nora_{NM}_warna.png'); Image.fromarray(np.dstack([u8(NX[..., 0] * 0.5 + 0.5), u8(NX[..., 1] * 0.5 + 0.5), u8(RG)])).save(f'{folder}/T_Nora_{NM}_normal.png')
    pickle.dump(dict(kain=out, keras=s.keras, pasang=s.pasang, naik=s.naik), open(f'{folder}/baju_{nama}.pkl', 'wb')); print(nama, 'segi', sum(len(q['f']) for q in out) * 2, 'keras', sum(len(q['f']) for q in s.keras), round(time.time() - t0, 1), flush=True)


if __name__ == '__main__':
    for n in sys.argv[2:]:
        bangun(n, sys.argv[1])
