"""Tanaman jagung per tahap, tiap daun dimodel: pelepah, lipatan ibu tulang, tepi bergelombang, puntiran, dan kulai.

python -I jagung.py <folder keluaran> [--lihat]     (jalankan tekstur_jagung.py dulu ke folder yang sama)

Jagung.glb: SM_Jagung_<tahap>_<ragam>_LOD<k>, ukuran nyata dalam meter, y ke atas.
  tahap: 1 bibit 3 daun, 2 setinggi lutut (8 daun), 3 berbunga dengan rambut tongkol, 4 masak (kelobot kering), 5 mati kering.
  UV = lembar T_Jagung_*; UV2 = (lentur 0..1 untuk angin, acak per daun); COLOR = (naungan, tinggi 0..1, organ, 1).
SM_Tongkol_LOD0..1: tongkol panen terkupas. T_Jagung_Warna / Rinci.webp selesai (malai dirender dari model bulir di sini).
Acuan ukuran di docs/app/acuan-ladang.md.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy  # noqa
import numpy as np
from scipy import ndimage as nd

import bentuk as B
from tekstur_jagung import H as TH, W as TW, simpan

KELUAR = sys.argv[1]
UP = np.array([0, 1.0, 0])


def sat(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class M:
    def __init__(s):
        s.V, s.N, s.U, s.U2, s.C, s.F, s.n = [], [], [], [], [], [], 0
        s.organ = 0.0                                        # 0 daun dan batang, 0,5 tongkol, 1 malai: disembunyikan sebelum berbunga

    def kisi(s, P, U, lentur, acak, ao=1.0, N=None, tutup=False):
        P = np.asarray(P, float)
        a, b = P.shape[:2]
        if N is None:
            N = sat(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
            if tutup:
                N[:, 0] = N[:, -1] = sat(N[:, 0] + N[:, -1])
        le = np.broadcast_to(np.asarray(lentur, float), (a, b))
        ao = np.broadcast_to(np.asarray(ao, float), (a, b))
        s.V.append(P.reshape(-1, 3)), s.N.append(np.broadcast_to(N, P.shape).reshape(-1, 3)), s.U.append(np.asarray(U, float).reshape(-1, 2))
        s.U2.append(np.stack([le.ravel(), np.full(a * b, acak)], 1))
        s.C.append(np.stack([ao.ravel(), np.zeros(a * b), np.full(a * b, s.organ), np.ones(a * b)], 1))
        i = (np.arange(a - 1)[:, None] * b + np.arange(b - 1)).ravel() + s.n
        s.F += [np.stack([i, i + 1, i + b + 1], 1), np.stack([i, i + b + 1, i + b], 1)]
        s.n += a * b

    def d(s):
        V, F = np.concatenate(s.V), np.concatenate(s.F)
        a = V[F]
        F = F[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-9]
        C = np.concatenate(s.C)
        C[:, 1] = np.clip(V[:, 1] / max(V[:, 1].max(), 1e-3), 0, 1)
        return dict(V=V, N=np.concatenate(s.N), U=np.concatenate(s.U), U2=np.concatenate(s.U2), C=C, F=F)


def kulit_uv(kolom, baris, u, v):
    return np.stack([(kolom + 0.02 + 0.96 * np.asarray(u)) / B.KOLOM, (baris + 0.02 + 0.96 * np.asarray(v)) / 4], -1)


def daun(m, rng, o, az, L, lw, kolom, tegak, kulai, lod, puntir=0.3, gel=1.0, lipat=1.0, keriting=0.0, lentur0=0.0, ao=(0.55, 1.0)):
    """o = pangkal helai; tegak = sudut awal dari tegak lurus tanah (rad); kulai = total belokan sampai ujung (rad)."""
    ns = {0: 21, 1: 7, 2: 4}[lod]
    x = {0: np.array([-1, -0.58, 0.0, 0.58, 1.0]), 1: np.array([-1, 0.0, 1]), 2: np.array([-1, 1.0])}[lod]
    t = np.linspace(0, 1, ns + 1)
    halus = np.linspace(0, 1, 61)
    # sudut kelengkungan: tegak dulu, melengkung paling kuat di 35 sampai 65 persen panjang
    pk = rng.uniform(0.40, 0.58)
    th = tegak + kulai * (1 / (1 + np.exp(-(halus - pk) * 8)) - 1 / (1 + math.exp(pk * 8))) + 0.10 * np.sin(halus * 5 + rng.random() * 6) * halus
    maju = np.array([math.cos(az), 0, math.sin(az)])
    sam = np.array([-maju[2], 0, maju[0]])
    belok = rng.normal(0, 0.22) * halus ** 2                                               # daun tidak jatuh lurus di satu bidang
    arah = np.sin(th)[:, None] * (np.cos(belok)[:, None] * maju + np.sin(belok)[:, None] * sam) + np.cos(th)[:, None] * UP
    C = o + np.concatenate([[np.zeros(3)], np.cumsum((arah[1:] + arah[:-1]) / 2, 0) * (L / 60)])
    ambil = lambda A: np.stack([np.interp(t, halus, A[:, i]) for i in range(3)], 1)
    c, T = ambil(C), sat(ambil(arah))
    W = sat(np.cross(T, UP) * 1.0)
    W = np.where((np.abs(T[:, 1:2]) > 0.995), sam, W)
    W = W * np.sign((W @ sam))[:, None]
    N = sat(np.cross(W, T))
    N = N * np.sign(N @ UP + 1e-6)[:, None] if tegak + kulai < 1.5 else N
    pt = puntir * np.sin(t * 2.2 + rng.random() * 0.8) * t + keriting * t ** 1.5 * rng.choice([-1, 1])
    W2 = W * np.cos(pt)[:, None] + N * np.sin(pt)[:, None]
    N2 = np.cross(W2, T)
    N2 = N2 * np.sign((N2 * N).sum(1))[:, None]
    lb = B.lebar(t) * lw / 2
    lipatan = lipat * (0.62 * (1 - t) ** 1.6 + 0.10)                                          # palung V dalam di pangkal, hampir rata di ujung
    lipatan = lipatan + keriting * 0.9 * t
    g1, g2, f = rng.random() * 6.28, rng.random() * 6.28, L / rng.uniform(0.17, 0.26)
    P, U, Le, Ao = [], [], [], []
    a0 = rng.random()
    for i, ti in enumerate(t):
        ax = np.abs(x)
        q = lb[i]
        ang = lipatan[i] * ax                                                                # makin ke tepi makin naik
        sx, sn = np.sign(x) * q * ax * np.cos(ang), q * ax * np.sin(ang)
        wv = gel * 0.0105 * min(1, q / 0.03) * np.sin(ti * f * 6.28 + np.where(x < 0, g1, g2)) * ax ** 2.5 * min(1, ti * 5) * (1 - ti * 0.5)
        P.append(c[i] + sx[:, None] * W2[i] + (sn + wv)[:, None] * N2[i])
        U.append(B.uv_daun(kolom, x * B.lebar(ti), np.full(len(x), ti)))
        Le.append(np.full(len(x), lentur0 + (1 - lentur0) * ti ** 1.6))
        Ao.append(np.full(len(x), ao[0] + (ao[1] - ao[0]) * min(1, ti * 2.5)) * (1 - 0.18 * (ax < 0.3)))
    P = np.array(P)
    nn = sat(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
    if (nn[1, len(x) // 2] @ N2[1]) < 0:                                                     # permukaan atas daun selalu muka depan
        P, U, Le, Ao = P[:, ::-1], np.array(U)[:, ::-1], np.array(Le)[:, ::-1], np.array(Ao)[:, ::-1]
    m.kisi(P, U, Le, a0, Ao)


def tabung(m, J, r, seg, uvf, lentur, ao=1.0, acak=0.5):
    J = np.asarray(J, float)
    r = np.broadcast_to(np.asarray(r, float), (len(J),))
    T = sat(np.gradient(J, axis=0))
    a = np.linspace(0, 2 * np.pi, seg + 1)
    b = sat(np.cross(T, [0.13, 0.07, 1.0]))
    u = np.cross(T, b)
    P = J[:, None] + r[:, None, None] * (np.cos(a)[None, :, None] * b[:, None] - np.sin(a)[None, :, None] * u[:, None])
    v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))])
    m.kisi(P, uvf(a / (2 * np.pi), v / max(v[-1], 1e-9)), np.broadcast_to(np.asarray(lentur, float).reshape(-1, 1), P.shape[:2]), acak, ao, tutup=True)


def ruas(m, pos, ys, rb, ra, seg, lod, kering, H):
    """Batang beruas: tiap ruas sel tekstur sendiri, buku sedikit membesar."""
    br = B.BARIS_KULIT["batang_kering" if kering else "batang"]
    a = np.linspace(0, 2 * np.pi, seg + 1)
    for k in range(len(ys) - 1):
        q = np.array([0, 0.06, 0.94, 1]) if lod == 0 else np.array([0, 1.0])
        P, U = [], []
        for t in q:
            y = ys[k] + (ys[k + 1] - ys[k]) * t
            f = y / H
            r = (rb + (ra - rb) * f) * (1.13 if t in (0, 1) and lod == 0 else 1.0)
            pipih = 1.0 + 0.10 * (-1) ** k                                                    # sisi yang memeluk tongkol lebih pipih
            P.append(pos(y) + np.stack([np.cos(-a) * r * pipih, np.zeros(seg + 1), np.sin(-a) * r / pipih], 1))
            U.append(kulit_uv(B.KULIT, br, a / (2 * np.pi), np.full(seg + 1, 1 - t)))
        m.kisi(np.array(P), np.array(U), 0.0, 0.5, 0.45 + 0.55 * min(1, ys[k] / H * 1.6), tutup=True)


def pelepah(m, pos, y0, y1, r, az, seg, kering):
    """Pangkal daun memeluk batang satu ruas lalu membuka ke helai."""
    a = az + np.linspace(-2.75, 2.75, seg + 1)
    P, U = [], []
    for t in np.linspace(0, 1, 4):
        rr = r * (1.10 + 0.22 * t ** 3)
        P.append(pos(y0 + (y1 - y0) * t) + np.stack([np.cos(a) * rr, np.zeros(len(a)), np.sin(a) * rr], 1) + np.array([math.cos(az), 0, math.sin(az)]) * r * 0.35 * t ** 4)
        U.append(kulit_uv(B.KULIT, 1, np.linspace(0, 1, len(a)), np.full(len(a), 0.25 + 0.5 * t)) if kering else kulit_uv(B.RAMBUT, B.BARIS_RAMBUT["pelepah"], np.linspace(0, 1, len(a)), np.full(len(a), t)))
    P, U = np.array(P)[:, ::-1], np.array(U)[:, ::-1]
    m.kisi(P, U, 0.0, 0.5, 0.62)


def tongkol(m, rng, o, az, miring, L, R, kering, lod):
    """Tongkol berkelobot di ketiak daun; rambut segar terurai atau cokelat kusut."""
    maju = np.array([math.cos(az), 0, math.sin(az)])
    d = sat(maju * math.sin(miring) + UP * math.cos(miring))
    s_ = np.linspace(0, 1, 9 if lod == 0 else 4)
    r = R * np.clip(np.sin(np.clip(0.18 + s_ * 0.88, 0, 1) * np.pi) ** 0.55, 0.05, 1) * np.where(s_ > 0.85, 1 - (s_ - 0.85) * 3.2, 1)
    J = o + d * (s_ * L)[:, None] + maju * (0.012 * np.sin(s_ * 3))[:, None]
    br = B.BARIS_KULIT["kelobot_kering" if kering else "kelobot"]
    tabung(m, J, r, 12 if lod == 0 else 6, lambda u, v: np.stack([kulit_uv(B.KULIT, br, u, np.full(len(u), q)) for q in v]), 0.05, np.linspace(0.6, 1, len(s_))[:, None])
    if lod == 0:                                                                              # ujung kelobot melengkung ke luar
        for k in range(4):
            a = rng.random() * 6.28
            u = sat(np.cross(d, UP + 0.01) * math.cos(a) + np.cross(d, np.cross(d, UP)) * math.sin(a))
            w = np.cross(d, u)
            q0 = o + d * L * 0.80 + u * R * 0.55
            P, U = [], []
            pj = L * rng.uniform(0.26, 0.42)
            for t in np.linspace(0, 1, 5):
                c = q0 + d * pj * (t - 0.25 * t * t) + u * pj * (0.55 if kering else 0.22) * t * t
                lb = R * 0.62 * (1 - t ** 1.6)
                P.append([c - w * lb, c + u * lb * 0.25, c + w * lb])
                U.append(kulit_uv(B.KULIT, br, np.array([0.3, 0.45, 0.6]) + 0.1 * k, np.full(3, 0.55 + 0.4 * t)))
            m.kisi(P, U, 0.1, rng.random())
    e = o + d * L * 0.93
    ket = B.BARIS_RAMBUT["cokelat" if kering else "segar"]
    pj = 0.075 if kering else 0.11
    for k in range(4 if lod == 0 else 1):
        a = k * 1.57 + rng.random()
        u = sat(np.cross(d, [0.3, 0.1, 1.0]))
        u = sat(u * math.cos(a) + np.cross(d, u) * math.sin(a))
        w = np.cross(d, u)
        P, U = [], []
        for t in np.linspace(0, 1, 5 if lod == 0 else 3):
            c = e + d * pj * (0.75 * t - 0.55 * t * t) + u * pj * 0.55 * t - UP * pj * 0.75 * t * t
            lb = 0.030 * (0.55 + 0.6 * t)
            P.append([c - w * lb, c + w * lb])
            U.append([[(B.RAMBUT + 0.06) / 8, (ket + 0.02 + 0.93 * t) / 4], [(B.RAMBUT + 0.94) / 8, (ket + 0.02 + 0.93 * t) / 4]])
        m.kisi(P, U, 0.4, rng.random())


def malai(m, rng, o, tinggi, lod, kering):
    n = (11 if lod == 0 else 4)
    for i in range(n):
        utama = i == 0
        L = tinggi * (1.0 if utama else rng.uniform(0.52, 0.72))
        az, el = rng.random() * 6.28 if i else 0, (0.04 if utama else rng.uniform(0.45, 1.05))
        maju = np.array([math.cos(az), 0, math.sin(az)])
        o1 = o + UP * (0 if utama else rng.uniform(0.02, 0.35) * tinggi * 0.55)
        c = []
        p = o1.copy()
        ks = 5 if lod == 0 else 2
        for j in range(ks + 1):
            c.append(p.copy())
            th = el + (0.0 if utama else 0.75) * (j / ks) ** 1.4 + (0.2 if utama else 0)*(j/ks)**2
            p = p + (maju * math.sin(th) + UP * math.cos(th)) * L / ks
        c = np.array(c)
        T = sat(np.gradient(c, axis=0))
        W1 = sat(np.cross(T, sat(rng.normal(0, 1, 3))))
        for W in ((W1, np.cross(T, W1)) if lod == 0 else (W1,)):
            lb = 0.0135 if lod == 0 else 0.020
            v = np.linspace(0.02, 0.98, ks + 1) * 0.5 + (0.5 if kering else 0)
            P = np.stack([c - W * lb, c + W * lb], 1)
            U = np.stack([np.stack([np.full(ks + 1, (B.MALAI + 0.04) / 8), v], 1), np.stack([np.full(ks + 1, (B.MALAI + 0.96) / 8), v], 1)], 1)
            m.kisi(P, U, 0.6 + 0.4 * np.linspace(0, 1, ks + 1)[:, None], rng.random())


def tanaman(tahap, ragam, lod):
    rng = np.random.default_rng(100 * tahap + ragam)
    m = M()
    if tahap == 1:                                                                            # V3: 3 daun terbuka, daun ke-4 menggulung; 15 sampai 22 cm
        H = rng.uniform(0.075, 0.10)
        mir = rng.normal(0, 0.10, 2)
        pos = lambda y: np.array([mir[0] * y, y, mir[1] * y])
        ry = [-0.02, H * 0.5, H]
        tabung(m, [pos(y) for y in ry], [0.0050, 0.0046, 0.0040], 8 if lod == 0 else 5, lambda u, v: np.stack([kulit_uv(B.RAMBUT, 3, u, np.full(len(u), q)) for q in v]), 0.0, 0.75)
        az = rng.random() * 6.28
        for i, (L, lw, y, tg, kl) in enumerate([(0.055, 0.014, 0.35, 0.95, 0.9), (0.12, 0.018, 0.60, 0.70, 1.15), (0.19, 0.024, 0.85, 0.42, 1.25), (0.15, 0.018, 0.98, 0.14, 0.45)]):
            daun(m, rng, pos(y * H), az + math.pi * (i % 2) + rng.normal(0, 0.25), L * rng.uniform(0.9, 1.1), lw, B.DAUN_B, tg, kl, lod, 0.25, 0.4, 1.3 if i < 3 else 2.0, ao=(0.75, 1))
        return m.d()
    # tahap 2 sampai 5: data umum
    H, nd_, Lm, lwm, rb, ra = {2: (0.40, 8, 0.58, 0.068, 0.012, 0.008), 3: (2.12, 15, 0.84, 0.093, 0.0125, 0.0055), 4: (2.10, 15, 0.80, 0.088, 0.0120, 0.0050), 5: (0.95, 10, 0.56, 0.060, 0.0085, 0.0040)}[tahap]
    H *= rng.uniform(0.95, 1.05)
    kering = tahap in (4, 5)
    mir, len_ = rng.normal(0, 0.018 if tahap != 5 else 0.07, 2), rng.normal(0, 0.012, 2)
    pos = lambda y: np.array([mir[0] * y + len_[0] * math.sin(y * 3), y, mir[1] * y + len_[1] * math.sin(y * 2.6 + 1)])
    nb = nd_ + 1
    w = np.linspace(0.45, 1.25, nb)
    ys = np.concatenate([[-0.03], np.cumsum(w) / w.sum() * H])
    seg = {0: 9, 1: 5, 2: 3}[lod]
    ruas(m, pos, ys, rb, ra, seg, lod, kering and tahap == 5 or (kering and ragam != 1), H)
    az0 = rng.normal(0, 0.45) + math.pi / 2 * 0                                                # bidang daun cenderung ke sela baris (x)
    it = int(round(nd_ * 0.52))
    for i in range(nd_):
        f = i / (nd_ - 1)
        y = ys[i + 1]
        if tahap in (3, 4) and i < (1 if tahap == 3 else 2) and rng.random() < 0.55:           # daun terbawah sudah lepas
            continue
        prof = math.exp(-((f - 0.55) / 0.42) ** 2)
        L, lw = Lm * (0.42 + 0.58 * prof) * rng.uniform(0.92, 1.08), lwm * (0.55 + 0.45 * prof) * rng.uniform(0.94, 1.06)
        az = az0 + math.pi * (i % 2) + rng.normal(0, 0.20)
        tegak, kulai = 0.62 - 0.30 * f + rng.normal(0, 0.06), (2.05 - 0.75 * f) * rng.uniform(0.82, 1.15)
        kol, krt, gl, lp = (B.DAUN_A if (i + ragam) % 3 else B.DAUN_B), 0.0, 1.0, 1.0
        if tahap == 2:
            kol = B.DAUN_B if f > 0.6 else B.DAUN_A
            tegak, kulai = 0.60 - 0.42 * f, 1.7 - 0.6 * f
            if i == nd_ - 1:                                                                   # pucuk menggulung
                tegak, kulai, lp, lw = 0.08, 0.35, 2.4, lw * 0.8
        if tahap == 3 and i < 3:
            kol = B.DAUN_TUA if i else B.DAUN_KERING
            krt = 0.8 if i == 0 else 0.0
            kulai += 0.5 if i == 0 else 0
        if tahap == 4:
            u = f + rng.normal(0, 0.12)
            if u < 0.50:
                kol, krt, kulai, gl = (B.DAUN_SOBEK if rng.random() < 0.55 else B.DAUN_KERING), rng.uniform(0.6, 1.8), kulai + rng.uniform(0.3, 0.9), 1.5
            elif u < 0.95:
                kol, krt = B.DAUN_TUA, rng.uniform(0, 0.4)
        if tahap == 5:
            kol, krt, kulai, gl, lp = (B.DAUN_SOBEK if i % 2 else B.DAUN_KERING), rng.uniform(1.0, 2.4), 2.6 - 0.4 * f + rng.uniform(-0.2, 0.3), 1.6, 1.8
            lw *= 0.8
        if lod == 2 and i % 2 and tahap != 2:
            lw *= 1.25
        if lod == 0:
            pelepah(m, pos, ys[i] + 0.35 * (ys[i + 1] - ys[i]), y + 0.012, rb + (ra - rb) * y / H, az, 8, kol in (B.DAUN_KERING, B.DAUN_SOBEK))
        daun(m, rng, pos(y) + np.array([math.cos(az), 0, math.sin(az)]) * (rb + (ra - rb) * y / H) * 0.9, az, L, lw, kol, max(tegak, 0.06), kulai, lod, 0.35, gl, lp, krt, ao=(0.42 + 0.35 * f, 0.62 + 0.38 * min(1, f * 1.4)))
        if tahap in (3, 4) and i == it and lod < 2:
            # tongkol di ketiak daun ke-8, sekitar 45 persen tinggi tanaman
            mr = 0.42 if tahap == 3 else rng.uniform(0.55, 1.3)
            m.organ = 0.5
            tongkol(m, rng, pos(y) + np.array([math.cos(az), 0, math.sin(az)]) * 0.012, az, mr, 0.215, 0.0285, tahap == 4, lod)
            m.organ = 0.0
    if tahap in (3, 4):
        yt = H
        o = pos(yt)
        tg = 0.30 * rng.uniform(0.9, 1.1)
        if lod < 2:
            tabung(m, [o, o + UP * tg * 0.35], [ra, ra * 0.6], 5 if lod == 0 else 3, lambda u, v: np.stack([kulit_uv(B.KULIT, 1 if tahap == 4 else 0, u, np.full(len(u), 0.3 + 0.4 * q)) for q in v]), 0.5)
        m.organ = 1.0
        malai(m, rng, o + UP * 0.03, tg, lod if lod < 2 else 1, tahap == 4)
        m.organ = 0.0
    if tahap in (3, 4) and lod == 0:                                                           # akar penyangga di dua buku terbawah
        for k in range(9):
            a = k * 0.70 + rng.normal(0, 0.12)
            d = np.array([math.cos(a), 0, math.sin(a)])
            y0 = 0.055 if k % 2 else 0.09
            J = [pos(y0) + d * 0.010, pos(y0 * 0.72) + d * (0.024 + 0.10 * y0), pos(0) + d * (0.036 + 0.24 * y0) - UP * 0.03]
            tabung(m, J, [0.0026, 0.0024, 0.0018], 5, lambda u, v: np.stack([kulit_uv(B.RAMBUT, 2, u, np.full(len(u), q)) for q in v]), 0.0, 0.6)
    return m.d()


def tongkol_kupas(lod):
    """Tongkol panen: biji sebagai tonjolan nyata (dua verteks per baris) di LOD0; pangkal janggel dan sisa kelobot."""
    rng = np.random.default_rng(8)
    m = M()
    L, R = 0.19, 0.0232
    nu, nv = (48, 40) if lod == 0 else (12, 7)
    a = np.linspace(0, 2 * np.pi, nu + 1)
    s_ = np.linspace(0, 1, nv + 1)
    r = R * np.clip(1 - ((s_ - 0.32) / 0.70) ** 4, 0, 1) ** 0.5 * (0.86 + 0.14 * np.clip(s_ / 0.12, 0, 1))
    r[0], r[-1] = 0.001, 0.0005                                                              # pangkal dan ujung tertutup
    if lod == 0:
        rr = r[:, None] + 0.0009 * np.cos(a * 16)[None] * np.clip(np.minimum(s_, 1 - s_) * 12, 0, 1)[:, None]
    else:
        rr = np.repeat(r[:, None], nu + 1, 1)
    P = np.stack([np.cos(-a)[None] * rr, np.sin(-a)[None] * rr, np.repeat((s_ * L)[:, None], nu + 1, 1)], -1)[..., [2, 0, 1]]
    P[..., 0] -= L / 2
    P[..., 1] += R
    U = np.stack([np.repeat((a / (2 * np.pi))[None], nv + 1, 0), np.repeat(s_[:, None], nu + 1, 1)], -1)
    N = sat(np.stack([np.zeros((nv + 1, nu + 1)), np.repeat(np.cos(-a)[None], nv + 1, 0), np.repeat(np.sin(-a)[None], nv + 1, 0)], -1) + np.array([1, 0, 0]) * (-np.gradient(r) / np.gradient(s_ * L))[:, None, None])
    m.kisi(P[:, ::-1], U[:, ::-1], 0, 0.5, 1.0, N=N[:, ::-1])
    return m.d()


# ---------- Blender ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
bl = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)


def objek(n, d, mt):
    me = bpy.data.meshes.new(n)
    F = d["F"].astype(np.int32)
    me.vertices.add(len(d["V"]))
    me.vertices.foreach_set("co", bl(d["V"]).astype(np.float32).ravel())
    me.loops.add(len(F) * 3)
    me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 3)
    me.polygons.foreach_set("loop_total", np.full(len(F), 3, np.int32))
    for k, u in (("UV", d["U"]), ("UV2", d["U2"])):
        l = me.uv_layers.new(name=k)
        q = u[F.ravel()].copy()
        q[:, 1] = 1 - q[:, 1]
        l.data.foreach_set("uv", q.astype(np.float32).ravel())
    a = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", d["C"].astype(np.float32).ravel())
    me.update()
    me.validate()
    me.normals_split_custom_set_from_vertices(bl(d["N"]).astype(np.float32))
    o = bpy.data.objects.new(n, me)
    S.collection.objects.link(o)
    me.materials.append(mt)
    return o


def panggang_malai(A, Bk):
    """Cabang malai dari bulir sungguhan (elips berpasangan, kepala sari menggantung), dirender ortografik ke kolom MALAI."""
    import bmesh
    sc = bpy.data.scenes.new("Malai")
    mt = bpy.data.materials.new("e")
    mt.use_nodes = True
    nt = mt.node_tree
    nt.nodes.clear()
    em, out, at, ng = [nt.nodes.new(x) for x in ("ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeVertexColor", "ShaderNodeNewGeometry")]
    at.layer_name = "W"
    nt.links.new(em.outputs[0], out.inputs[0])
    rng = np.random.default_rng(3)
    L, WL = 0.20, 0.027
    lin = lambda c: tuple(((v / 255 + 0.055) / 1.055) ** 2.4 for v in c)
    for br, (sek, sari, gagang) in enumerate([((168, 170, 96), (212, 190, 92), (130, 146, 74)), ((190, 162, 110), (166, 128, 74), (150, 120, 76))]):
        bm = bmesh.new()
        lw = bm.loops.layers.float_color.new("W")

        def elips(c, d, pj, lb, w):
            d = sat(d)
            u = sat(np.cross(d, [0.2, 0.3, 1.0]))
            v = np.cross(d, u)
            ring = []
            for t in np.linspace(0, 1, 7):
                rr = lb * math.sin(math.pi * min(1, 0.06 + t * 0.92)) ** 0.7
                ring.append([bm.verts.new(c + d * pj * t + (u * math.cos(q) + v * math.sin(q)) * rr) for q in np.linspace(0, 2 * math.pi, 8, endpoint=False)])
            for i in range(6):
                for j in range(8):
                    f = bm.faces.new((ring[i][j], ring[i][(j + 1) % 8], ring[i + 1][(j + 1) % 8], ring[i + 1][j]))
                    f.smooth = True
                    g = 0.75 + 0.35 * (i / 6) + (0.10 if j % 2 else -0.06)
                    for lp in f.loops:
                        lp[lw] = (*[min(1, x * g) for x in w], 1)
        for i in range(24):
            elips(np.array([0, 0, i * L / 24]), [0, 0, 1], L / 22, 0.0011 * (1 - i / 34), lin(gagang))
        n = 42
        for i in range(n):
            z = 0.006 + (L - 0.022) * i / n
            for sd in (-1, 1):
                for g in range(2):
                    a = rng.normal(0, 0.5)
                    d = np.array([sd * math.cos(a) * 0.62, math.sin(a) * 0.62, 1.0])
                    k = np.array(sek) * rng.uniform(0.82, 1.15)
                    elips(np.array([sd * 0.0012, 0, z + g * 0.0018]), d, rng.uniform(0.0085, 0.0105), 0.00155, lin(np.clip(k, 0, 255)))
                    if rng.random() < (0.55 if br == 0 else 0.25):                              # kepala sari menggantung
                        o = np.array([sd * rng.uniform(0.004, 0.0075), rng.uniform(-0.004, 0.004), z + 0.004])
                        elips(o, [sd * 0.25, 0, -1], rng.uniform(0.0045, 0.006), 0.0006, lin(sari))
        me = bpy.data.meshes.new("b")
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("b", me)
        me.materials.append(mt)
        ob.location = (br * 0.1, 0, 0)
        sc.collection.objects.link(ob)
    cam = bpy.data.objects.new("K", bpy.data.cameras.new("K"))
    cam.data.type = "ORTHO"
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.engine, sc.cycles.samples = "CYCLES", 24
    sc.render.film_transparent = True
    sc.view_settings.view_transform = "Raw"
    sc.render.image_settings.color_mode, sc.render.image_settings.color_depth = "RGBA", "16"
    sc.render.resolution_x, sc.render.resolution_y = TW, TH // 2
    sc.render.pixel_aspect_x = 1.0
    asp = (WL / TW) / (L / (TH // 2))
    sc.render.pixel_aspect_x, sc.render.pixel_aspect_y = (asp, 1) if asp >= 1 else (1, 1 / asp)
    cam.data.sensor_fit = "VERTICAL"
    cam.data.ortho_scale = L
    for br in range(2):
        cam.location, cam.rotation_euler = (br * 0.1, -1, L / 2), (math.pi / 2, 0, 0)
        g = []
        for s_ in (at.outputs[0], ng.outputs[1]):
            for l in list(em.inputs[0].links):
                nt.links.remove(l)
            if s_ is ng.outputs[1]:
                vm = nt.nodes.new("ShaderNodeVectorMath")
                vm.operation = "MULTIPLY_ADD"
                vm.inputs[1].default_value = vm.inputs[2].default_value = (0.5, 0.5, 0.5)
                nt.links.new(s_, vm.inputs[0])
                nt.links.new(vm.outputs[0], em.inputs[0])
            else:
                nt.links.new(s_, em.inputs[0])
            sc.render.filepath = os.path.join(KELUAR, "_r.png")
            bpy.ops.render.render(write_still=True, scene=sc.name)
            im = bpy.data.images.load(sc.render.filepath)
            im.colorspace_settings.name = "Non-Color"
            a = np.array(im.pixels[:], np.float32).reshape(TH // 2, TW, 4)                      # baris 0 = bawah = pangkal
            bpy.data.images.remove(im)
            g.append(a)
        al = g[0][..., 3]
        i = nd.distance_transform_edt(al < 0.4, return_distances=False, return_indices=True)
        c = (g[0][..., :3] / np.maximum(al, 0.05)[..., None])[tuple(i)]
        c = np.where(c < 0.0031, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
        n = (g[1][..., :3] / np.maximum(al, 0.05)[..., None])[tuple(i)]                         # normal dunia: x kanan, z atas, -y ke kamera
        r0 = br * TH // 2
        sl = np.s_[r0:r0 + TH // 2, B.MALAI * TW:(B.MALAI + 1) * TW]
        A[sl] = np.dstack([c, np.clip(al * 1.2, 0, 1)])
        Bk[sl] = np.dstack([n[..., 0], 1 - n[..., 2], np.full(al.shape, 0.7), np.full(al.shape, 0.35)])
    bpy.data.scenes.remove(sc)
    bpy.context.window.scene = S if bpy.context.window else S


A, Bk = np.load(os.path.join(KELUAR, "_warna.npy")), np.load(os.path.join(KELUAR, "_rinci.npy"))
if "--tanpa-malai" not in sys.argv:
    panggang_malai(A, Bk)
    np.savez_compressed(os.path.join(KELUAR, "_malai.npz"), a=A[:, B.MALAI * TW:(B.MALAI + 1) * TW], b=Bk[:, B.MALAI * TW:(B.MALAI + 1) * TW])
else:
    z = np.load(os.path.join(KELUAR, "_malai.npz"))
    A[:, B.MALAI * TW:(B.MALAI + 1) * TW], Bk[:, B.MALAI * TW:(B.MALAI + 1) * TW] = z["a"], z["b"]
simpan(os.path.join(KELUAR, "T_Jagung_Warna.webp"), A)
simpan(os.path.join(KELUAR, "T_Jagung_Rinci.webp"), Bk, 95)
mt = bpy.data.materials.new("M_Jagung")
mt2 = bpy.data.materials.new("M_Tongkol")
semua = []
RAGAM = {1: 3, 2: 3, 3: 3, 4: 3, 5: 2}
for th, n in RAGAM.items():
    for g in range(n):
        for l in (0, 1, 2):
            d = tanaman(th, g, l)
            o = objek(f"SM_Jagung_{th}_{g}_LOD{l}", d, mt)
            semua.append(o)
            if g == 0:
                print(o.name, "segitiga", len(d["F"]), "tinggi", round(float(d["V"][:, 1].max()), 2))
for l in (0, 1):
    d = tongkol_kupas(l)
    semua.append(objek(f"SM_Tongkol_LOD{l}", d, mt2))
    print("tongkol", len(d["F"]))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KELUAR, "Jagung.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=os.path.join(KELUAR, "Jagung.glb"), export_format="GLB", export_yup=True, export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT")
