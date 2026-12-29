"""Lukis atlas tokoh (warna + topeng warna busana, normal ruang benda + kasar) dan ekspor empat tingkat detail."""
import hashlib, pickle
from tokoh import *
import muka as MK

def garis(d, w):
    return np.exp(-(d / w) ** 2)


def lukis_kulit(s, p, n, ek, uvk, nama):
    K = s.K; a, b = KULIT[K['kulit']]; a, b = hexa(a), hexa(b); d1 = derau(p, 0.030, 3); d2 = derau(p, 0.006, 2, 5.0); w = a * (0.90 + 0.12 * d1 + 0.10 * d2)[..., None]; rg = np.full(p.shape[:-1], 0.52); ka = lambda k: k[..., None]
    if nama == 'tangan':
        w = w * (1 - 0.18 * ka(garis(derau(p, 0.012, 1) - 0.5, 0.05))); w = w * ka(1.0 - 0.25 * ss(0.62, 0.75, derau(p, 0.02, 1, 2.0))) * 0.96; return w, rg
    if nama != 'kepala':
        return w, rg
    # koordinat gambar wajah: piksel potongan 2048 (lihat catatan): x ke dagu, y ke samping, tengah 698
    x = uvk[..., 0] * 2048 - 1300; y = (1 - uvk[..., 1]) * 2048 - 360; yy = np.abs(y - 698)
    pipi = np.exp(-((x - 480) / 55) ** 2 - ((yy - 105) / 50) ** 2); hid = np.exp(-((x - 485) / 26) ** 2 - (yy / 26) ** 2); dagu = np.exp(-((x - 610) / 40) ** 2 - (yy / 50) ** 2); tl = np.exp(-((x - 435) / 55) ** 2 - ((yy - 291) / 30) ** 2)
    w = w * ka(1 - 0.55 * np.clip(0.55 * pipi + 0.6 * hid + 0.2 * dagu + 0.5 * tl, 0, 1)) + (w * 0.35 + b * 0.75) * ka(0.55 * np.clip(0.55 * pipi + 0.6 * hid + 0.2 * dagu + 0.5 * tl, 0, 1))
    mata = np.exp(-((x - 420) / 17) ** 2 - ((yy - 73) / 36) ** 2); w = w * ka(1 - 0.30 * mata) ; kantung = np.exp(-((x - 446) / 9) ** 2 - ((yy - 70) / 26) ** 2); w = w * ka(1 - 0.14 * kantung)
    if K.get('tua'):
        k = K['tua']; ker = np.abs(np.sin((x - 380) * 0.16 + 1.5 * np.sin(y * 0.03))) ** 6 * ((x > 210) & (x < 372) & (yy < 130)); lp = garis(yy - (42 + (x - 500) * 0.55), 4.0) * ((x > 498) & (x < 585)); w = w * ka(1 - k * (0.16 * ker + 0.25 * lp)); w = w * ka(1 - k * 0.22 * ss(0.68, 0.8, derau(p, 0.011, 1, 3.0)))
    # bibir: atas dan bawah dengan busur
    t = np.clip(yy / 49, 0, 1); ats = 563 - (19 - 5 * np.exp(-((yy) / 7) ** 2) + 4 * np.exp(-((yy - 12) / 8) ** 2)) * np.sqrt(np.clip(1 - t ** 1.7, 0, 1)); bwh = 563 + 27 * np.sqrt(np.clip(1 - t ** 2.2, 0, 1)); m = ss(-2.5, 2.5, x - ats) * ss(-3, 3, bwh - x) * (yy < 49); lp = b * (1.05 if K['tubuh']['jk'] < 0.5 else 0.92); lp = lp * 0.75 + a * 0.25 if not K.get('gincu') else hexa(K['gincu'])
    lp = lp * (0.85 + 0.3 * ka(derau(p * [8, 1, 1], 0.012, 1))); w = w * ka(1 - 0.85 * m) + lp * ka(0.85 * m); w = w * ka(1 - 0.55 * garis(x - 563 - 1.5, 3.0) * (yy < 48)); rg = rg - 0.16 * m
    # alis: helai miring
    cx = 383 - 10 * np.exp(-((yy - 88) / 26) ** 2) + 6 * ss(88, 120, yy); tb = np.interp(yy, [38, 46, 80, 118, 126], [0, 8.5, 7.5, 3.0, 0]) * K.get('alis', 1.0); hl = 0.35 + 0.9 * derau(np.stack([(yy + (x - cx) * 1.6) * 0.0016, (x - cx) * 0.0003, y * 0], -1), 0.0022, 2); al = ss(1.15, 0.75, np.abs(x - cx) / (tb + 1e-3)) * (yy > 38) * (yy < 126) * hl
    ram = hexa(K['rambut'].get('warna_alis', K['rambut']['warna'])) * 0.7; w = w * ka(1 - 0.82 * al) + ram * ka(0.82 * al)
    # garis bulu mata
    w = w * ka(1 - 0.75 * np.exp(-((x - 409) / 4.0) ** 2) * ss(40, 30, np.abs(yy - 73)) * (0.7 if K['tubuh']['jk'] > 0.5 else 1.0))
    if K.get('janggut'):
        jg = ss(505, 520, x) * ss(735, 690, x) * (1 - ss(150, 215, yy)) ; jg = np.maximum(jg, ss(180, 200, yy) * ss(265, 235, yy) * ss(410, 440, x) * ss(640, 600, x)); jg *= 1 - m; jg *= 1 - 0.9 * np.exp(-((x - 540) / 60) ** 2 - ((yy - 100) / 34) ** 2) * (1 - 0.5 * ss(560, 600, x)); hl = 0.55 + 0.45 * derau(p * [1, 0.35, 1], 0.0022, 2, 9.0); k = K['janggut'] * jg * hl; w = w * ka(1 - k) + ram * 1.1 * ka(k); rg = rg + 0.2 * k
    if K.get('bintik'):
        w = w * ka(1 - K['bintik'] * 0.35 * ss(0.70, 0.78, derau(p, 0.0045, 1, 1.0)) * np.exp(-((x - 465) / 45) ** 2 - (yy / 130) ** 2))
    rg = rg - 0.10 * hid - 0.06 * np.exp(-((x - 280) / 90) ** 2 - (yy / 90) ** 2)
    # kulit kepala berambut
    if K['rambut']['jenis'] not in ('hijab', 'botak'):
        g = R.garis_rambut(p.reshape(-1, 3), s.kep).reshape(p.shape[:-1]); k = ss(-0.10, 0.07, g + 0.14 * (derau(p, 0.009, 2) - 0.5)) * (1 - ss(0.0, 0.012, np.abs(p[..., 0]) - 0.074) * (np.abs(p[..., 1] - s.kep['mata'] + 0.012) < 0.035)); hr = hexa(K['rambut']['warna']) * (0.50 + 0.5 * derau(p * [1, 0.3, 0.3], 0.0035, 2))[..., None]; w = w * ka(1 - k * 0.94) + hr * ka(k * 0.94); rg = rg + 0.12 * k; s._kr = k
    return np.clip(w, 0, 1), rg


