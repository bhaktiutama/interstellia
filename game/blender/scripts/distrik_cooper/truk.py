"""Truk pikap tua di halaman Rumah Cooper: 5,2 x 2,0 m, warna #46677f, moncong ke -za (letak sama dengan versi web).

Rancangan sendiri, tanpa merek. Kulit badan dibuat dari penampang melengkung dengan celah pintu dan lengkung roda sungguhan.
"""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka, satuan

NAMA = "Truk"
CAT = (70, 103, 127)
KREM = (206, 200, 184)
GELAP = (30, 30, 31)
PUTIH = (255, 255, 255)
ZR = (-1.70, 1.60)                                           # as roda
RR = 0.40


def xs(y):
    return 0.972 - 0.36 * (y - 0.84) ** 2


def rendah(z):
    for zc in ZR:
        d = abs(z - zc)
        if d < 0.475:
            return max(0.46, 0.40 + math.sqrt(0.475 ** 2 - d * d))
    return 0.46


def bahu(yt, dalam, r=0.075):
    """Titik penampang dari sisi atas ke arah dalam, melengkung."""
    a = np.linspace(0, math.pi / 2, 6)
    xa = xs(yt)
    return [(xa - r * (1 - math.cos(t)), yt + r * math.sin(t)) for t in a] + [(dalam, yt + r + 0.004)]


def sisi(m, sg, z0, z1, yt, atas, n=None, warna=CAT):
    n = n or max(3, int((z1 - z0) / 0.045))
    zz = np.linspace(z0, z1, n + 1)
    k = 9
    P = np.zeros((k + len(atas), n + 1, 3))
    for i, z in enumerate(zz):
        lo = rendah(z)
        for j in range(k):
            y = lo + (yt - lo) * j / k
            P[j, i] = (sg * xs(y), y, z)
        for j, (x, y) in enumerate(atas):
            P[k + j, i] = (sg * x, y, z)
    P = P if sg < 0 else P[:, ::-1]
    m.petak(P, "cat_mobil", warna, "u", (1, 1, 1, 0))
    # bibir dalam celah (tebal pelat)
    for i, nz in ((0, -1), (n, 1)):
        Q = np.stack([P[:, i if sg < 0 else n - i], P[:, i if sg < 0 else n - i] + np.array([-sg * 0.03, 0, 0])], 1)
        N = np.array([0, 0, float(nz)])
        f = np.cross(Q[0, 1] - Q[0, 0], Q[1, 0] - Q[0, 0])
        m.petak(Q if f @ N > 0 else Q[:, ::-1], "cat_mobil", warna, "v", (0, 0, 0, 0), N=N, rapat=0.6)


def roda(m, x, z, sg):
    r = Rangka((x, RR, z), (0, 0, sg * 1.0), (sg * 1.0, 0, 0))              # sumbu y kerangka = keluar
    w = 0.115
    m.aus = 0.05
    p = [(0.225, w - 0.028), (0.245, w - 0.010), (0.30, w), (0.345, w - 0.004), (0.378, w - 0.018), (0.392, w - 0.034)]
    t = [(0.398, 0.066), (0.398, 0.044), (0.388, 0.042), (0.388, 0.032), (0.400, 0.030), (0.400, 0.007), (0.390, 0.005), (0.390, -0.005), (0.400, -0.007), (0.400, -0.030), (0.388, -0.032), (0.388, -0.042), (0.398, -0.044), (0.398, -0.066)]
    b = [(a, -y) for a, y in p[::-1]]
    m.bubut(r, (p + t + b)[::-1], 36, "karet", (225, 225, 225), serat="u")
    m.bubut(r, [(0.02, 0.055), (0.10, 0.050), (0.135, 0.030), (0.185, 0.026), (0.200, 0.046), (0.226, 0.082), (0.236, 0.098), (0.240, 0.094), (0.232, 0.076)][::-1], 32, "cat_mobil", KREM)
    m.bubut(r, [(0.001, 0.112), (0.05, 0.106), (0.088, 0.088), (0.104, 0.062), (0.106, 0.048)][::-1], 28, "krom", PUTIH)
    for i in range(6):
        a = i * math.pi / 3
        q = Rangka(r((0.150 * math.cos(a), 0.028, 0.150 * math.sin(a))), r.R[:, 0], r.R[:, 1])
        m.bubut(q, [(0.012, 0.0), (0.012, 0.012), (0.006, 0.016), (0.001, 0.016)], 6, "galvanis", PUTIH)
    m.bubut(r, [(0.13, -0.02), (0.13, -0.10), (0.02, -0.10)][::-1], 16, "besi", PUTIH)


