"""Bangun satu tokoh lengkap: tubuh, busana, sepatu, rambut, tekstur, empat tingkat detail. Pakai: python -I tokoh.py keluar nama..."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from busana import *
from alat import *
import rambut as R
import muka as MK
from PIL import Image

_, VT, F0, FT0, G0 = dasar(); BD = G0 == 'body'; FB, FTB = F0[BD], FT0[BD]; W22 = bobot22(); UT = 1024
TOP = (0.0, 0.415, 0.42, 0.565, 0.755); BAWAH = (0.100, 0.130, 0.42, 0.100, 1.0); KEPALA = (0.640, 0.150, 0.0, 0.230, 1.14); TGL = (0.355, 0.0, 0.0, 0.015, 0.95); TGR = (0.560, 0.0, 0.205, 0.015, 0.95)
hexa = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)]) ** 2.2
KULIT = {'terang': ('e3b295', 'c9796a'), 'sedang': ('c99270', 'a8604c'), 'sawo': ('a96f4c', '8a4a3a'), 'gelap': ('6b4330', '5a2f28'), 'pekat': ('472c21', '3f211d')}


def petak(uv, k):
    return (uv - [k[0], k[1]]) * k[4] + [k[2], k[3]]


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Tokoh:
    def __init__(s, nama, K):
        s.nama, s.K = nama, K; s.V = tekuk_jari(bentuk(**K['tubuh'])); s.S = sendi(s.V)
        # bagian dada yang selalu tertutup baju diratakan supaya simpul jaring yang rapat tidak membekas di kain
        L = lap(len(s.V), FB); wl = W22[:, [7, 8, 9, 11, 12, 13]].sum(1); lh = (s.V - s.S['neck_01'][0]) @ np.array([0, 0.93, 0.37]); k = (np.clip((0.4 - wl) / 0.3, 0, 1) * ss(-0.10, -0.15, lh) * ss(0.12, 0.18, s.V[:, 1] - s.S['pelvis'][0][1]) * (s.V[:, 2] > s.S['spine_02'][0][2]))[:, None]; k[13380:] = 0
        for _ in range(60):
            s.V = s.V + 0.5 * k * (L @ s.V - s.V)
        s.N = normal(s.V, FB); s.bv = s.V[:13380]; s.bn = s.N[:13380]; s.pohon = cKDTree(s.bv); s.pohon0 = s.pohon
        V, S = s.V, s.S; s.nk = S['neck_01'][0]; s.pg = S['pelvis'][0][1]; W = W22
        s.wl = W[:, [7, 8, 9, 11, 12, 13]].sum(1); s.wk = W[:, [14, 15, 16, 17, 18, 19, 20, 21]].sum(1)
        def par(p, a, b, c):
            d1 = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); d2 = ((p - b) @ (c - b)) / ((c - b) @ (c - b)); return np.where(d2 > 0, 1 + d2, d1)
        q = lambda k: S[k][0]
        s.la = np.where(V[:, 0] > 0, par(V, q('upperarm_l'), q('lowerarm_l'), q('hand_l')), par(V, q('upperarm_r'), q('lowerarm_r'), q('hand_r')))
        s.lh = (V - s.nk) @ np.array([0, 0.93, 0.37]); s.bagian = []; s.keras = []; s.lap_v, s.lap_n, s.lap_f = s.bv, s.bn, (s.V, FB); s.pasang = np.zeros(len(FB), bool)

    # ---------- busana ----------
    def _segi(s, a):
        return a[FB].mean(1)

    def atas(s, B):
        """Baju: B = {hem (m dari panggul), lengan 0..2, leher (m), longgar, kerut, bahan, kerah, ...}."""
        lg = s._segi(s.wl) > 0.5; y = s._segi(s.V[:, 1]); pil = (y > s.pg + B['hem']) & (s._segi(s.lh) < B.get('leher', 0.03)) & (~lg | (s._segi(s.la) < B['lengan'])) & (s._segi(W22[:, 5]) < 0.3)
        b, i = ambil(s.V, FB, VT, FTB, W22, pil, B['bahan'], 'atas'); ek = np.stack([s.la[i], s.wl[i], s.lh[i]], 1); s.pasang |= pil & (~lg | (s._segi(s.la) < B['lengan'] - 0.12)) & (s._segi(s.lh) < B.get('leher', 0.03) - 0.02)
        return s._jatuh(b, i, B, TOP, 'atas')

    def bawah(s, B):
        y = s._segi(s.V[:, 1]); a = s.S['foot_l'][0][1]; lutut = s.S['calf_l'][0][1]; hem = np.interp(B['kaki'], [0, 1, 2], [s.pg - 0.02, lutut, a + 0.0]) if B['kaki'] < 2 else a - 0.005
        pil = (y > hem) & (y < s.pg + B.get('pinggang', 0.09)) & (s._segi(s.wl) < 0.4) & (s._segi(W22[:, 17] + W22[:, 21]) < 0.05)
        b, i = ambil(s.V, FB, VT, FTB, W22, pil, B['bahan'], 'bawah'); s.pasang |= pil & (y > hem + 0.03)
        return s._jatuh(b, i, B, BAWAH if not s.K.get('rok') else (0.10, 0.13, 0.72, 0.10, 0.49), 'bawah')

    def _jatuh(s, b, i, B, kotak, jenis):
        b.i0 = i; b.v0 = b.v.copy(); K = b.salin(); b = b.belah(); a, inv = satukan(b); fm = inv[b.f]; L = lap(len(a), fm); v = b.v[a]; lg = B.get('longgar', 0.014)
        wl = b.w[:, [7, 8, 9, 11, 12, 13]].sum(1)[a]; wt = 1 - wl; pg = v[:, 1] - s.pg
        for k in range(B.get('ratakan', 40)):
            v = v + 0.6 * (L @ v - v)
            if k % 8 == 7:
                v = di_luar(v, s.pohon, s.lap_v, s.lap_n, 0.004)
        if jenis == 'atas':
            v = s._cembung(v, wl, B)
        n = normal(v, fm); n = n + 1.0 * (L @ n - n); add = lg * (1 + B.get('lengan_longgar', 0.0) * wl)
        if jenis == 'bawah':                                 # pinggang pas, paha dan betis sesuai potongan
            t = np.clip((s.pg + 0.02 - v[:, 1]) / (s.pg - s.S['foot_l'][0][1]), 0, 1); add = lg * np.interp(t, [0, 0.12, 0.5, 1], [0.25, 0.9, 1.0, B.get('ujung', 1.0)])
        else:
            add = add * np.interp(pg, [-0.1, 0.05, 0.3], [B.get('hem_longgar', 1.2), 1.0, 1.0]) * np.interp(s_lh(v, s), [-0.12, 0.0], [1.0, 0.45])
        v = di_luar(v + n * add[:, None], s.pohon, s.lap_v, s.lap_n, 0.006); b.v = v[inv]
        if jenis == 'bawah':
            pin = np.clip((b.v[:, 1] - s.pg - B.get('pinggang', 0.09) + 0.05) / 0.03, 0, 1)
        else:
            pin = np.clip((s_lh(b.v, s) - B.get('leher', 0.03) + 0.05) / 0.03, 0, 1)
            if B.get('karet'):
                pin = np.maximum(pin, 0.6 * np.clip((s.pg + B['hem'] + 0.05 - b.v[:, 1]) / 0.02, 0, 1) * (b.w[:, [7, 8, 9, 11, 12, 13]].sum(1) < 0.5))
        if B.get('kerut', 0.05) > 0:
            r = kain(b, *s.lap_f, pin, susut=-B.get('kerut', 0.05), kaku=B.get('kaku', 8.0), lentur=B.get('lentur', 0.4), langkah=int(os.environ.get('LANGKAH', 26)))
        else:
            r = b
        w = r.v[a]; w = w + 0.35 * (L @ w - w); w = di_luar(w, s.pohon, s.lap_v, s.lap_n, 0.0055); w = s._rapikan_tepi(w, fm, wl, jenis, B); r.v = w[inv]
        r.uv = petak(r.uv, kotak); r.jenis = jenis; r.B = B; r.i0 = i; r.n_dasar = len(K.v); r.f_dasar = K.f; v0 = K.salin().belah().v; r.v0 = v0
        la = np.zeros((len(K.v), 3)); la[:] = np.stack([s.la[i], s.wl[i], s.lh[i]], 1); q = Bagian(la, K.f, K.uv, K.w, 0).belah(); r.ek = q.v
        s.bagian.append(r); s._tambah_lapis(r); return r

    def _tambah_lapis(s, r):
        a, inv = satukan(r); f = inv[r.f]; f = f[[len(set(q)) == 4 for q in f]]; v = r.v[a]; n = normal(v, f); s.lap_v = np.vstack([s.lap_v, v]); s.lap_n = np.vstack([s.lap_n, n]); s.pohon = cKDTree(s.lap_v); V, F = s.lap_f; s.lap_f = (np.vstack([V, v]), np.vstack([F, f + len(V)]))

    def _cembung(s, v, wl, B):
        """Badan baju membentang lurus di atas lekuk punggung, dada, dan pinggul: jari-jari mengikuti selubung cembung tiap irisan."""
        m = (s.wl[:13380] < 0.3); T = s.bv[m]; c = np.array([0, s.S['spine_02'][0][2] + 0.01]); P = v.copy(); az = np.linspace(-np.pi, np.pi, 73); ys = np.arange(s.pg - 0.12, s.nk[1], 0.02); H = np.zeros((len(ys), 73)); D = np.stack([np.sin(az), np.cos(az)], 1)
        for i, y in enumerate(ys):
            q = T[np.abs(T[:, 1] - y) < 0.022][:, [0, 2]] - c; h = (q @ D.T).max(0) if len(q) else np.zeros(73); d = az[:, None] - az[None]; k = np.cos(d); H[i] = np.where(k > 0.2, h[None] / np.maximum(k, 0.2), 9).min(1)
        H = nd.gaussian_filter(H, (1.0, 1.0), mode=('nearest', 'wrap')); q = v[:, [0, 2]] - c; a = np.arctan2(q[:, 0], q[:, 1]); r = np.hypot(*q.T); hr = nd.map_coordinates(H, [np.clip((v[:, 1] - ys[0]) / 0.02, 0, len(ys) - 1), (a + np.pi) / (2 * np.pi) * 72], order=1, mode='nearest')
        lh = s_lh(v, s); k = np.clip((0.35 - wl) / 0.3, 0, 1) * ss(-0.09, -0.16, lh) * np.where(np.abs(v[:, 0]) > 0.13, ss(-0.16, -0.26, lh), 1.0); rb = r + k * np.maximum(hr * 0.985 - r, 0); P[:, 0] = c[0] + q[:, 0] / r * rb; P[:, 2] = c[1] + q[:, 1] / r * rb; return P

    def _rapikan_tepi(s, v, f, wl, jenis, B):
        """Ujung kain dibuat rata di bidangnya."""
        g = f[[len(set(q)) == 4 for q in f]]; v = v.copy()
        for x in lingkar(g):
            if len(x) < 24:
                continue
            c = v[x].mean(0)
            if jenis == 'atas' and c[1] > s.nk[1] - 0.12 and abs(c[0]) < 0.05:
                n = np.array([0, 0.95, 0.30])
            elif jenis == 'atas' and abs(c[0]) > 0.12:
                sd = '_l' if c[0] > 0 else '_r'; n = s.S['hand' + sd][0] - s.S['lowerarm' + sd][0] if B['lengan'] > 1 else s.S['lowerarm' + sd][0] - s.S['upperarm' + sd][0]
            else:
                n = np.array([0, 1.0, 0])
            n = n / np.linalg.norm(n); v[x] -= ((v[x] - c) @ n)[:, None] * n * 0.9
        return v

    def rok(s, B):
        """Rok atau bagian bawah mantel dari tabung rok MakeHuman, digantung dari pinggang lalu dijatuhkan."""
        p = (G0 == 'helper-skirt'); f = F0[p]; u, inv = np.unique(f, return_inverse=True); f = inv.reshape(f.shape); v = s.V[u].copy(); y0 = v[:, 1].max(); t = (y0 - v[:, 1]) / (y0 - v[:, 1].min())
        atas_ = s.pg + B.get('pinggang', 0.09); hem = np.interp(B['kaki'], [0, 1, 2], [s.pg, s.S['calf_l'][0][1], s.S['foot_l'][0][1]]); c = np.array([0, 0, s.S['pelvis'][0][2]])
        a = np.arctan2(v[:, 0], v[:, 2] - c[2]); v[:, 1] = atas_ + (v[:, 1] - y0) / (y0 - v[:, 1].min()) * (atas_ - hem)
        # jari-jari di tiap tinggi mengikuti tubuh lalu melebar
        dalam = s.bv[(s.wl[:13380] < 0.3)]; 
        for k in range(len(v)):
            q = dalam[np.abs(dalam[:, 1] - v[k, 1]) < 0.03]
            if len(q):
                dd = np.array([np.sin(a[k]), np.cos(a[k])]); rr = ((q[:, [0, 2]] - [0, c[2]]) @ dd).max() + B.get('longgar', 0.012)
                v[k, 0] = dd[0] * rr; v[k, 2] = c[2] + dd[1] * rr
        tt = np.clip((atas_ - v[:, 1]) / (atas_ - hem), 0, 1); m = tt > 0.32; dr = np.stack([np.sin(a), 0 * a, np.cos(a)], 1); rr0 = np.hypot(v[:, 0], v[:, 2] - c[2]); rmax = {}
        for k in np.argsort(-v[:, 1]):                       # tidak pernah mengecil ke bawah
            z = int(np.round(np.degrees(a[k]) / 12)); rmax[z] = max(rmax.get(z, 0) * 1.0, rr0[k]); rr0[k] = rmax[z]
        rr0 = rr0 * (1 + B.get('lebar', 0.12) * tt); v[:, 0] = np.sin(a) * rr0; v[:, 2] = c[2] + np.cos(a) * rr0
        uv = np.stack([0.42 + 0.29 * (a / (2 * np.pi) + 0.5), 0.10 + 0.45 * (1 - tt)], 1); w = np.zeros((len(v), 22)); k = np.clip((s.pg - 0.05 - v[:, 1]) / 0.35, 0, 1) * 0.75; sisi = ss(-0.09, 0.09, v[:, 0])
        w[:, 0] = 1 - k; bt = np.clip((s.S['calf_l'][0][1] + 0.06 - v[:, 1]) / 0.2, 0, 1) * 0.6; w[:, 14] = k * sisi * (1 - bt); w[:, 18] = k * (1 - sisi) * (1 - bt); w[:, 15] = k * sisi * bt; w[:, 19] = k * (1 - sisi) * bt
        # pecah di sambungan belakang supaya UV tidak terlipat
        b = _pecah_putar(Bagian(v, f, uv, w, B['bahan'], 'rok'), 0.42, 0.71); b.i0 = None; K = b.salin(); b = b.belah(); v0 = b.v.copy(); pin = np.clip((b.v[:, 1] - atas_ + 0.05) / 0.03, 0, 1)
        r = kain(b, *s.lap_f, pin, susut=-B.get('kerut', 0.05), lentur=0.25, langkah=int(os.environ.get('LANGKAH', 26))); r.uv = b.uv; r.v0 = v0; r.ek = np.zeros((len(v0), 3)); r.jenis = 'rok'; r.B = B; r.f_dasar = K.f; r.n_dasar = len(K.v); s.bagian.append(r); s._tambah_lapis(r); return r

    def lapis_tepi(s, r):
        """Tebal kain di tiap ujung, manset, dan kerah."""
        a, inv = satukan(r); jh = Bagian(r.v[a], inv[r.f], r.uv[a], r.w[a], r.bahan); jh.f = jh.f[[len(set(q)) == 4 for q in jh.f]]; out = []; kr = r.B.get('kerah', 'kaos') if r.jenis == 'atas' else None
        L = lingkar(jh.f); L = [x for x in L if len(x) > 24]
        for x in L:
            c = jh.v[x].mean(0); leher = r.jenis == 'atas' and c[1] > s.nk[1] - 0.12 and abs(c[0]) < 0.05; ujung = r.jenis == 'atas' and abs(c[0]) > 0.12; x = x[::2]
            if leher:
                pr = {'kaos': [(-0.004, 0.0015), (0.006, 0.004), (0.014, 0.001), (0.012, -0.006), (-0.01, -0.007)], 'kemeja': [(-0.004, 0.002), (0.018, 0.002), (0.034, -0.001), (0.036, 0.007), (0.018, 0.014), (-0.012, 0.018), (-0.013, 0.014)],
                      'jaket': [(-0.004, 0.002), (0.020, 0.007), (0.042, 0.007), (0.046, 0.002), (0.040, -0.003), (0.0, -0.004)], 'turtle': [(-0.004, 0.002), (0.02, 0.007), (0.045, 0.004), (0.05, 0.009), (0.02, 0.015), (0.004, 0.012)],
                      'hoodie': [(-0.004, 0.002), (0.012, 0.010), (0.026, 0.012), (0.030, 0.004), (0.02, -0.004), (0.0, -0.005)]}[kr]
            elif ujung and r.B.get('manset'):
                pr = [(-0.004, 0.001), (0.004, 0.004), (0.05, 0.002), (0.054, -0.002), (0.03, -0.006), (0.0, -0.007)]
            elif r.jenis == 'atas' and r.B.get('karet') and not ujung:
                pr = [(-0.004, 0.001), (0.006, 0.004), (0.045, 0.000), (0.05, -0.004), (0.02, -0.008), (0.0, -0.009)]
            else:
                pr = [(0.0, 0.0), (0.003, 0.0005), (0.0035, -0.003), (-0.02, -0.006)]
            sd = '_l' if c[0] > 0 else '_r'; maju = [0, 0.95, 0.30] if leher else s.S['hand' + sd][0] - s.S['lowerarm' + sd][0] if ujung and r.B.get('lengan', 0) > 1 else s.S['lowerarm' + sd][0] - s.S['upperarm' + sd][0] if ujung else [0, -1, 0]
            if r.jenis == 'bawah' and c[1] > s.pg:
                maju = [0, 1, 0]
            t = pita(jh, x, pr, r.bahan, 'tepi', maju); t.ujung = 'leher' if leher else 'lengan' if ujung else 'hem'; out.append(t)
        r.trim = out

    # ---------- benda dari medan jarak ----------
    def sepatu(s, B):
        hs = B.get('sol', 0.022); h = 0.004; out = []
        for sd, sg in (('l', 1), ('r', -1)):
            m = (s.bv[:, 0] * sg > 0) & (s.bv[:, 1] < B['tinggi'] + 0.12) & (s.wl[:13380] < 0.3); P, N = s.bv[m], s.bn[m]; lo = P.min(0) - 0.05; hi = P.max(0) + 0.05; lo[1] = -0.012; hi[1] = B['tinggi'] + 0.02
            d, o, g = medan(P, N, lo, hi, h); arah = s.S['ball_' + sd][1] - s.S['foot_' + sd][0]; arah[1] = 0; arah /= np.linalg.norm(arah); sm = np.array([arah[2], 0, -arah[0]]); jari = s.S['ball_' + sd][1].copy()
            q = g - (jari * [1, 0, 1] + arah * -0.052 + [0, 0.028 + B.get('jari', 0.0), 0]); e = np.sqrt(((q @ sm) / 0.047) ** 2 + (q[..., 1] / (0.030 + B.get('jari', 0))) ** 2 + ((q @ arah) / 0.075) ** 2); d = np.minimum(d, (e - 1) * 0.032)
            d = nd.gaussian_filter(d, 2.0) - B.get('tebal', 0.0045); d = np.maximum(d, -(g[..., 1] + 0.0)); z = (g - P.mean(0)) @ arah; tb = B['tinggi'] + 0.10 * np.clip(-0.02 - z, -0.5, 0.0) * 0 + np.where(B['tinggi'] < 0.12, np.clip(z * -0.12, -0.012, 0.012), 0); d = np.maximum(d, g[..., 1] - tb)
            v, f = isi(d, o, h); v = halus(v, f, 4)
            lantai = nd.gaussian_filter(np.where((g[..., 1] > 0.004) & (g[..., 1] < 0.03), d, 1).min(1), 1.2); sol = np.maximum(lantai - B.get('bibir', 0.0025), 0)[:, None, :]
            G = g[:, :1] * [1, 0, 1]; ys = np.arange(-hs - 0.012, 0.024, h); gy = np.broadcast_to(ys[None, :, None], (d.shape[0], len(ys), d.shape[2])); dd = np.broadcast_to((lantai - B.get('bibir', 0.0025))[:, None, :], gy.shape); zz = np.broadcast_to((((g[:, 0] - P.mean(0)) @ arah))[:, None, :], gy.shape)
            bawah = -hs + (0.012 * ss(0.015, -0.03, zz) * 0 if not B.get('hak') else np.where((zz < -0.005) & (zz > -0.055 - 0.5), 0, B['hak']) * 1.0); atas_ = 0.008 + 0.006 * ss(0.03, 0.12, zz); k = np.maximum(np.maximum(dd, gy - atas_), bawah - gy); v2, f2 = isi(nd.gaussian_filter(k, 0.6), np.array([o[0], ys[0], o[2]]), h)
            wb = lambda p: _bobot_kaki(p, s, sd, arah)
            for vv, ff, n, warna, rg in ((v, f, B.get('segi', 520), B['warna'], B.get('kasar', 0.5)), (v2, f2, 260, B.get('warna_sol', 'e8e4da'), 0.75)):
                r = kurangi(vv, ff, n); c = np.tile(np.r_[hexa(warna), rg], (len(r['v']), 1)); 
                if B.get('hias') and warna == B['warna']:
                    zz2 = (r['v'] - P.mean(0)) @ arah; garis = (np.abs(((zz2 + r['v'][:, 1] * 0.7) % 0.028) - 0.014) < 0.003) & (zz2 > 0.0) & (zz2 < 0.07) & (r['v'][:, 1] > 0.045); c[garis, :3] = hexa(B['hias'])
                r['c'] = c; r['w'] = wb(r['v']); s.keras.append(r)
        s.naik = hs

    def benda(s, v, f, n, warna, kasar, w):
        r = kurangi(v, f, n); r['c'] = np.tile(np.r_[hexa(warna) if isinstance(warna, str) else warna, kasar], (len(r['v']), 1)); r['w'] = w(r['v']) if callable(w) else np.tile(w, (len(r['v']), 1)); s.keras.append(r); return r

    def tudung(s, warna_topeng=0.5):
        """Tudung hoodie yang terlipat di belakang leher."""
        h = 0.005; c = s.nk + np.array([0, 0.012, -0.004]); lo = c - [0.17, 0.16, 0.20]; n = (np.array([0.34, 0.25, 0.32]) / h).astype(int); g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1) * h + lo; q = g - c
        a = np.arctan2(q[..., 0], q[..., 2]); bk = 0.5 - 0.5 * np.cos(a); rj = 0.074 + 0.022 * bk; r = np.hypot(q[..., 0], q[..., 2]); tb = 0.013 + 0.024 * bk ** 1.5; yt = 0.022 - 0.050 * bk ** 2; d = np.sqrt(((r - rj) / 1.0) ** 2 + ((q[..., 1] - yt) / (1 + 0.9 * bk)) ** 2) - tb; d += 0.004 * np.sin(a * 9 + r * 80) * bk; d = nd.gaussian_filter(d, 1.0)
        v, f = isi(d, lo, h); v = halus(v, f, 4); v = di_luar(v, s.pohon0, s.bv, s.bn, 0.012); r = s.benda(v, f, 900, 'f4f4f4', 0.88, s.bobot_dekat); r['topeng'] = warna_topeng

    def bobot_dekat(s, p):
        _, i = s.pohon0.query(p, k=6); return W22[i].mean(1)

    def kerudung(s, B):
        """Hijab: medan jarak kepala, leher, dan bahu yang dihaluskan, dibuka di wajah."""
        m = s.lap_v[:, 1] > s.nk[1] - 0.24; P, N = s.lap_v[m], s.lap_n[m]; m = np.abs(P[:, 0]) < 0.26; P, N = P[m], N[m]; h = 0.0065; d, o, g = medan(P, N, P.min(0) - 0.05, P.max(0) + 0.05, h); d = nd.gaussian_filter(d, 2.4)
        K = s.kep; tb = 0.012 + 0.020 * ss(K['mata'] - 0.03, s.nk[1] - 0.02, g[..., 1]); lip = 0.0035 * np.sin(g[..., 1] * 210 + 14 * derau(g, 0.12) + g[..., 0] * 60) * ss(K['mata'], s.nk[1], g[..., 1]); d = d - tb - lip
        w = K['wajah']; q = g - w; muka = np.sqrt((q[..., 0] / 0.066) ** 2 + (q[..., 1] / 0.092) ** 2) - 1; muka = np.where(q[..., 2] > -0.055, muka * 0.07, 1.0); d = np.maximum(d, -muka); r = np.linalg.norm((g - [0, s.nk[1] - 0.10, s.nk[2] + 0.01]) / [0.215, 0.150, 0.18], axis=-1) - 1; d = np.maximum(d, np.where(g[..., 1] < s.nk[1] - 0.03, r * 0.13, -1)); d = np.maximum(d, (s.nk[1] - 0.21) - g[..., 1])
        v, f = isi(d, o, h); v = halus(v, f, 5); s.benda(v, f, 2600, B['warna'], 0.85, s.bobot_dekat)

    def topi(s, B):
        K = s.kep; m = (s.bv[:, 1] > K['mata'] + 0.01) & (W22[:13380, 5] > 0.6) & (np.abs(s.bv[:, 0]) < 0.082); P, N = s.bv[m], s.bn[m]; h = 0.004; lo = P.min(0) - 0.03; hi = P.max(0) + [0.03, 0.03, 0.12]; d, o, g = medan(P, N, lo, hi, h); d = nd.gaussian_filter(d, 1.8); c = K['pusat']
        z = g[..., 2] - c[2]; bts = K['mata'] + 0.045 + 0.012 * ss(0.05, -0.08, z) * -1; tb = 0.021 if B['jenis'] == 'helm' else 0.013 + 0.010 * ss(0.03, 0.09, g[..., 1] - K['mata'] - 0.03) * (B['jenis'] == 'pet'); k = np.maximum(d - tb, bts - g[..., 1])
        if B['jenis'] == 'helm':                             # helm proyek: rusuk tengah, bibir keliling, dan pet pendek di depan
            k = k - 0.004 * np.exp(-(g[..., 0] / 0.010) ** 2) * ss(-0.10, -0.05, z); lr = np.sqrt((g[..., 0] / 0.106) ** 2 + ((z - 0.012) / np.where(z > 0.012, 0.150, 0.122)) ** 2) - 1; yb = bts + 0.004 - 0.7 * g[..., 0] ** 2 - 0.12 * np.maximum(z - 0.09, 0); k = np.minimum(k, np.maximum(np.maximum(lr * 0.10, np.abs(g[..., 1] - yb) - 0.0026), 0.006 - d))
        if B['jenis'] == 'pet':
            rd = np.sqrt((g[..., 0] / 0.088) ** 2 + ((z - 0.055) / 0.112) ** 2) - 1; yb = bts + 0.004 - 0.9 * g[..., 0] ** 2 - 0.10 * np.maximum(z - 0.08, 0); k = np.minimum(k, np.maximum(np.maximum(rd * 0.08, np.abs(g[..., 1] - yb) - 0.0028), -z + 0.02))
        elif B['jenis'] == 'lebar':
            hi2 = None; rd = np.sqrt((g[..., 0] / 0.17) ** 2 + (z / 0.18) ** 2) - 1; k = np.minimum(k, np.maximum(rd * 0.16, np.abs(g[..., 1] - bts - 0.004 + 0.6 * np.hypot(g[..., 0], z) ** 2 - 0.006) - 0.003))
        k = np.maximum(k, (0.010 if B['jenis'] == 'helm' else 0.005) - nd.gaussian_filter(d, 0.5)); v, f = isi(k, o, h); v = halus(v, f, 3); w = np.zeros(22); w[5] = 1; s.benda(v, f, B.get('segi', 1700 if B['jenis'] == 'helm' else 1100), B['warna'], B.get('kasar', 0.8), w)

    def tas(s, B):
        """Ransel di punggung."""
        c = (s.S['spine_03'][0] + s.S['spine_02'][0]) / 2; m = (np.abs(s.bv[:, 0]) < 0.07) & (np.abs(s.bv[:, 1] - c[1] - 0.08) < 0.1) & (s.bv[:, 2] < c[2]); zb = np.percentile(s.bv[m][:, 2], 5) - 0.02; h = 0.007; lo = np.array([-0.18, c[1] - 0.20, zb - 0.17]); hi = np.array([0.18, c[1] + 0.33, zb + 0.03])
        g = np.stack(np.meshgrid(*[np.arange(lo[i], hi[i], h) for i in range(3)], indexing='ij'), -1); kot = lambda p, b, r: np.linalg.norm(np.maximum(np.abs(p) - b + r, 0), axis=-1) + np.minimum(np.max(np.abs(p) - b + r, -1), 0) - r
        d = kot(g - [0, c[1] + 0.075, zb - 0.06], np.array([0.145, 0.21, 0.065]), 0.045); d = np.minimum(d, kot(g - [0, c[1] - 0.02, zb - 0.125], np.array([0.11, 0.10, 0.03]), 0.022)); d = nd.gaussian_filter(d, 0.8); v, f = isi(d, lo, h); w = np.zeros(22); w[3] = 0.6; w[2] = 0.4; s.benda(v, f, 700, B['warna'], 0.8, w)

    # ---------- kepala ----------
    def siap_kepala(s):
        S, V = s.S, s.V; m = W22[:13380, 5] > 0.7; mt = (V[14598:14670].mean(0) + V[14670:14742].mean(0)) / 2; 
        P = s.bv[m]; s.kep = {'mata': mt[1], 'puncak': P[:, 1].max(), 'pusat': np.array([0, mt[1] + 0.02, S['head'][0][2] - 0.012]), 'wajah': np.array([0, mt[1] - 0.030, mt[2]]), 'mata_l': V[14598:14670], 'mata_r': V[14670:14742]}
        if s.K['rambut'].get('batas'):
            s.kep['batas'] = s.K['rambut']['batas']

    def rambut(s, B):
        K = s.kep; j = B['jenis']; s.helai = None; bl = MK.bulu_mata(s)
        if j in ('hijab', 'botak'):
            s.helai = None; s.bulu = bl; return
        s.bulu = bl
        ft = segi3(FB); kk = R.kulit_kepala(s.V, ft, s.N, K); mk = kk; P, N = R.sebar(s.V, kk, s.N, int(B.get('n', 900) * 1.7), 3); c = K['pusat']; q = P - c; az = np.arctan2(q[:, 0], q[:, 2]); tg = (P[:, 1] - K['mata']) / (K['puncak'] - K['mata']); r = np.random.default_rng(4); belah_ = B.get('belah', 0.03) + 0.006 * (r.random(len(P)) - 0.5)
        def datar(d, n):
            d = d - n * np.einsum('ij,ij->i', d, n)[:, None]; return d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-6)
        bk = c + [0, 0.045, -0.085]                          # pusar atau ikatan
        if j in ('pendek', 'sisir', 'keriting'):
            pj = np.interp(tg, [-0.7, 0.0, 0.35, 1.0], [0.012, 0.018, 0.035, 0.055]) * B.get('panjang', 1.0) * (0.8 + 0.4 * r.random(len(P))); berat = 0.10
            if j == 'sisir':
                ar = lambda p, n, t: datar(np.stack([np.sign(p[:, 0] - belah_) * 0.9 + 0 * p[:, 0], -0.25 + 0 * p[:, 0], np.interp(p[:, 2] - c[2], [-0.08, 0.02, 0.1], [-0.6, -0.4, 0.2])], 1), n) + n * (0.35 * (1 - t))
            else:
                ar = lambda p, n, t: datar(np.stack([(p[:, 0]) * 3.0, -0.35 - 0 * p[:, 0], np.interp(p[:, 2] - c[2], [-0.09, -0.05, 0.1], [-0.5, 0.6, 0.9])], 1), n) + n * (0.55 * (1 - t) if j == 'pendek' else 1.2)
            V_, n_, uv, f, t = R.kartu(P, N, ar, pj, 0.0135, 3, 0.012 * B.get('tebal', 1.0), s.bv, s.bn, berat, B.get('ikal', 0.12 if j != 'keriting' else 0.9), rekat=0.35 if j == 'sisir' else 0.0)
        else:
            if j in ('kuncir', 'sanggul'):
                ik = c + np.array([0, (-0.005 if s.K.get('topi') else 0.035) if j == 'kuncir' else 0.0, -0.118]); dk = (np.abs(P[:, 0]) < 0.03) & (np.abs(P[:, 1] - ik[1]) < 0.022); ik[2] = (P[dk, 2].min() if dk.any() else ik[2]) - 0.005      # ikatan menempel di belakang kepala tokoh ini, bukan di jarak tetap
                pj = np.linalg.norm(P - ik, axis=1); pj = pj * (1.02 + 0.40 * (pj / 0.2) ** 2) + 0.006; ar = lambda p, n, t: datar(ik - p, n) * (1 - 0.0) + n * 0.10 * (1 - t); V_, n_, uv, f, t = R.kartu(P, N, ar, pj, 0.0165, 6, 0.006, s.bv, s.bn, 0.0, 0.02, anak=6, rekat=0.8)
                u0 = (P - ik) / (np.linalg.norm(P - ik, axis=1, keepdims=True) + 1e-9); v = V_.reshape(len(P), -1, 3) - ik; lw = np.einsum('ijk,ik->ij', v, u0); v = v - np.minimum(lw, 0)[..., None] * u0[:, None]      # helai berhenti di ikatan, tidak mencuat melewatinya
                jw = np.linalg.norm(v, axis=2, keepdims=True); v = np.where((lw[..., None] < 0.02) & (jw > 0.018), v * 0.018 / (jw + 1e-9), v); V_ = (v + ik).reshape(-1, 3)
                M = B.get('n2', 130); a = r.random(M) * 6.28; rr = np.sqrt(r.random(M)) * 0.017; P2 = ik + np.stack([np.cos(a) * rr, np.sin(a) * rr, 0.014 * np.ones(M)], 1); N2 = np.stack([np.cos(a) * 0.6, np.sin(a) * 0.6, -0.7 * np.ones(M)], 1); N2 /= np.linalg.norm(N2, axis=1, keepdims=True)
                if j == 'kuncir':
                    ar2 = lambda p, n, t: np.stack([np.cos(a) * 0.25 * (1 - 1.5 * t), np.sin(a) * 0.2 + 0.25 * (1 - 2.2 * t) - t, -0.9 * (1 - t) + 0.15 * t + 0 * a], 1); X = R.kartu(P2, N2, ar2, B.get('panjang', 0.24) * (0.8 + 0.3 * r.random(M)), 0.022, 6, 0.02, s.bv, s.bn, 0.7, 0.10, 9)
                else:
                    pus = ik + [0, 0.0, -0.032]; ph = r.random(M) * 6.28; u = r.normal(size=(M, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); P2 = pus + u * 0.036; X = R.kartu(P2, u, lambda p, n, t: np.cross(u, np.stack([np.cos(ph), np.sin(ph), 0.4 * np.ones(M)], 1)) - (p - pus) * 12 * t, np.full(M, 0.06), 0.022, 4, 0.0, s.bv - 9, s.bn, 0.0, 0.05, 9); X = (X[0], (X[0] - pus) / np.linalg.norm(X[0] - pus, axis=1, keepdims=True)) + X[2:]
                f = np.vstack([f, X[3] + len(V_)]); V_ = np.vstack([V_, X[0]]); n_ = np.vstack([n_, X[1]]); uv = np.vstack([uv, X[2]]); t = np.r_[t, X[4]]
            else:                                              # bob, panjang: jatuh dari belahan
                uj = {'bob': K['mata'] - 0.13, 'panjang': s.nk[1] - 0.055}[j] + B.get('ujung', 0.0); pj = np.maximum(P[:, 1] - uj, 0.03) * 1.06 + 0.04 * np.clip(tg, 0, 1); pj *= 0.93 + 0.09 * r.random(len(P))
                pin = r.random(len(P)); kiri = np.sign(P[:, 0] - belah_)
                def ar(p, n, t):                               # rebah di kulit kepala dari belahan ke samping, lalu jatuh lurus dan merapat ke leher
                    q = p - c; sisir = datar(np.stack([kiri * 1.0, -0.9 + 0 * kiri, np.interp(q[:, 2], [-0.09, 0.0, 0.07, 0.11], [-0.35, -0.45, -0.75, -1.1])], 1), n) + n * 0.05 * max(0, 1 - 8 * t)
                    lr = np.hypot(q[:, 0], q[:, 2] + 0.02); jr = 0.074 + 0.024 * pin; tarik = np.clip((lr - jr) * 26, 0, 1.6); jt = np.stack([-q[:, 0] / (lr + 1e-6) * tarik, -1 + 0 * lr, -(q[:, 2] + 0.02) / (lr + 1e-6) * tarik - 1.0 * ss(-0.03, 0.06, q[:, 2])], 1)
                    k = ss(0.75, 0.30, n[:, 1])[:, None] * ss(K['mata'] + 0.085, K['mata'] + 0.03, p[:, 1])[:, None]; return sisir * (1 - k) + jt / np.linalg.norm(jt, axis=1, keepdims=True) * k
                m = np.r_[s.wl[:13380] < 0.2, np.abs(s.lap_v[13380:, 0]) < 0.17]; bv, bn = s.lap_v[m], s.lap_n[m]; V_, n_, uv, f, t = R.kartu(P, N, ar, pj, 0.0195, 9 if j == 'panjang' else 7, 0.013, bv, bn, 0.10, B.get('ikal', 0.035), anak=5, rekat=0.12)
                kk = V_.reshape(len(P), -1, 3); x_, y_, z_ = np.abs(kk[..., 0]), kk[..., 1], kk[..., 2]          # kartu yang melintang di muka atau tertelan baju di dada dibuang utuh
                buruk = ((x_ < 0.052) & (y_ < K['mata'] + 0.045) & (y_ > K['mata'] - 0.12) & (z_ > c[2] + 0.045)).any(1) | ((y_ < s.nk[1] - 0.005) & (z_ > s.nk[2] + 0.015)).any(1)
                s.buang = buruk
        if s.K.get('topi'):                                  # helai di balik topi dibuang supaya tidak menembusnya
            z = V_[:, 2] - c[2]; tepi = K['mata'] + 0.045 - 0.012 * ss(0.05, -0.08, z) - 0.003
        else:
            tepi = None
        w = np.zeros((len(V_), 22)); bh = np.clip((s.nk[1] + 0.05 - V_[:, 1]) / 0.12, 0, 1); w[:, 5] = 1 - bh; w[:, 4] = bh * 0.4; w[:, 3] = bh * 0.6
        s.helai = {'v': V_, 'n': n_, 'uv': uv, 'f': f, 't': t, 'w': w, 'tepi': tepi, 'buang': getattr(s, 'buang', None)}

    # ---------- gabung, tekstur ----------
    def kulit(s):
        """Segi tubuh yang tidak tertutup busana."""
        y = s._segi(s.V[:, 1]); tut = s.pasang.copy(); sp = s.K['sepatu']['tinggi']; tut |= (s._segi(W22[:, [16, 17, 20, 21]].sum(1)) > 0.5) & (y < sp + 0.01); tut |= (y < 0.12) & (y < sp + 0.005)
        if s.K.get('rok'):
            hem = np.interp(s.K['rok']['kaki'], [0, 1, 2], [s.pg, s.S['calf_l'][0][1], s.S['foot_l'][0][1]]); tut |= (y > hem + 0.05) & (y < s.pg + 0.1) & (s._segi(s.wl) < 0.4)
        if s.K['rambut']['jenis'] == 'hijab':
            c = s._segi(s.V) if False else s.V[FB].mean(1); q = c - s.kep['wajah']; tut |= (np.sqrt((q[:, 0] / 0.078) ** 2 + (q[:, 1] / 0.104) ** 2) > 1) & (c[:, 1] > s.nk[1] - 0.12) & (s._segi(s.wl) < 0.2)
        cu = VT[FTB].mean(1); kp = (cu[:, 0] > 0.64) & (cu[:, 1] > 0.15) & (cu[:, 1] < 0.83); tl = (cu[:, 1] < 0.2) & (cu[:, 0] > 0.35) & (cu[:, 0] < 0.56); tr = (cu[:, 1] < 0.2) & (cu[:, 0] >= 0.56) & (cu[:, 0] < 0.78); lengan = s._segi(s.wl) > 0.5; out = []; atas_ = (~kp & ~tl & ~tr) & (y > s.pg + 0.05)
        kaki = (~kp & ~tl & ~tr) & ~atas_ & (cu[:, 1] > 0.13) & (cu[:, 0] > 0.09) & (cu[:, 0] < 0.68)
        for m, k, n in ((kp, KEPALA, 'kepala'), (tl, TGL, 'tangan'), (tr, TGR, 'tangan'), (atas_, TOP, 'kulit'), (kaki, BAWAH if not s.K.get('rok') else (0.10, 0.13, 0.72, 0.10, 0.49), 'kulit')):
            m = m & ~tut
            if m.sum() < 8:
                continue
            b, i = ambil(s.V, FB, VT, FTB, W22, m, 'kulit', n); b.uv = MK.warp(b.uv) if n == 'kepala' else petak(b.uv, k); b.n0 = s.N[i]; b.jenis = n; b.v0 = b.v; b.f_dasar = b.f; b.n_dasar = len(b.v); b.ek = np.stack([s.la[i], s.wl[i], s.lh[i]], 1); out.append(b)
        return out


def s_lh(v, s):
    return (v - s.nk) @ np.array([0, 0.93, 0.37])


def _bobot_kaki(p, s, sd, arah):
    a = s.S['ball_' + sd][0]; k = ss(-0.02, 0.02, (p - a) @ arah); w = np.zeros((len(p), 22)); i = TULANG.index('foot_' + sd); w[:, i] = 1 - k; w[:, i + 1] = k; t = ss(s.S['foot_' + sd][0][1] + 0.01, s.S['foot_' + sd][0][1] + 0.09, p[:, 1]); w[:, i] *= 1 - t; w[:, i + 1] *= 1 - t; w[:, i - 1] += t; return w


def _pecah_putar(b, u0, u1):
    """Segi yang melompati sambungan u diberi titik kembar di sisi kanan."""
    u = b.uv[b.f][:, :, 0]; m = np.ptp(u, axis=1) > (u1 - u0) * 0.5; f = b.f.copy(); v, uv, w = [b.v], [b.uv], [b.w]; n = len(b.v); k = {}
    for t in np.where(m)[0]:
        for i in range(4):
            if b.uv[f[t, i], 0] < (u0 + u1) / 2:
                a = f[t, i]
                if a not in k:
                    k[a] = n; n += 1; v.append(b.v[a:a + 1]); uv.append(b.uv[a:a + 1] + [u1 - u0, 0]); w.append(b.w[a:a + 1])
                f[t, i] = k[a]
    return Bagian(np.vstack(v), f, np.vstack(uv), np.vstack(w), b.bahan, b.nama)
