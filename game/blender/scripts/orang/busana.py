"""Busana dari permukaan tubuh: potong bagian kulit, longgarkan, jatuhkan dengan simulasi kain Blender, lalu beri kerah, manset, dan tepi."""
import numpy as np, bpy
from scipy.spatial import cKDTree
import scipy.sparse as sp
from tubuh import *


def lap(n, f):
    """Matriks rata-rata tetangga dari segi (segitiga atau segi empat)."""
    e = np.vstack([np.stack([f[:, i], f[:, (i + 1) % f.shape[1]]], 1) for i in range(f.shape[1])]); e = np.vstack([e, e[:, ::-1]])
    A = sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)); A.data[:] = 1.0
    d = np.asarray(A.sum(1)).ravel(); return sp.diags(1 / np.maximum(d, 1)) @ A


def normal(v, f):
    n = np.zeros_like(v)
    if f.shape[1] == 4:
        k = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]])
    else:
        k = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for i in range(f.shape[1]):
        np.add.at(n, f[:, i], k)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-12)


def tepi(f):
    """Sisi berarah yang hanya dimiliki satu segi."""
    k = f.shape[1]; e = np.vstack([np.stack([f[:, i], f[:, (i + 1) % k]], 1) for i in range(k)])
    s = set(map(tuple, e)); return [(a, b) for a, b in map(tuple, e) if (b, a) not in s]


def lingkar(f):
    """Rangkai tepi menjadi lingkaran titik."""
    n = {a: b for a, b in tepi(f)}; out = []
    while n:
        a, b = n.popitem(); r = [a]
        while b != r[0] and b in n:
            r.append(b); b = n.pop(b)
        out.append(r)
    return sorted(out, key=len, reverse=True)


class Bagian:
    """Satu potong jaring: v, f (n,4), uv per titik, bobot 22 tulang, dan bahan."""
    def __init__(s, v, f, uv, w, bahan, nama=''):
        s.v, s.f, s.uv, s.w, s.bahan, s.nama = v, f, uv, w, bahan, nama

    def salin(s):
        return Bagian(s.v.copy(), s.f.copy(), s.uv.copy(), s.w.copy(), s.bahan, s.nama)

    def belah(s):
        """Satu kali belah segi empat menjadi empat (posisi lurus)."""
        f = s.f; k = {}; v = [s.v]; uv = [s.uv]; w = [s.w]; n = len(s.v)
        e = np.sort(np.vstack([np.stack([f[:, i], f[:, (i + 1) % 4]], 1) for i in range(4)]), 1)
        u, inv = np.unique(e, axis=0, return_inverse=True); inv = inv.reshape(4, -1).T
        for a in (v, uv, w):
            q = a[0]; a.append((q[u[:, 0]] + q[u[:, 1]]) / 2); a.append(q[f].mean(1))
        m = n + inv; c = n + len(u) + np.arange(len(f))
        g = np.vstack([np.stack([f[:, i], m[:, i], c, m[:, (i + 3) % 4]], 1) for i in range(4)])
        return Bagian(np.vstack(v), g, np.vstack(uv), np.vstack(w), s.bahan, s.nama)


