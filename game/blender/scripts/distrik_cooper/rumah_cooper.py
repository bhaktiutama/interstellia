"""Rumah Cooper: ukuran dan letak bagian sama dengan versi web (docs/app/inventaris/copper3.md), detailnya dirancang ulang.

Badan 14 x 10 m, dinding sampai 5,8 m, atap pelana 35 derajat, puncak 9,30 m, beranda depan dan sisi +s sedalam 2,45 m.
"""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka, satuan

PUTIH = (226, 224, 214)
LIS = (236, 234, 226)
SENG = (116, 40, 31)
PINTU = (92, 58, 38)
DEK = (142, 145, 138)
PLAFON = (206, 210, 204)
NAMA = "RumahCooper"
TAN = math.tan(math.radians(35))
XL, ZL = 7.15, 5.15                                           # muka luar dinding
LT = 0.25                                                     # tinggi lantai dalam dan beranda


def bidang_atap(z):
    return 9.30 - abs(z) * TAN


# ---------- lubang jendela dan pintu (x di kerangka dinding, x0 x1 y0 y1) ----------
def jd(xs, y, w, h):
    return [(x - w / 2, x + w / 2, y - h / 2, y + h / 2) for x in xs]


DEPAN = jd([4.8, 2.6, -2.6, -4.8], 1.85, 1.0, 1.5) + jd([4.5, 0, -4.5], 4.45, 0.9, 1.3)
PINTU_L = (-0.8, 0.8, LT, 2.42)
BELAKANG = jd([2.4, 5.0], 1.85, 1.0, 1.5) + jd([-4.5, 0, 4.5], 4.45, 0.9, 1.3)
SAMPING = jd([-2.2, 2.2], 1.85, 1.0, 1.5) + jd([-2.2, 2.2], 4.45, 0.9, 1.3)
LOTENG = jd([0], 6.9, 0.7, 0.9)
MUKA = {
    "depan": (Rangka((0, 0, -ZL), (-1, 0, 0)), 2 * XL, DEPAN + [PINTU_L]),
    "belakang": (Rangka((0, 0, ZL), (1, 0, 0)), 2 * XL, BELAKANG),
    "kanan": (Rangka((XL, 0, 0), (0, 0, -1)), 2 * ZL, SAMPING + LOTENG),
    "kiri": (Rangka((-XL, 0, 0), (0, 0, 1)), 2 * ZL, SAMPING + LOTENG),
}


def papan_dinding(m, r, W, bolong, pelana):
    """Papan tumpang (clapboard) sungguhan: tiap papan miring, tebal bawah 17 mm, sambungan acak."""
    t = 0.114
    y = LT + 0.17
    puncak = 9.30 - 0.16 if pelana else 5.62
    while y < puncak:
        y1 = min(y + t, puncak)
        ym = (y + y1) / 2
        def batas(yy):
            if not pelana or yy < bidang_atap(ZL) - 0.16:
                return W / 2
            return max((9.30 - 0.16 - yy) / TAN, 0.0)
        b0, b1 = batas(y), batas(y1)
        potong = sorted([(q[0], q[1]) for q in bolong if q[2] - 0.02 < ym < q[3] + 0.02])
        ruas, x = [], -b0
        for a, b in potong:
            if a > x:
                ruas.append((x, a))
            x = max(x, b)
        ruas.append((x, b0))
        for a, b in ruas:
            if b - a < 0.02:
                continue
            tb = [a]
            x = a + m.rng.uniform(1.0, 4.0)
            while x < b - 0.7:
                tb.append(x)
                x += m.rng.uniform(2.4, 4.3)
            tb.append(b)
            for p, q in zip(tb[:-1], tb[1:]):
                e = 0.0007
                pu, qu = (max(p, -b1) if p == -b0 else p), (min(q, b1) if q == b0 else q)
                g = m.rng.uniform(-0.0012, 0.0012, 2)
                z0, z1 = 0.0185, 0.006
                P = np.array([[[p + e, y - 0.006 + g[0], z0], [q - e, y - 0.006 + g[1], z0]], [[pu + e, y1, z1], [max(qu - e, pu + e), y1, z1]]])
                m.aus = 0.012 + 0.03 * max(0, 1 - y / 1.2) + (0.05 if m.rng.random() < 0.05 else 0)
                m.petak(r(P), "kayu_cat", PUTIH, "u", (0, 0, 1, 0), ragam=0.030)
                B = np.array([[[p + e, y - 0.004, 0.004], [q - e, y - 0.004, 0.004]], [[p + e, y - 0.006 + g[0], z0], [q - e, y - 0.006 + g[1], z0]]])
                m.lod = 0                                          # sisi bawah papan: normal ke luar supaya jadi garis bayangan lembut
                m.p[m.petak(r(B), "kayu_cat", PUTIH, "u", (0, 0, 0, 1), rapat=0.6, N=r.R[:, 2])]["terang"] = 0.22
                m.lod = None
        y = y1
    m.aus = 0.05


