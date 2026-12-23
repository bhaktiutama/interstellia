"""Mengolah pejalan kaki versi web (orang.js dan lajur_orang.js dijalankan di halaman web) menjadi data/orang.bin.
   python3 olah_orang.py orang.json lajur.json ../godot/data/orang.bin"""
import json, struct, sys
import numpy as np
D = json.load(open(sys.argv[1])); J = json.load(open(sys.argv[2])); L = D['list']; JENIS = {'z': 0, 's': 1, 'path': 2, 'loop': 3, 'visit': 4, 'seg': 5, None: 6, 'mate': 7}
F = ['jenis', 's', 'za', 'hd', 'pose', 'vr', 'elev', 'zone', 'thr', 'scale', 'kid', 'umb', 'ud', 'uv', 'roof', 'bench', 'ph', 'v0', 'dir', 'u', 'a', 'b', 'fix', 'ax', 'sg', 'lp', 'la', 'lk', 'hf', 'vm', 'L', 'ph2', 'cv', 'lead', 'mb', 'ms', 'ga', 'shirt', 'pants', 'model', 'p0s', 'p0z', 'p1s', 'p1z', 'co', 'cn', 'st', 'tm']
A = np.zeros((len(L), len(F)), np.float32); ix = {k: i for i, k in enumerate(F)}; cross = []; rect = []
ST = {'loop': 0, 'in': 1, 'stay': 2, 'out': 3}
for i, p in enumerate(L):
    q = dict(p); q['jenis'] = JENIS[p.get('kind')]; q['st'] = ST.get(p.get('st'), 0); q['lead'] = p.get('lead', -1); q['cv'] = p.get('cv', -1)
    if p.get('kind') in ('z', 's'):
        q['co'] = len(cross) // 4; q['cn'] = len(p['cross']); cross += [x for c in p['cross'] for x in c]
        if abs(p['fix'] - p['ax']) > 18:                       # trotoar jalan lokal: tetap di trotoarnya sendiri (di web tertarik ke arteri)
            q['sg'] = 0
    if p.get('kind') in ('loop', 'visit'):
        q['cv'] = len(rect) // 4; rect += p['rect']
    if p.get('kind') == 'visit':
        q['lead'] = p.get('g', -1)
    if 'p0' in p:
        q['p0s'], q['p0z'] = p['p0']; q['p1s'], q['p1z'] = p['p1']
    for k in F:
        A[i, ix[k]] = float(q.get(k) or 0) if q.get(k) is not None else 0
cv, cp = [], []
for c in D['curves']:
    n = len(c['p']) // 2; P = np.array(c['p']).reshape(-1, 2); d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; cv.append([len(cp) // 4, n, c['L'], c['t']]); cp += np.stack([P[:, 0], P[:, 1], np.array(c['w'])[:n], d], 1).ravel().tolist()
lj, masks = [], []
for k, v in J.items():
    kd, ax, sg = k.split('|'); lj.append({'k': kd, 'ax': round(float(ax), 2), 'sg': int(sg), 'a': v['a'], 'n': len(v['m']), 'o': len(masks)}); masks += v['m']
h = {'medan': F, 'n': len(L), 'cross': len(cross), 'rect': len(rect), 'kurva': cv, 'titik': len(cp), 'lajur': lj, 'topeng': len(masks), 'fount': D['fount'], 'grup': [{'c': g['c'], 'rect': g['rect'], 'tm': g['tm']} for g in D['groups']], 'gen': D['gen']}
b = json.dumps(h, separators=(',', ':')).encode(); b += b' ' * (-len(b) % 4)
with open(sys.argv[3], 'wb') as f:
    f.write(struct.pack('<I', len(b)) + b + A.tobytes() + np.array(cross, np.float32).tobytes() + np.array(rect, np.float32).tobytes() + np.array(cp, np.float32).tobytes() + np.array(masks, np.uint16).tobytes())
print(len(L), 'orang', len(cv), 'kurva', len(lj), 'lajur', len(masks), 'topeng')
