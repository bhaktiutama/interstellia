"""Gandum, kedelai, dan sorgum: rumpun rinci (LOD0..2) dan kartu baris untuk jauh.
Pakai: bpyenv/bin/python palawija.py <folder hasil>
Acuan ukuran: gandum musim dingin 0,8-1,0 m, bulir 8-11 cm bersekam runcing (awn); kedelai 0,8-1,0 m, daun beranak tiga 8-13 cm, polong 4-6 cm;
sorgum biji 1,2-1,5 m, daun 5-8 cm lebar, malai 20-28 cm. Tinggi mesh dinormalkan ke 1 (dikali tinggi di shader).
UV: x = melintang daun 0..1, y = sepanjang. UV2.x = tembus cahaya, UV2.y = bagian (0 batang, 1 daun, 2 bulir/malai/polong, 3 sekam/tangkai)."""
import math
import os
import sys

import bpy
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

KELUAR = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
bl = lambda v: np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)
nz = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
warna = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (0, 2, 4)])


class M:
    def __init__(s):
        s.v, s.n, s.f, s.u, s.u2, s.c, s.k = [], [], [], [], [], [], 0

    def tambah(s, V, N, F, U, bag, tembus, C):
        n = len(V)
        s.v.append(V); s.n.append(nz(N)); s.f.append(np.asarray(F) + s.k); s.u.append(U)
        s.u2.append(np.tile([tembus, bag], (n, 1)).astype(float)); s.c.append(np.broadcast_to(C, (n, 3)).astype(float)); s.k += n

    def d(s):
        return {"V": np.concatenate(s.v), "N": np.concatenate(s.n), "F": np.concatenate(s.f), "U": np.concatenate(s.u), "U2": np.concatenate(s.u2), "C": np.concatenate(s.c)}


def kisi(nu, nv):
    q = np.arange(nu * nv).reshape(nv, nu)
    a, b, c, d = q[:-1, :-1].ravel(), q[:-1, 1:].ravel(), q[1:, 1:].ravel(), q[1:, :-1].ravel()
    return np.concatenate([np.stack([a, b, c], -1), np.stack([a, c, d], -1)])


def tabung(m, P, r, sisi, C, bag=0, tembus=0.0):
    P = np.asarray(P, float); n = len(P)
    r = np.broadcast_to(r, n)
    T = nz(np.gradient(P, axis=0))
    A = nz(np.cross(T, [0.13, 0.2, 1.0])); B = np.cross(T, A)
    a = np.linspace(0, 2 * np.pi, sisi + 1)
    N = (np.cos(a)[None, :, None] * A[:, None] + np.sin(a)[None, :, None] * B[:, None])
    V = P[:, None] + N * r[:, None, None]
    U = np.stack(np.broadcast_arrays(np.linspace(0, 1, sisi + 1)[None], np.linspace(0, 1, n)[:, None]), -1).reshape(-1, 2)
    C = np.asarray(C, float)
    if C.ndim == 2:
        C = np.repeat(C, sisi + 1, 0)
    m.tambah(V.reshape(-1, 3), N.reshape(-1, 3), kisi(sisi + 1, n), U, bag, tembus, C)


def pita(m, P, samping, lebar, C, lipat=0.25, tembus=1.0, nu=3, bag=1, rampat=None):
    """Helai daun: garis tengah P, arah melintang, separuh lebar tiap titik; `lipat` = lekuk V di tulang tengah."""
    P = np.asarray(P, float); n = len(P)
    T = nz(np.gradient(P, axis=0)); Sg = nz(samping - T * (samping * T).sum(-1, keepdims=True)); N = np.cross(Sg, T)
    x = np.linspace(-1, 1, nu)
    w = np.broadcast_to(lebar, n)
    V = P[:, None] + Sg[:, None] * (x[None, :, None] * w[:, None, None]) + N[:, None] * (np.abs(x)[None, :, None] * w[:, None, None] * lipat)
    if rampat is not None:                                    # tepi bergelombang
        V += N[:, None] * (np.abs(x)[None, :, None] * rampat[:, None, None])
    Nn = N[:, None] - Sg[:, None] * (np.sign(x)[None, :, None] * lipat)
    U = np.stack(np.broadcast_arrays((x[None] + 1) / 2, np.linspace(0, 1, n)[:, None]), -1).reshape(-1, 2)
    C = np.asarray(C, float)
    if C.ndim == 2:
        C = np.repeat(C, nu, 0)
    m.tambah(V.reshape(-1, 3), Nn.reshape(-1, 3), kisi(nu, n), U, bag, tembus, C)