def ambil(V, F, UVt, FT, W, pilih, bahan, nama):
    """Potong segi terpilih dari tubuh; titik dipecah hanya di sambungan UV bila perlu (UV tubuh punya satu sambungan punggung)."""
    f = F[pilih]; ft = FT[pilih]; k = f.astype(np.int64) * 100000 + ft
    u, inv = np.unique(k, return_inverse=True); i = (u // 100000).astype(int); j = (u % 100000).astype(int)
    return Bagian(V[i].copy(), inv.reshape(f.shape), UVt[j].copy(), W[i].copy(), bahan, nama), i


def satukan(b):
    """Titik yang berhimpit jadi satu (untuk simulasi): kembali indeks wakil."""
    k = np.round(b.v / 1e-5).astype(np.int64); _, a, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return a, inv.ravel()


def kain(b, badan_v, badan_f, pin, susut=-0.05, langkah=32, kaku=8.0, lentur=0.4, tarik=(0, 0, -9.8), jarak=0.004, berat=0.3):
    """Simulasi kain Blender. pin = bobot 0..1 per titik; susut negatif = kain lebih panjang dari badan (berkerut)."""
    a, inv = satukan(b); v = b.v[a]; f = inv[b.f]
    f = f[[len(set(q)) == 4 for q in f]]
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    ke = lambda p: np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1)
    def buat(n, vv, ff):
        m = bpy.data.meshes.new(n); m.from_pydata(ke(vv).tolist(), [], ff.tolist()); o = bpy.data.objects.new(n, m); sc.collection.objects.link(o); return o
    B = buat('badan', badan_v, badan_f); c = B.modifiers.new('c', 'COLLISION'); B.collision.thickness_outer = jarak; B.collision.cloth_friction = 12.0
    o = buat('kain', v, f); g = o.vertex_groups.new(name='pin'); p = np.zeros(len(a)); np.maximum.at(p, inv, pin)
    for w in np.unique(np.round(p, 2)):
        if w > 0:
            g.add(np.where(np.round(p, 2) == w)[0].tolist(), float(w), 'REPLACE')
    m = o.modifiers.new('kain', 'CLOTH'); s = m.settings
    s.quality = 7; s.mass = berat; s.air_damping = 2.0; s.tension_stiffness = kaku; s.compression_stiffness = kaku; s.shear_stiffness = kaku * 0.6; s.bending_stiffness = lentur
    s.tension_damping = 6; s.compression_damping = 6; s.shear_damping = 6; s.bending_damping = 0.6
    s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.0; s.shrink_min = susut
    m.collision_settings.use_collision = True; m.collision_settings.distance_min = jarak; m.collision_settings.collision_quality = 3; m.collision_settings.use_self_collision = False
    sc.gravity = tarik; sc.frame_start = 1; sc.frame_end = langkah; m.point_cache.frame_end = langkah
    dg = bpy.context.evaluated_depsgraph_get()
    for i in range(1, langkah + 1):
        sc.frame_set(i)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', q); q = q.reshape(-1, 3)
    r = b.salin(); r.v = np.stack([q[:, 0], q[:, 2], -q[:, 1]], 1)[inv]; return r


def di_luar(v, pohon, bv, bn, d):
    """Dorong titik yang lebih dekat dari d (atau di dalam) ke luar permukaan tubuh."""
    _, i = pohon.query(v, k=4); s = np.einsum('ijk,ijk->ij', v[:, None] - bv[i], bn[i]).max(1); n = bn[i[:, 0]]
    return v + n * np.maximum(d - s, 0)[:, None]


def pita(b, ring, geser, bahan, nama, maju):
    """Jalur segi empat dari lingkaran titik: geser = daftar (maju, keluar) per baris; maju = arah tetap menjauhi kain, keluar = menjauhi poros lingkaran."""
    v = b.v[ring].copy(); K = len(ring); maju = np.asarray(maju, float) / np.linalg.norm(maju)
    for _ in range(3):
        v = 0.5 * v + 0.25 * (np.roll(v, 1, 0) + np.roll(v, -1, 0))
    t = np.roll(v, -1, 0) - np.roll(v, 1, 0); n = np.cross(t, maju); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    if np.mean(np.einsum('ij,ij->i', n, v - v.mean(0))) < 0:
        n = -n
    for _ in range(4):
        n = 0.5 * n + 0.25 * (np.roll(n, 1, 0) + np.roll(n, -1, 0))
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    R = [v + maju * a + n * c for a, c in geser]; J = len(R); V = np.vstack([np.vstack([r, r[:1]]) for r in R]); k = K + 1
    f = np.array([[j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i] for j in range(J - 1) for i in range(K)])
    j = int(np.argmax([c for _, c in geser])); j = min(max(j, 1), J - 2) if J > 2 else 0    # sisi luar lapis terluar yang menentukan arah normal
    if np.mean(np.einsum('ij,ij->i', normal(V, f)[j * k:j * k + K], n)) < 0:
        f = f[:, ::-1]
    pj = np.r_[0, np.cumsum(np.linalg.norm(np.roll(v, -1, 0) - v, axis=1))]; pj /= pj[-1]
    lb = np.r_[0, np.cumsum([np.hypot(geser[i + 1][0] - geser[i][0], geser[i + 1][1] - geser[i][1]) for i in range(J - 1)])]; lb /= lb[-1]
    uv = np.array([[p, q] for q in lb for p in pj]); w = np.vstack([np.vstack([b.w[ring], b.w[ring][:1]])] * J)
    return Bagian(V, f, uv, w, bahan, nama)
