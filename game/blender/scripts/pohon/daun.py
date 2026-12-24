"""Gambar helai daun, jarum, dan bunga tiap jenis pohon: garis tepi, tulang daun bertingkat, sel antar tulang, bercak, dan lubang serangga.

python -I daun.py <folder keluaran> <jenis> [jenis ...]     menulis <jenis>_warna.png, <jenis>_rinci.png (2048 x 1024), dan <jenis>_daun.json

warna: RGB warna muka atas, A garis tepi.  rinci: RG normal (tanjakan gambar, +x kanan, +y ke ujung daun), B tembus cahaya (tulang daun gelap), A rongga.
Satuan gambar: panjang helai = 1, pangkal helai di (0, 0), ujung di (0, 1), tangkai ke y negatif.
Bentuk tiap jenis mengikuti uraian botani di docs/app/acuan-pohon.md.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd

W, H, SS = 2048, 1024, 2


def spl(P, n=14, tertutup=False):
    """Kurva Catmull-Rom lewat titik-titik P."""
    P = np.asarray(P, float)
    Q = np.vstack([P[-1:], P, P[:2]]) if tertutup else np.vstack([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]])
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not tertutup:
        out.append(P[-1:])
    return np.vstack(out)


def tepi(w, gigi=None, n=900, ujung=0.0, miring=0.0):
    """Garis tepi helai sederhana. w(v) = setengah lebar. gigi = (jumlah, dalam, condong ke ujung, ganda). miring = pangkal tidak sama kiri dan kanan."""
    sisi = []
    for s in (1, -1):
        v0 = miring if s < 0 else 0.0
        v = np.linspace(0, 1, n)
        x = np.maximum(w(np.clip((v - v0) / (1 - v0), 0, 1)), 0)
        y = v.copy()
        if gigi:
            m, d, c, ganda = gigi
            f = v * m
            r = f - np.floor(f)
            g = np.where(r < 0.82, r / 0.82, (1 - r) / 0.18)
            if ganda:
                r2 = f * 3 - np.floor(f * 3)
                g = g * 0.72 + 0.38 * np.where(r2 < 0.8, r2 / 0.8, (1 - r2) / 0.2)
            am = d * np.clip(v / 0.12, 0, 1) * np.clip((1 - v) / 0.10, 0, 1) * np.clip(x / 0.05, 0, 1)
            x = x + g * am
            y = y + g * am * c
        sisi.append(np.stack([s * x, y], 1))
    return np.vstack([sisi[0], sisi[1][::-1]])


def lebar_titik(P):
    """w(v) dari setengah garis tepi (x, y), untuk panjang tulang samping."""
    Q = spl(P, 12)
    return lambda v: np.array([np.max(np.where(np.abs(Q[:, 1] - a) < 0.03, Q[:, 0], 0)) for a in np.atleast_1d(v)])


def tepi_titik(P, gigi, rng, miring=0.0):
    """Garis tepi dari setengah kurva P, bergigi `gigi` = (jumlah, dalam, condong) sepanjang garisnya."""
    sisi = []
    for s in (1, -1):
        Q = np.array(P, float) * [rng.uniform(0.96, 1.04), 1]
        Q[1:-2, 1] += miring * s * np.clip(1 - Q[1:-2, 1] / 0.4, 0, 1)
        Q = spl(Q, 90)
        l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        l /= l[-1]
        T = np.gradient(Q, axis=0)
        T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
        m, d, c = gigi
        r = l * m - np.floor(l * m)
        g = np.where(r < 0.8, r / 0.8, (1 - r) / 0.2) * d * np.clip((l - 0.10) / 0.12, 0, 1) * np.clip((1 - l) / 0.10, 0, 1)
        Q = Q + np.stack([T[:, 1], -T[:, 0]], 1) * g[:, None] + T * (g * c)[:, None]
        sisi.append(Q * [s, 1])
    return np.vstack([sisi[0], sisi[1][::-1]])


def lancip(lebar, puncak, a=1.0, b=1.0, ekor=0.0):
    """Setengah lebar: naik ke puncak lalu mengecil; a kebulatan pangkal, b kebulatan ujung, ekor = ujung meruncing panjang."""
    def f(v):
        k = np.where(v < puncak, np.sin(np.pi / 2 * np.clip(v / puncak, 0, 1)) ** a, np.cos(np.pi / 2 * np.clip((v - puncak) / (1 - puncak), 0, 1)) ** b)
        if ekor:
            k = k * (1 - ekor * np.exp(-((v - 0.90) / 0.09) ** 2))
        return lebar * k
    return f


def cekung(P):
    """Poligon dari daftar (x, y, runcing): antara titik dibuat lengkung cekung, runcing 1 = ujung tajam."""
    out = []
    for i in range(len(P) - 1):
        a, b = np.array(P[i][:2]), np.array(P[i + 1][:2])
        ra, rb = P[i][2], P[i + 1][2]
        m = (a + b) / 2
        t = np.linspace(0, 1, 16, endpoint=False)[:, None]
        nrm = np.array([-(b - a)[1], (b - a)[0]])
        k = m + nrm * (0.075 if ra != rb else 0.05)
        out.append((1 - t) ** 2 * a + 2 * t * (1 - t) * k + t ** 2 * b)
    return np.vstack(out + [np.array(P[-1][:2])[None]])


class Daun:
    """Satu helai: poligon tepi, daftar tulang (garis, tebal pangkal, tebal ujung, tingkat) dalam satuan panjang helai."""

    def __init__(s, P, T, tangkai=0.16, ttebal=0.014):
        s.P, s.T, s.tangkai, s.ttebal = P, T, tangkai, ttebal


def tulang_sirip(w, n, sudut, naik=0.35, v0=0.03, v1=0.93, ke=0.96, r0=0.012, selang=0.0):
    """Tulang utama dan n pasang tulang samping bersudut `sudut` (derajat dari tulang utama), melengkung naik."""
    T = [(np.stack([np.zeros(30), np.linspace(-0.01, 0.985, 30)], 1), r0, 0.0022, 0)]
    for i in range(n):
        for s in (1, -1):
            v = v0 + (v1 - v0) * ((i + (selang if s < 0 else 0.0)) / n) ** 1.04
            a = math.radians(sudut * (1 - 0.22 * i / n))
            p, J = np.array([0.0, v]), []
            for _ in range(26):
                J.append(p.copy())
                x = abs(p[0])
                if x > ke * float(w(np.array([min(max(p[1], 0), 1)]))[0]) and len(J) > 2:
                    break
                p = p + 0.026 * np.array([s * math.sin(a), math.cos(a)])
                a -= naik * 0.055
            if len(J) > 2:
                T.append((np.array(J), r0 * 0.42, 0.0014, 1))
    return T


# ---------- bentuk tiap jenis ----------
def ek(rng):
    j = lambda k=0.02: rng.normal(0, k)
    n = 3
    V = [0.19, 0.41, 0.63]
    X = [0.20, 0.30, 0.28]
    sisi = []
    T = [(np.stack([0.006 * np.sin(np.linspace(0, 5, 30)), np.linspace(-0.01, 0.95, 30)], 1), 0.013, 0.003, 0)]
    for s in (1, -1):
        P = [(0.012, 0.0), (0.030, 0.07)]
        for i in range(n):
            v, x = V[i] + j(0.015) + (0.03 if s < 0 else 0), X[i] * (1 + j(0.07))
            y = v + 0.07 + 0.12 * x / 0.3 + j(0.01)
            lb = (0.052 + 0.010 * i) * rng.uniform(0.9, 1.15)
            d = np.array([x, y - v])
            d = d / np.linalg.norm(d)
            q = np.array([-d[1], d[0]])
            u = np.array([x, y])
            P += [tuple(u - d * 0.075 - q * lb * 0.92), tuple(u - d * 0.012 - q * lb * 0.75), tuple(u), tuple(u - d * 0.012 + q * lb * 0.75), tuple(u - d * 0.075 + q * lb * 0.88)]
            if i < n - 1:
                c = (V[i] + V[i + 1]) / 2 + 0.075
                P.append((0.080 + 0.030 * i + abs(j(0.018)), c + j(0.008)))
            T.append((spl([(0, v), (x * 0.45 * 1.0, v + (y - v) * 0.36), (x * 0.95, y - 0.008)], 10) * [s, 1], 0.0062, 0.0016, 1))
            m = np.array([x * 0.5, v + (y - v) * 0.42])
            for k in (-1, 1):
                T.append((np.array([m, m + (d + q * 0.7 * k) * 0.055 * (1 + x)]) * [s, 1], 0.0028, 0.0012, 1))
        P += [(0.100, 0.875), (0.105, 0.935), (0.065, 0.985)]
        sisi.append(np.array(P) * [s, 1])
    Q = np.vstack([sisi[0], [[0.0, 1.0]], sisi[1][::-1]])
    return Daun(spl(Q, 10, True), T, 0.10)


def maple(rng):
    j = lambda k=0.012: rng.normal(0, k)
    G = [(0.0, 0.045, 0), (0.06, -0.012, 0), (0.17, -0.030, 0), (0.40, -0.035, 1), (0.345, 0.065, 0), (0.435, 0.115, 1), (0.325, 0.185, 0), (0.505, 0.300, 1), (0.465, 0.365, 0), (0.625, 0.545, 1), (0.475, 0.520, 0),
         (0.475, 0.650, 1), (0.360, 0.560, 0), (0.155, 0.455, 0), (0.150, 0.590, 0), (0.300, 0.735, 1), (0.185, 0.735, 0), (0.205, 0.850, 1), (0.085, 0.850, 0), (0.0, 1.0, 1)]
    sisi = []
    for s in (1, -1):
        Q = [(x + (j() if x > 0.02 else 0), y + (j() if 0.02 < x else 0), r) for x, y, r in G]
        sisi.append(cekung(Q) * [s, 1])
    T = [(np.stack([np.zeros(20), np.linspace(-0.01, 0.985, 20)], 1), 0.010, 0.002, 0)]
    for s in (1, -1):
        for U, r in (((0, 0.03), (0.30, 0.300), (0.615, 0.540)), 0.0085), (((0, 0.03), (0.20, 0.010), (0.39, -0.030)), 0.0060):
            T.append((spl(U, 10) * [s, 1], r, 0.0018, 0))
        for a, b in (((0.0, 0.42), (0.29, 0.725)), ((0.0, 0.62), (0.195, 0.845)), ((0.0, 0.26), (0.14, 0.46)), ((0.22, 0.225), (0.495, 0.300)), ((0.36, 0.35), (0.47, 0.640)), ((0.20, 0.205), (0.34, 0.50)), ((0.17, 0.018), (0.425, 0.112)),
                     ((0.0, 0.76), (0.085, 0.86)), ((0.12, 0.13), (0.32, 0.19))):
            T.append((np.array([a, (np.array(a) + b) / 2 + [0.012, 0.004], b]) * [s, 1], 0.0040, 0.0012, 1))
    return Daun(np.vstack([sisi[0], sisi[1][::-1]]), T, 0.42, 0.010)


def sederhana(w, n, sudut, gigi=None, naik=0.35, miring=0.0, tangkai=0.16, ke=0.96, selang=0.3, r0=0.012, tiga=False, v0=0.03, titik=None):
    if titik:
        w = lebar_titik(titik)

    def f(rng):
        k, g = rng.uniform(0.93, 1.07), None
        ww = lambda v: w(v) * k
        if gigi:
            g = (gigi[0] * rng.uniform(0.94, 1.06), *gigi[1:])
        T = tulang_sirip(ww, n, sudut * rng.uniform(0.96, 1.04), naik, v0, ke=ke, r0=r0, selang=selang)
        if tiga:                                                # tiga tulang dari pangkal
            for s in (1, -1):
                a = float(ww(np.array([0.55]))[0])
                T.append((spl([(0, 0.012), (a * 0.62, 0.24), (a * 0.78, 0.56)], 10) * [s, 1], r0 * 0.7, 0.0015, 0))
        P = tepi_titik(titik, gigi, rng, miring) if titik else tepi(ww, g, miring=miring)
        b = rng.normal(0, 0.05)                                 # helai sedikit melengkung ke samping
        belok = lambda Q: Q + np.stack([b * Q[:, 1] * np.abs(Q[:, 1]), 0 * Q[:, 1]], 1)
        return Daun(belok(P), [(belok(J), a, c, d) for J, a, c, d in T], tangkai)
    return f


def jantung(lebar, puncak, pangkal, ujung):
    """Helai jantung atau segitiga: pangkal melebar cepat."""
    return lambda v: lebar * np.clip(v / pangkal, 0, 1) ** 0.5 * np.where(v < puncak, 1.0 - 0.12 * ((puncak - v) / puncak) ** 2, np.clip((1 - v) / (1 - puncak), 0, 1) ** ujung)


HELAI = {
    "oak": ek, "maple": maple,
    "elm": sederhana(lancip(0.235, 0.46, 0.62, 0.92, 0.35), 15, 50, (17, 0.030, 1.2, True), 0.22, 0.055, 0.07, 0.99),
    "poplar": sederhana(None, 6, 56, (34, 0.011, 0.4), 0.8, 0.0, 0.62, 0.9, tiga=True, titik=[(0, 0), (0.16, 0.0), (0.34, 0.05), (0.47, 0.14), (0.50, 0.21), (0.44, 0.32), (0.33, 0.48), (0.21, 0.65), (0.10, 0.82), (0.03, 0.94), (0, 1)]),
    "birch": sederhana(lancip(0.30, 0.33, 0.55, 1.05, 0.25), 8, 48, (12, 0.034, 1.0, True), 0.18, 0.0, 0.26, 0.99),
    "aspen": sederhana(None, 5, 56, (38, 0.009, 0.2), 1.0, 0.0, 0.80, 0.86, tiga=True, titik=[(0, 0), (0.14, -0.005), (0.30, 0.05), (0.42, 0.18), (0.475, 0.36), (0.45, 0.54), (0.36, 0.70), (0.22, 0.83), (0.10, 0.91), (0.03, 0.97), (0, 1)]),
    "beech": sederhana(lancip(0.255, 0.46, 0.72, 0.85), 12, 46, (12, 0.014, 1.5, False), 0.05, 0.0, 0.06, 1.0, 0.45),
    "basswood": sederhana(None, 7, 54, (32, 0.017, 0.8), 0.45, 0.025, 0.30, 0.96, tiga=True, titik=[(0, 0), (0.08, -0.055), (0.20, -0.07), (0.33, -0.01), (0.42, 0.12), (0.445, 0.28), (0.41, 0.45), (0.32, 0.62), (0.20, 0.76), (0.09, 0.87), (0.03, 0.95), (0, 1)]),
    "chestnut": sederhana(lancip(0.140, 0.46, 0.85, 1.0), 19, 52, (19, 0.030, 0.9, False), 0.12, 0.0, 0.07, 1.0, 0.4),
    "willow": sederhana(lancip(0.056, 0.34, 0.8, 1.25), 16, 48, (50, 0.0022, 1.0, False), 0.9, 0.0, 0.07, 0.9, r0=0.0075),
    "ceri": sederhana(lancip(0.22, 0.45, 0.7, 0.95, 0.4), 9, 50, (34, 0.012, 1.0, False), 0.8, 0.0, 0.18, 0.9),
    # anak daun
    "ash": sederhana(lancip(0.150, 0.40, 0.75, 0.95, 0.2), 9, 58, (13, 0.004, 0.6, False), 0.75, 0.02, 0.05, 0.9),
    "walnut": sederhana(lancip(0.140, 0.28, 0.5, 1.25, 0.2), 12, 60, (30, 0.007, 0.9, False), 0.8, 0.04, 0.01, 0.92),
    "hickory": sederhana(lancip(0.215, 0.60, 0.95, 0.75, 0.3), 14, 50, (34, 0.009, 0.9, False), 0.35, 0.0, 0.01, 0.96),
    "blacklocust": sederhana(lancip(0.235, 0.50, 0.55, 0.50), 7, 52, None, 0.8, 0.0, 0.06, 0.85),
    "honeylocust": sederhana(lancip(0.165, 0.45, 0.45, 0.42), 7, 52, (16, 0.003, 0.3, False), 0.7, 0.05, 0.02, 0.85),
}

# jenis: jumlah sel mendatar, panjang benda (m), lebar sel (m), warna atas sRGB, warna bawah, kilap, tembus, dan susunan
SEL = {
    "oak": dict(n=3, L=0.150, atas=(70, 92, 42), bawah=(134, 150, 118), kilap=0.42), "maple": dict(n=2, L=0.105, atas=(74, 104, 40), bawah=(124, 146, 94), kilap=0.46),
    "elm": dict(n=4, L=0.105, atas=(66, 92, 38), bawah=(110, 132, 80), kilap=0.52), "poplar": dict(n=2, L=0.062, atas=(80, 112, 40), bawah=(124, 146, 84), kilap=0.36),
    "birch": dict(n=4, L=0.075, atas=(82, 110, 42), bawah=(126, 146, 88), kilap=0.46), "aspen": dict(n=2, L=0.052, atas=(84, 116, 52), bawah=(140, 158, 116), kilap=0.38),
    "beech": dict(n=4, L=0.100, atas=(64, 94, 38), bawah=(116, 138, 80), kilap=0.36), "basswood": dict(n=2, L=0.135, atas=(72, 102, 40), bawah=(126, 146, 96), kilap=0.50),
    "chestnut": dict(n=4, L=0.185, atas=(78, 104, 38), bawah=(120, 140, 78), kilap=0.38), "willow": dict(n=8, L=0.115, atas=(98, 122, 54), bawah=(150, 164, 126), kilap=0.40),
    "bunga": dict(n=2, L=0.045, atas=(232, 190, 204), bawah=(238, 206, 216), kilap=0.60),
    "ash": dict(n=2, L=0.27, atas=(74, 102, 40), bawah=(136, 154, 114), kilap=0.44), "walnut": dict(n=4, L=0.42, atas=(86, 112, 40), bawah=(122, 142, 82), kilap=0.48),
    "hickory": dict(n=2, L=0.30, atas=(78, 106, 36), bawah=(118, 140, 78), kilap=0.44), "blacklocust": dict(n=4, L=0.24, atas=(76, 104, 60), bawah=(124, 144, 104), kilap=0.50),
    "honeylocust": dict(n=4, L=0.17, atas=(92, 122, 42), bawah=(128, 150, 82), kilap=0.42),
    "pine": dict(n=4, L=0.150, atas=(84, 108, 58), bawah=(96, 118, 72), kilap=0.44), "fir": dict(n=4, L=0.095, atas=(60, 88, 52), bawah=(128, 150, 136), kilap=0.36),
    "hemlock": dict(n=4, L=0.075, atas=(66, 94, 52), bawah=(126, 148, 132), kilap=0.40), "arborvitae": dict(n=4, L=0.110, atas=(78, 100, 44), bawah=(96, 118, 66), kilap=0.46),
    "redcedar": dict(n=4, L=0.100, atas=(76, 96, 58), bawah=(88, 108, 72), kilap=0.52),
}


class Kanvas:
    """Satu sel gambar pada resolusi SS kali; semua gambar memakai satuan meter, titik (0, 0) di tengah bawah."""

    def __init__(s, w, h, lebar, tinggi, y0, rng):
        s.w, s.h, s.k, s.y0, s.rng = w * SS, h * SS, w * SS / lebar, y0, rng
        s.c = np.zeros((s.h, s.w, 3), np.float32)
        s.a, s.t, s.o = (np.zeros((s.h, s.w), np.float32) for _ in range(3))
        s.o += 1
        s.n = np.zeros((s.h, s.w, 2), np.float32)

    def px(s, P):
        P = np.asarray(P, float)
        return np.stack([P[..., 0] * s.k + s.w / 2, s.h - (P[..., 1] - s.y0) * s.k], -1)

    def derau(s, sk, h, w):
        z = s.rng.random((max(2, int(h / sk) + 2), max(2, int(w / sk) + 2))).astype(np.float32)
        return np.asarray(Image.fromarray(z).resize((w, h), Image.BICUBIC))

    def helai(s, d, p, arah, L, warna, terang=1.0, bayang=0.35, muda=0.0, cacat=1.0, miring=None, rona=1.0):
        """Tempel satu helai: pangkal p (m), arah (radian, pi/2 = ke atas), panjang L (m)."""
        ca, sa = math.cos(arah - math.pi / 2), math.sin(arah - math.pi / 2)
        M = lambda Q: s.px(np.stack([p[0] + (Q[:, 0] * ca - Q[:, 1] * sa) * L, p[1] + (Q[:, 0] * sa + Q[:, 1] * ca) * L], 1))
        B = M(d.P)
        tk = M(np.stack([0.02 * np.sin(np.linspace(0, 2, 8)), np.linspace(-d.tangkai, 0.05, 8)], 1))
        x0, y0 = np.floor(np.minimum(B.min(0), tk.min(0)) - 8).astype(int)
        x1, y1 = np.ceil(np.maximum(B.max(0), tk.max(0)) + 8).astype(int)
        X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x1, s.w), min(y1, s.h)
        if X1 - X0 < 4 or Y1 - Y0 < 4:
            return
        w, h = X1 - X0, Y1 - Y0
        of = np.array([X0, Y0])
        kl = s.k * L                                            # piksel per panjang helai
        im = Image.new("L", (w, h), 0)
        ImageDraw.Draw(im).polygon([tuple(q) for q in (B - of)], fill=255)
        al = np.asarray(im, np.float32) / 255
        g = lambda z, r: nd.gaussian_filter(z, r)
        lapis = []
        for tk_ in (0, 1):
            iv = Image.new("L", (w, h), 0)
            dr = ImageDraw.Draw(iv)
            for J, r0, r1, t in d.T:
                if t != tk_:
                    continue
                Q = M(J) - of
                for i in range(len(Q) - 1):
                    f = i / max(len(Q) - 1, 1)
                    dr.line([tuple(Q[i]), tuple(Q[i + 1])], fill=255, width=max(1, int(round((r0 + (r1 - r0) * f) * 2 * kl))))
            lapis.append(np.asarray(iv, np.float32) / 255)
        im = Image.new("L", (w, h), 0)
        dr = ImageDraw.Draw(im)
        Q = tk - of
        lt = max(2, int(d.ttebal * 2 * kl))
        dr.line([tuple(q) for q in Q], fill=255, width=lt, joint="curve")
        tang = np.asarray(im, np.float32) / 255 * (1 - al)
        # sel antar tulang (areol): jarak ke titik acak terdekat kesatu dan kedua, dua ukuran
        yy, xx = np.mgrid[0:h, 0:w]
        halus = np.zeros((h, w), np.float32)
        if kl > 180:
            for uk, kuat in ((max(5.0, 0.0024 * s.k * min(1.6, L / 0.09)), 0.75), (max(12.0, 0.0065 * s.k * min(1.6, L / 0.09)), 1.0)):
                nt = int(w * h / uk ** 2)
                if nt > 60000 or nt < 8:
                    continue
                pt = s.rng.random((nt, 2)) * [w, h]
                from scipy.spatial import cKDTree
                dd, _ = cKDTree(pt).query(np.stack([xx.ravel(), yy.ravel()], 1).astype(np.float32), 2)
                e = (dd[:, 1] - dd[:, 0]).reshape(h, w)
                halus = np.maximum(halus, kuat * np.exp(-(e / (1.15 if uk < 11 else 1.7)) ** 2).astype(np.float32))
        tl = np.clip(g(lapis[0], 1.2) + g(lapis[1], 0.9), 0, 1)
        # tinggi: tulang masuk di muka atas, daging daun menggembung di antaranya
        sk = max(1.0, kl / 420)
        t = -1.6 * g(lapis[0], 3.2 * sk) - 1.5 * g(lapis[1], 2.4 * sk) - 1.0 * g(lapis[1], 7 * sk) - 0.32 * g(halus, 1.3) + 0.9 * s.derau(30 * sk, h, w) + 0.25 * s.derau(9 * sk, h, w)
        jt = nd.distance_transform_edt(al > 0.5).astype(np.float32)
        t = t - 0.6 * np.exp(-jt / (5 * sk))
        gy, gx = np.gradient(t.astype(np.float32))
        mr = s.rng.normal(0, 0.13, 2) if miring is None else np.asarray(miring)
        nr = np.stack([-gx * 1.7 * sk + mr[0], gy * 1.7 * sk + mr[1]], -1)
        nr = nr / np.sqrt(1 + (nr ** 2).sum(-1, keepdims=True))
        b = np.array(warna, np.float32) / 255
        b = b * (1 + 0.09 * rona * s.rng.uniform(-1, 1)) * (1 + np.array([0.12, 0.02, 0.06]) * rona * s.rng.uniform(-1, 1)) * terang
        q = s.derau(70 * sk, h, w)[..., None] - 0.5
        c = b * (1 + 0.22 * rona * q) * (1 + rona * np.array([0.16, 0.05, -0.10], np.float32) * (s.derau(110 * sk, h, w)[..., None] - 0.5) * 2)
        c = c * (1 - 0.10 * (1 - halus[..., None]) + 0.07 * halus[..., None])
        c = c * (1 + 0.05 * (s.rng.random((h, w, 1)).astype(np.float32) - 0.5))
        ur = np.clip(b * 1.30 + np.array([0.11, 0.10, 0.03], np.float32), 0, 1) if rona > 0.5 else b * np.array([1.0, 0.86, 0.91], np.float32)
        c = c * (1 - 0.72 * tl[..., None]) + ur * 0.72 * tl[..., None]
        kn = np.exp(-jt / (3.5 * sk))[..., None]
        c = c * (1 - 0.30 * kn) + c * np.array([1.35, 1.10, 0.75], np.float32) * 0.30 * kn
        tb = np.clip(0.92 - 0.75 * tl - 0.30 * halus - 0.18 * s.derau(26 * sk, h, w), 0.05, 1)
        # cacat: bercak cokelat, tepi kering, lubang serangga
        lubang = np.zeros((h, w), bool)
        if cacat > 0:
            for _ in range(s.rng.poisson(2.2 * cacat)):
                x, y, r = s.rng.integers(0, w), s.rng.integers(0, h), s.rng.uniform(0.004, 0.016) * kl
                z = np.exp(-np.maximum(np.hypot(xx - x, yy - y) + 3 * r * (s.derau(max(3, r), h, w) - 0.5) - r, 0) / (0.35 * r + 1))[..., None]
                c = c * (1 - 0.85 * z) + np.array([0.30, 0.21, 0.10], np.float32) * 0.85 * z
                tb = tb * (1 - 0.6 * z[..., 0])
            if s.rng.random() < 0.30 * cacat:
                for _ in range(s.rng.integers(1, 4)):
                    x, y, r = s.rng.integers(w // 6, w - w // 6), s.rng.integers(h // 6, h - h // 6), s.rng.uniform(0.010, 0.026) * kl
                    e = np.hypot((xx - x) * s.rng.uniform(0.7, 1.3), yy - y) + 1.6 * r * (s.derau(max(3, r * 0.8), h, w) - 0.5)
                    lubang |= (e < r) & (tl < 0.5)
                    z = (np.exp(-np.abs(e - r) / (0.18 * r + 1)))[..., None]
                    c = c * (1 - 0.7 * z) + np.array([0.33, 0.24, 0.11], np.float32) * 0.7 * z
        if muda:
            c = c * (1 - muda) + np.array([0.36, 0.20, 0.10], np.float32) * muda
        al = np.where(lubang, 0, al)
        ct = np.clip(b * 1.15 + np.array([0.13, 0.08, 0.02], np.float32), 0, 1)
        m = tang > 0.02
        c = np.where(m[..., None], ct, c)
        tb = np.where(m, 0.12, tb)
        s.tempel(X0, Y0, np.maximum(al, tang), c, nr, tb, bayang)

    def tempel(s, x, y, al, c, nr, tb, bayang):
        h, w = al.shape
        t = np.s_[y:y + h, x:x + w]
        if bayang:
            sh = nd.shift(nd.gaussian_filter(al, 7), (7, 3), order=0) * bayang
            s.o[t] *= 1 - sh
        a = al[..., None]
        s.c[t] = s.c[t] * (1 - a) + c * a
        s.n[t] = s.n[t] * (1 - a) + nr * a
        s.t[t] = s.t[t] * (1 - al) + tb * al
        s.o[t] = s.o[t] * (1 - al) + al
        s.a[t] = np.maximum(s.a[t], al)

    def ruas(s, J, r0, r1, warna, tb=0.10, kasar=0.10, bayang=0.25, lancip_=False):
        """Batang, jarum, atau tangkai: garis J (m) dengan jari-jari r0..r1 (m), normal silinder."""
        J = np.asarray(J, float)
        Q = s.px(J)
        R = np.linspace(r0, r1, len(J)) * s.k
        pad = int(R.max() + 8)
        X0, Y0 = np.maximum(np.floor(Q.min(0) - pad).astype(int), 0)
        X1, Y1 = np.minimum(np.ceil(Q.max(0) + pad).astype(int), [s.w, s.h])
        if X1 - X0 < 2 or Y1 - Y0 < 2:
            return
        yy, xx = np.mgrid[Y0:Y1, X0:X1].astype(np.float32)
        dm, un, ra = np.full(xx.shape, 1e9, np.float32), np.zeros((*xx.shape, 2), np.float32), np.ones(xx.shape, np.float32)
        for i in range(len(Q) - 1):
            a, b = Q[i], Q[i + 1]
            ab = b - a
            f = np.clip(((xx - a[0]) * ab[0] + (yy - a[1]) * ab[1]) / max(ab @ ab, 1e-6), 0, 1)
            ex, ey = xx - a[0] - ab[0] * f, yy - a[1] - ab[1] * f
            r = np.maximum(R[i] + (R[i + 1] - R[i]) * f, 0.3)
            e = np.hypot(ex, ey) / r
            k = e < dm
            dm = np.where(k, e, dm)
            ra = np.where(k, r, ra)
            un[k] = np.stack([ex / r, -ey / r], -1)[k]
        al = np.clip((1 - dm) * ra + 0.5, 0, 1)
        c = np.array(warna, np.float32) / 255 * (1 + kasar * (s.rng.random((*xx.shape, 1)).astype(np.float32) - 0.5) * 2) * (1.0 - 0.22 * np.clip(dm, 0, 1)[..., None] ** 2)
        s.tempel(X0, Y0, al, c, np.clip(un * 0.85, -0.95, 0.95), np.full(xx.shape, tb, np.float32), bayang)

    def hasil(s):
        A = (s.a > 0.5)
        i = nd.distance_transform_edt(~A, return_distances=False, return_indices=True)
        C, N, T, O = s.c[tuple(i)], s.n[tuple(i)], s.t[tuple(i)], s.o[tuple(i)]
        k = lambda z: z.reshape(s.h // SS, SS, s.w // SS, SS, *z.shape[2:]).mean((1, 3))
        q = lambda z: (np.clip(z, 0, 1) * 255 + 0.5).astype(np.uint8)
        C, N, T, O, al = k(C), k(N), k(T), k(O), k(s.a)
        return np.dstack([q(C), q(al)]), np.dstack([q(N * 0.5 + 0.5), q(T), q(O)])


# ---------- daun majemuk, jarum, bunga ----------
def majemuk(k, j, rng, L, warna):
    f = HELAI[j]
    su = {"ash": [(0.27, 0.27), (0.47, 0.32), (0.67, 0.33), (0.87, 0.30)], "hickory": [(0.36, 0.34), (0.66, 0.50)]}.get(j)
    if j == "walnut":
        su = [(0.16 + 0.80 * i / 8, 0.155 + 0.075 * math.sin(math.pi * min(1, (i + 1.2) / 7.5))) for i in range(9)]
    if j == "blacklocust":
        su = [(0.17 + 0.72 * i / 7, 0.170 + 0.02 * math.sin(math.pi * i / 6)) for i in range(8)]
    if j == "honeylocust":
        su = [(0.10 + 0.84 * i / 13, 0.150 + 0.035 * math.sin(math.pi * i / 12)) for i in range(14)]
    ujung = {"ash": 0.33, "hickory": 0.52, "walnut": 0.0, "blacklocust": 0.17, "honeylocust": 0.0}[j]
    R = 1 - ujung * 0.98                                          # panjang rakis
    b = rng.normal(0, 0.05)
    tk = lambda v: np.array([b * v * v * L, v * R * L]) if v >= 0 else np.array([0, v * R * L])
    k.ruas(np.array([tk(v) for v in np.linspace(0, 1, 12)]), 0.0052 * L, 0.0022 * L, np.array(warna) * [1.25, 1.12, 0.9] + 10)
    for v, u in su:
        for s in rng.permutation([-1, 1]):
            v2 = v + (0.018 if j in ("walnut", "honeylocust") else 0.0) * s
            sd = {"ash": 1.06, "hickory": 0.95, "walnut": 1.22, "blacklocust": 1.30, "honeylocust": 1.25}[j] - 0.30 * max(0, v - 0.7) + rng.normal(0, 0.05)
            k.helai(f(rng), tk(v2) + [s * 0.004 * L, 0], math.pi / 2 - s * sd, u * L * rng.uniform(0.93, 1.05), warna, rng.uniform(0.90, 1.06), 0.25, cacat=0.35)
    if ujung:
        k.helai(f(rng), tk(1.0), math.pi / 2 - b + rng.normal(0, 0.05), ujung * L, warna, 1.0, 0.25, cacat=0.4)


def jarum(k, j, rng, L, warna):
    kayu = {"pine": (120, 86, 58), "fir": (122, 104, 82), "hemlock": (130, 102, 74)}[j]
    if j == "pine":                                              # berkas dua jarum panjang, menyebar dari ruas pendek
        for lapis in range(3):
            for i in range(9):
                v = 0.02 + 0.26 * rng.random()
                a = math.pi / 2 + rng.uniform(-0.62, 0.62) * (1 - 0.3 * v)
                for z in (-1, 1):
                    n = rng.uniform(0.62, 0.80) * L
                    q = np.linspace(0, 1, 7)[:, None]
                    d, e = np.array([math.cos(a + z * 0.045), math.sin(a + z * 0.045)]), np.array([-math.sin(a), math.cos(a)])
                    J = np.array([rng.normal(0, 0.002), v * L]) + d * q * n + e * q ** 2 * n * rng.normal(0, 0.07)
                    k.ruas(J, 0.00068, 0.00028, np.array(warna) * rng.uniform(0.70 + 0.16 * lapis, 1.0 + 0.10 * lapis) * (1 + rng.normal(0, 0.04, 3)), 0.25, 0.05, 0.10)
        k.ruas([(0, 0), (0, 0.30 * L)], 0.0026, 0.0020, kayu)
        for i in range(26):                                      # selubung berkas
            y = rng.uniform(0, 0.29) * L
            s = rng.choice([-1, 1])
            k.ruas([(s * 0.0012, y), (s * 0.0050, y + 0.008)], 0.0011, 0.0007, (150, 122, 92))
        return
    n, pj, tb = {"fir": (46, 0.0205, 0.00085), "hemlock": (44, 0.0115, 0.00078)}[j]
    U = np.array([[0.02 * L * math.sin(v * 2.2), v * L * 0.90] for v in np.linspace(0, 1, 14)])
    tk = lambda v: np.array([np.interp(v, np.linspace(0, 1, 14), U[:, 0]), np.interp(v, np.linspace(0, 1, 14), U[:, 1])])
    k.ruas(U, 0.0013, 0.0008, kayu)
    for lapis in range(2):                                       # bawah dua baris rata, atas lebih condong dan lebih pendek
        for i in range(n if lapis == 0 else n * 2 // 3):
            v = 0.01 + 0.99 * (i + rng.random() * 0.5) / (n if lapis == 0 else n * 2 // 3)
            for s in (-1, 1):
                a = math.pi / 2 - s * ((1.12 if lapis == 0 else 0.55) * (1 - 0.55 * max(0, v - 0.80) / 0.2) + rng.normal(0, 0.10))
                l = pj * rng.uniform(0.80, 1.05) * (1 - 0.45 * max(0, v - 0.85) / 0.15) * (1 if lapis == 0 else 0.72)
                d, e = np.array([math.cos(a), math.sin(a)]), np.array([0, 1.0])
                q = np.linspace(0, 1, 5)[:, None]
                J = tk(v) + d * q * l + e * q ** 2 * l * 0.12
                c = np.array(warna) * rng.uniform(0.82, 1.12) * (1 + rng.normal(0, 0.05, 3)) * (1.0 if lapis == 0 else 1.12)
                k.ruas(J, tb, tb * 0.80, c, 0.35, 0.05, 0.16)
                if lapis == 0 or rng.random() < 0.5:
                    k.ruas(J, tb * 0.16, tb * 0.10, np.clip(c * 0.72, 0, 255), 0.3, 0.02, 0.0)
    for _ in range(3):
        k.ruas([U[-1], U[-1] + [rng.normal(0, 0.0012), 0.0022]], 0.0013, 0.0008, (146, 98, 60))


def sisik(k, j, rng, L, warna):
    """Percikan daun sisik: cabang pipih beruas, tiap ruas satu pasang sisik."""
    pipih = j == "arborvitae"
    r = 0.00125 if pipih else 0.00085
    tugas = []

    def cab(p, a, l, tk):
        n = max(4, int(l / 0.004))
        J = [np.array(p, float)]
        b = rng.normal(0, 0.10)
        for i in range(n):
            a += b / n + (0.0 if pipih else rng.normal(0, 0.05))
            J.append(J[-1] + np.array([math.cos(a), math.sin(a)]) * l / n)
        J = np.array(J)
        tugas.append((tk + rng.random() * 0.5, J, r * (1.0 + 0.30 * tk)))
        if tk > 0:
            m = int(l / (0.0068 if pipih else 0.0060))
            for i in range(m):
                v = (i + 0.7) / m
                s = 1 if i % 2 else -1
                l2 = l * ((0.50 if tk == 2 else 0.36) * (1 - v) ** 0.75 + 0.05) * rng.uniform(0.8, 1.15)
                if l2 > 0.004:
                    cab(J[min(int(v * n), n)], a - s * (0.72 if pipih else rng.uniform(0.35, 0.85)), l2, tk - 1)
    cab((0, 0), math.pi / 2, L * 0.94, 2)
    for _, J, rr in sorted(tugas, key=lambda x: -x[0]):
        c = np.array(warna) * rng.uniform(0.84, 1.14) * (1 + rng.normal(0, 0.04, 3))
        k.ruas(J, rr, rr * 0.75, c, 0.30, 0.06, 0.22)
        n = len(J)
        ps = np.linalg.norm(np.diff(J, axis=0), axis=1).sum()
        m = int(ps / (0.0026 if pipih else 0.0019))
        for i in range(m):                                       # sisik: ruas pendek bergantian, ujung lebih terang
            v = i / max(m, 1) * (n - 1)
            i0 = min(int(v), n - 2)
            p = J[i0] + (J[i0 + 1] - J[i0]) * (v - i0)
            d = (J[i0 + 1] - J[i0]) / max(np.linalg.norm(J[i0 + 1] - J[i0]), 1e-9)
            e = np.array([-d[1], d[0]])
            for s in (-1, 0, 1):
                k.ruas([p + e * s * rr * 0.55, p + d * rr * 2.0 + e * s * rr * 0.85], rr * 0.52, rr * 0.16, np.clip(c * (1.16 if s == 0 else 1.02) * rng.uniform(0.92, 1.1), 0, 255), 0.35, 0.03, 0.10)


def bunga(k, i, rng, L, warna):
    """Bunga ceri ganda (sel 0) dan daun muda perunggu (sel 1)."""
    if i == 1:
        k.helai(HELAI["ceri"](rng), (0, 0.14 * L), math.pi / 2, L * 0.84, (104, 100, 54), 1.0, 0.0, 0.30)
        return
    P0 = tepi(lambda v: 0.40 * np.sin(np.pi * np.clip(v, 0, 1) ** 0.72) ** 0.62)
    P0 = P0[~((np.abs(P0[:, 0]) < 0.05) & (P0[:, 1] > 0.965))]
    c0 = np.array([0, 0.50 * L])
    lap = [(9, 0.455, 0.0), (8, 0.37, 0.3), (7, 0.28, 0.1), (6, 0.19, 0.2)]
    for z, (n, r, of) in enumerate(lap):
        for m in range(n):
            a = 2 * math.pi * (m + of) / n + rng.normal(0, 0.12)
            T = [(np.stack([np.linspace(0, 0.16 * q, 8), np.linspace(0.05, 0.86, 8)], 1), 0.0035, 0.0015, 1) for q in (-1.5, -0.7, 0, 0.7, 1.5)]
            pw = np.array(warna) * (1.03 - 0.05 * z) * (1 + rng.normal(0, 0.015, 3)) * [1, 1 - 0.045 * z, 1 - 0.025 * z]
            k.helai(Daun(P0, T, 0.0), c0 + 0.02 * L * np.array([math.cos(a), math.sin(a)]), a, r * L * rng.uniform(0.92, 1.06), pw, 1.0, 0.30, cacat=0, rona=0.2, miring=np.array([math.cos(a), math.sin(a)]) * (0.10 + 0.12 * z))
    for _ in range(16):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0.03, 0.10) * L
        q = c0 + np.array([math.cos(a), math.sin(a)]) * r
        k.ruas([c0, q], 0.00022, 0.00018, (246, 214, 214))
        k.ruas([q, q + [0.0003, 0]], 0.00062, 0.00062, (222, 178, 88))


def buat(j, keluar):
    d = SEL[j]
    rng = np.random.default_rng(700 + sum(map(ord, j)))
    n, L = d["n"], d["L"]
    A, B = np.zeros((H, W, 4), np.uint8), np.zeros((H, W, 4), np.uint8)
    w = W // n
    mj = j in ("ash", "walnut", "hickory", "blacklocust", "honeylocust")
    tb = 0.0
    if j in HELAI and not mj:
        tb = min(HELAI[j](np.random.default_rng(1)).tangkai, 0.34)
    lebar = 0.0
    if j in HELAI and not mj:
        lebar = 2.12 * max(np.abs(HELAI[j](np.random.default_rng(s)).P[:, 0]).max() for s in range(6)) * L * 1.06
        lebar = max(lebar, (1 + tb) * L * 1.03 * w / H)
    else:
        lebar = {"ash": 0.80, "walnut": 0.50, "hickory": 0.95, "blacklocust": 0.50, "honeylocust": 0.50}.get(j, w / H * 1.02) * L
        lebar = max(lebar, L * 1.03 * w / H)
    tinggi = lebar * H / w
    y0 = -(max(tb, 0.09) if j in HELAI and not mj else 0.0) * L - 0.012 * L
    if j == "bunga":
        y0 = 0.0
    for i in range(n):
        k = Kanvas(w, H, lebar, tinggi, y0, rng)
        if mj:
            majemuk(k, j, rng, L, d["atas"])
        elif j in ("pine", "fir", "hemlock"):
            jarum(k, j, rng, L, d["atas"])
        elif j in ("arborvitae", "redcedar"):
            sisik(k, j, rng, L, d["atas"])
        elif j == "bunga":
            bunga(k, i, rng, L, d["atas"])
        else:
            k.helai(HELAI[j](rng), (0, 0), math.pi / 2, L * (0.985 if i % 2 else 0.95), d["atas"], cacat=(0.4, 1.0, 1.6, 0.7)[i % 4])
        a, b = k.hasil()
        A[:, i * w:(i + 1) * w], B[:, i * w:(i + 1) * w] = a, b
    Image.fromarray(A).save(os.path.join(keluar, j + "_warna.png"))
    Image.fromarray(B).save(os.path.join(keluar, j + "_rinci.png"))
    json.dump(dict(n=n, L=L, lebar=lebar, tinggi=tinggi, y0=y0, tangkai=tb), open(os.path.join(keluar, j + "_daun.json"), "w"))
    print(j, "sel", n, "lebar %.3f m tinggi %.3f m" % (lebar, tinggi), "tutup %.2f" % (A[..., 3] > 127).mean(), flush=True)


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for x in sys.argv[2:]:
        buat(x, sys.argv[1])
