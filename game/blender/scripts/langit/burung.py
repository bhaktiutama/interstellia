"""Merpati (berdiri, berjalan, terbang), burung kawanan, dan angsa formasi V. python -I burung.py <folder>  -> Burung.glb: SM_merpati, SM_merpati_jauh, SM_kecil, SM_angsa.
z = maju, y = atas, asal di tanah (merpati) atau pusat badan (terbang). COLOR = (warna akar, bagian x 32 / 255); UV = (letak sepanjang bentang atau badan, AO).
Bagian: 0 badan, 1 kepala, 2 kaki kiri, 3 kaki kanan, 4 sayap terlipat, 5 sayap kiri terbuka, 6 sayap kanan terbuka, 7 mata."""
import math
import os
import sys

import bpy
import numpy as np

PI = math.pi
lin = lambda c: ((np.asarray(c, float) / 255) ** 2.2)
halus = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))


class M:
    def __init__(s):
        s.V, s.F, s.C, s.U = [], [], [], []

    def kisi(s, P, C, bg, U=None, dua=False):
        """P (j, i, 3), C (j, i, 3) warna srgb."""
        P, C = np.asarray(P, float), np.asarray(C, float)
        j, i = P.shape[:2]
        o = len(s.V)
        s.V += list(P.reshape(-1, 3))
        s.C += [np.append(np.sqrt(lin(c)), bg * 32 / 255) for c in C.reshape(-1, 3)]
        s.U += list(np.asarray(U, float).reshape(-1, 2)) if U is not None else [(0, 1)] * (j * i)
        for a in range(j - 1):
            for b in range(i - 1):
                q = [o + a * i + b, o + a * i + b + 1, o + (a + 1) * i + b + 1, o + (a + 1) * i + b]
                s.F += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]


def loft(m, S, n, warna, bg, U=None):
    """S: [(z, y, rx, ry)] mengikuti garis badan; bidang tegak lurus garisnya."""
    S = np.asarray(S, float)
    t = np.gradient(S[:, :2], axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    a = np.linspace(0, 2 * PI, n + 1)
    P, C, W = [], [], []
    for k, (z, y, rx, ry) in enumerate(S):
        nz, ny = -t[k, 1], t[k, 0]
        x = rx * np.sin(a)
        r = ry * np.cos(a)
        P.append(np.stack([x, y + r * ny, z + r * nz], 1))
        C.append([warna(k / (len(S) - 1), math.cos(q), q) for q in a])
        W.append([(k / (len(S) - 1), 0.55 + 0.45 * (0.5 + 0.5 * math.cos(q))) for q in a])
    m.kisi(np.array(P), np.array(C), bg, W)


def halus_kurva(S, n):
    S = np.asarray(S, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S[:, :2], axis=0), axis=1))]
    from numpy import interp
    q = np.linspace(0, d[-1], n)
    R = np.stack([interp(q, d, S[:, k]) for k in range(S.shape[1])], 1)
    for _ in range(3):
        R[1:-1] = 0.25 * R[:-2] + 0.5 * R[1:-1] + 0.25 * R[2:]
    return R


def pipa(m, J, r, c, bg, n=6):
    J = np.asarray(J, float)
    r = np.broadcast_to(np.asarray(r, float), (len(J),))
    T = np.gradient(J, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    P = []
    for i in range(len(J)):
        u = np.cross(T[i], [1, 0, 0.01])
        u /= np.linalg.norm(u)
        v = np.cross(T[i], u)
        a = np.linspace(0, 2 * PI, n + 1)
        P.append(J[i] + r[i] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v))
    m.kisi(P, np.broadcast_to(np.asarray(c, float), (len(J), n + 1, 3)), bg)


