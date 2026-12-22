"""Perakit bangunan: semua bagian dibuat dari petak (kisi titik) dalam meter, lengkap dengan UV ubin, UV topeng, dan tingkat detail.

Koordinat model sama dengan Godot dan versi web: x = searah putaran (+s), y = atas, z = +za. Diubah ke sumbu Blender saat jadi mesh.
Tiap petak punya tempat sendiri di lembar topeng (UV2): R = cahaya terpanggang, G = kotoran, B = di dalam ruangan, A = keausan tepi.
"""
import math

import numpy as np

from tekstur import LAPIS as DASAR, TURUNAN

LAPIS = {**DASAR, **TURUNAN}
MENYALA = 31                                                 # nomor lapis untuk lampu


def lin(c):
    c = np.asarray(c, float) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def satuan(v):
    v = np.asarray(v, float)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


class Rangka:
    """Kerangka lokal: ex x ey = ez."""

    def __init__(s, o=(0, 0, 0), ex=(1, 0, 0), ey=(0, 1, 0)):
        s.o = np.asarray(o, float)
        ex = satuan(ex)
        ey = satuan(np.asarray(ey, float) - ex * np.dot(ex, ey))
        s.R = np.stack([ex, ey, np.cross(ex, ey)], 1)

    def __call__(s, p):
        return np.asarray(p, float) @ s.R.T + s.o

    def geser(s, p, ex=None, ey=None):
        r = Rangka(s(p))
        r.R = s.R.copy()
        if ex is not None:
            r = Rangka(s(p), s.R @ np.asarray(ex, float), s.R @ np.asarray(ey if ey is not None else (0, 1, 0), float))
        return r


DUNIA = Rangka()


