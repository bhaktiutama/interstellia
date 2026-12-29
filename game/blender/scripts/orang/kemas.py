"""Kemas tokoh jadi (npz + png) ke game/godot/assets/orang: Orang.bin (semua jaring), Orang.json, Gerak.bin, T_<nama>_*.webp, T_Rambut.webp.
   python kemas.py folder_kerja folder_aset"""
import sys, os, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from daftar import DAFTAR
a, b = sys.argv[1:3]; os.makedirs(b, exist_ok=True); J = {'tokoh': []}; o = 0; f = open(b + '/Orang.bin', 'wb')
for n in DAFTAR:
    if not os.path.exists(f'{a}/{n}.npz'):
        print('belum ada', n); continue
    d = np.load(f'{a}/{n}.npz'); q = {'nama': n, 'rambut': [round(float(x), 4) for x in d['warna_rambut']], 'badan': [], 'kartu': []}
    for j, k in (('b', 'badan'), ('r', 'kartu')):
        for i in range(4):
            if f'{j}{i}_v' not in d:
                continue
            v = d[f'{j}{i}_v']; m = len(v); nn = d[f'{j}{i}_n']; nn = np.nan_to_num(nn); pj = np.linalg.norm(nn, axis=1, keepdims=True); nn = np.where(pj < 1e-3, [[0, 1, 0]], nn / np.maximum(pj, 1e-3)); g = d[f'{j}{i}_f'][:, ::-1]; e = {'o': o, 'v': m, 'i': len(g) * 3}
            for x in (v.astype('<f4'), nn.astype('<f4'), d[f'{j}{i}_uv'].astype('<f4'), d[f'{j}{i}_c'], d[f'{j}{i}_bi'], d[f'{j}{i}_bw'], g.astype('<i4')):
                t = np.ascontiguousarray(x).tobytes(); f.write(t); o += len(t)
            q[k].append(e)
    J['tokoh'].append(q)
    for t, s in (('warna', 90), ('normal', 94), ('mukawarna', 92), ('mukanormal', 92)):
        g = np.array(Image.open(f'{a}/T_{n}_{t}.png'))
        if t == 'warna':                                    # topeng: 0 = tidak diwarnai (kulit juga), 0,5 atas, 1 bawah
            k = g[..., 3]; k[np.abs(k.astype(int) - 64) < 4] = 0; k[k < 26] = 26           # alfa 0 membuat webp membuang warnanya
        Image.fromarray(g).save(f'{b}/T_{n}_{t}.webp', quality=s, method=4, exact=True)
f.close(); import rambut; rambut.gambar_helai('/tmp/og/T_rambut.png'); Image.open('/tmp/og/T_rambut.png').save(b + '/T_Rambut.webp', lossless=True)
subprocess.check_call([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gerak.py'), a, b + '/Gerak.bin', '/tmp/og/gerak.json']); g = json.load(open('/tmp/og/gerak.json')); J['klip'] = g['klip']; J['baris'] = g['baris']
for q in J['tokoh']:
    q.update(g['tokoh'][q['nama']])
json.dump(J, open(b + '/Orang.json', 'w')); print('byte', o)