def jendela(m, r, q, gorden=0.45, ruang=1.0):
    """Jendela dorong dua daun (2 kaca per daun) dengan kusen luar, ambang miring, lis dalam, gorden."""
    x0, x1, y0, y1 = q
    w, h, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    K = lambda c, u, **k: m.kotak(r, c, u, "kayu_cat", k.pop("warna", LIS), **k)
    m.aus = 0.07
    # lis luar
    for sx in (-1, 1):
        K((cx + sx * (w / 2 + 0.055), cy, 0.020), (0.11, h, 0.034), b=0.004, tanpa="z")
    K((cx, y1 + 0.07, 0.022), (w + 0.26, 0.14, 0.040), b=0.005, tanpa="z")
    K((cx, y1 + 0.152, 0.036), (w + 0.32, 0.024, 0.075), b=0.005, tanpa="z")                          # topi tetes
    k = r.geser((0, 0, 0))
    m.aus = 0.14
    am = Rangka(r((cx, y0 - 0.022, 0.03)), r.R[:, 0], r.R @ np.array([0, math.cos(0.17), math.sin(0.17)]))
    m.kotak(am, (0, 0, 0.0), (w + 0.28, 0.045, 0.135), "kayu_cat", LIS, b=0.006)
    m.aus = 0.07
    K((cx, y0 - 0.095, 0.016), (w + 0.18, 0.10, 0.026), b=0.004, tanpa="z")
    # kusen menembus tebal dinding
    tb = 0.30
    for sx in (-1, 1):
        K((cx + sx * (w / 2 - 0.012), cy, -tb / 2), (0.024, h, tb), b=0.002, serat=1, tanpa="zZ")
        K((cx + sx * (w / 2 - 0.030), cy, -0.032), (0.014, h, 0.012), b=0.002)
        K((cx + sx * (w / 2 - 0.030), cy, -0.118), (0.014, h, 0.012), b=0.002)
    K((cx, y1 - 0.012, -tb / 2), (w, 0.024, tb), b=0.002, serat=0, tanpa="zZ")
    K((cx, y0 + 0.012, -tb / 2), (w, 0.024, tb), b=0.002, serat=0, tanpa="zZ")
    # dua daun: atas di luar, bawah di dalam
    for (a, b, z) in ((cy - 0.018, y1 - 0.024, -0.056), (y0 + 0.024, cy + 0.018, -0.094)):
        xa, xb = cx - w / 2 + 0.026, cx + w / 2 - 0.026
        bawah = 0.075 if z < -0.08 else 0.036
        atas = 0.036 if z < -0.08 else 0.046
        for sx, xx in ((-1, xa + 0.023), (1, xb - 0.023)):
            K((xx, (a + b) / 2, z), (0.046, b - a, 0.034), b=0.004)
        K(((xa + xb) / 2, a + bawah / 2, z), (xb - xa - 0.092, bawah, 0.034), b=0.004, tanpa="xX")
        K(((xa + xb) / 2, b - atas / 2, z), (xb - xa - 0.092, atas, 0.034), b=0.004, tanpa="xX")
        K(((xa + xb) / 2, (a + bawah + b - atas) / 2, z), (0.020, b - a - bawah - atas, 0.026), b=0.004, tanpa="yY")
        for ga, gb in ((xa + 0.046, (xa + xb) / 2 - 0.01), ((xa + xb) / 2 + 0.01, xb - 0.046)):
            m.cermin_kaca(r, ga, gb, a + bawah, b - atas, z + 0.004)
    # lis dalam, ambang dalam, gorden
    d0, rp = m.dalam, m.rapat
    m.dalam, m.rapat, m.aus = 1.0, 0.5 * ruang, 0.03
    for sx in (-1, 1):
        K((cx + sx * (w / 2 + 0.05), cy, -tb - 0.010), (0.10, h, 0.02), b=0.004, tanpa="Z")
    K((cx, y1 + 0.06, -tb - 0.012), (w + 0.24, 0.12, 0.024), b=0.004, tanpa="Z")
    K((cx, y0 - 0.014, -tb - 0.04), (w + 0.26, 0.028, 0.10), b=0.006)
    K((cx, y0 - 0.075, -tb - 0.010), (w + 0.18, 0.09, 0.02), b=0.004, tanpa="Z")
    zg = -tb - 0.075
    m.sapu([r((cx - w / 2 - 0.14, y1 + 0.04, zg)), r((cx + w / 2 + 0.14, y1 + 0.04, zg))], 0.009, 8, "besi", (255, 255, 255))
    for sx in (-1, 1):
        lb = w * gorden * m.rng.uniform(0.85, 1.12)
        nu, nv = 40, 8
        t = np.linspace(0, 1, nu + 1)
        v = np.linspace(0, 1, nv + 1)
        fase = m.rng.random() * 6
        P = np.zeros((nv + 1, nu + 1, 3))
        for j, vv in enumerate(v):
            yy = y1 + 0.03 - (1 - vv) * (h + 0.16)
            am_ = 0.022 + 0.018 * (1 - vv)
            sempit = 1 - 0.16 * math.sin(math.pi * min(1, (1 - vv) * 1.15)) * 0.7
            xx = sx * (w / 2 + 0.10 - t * lb * sempit)
            P[j, :, 0] = cx + (xx if sx < 0 else xx[::-1])
            P[j, :, 1] = yy
            P[j, :, 2] = zg + am_ * np.sin(t * 2 * np.pi * 5.5 + fase + 0.5 * vv) + 0.006 * np.sin(t * 31 + vv * 5)
        m.petak(r(P), "kain", (232, 226, 208), "v", (0, 0, 0, 0), rapat=0.4 * ruang)
    m.dalam, m.rapat, m.aus = d0, rp, 0.05


def atap_seng(m, o, eu, ev, W, L, lebar=0.42, potong=None, tebal=0.0):
    """Seng lipat berdiri. o = sudut kiri bawah, eu sepanjang lisplang, ev naik lereng. potong(x) -> (v0, v1) batas miring."""
    r = Rangka(o, eu, ev)
    n = max(1, round(W / lebar))
    d = W / n
    m.aus = 0.10
    for i in range(n):
        xa, xb = i * d, (i + 1) * d
        k = max(2, int(L / 0.85))
        pw = m.rng.uniform(-1, 1, 4)
        va0, va1 = potong(xa) if potong else (0, L)
        vb0, vb1 = potong(xb) if potong else (0, L)
        if max(va1 - va0, vb1 - vb0) < 0.03:
            continue
        P = np.zeros((k + 1, 5, 3))
        for j in range(k + 1):
            for c, fx in enumerate((0, 0.25, 0.5, 0.75, 1)):
                v0, v1 = va0 + (vb0 - va0) * fx, va1 + (vb1 - va1) * fx
                v = v0 + (v1 - v0) * j / k
                tepi = math.sin(math.pi * fx)
                P[j, c] = (xa + d * fx, v, 0.0016 * tepi * math.sin(v * 2.3 + pw[0] * 5) + 0.0014 * tepi * pw[1] * math.sin(v * 6.1 + pw[2] * 4))
        m.petak(r(P), "seng_cat", SENG, "v", (0, 0, 1, 0), ragam=0.035)
    for i in range(n + 1):
        x = i * d
        v0, v1 = potong(x) if potong else (0, L)
        if v1 - v0 < 0.05:
            continue
        m.lod = 1
        m.kotak(r, (x, (v0 + v1) / 2, 0.013), (0.007, v1 - v0, 0.026), "seng_cat", SENG, b=0.002, serat=1, tanpa="zyY" if i % 3 else "z")
        m.lod = 0
        m.kotak(r, (x + 0.004, (v0 + v1) / 2, 0.0245), (0.015, v1 - v0, 0.005), "seng_cat", SENG, b=0.002, serat=1, tanpa="z")
        m.lod = None
    m.aus = 0.05