def biji(m, p, arah, pj, lb, C, sisi=5, bag=2, tb=0.15):
    """Butir lonjong runcing: 2 cincin."""
    arah = nz(np.asarray(arah, float)); A = nz(np.cross(arah, [0.3, 0.1, 1.0])); B = np.cross(arah, A)
    a = np.arange(sisi) / sisi * 2 * np.pi
    k = np.cos(a)[:, None] * A + np.sin(a)[:, None] * B
    V = np.concatenate([[p], p + arah * pj * 0.38 + k * lb, [p + arah * pj]])
    N = np.concatenate([[-arah], k + arah * 0.1, [arah]])
    F = [[0, 1 + (i + 1) % sisi, 1 + i] for i in range(sisi)] + [[sisi + 1, 1 + i, 1 + (i + 1) % sisi] for i in range(sisi)]
    U = np.concatenate([[[0.5, 0]], np.stack([a / 6.283, np.full(sisi, 0.4)], -1), [[0.5, 1]]])
    m.tambah(V, N, F, U, bag, tb, C)


def lengkung(p, arah, condong, pj, n, jatuh, akhir=0.0):
    """Garis daun: keluar condong dari batang lalu melengkung turun."""
    t = np.linspace(0, 1, n)
    e = condong - jatuh * t ** 1.4
    d = np.stack([np.cos(e) * math.cos(arah), np.sin(e), np.cos(e) * math.sin(arah)], -1)
    P = np.concatenate([[[0, 0, 0]], np.cumsum(d[:-1] * pj / (n - 1), 0)]) + p
    sm = np.tile([-math.sin(arah + akhir), 0, math.cos(arah + akhir)], (n, 1))
    return P, sm, t


HJ, HJT, JR = warna("5f7d33"), warna("47682a"), warna("c9a85a")


def gandum(m, g, lod, batang=6, jari=0.075):
    for b in range(batang):
        a, r = g.random() * 6.28, jari * math.sqrt(g.random())
        H = g.uniform(0.86, 1.0)
        c0 = np.array([r * math.cos(a), 0, r * math.sin(a)])
        cn = np.array([math.cos(a), 0, math.sin(a)]) * g.uniform(0.02, 0.09)
        n = (6, 4, 2)[lod]
        t = np.linspace(0, 1, n)
        lh = H - 0.095
        P = c0 + cn * (t ** 2)[:, None] + np.stack([0 * t, t * lh, 0 * t], -1)
        Cs = JR * (0.72 + 0.35 * t[:, None]) * g.uniform(0.9, 1.1)
        if lod < 2:
            tabung(m, P, 0.0021 if lod == 0 else 0.0026, (5, 3)[lod], Cs)
        else:
            pita(m, P, np.tile([math.cos(a * 3), 0, math.sin(a * 3)], (n, 1)), 0.0075, Cs * 1.15, 0, 0.1, 2, 0)
        for k in range((3, 2, 1)[lod]):
            tb = (0.30, 0.55, 0.76)[k] + g.uniform(-0.05, 0.05) if lod < 2 else g.uniform(0.3, 0.7)
            q = c0 + cn * tb ** 2 + [0, tb * lh, 0]
            ns = (8, 4, 3)[lod]
            L, sm, t2 = lengkung(q, g.random() * 6.28, g.uniform(0.9, 1.25), g.uniform(0.20, 0.30), ns, g.uniform(1.4, 2.5), g.uniform(-0.8, 0.8))
            lb = (0.0062 if lod < 2 else 0.015) * np.clip(1 - t2 ** 2.2, 0.03, 1) * np.clip(0.55 + t2 * 3, 0, 1)
            pita(m, L, sm, lb, JR * g.uniform(0.72, 1.0) * (1 - 0.15 * t2[:, None]), 0.3 if lod == 0 else 0, 1.0, (3, 2, 2)[lod])
        # bulir
        top = P[-1]
        ar = nz(cn + [0, 0.42, 0] + g.normal(0, 0.05, 3))
        pj = g.uniform(0.085, 0.11)
        cb = JR * g.uniform(0.95, 1.18) * [1.06, 0.98, 0.86]
        sp = nz(np.cross(ar, [math.cos(a * 5), 0.1, math.sin(a * 5)])); mk = np.cross(ar, sp)
        if lod == 0:
            for i in range(18):
                y = i / 18
                s_ = 1 if i % 2 else -1
                lbr = 0.0042 * (0.75 + 0.5 * math.sin(math.pi * min(y + 0.12, 1)))
                for z in (-1, 1):
                    q = top + ar * pj * y + sp * s_ * 0.0030 + mk * z * 0.0022
                    dr = nz(ar + sp * s_ * 0.42 + mk * z * 0.18)
                    biji(m, q, dr, 0.0125, lbr * 0.62, cb * g.uniform(0.88, 1.08), 4)
                q = top + ar * pj * y + sp * s_ * 0.005 + ar * 0.010
                ds = nz(ar + sp * s_ * g.uniform(0.18, 0.34) + mk * g.uniform(-0.2, 0.2))
                pa = g.uniform(0.045, 0.07)
                pita(m, np.stack([q, q + ds * pa * 0.5, q + ds * pa + mk * 0.002]), np.tile(mk, (3, 1)), np.array([0.0006, 0.0004, 0.0001]), cb * 1.12, 0, 0.7, 2, 3)
        elif lod == 1:
            y = np.array([0, 0.18, 0.55, 0.86, 1.0])
            tabung(m, top + ar * (y * pj)[:, None], np.array([0.0022, 0.0066, 0.0072, 0.0045, 0.0008]), 5, cb, 2, 0.15)
            for i in range(6):
                ds = nz(ar + sp * g.uniform(-0.3, 0.3) + mk * g.uniform(-0.3, 0.3))
                q = top + ar * pj * (0.35 + 0.1 * i)
                pita(m, np.stack([q, q + ds * 0.06]), np.tile(mk, (2, 1)), np.array([0.0008, 0.0002]), cb * 1.12, 0, 0.7, 2, 3)
        else:
            pita(m, np.stack([top, top + ar * pj * 0.5, top + ar * (pj + 0.03)]), np.tile(sp, (3, 1)), np.array([0.0075, 0.0125, 0.0035]), cb * 1.08, 0, 0.3, 2, 2)


