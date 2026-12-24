"""Ranting berdaun ukuran asli tiap jenis: letak daun pada ranting (selang-seling, berhadapan, spiral), sikap helai, lipatan, dan lengkungnya.

Kerangka ranting: pangkal di (0, 0, 0), +y ke ujung, +z muka atas daun, +x kanan. Semua meter.
"""
import json
import math
import os

import numpy as np
from PIL import Image

# jenis: panjang ranting, jumlah daun, susunan, sudut tangkai dari ranting (derajat), kulai (0..1), ukuran daun (min, maks), lipat, lengkung
R = {
    "oak": dict(L=0.46, n=9, tunas=5, s="spiral", a=58, kulai=0.30, uk=(0.70, 1.10), lipat=0.16, lk=0.55, ujung=0.6), "elm": dict(L=0.52, n=13, tunas=6, s="dua", a=58, kulai=0.22, uk=(0.62, 1.10), lipat=0.22, lk=0.35),
    "maple": dict(L=0.48, n=10, tunas=5, s="hadap", a=55, kulai=0.50, uk=(0.70, 1.12), lipat=0.12, lk=0.50, ujung=0.3), "poplar": dict(L=0.52, n=13, tunas=5, s="spiral", a=50, kulai=0.35, uk=(0.75, 1.15), lipat=0.10, lk=0.25),
    "birch": dict(L=0.52, n=12, tunas=7, s="dua", a=52, kulai=0.55, uk=(0.65, 1.12), lipat=0.14, lk=0.35), "aspen": dict(L=0.44, n=11, tunas=6, s="spiral", a=48, kulai=0.45, uk=(0.80, 1.15), lipat=0.06, lk=0.15),
    "beech": dict(L=0.50, n=11, tunas=6, s="dua", a=55, kulai=0.15, uk=(0.65, 1.08), lipat=0.14, lk=0.25), "basswood": dict(L=0.52, n=8, tunas=5, s="dua", a=55, kulai=0.50, uk=(0.65, 1.12), lipat=0.12, lk=0.35),
    "chestnut": dict(L=0.52, n=10, tunas=5, s="spiral", a=60, kulai=0.35, uk=(0.70, 1.12), lipat=0.20, lk=0.50), "willow": dict(tunas=0, L=0.90, n=44, s="spiral", a=28, kulai=0.10, uk=(0.65, 1.08), lipat=0.10, lk=0.35),
    "bunga": dict(L=0.36, n=46, s="bunga", a=62, kulai=0.30, uk=(0.80, 1.10), lipat=-0.22, lk=0.0),
    "ash": dict(L=0.50, n=8, tunas=4, s="hadap", a=55, kulai=0.35, uk=(0.75, 1.08), lipat=0.10, lk=0.45), "walnut": dict(L=0.52, n=7, tunas=3, s="spiral", a=58, kulai=0.35, uk=(0.70, 1.05), lipat=0.12, lk=0.60),
    "hickory": dict(L=0.48, n=7, tunas=3, s="spiral", a=58, kulai=0.45, uk=(0.75, 1.08), lipat=0.12, lk=0.45, ujung=0.4), "blacklocust": dict(L=0.50, n=9, tunas=4, s="spiral", a=60, kulai=0.40, uk=(0.70, 1.08), lipat=0.10, lk=0.45),
    "honeylocust": dict(L=0.48, n=11, tunas=5, s="spiral", a=60, kulai=0.30, uk=(0.70, 1.10), lipat=0.14, lk=0.40),
    "pine": dict(L=0.20, n=20, s="tajam", uk=(0.80, 1.10)), "fir": dict(L=0.66, n=0, s="semprot", uk=(0.9, 1.1)), "hemlock": dict(L=0.66, n=0, s="semprot", uk=(0.9, 1.1)),
    "arborvitae": dict(L=0.46, n=26, s="kipas", uk=(0.8, 1.15)), "redcedar": dict(L=0.42, n=40, s="rimbun", uk=(0.7, 1.1)),
}
# pohon besar di hutan (akhiran _b) memakai ranting lebih panjang dengan daun berukuran sama
for _j in ("oak", "elm", "birch", "pine", "fir", "hemlock"):
    R[_j + "_b"] = {**R[_j], "L": round(R[_j]["L"] * 1.6, 3), "n": int(R[_j]["n"] * 2.4)}