def beranda(m):
    ZB, XB = -ZL - 2.45, XL + 2.45                              # tepi luar dek
    zakhir = 3.45
    # papan lantai: depan tegak lurus dinding, samping juga; bertemu di sudut dengan papan tepi
    m.aus = 0.24
    lb = 0.118
    x = -XL + lb / 2
    while x < XB - 0.14:
        z1 = -ZL if x < XL - 0.02 else -ZL - 0.002
        jalur = 0.42 if abs(x) < 0.9 else 0.2
        m.aus = jalur * m.rng.uniform(0.75, 1.25)
        c = m.rng.uniform(-0.001, 0.001)
        m.kotak(DUNIA, (x, LT - 0.014 + c, (ZB + 0.02 + z1) / 2), (lb - 0.005, 0.028, z1 - ZB - 0.02), "kayu_cat", DEK, b=0.004, tanpa="yZ", ragam=0.05)
        x += lb
    z = -ZL + lb / 2 + 0.004
    while z < zakhir:
        m.aus = 0.2 * m.rng.uniform(0.75, 1.25)
        c = m.rng.uniform(-0.001, 0.001)
        m.kotak(DUNIA, ((XL + XB - 0.02) / 2, LT - 0.014 + c, z), (XB - 0.02 - XL, 0.028, lb - 0.005), "kayu_cat", DEK, b=0.004, tanpa="yx", ragam=0.05)
        z += lb
    zakhir = z - lb / 2
    # rangka tepi dan kisi bawah
    m.aus = 0.12
    m.kotak(DUNIA, ((XB - XL) / 2, 0.135, ZB + 0.045), (XB + XL - 0.06, 0.17, 0.035), "kayu_cat", LIS, b=0.004)
    m.kotak(DUNIA, (XB - 0.045, 0.135, (ZB + zakhir) / 2), (0.035, 0.17, zakhir - ZB - 0.06), "kayu_cat", LIS, b=0.004)
    m.kotak(DUNIA, ((XL + XB) / 2, 0.135, zakhir - 0.03), (XB - XL - 0.06, 0.17, 0.035), "kayu_cat", LIS, b=0.004)
    m.kotak(DUNIA, (-XL + 0.02, 0.135, (ZB - ZL) / 2), (0.035, 0.17, 2.4), "kayu_cat", LIS, b=0.004)
    # anak tangga
    m.aus = 0.34
    for z0, y in ((ZB - 0.16, 0.125),):
        for k in range(2):
            m.kotak(DUNIA, (0, y - 0.016, z0 - 0.075 + 0.15 * k), (2.52, 0.032, 0.143), "kayu_cat", DEK, b=0.006, tanpa="y", ragam=0.05)
        m.kotak(DUNIA, (0, y / 2 - 0.05, z0 - 0.12), (2.46, y + 0.06, 0.03), "kayu_cat", LIS, b=0.004)
        for sx in (-1, 1):
            m.kotak(DUNIA, (sx * 1.25, y / 2 - 0.04, z0), (0.05, y + 0.06, 0.31), "kayu_cat", LIS, b=0.005)
    # tiang
    tiang = [(x, -7.5, "x") for x in (-7.05, -3.9, -1.3, 1.3, 3.9, 9.5)] + [(9.5, z, "z") for z in (-2.2, 0.6, 3.4)]
    HB = 2.74
    for x, z, _ in tiang:
        m.aus = 0.11
        K = lambda c, u, b=0.004, **k: m.kotak(DUNIA, (x, c, z), u, "kayu_cat", LIS, b=b, **k)
        K((LT + HB) / 2, (0.145, HB - LT, 0.145), 0.014, serat=1, tanpa="yY")
        K(LT + 0.12, (0.19, 0.24, 0.19), 0.005, serat=1, tanpa="y")
        K(LT + 0.255, (0.172, 0.030, 0.172), 0.010)
        K(LT + 0.98, (0.168, 0.030, 0.168), 0.010)
        K(HB - 0.24, (0.168, 0.026, 0.168), 0.009)
        K(HB - 0.045, (0.20, 0.09, 0.20), 0.006, serat=0, tanpa="Y")
        K(HB - 0.115, (0.178, 0.05, 0.178), 0.018)
    # balok
    m.aus = 0.06
    m.kotak(DUNIA, ((XB - XL) / 2 - 0.02, HB + 0.11, -7.5), (XB + XL - 0.02, 0.22, 0.15), "kayu_cat", LIS, b=0.006, tanpa="Y")
    m.kotak(DUNIA, (9.5, HB + 0.11, (-7.42 + 3.5) / 2), (0.15, 0.22, 7.42 + 3.5), "kayu_cat", LIS, b=0.006, tanpa="Yz")
    # sokongan lengkung di kiri kanan tiap tiang
    def sokong(x, z, arah):
        a = np.linspace(0, math.pi / 2, 9)
        c = np.array([0.42, -0.42])
        L1 = c + np.stack([-0.42 * np.sin(a), 0.42 * np.cos(a)], 1) * 0.86
        L0 = c + np.stack([-0.42 * np.sin(a), 0.42 * np.cos(a)], 1) * 1.0
        ar = np.asarray(arah, float)
        tb = 0.022
        ez = satuan(np.cross(ar, (0, 1, 0)))
        o = np.array([x, HB - 0.0, z]) + ar * 0.07
        t3 = lambda q, s: o + q[:, :1] * ar + q[:, 1:] * np.array([0, 1.0, 0]) + ez * tb * s
        for s_ in (-1, 1):
            P = np.stack([t3(L1, s_), t3(L0, s_)], 0)
            P = P if s_ < 0 else P[:, ::-1]
            m.petak(P, "kayu_cat", LIS, "u", (0, 0, 1, 1), N=ez * s_)
        pusat = o + c[0] * ar + np.array([0, c[1], 0])
        for Q, sg in ((L0, 1), (L1, -1)):
            P = np.stack([t3(Q, -1), t3(Q, 1)], 0)
            n = np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0])
            if n @ ((P[0, 0] - pusat) * sg) < 0:
                P = P[:, ::-1]
            m.petak(P, "kayu_cat", LIS, "u", (0, 0, 1, 1))
    m.lod = 1
    for x, z, s_ in tiang:
        if s_ == "x":
            if x > -7:
                sokong(x, z, (-1, 0, 0))
            if x < 9:
                sokong(x, z, (1, 0, 0))
        if s_ == "z" or x > 9:
            if z > -7:
                sokong(x, z, (0, 0, -1))
            if z < 3:
                sokong(x, z, (0, 0, 1))
    m.lod = None
    # pagar
    def pagar(a, b):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        r = Rangka((*((a + b) / 2)[:1], 0, ((a + b) / 2)[1]), (b[0] - a[0], 0, b[1] - a[1]))
        m.aus = 0.16
        m.kotak(r, (0, LT + 0.905, 0), (L, 0.030, 0.088), "kayu_cat", LIS, b=0.009, tanpa="xX")
        m.kotak(r, (0, LT + 0.872, 0), (L, 0.036, 0.046), "kayu_cat", LIS, b=0.004, tanpa="xXY")
        m.kotak(r, (0, LT + 0.115, 0), (L, 0.050, 0.046), "kayu_cat", LIS, b=0.006, tanpa="xX")
        n = int(round(L / 0.112))
        m.aus = 0.10
        for i in range(n):
            x = -L / 2 + (i + 0.5) * L / n
            m.kotak(r, (x, LT + 0.497, 0), (0.030, 0.716, 0.030), "kayu_cat", LIS, b=0.004, tanpa="yY", ragam=0.02)
    hx = 0.073
    for x0, x1 in ((-7.05, -3.9), (-3.9, -1.3), (1.3, 3.9), (3.9, 9.5)):
        if x1 - x0 > 4:
            xm = (x0 + x1) / 2
            m.kotak(DUNIA, (xm, LT + 0.43, -7.5), (0.075, 0.86, 0.075), "kayu_cat", LIS, b=0.006, serat=1, tanpa="yY")
            pagar((x0 + hx, -7.5), (xm - 0.037, -7.5))
            pagar((xm + 0.037, -7.5), (x1 - hx, -7.5))
        else:
            pagar((x0 + hx, -7.5), (x1 - hx, -7.5))
    zz = [-7.5, -4.85, -2.2, 0.6, 3.4]
    m.kotak(DUNIA, (9.5, LT + 0.43, -4.85), (0.075, 0.86, 0.075), "kayu_cat", LIS, b=0.006, serat=1, tanpa="yY")
    for i, (z0, z1) in enumerate(zip(zz[:-1], zz[1:])):
        pagar((9.5, z0 + (hx if i != 1 else 0.037)), (9.5, z1 - (hx if i != 0 else 0.037)))
    pagar((-7.05, -7.5 + hx), (-7.05, -ZL - 0.02))
    # atap beranda: seng, jurai di sudut
    yw, ye, zd = 3.30, 3.12, 2.85                                # tinggi di dinding, di tepi, lebar datar
    n = satuan((0, zd, 0)) ; kem = math.hypot(zd, yw - ye)
    xk, xr = -XL - 0.42, XL + zd
    L = kem
    # lereng depan: tepi di z = -ZL - zd
    def pot_d(x):
        xx = xr - x                                             # eu = -x dari kanan ke kiri
        return (0.0, L if xx <= XL else L * (1 - (xx - XL) / zd))
    atap_seng(m, (xr, ye, -ZL - zd), (-1, 0, 0), (0, yw - ye, zd), xr - xk, L, potong=pot_d)
    zb = zakhir + 0.40
    W = zb + ZL + zd
    def pot_s(x):
        z_ = zb - x
        return (0.0, L if z_ >= -ZL else L * (1 - (-ZL - z_) / zd))
    atap_seng(m, (xr, ye, zb), (0, 0, -1), (-zd, yw - ye, 0), W, L, potong=pot_s)
    # jurai
    a, b = np.array([xr, ye + 0.012, -ZL - zd]), np.array([XL, yw + 0.012, -ZL])
    m.sapu([a, (a + b) / 2, b], 0.032, 10, "seng_cat", SENG)
    # lisplang, plafon papan, rangka tepi
    m.aus = 0.08
    m.kotak(DUNIA, ((xk + xr) / 2, ye - 0.085, -ZL - zd + 0.03), (xr - xk - 0.04, 0.14, 0.024), "kayu_cat", LIS, b=0.004)
    m.kotak(DUNIA, (xr - 0.03, ye - 0.085, (zb - ZL - zd) / 2), (0.024, 0.14, zb + ZL + zd - 0.04), "kayu_cat", LIS, b=0.004)
    for (cx, cz, ux, uz) in (((xk + 0.03), -ZL - zd / 2, 0.024, zd - 0.04), (XL + zd / 2, zb - 0.03, zd - 0.04, 0.024)):
        m.kotak(DUNIA, (cx, ye - 0.03, cz), (ux, 0.22, uz), "kayu_cat", LIS, b=0.004)
    yp = HB + 0.215
    lbp = 0.088
    m.aus = 0.03
    k = int((ZL + zd - 0.05 - ZL) / lbp)
    for i in range(k):
        z = -ZL - lbp * (i + 0.5)
        P = np.array([[[xk + 0.04, yp, z - lbp / 2 + 0.002], [xr - 0.04, yp, z - lbp / 2 + 0.002]], [[xk + 0.04, yp, z + lbp / 2 - 0.002], [xr - 0.04, yp, z + lbp / 2 - 0.002]]])
        m.petak(P, "kayu_cat", PLAFON, "u", (0, 0, 1, 1), N=np.array([0, -1.0, 0]), ragam=0.02)
        x = XL + lbp * (i + 0.5)
        P = np.array([[[x - lbp / 2 + 0.002, yp, -ZL], [x + lbp / 2 - 0.002, yp, -ZL]], [[x - lbp / 2 + 0.002, yp, zb - 0.04], [x + lbp / 2 - 0.002, yp, zb - 0.04]]])
        m.petak(P, "kayu_cat", PLAFON, "v", (1, 1, 0, 0), N=np.array([0, -1.0, 0]), ragam=0.02)
    P = np.array([[[xk + 0.03, yp + 0.012, -ZL - zd + 0.04], [xr - 0.03, yp + 0.012, -ZL - zd + 0.04]], [[xk + 0.03, yp + 0.012, -ZL], [xr - 0.03, yp + 0.012, -ZL]]])
    m.petak(P, "kayu_tua", (90, 90, 90), N=np.array([0, -1.0, 0]), rapat=0.2)
    # lampu beranda di samping pintu
    r = MUKA["depan"][0]
    m.aus = 0.1
    m.kotak(r, (-1.18, 2.05, 0.035), (0.10, 0.20, 0.03), "besi", (255, 255, 255), b=0.005)
    m.sapu([r((-1.18, 2.10, 0.04)), r((-1.18, 2.15, 0.10)), r((-1.18, 2.13, 0.155))], 0.009, 8, "besi", (255, 255, 255))
    l = Rangka(r((-1.18, 1.93, 0.155)))
    m.bubut(l, [(0.002, 0.19), (0.03, 0.185), (0.085, 0.13), (0.09, 0.122)][::-1], 14, "besi", (255, 255, 255))
    m.bubut(l, [(0.002, -0.01), (0.036, 0.0), (0.046, 0.05), (0.040, 0.10), (0.030, 0.128)], 12, "nyala", (255, 206, 140))
    # keset
    m.aus = 0.3
    m.kotak(DUNIA, (0, LT + 0.010, -ZL - 0.45), (0.95, 0.018, 0.55), "kain", (92, 74, 52), b=0.004, tanpa="y")