def anak_daun(m, p, ar, atas, pj, lb, C, lod, g):
    """Satu anak daun kedelai: bulat telur, ujung runcing, tulang menyirip (digambar di shader)."""
    ar = nz(ar); sm = nz(np.cross(atas, ar)); up = np.cross(ar, sm)
    if lod == 0:
        t = np.linspace(0, 1, 6)
        P = p + ar * (t * pj)[:, None] - up * (0.16 * pj * t ** 2)[:, None]
        w = lb * np.sin(np.pi * np.clip(t, 0, 1) ** 0.72) ** 0.85 * (1 - 0.25 * t)
        w[0], w[-1] = lb * 0.10, lb * 0.02
        pita(m, P, np.tile(sm, (6, 1)), w, C, 0.22, 1.0, 3, 1, 0.05 * lb * np.sin(t * 9 + g.random() * 6))
    else:
        V = np.stack([p, p + ar * pj * 0.42 - sm * lb + up * lb * 0.2, p + ar * pj - up * pj * 0.16, p + ar * pj * 0.42 + sm * lb + up * lb * 0.2, p + ar * pj * 0.45])
        F = [[0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0]]
        U = np.array([[0.5, 0], [0, 0.42], [0.5, 1], [1, 0.42], [0.5, 0.45]])
        N = np.stack([up, up - sm * 0.2, up + ar * 0.2, up + sm * 0.2, up])
        m.tambah(V, -N if np.dot(np.cross(V[4] - V[0], V[1] - V[0]), up) < 0 and False else N, F, U, 1, 1.0, C)


