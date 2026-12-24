"""Rangka pohon: batang dan cabang tumbuh mengisi amplop tajuk versi web, jari-jari menurut hukum pipa, lalu letak semua ranting berdaun.

Pohon berdahan besar (ek, maple, elm, ...) memakai koloni ruang: cabang tumbuh ke titik cahaya yang belum terisi. Pohon berbatang tunggal
(cemara, poplar tegak, arborvitae) memakai karangan dahan di sepanjang batang. Satuan meter, +y atas, pangkal di (0, 0, 0).
"""
import math

import numpy as np
from scipy.spatial import cKDTree

from ranting import R as RANTING, dasar, satuan

# jenis: tinggi, jari-jari tajuk (tengah pohon di peta web), pangkal tajuk / tinggi, jari-jari batang, bentuk amplop, cara tumbuh, dan sifatnya
P = {
    "oak": dict(lob=16, H=10.05, W=4.35, cb=0.24, rb=0.34, s="oval", titik=1700, gugus=30, pucuk=0.45, naik=0.10, kisut=0.24, rapat=1.5),
    "elm": dict(lob=18, H=15.2, W=5.9, cb=0.28, rb=0.36, s="vas", titik=1900, gugus=44, pucuk=0.30, naik=0.34, kisut=0.10, rapat=2.0, kulai=0.30),
    "maple": dict(lob=20, H=8.6, W=4.0, cb=0.22, rb=0.33, s="oval", titik=1900, gugus=30, pucuk=0.50, naik=0.22, kisut=0.10, rapat=1.75),
    "poplar": dict(H=19.5, W=2.5, cb=0.07, rb=0.30, s="kolom", cara="karang", jarak=0.42, isi=2, el=(1.05, 1.22), panjang=2.5, anak=0.30, naik=0.10, rapat=1.0),
    "birch": dict(lob=26, jl=(0.36, 0.54), H=18.8, W=4.55, cb=0.28, rb=0.21, s="oval", titik=1500, gugus=44, pucuk=0.94, naik=0.30, kisut=0.08, rapat=2.0, kulai=0.45),
    "pine": dict(H=15.5, W=4.9, cb=0.30, rb=0.30, s="pinus", cara="karang", jarak=0.62, isi=5, el=(-0.04, 0.80), panjang=1.0, anak=0.50, naik=0.26, rapat=0.52),
    "willow": dict(H=12.35, W=6.5, cb=0.24, rb=0.42, s="kubah", titik=700, gugus=30, pucuk=0.40, naik=0.25, kisut=0.14, rapat=1.0, juntai=True),
    "bunga": dict(lob=13, H=6.7, W=3.5, cb=0.26, rb=0.22, s="vas", titik=900, gugus=26, pucuk=0.30, naik=0.25, kisut=0.14, rapat=1.7),
    "aspen": dict(lob=20, H=14.2, W=3.2, cb=0.34, rb=0.19, s="oval", titik=1000, gugus=30, pucuk=0.94, naik=0.24, kisut=0.09, rapat=1.8),
    "beech": dict(lob=20, H=14.2, W=5.5, cb=0.14, rb=0.36, s="oval", titik=1900, gugus=46, pucuk=0.70, naik=0.18, kisut=0.09, rapat=2.0, kulai=0.10),
    "basswood": dict(lob=20, H=14.3, W=5.0, cb=0.14, rb=0.32, s="oval", titik=1500, gugus=38, pucuk=0.80, naik=0.14, kisut=0.10, rapat=1.4, kulai=0.15),
    "chestnut": dict(lob=18, H=12.7, W=6.5, cb=0.20, rb=0.42, s="oval", titik=1700, gugus=40, pucuk=0.45, naik=0.14, kisut=0.14, rapat=1.4),
    "ash": dict(lob=15, H=14.4, W=5.7, cb=0.28, rb=0.31, s="oval", titik=950, gugus=36, pucuk=0.60, naik=0.34, kisut=0.09, rapat=1.2),
    "walnut": dict(lob=13, H=12.4, W=6.2, cb=0.27, rb=0.37, s="kubah", titik=800, gugus=34, pucuk=0.45, naik=0.22, kisut=0.13, rapat=1.15),
    "hickory": dict(lob=15, H=15.0, W=5.0, cb=0.28, rb=0.29, s="oval", titik=950, gugus=34, pucuk=0.88, naik=0.12, kisut=0.15, rapat=1.2),
    "blacklocust": dict(H=13.4, W=5.5, cb=0.36, rb=0.29, s="oval", titik=850, gugus=28, pucuk=0.60, naik=0.34, kisut=0.22, rapat=1.6),
    "honeylocust": dict(lob=13, H=11.5, W=6.2, cb=0.32, rb=0.29, s="payung", titik=1000, gugus=30, pucuk=0.40, naik=0.10, kisut=0.14, rapat=1.85),
    "fir": dict(H=16.05, W=4.1, cb=0.05, rb=0.24, s="kerucut", cara="karang", jarak=0.46, isi=5, el=(-0.12, 0.70), panjang=1.0, anak=0.62, naik=0.16, rapat=1.0),
    "hemlock": dict(H=14.95, W=5.1, cb=0.06, rb=0.26, s="kerucut", cara="karang", jarak=0.46, isi=3, el=(-0.02, 0.75), panjang=1.0, anak=0.60, naik=-0.26, rapat=1.0),
    "arborvitae": dict(H=9.15, W=2.0, cb=0.03, rb=0.17, s="kolom", cara="karang", jarak=0.17, isi=3, el=(0.42, 0.95), panjang=1.25, anak=0.46, naik=0.42, rapat=1.0),
    "redcedar": dict(H=11.0, W=2.9, cb=0.05, rb=0.21, s="kerucut", cara="karang", jarak=0.17, isi=3, el=(0.35, 1.05), panjang=1.05, anak=0.52, naik=0.36, rapat=1.0, lebat=0.75),
}