def pintu(m):
    r = MUKA["depan"][0]
    x0, x1, y0, y1 = PINTU_L
    w = x1 - x0
    m.aus = 0.10
    K = lambda c, u, **k: m.kotak(r, c, u, "kayu_cat", k.pop("warna", LIS), **k)
    for sx in (-1, 1):
        K((sx * (w / 2 + 0.06), (y0 + y1) / 2, 0.020), (0.12, y1 - y0, 0.036), b=0.004, tanpa="z")
        K((sx * (w / 2 - 0.02), (y0 + y1) / 2, -0.15), (0.04, y1 - y0, 0.30), b=0.003, serat=1, tanpa="zZ")
        K((sx * (w / 2 - 0.05), (y0 + y1) / 2, -0.19), (0.022, y1 - y0, 0.04), b=0.003, serat=1)
    K((0, y1 + 0.08, 0.022), (w + 0.28, 0.16, 0.042), b=0.005, tanpa="z")
    K((0, y1 + 0.172, 0.038), (w + 0.36, 0.026, 0.085), b=0.006, tanpa="z")
    K((0, y1 - 0.02, -0.15), (w, 0.04, 0.30), b=0.003, serat=0, tanpa="zZ")
    m.aus = 0.5
    m.kotak(r, (0, y0 + 0.012, -0.13), (w, 0.03, 0.36), "kayu_lantai", (200, 190, 180), b=0.008, serat=0, tanpa="y")
    # daun pintu terbuka 90 derajat ke dalam, engsel di sisi +s
    W, H = 1.46, y1 - y0 - 0.06
    d = Rangka((0.735, y0 + 0.02 + H / 2, -4.99 + W / 2 + 0.12), (0, 0, 1))                             # muka daun menghadap -x (ke ruang)
    m.dalam = 1.0
    m.aus = 0.12
    P = lambda c, u, **k: m.kotak(d, c, u, "kayu_cat", PINTU, **k)
    sl, tb = 0.115, 0.044
    for sx in (-1, 0, 1):
        P((sx * (W - sl) / 2, 0, 0), (sl if sx else sl * 0.9, H, tb), b=0.004)
    rel = [(-H / 2 + 0.11, 0.22), (-0.12, 0.17), (H / 2 - 0.42, 0.10), (H / 2 - 0.06, 0.12)]
    for yy, hh in rel:
        for sx in (-1, 1):
            P((sx * W / 4, yy, 0), (W / 2 - sl * 0.97, hh, tb), b=0.004, tanpa="xX", serat=0)
    for (ya, ha), (yb, hb) in zip(rel[:-1], rel[1:]):
        c0, c1 = ya + ha / 2, yb - hb / 2
        for sx in (-1, 1):
            P((sx * W / 4, (c0 + c1) / 2, 0), (W / 2 - sl * 0.97, c1 - c0, 0.014), b=0.0, serat=1)
            P((sx * W / 4, (c0 + c1) / 2, 0), (W / 2 - sl * 0.97 - 0.07, c1 - c0 - 0.07, 0.030), b=0.013, serat=1)
    for yy in (-H * 0.38, 0.05, H * 0.38):
        m.sapu([d((-W / 2 - 0.006, yy - 0.05, 0.022)), d((-W / 2 - 0.006, yy + 0.05, 0.022))], 0.007, 8, "besi", (255, 255, 255), tutup=True)
    for sz in (-1, 1):
        k = Rangka(d((W / 2 - 0.07, -0.10, sz * tb / 2)), d.R[:, 0], d.R[:, 2] * sz)
        m.bubut(k, [(0.032, 0.0), (0.032, 0.004), (0.012, 0.010), (0.011, 0.030), (0.027, 0.042), (0.030, 0.056), (0.022, 0.068), (0.001, 0.072)], 16, "galvanis", (214, 170, 96))
    m.dalam = 0.0