def kedelai(m, g, lod):
    cb = warna("6d7a3c")
    for b in range(2):                                        # dua tanaman per rumpun, 12 cm berjarak di baris
        z0 = (b - 0.5) * 0.12 + g.uniform(-0.02, 0.02)
        x0 = g.uniform(-0.02, 0.02)
        n = 9
        y = np.linspace(0, 0.93, n)
        gy = np.cumsum(g.normal(0, 0.008, (n, 2)), 0)
        P = np.stack([x0 + gy[:, 0], y, z0 + gy[:, 1]], -1)
        if lod < 2:
            tabung(m, P if lod == 0 else P[::2], np.linspace(0.0042, 0.0016, n if lod == 0 else 5), (6, 3)[lod], cb)
        nd = (14, 14, 10)[lod]
        for i in range(nd):
            ti = 0.12 + 0.88 * (i + g.random() * 0.5) / nd
            q = np.array([np.interp(ti * 0.93, y, P[:, k]) for k in range(3)])
            a = i * 2.6 + b * 1.3 + g.uniform(-0.5, 0.5)
            pt = g.uniform(0.14, 0.24) * (1.15 - 0.55 * ti)
            e = g.uniform(0.55, 0.95)
            ar = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)])
            u = q + ar * pt
            if lod < 2:
                pt_ = np.stack([q, q + ar * pt * 0.55 - [0, 0.006, 0], u])
                if lod == 0:
                    tabung(m, pt_, np.array([0.0019, 0.0014, 0.0012]), 4, cb * 1.1)
            C = (warna("3f6a2a") * (1 - ti) + warna("5a8a37") * ti) * g.uniform(0.85, 1.15)
            hd = np.array([math.cos(a), g.uniform(-0.75, 0.10), math.sin(a)])
            at = nz(np.array([g.uniform(-0.45, 0.45) + 0.20 * math.cos(a), 1, g.uniform(-0.45, 0.45) + 0.20 * math.sin(a)]))
            pj = g.uniform(0.095, 0.135) * (1.1 - 0.35 * abs(ti - 0.6))
            if lod == 2:
                pj *= 2.0
                anak_daun(m, u - nz(hd) * pj * 0.4, hd, at, pj * 1.05, pj * 0.55, C, 1, g)
                continue
            for da, sk, geser in ((0, 1.0, 0.030), (1.25, 0.88, 0.0), (-1.25, 0.88, 0.0)):
                c, s_ = math.cos(da), math.sin(da)
                h2 = np.array([hd[0] * c - hd[2] * s_, hd[1] - 0.05 * abs(da), hd[0] * s_ + hd[2] * c])
                anak_daun(m, u + nz(hd) * geser, h2, nz(at + g.normal(0, 0.12, 3)), pj * sk, pj * sk * 0.36, C * g.uniform(0.93, 1.07), lod, g)
            if lod == 0 and 0.15 < ti < 0.85:
                for k in range(int(g.integers(2, 4))):
                    a2 = a + g.uniform(-1, 1)
                    d_ = nz(np.array([math.cos(a2) * 0.7, g.uniform(-0.9, 0.1), math.sin(a2) * 0.7]))
                    t = np.linspace(0, 1, 7)
                    pp = q + d_ * (t * 0.048)[:, None] + np.array([0, 0.008, 0]) * np.sin(t * np.pi)[:, None]
                    tabung(m, pp, 0.0042 * np.sin(np.clip(t * 0.96 + 0.03, 0, 1) * np.pi) ** 0.5 * (1 + 0.18 * np.cos(t * 6.28 * 3)), 5, warna("7d8c48") * g.uniform(0.9, 1.1), 2, 0.3)


