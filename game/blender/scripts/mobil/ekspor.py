"""Bangun satu mobil lengkap dengan tingkat detailnya, panggang AO, lalu tulis berkas ringkas untuk Godot.

python -I ekspor.py <folder hasil> <jenis>        jenis: sedan, hatch, suv, van, pikap

Hasil <jenis>.bin = gzip dari: panjang kepala (u32), kepala JSON, lalu larik tiap bagian (titik f32x3, normal f32x3, CUSTOM0 u8x4, UV f32x2, UV2 f32x2 bila ada, indeks u32).
Bagian: badan, kabin, setir, jarum, roda_ki, roda_ka, kaca (dipakai mobil yang dikemudikan); isi0 (roda + kabin ringan), p1, k1, p2 (mobil parkir: sedang, kaca sedang, jauh)."""
import gzip
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from badan import KACA_JAUH, KILAP, LAYAR, buat  # noqa
from kabin import kabin

RX = lambda a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


class Larik:
    """Kumpulan titik: letak, normal, warna linear, bahan, uv, segitiga."""
    def __init__(s, m=None, R=np.eye(3), o=(0, 0, 0)):
        if m is None:
            s.V, s.N, s.W, s.K, s.U, s.F = np.zeros((0, 3)), np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0, int), np.zeros((0, 2)), np.zeros((0, 3), int)
            return
        s.V, s.N = np.array(m.V) @ R.T + np.asarray(o), np.array(m.N) @ R.T
        s.N = s.N / np.maximum(np.linalg.norm(s.N, axis=1, keepdims=True), 1e-9)
        s.W, s.K, s.U, s.F = np.array(m.W_), np.array(m.K), np.array(m.U_), np.array(m.F)

    def tambah(s, q):
        s.F = np.concatenate([s.F, q.F + len(s.V)])
        for a in "VNWKU":
            setattr(s, a, np.concatenate([getattr(s, a), getattr(q, a)]))
        return s

    def satukan(s):
        Q = np.concatenate([np.round(s.V * 1e4), np.round(s.N * 100), np.round(np.sqrt(s.W) * 255), s.K[:, None], np.round(s.U * 4000)], 1).astype(np.int64)
        _, i, b = np.unique(Q, axis=0, return_index=True, return_inverse=True)
        s.V, s.N, s.W, s.K, s.U, F = s.V[i], s.N[i], s.W[i], s.K[i], s.U[i], b.ravel()[s.F]
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        s.F = F[np.sort(np.unique(np.sort(F, 1), axis=0, return_index=True)[1])]
        return s


def tipis(L, rasio, kecil=60):
    """Kurangi segitiga per kelompok bahan dan warna; normal diambil dari titik asal terdekat yang searah."""
    H = Larik()
    kk = np.unique(np.concatenate([L.K[:, None], np.round(np.sqrt(L.W) * 40)], 1).astype(int), axis=0, return_inverse=True)[1].ravel()
    kf = kk[L.F[:, 0]]
    for g in np.unique(kf):
        F = L.F[kf == g]
        pk, F = np.unique(F, return_inverse=True)
        F = F.reshape(-1, 3)
        V, N, U = L.V[pk], L.N[pk], L.U[pk]
        W, K = L.W[pk[0]], L.K[pk[0]]
        if K == LAYAR or np.abs(U).max() > 0 and len(F) < 400:            # muka jam, layar, cermin tetap
            q = Larik()
            q.V, q.N, q.U, q.F, q.W, q.K = V, N, U, F, np.tile(W, (len(V), 1)), np.full(len(V), K)
            H.tambah(q)
            continue
        _, i, b = np.unique(np.round(V * 5e3).astype(int), axis=0, return_index=True, return_inverse=True)
        Fw = b.ravel()[F]
        Fw = Fw[(Fw[:, 0] != Fw[:, 1]) & (Fw[:, 1] != Fw[:, 2]) & (Fw[:, 0] != Fw[:, 2])]
        if len(Fw) == 0:
            continue
        r = min(1.0, max(rasio, kecil / len(Fw)))
        me = bpy.data.meshes.new("t")
        me.from_pydata(V[i].tolist(), [], Fw.tolist())
        ob = bpy.data.objects.new("t", me)
        bpy.context.scene.collection.objects.link(ob)
        md = ob.modifiers.new("d", "DECIMATE")
        md.ratio = r
        ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        P = np.zeros(len(ev.vertices) * 3)
        ev.vertices.foreach_get("co", P)
        P = P.reshape(-1, 3)
        ev.calc_loop_triangles()
        T = np.zeros(len(ev.loop_triangles) * 3, int)
        ev.loop_triangles.foreach_get("vertices", T)
        T = T.reshape(-1, 3)
        bpy.data.objects.remove(ob)
        if len(T) == 0:
            continue
        kd = KDTree(len(V))
        for a, p in enumerate(V):
            kd.insert(p, a)
        kd.balance()
        fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
        fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12)
        dekat = [kd.find_n(p, 10) for p in P]
        q = Larik()
        VV, NN, ada, FF = [], [], {}, []
        for f, n in zip(T, fn):
            t = []
            for a in f:
                c = [x[1] for x in dekat[a]]
                d0 = dekat[a][0][2] + 0.004
                sk = [(N[x[1]] @ n) - 0.35 * (x[2] / d0 - 1 if x[2] > d0 else 0) for x in dekat[a]]
                nn = N[c[int(np.argmax(sk))]]
                if nn @ n < 0.2:
                    nn = n
                k = (a, *np.round(nn * 12).astype(int))
                if k not in ada:
                    ada[k] = len(VV)
                    VV.append(P[a])
                    NN.append(nn)
                t.append(ada[k])
            FF.append(t)
        q.V, q.N, q.F = np.array(VV), np.array(NN), np.array(FF)
        q.U, q.W, q.K = np.zeros((len(VV), 2)), np.tile(W, (len(VV), 1)), np.full(len(VV), K)
        H.tambah(q)
    return H


