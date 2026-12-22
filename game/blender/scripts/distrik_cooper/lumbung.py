"""Lumbung Museum Cooper: 16 x 12 m, dinding 9 m, atap patah sampai 13,2 m, bubungan sejajar za, pintu X putih di sisi -za.

Bentuk luar sama dengan bangunan "gambrel" versi web di (268; 7.324); papan, pintu geser, dan atap sengnya dirinci ulang.
"""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka, satuan
from rumah_cooper import LIS, SENG, atap_seng

NAMA = "Lumbung"
MERAH = (122, 48, 39)
W, H, D = 16.0, 9.0, 12.0
PROFIL = [(-8.8, 8.73), (-6.16, 11.80), (0.0, 13.23), (6.16, 11.80), (8.8, 8.73)]        # garis luar atap
PINTU = (6.4, 5.58)


def bawah_atap(x):
    a = abs(x)
    for (x0, y0), (x1, y1) in zip(PROFIL[2:-1], PROFIL[3:]):
        if a <= x1:
            return y0 + (y1 - y0) * (a - x0) / (x1 - x0) - 0.16
    return 8.6


def papan(m, r, lebar, puncak, bolong=()):
    """Papan tegak 28 cm dengan bilah penutup sambungan."""
    n = round(lebar / 0.285)
    d = lebar / n
    y0 = 0.42
    for i in range(n + 1):
        x = -lebar / 2 + i * d
        for bagian in ("papan", "bilah"):
            if bagian == "papan" and i == n:
                continue
            xa, xb = (x + 0.002, x + d - 0.002) if bagian == "papan" else (x - 0.030, x + 0.030)
            ruas = [(y0, None)]
            for (a, b, c, e) in bolong:
                if a < (xa + xb) / 2 < b:
                    ruas = [(y0, c), (e, None)] if c > y0 + 0.05 else [(e, None)]
            for ya, yb in ruas:
                ta = puncak(xa) if yb is None else yb
                tb = puncak(xb) if yb is None else yb
                if min(ta, tb) - ya < 0.05:
                    continue
                m.aus = 0.10 + 0.16 * max(0, 1 - ya / 2.5) * m.rng.random() + (0.16 if m.rng.random() < 0.12 else 0.0)
                if bagian == "papan":
                    g = m.rng.uniform(-0.002, 0.003)
                    P = np.array([[[xa, ya, g], [xb, ya, g]], [[xa, ta, g], [xb, tb, g]]])
                    m.petak(r(P), "kayu_cat", MERAH, "v", (1, 1, 1, 0), ragam=0.07)
                else:
                    z0, z1 = 0.0, 0.021
                    f = 0.004
                    P = np.array([[[xa + f, ya, z1], [xb - f, ya, z1]], [[xa + f, ta, z1], [xb - f, tb, z1]]])
                    m.petak(r(P), "kayu_cat", MERAH, "v", (1, 1, 1, 0), ragam=0.06)
                    for s_ in (-1, 1):
                        x_ = xa if s_ < 0 else xb
                        t_ = ta if s_ < 0 else tb
                        P = np.array([[[x_, ya, z0], [x_ - s_ * f, ya, z1]], [[x_, t_, z0], [x_ - s_ * f, t_, z1]]])
                        m.petak(r(P if s_ < 0 else P[:, ::-1]), "kayu_cat", MERAH, "v", (0, 1, 0, 0), rapat=0.6, ragam=0.0)


def bingkai_x(m, r, w, h, lb=0.20, t=0.03, z=0.03):
    """Bingkai putih dengan silang X."""
    m.aus = 0.14
    K = lambda rr, c, u, **k: m.kotak(rr, c, u, "kayu_cat", LIS, b=0.004, tanpa="z", **k)
    for s_ in (-1, 1):
        K(r, (s_ * (w - lb) / 2, h / 2, z), (lb, h, t), serat=1)
        K(r, (0, h / 2 + s_ * (h - lb) / 2, z), (w - 2 * lb, lb, t), serat=0)
    K(r, (0, h / 2, z), (w - 2 * lb, lb, t), serat=0)
    ww, hh = w - 2 * lb, (h - 3 * lb) / 2
    for y in (lb + hh / 2, h - lb - hh / 2):
        for s_ in (-1, 1):
            a = math.atan2(hh, ww)
            L = math.hypot(ww, hh) - 0.06
            q = Rangka(r((0, y, z - 0.004 + 0.003 * s_)), r.R @ np.array([math.cos(a), s_ * math.sin(a), 0]), r.R @ np.array([-s_ * math.sin(a), math.cos(a), 0]))
            K(q, (0, 0, 0), (L, lb * 0.86, t - 0.006), serat=0)