def sorgum(m, g, lod):
    a0 = g.random() * 6.28
    n = (9, 5, 2)[lod]
    t = np.linspace(0, 1, n)
    P = np.stack([0.01 * t * math.cos(a0), t * 0.80, 0.01 * t * math.sin(a0)], -1)
    cs = warna("7f9450")
    if lod < 2:
        tabung(m, P, np.linspace(0.0085, 0.0045, n), (7, 4)[lod], cs * (0.8 + 0.3 * t[:, None]))
    else:
        pita(m, P, np.tile([1, 0, 0], (n, 1)), 0.010, cs, 0, 0, 2, 0)
    for i in range((9, 8, 6)[lod]):
        ti = 0.10 + 0.66 * i / (8, 7, 5)[lod]
        ns = (12, 6, 4)[lod]
        a = a0 + math.pi * (i % 2) + g.uniform(-0.35, 0.35)
        q = np.array([0, ti * 1.0, 0])
        L, sm, t2 = lengkung(q, a, g.uniform(0.95, 1.2), g.uniform(0.36, 0.50) * (1.1 - 0.45 * ti), ns, g.uniform(1.6, 2.4), g.uniform(-0.3, 0.3))
        lb = 0.026 * np.clip(0.55 + 2.2 * t2, 0, 1) * np.clip(1 - t2 ** 2.4, 0.02, 1)
        C = warna("4b7430") * g.uniform(0.85, 1.12) * (1 + 0.25 * t2[:, None] * np.array([1.0, 0.5, 0.1]))
        pita(m, L, sm, lb, C, 0.28 if lod < 2 else 0, 1.0, (5, 3, 2)[lod], 1, 0.004 * np.sin(t2 * 17 + g.random() * 6) if lod == 0 else None)
    # malai
    pm = 0.185
    cm = warna("8e4526")
    top = P[-1]
    if lod < 2:
        tabung(m, np.stack([top, top + [0, 0.03, 0], top + [0, pm * 0.8, 0]]), np.array([0.0045, 0.003, 0.001]), 4, cs)
    if lod == 0:
        for i in range(230):
            y = (i + g.random()) / 230
            r = 0.031 * math.sin(math.pi * min(1, y * 0.80 + 0.13)) ** 0.8
            a = i * 2.39996
            d_ = np.array([math.cos(a), 0.55, math.sin(a)])
            biji(m, top + [r * math.cos(a) * 0.86, 0.022 + y * pm, r * math.sin(a) * 0.86], d_, 0.0095, 0.0040, cm * g.uniform(0.65, 1.35), 4)
        for i in range(12):                                    # cabang malai yang terlihat di sela biji
            a, y = i * 2.4, i / 12 * 0.8
            q = top + [0, y * pm, 0]
            pita(m, np.stack([q, q + [0.026 * math.cos(a), 0.035, 0.026 * math.sin(a)]]), np.tile([-math.sin(a), 0, math.cos(a)], (2, 1)), 0.0012, cs, 0, 0.2, 2, 3)
    else:
        y = np.linspace(0, 1, 7 if lod == 1 else 4)
        r = 0.034 * np.sin(np.pi * np.clip(y * 0.82 + 0.10, 0, 1)) ** 0.8
        if lod == 1:
            tabung(m, top + np.stack([0 * y, 0.015 + y * pm, 0 * y], -1), r, 7, cm * (0.85 + 0.3 * np.random.default_rng(3).random((len(y), 1))), 2, 0.05)
        else:
            pita(m, top + np.stack([0 * y, 0.015 + y * pm, 0 * y], -1), np.tile([math.cos(a0), 0, math.sin(a0)], (4, 1)), r, cm, 0, 0.05, 2, 2)


def pakis(m, g, lod):
    """Pakis hutan: pelepah melengkung dengan anak daun berpasangan; beberapa pelepah tua kecokelatan rebah di pangkal. Tinggi 1 = 0,75 m."""
    n = (11, 9, 7)[lod]
    for i in range(n):
        tua = i >= n - 2 and lod < 2
        a = i * 2.39996 + g.uniform(-0.3, 0.3)
        pj = g.uniform(0.95, 1.30) * (0.8 if tua else 1.0)
        ns = (18, 11, 5)[lod]
        P, sm, t = lengkung(np.array([0.02 * math.cos(a), 0.0, 0.02 * math.sin(a)]), a, 0.30 if tua else g.uniform(1.05, 1.35), pj, ns, 0.5 if tua else g.uniform(1.5, 2.1))
        P[:, 1] = np.maximum(P[:, 1], 0.02)
        C = (warna("6a5226") if tua else warna("33591c") * (1 - t[:, None]) + warna("5c8a2e") * t[:, None]) * g.uniform(0.85, 1.15)
        pr = 0.26 * np.sin(np.pi * np.clip(t * 0.93 + 0.07, 0, 1) ** 0.62) ** 0.9 * (1 - 0.35 * t)
        if lod == 2:
            pita(m, P, sm, pr * 0.62, C, 0.12, 1.0, 2)
            continue
        tabung(m, P[:: 2 if lod == 0 else 5], 0.0050 if lod == 0 else 0.006, 3, warna("5a4a22"), 0, 0.1)
        T_ = nz(np.gradient(P, axis=0)); Sg = nz(sm - T_ * (sm * T_).sum(-1, keepdims=True)); N_ = np.cross(Sg, T_)
        for j in range(1, ns):
            for sg in (-1, 1):
                L = pr[j]
                ar = nz(Sg[j] * sg + T_[j] * (0.35 + 0.5 * t[j]) - N_[j] * 0.18)
                q = P[j]
                if lod == 0:                                   # anak daun bergerigi: 5 titik, tepi bergigi
                    k = np.linspace(0, 1, 5)
                    w = 0.034 * (1 - k ** 1.6) * (1 + 0.28 * np.array([0, 1, -1, 1, 0]))
                    pita(m, q + ar * (k * L)[:, None] - N_[j] * (0.10 * L * k ** 2)[:, None], np.tile(T_[j], (5, 1)), w, C[j] if C.ndim == 2 else C, 0.15, 1.0, 2)
                else:
                    V = np.stack([q - T_[j] * 0.030, q + ar * L, q + T_[j] * 0.030])
                    m.tambah(V, np.tile(N_[j], (3, 1)), [[0, 1, 2]], np.array([[0, 0], [0.5, 1], [1, 0]]), 1, 1.0, C[j] if C.ndim == 2 else C)