def ao(L, bv, sel=70):
    """AO setengah bola 0,7 m dan keterbukaan 2 m ke atas; dihitung per petak lalu dipakai bersama."""
    rng = np.random.default_rng(5)
    D = rng.normal(size=(30, 3))
    D /= np.linalg.norm(D, axis=1, keepdims=True)
    th = np.linspace(0.1, math.pi - 0.1, 7)
    G = np.concatenate([np.stack([np.cos(th), np.sin(th), 0 * th], 1), np.stack([0 * th, np.sin(th), np.cos(th)], 1)])
    kunci = np.concatenate([np.round(L.V * sel), np.round(L.N * 2)], 1).astype(int)
    _, i, b = np.unique(kunci, axis=0, return_index=True, return_inverse=True)
    H = np.zeros((len(i), 2))
    for a, j in enumerate(i):
        nn = L.N[j]
        p = Vector(L.V[j] + nn * 0.004)
        d = D * np.where(D @ nn < 0, -1, 1)[:, None]
        w = d @ nn
        o = sum(z for q, z in zip(d.tolist(), w) if bv.ray_cast(p, q, 0.7)[0] is None) / w.sum()
        x = G @ nn + 0.1
        g = x > 0.1
        H[a] = min(o * 1.12, 1), (sum(z for q, z in zip(G[g].tolist(), x[g]) if bv.ray_cast(p, q, 2.0)[0] is None) / x[g].sum() if g.any() else 0)
    return H[b.ravel()], len(i)


def pohon(*Ls):
    q = Larik()
    for L in Ls:
        q.tambah(L)
    V = q.V.tolist() + [(-9, 0, 9), (9, 0, 9), (9, 0, -9), (-9, 0, -9)]
    o = len(q.V)
    return BVHTree.FromPolygons(V, q.F.tolist() + [(o, o + 1, o + 2), (o, o + 2, o + 3)])


def roda4(b, rd):
    q = Larik()
    for sg in rd:
        for z in b.c["por"]:
            q.tambah(Larik(rd[sg], o=(sg * (b.hw - 0.118), b.c["rr"], z)))
    return q


