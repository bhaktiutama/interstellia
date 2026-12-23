"""Alat bersama tokoh: derau, raster UV, medan jarak, desimasi, dan peneduhan sela."""
import ctypes, os, subprocess
import numpy as np, bpy
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from skimage import measure
from mathutils.bvhtree import BVHTree
from mathutils import Vector

_so = '/tmp/og/raster.so'
if not os.path.exists(_so):
    os.makedirs('/tmp/og', exist_ok=True); subprocess.check_call(['gcc', '-O3', '-shared', '-fPIC', '-o', _so, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raster.c'), '-lm'])
_r = ctypes.CDLL(_so).raster
_kisi = np.random.default_rng(7).random((48, 48, 48)).astype(np.float32)


def derau(p, skala, okt=1, geser=0.0):
    """Derau halus 3D 0..1 pada titik p (m); skala = ukuran gumpal (m)."""
    o = 0; a = 1.0; t = 0
    for i in range(okt):
        q = (np.asarray(p) / skala * 2 ** i + geser + i * 7.3); o = o + a * nd.map_coordinates(_kisi, q.reshape(-1, 3).T, order=1, mode='grid-wrap').reshape(q.shape[:-1]); t += a; a *= 0.5
    return o / t


def raster(uv, f, at, W, H, lebih=1.6):
    """uv 0..1 (v ke atas) per titik, f segitiga, at (n,K) -> (H,W,K) baris 0 = atas, dan nomor segitiga."""
    P = uv[f] * [W, -H] + [0, H]; A = at[f].astype(np.float32); K = at.shape[1]; o = np.zeros((H, W, K), np.float32); s = np.zeros((H, W), np.int32)
    P = np.ascontiguousarray(P.astype(np.float32)); A = np.ascontiguousarray(A)
    F = ctypes.POINTER(ctypes.c_float); _r(len(f), P.ctypes.data_as(F), A.ctypes.data_as(F), K, W, H, o.ctypes.data_as(F), s.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), ctypes.c_float(lebih * 6))
    return o, s


def segi3(f):
    return np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if f.shape[1] == 4 else f


def medan(titik, normal, lo, hi, h):
    """Medan jarak bertanda dari awan titik bernormal pada kisi langkah h; kembali (d, pangkal)."""
    n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1; g = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1) * h + lo
    t = cKDTree(titik); d, i = t.query(g.reshape(-1, 3), k=3); q = g.reshape(-1, 1, 3) - titik[i]; s = np.einsum('ijk,ijk->ij', q, normal[i]).mean(1)
    return (d[:, 0] * np.sign(s)).reshape(n), np.array(lo, float), g


def isi(d, lo, h, iso=0.0):
    v, f, _, _ = measure.marching_cubes(np.pad(d, 1, constant_values=max(d.max(), h)), iso, spacing=(h,) * 3); return v - h + lo, f


def _obj(v, f, uv=None):
    m = bpy.data.meshes.new('m'); m.from_pydata(v.tolist(), [], f.tolist())
    if uv is not None:
        l = m.uv_layers.new(name='u'); l.data.foreach_set('uv', uv.astype(np.float32).ravel())
    o = bpy.data.objects.new('m', m); bpy.context.scene.collection.objects.link(o); return o


def halus(v, f, n=8, k=0.5):
    from busana import lap
    L = lap(len(v), f)
    for i in range(n):
        v = v + k * (L @ v - v); v = v - (k + 0.03) * (L @ v - v)
    return v


def kurangi(v, f, target, w=None, uv=None, warna=None):
    """Desimasi Blender (segitiga). w bobot, uv per titik (dipecah di sambungan), warna per titik; titik berhimpit dijahit dulu."""
    k = np.round(v / 2e-5).astype(np.int64); _, a, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); g = inv[f]
    ok = (g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2]); g = g[ok]; f = f[ok]
    if len(g) <= target:
        target = len(g)
    bpy.ops.wm.read_factory_settings(use_empty=True); o = _obj(v[a], g, uv[f].reshape(-1, 2) if uv is not None else None); m = o.data
    if warna is not None:
        c = m.color_attributes.new('c', 'FLOAT_COLOR', 'CORNER'); c.data.foreach_set('color', warna[f].reshape(-1, 4).astype(np.float32).ravel())
    if w is not None:
        for j in range(w.shape[1]):
            q = o.vertex_groups.new(name=str(j)); wj = w[a][:, j]
            for i in np.where(wj > 0.004)[0]:
                q.add([int(i)], float(wj[i]), 'REPLACE')
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = target / len(g); d.use_collapse_triangulate = True
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); e.calc_loop_triangles(); nv = len(e.vertices)
    P = np.empty(nv * 3, np.float32); e.vertices.foreach_get('co', P); P = P.reshape(-1, 3); N = np.empty(nv * 3, np.float32); e.vertices.foreach_get('normal', N); N = N.reshape(-1, 3)
    T = np.empty(len(e.loop_triangles) * 3, np.int32); e.loop_triangles.foreach_get('loops', T); VI = np.empty(len(e.loops), np.int32); e.loops.foreach_get('vertex_index', VI)
    kol = [VI[T].astype(np.float64)[:, None]]
    if uv is not None:
        U = np.empty(len(e.loops) * 2, np.float32); e.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 2); kol.append(np.round(U[T], 5))
    if warna is not None:
        C = np.empty(len(e.loops) * 4, np.float32); e.color_attributes['c'].data.foreach_get('color', C); C = C.reshape(-1, 4); kol.append(np.round(C[T], 2))
    _, i, inv = np.unique(np.hstack(kol), axis=0, return_index=True, return_inverse=True); L = T[i]; r = {'v': P[VI[L]], 'n': N[VI[L]], 'f': inv.reshape(-1, 3)}
    if uv is not None:
        r['uv'] = U[L]
    if warna is not None:
        r['c'] = C[L]
    if w is not None:
        X = np.zeros((nv, w.shape[1]))
        for vv in e.vertices:
            for q in vv.groups:
                X[vv.index, q.group] = q.weight
        X /= np.maximum(X.sum(1, keepdims=True), 1e-9); r['w'] = X[VI[L]]
    return r


def sela(v, n, V, F, sinar=28, jauh=0.35):
    """Peneduhan sela 0..1 di titik v (normal n) terhadap jaring V, F."""
    b = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.random.default_rng(3); a = r.random(sinar) * 2 * np.pi; z = np.sqrt(1 - r.random(sinar)); s = np.sqrt(1 - z * z); D = np.stack([np.cos(a) * s, np.sin(a) * s, z], 1)
    o = np.empty(len(v))
    for i in range(len(v)):
        m = n[i]; t = np.cross(m, [0, 1, 0] if abs(m[1]) < 0.9 else [1, 0, 0]); t /= np.linalg.norm(t); u = np.cross(m, t); p = Vector(v[i] + m * 0.004); k = 0.0
        for d in D:
            h = b.ray_cast(p, Vector(t * d[0] + u * d[1] + m * d[2]), jauh)
            k += 1.0 if h[0] is None else min(h[3] / jauh, 1.0) * 0.7
        o[i] = k / sinar
    return o