def objek(n, d, mt, nrm=False):
    me = bpy.data.meshes.new(n)
    F = d["F"].astype(np.int32)
    me.vertices.add(len(d["V"])); me.vertices.foreach_set("co", bl(d["V"]).astype(np.float32).ravel())
    me.loops.add(len(F) * 3); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(len(F), dtype=np.int32) * 3)
    me.polygons.foreach_set("loop_total", np.full(len(F), 3, np.int32))
    for k, u in (("UV", d["U"]), ("UV2", d["U2"])):
        l = me.uv_layers.new(name=k); q = u[F.ravel()].copy(); q[:, 1] = 1 - q[:, 1]
        l.data.foreach_set("uv", q.astype(np.float32).ravel())
    a = me.color_attributes.new("Warna", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.concatenate([d["C"], np.ones((len(d["C"]), 1))], 1).astype(np.float32).ravel())
    if nrm:
        a = me.color_attributes.new("Nrm", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.concatenate([d["N"] * 0.5 + 0.5, np.ones((len(d["N"]), 1))], 1).astype(np.float32).ravel())
        a = me.color_attributes.new("Bag", "FLOAT_COLOR", "POINT")
        a.data.foreach_set("color", np.stack([(d["U2"][:, 1] == 2) | (d["U2"][:, 1] == 3), d["U2"][:, 1] == 0, d["V"][:, 1], np.ones(len(d["V"]))], 1).astype(np.float32).ravel())
    me.update()
    me.normals_split_custom_set_from_vertices(bl(d["N"]).astype(np.float32))
    o = bpy.data.objects.new(n, me); S.collection.objects.link(o); me.materials.append(mt)
    return o


JENIS = {"Gandum": (gandum, 3, 0.95), "Kedelai": (kedelai, 3, 0.92), "Sorgum": (sorgum, 3, 1.35), "Pakis": (pakis, 2, 0.75)}
mt = bpy.data.materials.new("M_Palawija")
semua = []
for nm, (f, rg, _) in JENIS.items():
    for r in range(rg):
        for l in range(3):
            m = M(); f(m, np.random.default_rng(40 + r), l); d = m.d()
            o = objek(f"SM_{nm}_{r}_LOD{l}", d, mt); semua.append(o)
            if r == 0:
                print(o.name, "segitiga", len(d["F"]), "tinggi", round(float(d["V"][:, 1].max()), 2))
bpy.ops.export_scene.gltf(filepath=os.path.join(KELUAR, "Palawija.glb"), export_format="GLB", export_yup=True, export_normals=True, export_tangents=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_materials="EXPORT")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(KELUAR, "Palawija.blend"), compress=True)

# ---- kartu: samping (2 m x tinggi 1,04) di separuh atas, tampak atas (2 m x lebar baris) di separuh bawah
for o in semua:
    o.hide_render = True