def kaca(m, P):
    P = np.asarray(P, float)
    n = satuan(np.cross(P[0, 1] - P[0, 0], P[1, 0] - P[0, 0]))
    m.kaca.append((P, n, m.rng.random(2)))


def buat():
    m = Model(41)
    m.aus = 0.03
    YB = 1.06
    for sg in (-1, 1):
        sisi(m, sg, -2.42, -1.245, YB, bahu(YB, 0.79))                       # spatbor depan
        sisi(m, sg, -1.238, -0.130, YB, bahu(YB, 0.86))                      # pintu
        sisi(m, sg, -0.123, 0.40, YB, bahu(YB, 0.86))                        # belakang kabin
        yb = 1.24
        dalam = [(xs(yb) - 0.052 * (1 - math.cos(t)), yb + 0.05 * math.sin(t)) for t in np.linspace(0, math.pi, 9)] + [(xs(yb) - 0.106, 0.74)]
        sisi(m, sg, 0.44, 2.52, yb, dalam)                                   # bak
        # latar gelap di balik celah
        for z0, z1, y1 in ((-2.40, 0.42, 1.10), (0.42, 2.50, 1.20)):
            x = sg * 0.895
            P = np.array([[[x, 0.47, z0], [x, 0.47, z1]], [[x, y1, z0], [x, y1, z1]]])
            if y1 > 1.15:
                continue
            m.petak(P if sg < 0 else P[:, ::-1], "besi", GELAP, rapat=0.3)
        # sudut depan
        a = np.linspace(0, math.pi / 2, 7)
        yy = np.linspace(0.46, YB, 9)
        P = np.zeros((9 + 6, 7, 3))
        at = bahu(YB, 0.79)
        for j in range(15):
            for i, t in enumerate(a):
                if j < 9:
                    x, y = xs(yy[j]), yy[j]
                    turun = 0
                else:
                    x, y = at[min(j - 8, len(at) - 1)]
                rr = 0.11 if j < 9 else 0.11 * math.cos((j - 8) / 6 * math.pi / 2) + 0.004
                P[j, i] = (sg * (x - rr * (1 - math.cos(t))), y, -2.42 - rr * math.sin(t) * 0.95)
        m.petak(P if sg > 0 else P[:, ::-1], "cat_mobil", CAT, "u", (0, 0, 1, 0))
        # bibir lengkung roda dan ruang roda
        for zc in ZR:
            t = np.linspace(-0.10, math.pi + 0.10, 25)
            J = [(sg * (xs(0.40 + 0.475 * math.sin(q)) + 0.006), 0.40 + 0.475 * math.sin(q), zc + 0.475 * math.cos(q)) for q in t]
            m.sapu(J, 0.013, 8, "cat_mobil", CAT)
            P = np.zeros((2, 25, 3))
            for i, q in enumerate(t):
                P[:, i] = [(sg * 0.95, 0.40 + 0.47 * math.sin(q), zc + 0.47 * math.cos(q)), (sg * 0.58, 0.40 + 0.47 * math.sin(q), zc + 0.47 * math.cos(q))]
            m.petak(P if sg > 0 else P[:, ::-1], "besi", (120, 120, 120), rapat=0.5)
            roda(m, sg * 0.86, zc, sg)
        # ambang bawah, tangga kaki, gagang pintu, spion
        m.aus = 0.08
        m.kotak(DUNIA, (sg * 0.90, 0.415, -0.38), (0.16, 0.05, 1.55), "cat_mobil", GELAP, b=0.010)
        g = Rangka((sg * (xs(0.985) + 0.002), 0.985, -0.26), (0, 0, -sg))
        m.kotak(g, (0, 0, 0.010), (0.15, 0.030, 0.006), "krom", PUTIH, b=0.003)
        m.sapu([g((-0.055, 0, 0.0)), g((-0.055, 0, 0.034)), g((0.02, 0.0, 0.040)), g((0.062, 0.0, 0.036))], 0.008, 8, "krom", PUTIH, tutup=True)
        m.sapu([(sg * 0.88, 1.17, -1.06), (sg * 1.00, 1.20, -1.10), (sg * 1.05, 1.28, -1.10)], 0.008, 8, "krom", PUTIH)
        q = Rangka((sg * 1.05, 1.36, -1.10), (1, 0, 0), (0, 0, -1.0))
        m.bubut(q, [(0.001, 0.035), (0.05, 0.03), (0.072, 0.012), (0.078, 0.0), (0.074, -0.004), (0.001, -0.004)][::-1], 22, "krom", PUTIH)
    # kap mesin dengan rusuk tengah
    nx, nz = 21, 15
    P = np.zeros((nz, nx, 3))
    for j, v in enumerate(np.linspace(0, 1, nz)):
        z = -1.345 - v * 1.175
        for i, u in enumerate(np.linspace(-1, 1, nx)):
            x = 0.783 * u
            y = 1.142 + 0.075 * (1 - abs(u) ** 2.4) * (1 - 0.45 * v ** 2) - 0.10 * max(0, v - 0.86) ** 1.2 * 6 + 0.012 * math.exp(-(x / 0.045) ** 2)
            P[j, i] = (x, y - 0.0, z)
    m.aus = 0.03
    m.petak(P, "cat_mobil", CAT, "v", (1, 1, 1, 1))
    hidung = P[-1]
    # muka depan: panel gril cekung, bilah krom, lampu
    ya, yb = 0.60, float(hidung[0, 1])
    zm = -2.515
    B = np.stack([np.stack([np.linspace(-0.783, 0.783, nx), np.full(nx, 1.00), np.full(nx, zm)], 1), hidung], 0)
    m.petak(B[:, ::-1], "cat_mobil", CAT, "u", (0, 0, 1, 1))
    f = Rangka((0, 0, zm), (-1, 0, 0))
    m.lubang(f, 1.74, 0.54, [(-0.56, 0.56, 0.66, 0.94)], "cat_mobil", CAT, y0=0.46, tepi=(0, 0, 0, 0))
    m.petak(f(np.array([[[-0.60, 0.62, -0.06], [0.60, 0.62, -0.06]], [[-0.60, 0.98, -0.06], [0.60, 0.98, -0.06]]])), "besi", GELAP)
    for i in range(5):
        y = 0.685 + i * 0.0575
        pr = np.array([[0.018, -0.006], [0.018, 0.006], [0.008, 0.011], [-0.014, 0.011], [-0.014, -0.011], [0.008, -0.011], [0.018, -0.006]])
        m.kotak(f, (0, y, -0.002), (1.12, 0.021, 0.030), "krom", PUTIH, b=0.007, tanpa="xX")
    for x in (-0.28, 0.28):
        m.kotak(f, (x, 0.80, -0.022), (0.016, 0.28, 0.02), "krom", PUTIH, b=0.003, serat=1)
    for s_ in (-1, 1):
        m.kotak(f, (0, 0.80 + s_ * 0.147, 0.004), (1.16, 0.020, 0.018), "krom", PUTIH, b=0.005)
        m.kotak(f, (s_ * 0.572, 0.80, 0.004), (0.020, 0.30, 0.018), "krom", PUTIH, b=0.005, serat=1)
        q = Rangka(f((s_ * 0.715, 0.835, 0.0)), (-1, 0, 0), (0, 0, -1))
        m.bubut(q, [(0.118, -0.01), (0.122, 0.010), (0.112, 0.026), (0.100, 0.024), (0.096, 0.004)], 30, "krom", PUTIH)
        m.bubut(q, [(0.098, 0.004), (0.080, 0.018), (0.05, 0.026), (0.001, 0.030)], 26, "lensa", (236, 238, 240))
        m.bubut(Rangka(f((s_ * 0.715, 0.655, 0.0)), (-1, 0, 0), (0, 0, -1)), [(0.036, -0.004), (0.036, 0.008), (0.026, 0.016), (0.001, 0.019)], 18, "lensa", (226, 120, 26))
    # bemper
    for zz, sgz in ((-2.60, -1), (2.60, 1)):
        x = np.linspace(-0.96, 0.96, 17)
        J = np.stack([x, np.full(17, 0.545), zz - sgz * 0.06 * np.abs(x / 0.96) ** 3], 1)
        pr = np.array([[0.028, -0.055], [0.030, 0.0], [0.028, 0.055], [0.018, 0.072], [-0.004, 0.080], [-0.006, 0.072], [0.010, 0.05], [0.012, 0.0], [0.010, -0.05], [-0.006, -0.072], [-0.004, -0.080], [0.018, -0.072], [0.028, -0.055]])
        J = J if sgz > 0 else J[::-1]
        m.sapu(J, 1.0, 0, "krom", PUTIH, profil=pr * [-1, 1] if False else pr)
        for sx in (-1, 1):
            m.kotak(DUNIA, (sx * 0.45, 0.53, zz - sgz * 0.10), (0.05, 0.07, 0.18), "besi", PUTIH, b=0.005)
    # kabin: tiang, atap, kaca
    m.aus = 0.03
    pil = np.array([[-0.024, -0.030], [0.024, -0.030], [0.030, -0.018], [0.030, 0.018], [0.024, 0.030], [-0.024, 0.030], [-0.030, 0.018], [-0.030, -0.018], [-0.024, -0.030]])
    A0, A1 = np.array([0.855, 1.13, -1.345]), np.array([0.735, 1.80, -0.93])
    C0, C1 = np.array([0.865, 1.13, 0.365]), np.array([0.745, 1.80, 0.315])
    for sg in (-1, 1):
        s_ = np.array([sg, 1, 1])
        m.sapu([A0 * s_, (A0 + A1) / 2 * s_, A1 * s_], 1.0, 0, "cat_mobil", CAT, profil=pil * 0.9)
        B0, B1 = np.array([0.870, 1.13, -0.125]), np.array([0.752, 1.80, -0.125])
        m.sapu([B0 * s_, (B0 + B1) / 2 * s_, B1 * s_], 1.0, 0, "cat_mobil", CAT, profil=pil * 1.05)
        P = np.array([[C0 + [0, 0, -0.14], C0 + [0, 0, 0.03]], [C1 + [0, 0, -0.16], C1 + [0, 0, 0.03]]]) * s_
        m.petak(P if sg < 0 else P[:, ::-1], "cat_mobil", CAT, "v")
        m.sapu([A1 * s_, np.array([0.755, 1.812, -0.4]) * s_, C1 * s_], 1.0, 0, "cat_mobil", CAT, profil=pil)
        P = np.array([[A0 + [0, 0, 0.05], B0 + [0, 0, -0.03]], [A1 + [0, 0, 0.03], B1 + [0, 0, -0.03]]]) * s_
        kaca(m, P if sg < 0 else P[:, ::-1])
        P = np.array([[B0 + [0, 0, 0.03], C0 + [0, 0, -0.13]], [B1 + [0, 0, 0.03], C1 + [0, 0, -0.15]]]) * s_
        kaca(m, P if sg < 0 else P[:, ::-1])
        m.kotak(DUNIA, (sg * 0.872, 1.142, -0.62), (0.016, 0.012, 1.40), "karet", (120, 120, 120), b=0.003)
    kaca(m, [[A0 * [1, 1, 1], A0 * [-1, 1, 1]], [A1 * [1, 1, 1], A1 * [-1, 1, 1]]])
    q0, q1 = np.array([0.70, 1.20, 0.372]), np.array([0.64, 1.72, 0.332])
    kaca(m, [[q0 * [-1, 1, 1], q0], [q1 * [-1, 1, 1], q1]])
    # dinding belakang kabin
    r = Rangka((0, 0, 0.395), (1, 0, 0), (0, 1, 0))
    m.petak(np.array([[[-0.93, 0.50, 0.405], [0.93, 0.50, 0.405]], [[-0.875, 1.19, 0.392], [0.875, 1.19, 0.392]]]), "cat_mobil", CAT)
    for sg in (-1, 1):
        P = np.array([[[0.70, 1.19, 0.392], [0.875, 1.19, 0.392]], [[0.64, 1.72, 0.345], [0.75, 1.72, 0.345]]]) * [sg, 1, 1]
        m.petak(P if sg > 0 else P[:, ::-1], "cat_mobil", CAT, "v")
    m.petak(np.array([[[-0.75, 1.72, 0.345], [0.75, 1.72, 0.345]], [[-0.74, 1.81, 0.335], [0.74, 1.81, 0.335]]]), "cat_mobil", CAT)
    # atap melengkung dan plafon
    n = 21
    P = np.zeros((n, n, 3))
    for j, v in enumerate(np.linspace(-1, 1, n)):
        for i, u in enumerate(np.linspace(-1, 1, n)):
            uu, vv = math.sin(u * math.pi / 2), math.sin(v * math.pi / 2)
            lb = 0.782 - 0.02 * vv ** 2
            P[j, i] = (lb * uu, 1.795 + 0.135 * ((1 - abs(uu) ** 5) * (1 - abs(vv) ** 6)) ** 0.42 - 0.01 * vv, -0.315 - 0.70 * vv * (1 - 0.05 * uu ** 2))
    m.petak(P, "cat_mobil", CAT, "v", (0, 0, 0, 0))
    m.petak(np.array([[[-0.76, 1.79, -0.98], [0.76, 1.79, -0.98]], [[-0.76, 1.79, 0.34], [0.76, 1.79, 0.34]]]), "kain", (150, 140, 120), N=np.array([0, -1.0, 0]))
    # cowl antara kap dan kaca, penghapus kaca
    m.petak(np.array([[[-0.86, 1.128, -1.30], [0.86, 1.128, -1.30]], [[-0.80, 1.148, -1.36], [0.80, 1.148, -1.36]]]), "cat_mobil", CAT)
    for x in (-0.30, 0.42):
        m.sapu([(x, 1.150, -1.352), (x - 0.10, 1.215, -1.312), (x - 0.38, 1.235, -1.300)], 0.006, 6, "besi", PUTIH)
    # ruang kabin
    m.aus = 0.08
    m.kotak(DUNIA, (0, 0.50, -0.45), (1.74, 0.04, 1.70), "karet", (150, 145, 135), b=0.0)
    m.petak(np.array([[[0.86, 0.5, -1.24], [-0.86, 0.5, -1.24]], [[0.86, 1.14, -1.24], [-0.86, 1.14, -1.24]]])[:, ::-1], "besi", GELAP)
    m.kotak(DUNIA, (0, 1.05, -1.13), (1.68, 0.20, 0.24), "cat_mobil", CAT, b=0.045)
    m.kotak(DUNIA, (0, 0.72, -0.10), (1.58, 0.20, 0.56), "kain", (96, 62, 42), b=0.06)
    s1 = Rangka((0, 1.06, 0.24), (1, 0, 0), (0, math.cos(0.17), math.sin(0.17)))
    m.kotak(s1, (0, 0, 0), (1.58, 0.60, 0.16), "kain", (96, 62, 42), b=0.06)
    st = Rangka((-0.40, 1.10, -0.82), (1, 0, 0), (0, math.sin(1.05), math.cos(1.05) * -1))
    a = np.linspace(0, 2 * math.pi, 33)
    sw = Rangka((-0.40, 1.12, -0.80), (1, 0, 0), (0, math.cos(0.55), math.sin(0.55) * -1))
    m.sapu(sw(np.stack([0.195 * np.cos(a), 0.195 * np.sin(a), 0 * a], 1)), 0.012, 10, "karet", (90, 90, 90))
    for t in (0.0, 2.2, 4.1):
        m.sapu(sw(np.array([[0, 0, -0.02], [0.19 * math.cos(t), 0.19 * math.sin(t), 0]])), 0.008, 6, "krom", PUTIH)
    m.sapu([sw((0, 0, -0.01)), sw((0, 0, -0.35))], 0.022, 10, "besi", PUTIH)
    # bak: lantai kayu, dinding depan, bak belakang, ruang roda
    m.aus = 0.22
    for i in range(10):
        x = -0.805 + 0.0895 + i * 0.1610 - 0.009
        m.kotak(DUNIA, (x, 0.735, 1.48), (0.146, 0.03, 2.06), "kayu_tua", (225, 210, 190), b=0.004, serat=2, tanpa="y", ragam=0.08)
        if i:
            m.kotak(DUNIA, (x - 0.0805, 0.744, 1.48), (0.018, 0.018, 2.06), "galvanis", PUTIH, b=0.003, serat=2, tanpa="y")
    m.petak(np.array([[[-0.86, 0.715, 2.5], [0.86, 0.715, 2.5]], [[-0.86, 0.715, 0.45], [0.86, 0.715, 0.45]]]), "besi", GELAP)
    m.aus = 0.10
    m.kotak(DUNIA, (0, 0.99, 0.462), (1.72, 0.58, 0.035), "cat_mobil", CAT, b=0.008)
    for sg in (-1, 1):
        t = np.linspace(0, math.pi, 13)
        P = np.stack([np.stack([np.full(13, sg * 0.86), 0.40 + 0.475 * np.sin(t), 1.60 + 0.475 * np.cos(t)], 1), np.stack([np.full(13, sg * 0.67), 0.40 + 0.475 * np.sin(t), 1.60 + 0.475 * np.cos(t)], 1)], 0)
        m.petak(P if sg < 0 else P[:, ::-1], "cat_mobil", CAT)
        P2 = np.stack([np.stack([np.full(13, sg * 0.67), np.full(13, 0.72), 1.60 + 0.475 * np.cos(t)], 1), P[1]], 0)
        N = np.array([-sg * 1.0, 0, 0])
        m.petak(P2 if sg < 0 else P2[:, ::-1], "cat_mobil", CAT, N=N)
    # pintu bak: panel dengan cekungan, engsel, lampu belakang
    b = Rangka((0, 0.905, 2.535), (1, 0, 0))
    m.aus = 0.10
    m.kotak(b, (0, 0, 0), (1.76, 0.56, 0.045), "cat_mobil", CAT, b=0.012)
    m.kotak(b, (0, 0, 0.026), (1.40, 0.30, 0.012), "cat_mobil", CAT, b=0.006)
    m.kotak(b, (0, 0.285, 0), (1.76, 0.03, 0.065), "cat_mobil", CAT, b=0.013)
    m.kotak(b, (0, 0.20, 0.032), (0.16, 0.035, 0.02), "krom", PUTIH, b=0.005)
    m.kotak(DUNIA, (0, 0.535, 2.51), (1.70, 0.17, 0.05), "cat_mobil", CAT, b=0.008)
    for sg in (-1, 1):
        x = sg * 0.905
        m.kotak(DUNIA, (x, 0.88, 2.525), (0.115, 0.80, 0.02), "cat_mobil", CAT, b=0.005, serat=1)
        m.kotak(DUNIA, (x, 0.98, 2.540), (0.075, 0.20, 0.028), "krom", PUTIH, b=0.008, serat=1)
        m.kotak(DUNIA, (x, 1.005, 2.553), (0.058, 0.115, 0.014), "lensa", (150, 16, 12), b=0.006, serat=1)
        m.kotak(DUNIA, (x, 0.918, 2.553), (0.058, 0.040, 0.014), "lensa", (226, 226, 220), b=0.006)
    # rangka bawah
    m.aus = 0.15
    m.rapat = 0.5
    for sg in (-1, 1):
        m.kotak(DUNIA, (sg * 0.42, 0.42, 0.0), (0.07, 0.14, 4.9), "besi", PUTIH, b=0.004, serat=2)
        for z in ZR:
            m.kotak(DUNIA, (sg * 0.52, 0.37, z), (0.055, 0.035, 0.95), "besi", PUTIH, b=0.003, serat=2)
    for z in ZR:
        m.sapu([(-0.84, RR, z), (0, RR, z), (0.84, RR, z)], 0.045, 12, "besi", PUTIH)
    m.bubut(Rangka((0.05, 0.40, 1.60), (1, 0, 0), (0, 0, 1)), [(0.05, -0.16), (0.13, -0.08), (0.14, 0.04), (0.10, 0.12), (0.001, 0.14)], 18, "besi", PUTIH)
    m.sapu([(0.30, 0.36, -1.0), (0.30, 0.34, 0.3), (0.62, 0.34, 1.0), (0.66, 0.34, 2.2), (0.66, 0.32, 2.58)], 0.027, 10, "besi", PUTIH)
    m.petak(np.array([[[-0.85, 0.47, -2.45], [0.85, 0.47, -2.45]], [[-0.85, 0.47, 0.42], [0.85, 0.47, 0.42]]]), "besi", GELAP, N=np.array([0, -1.0, 0]))
    m.rapat = 1.0
    return m


def kotoran(X, n, q):
    y = X[:, 1]
    g = 0.75 * np.exp(-np.maximum(y - 0.30, 0) / 0.22) + 0.10
    for z in ZR:                                             # cipratan di belakang roda
        g = g + 0.35 * np.exp(-((X[:, 2] - z - 0.55) / 0.22) ** 2) * np.exp(-np.maximum(y - 0.35, 0) / 0.35)
    if n[1] > 0.7:
        g = g + 0.12
    return g