def buat():
    m = Model(21)
    F = {"depan": Rangka((0, 0, -D / 2), (-1, 0, 0)), "belakang": Rangka((0, 0, D / 2), (1, 0, 0)), "kanan": Rangka((W / 2, 0, 0), (0, 0, -1)), "kiri": Rangka((-W / 2, 0, 0), (0, 0, 1))}
    pw, ph = PINTU
    loteng = (-0.95, 0.95, 9.25, 11.25)
    for n, r in F.items():
        muka = n in ("depan", "belakang")
        L = W if muka else D
        P = np.array([[[-L / 2 - 0.06, -0.6, 0.06], [L / 2 + 0.06, -0.6, 0.06]], [[-L / 2 - 0.06, 0.38, 0.06], [L / 2 + 0.06, 0.38, 0.06]]])
        m.aus = 0.1
        m.petak(r(P), "batu", (255, 255, 255), "u", (0, 0, 0, 0))
        m.petak(r(np.array([[[-L / 2 - 0.06, 0.38, 0.06], [L / 2 + 0.06, 0.38, 0.06]], [[-L / 2 - 0.06, 0.40, 0.0], [L / 2 + 0.06, 0.40, 0.0]]])), "beton", (255, 255, 255), "u", (0, 0, 1, 0))
        m.kotak(r, (0, 0.47, 0.018), (L, 0.16, 0.036), "kayu_cat", MERAH, b=0.005, tanpa="z")
        papan(m, r, L, bawah_atap if muka else (lambda x: 8.72), [(-pw / 2 + 0.05, pw / 2 - 0.05, 0, ph)] if n == "depan" else [])
        m.aus = 0.12
        for s_ in (-1, 1):
            m.kotak(r, (s_ * (L / 2 - 0.08), 4.62, 0.026), (0.21, 8.3, 0.034), "kayu_cat", LIS, b=0.005, serat=1, tanpa="z")
        if muka:
            # pintu loteng, tiang kerekan di sisi depan, kisi udara di sisi belakang
            if n == "depan":
                q = r.geser((0, 9.25, 0.022))
                bingkai_x(m, q, 1.9, 2.0, 0.13, 0.028, 0.016)
                m.aus = 0.2
                m.kotak(r, (0, 11.95, 0.62), (0.16, 0.20, 1.30), "kayu_tua", (190, 170, 150), b=0.008, tanpa="z")
                m.sapu([r((0, 11.84, 1.12)), r((0, 11.70, 1.12))], 0.010, 8, "besi", (255, 255, 255))
                m.bubut(Rangka(r((-0.03, 11.58, 1.12)), (0, 1, 0), (1, 0, 0)), [(0.02, 0.0), (0.12, 0.0), (0.125, 0.012), (0.105, 0.03), (0.125, 0.048), (0.12, 0.06), (0.02, 0.06)], 20, "besi", (255, 255, 255))
                for s_ in (-1, 1):
                    for y in (9.55, 10.95):
                        m.kotak(r, (s_ * 0.72, y, 0.052), (0.42, 0.045, 0.008), "besi", (255, 255, 255), b=0.002)
            else:
                m.aus = 0.15
                for i in range(12):
                    q = Rangka(r((0, 9.75 + i * 0.12, 0.035)), r.R[:, 0], r.R @ np.array([0, math.cos(0.7), math.sin(0.7) * -1]))
                    m.kotak(q, (0, 0, 0), (1.3, 0.13, 0.016), "kayu_cat", LIS, b=0.003)
                for s_ in (-1, 1):
                    m.kotak(r, (s_ * 0.70, 10.42, 0.045), (0.12, 1.66, 0.07), "kayu_cat", LIS, b=0.005, serat=1, tanpa="z")
                    m.kotak(r, (0, 10.42 + s_ * 0.77, 0.045), (1.28, 0.12, 0.07), "kayu_cat", LIS, b=0.005, tanpa="z")
    # pintu geser dua daun
    r = F["depan"]
    lb = pw / 2
    for s_ in (-1, 1):
        q = r.geser((s_ * (lb / 2 + 0.004), 0.06, 0.055))
        n = 11
        for i in range(n):
            x = -lb / 2 + (i + 0.5) * lb / n
            m.aus = 0.12 + 0.08 * m.rng.random()
            m.kotak(q, (x, ph / 2, 0), (lb / n - 0.004, ph - 0.02, 0.028), "kayu_cat", MERAH, b=0.004, serat=1, tanpa="zy", ragam=0.07)
        bingkai_x(m, q, lb - 0.01, ph - 0.02, 0.19, 0.032, 0.031)
        m.aus = 0.2
        for x in (-lb * 0.32, lb * 0.32):                              # roda gantung
            m.kotak(q, (x, ph + 0.02, 0.056), (0.075, 0.42, 0.010), "besi", (255, 255, 255), b=0.002)
            m.bubut(Rangka(q((x, ph + 0.20, 0.062)), q.R[:, 0], q.R[:, 2]), [(0.001, 0.034), (0.03, 0.032), (0.062, 0.028), (0.068, 0.014), (0.062, 0.0)][::-1], 16, "besi", (255, 255, 255))
        x = -s_ * (lb / 2 - 0.10)
        m.sapu([q((x, 2.2, 0.05)), q((x, 2.2, 0.10)), q((x, 2.24, 0.115)), q((x, 2.55, 0.115)), q((x, 2.59, 0.10)), q((x, 2.59, 0.05))], 0.011, 8, "besi", (255, 255, 255))
    m.aus = 0.16
    m.kotak(r, (0, ph + 0.34, 0.12), (2 * pw - 0.2, 0.09, 0.05), "besi", (255, 255, 255), b=0.006)
    q = Rangka(r((0, ph + 0.50, 0.15)), r.R[:, 0], r.R @ np.array([0, 0.90, -0.42]))
    m.kotak(q, (0, 0, 0), (2 * pw, 0.34, 0.012), "seng_cat", SENG, b=0.003)
    m.kotak(r, (0, 0.03, 0.10), (pw + 0.5, 0.10, 0.30), "beton", (255, 255, 255), b=0.02, tanpa="y")
    # ruang gelap di balik celah pintu
    m.petak(r(np.array([[[-pw / 2 - 0.1, 0, -0.02], [pw / 2 + 0.1, 0, -0.02]], [[-pw / 2 - 0.1, ph, -0.02], [pw / 2 + 0.1, ph, -0.02]]])), "kayu_tua", (60, 52, 46), rapat=0.2)
    # atap: empat lereng seng
    ZE = 6.36
    for s_ in (-1, 1):
        a, b, c = [np.array([s_ * abs(x), y, 0.0]) for x, y in (PROFIL[4], PROFIL[3], PROFIL[2])]
        for p, q_ in ((a, b), (b, c)):
            ev = q_ - p
            L = float(np.linalg.norm(ev))
            eu = np.array([0, 0, -s_ * 1.0])
            o = p + np.array([0, 0, s_ * ZE])
            atap_seng(m, o + (np.array([0, 0.02, 0]) if p is b else 0), eu, ev, 2 * ZE, L, lebar=0.44)
            rr = Rangka(p, eu, ev)
            m.aus = 0.08
            m.petak(rr(np.array([[[ZE - 0.02, 0.0, -0.05], [-ZE + 0.02, 0.0, -0.05]], [[ZE - 0.02, L, -0.05], [-ZE + 0.02, L, -0.05]]])), "kayu_tua", (190, 180, 170), "u", (0, 0, 0, 0), rapat=0.4)
            for z in (-ZE + 0.02, ZE - 0.02):                         # papan tepi
                m.kotak(rr, (z, L / 2, -0.10), (0.035, L + 0.05, 0.24), "kayu_cat", LIS, b=0.005, serat=1, tanpa="Z")
                m.kotak(rr, (z * 1.003, L / 2, -0.005), (0.03, L + 0.02, 0.06), "seng_cat", SENG, b=0.003, serat=1)
        rr = Rangka(a, (0, 0, -s_), b - a)
        m.kotak(rr, (0, -0.012, -0.09), (2 * ZE, 0.026, 0.17), "kayu_cat", LIS, b=0.004)
        m.lod = 1
        for i in range(18):
            m.kotak(rr, (-ZE + 0.4 + i * (2 * ZE - 0.8) / 17, 0.36, -0.12), (0.055, 0.66, 0.13), "kayu_tua", (200, 190, 180), b=0.004, serat=1, tanpa="ZY")
        m.lod = None
    m.aus = 0.16
    m.sapu([(0, 13.26, -ZE - 0.02), (0, 13.26, 0), (0, 13.26, ZE + 0.02)], 0.045, 10, "seng_cat", SENG, tutup=True)
    return m


def kotoran(X, n, q):
    y = X[:, 1]
    g = 0.85 * np.exp(-np.maximum(y - 0.05, 0) / 0.55) + 0.10
    if q["k"] == 2 and n[1] > 0.2:
        g = g + 0.22 * (0.5 + 0.5 * np.sin(X[:, 2] * 1.9 + np.sin(X[:, 2] * 4.3)))
    if q["k"] == 0 and abs(n[1]) < 0.3:
        a = X[:, 0] if abs(n[2]) > 0.5 else X[:, 2]
        g = g + 0.18 * np.exp(-np.maximum(8.7 - y, 0) / 0.8) + 0.10 * np.clip(np.sin(a * 7.3) * np.sin(a * 2.1 + 1.0), 0, 1) * np.exp(-np.maximum(9 - y, 0) / 3.0)
    return g