# skala nyata di peta web: tengah skala pohon kota, lalu pohon hutan (akhiran _b) untuk jenis yang ada di hutan
SKALA = {"oak": (0.68, 2.75), "elm": (0.68, 1.86), "poplar": (0.83,), "maple": (1.25,), "birch": (0.66, 1.53), "pine": (0.90, 1.84), "willow": (0.84,), "bunga": (1.08,), "aspen": (0.73,), "beech": (0.76,), "basswood": (0.65,), "chestnut": (1.05,),
         "ash": (0.66,), "walnut": (1.05,), "hickory": (1.0,), "blacklocust": (0.95,), "honeylocust": (0.71,), "fir": (0.95, 1.80), "hemlock": (1.10, 1.95), "arborvitae": (0.77,), "redcedar": (0.80,)}
for _j, _a in list(P.items()):
    for _i, _s in enumerate(SKALA[_j]):
        _c = dict(_a)
        _c["skala"] = _s
        for _k in ("H", "W", "rb"):
            _c[_k] = round(_c[_k] * _s, 3)
        if "titik" in _c:
            _c["titik"] = int(_c["titik"] * (_s ** 1.25 if not _i else _s ** 0.85))
            _c["gugus"] = int(_c["gugus"] * (_s ** 0.6 if not _i else _s ** 0.5))
        elif _i:
            _c["jarak"] = _c["jarak"] * 1.5
        P[_j + "_b" * _i] = _c


def amplop(b, t):
    t = np.clip(t, 0, 1)
    u = lambda c: np.where(t < c, (t - c) / c, (t - c) / (1 - c))
    k = lambda c: np.sqrt(np.clip(1 - u(c) ** 2, 0, 1))
    return {"oval": lambda: np.clip(1 - np.abs(2 * t - 0.92) ** 2.4 * 0.98, 0, 1) ** 0.55, "kubah": lambda: k(0.38), "vas": lambda: k(0.66), "payung": lambda: k(0.60) * (0.55 + 0.45 * np.minimum(1, 2 * t)),
            "kolom": lambda: (1 - np.abs(2 * np.minimum(t * 0.9 + 0.1, 1) - 1) ** 4) ** 0.25 * (1 - 0.42 * t), "pinus": lambda: np.minimum(1, 0.62 + 2.6 * t) * np.clip(1 - t, 0, 1) ** 0.62, "kerucut": lambda: (1 - t) ** 0.92 * np.minimum(1, 0.55 + 6 * t)}[b]()