def kulit(m):
    # fondasi batu
    m.aus = 0.1
    for n, (r, W, _) in MUKA.items():
        P = np.array([[[-W / 2 - 0.05, -0.55, 0.045], [W / 2 + 0.05, -0.55, 0.045]], [[-W / 2 - 0.05, LT + 0.0, 0.045], [W / 2 + 0.05, LT + 0.0, 0.045]]])
        m.petak(r(P), "batu", (255, 255, 255), "u", (0, 0, 0, 0))
        m.kotak(r, (0, LT + 0.03, 0.035), (W + 0.12, 0.055, 0.09), "kayu_cat", LIS, b=0.006, tanpa="z")          # papan air
        m.kotak(r, (0, LT + 0.11, 0.012), (W, 0.12, 0.024), "kayu_cat", LIS, b=0.003, tanpa="z")
    for n, (r, W, bolong) in MUKA.items():
        samping = n in ("kanan", "kiri")
        lb = [(q[0], q[1], q[2], q[3]) for q in bolong]
        papan_dinding(m, r, W, lb, samping)
        for q in bolong:
            if q is PINTU_L:
                continue
            lt2 = q[2] > 3
            jendela(m, r, q, gorden=0.30 if not lt2 else m.rng.choice([0.30, 0.38, 0.43]), ruang=0.35 if lt2 else 1.0)
        # papan sudut
        m.aus = 0.10
        ya, yb = LT + 0.17, (bidang_atap(ZL) - 0.12)
        for sx in (-1, 1):
            m.kotak(r, (sx * (W / 2 - 0.045), (ya + yb) / 2, 0.018), (0.13, yb - ya, 0.034), "kayu_cat", LIS, b=0.004, serat=1, tanpa="z")
        if not samping:
            m.kotak(r, (0, 5.52, 0.016), (W, 0.20, 0.030), "kayu_cat", LIS, b=0.004, tanpa="z")
    m.aus = 0.05