class Model:
    def __init__(s, benih=1):
        s.p = []                                             # petak
        s.serong = []                                        # tepi serong (hanya LOD0)
        s.kaca = []
        s.rng = np.random.default_rng(benih)
        s.aus = 0.05                                         # keausan dasar bagian berikutnya
        s.dalam = 0.0
        s.rapat = 1.0
        s.lod = None                                         # paksa batas LOD bagian berikutnya

    def petak(s, P, lapis, warna, serat="u", tepi=(1, 1, 1, 1), N=None, P1=None, acak=True, ragam=0.0, rapat=None, geser=None):
        """P (v, u, 3); muka depan = du x dv. serat = sumbu petak yang sejajar serat bahan. tepi = (kiri, kanan, bawah, atas) cembung."""
        P = np.asarray(P, float)
        du = np.gradient(P, axis=1)
        dv = np.gradient(P, axis=0)
        if N is None:
            N = satuan(np.cross(du, dv))
        lu = np.linalg.norm(np.diff(P, axis=1), axis=2)
        lv = np.linalg.norm(np.diff(P, axis=0), axis=2)
        U = np.concatenate([[0], np.cumsum(lu.max(0))])
        Vv = np.concatenate([[0], np.cumsum(lv.max(1))])
        no, ub = LAPIS.get(lapis, (MENYALA, 1.0))
        g = s.rng.random(2) if acak else np.zeros(2)
        if geser is not None:
            g = np.asarray(geser, float)
        uu, vv = np.meshgrid(U, Vv)
        uv = np.stack([uu, vv] if serat == "u" else [vv, -uu], -1) / ub + g
        w = lin(warna)
        if ragam:
            w = w * (1 + ragam * s.rng.uniform(-1, 1)) * (1 + ragam * 0.35 * s.rng.uniform(-1, 1, 3))
        luas = U[-1] * Vv[-1]
        s.p.append(dict(P=P, N=np.broadcast_to(N, P.shape), uv=uv, w=np.clip(w, 0, 1), k=no, W=max(U[-1], 1e-4), H=max(Vv[-1], 1e-4), st=(U / max(U[-1], 1e-9), Vv / max(Vv[-1], 1e-9)),
                        tepi=tepi, P1=P if P1 is None else np.asarray(P1, float), luas=luas, aus=s.aus, dalam=s.dalam, rapat=rapat or s.rapat, lod=s.lod))
        return len(s.p) - 1

    def kotak(s, r, c, u, lapis, warna, b=0.004, serat=None, tanpa="", ragam=0.0, geser=None):
        """Balok bertepi serong di kerangka r: pusat c, ukuran u. tanpa = muka yang dibuang, dari 'xXyYzZ' (huruf besar = sisi +)."""
        c = np.asarray(c, float)
        h = np.asarray(u, float) / 2
        b = min(b, h.min() * 0.6)
        serat = int(np.argmax(u)) if serat is None else serat
        w0 = np.asarray(warna, float)
        if ragam:
            w0 = np.clip(w0 * (1 + ragam * s.rng.uniform(-1, 1)), 0, 255)
        muka = {}
        for ax in range(3):
            for sg in (-1, 1):
                kode = "xyz"[ax] if sg < 0 else "XYZ"[ax]
                if kode in tanpa:
                    continue
                a1, a2 = (ax + 1) % 3, (ax + 2) % 3
                if sg < 0:
                    a1, a2 = a2, a1
                Q = np.zeros((2, 2, 3))
                Q1 = np.zeros((2, 2, 3))
                for j in (0, 1):
                    for i in (0, 1):
                        q = np.zeros(3)
                        q[ax] = sg * h[ax]
                        q[a1] = (2 * i - 1) * h[a1]
                        q[a2] = (2 * j - 1) * h[a2]
                        Q1[j, i] = q
                        q[a1] -= (2 * i - 1) * b
                        q[a2] -= (2 * j - 1) * b
                        Q[j, i] = q
                n = np.zeros(3)
                n[ax] = sg
                idx = s.petak(r(Q + c), lapis, w0, "u" if a1 == serat or (ax == serat) else "v", N=r.R @ n, P1=r(Q1 + c), geser=geser)
                muka[(ax, sg)] = (idx, a1, a2, b)
        if b <= 0:
            return
        # 12 tepi serong: dua titik dari tiap muka yang bertemu
        for ax in range(3):
            a, d = (ax + 1) % 3, (ax + 2) % 3
            for sa in (-1, 1):
                for sd in (-1, 1):
                    if (a, sa) not in muka or (d, sd) not in muka:
                        continue
                    pp, nn = [], []
                    for (mx, ms, ox, os_) in ((a, sa, d, sd), (d, sd, a, sa)):
                        for t in (-1, 1):
                            q = np.zeros(3)
                            q[mx] = ms * h[mx]
                            q[ox] = os_ * (h[ox] - b)
                            q[ax] = t * (h[ax] - b)
                            pp.append(r(q + c))
                            n = np.zeros(3)
                            n[mx] = ms
                            nn.append(r.R @ n)
                    s.serong.append((muka[(a, sa)][0], np.array(pp), np.array(nn), h[ax] * 2, b))

    def rekat(s, *a, **k):
        s.kotak(*a, **k)

    def sapu(s, jalur, jari, n, lapis, warna, serat="v", tutup=False, atas=(0, 1, 0), profil=None):
        """Pipa mengikuti jalur (m x 3). profil = titik 2D tertutup atau terbuka, bawaan lingkaran."""
        J = np.asarray(jalur, float)
        T = satuan(np.gradient(J, axis=0))
        jari = np.broadcast_to(np.asarray(jari, float), (len(J),))
        a = np.linspace(0, 2 * np.pi, n + 1)
        prof = np.stack([np.cos(a), np.sin(a)], 1) if profil is None else np.asarray(profil, float)
        P = np.zeros((len(J), len(prof), 3))
        s0 = np.asarray(atas, float)
        for i in range(len(J)):
            if abs(np.dot(s0, T[i])) > 0.95:
                s0 = np.array([1.0, 0, 0]) if abs(T[i][0]) < 0.9 else np.array([0, 0, 1.0])
            b = satuan(np.cross(s0, T[i]))
            u = np.cross(T[i], b)
            s0 = u
            P[i] = J[i] + jari[i] * (prof[:, :1] * b + prof[:, 1:] * u)
        N = satuan(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
        if profil is None:
            N[:, 0] = N[:, -1] = satuan(N[:, 0] + N[:, -1])
        s.petak(P, lapis, warna, serat, (0, 0, 1, 1), N=N)
        if tutup:
            for i, sg in ((0, -1), (-1, 1)):
                pp = np.stack([np.broadcast_to(J[i], P[i].shape), P[i]], 0)
                s.petak(pp if sg < 0 else pp[:, ::-1], lapis, warna, "u", (0, 0, 0, 1), N=T[i] * sg)

    def bubut(s, r, prof, n, lapis, warna, serat="v"):
        """Benda putar di sekitar sumbu y kerangka r. prof = [(jari, y), ...] dari bawah ke atas."""
        prof = np.asarray(prof, float)
        a = np.linspace(0, 2 * np.pi, n + 1)
        P = np.stack([prof[:, :1] * np.cos(-a), np.broadcast_to(prof[:, 1:], (len(prof), n + 1)), prof[:, :1] * np.sin(-a)], -1)
        d = np.gradient(prof, axis=0)
        nn = satuan(np.stack([d[:, 1], -d[:, 0]], 1))
        N = np.stack([nn[:, :1] * np.cos(-a), np.broadcast_to(nn[:, 1:], (len(prof), n + 1)), nn[:, :1] * np.sin(-a)], -1)
        s.petak(r(P), lapis, warna, serat, (0, 0, 1, 1), N=N @ r.R.T)

    def lubang(s, r, W, H, bolong, lapis, warna, serat="u", y0=0.0, tepi=(0, 0, 0, 0)):
        """Dinding datar W x H dengan lubang [(x0, x1, y0, y1)], pusat x = 0."""
        xs = sorted({-W / 2, W / 2, *[t for b in bolong for t in b[:2]]})
        ys = sorted({y0, y0 + H, *[t for b in bolong for t in b[2:]]})
        g = s.rng.random(2)
        ub = LAPIS[lapis][1]
        for a, b in zip(xs[:-1], xs[1:]):
            for c, d in zip(ys[:-1], ys[1:]):
                if any(q[0] - 1e-6 <= a and b <= q[1] + 1e-6 and q[2] - 1e-6 <= c and d <= q[3] + 1e-6 for q in bolong):
                    continue
                s.petak(r(np.array([[[a, c, 0], [b, c, 0]], [[a, d, 0], [b, d, 0]]])), lapis, warna, serat, tepi, N=r.R[:, 2], geser=g + (np.array([a, c]) if serat == "u" else np.array([c, -a])) / ub)

    def cermin_kaca(s, r, x0, x1, y0, y1, z, dalam=0.0):
        P = r(np.array([[[x0, y0, z], [x1, y0, z]], [[x0, y1, z], [x1, y1, z]]]))
        s.kaca.append((P, r.R[:, 2], s.rng.random(2)))

    # ---------- penyusunan ----------
    def kemas(s, S, isi=3):
        """Letakkan semua petak di lembar S x S piksel (rak bertingkat); kepadatan dicari sendiri."""
        W = np.array([q["W"] * q["rapat"] for q in s.p])
        H = np.array([q["H"] * q["rapat"] for q in s.p])
        tegak = H > W
        A, B = np.where(tegak, H, W), np.where(tegak, W, H)
        lo, hi = 5.0, 2000.0
        for _ in range(26):
            d = (lo * hi) ** 0.5
            t = s._rak(np.clip(np.ceil(A * d / 2), 2, S // 2 - 4), np.clip(np.ceil(B * d / 2), 2, S // 2 - 4), S // 2, isi, np.array([q["dalam"] for q in s.p]))
            if t is None:
                hi = d
            else:
                lo, hasil = d, t
        s.S, s.pxm = S, lo
        for i, q in enumerate(s.p):
            q["kotak"] = (hasil[0][i] * 2, hasil[1][i] * 2, hasil[2][i] * 2, hasil[3][i] * 2, bool(tegak[i]))

    @staticmethod
    def _rak(a, b, S, isi, grup):
        o = np.lexsort((-a, -b, grup))
        X, Y = np.zeros(len(a)), np.zeros(len(a))
        x = y = tinggi = 0
        g0 = 0
        for i in o:
            if x + a[i] + isi > S or grup[i] != g0:
                g0 = grup[i]
                x, y, tinggi = 0, y + tinggi, 0
            if tinggi == 0:
                tinggi = b[i] + isi
            if y + tinggi > S:
                return None
            X[i], Y[i] = x + isi // 2, y + isi // 2
            x += a[i] + isi
        return X, Y, a, b

    def uv2(s, q, st, penuh=False):
        """penuh = tutupi kotak sampai tepi (untuk memanggang); biasa = dari tengah piksel ke tengah piksel lembar cahaya."""
        x, y, a, b, tegak = q["kotak"]
        st = np.asarray(st, float)
        u, v = (st[..., 1], st[..., 0]) if tegak else (st[..., 0], st[..., 1])
        e = 0.0 if penuh else 1.0
        return np.stack([(x + e + u * (a - 2 * e)) / s.S, (y + e + v * (b - 2 * e)) / s.S], -1)

    def mesh(s, lod=0, luas_min=0.0, penuh=False):
        V, N, U, U2, C, F = [], [], [], [], [], []
        n = 0
        for q in s.p:
            if (q["lod"] is not None and lod > q["lod"]) or q["luas"] < luas_min:
                continue
            if lod == 2 and q["dalam"] and q["k"] != 7:
                continue
            P = q["P"] if lod == 0 else q["P1"]
            nv, nu = P.shape[:2]
            st = np.stack(np.meshgrid(*q["st"]), -1)

            def jarang(n):                                    # kisi halus dijarangkan di tingkat jauh
                if lod == 0 or n <= 2:
                    return np.arange(n)
                return np.unique(np.round(np.linspace(0, n - 1, max(2, (n - 1) // (2 if lod == 1 else 7) + 1))).astype(int))
            ku, kv = jarang(nu), jarang(nv)
            if lod == 1 and nu < 10:
                ku = np.arange(nu) if q["k"] != 2 else np.array([0, nu - 1])
            ambil = np.ix_(kv, ku)
            V.append(P[ambil].reshape(-1, 3))
            N.append(q["N"][ambil].reshape(-1, 3))
            U.append(q["uv"][ambil].reshape(-1, 2))
            U2.append(s.uv2(q, st[ambil], penuh).reshape(-1, 2))
            nv, m = len(kv), len(ku)
            C.append(np.tile([*q["w"], q["k"] * 8 / 255], (nv * m, 1)))
            i = (np.arange(nv - 1)[:, None] * m + np.arange(m - 1)).ravel() + n
            F += [np.stack([i, i + 1, i + m + 1], 1), np.stack([i, i + m + 1, i + m], 1)]
            n += nv * m
        if lod == 0:
            for (k, pp, nn, L, b) in s.serong:
                q = s.p[k]
                if q["lod"] is not None and lod > q["lod"]:
                    continue
                ub = LAPIS.get("", (0, 1.0))[1]
                # titik topeng: tepi muka induk yang terdekat
                P = q["P"]
                E = P[0, 0]
                du, dv = P[0, -1] - E, P[-1, 0] - E
                st = np.stack([np.clip((pp - E) @ du / max(du @ du, 1e-12), 0, 1), np.clip((pp - E) @ dv / max(dv @ dv, 1e-12), 0, 1)], 1)
                g = q["uv"][0, 0]
                V.append(pp)
                N.append(nn)
                U.append(np.array([[0, 0], [L, 0], [0, b * 1.4], [L, b * 1.4]]) / ub + g)
                U2.append(s.uv2(q, st, penuh))
                C.append(np.tile([*q["w"], q["k"] * 8 / 255], (4, 1)))
                f = np.array([[0, 1, 3], [0, 3, 2]])
                a = np.cross(pp[1] - pp[0], pp[3] - pp[0])
                if a @ (nn[0] + nn[2]) < 0:
                    f = f[:, ::-1]
                F.append(f + n)
                n += 4
        return dict(V=np.concatenate(V), N=np.concatenate(N), U=np.concatenate(U), U2=np.concatenate(U2), C=np.concatenate(C), F=np.concatenate(F))

    def mesh_kaca(s):
        V, N, U, F = [], [], [], []
        for i, (P, n, g) in enumerate(s.kaca):
            V.append(P.reshape(-1, 3))
            N.append(np.tile(n, (4, 1)))
            U.append(np.array([[0, 0], [1, 0], [0, 1], [1, 1]]) + np.floor(g * 64))
            F.append(np.array([[0, 1, 3], [0, 3, 2]]) + i * 4)
        V = np.concatenate(V)
        return dict(V=V, N=np.concatenate(N), U=np.concatenate(U), U2=np.zeros((len(V), 2)), C=np.ones((len(V), 4)), F=np.concatenate(F))

    # ---------- lembar topeng yang dihitung (tanpa Cycles) ----------
    def topeng(s, kotor):
        """G kotoran, B di dalam ruangan, A keausan tepi, dihitung tepat per piksel dari letak petaknya."""
        G = np.zeros((s.S, s.S, 3), np.float32)
        for q in s.p:
            x, y, a, b, tegak = q["kotak"]
            x0, y0, a, b = int(x), int(y), int(a), int(b)
            aa, bb = np.meshgrid(np.linspace(0, 1, a), np.linspace(0, 1, b))
            u, v = (bb, aa) if tegak else (aa, bb)
            t = q["tepi"]
            d = np.full(u.shape, 9.0)
            for f, dd in zip(t, (u * q["W"], (1 - u) * q["W"], v * q["H"], (1 - v) * q["H"])):
                if f:
                    d = np.minimum(d, dd)
            tp = np.exp(-d / 0.008) * (0.05 + 1.1 * q["aus"]) if q["k"] in (0, 1, 2, 5, 9, 15, 16) else np.exp(-d / 0.02) * 0.3
            P = q["P"]
            su, sv = q["st"]
            iu = np.clip(np.searchsorted(su, u.ravel(), "right") - 1, 0, len(su) - 2)
            iv = np.clip(np.searchsorted(sv, v.ravel(), "right") - 1, 0, len(sv) - 2)
            fu = ((u.ravel() - su[iu]) / np.maximum(su[iu + 1] - su[iu], 1e-9))[:, None]
            fv = ((v.ravel() - sv[iv]) / np.maximum(sv[iv + 1] - sv[iv], 1e-9))[:, None]
            X = (P[iv, iu] * (1 - fu) + P[iv, iu + 1] * fu) * (1 - fv) + (P[iv + 1, iu] * (1 - fu) + P[iv + 1, iu + 1] * fu) * fv
            g = kotor(X, q["N"][0, 0], q).reshape(u.shape) if kotor else 0.0
            blk = np.dstack([np.broadcast_to(np.clip(g, 0, 1), u.shape), np.full(u.shape, q["dalam"]), np.clip(tp + q["aus"] * 0.45, 0, 1)])
            y2, x2 = min(y0 + b + 1, s.S), min(x0 + a + 1, s.S)
            blk = np.pad(blk, ((1, 1), (1, 1), (0, 0)), "edge")
            ya, xa = max(y0 - 1, 0), max(x0 - 1, 0)
            G[ya:y2, xa:x2] = blk[ya - y0 + 1:y2 - y0 + 1, xa - x0 + 1:x2 - x0 + 1]
        return G

    def rapikan(s, L):
        """Haluskan derau cahaya di dalam tiap petak saja, lalu isi sela antar petak supaya tidak bocor."""
        from scipy import ndimage as nd
        from scipy.spatial import cKDTree
        k = s.S // L.shape[0]
        H = np.zeros_like(L)
        ada = np.zeros(L.shape, bool)
        dalam, titik, arah, nilai, bobot, skala = [], [], [], [], [], []
        for q in s.p:
            x, y, a, b, tegak = q["kotak"]
            x, y, a, b = int(x) // k, int(y) // k, max(int(a) // k, 1), max(int(b) // k, 1)
            t = L[y:y + b, x:x + a]
            ada[y:y + b, x:x + a] = True
            papan = not q["dalam"] and q["k"] == 0 and 0.09 < q["H"] < 0.13 and q["W"] > 0.5 and abs(q["N"][0, 0][1]) < 0.3
            if q["dalam"] or papan:                           # ruang dalam gelap dan berderau: rata-ratakan per sel 0,3 m, lalu antar bidang berdekatan
                sel = 0.13 if papan else 0.3
                na, nb = max(1, round((q["H"] if tegak else q["W"]) / sel)), max(1, round((q["W"] if tegak else q["H"]) / sel))
                na, nb = min(na, a), min(nb, b)
                ia, ib = np.linspace(0, a, na + 1).astype(int), np.linspace(0, b, nb + 1).astype(int)
                c = np.add.reduceat(np.add.reduceat(t, ib[:-1], 0), ia[:-1], 1) / np.outer(np.diff(ib), np.diff(ia))
                fa, fb = np.meshgrid((np.arange(na) + 0.5) / na, (np.arange(nb) + 0.5) / nb)
                u, v = (fb, fa) if tegak else (fa, fb)
                P = q["P"]
                X = (P[0, 0] * (1 - u[..., None]) + P[0, -1] * u[..., None]) * (1 - v[..., None]) + (P[-1, 0] * (1 - u[..., None]) + P[-1, -1] * u[..., None]) * v[..., None]
                dalam.append((x, y, a, b, na, nb, sum(map(len, titik)), papan))
                skala.append(np.full(na * nb, 0.10 if papan else 0.32))
                titik.append(X.reshape(-1, 3))
                arah.append(np.broadcast_to(q["N"][q["N"].shape[0] // 2, q["N"].shape[1] // 2], (na * nb, 3)))
                nilai.append(c.ravel())
                bobot.append(np.full(na * nb, q["W"] * q["H"] / (na * nb)))
                continue
            if a > 2 and b > 2:
                t = nd.median_filter(t, 3, mode="nearest")
            sg = (2.6, 1.0) if b > a else (1.0, 2.6)
            H[y:y + b, x:x + a] = np.maximum(nd.gaussian_filter(t, sg, mode="nearest"), q.get("terang", 0))
        if dalam:
            T, A, C, B = np.concatenate(titik), np.concatenate(arah), np.concatenate(nilai), np.concatenate(bobot)
            D, I = cKDTree(np.hstack([T, A * 0.35])).query(np.hstack([T, A * 0.35]), k=24)
            K = np.concatenate(skala)
            w = np.exp(-(D / K[:, None]) ** 2) * np.sqrt(B[I] + 1e-4) * (K[I] == K[:, None])
            C = (C[I] * w).sum(1) / w.sum(1)
            # mata menyesuaikan diri: terang ruang dalam diangkat dan kontrasnya dilunakkan
            ruang = K > 0.2
            if ruang.any():
                tengah = np.median(C[ruang])
                C[ruang] = np.clip(0.26 * (np.maximum(C[ruang], 1e-5) / tengah) ** 0.55, 0.03, 0.9)
            for x, y, a, b, na, nb, o, _ in dalam:
                c = C[o:o + na * nb].reshape(nb, na)
                ya = np.clip((np.arange(b) + 0.5) / b * nb - 0.5, 0, nb - 1)
                xa = np.clip((np.arange(a) + 0.5) / a * na - 0.5, 0, na - 1)
                H[y:y + b, x:x + a] = nd.map_coordinates(c, np.meshgrid(ya, xa, indexing="ij"), order=1)
        i = nd.distance_transform_edt(~ada, return_distances=False, return_indices=True)
        return H[tuple(i)]
