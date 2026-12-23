"""Tubuh manusia dasar: jaring CC0 dari proyek MakeHuman (data mpfb2, dibagikan lewat paket anny) dibentuk per tokoh dengan target
jenis kelamin, umur, otot, berat, tinggi, dan bentuk wajah. Satuan meter, Y ke atas, depan +Z, +X = sisi kiri tokoh.
   DATA = folder .../anny/data/mpfb2 (lingkungan ORANG_DATA)."""
import gzip, json, os, itertools
import numpy as np

DATA = os.environ.get('ORANG_DATA', '/home/claude/mh/anny/anny/data/mpfb2')
_c = {}


def dasar():
    """v (19158,3) dalam desimeter, uv, segi (n,4) indeks titik dan uv, kelompok segi."""
    if 'd' in _c:
        return _c['d']
    v, vt, f, ft, g = [], [], [], [], []
    k = ''
    for b in open(DATA + '/3dobjs/base.obj'):
        a = b.split()
        if not a:
            continue
        if a[0] == 'v':
            v.append([float(x) for x in a[1:4]])
        elif a[0] == 'vt':
            vt.append([float(x) for x in a[1:3]])
        elif a[0] == 'g':
            k = a[1]
        elif a[0] == 'f':
            q = [x.split('/') for x in a[1:]]
            if len(q) == 3:
                q.append(q[2])
            f.append([int(x[0]) - 1 for x in q]); ft.append([int(x[1]) - 1 for x in q]); g.append(k)
    _c['d'] = (np.array(v), np.array(vt), np.array(f), np.array(ft), np.array(g))
    return _c['d']


def target(nama):
    """Target MakeHuman: indeks titik dan gesernya (desimeter)."""
    p = f'{DATA}/targets/{nama}.target.gz'
    if p not in _c:
        i, d = [], []
        if os.path.exists(p):
            for b in gzip.open(p, 'rt'):
                a = b.split()
                if len(a) == 4 and a[0] != '#':
                    i.append(int(a[0])); d.append([float(x) for x in a[1:]])
        else:
            print('target tidak ada:', nama)
        _c[p] = (np.array(i, int), np.array(d).reshape(-1, 3))
    return _c[p]


def _bagi(x, ruas):
    """Bobot dua ujung ruas tempat x berada."""
    for lo, hi, a, b in ruas:
        if x <= hi or (lo, hi, a, b) == ruas[-1]:
            t = min(max((x - lo) / (hi - lo), 0.0), 1.0)
            return {a: 1 - t, b: t} if a != b else {a: 1.0}


def bentuk(jk=1.0, umur=0.5, otot=0.5, berat=0.5, tinggi=0.5, proporsi=0.5, ras=(0.34, 0.33, 0.33), dada=0.5, lain=None):
    """Titik tubuh (meter). jk 0 perempuan 1 laki-laki; umur 0,19 anak, 0,5 muda, 1 tua; ras = (kaukasia, afrika, asia)."""
    v = dasar()[0].copy()
    G = {'female': 1 - jk, 'male': jk}
    A = _bagi(umur, [(0, 0.1875, 'baby', 'child'), (0.1875, 0.5, 'child', 'young'), (0.5, 1.0, 'young', 'old')])
    M = _bagi(otot, [(0, 0.5, 'minmuscle', 'averagemuscle'), (0.5, 1, 'averagemuscle', 'maxmuscle')])
    W = _bagi(berat, [(0, 0.5, 'minweight', 'averageweight'), (0.5, 1, 'averageweight', 'maxweight')])
    H = {'minheight': max(0, 1 - 2 * tinggi), 'maxheight': max(0, 2 * tinggi - 1)}
    P = {'uncommonproportions': max(0, 1 - 2 * proporsi), 'idealproportions': max(0, 2 * proporsi - 1)}
    R = dict(zip(('caucasian', 'african', 'asian'), np.array(ras) / sum(ras)))
    C = _bagi(dada, [(0, 0.5, 'mincup', 'averagecup'), (0.5, 1, 'averagecup', 'maxcup')])

    def tambah(n, w):
        if w > 1e-4:
            i, d = target(n)
            if len(i):
                v[i] += d * w
    for g, a in itertools.product(G, A):
        ga = G[g] * A[a]
        for r in R:
            tambah(f'macrodetails/{r}-{g}-{a}', ga * R[r])
        for m, w in itertools.product(M, W):
            q = ga * M[m] * W[w]
            if q < 1e-4:
                continue
            tambah(f'macrodetails/universal-{g}-{a}-{m}-{w}', q)
            for h in H:
                tambah(f'macrodetails/height/{g}-{a}-{m}-{w}-{h}', q * H[h])
            for p in P:
                tambah(f'macrodetails/proportions/{g}-{a}-{m}-{w}-{p}', q * P[p])
            if g == 'female' and a in ('young', 'old'):
                for c in C:
                    tambah(f'breast/female-{a}-{m}-{w}-{c}-averagefirmness', q * C[c])
    for n, w in (lain or {}).items():
        for s in (('l-', 'r-') if '/@' in n else ('',)):
            tambah(n.replace('@', s), w)
    v *= 0.1
    kaki = v[:13380, 1].min()
    v[:, 1] -= kaki
    return v