class Pohon:
    def __init__(s, j):
        s.j, s.c = j, P[j]
        c = s.c
        s.rng = np.random.default_rng(4000 + sum(map(ord, j)))
        s.H, s.W, s.y0 = c["H"], c["W"], c["cb"] * c["H"]
        s.T = s.H - s.y0
        s.r = lambda y: amplop(c["s"], (np.asarray(y) - s.y0) / s.T) * s.W
        s.X, s.I = [np.zeros(3)], [-1]
        s.tempat = []                                           # ranting: (letak, arah, muka, skala)
        s.akhir = set()
        (s.karang if c.get("cara") == "karang" else s.koloni)()
        s.jari()

    def lob(s):
        """Tajuk kecil tiap dahan besar: (pusat, tiga jari-jari). Ukurannya sangat beragam, satu sisi lebih berat, dan satu dua sektor sengaja kosong."""
        c, rng = s.c, s.rng
        n = c.get("lob", 16)
        berat, kosong = rng.uniform(0, 6.283, 2)
        out = [(np.array([0.10 * s.W * math.cos(berat), s.y0 + 0.80 * s.T, 0.10 * s.W * math.sin(berat)]), np.array([0.44 * s.W, 0.20 * s.T, 0.44 * s.W]))]
        a0 = rng.uniform(0, 6.283)
        for i in range(n):
            a = a0 + i * 2.39996 + rng.normal(0, 0.28)
            t = 0.10 + 0.80 * (i + 0.5) / n + rng.normal(0, 0.05)
            sisi = math.cos(a - berat)
            if math.cos(a - kosong) > 0.80 and 0.15 < t < 0.70 and rng.random() < 0.6:
                continue
            R = float(s.r(s.y0 + np.clip(t, 0.05, 0.95) * s.T)) * (0.94 + 0.10 * sisi)
            jl = s.W * rng.uniform(*c.get("jl", (0.27, 0.47))) * (1.0 + 0.12 * sisi) * (0.85 if t > 0.75 else 1.0)
            q = max(R - jl * rng.uniform(0.80, 1.05), 0.15 * s.W)
            out.append((np.array([q * math.cos(a), s.y0 + t * s.T, q * math.sin(a)]), np.array([jl, min(jl * rng.uniform(0.55, 0.85), 0.24 * s.T), jl])))
        return out

    # ---------- koloni ruang ----------
    def koloni(s):
        c, rng = s.c, s.rng
        ds = (0.27 if s.j.endswith("_b") else 0.17 if s.H > 9 else 0.13)
        # titik cahaya: menggumpal di gugus daun, lebih rapat di kulit tajuk, dengan celah di antara gugus
        n = c["titik"]
        S = rng.random((n * 60, 3)) * [2 * s.W, s.T, 2 * s.W] + [-s.W, s.y0, -s.W]
        rh = np.hypot(S[:, 0], S[:, 2]) / np.maximum(s.r(S[:, 1]), 1e-6)
        a = np.arctan2(S[:, 2], S[:, 0])
        ph = rng.uniform(0, 6.283, 4)
        yh = (S[:, 1] - s.y0) / s.T * 6.283
        # Tajuk pohon sungguhan = beberapa dahan besar yang masing-masing memegang tajuk kecil sendiri. Titik cahaya hanya ada di dalam tajuk-tajuk kecil itu,
        # jadi garis luarnya bertonjolan, ada celah langit di antaranya, dan tidak ada dua sisi yang sama.
        lob = s.lob()
        dl = np.full(len(S), 9.0)
        for q, jl in lob:
            dl = np.minimum(dl, np.linalg.norm((S - q) / jl, axis=1))
        rh = np.where(dl < 1 + 0.16 * np.sin(5 * a + ph[0] + yh * 2.1), rh / 1.06, 9.0)
        t = (S[:, 1] - s.y0) / s.T
        k = rh < 1
        S, rh, t = S[k], rh[k], t[k]
        G = S[rng.choice(len(S), c["gugus"] * 3, p=(lambda w: w / w.sum())((0.10 + rh ** 3)))]
        G = G[cKDTree(G).query(G, 4)[0][:, 1:].mean(1).argsort()[::-1][:c["gugus"]]]      # pilih yang berjauhan
        d = cKDTree(G).query(S)[0]
        sg = (s.W ** 2 * s.T / c["gugus"]) ** (1 / 3) * 0.62
        w = np.exp(-(d / sg) ** 2) * (0.25 + 0.75 * np.clip(dl[k], 0, 1) ** 2) * np.where((dl[k] < 0.8) & (t < 0.75) & (rh < 0.35), 0.3, 1.0) + 0.02
        A = S[rng.choice(len(S), min(n, len(S)), replace=False, p=w / w.sum())]
        # batang utama
        yp = s.H * (c["pucuk"] if c["pucuk"] > 0.6 else max(c["cb"] + 0.10, c["pucuk"]))
        X, I = [np.array([0.0, 0, 0])], [-1]
        g = np.zeros(2)
        while X[-1][1] < yp:
            g = g * 0.86 + rng.normal(0, 0.030 + 0.05 * c["kisut"], 2) - X[-1][[0, 2]] * 0.02
            X.append(X[-1] + satuan([g[0], 1.0, g[1]]) * ds), I.append(len(X) - 2)
        nb = len(X)
        arah = [np.array([0, 1.0, 0])] * nb
        anak = [[] for _ in X]
        dk = ds * 2.1
        A = A[np.linalg.norm(A[:, None, [0, 2]] - 0, axis=-1)[:, 0] > 0.3] if c["pucuk"] < 0.6 else A
        boleh = np.array([p[1] > s.y0 * 0.80 for p in X])
        for it in range(int(2.6 * max(s.H, 2 * s.W) / ds)):
            if not len(A):
                break
            Q = np.array(X)
            id_ = np.where(boleh)[0]
            dd, q = cKDTree(Q[id_]).query(A)
            q = id_[q]
            hid = dd > dk
            A, q, dd = A[hid], q[hid], dd[hid]
            if not len(A):
                break
            D = np.zeros((len(Q), 3))
            np.add.at(D, q, (A - Q[q]) / dd[:, None])
            baru = 0
            for i in np.unique(q):
                v = satuan(D[i])
                u = arah[i]
                # kelembaman cabang, sedikit ke atas, berliku menurut jenis
                e = satuan(v + u * 0.45 + np.array([0, c["naik"] * 0.55, 0]) + rng.normal(0, c["kisut"], 3))
                p = Q[i] + e * ds
                if any(np.linalg.norm(p - X[k]) < ds * 0.55 for k in anak[i]) or len(anak[i]) > 3:
                    if len(anak[i]) > 3:
                        boleh[i] = False
                    continue
                X.append(p), I.append(i), arah.append(e), anak.append([])
                anak[i].append(len(X) - 1)
                baru += 1
            boleh = np.concatenate([boleh, np.ones(baru, bool)])
            if not baru:
                break
        s.X, s.I = np.array(X), np.array(I)
        # haluskan: tiap simpul ditarik ke tengah induk dan anak terbesarnya
        for _ in range(2):
            Y = s.X.copy()
            for i in range(nb, len(Y)):
                if len(anak[i]) == 1:
                    Y[i] = 0.5 * s.X[i] + 0.25 * (s.X[s.I[i]] + s.X[anak[i][0]])
            s.X = Y
        s.nb = nb
        # cabang luar merunduk karena berat daun
        if c.get("kulai"):
            jr = np.hypot(s.X[:, 0], s.X[:, 2]) / s.W
            s.X[:, 1] -= c["kulai"] * jr ** 2.5 * s.W * 0.35 * np.clip((s.X[:, 1] - s.y0) / s.T, 0, 1)
        s.daun_koloni(anak, ds)

    def daun_koloni(s, anak, ds):
        """Ranting di ujung dan sepanjang tiga simpul terakhir cabang kecil, berselang-seling kiri dan kanan."""
        c, rng = s.c, s.rng
        n = len(s.X)
        jauh = np.zeros(n, int)                                  # jarak simpul ke ujung terdekat
        for i in range(n - 1, 0, -1):
            jauh[s.I[i]] = max(jauh[s.I[i]], jauh[i] + 1)
        Lr = RANTING[s.j]["L"]
        ps = np.array([0, s.y0 + 0.40 * s.T, 0])
        for i in range(s.nb if hasattr(s, "nb") else 0, n):
            if jauh[i] > 7:
                continue
            u = satuan(s.X[i] - s.X[s.I[i]])
            luar = satuan((s.X[i] - ps) / [s.W, s.T * 0.6, s.W])
            if c.get("juntai"):
                if jauh[i] <= 5:
                    for _ in range(1 + (rng.random() < 0.4)):
                        s.juntai(s.X[i] + rng.normal(0, 0.06, 3), satuan(luar * [1, 0.2, 1] + u * 0.5 + rng.normal(0, 0.45, 3)))
                continue
            if jauh[i] == 0:
                s.pasang(s.X[i], u + rng.normal(0, 0.12, 3), luar)
            if c.get("tunas"):                                   # pinus: ranting mengelompok di ujung, menghadap atas
                if jauh[i] <= 4:
                    for q in range(3 if jauh[i] <= 2 else 2):
                        s.pasang(s.X[i] - u * ds * q * 0.5, u * 0.7 + luar * 0.25 + rng.normal(0, 0.55, 3) + [0, 0.45, 0], luar)
                continue
            m = c["rapat"] * ds / (Lr * 0.42) * (1.15 if jauh[i] <= 4 else 0.7)
            for q in range(int(m) + (rng.random() < m % 1)):
                sg = 1 if (i + q) % 2 else -1
                sam = satuan(np.cross(u, satuan(np.array([0, 1, 0]) + rng.normal(0, 0.45, 3)))) * sg
                s.pasang(s.X[i] - u * ds * rng.random(), u * 0.62 + sam * rng.uniform(0.55, 1.0) + luar * 0.30 + rng.normal(0, 0.15, 3), luar)

    def pasang(s, p, e, luar, sk=None, atas=0.75):
        kul = s.c.get("kulai", 0.0)
        e = satuan(np.asarray(e, float) - np.array([0, 0.35 * kul, 0]))
        z = np.array([0, atas, 0]) + luar * 0.55 + s.rng.normal(0, 0.22, 3)
        z = satuan(z - e * (z @ e))
        s.tempat.append((np.array(p, float), e, z, s.rng.uniform(0.85, 1.15) if sk is None else sk, int(s.rng.random() < 0.5)))

    def juntai(s, p, e):
        """Willow: tirai ranting panjang menggantung, bersambung sampai dekat tanah."""
        rng = s.rng
        L = RANTING["willow"]["L"]
        p = np.array(p, float)
        bawah = rng.uniform(1.5, 3.6) if math.hypot(p[0], p[2]) > s.W * 0.45 else rng.uniform(3.4, 6.0)
        q = 0
        J = [p.copy()]
        e = np.array(e, float)
        while p[1] > bawah + 0.3 and q < 9:
            e = satuan(e * [0.45, 1, 0.45] + np.array([0, -0.75 - 0.5 * q, 0]) + rng.normal(0, 0.05, 3))
            z = satuan(np.cross(e, rng.normal(0, 1, 3)))
            sk = rng.uniform(0.9, 1.1)
            s.tempat.append((p.copy(), e, z, sk, int(rng.random() < 0.5)))
            p = p + e * L * sk * 0.88
            J.append(p.copy())
            q += 1

    # ---------- batang tunggal berkarangan ----------
    def karang(s):
        c, rng = s.c, s.rng
        H = s.H
        n = int(H / 0.20)
        yy = np.linspace(0, H * 0.985, n)
        g = np.cumsum(np.cumsum(rng.normal(0, 0.0012, (n, 2)), 0), 0)
        g -= np.linspace(0, 1, n)[:, None] * g[-1]
        X = [np.array([g[i, 0], yy[i], g[i, 1]]) for i in range(n)]
        I = [-1] + list(range(n - 1))
        s.nb = n
        y = s.y0
        a0 = 0.0
        Lr = RANTING[s.j]["L"]
        tegak = c["s"] == "kolom"
        while y < H * 0.965:
            t = (y - s.y0) / s.T
            m = c["isi"] if t < 0.93 else max(2, c["isi"] - 1)
            for q in range(m):
                a0 += 2.39996 if m < 4 else 6.283 / m
                a = a0 + rng.normal(0, 0.20)
                yb = y + rng.uniform(-0.4, 0.4) * c["jarak"]
                el = c["el"][0] + (c["el"][1] - c["el"][0]) * t ** 1.3 + rng.normal(0, 0.07)
                R = float(s.r(min(max(yb, s.y0 + 0.02 * s.T), H)))
                lb = 1 + 0.10 * math.sin(2 * a + 1) + 0.08 * math.sin(3 * a + y * 0.7)
                if tegak and c["naik"] < 0.2:                    # poplar tegak: dahan merapat ke batang
                    L = c["panjang"] * rng.uniform(0.7, 1.15) * (1 - 0.72 * t) * (0.75 + 0.5 * R / s.W) + 0.35
                else:
                    L = (R * lb * rng.uniform(0.84, 1.04) / max(math.cos(el), 0.45) * (c["panjang"] if tegak else 1.0) + 0.10) * (0.92 if not tegak else 0.80)
                    if s.j == "redcedar":
                        L *= rng.uniform(0.72, 1.12)
                    if dasar(s.j) == "pine":                     # dahan pinus tidak sama panjang, sebagian patah atau pendek
                        L *= rng.choice([0.55, 0.85, 1.0, 1.12], p=[0.16, 0.26, 0.34, 0.24])
                i0 = min(int(yb / yy[-1] * (n - 1)), n - 1)
                s.dahan(X, I, i0, a, el, L, c, luar=np.array([math.cos(a), 0.2, math.sin(a)]), t=t)
            y += c["jarak"] * (0.75 + 0.25 * (1 - t))
        # pucuk
        for q in range(4):
            s.pasang(X[n - 1 - q], np.array([0, 1.0, 0]) + rng.normal(0, 0.12 + 0.2 * q, 3), satuan(rng.normal(0, 1, 3)), 0.9, 0.0)
        s.X, s.I = np.array(X), np.array(I)

    def dahan(s, X, I, i0, a, el, L, c, luar, t):
        rng = s.rng
        ds = 0.16
        d = np.array([math.cos(a) * math.cos(el), math.sin(el), math.sin(a) * math.cos(el)])
        k = max(3, int(L / ds))
        J = [i0]
        p = X[i0].copy()
        for i in range(k):
            f = i / k
            d = satuan(d + np.array([0, c["naik"] * (2.2 * f if c["naik"] > 0 else 1.6 * f) / k * 2, 0]) + rng.normal(0, 0.028, 3))
            p = p + d * L / k
            X.append(p), I.append(J[-1]), J.append(len(X) - 1)
        Lr = RANTING[s.j]["L"]
        sam = satuan(np.cross(d, [0, 1, 0]))
        lebat = c.get("lebat", 1.0)
        # ujung
        s.pasang(X[J[-1]] - d * Lr * 0.55, d, luar, None, 1.6)
        pipih = dasar(s.j) in ("fir", "hemlock")
        jr = Lr * ((0.56 if s.j.startswith("hemlock") else 0.46) if pipih else 0.50) / max(c["rapat"], 0.1) / lebat
        z0 = (0.16 if pipih else 0.40 if dasar(s.j) == "pine" else 0.24) * L
        m = max(1, int((L - z0) / jr))
        for q in range(m):
            f = (z0 + (L - z0) * (q + 0.5) / m) / L
            i = min(int(f * k) + 1, k)
            pp = X[J[i - 1]] + (X[J[i]] - X[J[i - 1]]) * (f * k - int(f * k))
            u = satuan(X[J[i]] - X[J[i - 1]])
            for sg in (-1, 1):
                Ls = min(c["anak"] * L * (1 - f) + 0.12, (2.4 if s.j.endswith("_b") else 1.4) if pipih else 0.9)    # anak dahan mendatar
                if pipih:
                    e = satuan(u * 0.62 + sam * sg * 0.80 + rng.normal(0, 0.06, 3) + [0, -0.05 if dasar(s.j) == "hemlock" else 0.0, 0])
                else:
                    w = rng.uniform(0, 6.283)
                    e = satuan(u * 0.85 + (sam * math.cos(w) + np.cross(sam, u) * math.sin(w)) * rng.uniform(0.35, 0.75) + [0, 0.15, 0])
                nr = max(1, int(round(Ls / (Lr * 0.80))))
                if nr == 1:
                    s.pasang(pp, e, luar, None, 1.6 if pipih else 0.4)
                else:
                    j0 = J[i - 1]
                    pq = pp.copy()
                    for z in range(nr):
                        s.pasang(pq, e, luar, None, 1.6 if pipih else 0.4)
                        if z:
                            for s2 in ((-1, 1) if pipih else (rng.choice([-1, 1]),)):
                                s.pasang(pq, satuan(e * 0.6 + s2 * satuan(np.cross(e, [0, 1, 0])) * 0.8 + rng.normal(0, 0.08, 3)), luar, 0.85, 1.6 if pipih else 0.4)
                        pq = pq + e * Lr * 0.80
                        e = satuan(e + [0, -0.06 if dasar(s.j) == "hemlock" else 0.05, 0])
                        X.append(pq.copy()), I.append(j0)
                        j0 = len(X) - 1

    # ---------- jari-jari: hukum pipa ----------
    def jari(s):
        X, I = np.asarray(s.X), np.asarray(s.I)
        n = len(X)
        # urutan dari ujung: induk selalu berindeks lebih kecil
        r0 = 0.0034

        def hitung(e):
            q = np.zeros(n)
            daun = np.ones(n, bool)
            daun[I[1:]] = False
            q[daun] = r0 ** e
            for i in range(n - 1, 0, -1):
                q[I[i]] += q[i] + (0.02 * r0 ** e)
            return q ** (1 / e)
        a, b = 1.05, 4.0
        for _ in range(24):
            m = (a + b) / 2
            if hitung(m)[0] > s.c["rb"] * 0.86:
                a = m
            else:
                b = m
        s.pangkat = m
        r = hitung(m)
        s.Rj = np.maximum(r, r0 * 0.8)
        s.X, s.I = X, I

    def rantai(s):
        """Batang dan cabang sebagai rantai simpul: tiap rantai mengikuti anak terbesar."""
        n = len(s.X)
        anak = [[] for _ in range(n)]
        for i in range(1, n):
            anak[s.I[i]].append(i)
        out, antre = [], [(0, None)]
        while antre:
            i, dari = antre.pop()
            J = [dari] if dari is not None else []
            while True:
                J.append(i)
                k = anak[i]
                if not k:
                    break
                k = sorted(k, key=lambda z: -s.Rj[z])
                for z in k[1:]:
                    antre.append((z, i))
                i = k[0]
            out.append(J)
        return out