def atap(m):
    LX, ZE = XL + 0.50, 5.70
    Lr = ZE / math.cos(math.radians(35))
    ye = bidang_atap(ZE)
    atap_seng(m, (LX, ye, -ZE), (-1, 0, 0), (0, TAN, 1), 2 * LX, Lr)
    atap_seng(m, (-LX, ye, ZE), (1, 0, 0), (0, TAN, -1), 2 * LX, Lr)
    # bubungan
    m.aus = 0.14
    for s_ in (-1, 1):
        r = Rangka((0, 9.30 + 0.030, 0), (-s_ * -1, 0, 0), (0, TAN, -s_))
        m.kotak(r, (0, -0.075, 0.002), (2 * LX + 0.03, 0.17, 0.008), "seng_cat", SENG, b=0.002)
    m.sapu([(-LX - 0.015, 9.335, 0), (0, 9.335, 0), (LX + 0.015, 9.335, 0)], 0.022, 10, "seng_cat", SENG, tutup=True)
    c, s = math.cos(math.radians(35)), math.sin(math.radians(35))
    for sz in (-1, 1):
        ev = np.array([0, s, -sz * c])
        # papan bawah atap (terlihat dari bawah) dan kasau
        r = Rangka((0, ye, sz * ZE), (sz, 0, 0), ev)
        m.aus = 0.03
        for i in range(8):
            v0 = 0.03 + i * 0.105
            P = np.array([[[LX - 0.02, v0, -0.045], [-LX + 0.02, v0, -0.045]], [[LX - 0.02, v0 + 0.102, -0.045], [-LX + 0.02, v0 + 0.102, -0.045]]])
            m.petak(r(P), "kayu_cat", LIS, "u", (0, 0, 1, 1), ragam=0.02, rapat=0.7)
        P = np.array([[[LX - 0.02, 0.0, -0.040], [-LX + 0.02, 0.0, -0.040]], [[LX - 0.02, Lr, -0.040], [-LX + 0.02, Lr, -0.040]]])
        m.petak(r(P), "kayu_tua", (170, 170, 170), "u", (0, 0, 0, 0), rapat=0.25)
        n = 25
        m.lod = 1
        for i in range(n):
            x = -LX + 0.35 + i * (2 * LX - 0.7) / (n - 1)
            m.kotak(r, (x, 0.36, -0.105), (0.045, 0.70, 0.12), "kayu_cat", LIS, b=0.004, serat=1, tanpa="ZY")
        m.lod = None
        # lisplang
        m.aus = 0.10
        m.kotak(r.geser((0, 0, 0)), (0, -0.012, -0.075), (2 * LX, 0.024, 0.15), "kayu_cat", LIS, b=0.004)
        # papan tepi pelana di kedua ujung
        for sx in (-1, 1):
            m.kotak(r, (sx * (LX - 0.012), Lr / 2, -0.090), (0.026, Lr + 0.01, 0.19), "kayu_cat", LIS, b=0.004, serat=1, tanpa="Z")
            m.kotak(r, (sx * (LX + 0.004), Lr / 2, -0.010), (0.022, Lr, 0.055), "seng_cat", SENG, b=0.003, serat=1)
            for k in range(5):                                      # papan bawah tritisan pelana
                x = sx * (XL + 0.05 + k * 0.095)
                P = np.array([[[x + 0.045, 0.85, -0.05], [x - 0.045, 0.85, -0.05]], [[x + 0.045, Lr, -0.05], [x - 0.045, Lr, -0.05]]])
                m.petak(r(P), "kayu_cat", LIS, "v", (1, 1, 0, 0), ragam=0.02, rapat=0.7)
        # talang setengah lingkaran dan pipa turun
        m.aus = 0.12
        a = np.linspace(math.pi, 2 * math.pi, 11)
        pr = np.concatenate([np.stack([np.cos(a), np.sin(a)], 1) * 0.062, np.stack([np.cos(a[::-1]), np.sin(a[::-1])], 1) * 0.057]) + 0
        zt, yt = sz * (ZE + 0.075), ye - 0.035
        m.sapu([(-LX, yt, zt), (0, yt - 0.004, zt), (LX, yt - 0.012, zt)], 1.0, 0, "seng_cat", LIS, serat="v", profil=pr)
        for sx in (-1, 1):
            pp = np.concatenate([[[sx * LX, yt - 0.004, zt]] * 1, np.stack([np.full(11, sx * LX), yt - 0.004 + 0.06 * np.sin(a), zt + 0.06 * np.cos(a)], 1)])
            P = np.stack([np.broadcast_to([sx * LX, yt - 0.004, zt], (11, 3)), pp[1:]], 0)
            m.petak(P if sx * 1 > 0 else P[:, ::-1], "seng_cat", LIS, "u", (0, 0, 0, 1))
        m.lod = 1
        for i in range(17):
            x = -LX + 0.3 + i * (2 * LX - 0.6) / 16
            q = np.stack([np.full(9, x), yt + 0.066 * np.sin(np.linspace(math.pi, 2 * math.pi, 9)), zt + 0.066 * np.cos(np.linspace(math.pi, 2 * math.pi, 9))], 1)
            m.sapu(q, 1.0, 0, "besi", (255, 255, 255), profil=np.array([[-0.012, 0.001], [0.012, 0.001], [0.012, -0.001], [-0.012, -0.001], [-0.012, 0.001]]))
        m.lod = None
        for sx in (-1, 1):
            x = sx * (XL - 0.16)
            zw = sz * (ZL + 0.075)
            alas = 0.10 if sz > 0 else 3.42
            j = [(x, yt - 0.05, zt), (x, yt - 0.14, zt - sz * 0.01), (x, yt - 0.26, (zt + zw) / 2), (x, yt - 0.40, zw), (x, yt - 0.55, zw)]
            j += [(x, y, zw) for y in np.linspace(yt - 0.9, alas + 0.22, 5)] + [(x, alas + 0.09, zw + sz * 0.03), (x, alas + 0.02, zw + sz * 0.16), (x, alas, zw + sz * 0.24)]
            m.sapu(j, 0.037, 12, "seng_cat", LIS)
            for y in np.linspace(yt - 0.7, alas + 0.4, 3 if sz > 0 else 2):
                m.kotak(DUNIA, (x, y, zw - sz * 0.01), (0.105, 0.022, 0.092), "seng_cat", LIS, b=0.003)
    # papan lereng di dinding pelana
    for sx in (-1, 1):
        for sz in (-1, 1):
            v = np.array([0, -s, sz * c])
            nrm = np.array([0, -c, -sz * s])
            o = np.array([sx * XL, 9.30, 0])
            A, B = o + v * 0.0 + nrm * 0.06, o + v * 6.15 + nrm * 0.06
            C, D = o + v * 0.0 + nrm * 0.24 + np.array([0, 0, 0]), o + v * 6.15 + nrm * 0.24
            off = np.array([sx * 0.032, 0, 0])
            P = np.array([[C + off, D + off], [A + off, B + off]])
            P[0, 0] = o + np.array([0, -0.24 / c, 0]) + off
            P[1, 0] = o + np.array([0, -0.06 / c, 0]) + off
            if np.dot(np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]), off) < 0:
                P = P[:, ::-1]
            m.petak(P, "kayu_cat", LIS, "u", (0, 0, 1, 1))
            Q = np.array([[C, D], [C + off, D + off]])
            Q[:, 0] = [o + np.array([0, -0.24 / c, 0]), o + np.array([0, -0.24 / c, 0]) + off]
            if np.dot(np.cross(Q[0, 1] - Q[0, 0], Q[1, 0] - Q[0, 0]), nrm) < 0:
                Q = Q[:, ::-1]
            m.petak(Q, "kayu_cat", LIS, "u", (0, 0, 1, 1), rapat=0.6)


def cerobong(m):
    x, z = 4.5, 1.4
    m.aus = 0.1
    def lapis(y0, y1, u):
        m.kotak(DUNIA, (x, (y0 + y1) / 2, z), (u, y1 - y0, u), "bata", (255, 255, 255), b=0.004, serat=0, geser=(0.0, 0.0))
    lapis(4.9, 9.62, 0.90)
    for i, u in enumerate((0.96, 1.02, 1.08, 1.02)):
        lapis(9.62 + i * 0.07875, 9.62 + (i + 1) * 0.07875 - 0.002, u)
    # tudung beton miring dan dua pipa tanah liat
    y = 9.94
    P = np.array([(0.56, 0.0), (0.56, 0.05), (0.30, 0.13)])
    for k in range(4):
        r = Rangka((x, y, z), (math.cos(k * math.pi / 2), 0, math.sin(k * math.pi / 2)))
        for (a, ya), (b, yb) in zip(P[:-1], P[1:]):
            m.petak(r(np.array([[[-a, ya, a], [a, ya, a]], [[-b, yb, b], [b, yb, b]]])), "beton", (255, 255, 255), "u", (1, 1, 1, 1))
    m.petak(np.array([[[x - 0.3, y + 0.13, z + 0.3], [x + 0.3, y + 0.13, z + 0.3]], [[x - 0.3, y + 0.13, z - 0.3], [x + 0.3, y + 0.13, z - 0.3]]]), "beton", (255, 255, 255))
    for dx in (-0.15, 0.15):
        m.bubut(Rangka((x + dx, y + 0.11, z)), [(0.115, 0.0), (0.108, 0.16), (0.122, 0.17), (0.122, 0.20), (0.092, 0.20), (0.088, 0.02)], 18, "beton", (196, 112, 74))
    # lis seng anti bocor di kaki cerobong
    m.aus = 0.2
    yb = bidang_atap(z)
    c, s = math.cos(math.radians(35)), math.sin(math.radians(35))
    r = Rangka((x, yb, z), (1, 0, 0), (0, s, -c))
    h = 0.45 / c
    m.kotak(r, (0, -h - 0.09, 0.006), (1.10, 0.20, 0.008), "galvanis", (255, 255, 255), b=0.002)
    m.kotak(r, (0, h + 0.09, 0.006), (1.10, 0.20, 0.008), "galvanis", (255, 255, 255), b=0.002)
    for sx in (-1, 1):
        for i in range(6):
            v = -h + (i + 0.5) * 2 * h / 6
            m.kotak(r, (sx * 0.50, v, 0.010), (0.11, 2 * h / 6 + 0.03, 0.006), "galvanis", (255, 255, 255), b=0.002)
            m.kotak(DUNIA, (x + sx * 0.454, yb + v * s + 0.09, z - v * c), (0.006, 0.19, 0.16), "galvanis", (255, 255, 255), b=0.002)