def lukis_kain(s, r, p, n, ek, uv, ujung):
    B = r.B; j = r.bahan; la, wl, lh = ek[..., 0], ek[..., 1], ek[..., 2]; sis = np.abs(p[..., 0]); ka = lambda k: k[..., None]; cz = s.S['spine_02'][0][2]; phi = np.arctan2(p[..., 0], p[..., 2] - cz); badan = (wl < 0.5); y = p[..., 1] - s.pg
    d = derau(p, 0.05, 3); w = np.ones(p.shape); w *= (0.95 + 0.10 * d)[..., None]; rg = np.full(p.shape[:-1], 0.86); tn = np.ones(p.shape[:-1]); depan = (np.abs(phi) < 1.5) & badan; hem = B.get('hem', 0)
    smp = garis(np.abs(phi) - 1.57, 0.012) * badan * (lh < -0.2) * (r.jenis == 'atas'); w *= ka(1 - 0.25 * smp)
    tinta = lambda k, c, w, tn: (w * ka(1 - k) + hexa(c) * ka(k), tn * (1 - (k > 0.5)))
    if r.jenis in ('bawah', 'rok') and r.jenis == 'bawah':
        sg = np.where(p[..., 0] > 0, 1, -1); Sx = lambda k: np.interp(p[..., 1], [s.S['foot_l'][0][1], s.S['calf_l'][0][1], s.S['thigh_l'][0][1]], [s.S['foot_l'][0][k], s.S['calf_l'][0][k], s.S['thigh_l'][0][k]]); qx = sis - Sx(0); qz = p[..., 2] - Sx(2); fk = np.arctan2(qx, qz); paha = y < -0.02
        jah = garis(np.abs(fk) - 1.62, 0.030) * paha + garis(np.abs(phi) - 1.62, 0.018) * (~paha); w *= ka(1 - 0.30 * jah)
        if j == 'denim':
            f = np.exp(-((fk - 0.0) / 0.75) ** 2) * (np.exp(-((y + 0.22) / 0.14) ** 2) + 0.7 * np.exp(-((y + 0.45) / 0.07) ** 2)) + 0.5 * (np.abs(phi) > 2.0) * np.exp(-((y - 0.0) / 0.08) ** 2); tw = derau(p * [1, 0.18, 1], 0.004, 2); bs = 0.62 + 0.45 * np.clip(f, 0, 1) + 0.25 * (tw - 0.5); w = np.repeat(ka(bs), 3, 2); lip = ss(0.60, 0.75, derau(p, 0.022, 2, 4.0)); w *= ka(1 - 0.10 * lip); w *= ka(1 + 0.5 * garis(np.abs(np.abs(fk) - 1.62) - 0.06, 0.012) * paha * (derau(p, 0.003) > 0.4))
        if j in ('denim', 'katun'):
            pb = s.pg + B.get('pinggang', 0.09); yb = pb - p[..., 1]; w *= ka(1 - 0.35 * garis(yb - 0.042, 0.0025)); sk = garis(yb - 0.050 - 1.1 * np.clip(0.13 - sis, 0, 1) * 0 - (np.clip(sis - 0.06, 0, 1) * 1.1), 0.004) * (np.abs(phi) < 1.45) * (sis > 0.05) * (yb < 0.16); w *= ka(1 - 0.40 * sk); fl = garis(p[..., 0] - 0.018, 0.0025) * (np.abs(phi) < 1.0) * (yb > 0.04) * (yb < 0.17); w *= ka(1 - 0.25 * fl)
            ks = (np.abs(phi) > 1.9) & (sis > 0.025) & (sis < 0.125) & (yb > 0.08) & (yb < 0.22); tp = np.minimum.reduce([sis - 0.025, 0.125 - sis, yb - 0.08, 0.22 - yb]); w *= ka(1 - 0.35 * garis(tp, 0.003) * ks)
            ikat = (yb < 0.040) & (yb > 0.004); 
            if B.get('sabuk'):
                w, tn = tinta(ikat.astype(float), B['sabuk'], w, tn); rg = np.where(ikat, 0.45, rg); kp = ikat & (np.abs(p[..., 0]) < 0.022) & (np.abs(phi) < 1); w, tn = tinta(kp.astype(float), 'b9b4a8', w, tn); rg = np.where(kp, 0.3, rg)
        if j == 'legging':
            rg = rg - 0.2; w *= ka(1 - 0.12 * jah)
    if j == 'gaun':
        a2 = np.where(badan, phi * 0.16, la * 0.28 + 3.0); q2 = np.stack([a2, p[..., 1]], -1)
        for sk, jr, c, gz in ((0.052, 0.0135, B.get('bunga', 'c9563f'), 1), (0.038, 0.0080, B.get('bunga2', 'e8d9b0'), 6)):    # bunga lima kelopak di sel acak, dengan daun
            sel = np.floor(q2 / sk); h = np.sin(sel @ np.array([127.1, 311.7]) + gz * 17.0) * 43758.5; h = h - np.floor(h); h2 = (h * 57.31) % 1; h3 = (h * 193.7) % 1; pu = (sel + np.stack([0.32 + 0.36 * h, 0.32 + 0.36 * h2], -1)) * sk; e = q2 - pu; r_ = np.hypot(e[..., 0], e[..., 1]); th = np.arctan2(e[..., 1], e[..., 0]) + 6.28 * h3; ada_ = h3 > 0.22; bt = jr * (0.70 + 0.30 * np.abs(np.cos(2.5 * th)))
            dn = np.abs(np.sin(th * 1.0 + 0.6)) ** 6; w, tn = tinta(ss(1.75, 1.55, r_ / jr) * (dn > 0.72) * ada_, '5d6f45', w, tn); w, tn = tinta(ss(1.04, 0.94, r_ / bt) * ada_, c, w, tn); w *= ka(1 - 0.22 * ss(1.0, 0.2, r_ / jr) * ada_); w, tn = tinta(ss(0.30, 0.22, r_ / jr) * ada_, 'e0b23c', w, tn)
    if j == 'kotak':
        g1 = 0.5 + 0.5 * np.sign(np.sin(np.where(badan, phi * 0.17, la * 0.3) * 2 * np.pi / 0.062)); g2 = 0.5 + 0.5 * np.sign(np.sin(np.where(badan, p[..., 1], la * 0.28) * 2 * np.pi / 0.062)); w *= ka(1.05 - 0.38 * g1 - 0.38 * g2); tp = garis(np.sin(np.where(badan, phi * 0.17, la * 0.3) * 2 * np.pi / 0.062 + 0.8), 0.10) + garis(np.sin(p[..., 1] * 2 * np.pi / 0.062 + 0.8), 0.10) * badan; w = w + 0.5 * ka(np.clip(tp, 0, 1)) * 0.5
    if j == 'rajut':
        kl = np.where(badan, phi * 0.16, 0) ; w *= ka(0.92 + 0.12 * np.abs(np.sin(kl * 2 * np.pi / 0.020))) ; rg += 0.08
        if B.get('garis'):
            k = ((p[..., 1] - s.pg) % 0.075 < 0.028) & (lh < -0.10) & badan; w, tn = tinta(k.astype(float), B['garis'], w, tn)
    if j in ('kemeja', 'kotak'):
        d0 = np.abs(p[..., 0]); pk = (d0 < 0.017) & depan; w *= ka(1 + 0.06 * pk); w *= ka(1 - 0.30 * garis(d0 - 0.017, 0.0022) * depan); kc = depan & (np.hypot(p[..., 0], ((p[..., 1] - s.pg) % 0.088) - 0.044) < 0.0058); w, tn = tinta(kc.astype(float), B.get('kancing', 'e6e0d2'), w, tn); rg = np.where(kc, 0.35, rg)
        kx = p[..., 0] - 0.085; ky = p[..., 1] - (s.nk[1] - 0.24); tp = np.minimum.reduce([0.055 - np.abs(kx), 0.062 - np.abs(ky)]); w *= ka(1 - 0.28 * garis(tp, 0.0025) * depan)
    if j in ('hoodie', 'jaket', 'mantel'):
        if B.get('ritsleting', True):
            d0 = np.abs(p[..., 0]); k = (d0 < 0.0048) & depan; gi = 0.5 + 0.5 * np.sign(np.sin(p[..., 1] * 2 * np.pi / 0.007)); w, tn = tinta(k * (0.55 + 0.45 * gi), '8d8d90', w, tn); rg = np.where(k, 0.35, rg); w *= ka(1 - 0.30 * garis(d0 - 0.014, 0.0025) * depan)
        yk = p[..., 1] - (s.pg + hem + 0.05); x1 = 0.055 + 0.42 * np.clip(yk, 0, 0.17); tp = garis(np.abs(p[..., 0]) - 0.145 + 0.45 * np.clip(yk, 0, 0.17), 0.0035) * (yk > 0.02) * (yk < 0.17) * depan; w *= ka(1 - 0.40 * tp)
        if j == 'jaket':
            w *= ka(1 - 0.30 * garis(lh + 0.115, 0.003) * badan); rg -= 0.12
        if j == 'mantel':
            for x0 in (-0.055, 0.055):
                kc = depan & (p[..., 1] < s.nk[1] - 0.10) & (np.hypot(p[..., 0] - x0, ((p[..., 1] - s.pg) % 0.13) - 0.065) < 0.011); w, tn = tinta(kc.astype(float), '2b221c', w, tn)
    if j == 'jas':
        yb = p[..., 1] - (s.pg + 0.13); t = yb / (s.nk[1] - 0.03 - s.pg - 0.13); lb = 0.066 * np.clip(t, 0, 1) ** 0.9; v = (np.abs(p[..., 0]) < lb) & (t > 0) & depan; w, tn = tinta(v.astype(float), B.get('dalam', 'e9e9ea'), w, tn); 
        if B.get('dasi'):
            k = v & (np.abs(p[..., 0]) < 0.018 + 0.016 * np.clip(1 - t, 0, 1)); w, tn = tinta(k.astype(float), B['dasi'], w, tn); rg = np.where(k, 0.5, rg)
        lp = np.abs(p[..., 0]) - lb; kl = (lp > 0) & (lp < 0.050 * np.clip(t * 1.6, 0, 1) * np.clip((1.25 - t) * 2, 0, 1) + 0.006) & (t > 0) & depan; w *= ka(1 - 0.10 * kl); w *= ka(1 - 0.55 * garis(lp, 0.0035) * (t > 0) * depan); w *= ka(1 - 0.42 * garis(lp - 0.050 * np.clip(t * 1.6, 0, 1) * np.clip((1.25 - t) * 2, 0, 1) - 0.006, 0.0025) * (t > 0) * (t < 1.1) * depan)
        w *= ka(1 - 0.45 * garis(p[..., 0], 0.0025) * (t < 0) * depan); kc = depan & (np.hypot(p[..., 0] - 0.012, yb + 0.012) < 0.010); w *= ka(1 - 0.6 * kc); rg -= 0.08; ks = garis(p[..., 1] - s.pg - 0.02, 0.006) * (np.abs(np.abs(p[..., 0]) - 0.115) < 0.055) * depan; w *= ka(1 - 0.35 * ks)
    if B.get('rompi'):                                     # rompi kerja: badan jingga dengan pita pantul
        k = badan & (lh < -0.005) & (sis < 0.175); w, tn = tinta(k.astype(float), 'e2571c', w, tn); pt = k & ((np.abs(y - 0.13) < 0.026) | (np.abs(y - 0.27) < 0.026) | ((np.abs(sis - 0.105) < 0.024) & (y > 0.27))); w, tn = tinta(pt.astype(float), 'd9dcd8', w, tn); rg = np.where(pt, 0.35, rg); w *= ka(1 - 0.5 * garis(p[..., 0], 0.004) * depan)
    if B.get('oto'):                                       # celana kodok: dada dan tali
        b = badan & (((y < 0.36) & (np.abs(phi) < 0.85)) | (y < 0.20) | ((np.abs(sis - 0.085) < 0.022))); c = 'x'; bs = 0.75 + 0.3 * derau(p * [1, 0.2, 1], 0.004, 2); k = b.astype(float); w = w * ka(1 - k) + (hexa(B['oto']) * ka(bs)) * ka(k); tn = tn * (1 - b); tp = garis(np.abs(p[..., 0]) - 0.055, 0.003) * (np.abs(y - 0.27) < 0.05) * depan; w *= ka(1 - 0.4 * tp); kc = depan & (np.hypot(np.abs(p[..., 0]) - 0.085, y - 0.345) < 0.011); w, tn = tinta(kc.astype(float), 'b08d4c', w, tn); rg = np.where(kc, 0.3, rg)
    ikt = B.get('ikat') if r.jenis == 'atas' else s.K['atas'].get('ikat')      # rok di bawahnya ikut dicat di lajur yang sama supaya tidak menembus sebagai bercak
    if ikt and r.jenis in ('atas', 'rok'):
        hem = s.K['atas'].get('hem', 0)
        k = badan * ss(0.052, 0.049, y - hem) * ss(-0.02, -0.01, y - hem); w, tn = tinta(k, ikt, w, tn); rg = rg - 0.3 * k; kp = badan * (np.abs(np.abs(p[..., 0]) - 0.022) < 0.004) * (np.abs(phi) < 1) * (y - hem > 0.004) * (y - hem < 0.046) + badan * (np.abs(np.abs(y - hem - 0.025) - 0.018) < 0.004) * (np.abs(p[..., 0]) < 0.024) * (np.abs(phi) < 1); w, tn = tinta(np.clip(kp, 0, 1).astype(float), 'b08d4c', w, tn)
    if s.K.get('tas') and r.jenis == 'atas':
        k = badan & (np.abs(sis - 0.115 + 0.10 * np.clip(0.30 - y, 0, 0.3)) < 0.021) & (y > 0.10); w, tn = tinta(ss(0.0225, 0.0195, np.abs(sis - 0.115 + 0.10 * np.clip(0.30 - y, 0, 0.3))) * badan * ss(0.09, 0.10, y), s.K['tas']['warna'], w, tn); w *= ka(1 - 0.4 * garis(np.abs(sis - 0.115 + 0.10 * np.clip(0.30 - y, 0, 0.3)) - 0.021, 0.003) * badan * (y > 0.1))
    if ujung is not None:
        if B.get('karet') or r.bahan == 'rajut' or (B.get('manset') and r.bahan != 'kemeja'):
            w *= ka(0.80 + 0.25 * np.abs(np.sin(uv[..., 0] * 2 * np.pi * 60 / 0.17)))
        else:
            w *= 0.95
        if r.bahan == 'jas' and ujung == 'leher':
            w, tn = tinta(np.ones(w.shape[:2]), B.get('dalam', 'e9e9ea'), w, tn)
    return np.clip(w, 0, 1.2), rg, tn


