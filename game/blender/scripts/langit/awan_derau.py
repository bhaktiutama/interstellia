"""Derau 3D berulang untuk awan bervolume (awan_volume.gdshader): R = gumpalan besar (Perlin dicampur Worley), G = gerigi tepi (Worley bertingkat).
   python awan_derau.py game/godot/data/awan_derau.bin
Isi berkas: 96 x 96 x 96 RG8, disusul mip 48, 24, 12, 6, 3, 1."""
import sys, numpy as np
from scipy.spatial import cKDTree
N = 96; A = np.random.default_rng(41)
G = (np.stack(np.meshgrid(*[np.arange(N)] * 3, indexing='ij'), -1) + 0.5) / N


def worley(f):
    """1 di pusat sel, 0 di batasnya; berulang."""
    t = (np.stack(np.meshgrid(*[np.arange(f)] * 3, indexing='ij'), -1).reshape(-1, 3) + A.random((f ** 3, 3))) / f
    d, _ = cKDTree(t % 1.0, boxsize=1.0).query(G.reshape(-1, 3), workers=4)
    return np.clip(1.0 - d.reshape(N, N, N) * f / 0.95, 0, 1)


def perlin(f):
    v = A.normal(size=(f, f, f, 3)); v /= np.linalg.norm(v, axis=-1, keepdims=True); p = G * f; i = np.floor(p).astype(int); r = p - i; u = r ** 3 * (r * (r * 6 - 15) + 10); s = 0
    for c in np.ndindex(2, 2, 2):
        c = np.array(c); g = v[tuple(((i + c) % f)[..., k] for k in range(3))]; w = np.prod(np.where(c == 1, u, 1 - u), -1); s = s + w * (g * (r - c)).sum(-1)
    return s


def rata(x): x = x - x.min(); return x / x.max()


pl = rata(perlin(3) + 0.5 * perlin(6) + 0.25 * perlin(12) + 0.12 * perlin(24)); w1 = 0.6 * worley(4) + 0.28 * worley(9) + 0.12 * worley(18)
w1 = rata(w1); besar = np.clip((pl - (1 - w1) * 0.75) / (1 - (1 - w1) * 0.75), 0, 1) * 0.55 + w1 * 0.45; lo, hi = np.percentile(besar, [1, 99.5]); besar = np.clip((besar - lo) / (hi - lo), 0, 1)
halus = 0.58 * worley(8) + 0.28 * worley(16) + 0.14 * worley(32); lo, hi = np.percentile(halus, [1, 99.5]); halus = np.clip((halus - lo) / (hi - lo), 0, 1)
v = np.stack([besar, halus], -1).astype(np.float32); keluar = b''; print(v.mean((0, 1, 2)))
while True:
    keluar += (v.transpose(2, 1, 0, 3) * 255 + 0.5).astype(np.uint8).tobytes(); n = v.shape[0]
    if n == 1: break
    m = n // 2; v = v[:m * 2, :m * 2, :m * 2].reshape(m, 2, m, 2, m, 2, 2).mean((1, 3, 5))
open(sys.argv[1], 'wb').write(keluar); print(len(keluar))