BUKU = [(110, 40, 34), (36, 58, 84), (46, 70, 50), (138, 104, 58), (72, 48, 36), (150, 138, 116), (40, 40, 46), (122, 72, 40), (86, 92, 96), (98, 30, 44), (52, 84, 92), (168, 150, 104), (64, 56, 82)]


def dalam(m):
    m.dalam = 1.0
    xi, zi, yp = XL - 0.30, ZL - 0.30, 3.0
    # lantai papan 14 cm
    z = -zi
    m.rapat = 0.55
    while z < zi - 0.01:
        x = -xi - m.rng.uniform(0, 2.0)
        while x < xi:
            p = m.rng.uniform(1.6, 3.6)
            a, b = max(x, -xi), min(x + p, xi)
            if b - a > 0.05:
                y = LT + m.rng.uniform(-0.0008, 0.0008)
                m.aus = 0.30
                m.kotak(DUNIA, ((a + b) / 2, y - 0.01, z + 0.07), (b - a - 0.0012, 0.02, 0.1385), "kayu_lantai", (236, 226, 214), b=0.0022, serat=0, tanpa="yxX", ragam=0.10)
            x += p
        z += 0.14
    # dinding plester lantai 1, dengan papan rendah dan lis
    KM = {"depan": Rangka((0, 0, -zi), (1, 0, 0)), "belakang": Rangka((0, 0, zi), (-1, 0, 0)), "kanan": Rangka((xi, 0, 0), (0, 0, 1)), "kiri": Rangka((-xi, 0, 0), (0, 0, -1))}
    for n, r in KM.items():
        _, W, bolong = MUKA[n]
        W = 2 * xi if n in ("depan", "belakang") else 2 * zi
        bl = [(-q[1], -q[0], q[2], q[3]) for q in bolong]
        b1 = [q for q in bl if q[2] < 3]
        b2 = [q for q in bl if 3 < q[2] < 6]
        b3 = [q for q in bl if q[2] > 6]
        m.rapat, m.aus = 0.6, 0.03
        m.lubang(r, W, yp - LT, b1, "plester", (246, 232, 204), y0=LT)
        m.rapat = 0.18
        m.lubang(r, W, 2.55, b2, "plester", (214, 206, 196), y0=3.25)
        if b3:
            m.lubang(r, 4.4, 1.6, b3, "kayu_tua", (190, 180, 170), y0=6.0)
        m.rapat, m.aus = 0.5, 0.06
        for a, b in ((-W / 2, W / 2),) if n != "depan" else ((-W / 2, -0.93), (0.93, W / 2)):
            m.kotak(r, ((a + b) / 2, LT + 0.075, 0.010), (b - a, 0.15, 0.020), "kayu_cat", LIS, b=0.005, tanpa="z")
            m.kotak(r, ((a + b) / 2, LT + 0.013, 0.026), (b - a, 0.024, 0.018), "kayu_cat", LIS, b=0.008, tanpa="z")
        m.kotak(r, (0, yp - 0.045, 0.016), (W, 0.09, 0.032), "kayu_cat", LIS, b=0.014, tanpa="z")
    # plafon papan, lantai 2, plafon 2
    k = int(2 * zi / 0.10)
    m.rapat = 0.4
    for i in range(k):
        z0 = -zi + i * 0.10
        P = np.array([[[-xi, yp, z0 + 0.002], [xi, yp, z0 + 0.002]], [[-xi, yp, z0 + 0.098], [xi, yp, z0 + 0.098]]])
        m.petak(P, "kayu_cat", (214, 208, 192), "u", (0, 0, 1, 1), N=np.array([0, -1.0, 0]), ragam=0.02)
    m.rapat = 0.12
    for y, up in ((3.25, 1), (5.78, -1), (6.0, 1)):
        zz = zi if y < 5.9 else 4.3
        P = np.array([[[-xi, y, zz * up], [xi, y, zz * up]], [[-xi, y, -zz * up], [xi, y, -zz * up]]])
        m.petak(P, "kayu_lantai" if up > 0 else "plester", (210, 200, 190), N=np.array([0, float(up), 0]))
    for y, up in ((LT - 0.035, 1), (yp + 0.03, -1)):            # penutup gelap di balik celah papan
        P = np.array([[[-xi - 0.2, y, (zi + 0.2) * up], [xi + 0.2, y, (zi + 0.2) * up]], [[-xi - 0.2, y, -(zi + 0.2) * up], [xi + 0.2, y, -(zi + 0.2) * up]]])
        m.petak(P, "kayu_tua", (40, 32, 26), N=np.array([0, float(up), 0]))
    # rak buku besar di dinding belakang
    m.rapat, m.aus = 0.9, 0.16
    RAK = (120, 84, 54)
    r = Rangka((-3, LT, 4.4), (-1, 0, 0))                                                                   # menghadap ke dalam (-z)
    W, H, D = 3.5, 2.2, 0.55
    K = lambda c, u, **k_: m.kotak(r, c, u, "kayu_lantai", RAK, **k_)
    kol = 4
    for i in range(kol + 1):
        K((-W / 2 + 0.017 + i * (W - 0.034) / kol, H / 2, 0), (0.034, H, D * 0.72), b=0.004, serat=1)
    K((0, H / 2, -D * 0.34), (W, H, 0.016), b=0.0, serat=1)
    K((0, H + 0.03, 0.01), (W + 0.10, 0.06, D * 0.80), b=0.014)
    K((0, 0.05, 0.0), (W, 0.10, D * 0.74), b=0.004)
    rak = [0.11, 0.55, 0.93, 1.28, 1.60, 1.90]
    for y in rak:
        for i in range(kol):
            K((-W / 2 + (i + 0.5) * (W - 0.034) / kol + 0.017 * 0, y, 0), ((W - 0.034) / kol - 0.03, 0.024, D * 0.70), b=0.003, tanpa="xX")
    m.rapat = 0.6
    for j, y in enumerate(rak):
        tg = (rak[j + 1] if j + 1 < len(rak) else H) - y - 0.03
        for i in range(kol):
            xa = -W / 2 + 0.036 + i * (W - 0.034) / kol
            xb = xa + (W - 0.034) / kol - 0.038
            x = xa + 0.002
            while x < xb - 0.02:
                if m.rng.random() < 0.05:
                    x += m.rng.uniform(0.04, 0.14)
                    continue
                t = m.rng.uniform(0.014, 0.046)
                if x + t > xb:
                    break
                h = min(tg - 0.015, m.rng.uniform(0.17, 0.30))
                dl = m.rng.uniform(0.13, 0.20)
                w = np.array(BUKU[m.rng.integers(len(BUKU))]) * m.rng.uniform(0.8, 1.2)
                miring = m.rng.uniform(0.10, 0.2) if m.rng.random() < 0.05 else 0.0
                if x + t + h * math.sin(miring) > xb:
                    miring = 0.0
                q = Rangka(r((x + t / 2 + h / 2 * math.sin(miring), y + 0.012 + h / 2, 0.17 - dl / 2)), r.R @ np.array([math.cos(miring), -math.sin(miring), 0]), r.R @ np.array([math.sin(miring), math.cos(miring), 0]))
                m.aus = m.rng.uniform(0.02, 0.2)
                m.kotak(q, (0, 0, 0), (t, h, dl), "kain", w, b=0.0022, serat=1, tanpa="zy")
                m.lod = 0
                m.kotak(q, (0, 0.001, -0.002), (t - 0.005, h - 0.002, dl - 0.006), "kertas", (255, 255, 255), b=0, tanpa="xXzyZ")
                for f in ((0.30, 0.36) if m.rng.random() < 0.6 else ()):                                    # garis punggung buku
                    m.kotak(q, (0, h * f, dl / 2), (t * 0.98, 0.003, 0.0012), "galvanis", (206, 170, 90), b=0, tanpa="xXzyY")
                m.lod = None
                x += t + 0.0015 + h * math.sin(miring)
    # meja
    m.rapat, m.aus = 0.9, 0.22
    r = Rangka((2, LT, 1), (1, 0, 0))
    MJ = (150, 116, 84)
    K = lambda c, u, **k_: m.kotak(r, c, u, "kayu_lantai", k_.pop("w", MJ), **k_)
    for i in range(6):
        K((0, 0.765, -0.5 + i * 0.2), (2.0, 0.034, 0.1985), b=0.004, serat=0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            K((sx * 0.92, 0.374, sz * 0.52), (0.07, 0.748, 0.07), b=0.008, serat=1, tanpa="Y")
        K((sx * 0.92, 0.68, 0), (0.028, 0.13, 0.98), b=0.003, tanpa="zZ")
    for sz in (-1, 1):
        K((0, 0.68, sz * 0.52), (1.78, 0.13, 0.028), b=0.003, tanpa="xX")
    for sx in (-1, 0, 1):
        K((sx * 0.58, 0.68, -0.538), (0.50, 0.10, 0.018), b=0.004, serat=0, tanpa="Z")
        m.bubut(Rangka(r((sx * 0.58, 0.68, -0.547)), (1, 0, 0), (0, 0, -1)), [(0.006, 0), (0.006, 0.012), (0.014, 0.018), (0.012, 0.028), (0.001, 0.031)], 10, "galvanis", (206, 170, 96))
    # di atas meja: buku terbuka, tumpukan kertas, lampu
    m.aus = 0.05
    for i in range(5):
        a = m.rng.uniform(-0.12, 0.12)
        m.kotak(Rangka(r((-0.55, 0.785 + i * 0.003, 0.05)), (math.cos(a), 0, math.sin(a))), (0, 0, 0), (0.21, 0.002, 0.297), "kertas", (255, 255, 255), b=0, tanpa="y")
    for sx in (-1, 1):
        t = np.linspace(0, 1, 9)
        q = np.stack([sx * t * 0.17, 0.782 + 0.006 + 0.022 * np.sqrt(np.clip(t * (1.25 - t), 0, 1)), 0 * t], 1)
        P = np.stack([q + [0.12, 0, 0.12], q + [0.12, 0, -0.12]], 0)
        m.petak(r(P if sx > 0 else P[:, ::-1]), "kertas", (255, 255, 255), "u", (1, 1, 1, 1))
    m.kotak(r, (0.12, 0.785, 0), (0.36, 0.006, 0.26), "kain", (70, 44, 34), b=0.002, tanpa="y")
    l = Rangka(r((0.72, 0.782, 0.22)))
    m.bubut(l, [(0.095, 0.0), (0.095, 0.012), (0.03, 0.03), (0.012, 0.05), (0.010, 0.34)], 20, "galvanis", (176, 140, 80))
    m.bubut(l, [(0.15, 0.27), (0.118, 0.33), (0.075, 0.40), (0.03, 0.42), (0.012, 0.425)], 22, "seng_cat", (38, 74, 58))
    m.bubut(l, [(0.002, 0.285), (0.026, 0.30), (0.032, 0.33), (0.020, 0.37), (0.012, 0.40)], 12, "nyala", (255, 206, 140))
    # lampu gantung
    l = Rangka((-1.2, 2.25, 0.2))
    m.sapu([(-1.2, 2.45, 0.2), (-1.2, 2.72, 0.2), (-1.2, 3.0, 0.2)], 0.004, 6, "besi", (255, 255, 255))
    m.bubut(l, [(0.20, 0.0), (0.195, 0.02), (0.12, 0.10), (0.05, 0.16), (0.03, 0.21), (0.004, 0.215)], 24, "seng_cat", (44, 62, 58))
    m.bubut(l, [(0.002, 0.0), (0.03, 0.012), (0.04, 0.05), (0.02, 0.10)], 12, "nyala", (255, 206, 140))
    m.dalam, m.rapat, m.aus = 0.0, 1.0, 0.05


def kotoran(X, n, q):
    """Kotoran menurut letak: cipratan tanah, lelehan di bawah ambang, kusam di bawah tritisan, karat turun dari cerobong."""
    if q["dalam"]:
        return 0.10 * np.exp(-(X[:, 1] - 0.25) / 0.25)
    y = X[:, 1]
    g = 0.75 * np.exp(-np.maximum(y - 0.02, 0) / 0.30) + 0.10
    if q["k"] == 0 and abs(n[1]) < 0.5:
        for _, (r, W, bolong) in MUKA.items():
            if r.R[:, 2] @ n < 0.8:
                continue
            L = (X - r.o) @ r.R
            if abs(L[:, 2]).max() > 0.2:
                continue
            for (x0, x1, y0, y1) in bolong:
                if y0 < 0.3:
                    continue
                d = y0 - 0.12 - L[:, 1]
                for xs, k in ((x0 - 0.10, 1.0), (x1 + 0.10, 0.9), ((x0 + x1) / 2, 0.35)):
                    lb = 0.028 + 0.02 * np.clip(d, 0, 2)
                    g = g + 0.55 * k * (d > 0) * np.exp(-np.clip(d, 0, 9) / 0.55) * np.exp(-((L[:, 0] - xs) / lb) ** 2)
            g = g + 0.22 * np.exp(-np.clip(bidang_atap(5.15) - 0.1 - L[:, 1], 0, 9) / 0.25) * (abs(n[2]) > 0.5)
    if q["k"] == 2 and n[1] > 0.4:
        d = X[:, 2] - 1.9                                      # turun dari kaki cerobong
        g = g + 0.6 * (d > 0) * (abs(X[:, 0] - 4.5) < 0.62) * np.exp(-np.clip(d, 0, 9) / 1.2) * (y > 5)
        g = g + 0.15 * (0.5 + 0.5 * np.sin(X[:, 0] * 1.7 + np.sin(X[:, 0] * 5.1)))
    if q["k"] == 3:
        g = g + 0.5 * np.clip((y - 9.2) / 0.8, 0, 1)
    if n[1] < -0.5:
        g = g * 0.3
    return g


def buat():
    m = Model(7)
    kulit(m)
    atap(m)
    cerobong(m)
    beranda(m)
    pintu(m)
    dalam(m)
    return m