TULANG = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head', 'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r',
          'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'foot_l', 'ball_l', 'thigh_r', 'calf_r', 'foot_r', 'ball_r']
INDUK = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 16, 0, 18, 19, 20]


def rig():
    if 'r' not in _c:
        r = json.load(open(DATA + '/rigs/standard/rig.game_engine.json')); r = r.get('bones', r)
        w = json.load(open(DATA + '/rigs/standard/weights.game_engine.json'))['weights']
        _c['r'] = (r, w)
    return _c['r']


def _titik(v, q):
    s = q['strategy']
    if s == 'CUBE':
        f, g = dasar()[2], dasar()[4]
        i = np.unique(f[g == q['cube_name']]); return v[i].mean(0)
    if s == 'MEAN':
        return v[q['vertex_indices']].mean(0)
    if s == 'VERTEX':
        return v[q['vertex_index']]
    raise ValueError(s)


def sendi(v):
    """Pangkal dan ujung tiap tulang (22, 2, 3) pada bentuk v, plus semua tulang jari."""
    r, _ = rig()
    return {k: (_titik(v, r[k]['head']), _titik(v, r[k]['tail']), r[k]['parent']) for k in r}


def bobot():
    """Bobot kulit per titik (19158, 53) dan nama tulangnya."""
    if 'w' not in _c:
        r, w = rig(); n = list(r)
        m = np.zeros((19158, len(n)))
        for j, k in enumerate(n):
            if k in w and k != 'Root':
                for i, x in w[k]:
                    m[i, j] += x
        s = m.sum(1, keepdims=True); m = np.divide(m, s, out=np.zeros_like(m), where=s > 0)
        _c['w'] = (m, n)
    return _c['w']


def putar(sumbu, a):
    x, y, z = np.asarray(sumbu, float) / np.linalg.norm(sumbu); c, s = np.cos(a), np.sin(a); t = 1 - c
    return np.array([[t*x*x+c, t*x*y-s*z, t*x*z+s*y], [t*x*y+s*z, t*y*y+c, t*y*z-s*x], [t*x*z-s*y, t*y*z+s*x, t*z*z+c]])


def tekuk_jari(v, k=1.0):
    """Jari lemas: tiap ruas ditekuk sedikit ke arah telapak, sekali di pose dasar, lalu tulang jari digabung ke tangan."""
    W, n = bobot(); S = sendi(v); out = v.copy()
    for s, sg in (('l', 1.0), ('r', -1.0)):
        tg = S['hand_' + s]; arah = S['middle_01_' + s][0] - tg[0]; arah /= np.linalg.norm(arah)
        lebar = S['index_01_' + s][0] - S['pinky_01_' + s][0]; lebar /= np.linalg.norm(lebar)
        for jari, sud in (('index', (16, 24, 14)), ('middle', (22, 30, 18)), ('ring', (27, 34, 20)), ('pinky', (32, 36, 20)), ('thumb', (4, 12, 14))):
            T = np.eye(4)
            for i, a in enumerate(sud):
                b = f'{jari}_0{i + 1}_{s}'; p = S[b][0]
                ax = lebar * sg if jari != 'thumb' else np.cross(arah, lebar) * -1.0
                ax = T[:3, :3] @ ax
                A = np.eye(4); A[:3, :3] = putar(ax, np.radians(a) * k * -sg * (1 if jari != 'thumb' else -sg)); q = (T @ np.r_[p, 1])[:3]; A[:3, 3] = q - A[:3, :3] @ q
                T = A @ T
                w = W[:, n.index(b)][:, None]
                out += w * ((v @ T[:3, :3].T + T[:3, 3]) - v)
    return out


def bobot22():
    """Bobot di 22 tulang permainan (jari masuk ke tangan)."""
    W, n = bobot(); o = np.zeros((len(W), 22))
    for j, k in enumerate(n):
        if k == 'Root':
            continue
        t = k if k in TULANG else 'hand_' + k[-1]
        o[:, TULANG.index(t)] += W[:, j]
    return o


if __name__ == '__main__':
    v = tekuk_jari(bentuk(1.0, 0.5, 0.6, 0.5, 0.5)); print('tinggi', v[:13380, 1].max(), 'lebar', np.ptp(v[:13380, 0]))
    v = bentuk(0.0, 0.5, 0.5, 0.45, 0.5, ras=(0, 0, 1)); print('tinggi', v[:13380, 1].max()); S = sendi(v); print({k: S[k][0].round(3).tolist() for k in TULANG})
