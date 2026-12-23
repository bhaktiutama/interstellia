"""Kabin mobil dilihat dari kursi pengemudi (kanan, x negatif): dasbor, instrumen, layar, konsol, setir, pedal, jok, panel pintu, plafon, pilar, spion dalam."""
import math

import numpy as np

from bentuk import kotak, lurus, panel, pjg, poligon, putarx, satuan, sdf, smax, smin, tambah, tangga, gauss, Mo
from badan import CAT, KROM, VELG, KILAP, PLASTIK, SEGEL, JOK, DASBOR, PLAFON, KARPET, LAYAR, LAMPU, REM, SEIN, LOGAM

ATAS, BAWAH, SISIP = (30, 31, 33), (74, 70, 65), (104, 82, 60)       # dasbor atas gelap, bawah abu hangat, sisipan kayu
KREM, JOK_W = (168, 162, 150), (62, 58, 54)
WARNA = {     # dasbor bawah, sisipan, plafon, jok
    "sedan": ((74, 70, 65), (104, 82, 60), (168, 162, 150), (62, 58, 54)), "hatch": ((52, 54, 57), (96, 100, 106), (150, 152, 152), (46, 48, 52)),
    "suv": ((92, 82, 70), (84, 60, 42), (176, 168, 154), (104, 90, 74)), "van": ((66, 68, 70), (90, 94, 98), (160, 162, 160), (70, 74, 80)),
    "pikap": ((48, 47, 46), (70, 70, 72), (146, 143, 136), (58, 54, 49)),
}


def ukuran(b):
    """Ukuran kabin turun dari badan: mata, setir, dasbor (letak mata dan setir sama dengan versi web)."""
    c = b.c
    w = c["web"]
    wx, bt, c0, c1, ct = w["wx"], w["bt"], w["c0"], w["c1"], w["ct"]
    dx = -0.37 * wx
    atap = float(b.atap(c1 - 1.0)) - 0.055
    ey = min(ct - 0.25, bt + 0.27 + 0.25 * max(0, ct - bt - 0.52), atap - 0.17)
    return dict(dx=dx, bt=bt, c0=c0, c1=c1, atap=atap, mata=np.array([dx, ey, c1 - 1.15]), setir=np.array([dx, bt - 0.14, c1 - 0.72]), hw=0.80 * wx, lantai=c["bawah"] + 0.10, dy=c["bawah"] + 0.10 + c.get("jok_naik", 0) - 0.295)


def dinding(b, y, z, masuk=0.075):
    """Setengah lebar bidang dalam pintu di (y, z)."""
    y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float))
    P = b.med.samping(np.stack([z.ravel(), y.ravel()], -1))
    return (P[:, 0] - masuk).reshape(y.shape)