dasar = lambda j: j[:-2] if j.endswith("_b") else j
KAYU = {"maple": (116, 92, 72), "birch": (92, 62, 48), "beech": (112, 102, 92), "willow": (150, 142, 74), "bunga": (104, 74, 64), "pine": (128, 92, 62), "fir": (118, 104, 88), "hemlock": (128, 100, 74), "poplar": (142, 132, 100), "aspen": (118, 96, 74),
        "arborvitae": (120, 96, 66), "redcedar": (110, 80, 56)}


def satuan(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def putar(v, k, a):
    """Putar v mengelilingi sumbu satuan k sebesar a."""
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


class Helai:
    """Ukuran sel daun dan lebar terpakai tiap baris (dari tembus gambarnya), supaya jala daun pas."""

    def __init__(s, folder, j):
        d = json.load(open(os.path.join(folder, j + "_daun.json")))
        s.__dict__.update(d)
        A = np.asarray(Image.open(os.path.join(folder, j + "_warna.png")))[..., 3] > 100
        h, w = A.shape
        cw = w // s.n
        s.isi = []
        for i in range(s.n):
            a = A[:, i * cw:(i + 1) * cw][::-1]                  # baris 0 = bawah
            baris = np.where(a.any(1))[0]
            b0, b1 = baris[0], baris[-1] + 1
            ki, ka = np.full(h, np.nan), np.full(h, np.nan)
            for y in range(b0, b1):
                q = np.where(a[y])[0]
                if len(q):
                    ki[y], ka[y] = q[0], q[-1] + 1
            s.isi.append((b0, b1, ki, ka, cw, h))

    def jala(s, i, baris):
        """Titik (x, y) meter dan UV sel (0..1 terhadap lembar daun) untuk kisi 3 x (baris + 1)."""
        b0, b1, ki, ka, cw, h = s.isi[i]
        Y = np.linspace(b0, b1, baris + 1)
        P, U = [], []
        for k, y in enumerate(Y):
            a, b = int(Y[max(k - 1, 0)] * 0.45 + y * 0.55) if k else b0, int(Y[min(k + 1, baris)] * 0.45 + y * 0.55) if k < baris else b1
            x0, x1 = np.nanmin(ki[a:max(b, a + 1)]) - 3, np.nanmax(ka[a:max(b, a + 1)]) + 3
            x0, x1 = max(x0, 0), min(x1, cw)
            for x in (x0, min(max(cw / 2, x0 + 1), x1 - 1), x1):
                P.append([(x - cw / 2) / cw * s.lebar, y / h * s.tinggi + s.y0])
                U.append([(i * cw + x) / (cw * s.n), 1 - y / h])
        return np.array(P), np.array(U)


class Jala:
    def __init__(s):
        s.V, s.N, s.T, s.U, s.K, s.F, s.n = [], [], [], [], [], [], 0

    def tambah(s, V, N, T, U, K, F):
        s.V.append(V), s.N.append(N), s.T.append(T), s.U.append(U), s.K.append(np.broadcast_to(K, (len(V), 4))), s.F.append(np.asarray(F) + s.n)
        s.n += len(V)

    def d(s):
        return [np.concatenate(x).astype(np.float32 if i < 5 else np.int64) for i, x in enumerate((s.V, s.N, s.T, s.U, s.K, s.F))]


def helai(m, h, i, p, ey, ez, uk, lipat, lk, rng, baris=4, fase=None, ex=None):
    """Satu daun: pangkal tangkai p, arah ey, muka atas ez. K = (1 daun, fase, lentur 0..1, 0)."""
    P, U = h.jala(i, baris)
    ey = satuan(ey)
    ex = satuan(np.cross(ey, ez)) if ex is None else ex
    ez = np.cross(ex, ey)
    y = (P[:, 1] - h.y0) * uk
    x = P[:, 0] * uk
    Lh = h.tinggi * uk
    puntir = rng.normal(0, 0.18)
    V, N, T = [], [], []
    for k in range(baris + 1):
        yy = y[k * 3]
        a = -lk * (yy / Lh) ** 1.5 * 1.4                          # helai melengkung turun ke ujung
        t = yy / Lh
        # letak sepanjang busur
        s_ = np.linspace(0, yy, 6)
        an = -lk * (s_ / Lh) ** 1.5 * 1.4
        c = np.array([np.trapezoid(np.cos(an), s_), np.trapezoid(np.sin(an), s_)])
        e1 = ey * math.cos(a) + ez * math.sin(a)
        n1 = np.cross(ex, e1)
        o = p + ey * c[0] + ez * c[1]
        x1 = putar(ex, e1, puntir * t)
        n1 = np.cross(x1, e1)
        for q in range(3):
            xx = x[k * 3 + q]
            V.append(o + x1 * xx * math.cos(lipat) + n1 * abs(xx) * math.sin(lipat))
            s1 = (-1, 0, 1)[q]
            N.append(satuan(n1 * math.cos(lipat) - x1 * s1 * math.sin(lipat)))
            T.append(satuan(x1 * math.cos(lipat) + n1 * s1 * math.sin(lipat)))
    F = [f for k in range(baris) for q in range(2) for f in ((3 * k + q, 3 * k + q + 1, 3 * k + q + 4), (3 * k + q, 3 * k + q + 4, 3 * k + q + 3))]
    fs = rng.random() if fase is None else fase
    K = np.stack([np.ones(len(V)), np.full(len(V), fs), np.repeat(np.linspace(0, 1, baris + 1), 3), np.zeros(len(V))], 1)
    m.tambah(np.array(V), np.array(N), np.array(T), U, K, F)


def batang(m, J, r0, r1, seg=4):
    J = np.asarray(J, float)
    t = satuan(np.gradient(J, axis=0))
    s0 = np.array([0, 0, 1.0])
    a = np.linspace(0, 2 * np.pi, seg + 1)
    r = np.linspace(r0, r1, len(J))
    V, N, T, U = [], [], [], []
    l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))])
    for i in range(len(J)):
        b = satuan(np.cross(s0, t[i]) + 1e-6)
        s0 = np.cross(t[i], b)
        d = np.cos(a)[:, None] * b + np.sin(a)[:, None] * s0
        V.append(J[i] + d * r[i]), N.append(d), T.append(np.cross(t[i], d)), U.append(np.stack([a / 6.283, np.full(seg + 1, l[i])], 1))
    k = seg + 1
    i = (np.arange(len(J) - 1)[:, None] * k + np.arange(seg)).ravel()
    m.tambah(np.concatenate(V), np.concatenate(N), np.concatenate(T), np.concatenate(U), (0, 0, 0, 0), np.concatenate([np.stack([i, i + k + 1, i + 1], 1), np.stack([i, i + k, i + k + 1], 1)]))