mb = bpy.data.materials.new("bakar"); mb.use_nodes = True
nt = mb.node_tree; nt.nodes.clear()
em, out, vc = [nt.nodes.new(t) for t in ("ShaderNodeEmission", "ShaderNodeOutputMaterial", "ShaderNodeVertexColor")]
nt.links.new(em.outputs[0], out.inputs[0]); nt.links.new(vc.outputs[0], em.inputs[0])
S.render.engine = "CYCLES"; S.cycles.samples = 16; S.cycles.pixel_filter_type = "BOX"; S.render.film_transparent = True
S.view_settings.view_transform = "Raw"; S.render.image_settings.color_mode, S.render.image_settings.color_depth = "RGBA", "16"
cam = bpy.data.objects.new("K", bpy.data.cameras.new("K")); cam.data.type = "ORTHO"; S.collection.objects.link(cam); S.camera = cam
s8 = lambda z: (np.clip(z, 0, 1) * 255 + 0.5).astype(np.uint8)
KARTU = [a[8:] for a in sys.argv if a.startswith("--kartu=")]      # membatasi jenis kartu yang dibakar
for nm, (f, rg, tg) in JENIS.items():
    if nm == "Pakis" or (KARTU and nm not in KARTU):
        continue
    g = np.random.default_rng(77)
    lb = 0.6 if nm == "Gandum" else 0.76
    m = M()
    pj = 0.10 if nm == "Gandum" else 0.25
    n = int(2 / pj)
    for i in range(n):
        for b in range(4 if nm == "Gandum" else 1):
            dd = np.random.default_rng(100 + i * 7 + b)
            z = (i + 0.5) * pj + g.uniform(-0.03, 0.03)
            x = (b - 1.5) * 0.15 + g.uniform(-0.05, 0.05) if nm == "Gandum" else g.uniform(-0.03, 0.03)
            w = M(); f(w, dd, 1 if nm != "Kedelai" else 1); q = w.d()
            s_ = g.uniform(0.92, 1.0)
            c, s2 = math.cos(a := g.random() * 6.28), math.sin(a)
            R = np.array([[c, 0, s2], [0, 1, 0], [-s2, 0, c]])
            for k in (-2, 0, 2):
                m.tambah((q["V"] * [tg, tg * s_, tg]) @ R.T + [x, 0, z + k], q["N"] @ R.T, q["F"], q["U"], 0, 0, q["C"]); m.u2[-1] = q["U2"]
    br = objek("baris", m.d(), mb, True)
    A, N, B = [], [], []
    for pandang in ("samping", "atas"):
        lay = {"Warna": A, "Nrm": N, "Bag": B}
        S.render.resolution_x, S.render.resolution_y = 1024, 512
        cam.data.ortho_scale = 2.0
        tinggi = tg * 1.04 if pandang == "samping" else lb
        S.render.pixel_aspect_x, S.render.pixel_aspect_y = 1, 1
        # ortho_scale mengikuti sisi terpanjang; regangkan tegak lewat pixel aspect
        S.render.resolution_y = int(round(1024 * tinggi / 2.0))
        if pandang == "samping":                               # melihat ke -x (dari +x): z dunia Godot ke kanan
            cam.matrix_world = __import__("mathutils").Matrix(((0, 0, 1, 20), (-1, 0, 0, -1.0), (0, 1, 0, tinggi / 2), (0, 0, 0, 1)))
        else:
            cam.matrix_world = __import__("mathutils").Matrix(((0, 1, 0, 0), (-1, 0, 0, -1.0), (0, 0, 1, 20), (0, 0, 0, 1)))
        for k, L in lay.items():
            vc.layer_name = k
            S.render.filepath = os.path.join(KELUAR, f"_r{os.getpid()}.png"); bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(S.render.filepath); im.colorspace_settings.name = "Non-Color"
            a = np.array(im.pixels[:], np.float32).reshape(S.render.resolution_y, 1024, 4)[::-1]
            bpy.data.images.remove(im)
            al = a[..., 3]; ix = ndi.distance_transform_edt(al < 0.5, return_distances=False, return_indices=True)
            c = (a[..., :3] / np.maximum(al, 0.02)[..., None])[tuple(ix)]
            q = np.dstack([c, al])
            L.append(np.stack([np.asarray(Image.fromarray(q[..., j]).resize((1024, 512), Image.BICUBIC)) for j in range(4)], -1))
    A, N, B = np.concatenate(A), np.concatenate(N), np.concatenate(B)
    c = np.clip(A[..., :3], 0, 1); srgb = np.where(c < 0.0031, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
    Image.fromarray(np.dstack([s8(srgb), s8(A[..., 3])])).save(os.path.join(KELUAR, f"T_{nm}_Baris_Warna.webp"), quality=92, exact=True)
    Image.fromarray(np.dstack([s8(N[..., :3]), s8(B[..., 0])])).save(os.path.join(KELUAR, f"T_{nm}_Baris_Normal.webp"), quality=92, exact=True)
    Image.fromarray(np.where(A[..., 3:] > 0.45, s8(srgb), 235).astype(np.uint8)).save(os.path.join(KELUAR, f"lihat_{nm}.jpg"))
    bpy.data.objects.remove(br)