if __name__ == "__main__":
    keluar, jenis = sys.argv[1:3]
    t0 = time.time()
    jam = lambda s: print("%s: %s %.0f s" % (jenis, s, time.time() - t0), flush=True)
    bagian, titik = {}, {}
    # ---- tingkat 0 ----
    b, m, g, rd, R, R2, R3 = buat(jenis, 0)
    kb, st, jr, u = kabin(b, R, R2, R3)
    jam("bentuk 0")
    miring = RX(0.35)
    B0, K0, G0, S0 = Larik(m), tipis(Larik(kb).satukan(), 0.42), Larik(g), tipis(Larik(st).satukan(), 0.5)
    Sd = lambda L: (setattr(L, "V", L.V @ miring.T + u["setir"]), setattr(L, "N", L.N @ miring.T), L)[2]
    bv = pohon(B0, K0, roda4(b, rd))
    jam("tipis 0")
    rk, ra = Larik(rd[1]), Larik(rd[-1])
    bagian.update(badan=B0, kabin=K0, kaca=G0, setir=S0, jarum=Larik(jr), roda_ki=rk, roda_ka=ra)
    # ---- mobil parkir ----
    b1, m1, g1, rd1, R_, R2_, R3_ = buat(jenis, 1)
    kb1, st1, _, _ = kabin(b1, R_, R2_, R3_)
    jam("bentuk 1")
    kab1 = Larik(kb1).satukan()
    isi = tipis(kab1, 0.36).tambah(Sd(tipis(Larik(st1).satukan(), 0.3)))
    bagian["isi0"] = isi.tambah(roda4(b, {k: v for k, v in rd.items()}))
    b1L = Larik(m1).satukan()
    r1 = roda4(b1, rd1).satukan()
    bagian["p1"] = tipis(b1L, 0.62).tambah(tipis(kab1, 0.10, 12)).tambah(tipis(r1, 0.42)).tambah(Sd(tipis(Larik(st1).satukan(), 0.10)))
    bagian["k1"] = tipis(Larik(g1).satukan(), 0.6)
    gj = Larik(g1).satukan()
    gelap = gj.K == KILAP
    gj.W[gelap] = np.array(KACA_JAUH)
    bagian["p2"] = tipis(b1L, 0.10, 6).tambah(tipis(gj, 0.30, 12)).tambah(tipis(r1, 0.06, 24))
    jam("tipis 1")
    kepala = {"bagian": [], "titik": {}}
    data = b""
    f4 = lambda a, q: (np.round(np.asarray(a) * q) / q).astype("<f4").tobytes()
    for nm, L in bagian.items():
        L.satukan()
        if nm.startswith("roda"):                                  # roda berputar: AO dari dirinya sendiri di dalam ruang roda
            sg = 1 if nm == "roda_ki" else -1
            o = np.array([sg * (b.hw - 0.118), b.c["rr"], b.c["por"][0]])
            q = Larik()
            q.tambah(L)
            q.V = L.V + o
            H, n = ao(q, bv)
        elif nm == "setir":
            q = Larik()
            q.tambah(L)
            H, n = ao(Sd(q), bv)
        elif nm == "jarum":
            H, n = np.ones((len(L.V), 2)) * 0.9, 0
        elif nm in ("kaca", "k1"):
            H, n = np.ones((len(L.V), 2)), 0
        else:
            H, n = ao(L, bv, 70 if nm in ("badan", "kabin") else 40)
        ada2 = bool(np.abs(L.U).max() > 0)
        c = np.concatenate([np.round(np.sqrt(np.clip(L.W, 0, 1)) * 255), L.K[:, None] * 16], 1).astype(np.uint8)
        # segitiga: urutan arah Godot (searah jarum jam dari depan), mengikuti normal titiknya
        c3 = np.cross(L.V[L.F[:, 1]] - L.V[L.F[:, 0]], L.V[L.F[:, 2]] - L.V[L.F[:, 0]])
        F = np.where(((c3 * L.N[L.F].mean(1)).sum(1) > 0)[:, None], L.F[:, ::-1], L.F)
        ur = np.argsort(F.min(1), kind="stable")
        kepala["bagian"].append({"nama": nm, "nv": len(L.V), "ni": int(F.size), "uv2": ada2})
        data += f4(L.V, 8192) + f4(L.N, 128) + c.tobytes() + f4(H, 128) + (f4(L.U, 4096) if ada2 else b"") + F[ur].astype("<u4").tobytes()
        print("  %-8s segitiga %6d titik %6d ao %d" % (nm, len(F), len(L.V), n), flush=True)
    jam("ao")
    c = b.c
    lm = b.med.samping([(b.t_x(0.62 * b.kx, b.FY(0.67)), b.FY(0.67))])[0]
    kepala["titik"] = {"mata": u["mata"].tolist(), "setir": u["setir"].tolist(), "jam": [u["dx"], u["bt"] + 0.012 - 0.036, u["c1"] - 0.352 - 0.004], "lampu": lm.tolist(),
                       "cermin": [0, float(b.med.atas([(0, c["kd"][1][0] + 0.08)])[0, 1]) - 0.115, c["kd"][1][0] + 0.045]}
    w = c["web"]
    kepala["ukuran"] = dict(h=c["h2"], hw=c["hw"], rr=c["rr"], por=list(c["por"]), jejak=c["hw"] - 0.118, **w)
    k = json.dumps(kepala).encode()
    k += b" " * (-len(k) % 4)
    with open(os.path.join(keluar, jenis + ".bin"), "wb") as f:
        f.write(gzip.compress(np.uint32(len(k)).tobytes() + k + data, 9, mtime=0))
    jam("selesai, %.1f MB" % (os.path.getsize(os.path.join(keluar, jenis + ".bin")) / 1e6))