def bangun(nama, K, keluar):
    t0 = time.time(); kunci = hashlib.md5(repr({k: v for k, v in sorted(K.items()) if k in ('tubuh', 'atas', 'bawah', 'rok', 'sepatu', 'tas', 'kaus_kaki')}).encode()).hexdigest()[:10]; sim = f'/tmp/og/simpan/{nama}-{kunci}.pkl'
    if os.path.exists(sim):                                  # kain dijatuhkan sekali saja; wajah dan rambut boleh dicoba berulang
        s = pickle.load(open(sim, 'rb')); s.K = K
    else:
        s = Tokoh(nama, K); s.siap_kepala()
        if K.get('bawah'):
            s.bawah(K['bawah'])
        if K.get('rok'):
            s.rok(K['rok'])
        s.atas(K['atas'])
        for r in s.bagian:
            s.lapis_tepi(r)
        s.sepatu(K['sepatu']); os.makedirs(os.path.dirname(sim), exist_ok=True); pickle.dump(s, open(sim, 'wb'))
    s.V = MK.bentuk_muka(s.V, {**MK.TENANG, **K.get('muka', {})}); s.N = normal(s.V, FB); s.bv = s.V[:13380]; s.bn = s.N[:13380]; s.lap_v = s.lap_v.copy(); s.lap_v[:13380] = s.bv; s.lap_n[:13380] = s.bn; s.pohon0 = cKDTree(s.bv); s.pohon = cKDTree(s.lap_v); s.siap_kepala(); s.rambut(K['rambut'])
    if K['rambut']['jenis'] == 'hijab':
        s.kerudung(K['rambut'])
    if K.get('topi'):
        s.topi(K['topi'])
    if K.get('tas'):
        s.tas(K['tas'])
    if any(r.B.get('kerah') == 'hoodie' for r in s.bagian):
        s.tudung()
    print(nama, 'bentuk', round(time.time() - t0, 1)); kul = s.kulit()
    # ---------- LOD0 ----------
    P0 = []                                                 # (v, f3, uv, w, c)
    for b in kul:
        P0.append([b.v, segi3(b.f), b.uv, b.w, None, b.n0])
    for r in s.bagian:
        m = r.n_dasar; P0.append([r.v[:m], segi3(r.f_dasar), r.uv[:m], r.w[:m], None, normal(r.v, r.f)[:m]])
    ofs = len(P0)
    VV = np.vstack([p[0] for p in P0] + [q['v'] for q in s.keras]); o = np.cumsum([0] + [len(p[0]) for p in P0] + [len(q['v']) for q in s.keras]); FF = np.vstack([p[1] + o[i] for i, p in enumerate(P0)] + [q['f'] + o[ofs + i] for i, q in enumerate(s.keras)])
    if s.helai:                                              # rambut ikut menaungi muka dan leher lewat kartu
        fh = s.helai['f']; bu = s.helai.get('buang'); fh = fh if bu is None else fh[~bu[fh[:, 0] // (len(s.helai['v']) // len(bu))]]
        VV2 = np.vstack([VV, s.helai['v']]); FF2 = np.vstack([FF, fh[::3] + len(VV)])
    else:
        VV2, FF2 = VV, FF
    NN = np.nan_to_num(np.vstack([p[5] for p in P0] + [q['n'] for q in s.keras])); NN[np.linalg.norm(NN, axis=1) < 0.5] = [0, 1, 0]; ao = sela(VV, NN, VV2, FF2); ao = 0.18 + 0.82 * np.clip(ao * 1.12, 0, 1)
    # ---------- atlas ----------
    H = UT; C = np.zeros((H, H, 3)); A = np.zeros((H, H)); NM = np.zeros((H, H, 3)); NM[..., 2] = 1; RG = np.full((H, H), 0.8); ada = np.zeros((H, H), bool); segitiga = lambda uv: uv
    def tempel(uv, f, at, fn):
        o_, isi_ = raster(uv, f, at.astype(np.float32), H, H); m = isi_ > 0; ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = o_[y0:y1, x0:x1].astype(np.float64); mm = m[y0:y1, x0:x1]; nn = q[..., 3:6]; nn = nn / (np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9); w, rg, tn = fn(q[..., :3], nn, q[..., 6:9], q[..., 10:12]); sl = q[..., 9:10]
        w = w * sl
        C[y0:y1, x0:x1][mm] = w[mm]; A[y0:y1, x0:x1][mm] = tn[mm] if isinstance(tn, np.ndarray) else tn; NM[y0:y1, x0:x1][mm] = nn[mm]; RG[y0:y1, x0:x1][mm] = rg[mm]; ada[y0:y1, x0:x1] |= mm
    kep_i = next((i for i, b in enumerate(kul) if b.jenis == 'kepala'), None)
    for i, b in enumerate(kul):
        if b.jenis == 'kepala':
            continue
        a = ao[o[i]:o[i + 1]]; k = {'kepala': KEPALA, 'tangan': TGL if b.uv[:, 0].max() < 0.203 else TGR}.get(b.jenis); uvk = (b.uv - [k[2], k[3]]) / k[4] + [k[0], k[1]] if k else b.uv
        def fn(p, n, ek, uv, b=b):
            w, rg = lukis_kulit(s, p, n, ek, uv, b.jenis); return w, rg, 0.25
        tempel(b.uv, segi3(b.f), np.hstack([b.v, b.n0, b.ek, a[:, None], uvk]), fn)
    for i, r in enumerate(s.bagian):
        j = len(kul) + i; a = ao[o[j]:o[j + 1]][:, None]; a = Bagian(np.repeat(a, 3, 1), r.f_dasar, r.uv[:r.n_dasar], r.w[:r.n_dasar], 0).belah().v[:, :1]; warna = 0.5 if r.jenis == 'atas' or r.B.get('ikut_atas') else 1.0
        def fn(p, n, ek, uv, r=r, u=None):
            w, rg, tn = lukis_kain(s, r, p, n, ek, uv, u); return w, rg, tn * warna
        nh = normal(r.v[satukan(r)[0]], satukan(r)[1][r.f])[satukan(r)[1]]; tempel(r.uv, segi3(r.f), np.hstack([r.v0, nh, r.ek, a, r.uv]), fn)
    y0 = 0.004; baris = 0
    for r in s.bagian:
        for t in r.trim:
            t.uv = t.uv.copy(); lo, hi = t.uv.min(0), t.uv.max(0); t.uv = (t.uv - lo) / (hi - lo + 1e-9) * [0.17, 0.020] + [0.425 + 0.19 * (baris % 3), 0.006 + 0.0235 * (baris // 3)]; baris += 1; nt = normal(t.v, t.f); sm = np.abs(t.v[:len(np.unique(t.f[:, 0]))]).sum(); a = np.full((len(t.v), 1), 0.75); at = np.hstack([t.v, nt, np.zeros((len(t.v), 3)), a, t.uv]); warna = 0.5 if r.jenis == 'atas' or r.B.get('ikut_atas') else 1.0
            tempel(t.uv, segi3(t.f), at, lambda p, n, ek, uv, r=r, t=t: (lambda q: (q[0], q[1], q[2] * warna))(lukis_kain(s, r, p + [0, 0, 0], n, ek - 1, uv, t.ujung))); P0.append([t.v, segi3(t.f), t.uv, t.w, None, nt]); ao = np.r_[ao[:o[-1]], ao[o[-1]:]]
    # kepala: atlas sendiri (muka.py), jaring utuh di tingkat terdekat
    kb = kul[kep_i]; mw, mk, mn, mr = MK.lukis(s, kb, ao[o[kep_i]:o[kep_i + 1]]); P0[kep_i][2] = kb.uv + [2, 0]
    for q in MK.bola_mata(s):
        q[2] = q[2] + [2, 0]; P0.append(q)
    i = nd.distance_transform_edt(~ada, return_distances=False, return_indices=True); C, A, NM, RG = C[i[0], i[1]], A[i[0], i[1]], NM[i[0], i[1]], RG[i[0], i[1]]
    os.makedirs(keluar, exist_ok=True); u8 = lambda a: (np.clip(a, 0, 1) * 255 + 0.5).astype('uint8')
    Image.fromarray(np.dstack([u8(np.clip(C, 0, 1) ** (1 / 2.2)), u8(A)]), 'RGBA').save(f'{keluar}/T_{nama}_warna.png'); Image.fromarray(np.dstack([u8(NM * 0.5 + 0.5), u8(RG)]), 'RGBA').save(f'{keluar}/T_{nama}_normal.png')
    Image.fromarray(np.dstack([u8(np.clip(mw, 0, 1) ** (1 / 2.2)), u8(0.12 + 0.88 * mk)]), 'RGBA').save(f'{keluar}/T_{nama}_mukawarna.png'); Image.fromarray(np.dstack([u8(mn * 0.5 + 0.5), u8(mr)]), 'RGBA').save(f'{keluar}/T_{nama}_mukanormal.png')
    # ---------- tingkat detail ----------
    hs = s.naik; n0 = sum(len(q['v']) for q in s.keras); aok = ao[o[ofs]:o[ofs] + n0]; k = 0
    V, F, U, W, KC, NRM = [], [], [], [], [], []; naik = np.array([0, hs, 0]); utuh = []; P1 = [p for p in P0 if p[2].max() < 1.5]; PK = [p for p in P0 if p[2].max() >= 1.5]; urut = P1 + PK; nk = sum(len(p[1]) for p in PK); nv1 = None
    for p in P1:
        V.append(p[0]); F.append(p[1]); U.append(p[2]); W.append(p[3]); KC.append(np.zeros((len(p[0]), 4))); NRM.append(p[5])
    for q in s.keras:
        m = len(q['v']); c = q['c'].copy(); c[:, :3] = (np.clip(c[:, :3], 0, 1) * aok[k:k + m][:, None]) ** (1 / 2.2); k += m; V.append(q['v']); F.append(q['f']); U.append(np.tile([q.get('topeng', 0.0), -0.5], (m, 1))); W.append(q['w']); KC.append(c); NRM.append(q['n'])
    nb = len(F)
    for p in PK:
        V.append(p[0]); F.append(p[1]); U.append(p[2]); W.append(p[3]); KC.append(np.zeros((len(p[0]), 4))); NRM.append(p[5])
    of = np.cumsum([0] + [len(x) for x in V]); badan = np.vstack([f + of[i] for i, f in enumerate(F[:nb])]); F = np.vstack([f + of[i] for i, f in enumerate(F)]); V, U, W, KC, NRM = map(np.vstack, (V, U, W, KC, NRM)); V = V + naik
    padat = K.get('padat', (7600, 3600, 750, 170)); nv = of[nb]; r = kurangi(V[:nv], badan, padat[0], W[:nv], U[:nv], KC[:nv]); q = {'v': V[nv:], 'n': NRM[nv:], 'uv': U[nv:], 'c': KC[nv:], 'w': W[nv:], 'f': F[len(badan):] - nv + len(r['v'])}; lod = [{k: np.vstack([r[k], q[k]]) for k in r}]
    lod.append(kurangi(V, F, padat[1], W, U, KC))
    # tingkat jauh: kulit luar dari medan jarak, warna diambil dari atlas ke titik
    X = [V]; XN = [NRM]; px = lambda a, u: a[np.clip(((1 - u[:, 1]) * H).astype(int), 0, H - 1), np.clip((u[:, 0] * H).astype(int), 0, H - 1)]; mv = U[:, 1] < 0; mu_ = U[:, 0] > 1.5; pm = lambda a: a[np.clip(((1 - U[:, 1]) * MK.S).astype(int), 0, MK.S - 1), np.clip(((U[:, 0] - 2) * MK.S).astype(int), 0, MK.S - 1)]; cv = np.where(mv[:, None], KC[:, :3], np.clip(np.where(mu_[:, None], pm(mw), px(C, U)), 0, 1) ** (1 / 2.2)); tv = np.where(mv, U[:, 0], np.where(mu_, 0.0, px(A, U))); rv = np.where(mv, KC[:, 3], np.where(mu_, pm(mr), px(RG, U))); XC, XT, XR, XW = [cv], [tv], [rv], [W]
    if s.helai:
        h = s.helai; m = len(h['v']); X.append(h['v'] + naik); XN.append(h['n']); XC.append(np.tile(np.clip(hexa(K['rambut']['warna']) * 0.75, 0, 1) ** (1 / 2.2), (m, 1))); XT.append(np.zeros(m)); XR.append(np.full(m, 0.6)); XW.append(h['w'])
    X, XN, XC, XT, XR, XW = np.vstack(X), np.vstack(XN), np.vstack(XC), np.concatenate(XT), np.concatenate(XR), np.vstack(XW); po = cKDTree(X)
    for n, h_ in zip(padat[2:], (0.016, 0.030)):
        d, o_, g = medan(X, XN, X.min(0) - 0.08, X.max(0) + 0.08, h_); d = nd.gaussian_filter(d, (0.55 if h_ < 0.02 else 0.35) + (0.5 if K['rambut']['jenis'] in ('panjang', 'bob', 'kuncir') else 0)); fv, ff = isi(d, o_, h_, 0.003); r = kurangi(fv, ff, n); _, i = po.query(r['v'], k=5); r['w'] = XW[i].mean(1); r['c'] = np.hstack([XC[i].mean(1), XR[i].mean(1)[:, None]]); r['uv'] = np.stack([np.round(np.median(XT[i], 1) * 4) / 4, np.full(len(i), -0.5)], 1); lod.append(r)
    ramb = []
    if s.helai:
        h = s.helai; hv = h['v'] + naik; b = BVHTree.FromPolygons(V.tolist(), F.tolist()); aoh = 0.35 + 0.65 * ss(0, 0.6, h['t']); q = 2 * (len(h['f']) // (h['f'].max() // len(h['f']) + 1) + 1) if False else None; nk = K['rambut'].get('ruas_', None)
        per = _titik_kartu(h['f']); M = len(hv) // per; idx = np.arange(M)
        if h.get('tepi') is not None:                       # di balik topi: hanya kartu yang seluruhnya di bawah bibir topi yang tersisa
            idx = idx[(h['v'][:, 1] < h['tepi']).reshape(M, per).all(1)]
        if h.get('buang') is not None:
            idx = idx[~h['buang'][idx]]
        for ambil_, lb in ((1, 1.0), (3, 1.7), (9, 2.9)):
            pl = idx[::ambil_]; vi = (pl[:, None] * per + np.arange(per)).ravel(); vv = hv[vi].reshape(len(pl), -1, 2, 3); c = vv.mean(2, keepdims=True); vv = (c + (vv - c) * lb); m = per // 2; baris_ = np.arange(m) if ambil_ == 1 else np.unique(np.linspace(0, m - 1, 4 if ambil_ == 3 else 3).astype(int)); sel = lambda a, d: a[vi].reshape(len(pl), -1, 2, d)[:, baris_].reshape(-1, d)
            oo = np.arange(len(baris_) - 1) * 2; f = np.vstack([np.stack([oo, oo + 1, oo + 3], 1), np.stack([oo, oo + 3, oo + 2], 1)]); f = (f[None] + np.arange(len(pl))[:, None, None] * 2 * len(baris_)).reshape(-1, 3); cc = np.repeat(aoh[:, None], 4, 1); ramb.append({'v': vv[:, baris_].reshape(-1, 3), 'n': sel(h['n'], 3), 'uv': sel(h['uv'], 2), 'c': sel(cc, 4), 'w': sel(h['w'], 22), 'f': f})
    bl = s.bulu; w1 = np.tile(np.eye(22)[5], (len(bl[0]), 1)); kb_ = {'v': bl[0] + naik, 'n': bl[1], 'uv': bl[2], 'c': np.tile(np.repeat(bl[4][:, None], 4, 1) * [0.0, 1, 1, 1], (1, 1)), 'w': w1, 'f': bl[3]}
    if not ramb:
        ramb = [kb_]
    else:
        ramb[0] = {k: np.vstack([ramb[0][k], kb_[k] + (len(ramb[0]['v']) if k == 'f' else 0)]) for k in kb_}
    s.V = s.V + naik; S = {k: (np.array(a) + naik, np.array(b) + naik) for k, (a, b, _) in s.S.items()}
    simpan(f'{keluar}/{nama}.npz', lod, ramb, S, K); print(nama, 'selesai', round(time.time() - t0, 1), [len(l['f']) for l in lod], [len(l['f']) for l in ramb]); return s


def _titik_kartu(f):
    """Jumlah titik per kartu: kartu pertama memakai titik 0..per-1, dan segi pertama kartu kedua mulai di per."""
    a = f.min(1); u = np.unique(a); d = np.diff(np.sort(f[:, 1])); r = f.reshape(-1); k = 0
    batas = np.maximum.accumulate(f.max(1)); m = 1
    while batas[m - 1] >= a[m]:
        m += 1
    return int(f[:m].max() + 1)


def simpan(p, lod, ramb, S, K):
    d = {'tulang': np.array([[S[k][0], S[k][1]] for k in TULANG]), 'warna_rambut': hexa(K['rambut']['warna'])}
    for j, L in (('b', lod), ('r', ramb)):
        for i, l in enumerate(L):
            w = l['w']; ix = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, ix, 1); ww = ww / np.maximum(ww.sum(1, keepdims=True), 1e-9)
            for k, x in (('v', l['v'].astype('f4')), ('n', l['n'].astype('f4')), ('uv', l['uv'].astype('f4')), ('c', (np.clip(l['c'], 0, 1) * 255 + 0.5).astype('u1')), ('bi', ix.astype('u1')), ('bw', (ww * 255 + 0.5).astype('u1')), ('f', l['f'].astype('i4'))):
                d[f'{j}{i}_{k}'] = x
    np.savez_compressed(p, **d)


if __name__ == '__main__':
    from daftar import DAFTAR
    for n in sys.argv[2:]:
        bangun(n, DAFTAR[n], sys.argv[1])