def terbuka(p):
    """Keterbukaan 0..1 tiap ranting: cahaya yang lolos lewat kepadatan daun ke langit dan ke samping."""
    X = np.array([t[0] + t[1] * 0.15 for t in p.tempat])
    g = 0.45
    o = X.min(0) - 2 * g
    dim = np.ceil((X.max(0) - o) / g).astype(int) + 3
    D = np.zeros(dim)
    np.add.at(D, tuple(((X - o) / g).astype(int).T), 1.0)
    from scipy import ndimage as nd
    D = nd.gaussian_filter(D, 0.6)
    k = 0.55 / max(np.percentile(D[D > 0.2], 80), 1e-6)
    a = np.zeros(len(X))
    w = 0
    for el, m, b in ((1.45, 1, 1.0), (0.95, 5, 1.0), (0.45, 7, 0.8), (0.0, 6, 0.45), (-0.6, 5, 0.20)):
        for i in range(m):
            z = i / m * 6.283 + el * 3
            d = np.array([math.cos(z) * math.cos(el), math.sin(el), math.sin(z) * math.cos(el)])
            s = np.zeros(len(X))
            for q in range(1, 12):
                u = np.clip(((X + d * g * q * 0.9 - o) / g).astype(int), 0, dim - 1)
                s += D[tuple(u.T)]
            a += b / m * np.exp(-k * 0.42 * s)
            w += b / m
    a /= w
    return np.clip(0.16 + 0.84 * (a / np.percentile(a, 96)) ** 0.8, 0, 1)


if __name__ == "__main__":
    import sys
    for j in sys.argv[1:] or P:
        p = Pohon(j)
        X = np.array([t[0] for t in p.tempat])
        J = p.rantai()
        print(j, "simpul", len(p.X), "rantai", len(J), "ranting", len(p.tempat), "pangkat %.2f" % p.pangkat, "tinggi %.1f (%.1f)" % (X[:, 1].max(), p.H), "lebar %.1f (%.1f)" % (np.percentile(np.hypot(X[:, 0], X[:, 2]), 97), p.W), "terendah %.1f" % X[:, 1].min())