def dasbor(b, m, u, W):
    c1, bt, dx, hw = u["c1"], u["bt"], u["dx"], u["hw"]
    ya = bt + 0.012                                                 # permukaan atas dasbor
    xw = hw + 0.03
    # bantalan atas: penampang (z, y) ditarik selebar kabin, ujungnya melengkung ke pintu
    T = [(c1 + 0.10, ya - 0.05), (c1 + 0.08, ya - 0.005), (c1 - 0.20, ya + 0.004), (c1 - 0.385, ya - 0.014), (c1 - 0.415, ya - 0.050), (c1 - 0.385, ya - 0.085), (c1 - 0.2, ya - 0.10)]
    tek = lambda x: 0.045 * (np.abs(x) / xw) ** 4                   # ujung maju ke depan mobil

    def f(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        q = np.stack([z - tek(x), y + 0.010 * (x / xw) ** 2], -1)
        d = poligon(q, T) - 0.012
        d = np.maximum(d, np.abs(x) - xw)
        # lengkung penutup instrumen di atas setir
        k = np.maximum(np.sqrt(((x - dx) / 0.205) ** 2 + np.maximum((y - (ya - 0.012)) / 0.078, 0) ** 2) - 1, 0) * 0.078 - 0.004
        k = np.maximum(k, np.maximum(z - (c1 - 0.24) , (c1 - 0.435) - z - 0.35 * (y - ya)))
        k = np.maximum(k, ya - 0.05 - y)
        d = smin(d, k, 0.03, 2)
        r = np.maximum(np.sqrt(((x - dx) / 0.180) ** 2 + ((y - (ya - 0.040)) / 0.092) ** 2) - 1, 0) * 0.09       # rongga instrumen
        r = np.maximum(r - 0.004, z - (c1 - 0.345))
        d = smax(d, -r, 0.006, 2)
        # jahitan memanjang
        return d + 0.0014 * gauss(z - tek(x) - (c1 - 0.362), 0.0022) * (y > ya - 0.03) * (np.abs(x - dx) > 0.22)
    m.warna = ATAS
    sdf(m, f, (-xw, ya - 0.13, c1 - 0.46), (xw, ya + 0.09, c1 + 0.13), 0.0125, DASBOR, 0.55)
    # muka tengah: sisipan kayu lebar
    ys = np.linspace(ya - 0.150, ya - 0.082, 5)
    xs = np.linspace(-xw + 0.01, xw - 0.01, m.n(40, 8))
    m.warna = W[1]
    G = np.array([[(x, y, c1 - 0.398 + tek(x) + 0.010 * math.cos((y - ys[2]) / 0.034 * 1.2)) for x in xs] for y in ys])
    G[..., 2] = c1 - 0.385 + tek(G[..., 0]) - 0.018 * (1 - ((G[..., 1] - ys[2]) / 0.036) ** 2)
    kisi_datar(m, G, KILAP, (0, 0, -1))
    # panel bawah dengan laci dan lutut
    T2 = [(c1 - 0.05, ya - 0.155), (c1 - 0.375, ya - 0.155), (c1 - 0.390, ya - 0.175), (c1 - 0.355, ya - 0.34), (c1 - 0.25, ya - 0.43), (c1 - 0.05, ya - 0.44)]

    def f2(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        d = poligon(np.stack([z - tek(x), y], -1), T2) - 0.010
        d = np.maximum(d, np.abs(x) - xw)
        d = smax(d, -(kotak(P, (dx, ya - 0.42, c1 - 0.42), (0.20, 0.17, 0.10), 0.05)), 0.03, 2)      # lekuk lutut pengemudi
        lx, ly = np.abs(x + dx * 1.02) - 0.185, np.abs(y - (ya - 0.262)) - 0.078                      # garis laci di sisi penumpang
        g = np.maximum(lx, ly)
        d = d + 0.004 * gauss(g, 0.0028) * (z < c1 - 0.2)
        return d
    m.warna = W[0]
    sdf(m, f2, (-xw, ya - 0.46, c1 - 0.42), (xw, ya - 0.14, c1 + 0.03), 0.0135, DASBOR, 0.55)
    m.warna = (28, 28, 30)
    m.balok(-dx * 1.02 - 0.045, -dx * 1.02 + 0.045, ya - 0.205, ya - 0.190, c1 - 0.402, c1 - 0.385, KILAP, 0.004)
    lubang_udara(m, u, ya, tek)
    layar(m, u, ya)
    instrumen(m, u, ya)
    return ya


def kisi_datar(m, G, k, arah):
    G = np.asarray(G, float)
    N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12)
    if (N.mean((0, 1)) @ np.asarray(arah, float)) < 0:
        N = -N
    a, c = G.shape[:2]
    F = [t for j in range(a - 1) for i in range(c - 1) for t in ((j * c + i, j * c + i + 1, (j + 1) * c + i + 1), (j * c + i, (j + 1) * c + i + 1, (j + 1) * c + i))]
    tambah(m, G.reshape(-1, 3), N.reshape(-1, 3), F, k)


def lubang_udara(m, u, ya, tek):
    c1, hw, dx = u["c1"], u["hw"], u["dx"]
    for x, w in ((-hw + 0.075, 0.062), (hw - 0.075, 0.062), (-0.170, 0.0), (0.170, 0.0)):
        if w == 0:
            continue
        z = c1 - 0.408 + float(tek(np.array(x)))
        y = ya - 0.116
        m.warna = (12, 12, 13)
        m.balok(x - w, x + w, y - 0.030, y + 0.030, z + 0.004, z + 0.03, PLASTIK, 0.004)
        m.warna = (150, 152, 156)
        P = [(x + (w + 0.002) * np.sign(math.cos(a)) * abs(math.cos(a)) ** 0.5, y + 0.033 * np.sign(math.sin(a)) * abs(math.sin(a)) ** 0.5, z) for a in np.linspace(0, 2 * np.pi, 33)]
        m.pipa(P, 0.0035, KROM, 8, titik=64)
        m.warna = (24, 24, 26)
        for i in range(4):
            yy = y - 0.021 + i * 0.014
            m.balok(x - w + 0.003, x + w - 0.003, yy - 0.0015, yy + 0.0015, z - 0.002, z + 0.014, PLASTIK, 0.001)
        m.balok(x - 0.008, x + 0.008, y - 0.010, y + 0.004, z - 0.010, z, PLASTIK, 0.002)


def layar(m, u, ya):
    """Layar tengah tegak bebas, deret tombol, dan dua kenop suhu."""
    c1 = u["c1"]
    z = c1 - 0.425
    o = np.array([0.0, ya + 0.012, z])
    m.ke(o, (0, 1, 0.16), (1, 0, 0))                                 # sedikit rebah
    m.warna = (13, 13, 14)
    m.balok(-0.128, 0.128, -0.088, 0.062, 0.0, 0.016, KILAP, 0.005)
    m.warna = (255, 255, 255)
    G = [m.R @ np.array(q) + m.o for q in ((-0.119, -0.076, -0.0008), (0.119, -0.076, -0.0008), (0.119, 0.054, -0.0008), (-0.119, 0.054, -0.0008))]
    m.di()
    tambah(m, G, [m.R @ np.array([0, 0.16, -1.0])] * 4, [(0, 1, 2), (0, 2, 3)], LAYAR, [(1.0, 1.0), (0.5, 1.0), (0.5, 0.5), (1.0, 0.5)])
    # konsol suhu
    m.warna = (17, 17, 18)
    m.balok(-0.125, 0.125, ya - 0.235, ya - 0.160, c1 - 0.418, c1 - 0.36, KILAP, 0.006)
    for x in (-0.085, 0.085):
        m.warna = (150, 152, 156)
        m.putar([(0.025, 0.0), (0.025, 0.012), (0.023, 0.016)], KROM, 32, (x, ya - 0.198, c1 - 0.416), (0, 0, -1))
        m.warna = (22, 22, 23)
        m.putar([(0.023, 0.016), (0.021, 0.018), (0.0, 0.0175)], PLASTIK, 32, (x, ya - 0.198, c1 - 0.416), (0, 0, -1))
        m.warna = (230, 230, 230)
        m.balok(x - 0.001, x + 0.001, ya - 0.186, ya - 0.178, c1 - 0.4345, c1 - 0.4335, LAMPU, 0)
    m.warna = (40, 40, 42)
    for i in range(5):
        x = -0.042 + i * 0.021
        m.balok(x - 0.0088, x + 0.0088, ya - 0.205, ya - 0.190, c1 - 0.424, c1 - 0.416, PLASTIK, 0.002)
    m.warna = (170, 24, 18)
    m.balok(-0.012, 0.012, ya - 0.183, ya - 0.171, c1 - 0.424, c1 - 0.416, PLASTIK, 0.002)


def instrumen(m, u, ya):
    """Panel instrumen: bidang dengan dua jam dari tekstur, ditambah dua cincin; jarumnya terpisah."""
    c1, dx = u["c1"], u["dx"]
    z = c1 - 0.352
    n = m.n(40, 12)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    e = lambda q: np.sign(q) * np.abs(q) ** 0.75
    y0 = ya - 0.036
    P = np.stack([dx + 0.176 * e(np.cos(a)), y0 + 0.080 * e(np.sin(a)), np.full(n, z)], -1)
    UV = np.stack([0.25 - 0.25 * e(np.cos(a)) * 1.0, 0.25 - 0.25 * e(np.sin(a))], -1)
    m.warna = (255, 255, 255)
    tambah(m, np.concatenate([P, [(dx, y0, z)]]), np.tile([0, 0, -1.0], (n + 1, 1)), [(i, (i + 1) % n, n) for i in range(n)], LAYAR, np.concatenate([UV, [(0.25, 0.25)]]))
    for s in (-1, 1):
        x = dx - s * 0.086
        m.warna = (165, 167, 171)
        t = np.linspace(0, 2 * np.pi, 41)
        m.pipa(np.stack([x + 0.0655 * np.cos(t), y0 + 0.0655 * np.sin(t), np.full(41, z - 0.003)], -1), 0.0026, KROM, 8, titik=72)


def setir(m):
    """Roda kemudi berpusat di (0, 0, 0), menghadap -z (ke pengemudi); lebar 370 mm, tebal lingkar 30 mm."""
    R0, r0 = 0.170, 0.0152

    def f(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        q = np.sqrt(x * x + y * y)
        th = np.arctan2(y, x)
        gemuk = 0.0022 * (gauss(np.abs(np.abs(th) - 0.55) , 0.22) + gauss(np.abs(np.abs(th) - (np.pi - 0.55)), 0.22))
        return np.sqrt(((q - R0) / 1.0) ** 2 + (z / 1.12) ** 2) - r0 - gemuk
    m.warna = (26, 25, 25)
    sdf(m, f, (-0.19, -0.19, -0.02), (0.19, 0.19, 0.02), 0.0062, JOK)
    # palang dan bantalan tengah

    def g(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        ax = np.abs(x)
        pad = np.sqrt((x / 0.074) ** 4 + ((y + 0.006) / 0.062) ** 4) ** 0.5
        d = np.maximum((pad - 1) * 0.045, np.abs(z - 0.004 + 0.010 * np.clip(1 - pad, 0, 1)) - 0.021)
        t = np.clip((ax - 0.05) / 0.115, 0, 1)
        lg = np.maximum(np.maximum(np.abs(y - 0.012 - 0.006 * t) - (0.026 - 0.006 * t), np.abs(z - 0.006 * (1 - t)) - 0.0095), np.maximum(ax - 0.166, 0.04 - ax))
        t2 = np.clip((-y - 0.04) / 0.12, 0, 1)
        bw = np.maximum(np.maximum(np.abs(ax - 0.022 - 0.018 * t2) - 0.0095, np.abs(z - 0.006 * (1 - t2)) - 0.008), np.maximum(-y - 0.158, y + 0.04))
        d = smin(smin(d, lg, 0.016, 2), bw, 0.012, 2)
        return d + 0.0020 * gauss(np.sqrt((x / 0.060) ** 4 + ((y + 0.004) / 0.047) ** 4) ** 0.5 - 1, 0.05) * (z < 0)
    m.warna = (32, 32, 34)
    sdf(m, g, (-0.17, -0.165, -0.035), (0.17, 0.06, 0.035), 0.0062, DASBOR)
    for s in (-1, 1):                                                 # tombol di palang
        m.warna = (13, 13, 14)
        m.balok(s * 0.108 - 0.021, s * 0.108 + 0.021, -0.004, 0.034, -0.0115, -0.004, KILAP, 0.004)
        m.warna = (150, 152, 155)
        for dy in (0.004, 0.015, 0.026):
            m.balok(s * 0.108 - 0.007, s * 0.108 + 0.007, dy - 0.0022, dy + 0.0022, -0.0122, -0.011, LOGAM, 0.0006)
    m.warna = (185, 188, 192)
    t = np.linspace(0, 2 * np.pi, 31)
    m.pipa(np.stack([0.013 * np.cos(t), -0.002 + 0.013 * np.sin(t), np.full(31, -0.0285)], -1), 0.0016, KROM, 6, titik=44)
    m.pipa([(-0.007, -0.002, -0.0285), (0.007, -0.002, -0.0285)], 0.0015, KROM, 6)
    m.warna = (20, 20, 21)
    m.pipa([(0, 0, 0.015), (0, -0.002, 0.06), (0, 0, 0.30)], [0.040, 0.046, 0.040], PLASTIK, 20)


def tuas(m, u):
    o = u["setir"]
    for s, w in ((1, 1), (-1, -1)):
        A = o + [s * 0.035, 0.004, 0.055]
        B = o + [s * 0.150, 0.030, 0.040]
        m.warna = (20, 20, 21)
        m.pipa([A, (A + B) / 2 + [0, 0.004, 0.002], B], [0.0065, 0.0075, 0.0105], PLASTIK, 12, titik=10)
        m.warna = (210, 210, 210)
        q = B + [-s * 0.016, 0.0, -0.0102]
        m.balok(q[0] - 0.005, q[0] + 0.005, q[1] - 0.001, q[1] + 0.001, q[2] - 0.0004, q[2] + 0.0004, LAMPU, 0)


def konsol(b, m, u, ya, manual=False):
    c1, y0 = u["c1"], u["lantai"]
    dy = u["dy"]                                                    # lantai dan jok lebih tinggi daripada sedan
    z0, z1 = c1 - 1.62, c1 - 0.33

    def f(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        t = np.clip((z - (c1 - 0.62)) / 0.25, 0, 1)
        h = 0.555 + dy + 0.13 * t * t - y0 + 0.0
        d = kotak(P, (0, y0, (z0 + z1) / 2), (0.118, 1, (z1 - z0) / 2), 0.02)
        d = smax(d, y - (y0 + h) , 0.022, 2)
        d = smin(d, kotak(P, (0, 0.62 + dy, c1 - 1.36), (0.098, 0.055, 0.17), 0.030), 0.004, 2)            # sandaran tangan
        for zc in (c1 - 0.985, c1 - 1.085):                                                            # tempat gelas
            d = smax(d, -np.maximum(np.sqrt((x + 0.028) ** 2 + (z - zc) ** 2) - 0.038, 0.50 + dy - y), 0.004, 2)
        d = smax(d, -kotak(P, (0, 0.585 + dy, c1 - 0.545), (0.078, 0.06, 0.055), 0.015), 0.006, 2)           # baki ponsel
        d = smax(d, -np.maximum(np.maximum(np.abs(x) - 0.055, np.abs(z - (c1 - 0.77)) - 0.098), 0.551 + dy - y), 0.003, 2)
        return d
    m.warna = (36, 36, 38)
    sdf(m, f, (-0.13, y0, z0), (0.13, 0.72 + dy, z1), 0.0115, DASBOR, 0.6)
    m.warna = (13, 13, 14)
    m.balok(-0.056, 0.056, 0.545 + dy, 0.552 + dy, c1 - 0.869, c1 - 0.671, KILAP, 0.002)
    # tuas transmisi
    o = np.array([0.004, 0.552 + dy, c1 - 0.765])
    m.warna = (24, 24, 25)
    m.putar([(0.040, 0.0), (0.034, 0.010), (0.022, 0.030), (0.013, 0.048)], JOK, 24, o, (0, 1, -0.10))
    m.warna = (176, 179, 183)
    m.pipa([o + [0, 0.045, -0.004], o + [0, 0.085, -0.009]], 0.0075, KROM, 14)

    def k(P):
        q = P - (o + [0, 0.112, -0.012])
        r = np.sqrt((q[..., 0] / 0.021) ** 2 + (q[..., 1] / 0.034) ** 2 + (q[..., 2] / 0.028) ** 2)
        return (r - 1) * 0.022
    m.warna = (26, 25, 25)
    sdf(m, k, o + [-0.03, 0.07, -0.05], o + [0.03, 0.155, 0.03], 0.0048, JOK)
    m.warna = (225, 225, 225)
    for i in range(4):
        m.balok(-0.047, -0.040, 0.552 + dy, 0.5525 + dy, c1 - 0.72 - i * 0.026 - 0.004, c1 - 0.72 - i * 0.026 + 0.004, LAMPU, 0)
    m.warna = (150, 152, 156)
    m.balok(-0.018, 0.018, 0.548 + dy, 0.560 + dy, c1 - 0.915, c1 - 0.885, KROM, 0.004)                          # sakelar rem parkir


def pedal(m, u):
    c1, dx, y0 = u["c1"], u["dx"], u["lantai"]
    for x, w, h, y, z in ((dx - 0.095, 0.026, 0.075, y0 + 0.085, c1 - 0.175), (dx + 0.035, 0.050, 0.030, y0 + 0.135, c1 - 0.205)):
        m.warna = (16, 16, 17)
        m.ke((x, y, z), (0, 0.80, -0.60), (1, 0, 0))
        m.balok(-w, w, -0.006, 0.006, -h, h, SEGEL, 0.004)
        m.warna = (120, 122, 125)
        for i in range(4):
            q = -h * 0.7 + i * h * 0.47
            m.balok(-w * 0.8, w * 0.8, 0.006, 0.0085, q - 0.004, q + 0.004, LOGAM, 0.001)
        m.di()
        m.warna = (30, 30, 31)
        m.pipa([(x, y + 0.01, z + 0.006), (x, y + 0.16, z + 0.05)], 0.008, LOGAM, 8)
    m.warna = (18, 18, 19)
    m.ke((dx + 0.185, y0 + 0.095, c1 - 0.17), (0, 0.75, -0.66), (1, 0, 0))
    m.balok(-0.036, 0.036, -0.006, 0.006, -0.10, 0.10, SEGEL, 0.004)
    m.di()


def jok(m, x, z, y0, warna, lebar=0.49, sandaran=0.62, belakang=False, rebah=0.30, kepala=True):
    """Jok berbentuk: dudukan dan sandaran bersayap, lekuk jahitan, sandaran kepala bertiang. z = letak panggul."""
    w = lebar / 2
    yd = y0 + 0.30                                                    # muka dudukan

    def f(P):
        X, y, Z = np.abs(P[..., 0] - x), P[..., 1], P[..., 2]
        # dudukan
        q = np.stack([P[..., 0] - x, y - (yd - 0.065) - 0.10 * (Z - z) * 0.9, Z - (z + 0.15)], -1)
        d = kotak(q, (0, 0, 0), (w, 0.085, 0.275), 0.055)
        d = d - 0.026 * tangga((X - w * 0.60) / (w * 0.30)) * (q[..., 1] > 0) * tangga((q[..., 2] + 0.25) / 0.10) + 0.006 * gauss(X - w * 0.58, 0.006) * (q[..., 1] > 0) + 0.004 * gauss(q[..., 2] - 0.09, 0.006) * (X < w * 0.58) * (q[..., 1] > 0)
        # sandaran condong
        s_ = putarx(P, (x, yd - 0.02, z - 0.115), rebah)
        sy = s_[..., 1]
        ww = w * (1.0 - 0.10 * np.clip(sy / sandaran, 0, 1) ** 2 - 0.10 * tangga((sy - sandaran + 0.14) / 0.14))
        e = np.maximum(np.abs(s_[..., 0]) - ww, 0)
        bd = kotak(np.stack([np.sign(s_[..., 0]) * np.maximum(np.abs(s_[..., 0]) + (w - ww), 0), sy - sandaran / 2, s_[..., 2]], -1), (0, 0, 0), (w, sandaran / 2, 0.062), 0.050)
        dp = s_[..., 2] > 0
        bd = bd - (0.034 * tangga((X - w * 0.58) / (w * 0.28)) * tangga((sandaran * 0.80 - sy) / 0.12) + 0.016 * gauss(sy - 0.17, 0.10) * (X < w * 0.6)) * dp
        bd = bd + (0.006 * gauss(X - w * 0.56, 0.006) + 0.004 * (gauss(sy - sandaran * 0.36, 0.006) + gauss(sy - sandaran * 0.72, 0.006)) * (X < w * 0.56)) * dp
        return smin(d, bd, 0.02, 2)
    m.warna = warna
    sdf(m, f, (x - w - 0.02, y0 + 0.05, z - 0.42 if not belakang else z - 0.40), (x + w + 0.02, yd + sandaran * 0.98, z + 0.46), 0.0150, JOK, 0.45)
    if kepala:
        R = lambda v: np.array([x, yd - 0.02, z - 0.115]) + [v[0], v[1] * math.cos(rebah) + v[2] * math.sin(rebah), -v[1] * math.sin(rebah) + v[2] * math.cos(rebah)]
        hk = 0.092 if sandaran > 0.5 else 0.058
        o = R((0, sandaran + 0.023 + hk, 0.012))

        def g(P):
            q = putarx(P, o, rebah * 0.6)
            return kotak(q, (0, 0, 0.012 * (1 - (0) ** 2)), (0.132, hk, 0.050), 0.042) + 0.003 * gauss(np.abs(q[..., 0]) - 0.085, 0.006)
        m.warna = warna
        sdf(m, g, o - [0.15, 0.12, 0.09], o + [0.15, 0.12, 0.09], 0.0125, JOK, 0.6)
        m.warna = (160, 162, 166)
        for s in (-1, 1):
            m.pipa([R((s * 0.055, sandaran - 0.04, 0)), R((s * 0.055, sandaran + 0.05, 0.004))], 0.006, KROM, 8)
    if not belakang:                                                  # dudukan rel dan panel samping
        m.warna = (22, 22, 23)
        m.balok(x - w + 0.02, x + w - 0.02, y0, y0 + 0.135, z - 0.08, z + 0.36, PLASTIK, 0.02)


def pintu_dalam(b, m, u, z0, z1, ya, W, depan=True):
    """Panel pintu: dua warna, sandaran lengan, gagang, kantong, dan tombol jendela."""
    sb = b.c["sabuk"]
    y0, y1 = u["lantai"] + 0.02, sb + 0.012
    ny, nz = m.n(18, 5), m.n(22, 6)
    ys, zs = np.linspace(y0, y1, ny), np.linspace(z0, z1, nz)
    Y, Z = np.meshgrid(ys, zs, indexing="ij")
    X = dinding(b, np.minimum(Y, sb - 0.03), Z, 0.085)
    X = np.minimum(X, dinding(b, np.full_like(Y, sb - 0.02), Z, 0.048))
    lk = 0.022 * gauss(Y - (ya - 0.215), 0.045) * tangga((z1 - 0.10 - Z) / 0.12) * tangga((Z - z0 - 0.02) / 0.10)             # tonjolan sandaran lengan
    X = X - lk
    for s in (1, -1):
        for lo, hi, w, k in ((0, 0.42, W[0], DASBOR), (0.42, 0.74, W[3], JOK), (0.74, 1.0, ATAS, DASBOR)):
            i0, i1 = int(round(lo * (ny - 1))), int(round(hi * (ny - 1)))
            m.warna = w
            kisi_datar(m, np.stack([s * X, Y, Z], -1)[i0:i1 + 1], k, (-s, 0, 0))
        ym = ya - 0.215
        zz = np.linspace(z0 + 0.12, z1 - 0.20, 9)
        xx = dinding(b, np.full(9, ym), zz, 0.085)

        def lengan(P):
            t = P[..., 2]
            xc = np.interp(t, zz, xx) - 0.030
            q = np.stack([s * P[..., 0] - xc, P[..., 1] - ym - 0.02 * tangga((t - zz[-1] + 0.12) / 0.12), t - (zz[0] + zz[-1]) / 2], -1)
            return kotak(q, (0, 0, 0), (0.040, 0.022, (zz[-1] - zz[0]) / 2), 0.018)
        m.warna = ATAS
        c = np.array([s * (xx.mean() - 0.03), ym, zz.mean()])
        h = np.array([0.09, 0.05, (zz[-1] - zz[0]) / 2 + 0.01])
        sdf(m, lengan, c - h, c + h, 0.0115, DASBOR, 0.7)
        zg = z1 - 0.24
        xg = s * (float(dinding(b, ya - 0.10, zg, 0.085)) - 0.006)
        m.warna = (178, 181, 185)
        m.pipa([(xg, ya - 0.10, zg - 0.055), (xg - s * 0.012, ya - 0.098, zg - 0.01), (xg - s * 0.010, ya - 0.10, zg + 0.045)], [0.006, 0.0085, 0.006], KROM, 10, titik=12)
        m.warna = (14, 14, 15)
        m.balok(xg - 0.004, xg + 0.004, ya - 0.122, ya - 0.078, zg - 0.065, zg + 0.055, PLASTIK, 0.003)
        for i in range(2 if depan else 1):                             # tombol jendela
            q = zz[-1] - 0.10 - i * 0.045
            xx_ = s * (float(np.interp(q, zz, xx)) - 0.030)
            m.balok(xx_ - 0.012, xx_ + 0.012, ym + 0.034, ym + 0.043, q - 0.014, q + 0.014, KILAP, 0.003)
        # kisi pelantang di depan bawah
        zs_ = z1 - 0.15
        xs_ = s * (float(dinding(b, u["lantai"] + 0.205, zs_, 0.085)) - 0.003)
        m.warna = (18, 18, 19)
        m.putar([(0.078, -0.01), (0.078, 0.003), (0.072, 0.005), (0.0, 0.004)], PLASTIK, 30, (xs_, u["lantai"] + 0.205, zs_), (-s, 0, 0))


def lapisan(b, m, u, W):
    """Plafon, pilar dalam, karpet, dinding depan: permukaan badan digeser ke dalam dan dibalik."""
    med, kx = b.med, b.kx
    c1, c0 = u["c1"], u["c0"]
    # plafon: dari kaca depan ke kaca belakang
    zz = np.linspace(b.c["kd"][1][0] + 0.056, b.c["kb"][1][0] + (0.06 if b.ekor is None else 0.02), m.n(18, 6))
    xs = np.linspace(-1, 1, m.n(21, 7))
    lb = float(med.samping([(zz[len(zz) // 2], float(b.atap(-0.2)) - 0.12)])[0, 0]) - 0.055
    G = []
    for i, z in enumerate(zz):
        P = med.atas(np.stack([np.abs(xs) * (lb if i > 1 else min(lb, 0.60 * kx)), np.full(len(xs), z)], -1))
        P[:, 0] *= np.sign(xs)
        N = med.normal(P)
        P = P - N * (0.006 if i == 0 else 0.034)
        P[:, 1] -= 0.012 * np.abs(xs) ** 6
        G.append(P)
    m.warna = W[2]
    kisi_datar(m, np.array(G), PLAFON, (0, -1, 0))
    # karpet: lantai, terowongan tengah sudah tertutup konsol, dinding depan miring, naik ke jok belakang
    y0, hw = u["lantai"], b.hw - 0.12
    zb = c0 + 0.20
    T = [(c1 + 0.12, y0 + 0.36), (c1 - 0.10, y0 + 0.13), (c1 - 0.24, y0 + 0.01), (c1 - 0.45, y0)]
    if b.ekor == "tegak":                                          # lantai bagasi di belakang jok terakhir
        zr = u["z_jok"][-1] - 0.36
        yg = y0 + (0.30 if b.j != "van" else 0.16)
        T += [(zr + 0.02, y0), (zr, yg), (-b.h2 + 0.17, yg)]
    elif b.ekor == "bak":
        T += [(-0.40, y0), (-0.43, y0 + 0.75)]
    else:
        T += [(c1 - 1.55, y0), (zb, y0 + 0.10)]
        m.warna = (30, 30, 32)                                     # rak di bawah kaca belakang
        zt = b.c["kb"][0][0]
        m.balok(-0.62, 0.62, 0.90, 0.945, zt + 0.02, zt + 0.62, KARPET, 0.015)
    P = np.array([[(x, y, z) for x in np.linspace(-hw, hw, 9)] for z, y in lurus(T, 0.25)])
    m.warna = (34, 34, 36)
    kisi_datar(m, P, KARPET, (0, 1, 0))
    for s in (-1, 1):                                                 # karet karpet pengemudi dan penumpang
        x = s * abs(u["dx"])
        m.warna = (22, 22, 23)
        m.balok(x - 0.22, x + 0.22, y0 + 0.002, y0 + 0.010, c1 - 0.95, c1 - 0.42, SEGEL, 0.004)
    # pelindung matahari, spion dalam, lampu plafon, gagang plafon
    zt, yt = b.c["kd"][1]
    for s in (-1, 1):
        x = s * abs(u["dx"])
        P = med.atas([(abs(x), zt - 0.075)])
        N = med.normal(P)[0] * [s, 1, 1]
        P = P[0] * [s, 1, 1] - N * 0.050
        m.warna = W[2]
        m.ke(P, N, (1, 0, 0))
        m.balok(-0.180, 0.180, -0.007, 0.007, -0.075, 0.075, PLAFON, 0.0065)
        m.warna = (120, 118, 112)
        m.pipa([(s * 0.178, 0.008, 0.066), (-s * 0.183, 0.008, 0.066)], 0.0050, PLASTIK, 8)
        m.di()
    P = med.atas([(0, zt + 0.08)])[0]
    o = np.array([0, P[1] - 0.115, zt + 0.045])
    m.warna = (17, 17, 18)

    def f(Q):
        q = Q - o
        return kotak(q, (0, 0, 0.012), (0.122, 0.034, 0.016 + 0), 0.014)
    sdf(m, f, o - [0.14, 0.05, 0.03], o + [0.14, 0.05, 0.05], 0.0065, PLASTIK, 0.7)
    m.pipa([o + [0, 0.0, 0.02], o + [0, 0.05, 0.05], (0, P[1] - 0.018, zt + 0.10)], [0.011, 0.009, 0.014], PLASTIK, 10, titik=12)
    m.warna = (190, 196, 200)
    e = lambda q: np.sign(q) * np.abs(q) ** 0.45
    a = np.linspace(0, 2 * np.pi, 33)[:-1]
    G = np.stack([0.113 * e(np.cos(a)), o[1] + 0.0265 * e(np.sin(a)), np.full(32, o[2] - 0.0052)], -1)
    u_ = np.stack([0.5 + G[:, 0] / 0.226 * 0.34, 0.5 - (G[:, 1] - o[1]) / 0.053 * 0.34 * 0.5], -1)
    tambah(m, np.concatenate([G, [(0, o[1], o[2] - 0.0052)]]), np.tile([0, 0, -1.0], (33, 1)), [(i, (i + 1) % 32, 32) for i in range(32)], KROM, np.concatenate([u_, [(0.5, 0.5)]]))
    yp = float(med.atas([(0, zt - 0.35)])[0, 1]) - 0.052
    m.warna = (60, 58, 55)
    m.balok(-0.07, 0.07, yp - 0.014, yp + 0.01, zt - 0.40, zt - 0.27, PLASTIK, 0.010)
    m.warna = (225, 222, 212)
    for s in (-1, 1):
        m.balok(s * 0.034 - 0.024, s * 0.034 + 0.024, yp - 0.0165, yp - 0.012, zt - 0.375, zt - 0.32, PLASTIK, 0.003)
    for s in (-1, 1):
        for z in (zt - 0.55,):
            Pz = med.samping([(z, float(b.atap(z)) - 0.115)])[0]
            x = s * (Pz[0] - 0.040)
            m.warna = (140, 135, 126)
            m.pipa([(x + s * 0.004, Pz[1], z - 0.085), (x - s * 0.020, Pz[1] - 0.006, z - 0.065), (x - s * 0.022, Pz[1] - 0.008, z + 0.065), (x + s * 0.004, Pz[1], z + 0.085)], 0.008, PLASTIK, 10, titik=22)


def lapisan_panel(b, m, R, R2, R3):
    """Sisi dalam rangka jendela, pilar, dan bibir hitam kaca, dari panel luar yang digeser ke dalam."""
    med = b.med
    m.warna = (122, 118, 110)
    for nm, t in (("bingkai1", 0.030), ("bingkai2", 0.030), ("samping_b", 0.045), ("kabin_b", 0.045), ("bagasi_b", 0.040)):
        if nm not in R or nm == "bagasi_b" and b.ekor != "tegak" or nm == "samping_b" and b.ekor == "bak":
            continue
        panel(m, med.samping, med.dari_samping, med, R[nm], PLASTIK, sel=0.07, turun=t, celah=0.0, tepi=0.0004, dalam=0.0004, tutup_celah=False, balik_n=True)
    panel(m, med.atas, med.dari_atas, med, R2["rangka_a"], PLASTIK, sel=0.07, turun=0.040, celah=0.0, tepi=0.0004, dalam=0.0004, tutup_celah=False, balik_n=True)
    m.warna = (10, 10, 11)
    if "dinding_b" in R3:
        m.warna = (90, 88, 84)
        panel(m, b.med2.muka, med.dari_muka, b.med2, R3["dinding_b"], PLASTIK, sel=0.08, turun=0.035, celah=0.0, tepi=0.0004, dalam=0.0004, tutup_celah=False, balik_n=True)
        m.warna = (10, 10, 11)
    for D, A, Di, md, nm in ((R2, med.atas, med.dari_atas, med, "bingkai_d"), (R2, med.atas, med.dari_atas, med, "bingkai_b"), (R, med.samping, med.dari_samping, med, "bingkai_b"), (R3, b.med2.muka, med.dari_muka, b.med2, "bingkai_b")):
        if nm in D:
            panel(m, A, Di, md, D[nm], PLASTIK, sel=0.08, turun=0.006, celah=0.0, tepi=0.0004, dalam=0.0004, tutup_celah=False, balik_n=True)
    # bibir jendela: jembatan antara muka luar dan lapisan dalam di sekeliling kaca
    for D, A, daftar in ((R, med.samping, ("kaca1", "kaca2", "kaca3")),):
        for nm in daftar:
            if nm not in D:
                continue
            l = D[nm][0][0]
            P = A(l)
            N = med.normal(P)
            n = len(l)
            c = P.mean(0)
            for s in (1, -1):
                S = np.array([s, 1, 1.0])
                Q0, Q1 = P - N * 0.004, P - N * 0.031
                t = np.cross(np.roll(P, -1, 0) - P, N)
                t = np.where(((c - P) * t).sum(1)[:, None] > 0, t, -t)
                t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
                m.warna = (16, 16, 17)
                tambah(m, np.concatenate([Q0, Q1]) * S, np.concatenate([t, t]) * S, [q for i in range(n) for q in ((i, (i + 1) % n, n + i), ((i + 1) % n, n + (i + 1) % n, n + i))], SEGEL)


def sabuk(b, m, u):
    """Sabuk pengaman: pita dari titik atas pilar tengah ke bawah jok."""
    zb = u["mata"][2] - 0.30
    for s in (-1, 1):
        ya = u["atap"] - 0.20
        x0 = s * (float(dinding(b, ya, zb, 0.050)))
        x1 = s * (float(dinding(b, u["lantai"] + 0.155, zb, 0.13)))
        m.warna = (30, 30, 32)
        P = [(x0, ya, zb), (x1, u["lantai"] + 0.125, zb - 0.01)]
        d = np.array([0, 0, 0.024])
        q = np.array([P[0] - d, P[0] + d, P[1] + d, P[1] - d])
        for nn in (1, -1):
            N = np.array([-s * nn, 0, 0.0])
            tambah(m, q, np.tile(N, (4, 1)), [(0, 1, 2), (0, 2, 3)], JOK)
        m.warna = (40, 40, 42)
        m.balok(x0 - 0.012, x0 + 0.012, ya - 0.03, ya + 0.045, zb - 0.032, zb + 0.032, PLASTIK, 0.008)


def kabin(b, R, R2, R3):
    """Seluruh kabin kecuali setir dan jarum. Hasil: (Mo kabin, Mo setir, Mo jarum, ukuran)."""
    u = ukuran(b)
    W = WARNA[b.j]
    zj = u["mata"][2] + 0.06
    u["z_jok"] = [zj] + ([zj - q for q in b.c.get("baris", (0.84 if b.ekor else 0.77,))] if b.c.get("jok_belakang", True) else [])
    m = Mo("kabin", b.tk)
    ya = dasbor(b, m, u, W)
    tuas(m, u)
    konsol(b, m, u, ya)
    pedal(m, u)
    y0 = u["lantai"] + b.c.get("jok_naik", 0.0)
    for s in (-1, 1):
        jok(m, s * abs(u["dx"]), zj, y0, W[3], rebah=b.c.get("rebah", 0.30))
    for zr in u["z_jok"][1:]:
        for s in (-1, 1):
            jok(m, s * 0.335 * b.kx, zr, y0 + 0.03, W[3], 0.64 * b.kx, *((0.47, True, 0.26) if b.j == "hatch" else (0.56, True, 0.24) if b.ekor else (0.44, True, 0.30)))
    p0, p1 = b.c["pintu"][:2]
    pintu_dalam(b, m, u, p1 - 0.02, p0 + 0.02, ya, W)
    if b.c.get("jok_belakang", True):
        pintu_dalam(b, m, u, b.c["pintu"][2] + 0.02, p1 - 0.03, ya, W, False)
    lapisan(b, m, u, W)
    lapisan_panel(b, m, R, R2, R3)
    sabuk(b, m, u)
    st = Mo("setir", b.tk)
    setir(st)
    jr = Mo("jarum", b.tk)
    jr.warna = (235, 40, 24)
    jr.balok(-0.0013, 0.0013, -0.010, 0.050, -0.0010, 0.0010, SEIN, 0.0004)
    jr.warna = (18, 18, 19)
    jr.putar([(0.009, -0.001), (0.009, 0.004), (0.006, 0.006), (0, 0.006)], PLASTIK, 18, (0, 0, 0), (0, 0, -1))
    return m, st, jr, u