def bola(m, c, r, w, bg, n=8):
    a, b = np.linspace(0, 2 * PI, n + 1), np.linspace(0, PI, n // 2 + 1)
    P = np.stack([np.stack([c[0] + r * np.sin(q) * np.cos(a), np.full(n + 1, c[1] + r * math.cos(q)), c[2] - r * np.sin(q) * np.sin(a)], 1) for q in b])
    m.kisi(P, np.broadcast_to(np.asarray(w, float), P.shape), bg)


def sayap(m, sg, L, akar, y0, z0, warna, bg, halus_=True):
    """Sayap terbuka: bidang lengan dan bulu tepi satu per satu. L = panjang satu sayap."""
    n = 10 if halus_ else 4
    u = np.linspace(0, 1, n + 1)
    dpn = z0 + akar * (0.30 + 0.35 * np.sin(np.clip(u / 0.45, 0, 1) * PI / 2) - 0.55 * np.clip((u - 0.45) / 0.55, 0, 1) ** 1.6)
    blk = dpn - akar * np.interp(u, [0, 0.45, 0.8, 1], [0.80, 0.70, 0.42, 0.10])
    P, C, U = [], [], []
    for k in range(5):
        f = k / 4
        z = dpn + (blk - dpn) * f
        y = y0 + 0.030 * L / 0.31 * (np.sin(u * PI * 0.8)) * (1 - 0.3 * f) + 0.014 * L / 0.31 * math.sin(f * PI) - 0.01 * f
        P.append(np.stack([sg * (0.028 * L / 0.31 + u * L * 0.86), y, z], 1))
        C.append([warna(q, f * 0.55) for q in u])
        U.append([(q, 0.95) for q in u])
    m.kisi(P if sg > 0 else [p for p in P], C, bg, U)
    B = 19 if halus_ else 8                                                    # bulu terbang
    for i in range(B):
        q = (i + 0.5) / B
        a = np.array([np.interp(q, u, sg * (0.028 * L / 0.31 + u * L * 0.86)), np.interp(q, u, P[4][:, 1]), np.interp(q, u, blk) + 0.012])
        ujung = max(0.0, (q - 0.42) / 0.58)
        th = ujung ** 1.15 * 1.35
        pj = akar * (0.52 + 0.55 * math.sin(min(1, ujung * 1.25) * PI / 2))
        d = np.array([sg * math.sin(th), -0.10 * ujung, -math.cos(th)])
        s_ = np.array([sg * math.cos(th), 0, math.sin(th)])
        w = akar * (0.095 if halus_ else 0.27)
        tt = np.linspace(0, 1, 5 if halus_ else 2)
        lb = w * np.where(tt < 0.75, 1, np.sqrt(np.clip(1 - ((tt - 0.75) / 0.25) ** 2, 0.04, 1))) if halus_ else np.array([w, w * 0.4])
        Q = np.stack([[a + d * pj * t + s_ * l * e + np.array([0, 0.0012 * i * (1 if e else 0), 0]) for e in (-1, 0, 1)] for t, l in zip(tt, lb)])
        Q[:, 1, 1] += 0.0018
        m.kisi(Q, [[warna(q, 0.55 + 0.45 * t)] * 3 for t in tt], bg, [[(q, 0.9)] * 3 for t in tt])


def merpati(r):
    m = M()
    AB, GL, ML, UN = np.array([128, 134, 146]), np.array([52, 54, 62]), np.array([66, 82, 78]), np.array([92, 74, 100])

    def w(k, atas, a):
        c = AB * (0.92 + 0.12 * atas)
        c = c + (np.array([188, 192, 198]) - c) * halus(0.05, 0.12, k) * halus(0.24, 0.16, k) * halus(-0.2, 0.5, atas)     # tungging putih
        lh = halus(0.50, 0.62, k)
        c = c + ((ML if math.sin(a * 2 + k * 30) > 0 else UN) - c) * lh * (1 - halus(0.76, 0.84, k)) * 0.85
        return c + (np.array([78, 84, 98]) - c) * halus(0.80, 0.87, k)
    S = [(-0.100, 0.128, 0.018, 0.012), (-0.085, 0.131, 0.029, 0.023), (-0.06, 0.134, 0.042, 0.036), (-0.02, 0.139, 0.053, 0.052), (0.02, 0.146, 0.056, 0.059), (0.048, 0.158, 0.050, 0.055), (0.069, 0.176, 0.037, 0.041), (0.080, 0.194, 0.027, 0.029), (0.087, 0.211, 0.0215, 0.023),
         (0.092, 0.226, 0.0195, 0.021), (0.098, 0.240, 0.0200, 0.0215), (0.104, 0.252, 0.0185, 0.0185), (0.109, 0.261, 0.0125, 0.0115), (0.111, 0.266, 0.002, 0.002)]
    S = halus_kurva(S, 34 if r else 12)
    n = 24 if r else 8
    ib = int(len(S) * 0.80)
    loft(m, S[:ib + 1], n, lambda k, at, a: w(k * 0.80, at, a), 0)
    loft(m, S[ib:], n, lambda k, at, a: w(0.80 + 0.2 * k, at, a), 1)
    y, z = 0.2425, 0.118
    pipa(m, [(0, y + 0.002, z - 0.004), (0, y + 0.0015, z + 0.006), (0, y - 0.001, z + 0.014), (0, y - 0.005, z + 0.021)], [0.0062, 0.0048, 0.0032, 0.0008], (64, 60, 62), 1, 8 if r else 4)
    if r:
        for sg in (-1, 1):
            bola(m, (sg * 0.0030, y + 0.0052, z + 0.0035), 0.0034, (226, 222, 214), 1, 6)
            bola(m, (sg * 0.0148, 0.2475, 0.1085), 0.0044, (214, 96, 30), 7, 8)
            bola(m, (sg * 0.0174, 0.2477, 0.1091), 0.0025, (10, 9, 9), 7, 6)
    for sg, bg in ((-1, 2), (1, 3)):
        x = sg * 0.020
        MR = (168, 62, 58)
        pipa(m, [(x, 0.108, -0.004), (x, 0.082, -0.002), (x, 0.066, -0.006)], [0.017, 0.012, 0.005], AB * 0.95, bg, 8 if r else 4)
        pipa(m, [(x, 0.070, -0.005), (x, 0.036, -0.011), (x, 0.007, 0.004)], [0.0032, 0.0027, 0.0030], MR, bg, 6 if r else 3)
        if r:
            for a, p in ((-0.55, 0.026), (0.0, 0.031), (0.55, 0.026), (PI, 0.016)):
                pipa(m, [(x, 0.006, 0.004), (x + math.sin(a) * p * 0.6, 0.0045, 0.004 + math.cos(a) * p * 0.6), (x + math.sin(a) * p, 0.0012, 0.004 + math.cos(a) * p)], [0.0028, 0.0022, 0.0008], MR, bg, 5)

    def bulu(q, f):                                                            # warna sayap: abu, dua palang hitam, ujung gelap
        c = AB * (1.06 - 0.10 * f)
        b1, b2 = halus(0.52, 0.55, f) * halus(0.66, 0.63, f), halus(0.28, 0.31, f) * halus(0.40, 0.37, f)
        c = c + (GL * 0.7 - c) * max(b1, b2) * halus(0.60, 0.50, q)
        return c + (GL - c) * max(halus(0.50, 0.72, q) * halus(0.35, 0.6, f), halus(0.90, 0.97, f) * 0.6)
    for sg in (-1, 1):                                                         # sayap terlipat menutup sisi badan
        nu, nv = (18, 9) if r else (5, 3)
        P, C = [], []
        for i in range(nu + 1):
            u = i / nu
            zz = 0.058 - 0.205 * u
            yy = np.interp(u, [0, 0.3, 0.6, 1], [0.156, 0.150, 0.140, 0.126])
            hh = np.interp(u, [0, 0.12, 0.35, 0.6, 0.85, 1], [0.006, 0.030, 0.040, 0.030, 0.012, 0.002])
            rx = np.interp(-zz, -S[::-1, 0] if False else np.linspace(-0.07, 0.10, 30), np.interp(np.linspace(0.07, -0.10, 30), S[:ib, 0], S[:ib, 2])) if zz > -0.095 else 0.018
            b = []
            for j in range(nv + 1):
                v = -1 + 2 * j / nv
                x = (rx + 0.005) * math.sqrt(max(0.05, 1 - 0.55 * v * v)) if u < 0.75 else 0.018 * (1 - (u - 0.75) * 2.4) + 0.006 * (1 - v * v)
                b.append((sg * x, yy + hh * v, zz + 0.012 * v))
            P.append(b)
            C.append([bulu(0.3 if u < 0.7 else 0.9, 0.06 + 0.94 * u) for _ in range(nv + 1)])
        m.kisi(P if sg < 0 else [p[::-1] for p in P], C, 4)
    ekor(m, r, 0.128, -0.092, 0.105, 0.020, 0.034, AB * 0.9, GL)
    for sg, bg in ((-1, 5), (1, 6)):
        sayap(m, sg, 0.31, 0.125, 0.158, 0.012, bulu, bg, r)
    return m


def ekor(m, r, y, z, pj, l0, l1, A, G):
    n = 9 if r else 3
    for i in range(n):
        e = (i / (n - 1) - 0.5) * 2
        P, C = [], []
        for t in np.linspace(0, 1, 6 if r else 2):
            x = e * (l0 + (l1 - l0) * t)
            w = 0.007 * (l1 / 0.034) * (1 if r else 2.4) * (1 if t < 0.95 else 0.6)
            P.append([(x - w, y - 0.012 * t - abs(e) * 0.004, z - pj * t), (x, y + 0.0015 - 0.012 * t, z - pj * t - 0.002), (x + w, y - 0.012 * t - abs(e) * 0.004, z - pj * t)])
            C.append([np.asarray(A) + (np.asarray(G) - A) * halus(0.68, 0.76, t) * halus(0.96, 0.90, t)] * 3)
        m.kisi(P, C, 0)


def terbang(L, akar, S, warna_badan, warna_sayap, paruh, pj_ekor, kaki=None):
    m = M()
    S = halus_kurva(S, 16)
    loft(m, S, 10, warna_badan, 0)
    z, y = S[-1][0], S[-1][1]
    pipa(m, [(0, y, z - 0.012), (0, y - 0.004, z + paruh[0] * 0.5), (0, y - 0.010, z + paruh[0])], [paruh[1], paruh[1] * 0.75, paruh[1] * 0.2], paruh[2], 0, 6)
    ekor(m, False, S[0][1], S[0][0] + 0.02, pj_ekor, 0.02 * L / 0.31, 0.04 * L / 0.31, warna_sayap(0.1, 0.5), warna_sayap(1, 1))
    for sg, bg in ((-1, 5), (1, 6)):
        sayap(m, sg, L, akar, S[:, 1].mean() + 0.02 * L / 0.31, 0.01, warna_sayap, bg, False)
    return m


def tulis(m, nama, mat):
    me = bpy.data.meshes.new(nama)
    V = np.array(m.V)
    me.from_pydata([(p[0], -p[2], p[1]) for p in V], [], m.F)
    a = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.array(m.C, np.float32).ravel())
    u = me.uv_layers.new(name="UVMap")
    q = np.array(m.U)[np.array(m.F).ravel()].copy()
    q[:, 1] = 1 - q[:, 1]
    u.data.foreach_set("uv", q.astype(np.float32).ravel())
    me.materials.append(mat)
    me.validate()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(nama, me)
    bpy.context.collection.objects.link(ob)
    print(nama, len(m.V), len(m.F))


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat = bpy.data.materials.new("M_burung")
    tulis(merpati(True), "SM_merpati", mat)
    tulis(merpati(False), "SM_merpati_jauh", mat)
    ck, ht = np.array([64, 58, 52]), np.array([30, 29, 30])
    kecil = terbang(0.20, 0.075, [(-0.085, 0, 0.010, 0.008), (-0.04, 0.0, 0.028, 0.026), (0.0, 0.002, 0.034, 0.034), (0.04, 0.006, 0.030, 0.030), (0.065, 0.012, 0.020, 0.020), (0.085, 0.016, 0.019, 0.019), (0.100, 0.015, 0.006, 0.006)],
                    lambda k, at, a: ck + (np.array([168, 156, 140]) - ck) * halus(-0.1, -0.7, at), lambda q, f: ck + (ht - ck) * halus(0.3, 0.9, max(q, f)), (0.018, 0.0045, (60, 54, 46)), 0.07)
    tulis(kecil, "SM_kecil", mat)
    pt, ab = np.array([196, 190, 180]), np.array([118, 104, 90])
    angsa = terbang(0.82, 0.30, [(-0.30, 0.0, 0.03, 0.025), (-0.18, -0.01, 0.10, 0.09), (0.0, -0.02, 0.125, 0.12), (0.16, 0.0, 0.10, 0.095), (0.26, 0.02, 0.055, 0.055), (0.38, 0.03, 0.036, 0.036), (0.52, 0.035, 0.032, 0.032), (0.60, 0.045, 0.040, 0.040), (0.665, 0.040, 0.020, 0.020)],
                    lambda k, at, a: (np.array([24, 24, 26]) if k > 0.60 and not (0.86 < k < 0.93 and at < 0.3) else (np.array([226, 224, 218]) if k > 0.6 else ab + (pt - ab) * halus(0.1, -0.7, at))), lambda q, f: ab + (np.array([44, 38, 34]) - ab) * halus(0.35, 0.9, max(q * 0.9, f)), (0.06, 0.014, (26, 26, 28)), 0.16)
    tulis(angsa, "SM_angsa", mat)
    f = os.path.join(sys.argv[1], "Burung")
    bpy.ops.wm.save_as_mainfile(filepath=f + ".blend", compress=True)
    bpy.ops.export_scene.gltf(filepath=f + ".glb", export_format="GLB", export_yup=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT")