def ranting(j, h, v):
    """Ranting varian v. Hasil: (V, N, T, U, K, F) siap diekspor; K.x = 1 daun, 0 kayu."""
    c, kunci = R[j], j
    j = dasar(j)
    rng = np.random.default_rng(90 + v * 7 + sum(map(ord, j)))
    m = Jala()
    L = c["L"] * (1.0 if v == 0 else 0.90)
    n = 9
    b = rng.normal(0, 0.16, 2)
    t = np.linspace(0, 1, n)
    zig = 0.0045 * L / 0.3 * np.where(np.arange(n) % 2, 1, -1) if c["s"] == "dua" else 0 * t
    U = np.stack([b[0] * L * t ** 2 + zig * (t > 0), L * t, (b[1] * 0.6 - 0.10) * L * t ** 2], 1)
    tk = lambda f: np.array([np.interp(f, t, U[:, q]) for q in range(3)])
    ar = lambda f: satuan(tk(min(f + 0.05, 1.0)) - tk(max(f - 0.05, 0.0)))
    up = np.array([0, 0, 1.0])
    uk = lambda f=0.5: rng.uniform(*c["uk"])
    s = c["s"]
    ns = h.n
    if s in ("spiral", "dua", "hadap"):
        r0 = 0.0024 + 0.004 * L
        batang(m, U, r0, r0 * 0.45, 5)
        uj = c.get("ujung", 0.0)
        gt = sum(map(ord, j)) % 7

        def daun(tk_, ar_, N, f0, urut):
            """Daun di satu poros: susunannya menurut jenis, tiap helai membawa nomor acak sendiri (untuk warna musim)."""
            for i in range(N):
                f = (i // 2 * 2 + 0.6) / N if s == "hadap" else (i + 0.6) / N
                f = f0 + (1 - f0) * f
                f = f * (1 - uj) + (1 - (1 - f) ** 2.2) * uj
                d = ar_(f)
                if s == "dua":
                    fi = (0.0 if i % 2 else math.pi) + rng.normal(0, 0.45)
                elif s == "hadap":
                    fi = (i % 2) * math.pi + (i // 2 % 2) * math.pi / 2 + rng.normal(0, 0.18)
                else:
                    fi = (i + urut) * 2.39996 + rng.normal(0, 0.2)
                x = satuan(np.cross(d, up) + 1e-6)
                z = np.cross(x, d)
                keluar = x * math.cos(fi) + z * math.sin(fi)
                a = math.radians(c["a"]) * (1 - 0.55 * max(0, f - 0.6) / 0.4) + rng.normal(0, 0.16)
                e = d * math.cos(a) + keluar * math.sin(a)
                # tangkai memutar helai supaya muka atasnya ke cahaya, tetapi tidak pernah serempak
                e = satuan(e * [1, 1, 0.70] - up * c["kulai"] * rng.uniform(0.3, 1.5) + rng.normal(0, 0.10, 3))
                nz = satuan(up + rng.normal(0, 0.42, 3) + keluar * 0.30)
                kecil = 1 - 0.30 * abs(f - 0.55) / 0.55
                helai(m, h, int(rng.integers(ns)), tk_(f), e, nz, uk() * kecil, c["lipat"] * rng.uniform(0.5, 1.6), c["lk"] * rng.uniform(0.3, 1.7), rng, 3)

        # poros utama lalu tunas samping bertingkat: cabang, ranting, tunas, daun
        daun(tk, ar, c["n"], 0.22, 0)
        nt = c.get("tunas", 5)
        for i in range(nt):
            f = 0.10 + 0.66 * (i + rng.uniform(0.1, 0.9)) / nt
            d = ar(f)
            x = satuan(np.cross(d, up))
            fi = (0.0 if i % 2 else math.pi) + rng.normal(0, 0.75) if s != "spiral" else (i + gt) * 2.39996 + rng.normal(0, 0.3)
            o = x * math.cos(fi) + np.cross(x, d) * math.sin(fi) * 0.8
            Lt = L * c.get("tl", 0.50) * (1 - 0.55 * f) * rng.uniform(0.75, 1.2)
            e = satuan(d * 0.72 + o * 0.70 + up * 0.06)
            q0 = tk(f)
            tt = np.linspace(0, 1, 5)
            Ut = np.stack([q0 + e * Lt * w + (np.array([0, 0.25, -0.18 - 0.5 * c["kulai"]]) * Lt * w ** 2) for w in tt])
            batang(m, Ut, r0 * 0.50, r0 * 0.24, 3)
            tk2 = lambda w, Ut=Ut: np.array([np.interp(w, tt, Ut[:, q]) for q in range(3)])
            ar2 = lambda w, tk2=tk2: satuan(tk2(min(w + 0.1, 1.0)) - tk2(max(w - 0.1, 0.0)))
            daun(tk2, ar2, max(3, int(round(c["n"] * Lt / L * 1.35))), 0.14, i)
            helai(m, h, 0, tk2(1.0), ar2(1.0) - up * c["kulai"] * 0.4, up + rng.normal(0, 0.3, 3), 0.66, c["lipat"], c["lk"], rng, 3)
        helai(m, h, 0, tk(1.0), ar(1.0) - up * c["kulai"] * 0.4, up, 0.70, c["lipat"], c["lk"], rng, 3)
    elif s == "bunga":
        batang(m, U, 0.0042, 0.0022, 5)
        g = 0
        while g < c["n"]:                                        # payung berisi 3 sampai 5 bunga bertangkai
            f = 0.04 + 0.96 * (g + rng.random()) / c["n"]
            d = ar(f)
            x = satuan(np.cross(d, up))
            fi = rng.uniform(0, 6.283)
            o = x * math.cos(fi) + np.cross(x, d) * math.sin(fi)
            for _ in range(int(rng.integers(3, 6))):
                q = satuan(o + rng.normal(0, 0.55, 3) - up * 0.15)
                p = tk(f) + q * rng.uniform(0.022, 0.050)
                batang(m, [tk(f), (tk(f) + p) / 2 + up * 0.003, p], 0.0007, 0.0006, 3)
                e = satuan(np.cross(q, rng.normal(0, 1, 3)))
                k = uk()
                helai(m, h, 0, p - e * h.tinggi * 0.5 * k, e, q, k, c["lipat"], 0.0, rng, 2)
                g += 1
        for i in range(6):
            f = 0.55 + 0.45 * i / 5
            a = i * 2.4
            d = ar(f)
            x = satuan(np.cross(d, up))
            e = satuan(d + 0.8 * (x * math.cos(a) + np.cross(x, d) * math.sin(a)))
            helai(m, h, 1, tk(f), e, up + rng.normal(0, 0.3, 3), rng.uniform(0.7, 1.3), 0.25, 0.3, rng)
    elif s == "tajam":                                           # pinus: berkas jarum keliling ujung ranting
        batang(m, U, 0.0050, 0.0030, 5)
        f0 = 0.30 if kunci == j else 0.42
        for i in range(c["n"]):
            f = f0 + (0.96 - f0) * i / (c["n"] - 1)
            d = ar(f)
            fi = i * 2.39996
            x = satuan(np.cross(d, up))
            o = x * math.cos(fi) + np.cross(x, d) * math.sin(fi)
            a = 0.95 - 0.70 * f ** 2
            e = d * math.cos(a) + o * math.sin(a)
            helai(m, h, i % ns, tk(f), e, satuan(np.cross(e, np.cross(o, d))), uk(), 0.35, -0.12, rng, 2)
        for i in range(3):
            e = satuan(ar(1.0) + rng.normal(0, 0.12, 3))
            helai(m, h, i % ns, tk(0.86), e, rng.normal(0, 1, 3), 1.0, 0.3, 0.0, rng, 2)
    elif s == "semprot":                                         # cemara: percik pipih, ruas berjarum bersambung
        ln = h.L * 0.90

        def ruas(p, e, nr, naik):
            p = np.array(p, float)
            for q in range(nr):
                k = uk()
                z = satuan(up + rng.normal(0, 0.10, 3))
                helai(m, h, int(rng.integers(ns)), p, e, z, k, 0.16, 0.05, rng, 1)
                if j == "fir" or q % 2 == 0:
                    helai(m, h, int(rng.integers(ns)), p, e, satuan(np.cross(e, z)), k * 0.92, 0.0, 0.05, rng, 1)
                p = p + satuan(e) * ln * k * 0.97
                e = satuan(e + np.array([rng.normal(0, 0.06), 0, naik]))
        nu = int(round(L / ln))
        batang(m, U, 0.0040, 0.0016, 4)
        ruas((0, 0, 0), ar(0.1), nu, -0.02 if j == "hemlock" else 0.02)
        m2 = (7 if j == "fir" else 9) * (1 if kunci == j else 1.45)
        m2 = int(m2)
        for i in range(m2):
            f = 0.08 + 0.74 * i / (m2 - 1)
            for sg in (-1, 1):
                p = tk(f)
                e = satuan(ar(f) * 0.68 + np.array([sg * 0.74, 0, rng.normal(0, 0.06)]))
                nr = max(1, int(round((1 - f) * L * (0.62 if j == "fir" else 0.72) / ln + rng.uniform(-0.2, 0.3))))
                ruas(p, e, nr, -0.05 if j == "hemlock" else 0.03)
    elif s == "kipas":                                           # arborvitae: kipas pipih tegak
        batang(m, U, 0.0036, 0.0014, 4)
        for i in range(c["n"]):
            f = 0.05 + 0.92 * i / (c["n"] - 1)
            sg = 1 if i % 2 else -1
            d = ar(f)
            e = satuan(d * 0.80 + np.array([sg * 0.62 * (1 - 0.6 * f), 0, 0.10 + rng.normal(0, 0.10)]))
            helai(m, h, int(rng.integers(ns)), tk(f), e, satuan(np.array([rng.normal(0, 0.25), 0, 1])), uk() * (1.15 - 0.35 * f), 0.05, 0.28, rng, 2)
    elif s == "rimbun":
        batang(m, U, 0.0040, 0.0014, 4)
        for i in range(c["n"]):
            f = 0.03 + 0.95 * i / (c["n"] - 1)
            d = ar(f)
            fi = i * 2.39996
            x = satuan(np.cross(d, up))
            o = x * math.cos(fi) + np.cross(x, d) * math.sin(fi)
            e = satuan(d + o * rng.uniform(0.45, 0.95))
            helai(m, h, int(rng.integers(ns)), tk(f), e, satuan(o + rng.normal(0, 0.4, 3)), uk() * (1.1 - 0.4 * f), 0.12, 0.10, rng, 2)
    return m.d()
