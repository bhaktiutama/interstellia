"""Mobil parkir: sedan, hatchback, SUV, van, pikap, dan lampu atap taksi. Rancangan sendiri, tanpa merek.

python -I mobil.py <folder>      menulis Mobil.glb dan Mobil.blend (tiga tingkat detail)
Moncong ke +z, titik asal di aspal di tengah mobil; ukuran luar sama dengan kotak mobil versi web.
Badan = selubung penampang sepanjang z (samping, bahu, kap), kabin = selubung kedua dari garis jendela ke atap.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from benda import BAJA, CAT, CATMOBIL, KACA, KARET, KROM, NYALA, Benda, simpan  # noqa
import numpy as np

HIT = (18, 19, 20)
J = {   # panjang, lebar, poros roda, jari-jari roda; kap(z, y); sabuk(z, y); atap(z, y); kaca depan z0 z1, belakang z0 z1; pilar samping
    "sedan": dict(L=4.40, W=1.78, por=(-1.36, 1.35), rr=0.315, bawah=0.21, kap=[(-2.18, 0.93), (-1.95, 1.00), (-1.45, 1.015), (0.60, 0.985), (0.92, 0.965), (1.60, 0.88), (2.02, 0.765), (2.18, 0.66)],
                  sabuk=[(-2.2, 0.84), (-1.5, 0.915), (0.0, 0.90), (1.0, 0.875), (2.2, 0.70)], atap=[(-1.62, 0.99), (-0.86, 1.36), (-0.55, 1.425), (-0.10, 1.445), (0.22, 1.415), (0.98, 0.955)], pilar=[-1.02, -0.17, 0.62], bak=None, bh=0.12),
    "hatch": dict(L=4.00, W=1.74, por=(-1.24, 1.25), rr=0.315, bawah=0.21, kap=[(-1.98, 0.98), (-1.80, 1.02), (0.55, 1.00), (0.85, 0.99), (1.45, 0.90), (1.84, 0.78), (1.98, 0.68)],
                  sabuk=[(-2.0, 0.95), (-1.0, 0.94), (0.8, 0.90), (2.0, 0.72)], atap=[(-1.90, 1.00), (-1.55, 1.36), (-1.25, 1.44), (-0.5, 1.475), (0.10, 1.445), (0.90, 0.985)], pilar=[-1.10, -0.22, 0.55], bak=None, bh=0.10),
    "suv": dict(L=4.60, W=1.86, por=(-1.40, 1.40), rr=0.37, bawah=0.29, kap=[(-2.28, 1.14), (-2.10, 1.18), (0.70, 1.16), (1.0, 1.145), (1.75, 1.07), (2.12, 0.95), (2.28, 0.84)],
                sabuk=[(-2.3, 1.08), (-1.0, 1.08), (1.0, 1.04), (2.3, 0.88)], atap=[(-2.20, 1.16), (-1.90, 1.66), (-1.70, 1.745), (-0.6, 1.79), (0.20, 1.765), (1.02, 1.14)], pilar=[-1.20, -0.24, 0.62], bak=None, bh=0.075),
    "van": dict(L=5.00, W=1.92, por=(-1.62, 1.58), rr=0.345, bawah=0.27, kap=[(-2.48, 1.10), (-2.35, 1.12), (1.20, 1.11), (1.45, 1.09), (2.05, 0.98), (2.35, 0.86), (2.48, 0.76)],
                sabuk=[(-2.5, 1.06), (1.2, 1.04), (2.5, 0.80)], atap=[(-2.44, 2.05), (-1.5, 2.08), (-0.5, 2.09), (0.55, 2.04), (1.52, 1.085)], pilar=[0.02, 0.98], bak=None, bh=0.03),
    "pikap": dict(L=5.30, W=1.88, por=(-1.68, 1.68), rr=0.37, bawah=0.30, kap=[(-2.62, 1.12), (-0.62, 1.13), (0.80, 1.14), (1.15, 1.13), (2.05, 1.06), (2.48, 0.96), (2.62, 0.84)],
                  sabuk=[(-2.65, 1.04), (1.0, 1.04), (2.65, 0.90)], atap=[(-0.62, 1.16), (-0.47, 1.66), (-0.30, 1.735), (0.10, 1.755), (0.42, 1.73), (1.12, 1.125)], pilar=[0.38], bak=(-2.50, -0.66), bh=0.07),
}


def kurva(t, z, lunak=0.10):
    """Garis patah dihaluskan sedikit."""
    t = np.asarray(t, float)
    zz = np.asarray(z, float)
    return sum(np.interp(zz + d, t[:, 0], t[:, 1]) * w for d, w in ((-lunak, 0.2), (-lunak / 2, 0.2), (0, 0.2), (lunak / 2, 0.2), (lunak, 0.2)))


def buat(jenis, tk):
    c = J[jenis]
    m = Benda(jenis, tk < 2)
    L, W, h2 = c["L"], c["W"], c["L"] / 2
    putih = lambda: setattr(m, "warna", (255, 255, 255))
    zu = h2 - 0.03                                            # ujung selubung; muka depan dan belakang mencembung keluar

    def lebar(z):                                             # denah: menyempit di moncong dan buritan
        a = np.clip((np.abs(z) - (h2 - 0.75)) / 0.75, 0, 1)
        b = np.clip((np.abs(z) - (h2 - 0.21)) / 0.18, 0, 1)            # sudut membulat
        return W / 2 * (1 - np.where(np.asarray(z) > 0, 0.13, 0.07) * a ** 2.2) - 0.085 * (1 - np.sqrt(1 - 0.985 * b ** 2))

    def samping(y, z):                                        # setengah lebar badan di tinggi y
        yb = kurva(c["sabuk"], z)
        ym = c["bawah"] + 0.60 * (yb - c["bawah"])
        lekuk = 0.012 * np.exp(-((y - (yb - 0.16)) / 0.035) ** 2)
        return lebar(z) * (1 - 0.20 * np.clip((y - ym), 0, 1) ** 1.5 - 0.22 * np.clip((ym - y), 0, 1) ** 2) - lekuk

    def rendah(z):
        y = c["bawah"] + 0.10 * np.clip((abs(z) - (h2 - 0.55)) / 0.55, 0, 1)
        for zc in c["por"]:
            d, R = abs(z - zc), c["rr"] + 0.058
            if d < R:
                y = max(y, c["rr"] + math.sqrt(R * R - d * d))
        return y

    # ---- selubung badan ----
    zs = {-zu, zu} | ({s_ * (zu - d) for s_ in (-1, 1) for d in ((0.012, 0.035, 0.07, 0.12) if tk == 0 else (0.03, 0.09))} if tk < 2 else set())
    for zc in c["por"]:
        R = c["rr"] + 0.058
        for a in np.linspace(0, math.pi, (15, 11, 7)[tk]):
            zs.add(round(zc + R * math.cos(a), 4))
    for z in np.linspace(-zu, zu, (34, 18, 8)[tk]):
        if all(abs(z - q) > 0.03 for q in zs):
            zs.add(round(z, 4))
    if c["bak"]:
        zs |= {c["bak"][0], c["bak"][1]}
    zs = np.array(sorted(zs))
    ns, nb, nk = (9, 5, 4), (6, 3, 2), (6, 4, 2)

    def penampang(z):
        yb, yk = float(kurva(c["sabuk"], z)), float(kurva(c["kap"], z))
        yb = min(yb, yk - 0.035)
        lo = rendah(z)
        p = []
        for t in np.linspace(0, 1, ns[tk] + 1):
            y = lo + (yb - lo) * t
            p.append((float(samping(y, z)), y))
        xb = p[-1][0]
        r = yk - yb
        for a in np.linspace(0, math.pi / 2, nb[tk] + 1)[1:]:  # bahu
            p.append((xb - c["bh"] * (1 - math.cos(a)) - 0.2 * c["bh"] * a, yb + r * 0.80 * math.sin(a)))
        xk = p[-1][0]
        for t in np.linspace(1, 0, nk[tk] + 1)[1:]:             # kap melengkung tipis
            p.append((xk * t, yb + r * 0.80 + r * 0.20 * (1 - t ** 2.2)))
        return np.array(p)

    PP = np.array([penampang(z) for z in zs])                  # (nz, nj, 2)
    putih()
    bk = c["bak"]
    n_bahu = ns[tk] + nb[tk]
    for sg in (-1, 1):
        G = np.stack([PP[..., 0] * sg, PP[..., 1], np.broadcast_to(zs[:, None], PP.shape[:2])], -1).transpose(1, 0, 2)   # (j, z, 3)
        if bk:
            iz = [int(np.argmin(abs(zs - q))) for q in bk]
            m.grid(G[:n_bahu + 1], CATMOBIL, balik=sg > 0)
            m.grid(G[n_bahu:, iz[1]:], CATMOBIL, balik=sg > 0)
            m.grid(G[n_bahu:, :iz[0] + 1], CATMOBIL, balik=sg > 0)
        else:
            m.grid(G, CATMOBIL, balik=sg > 0)
    if bk:                                                     # bak pikap: dinding dalam dan lantai
        z0, z1 = bk
        x = float(penampang(-1.6)[n_bahu][0])
        y1, y0 = float(penampang(-1.6)[n_bahu][1]), 0.66
        m.warna = (40, 41, 42)
        for q, n in ((((-x, y0, z0), (-x, y0, z1), (-x, y1, z1), (-x, y1, z0)), (1, 0, 0)), (((x, y0, z1), (x, y0, z0), (x, y1, z0), (x, y1, z1)), (-1, 0, 0)),
                     (((-x, y0, z1), (x, y0, z1), (x, y1, z1), (-x, y1, z1)), (0, 0, -1)), (((x, y0, z0), (-x, y0, z0), (-x, y1, z0), (x, y1, z0)), (0, 0, 1)),
                     (((-x, y0, z1), (-x, y0, z0), (x, y0, z0), (x, y0, z1)), (0, 1, 0))):
            q = np.array(q)
            m.segi(q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), n) > 0 else q[::-1], CAT, n)
        if tk == 0:
            for i in range(9):
                xx = -x + 0.12 + i * (2 * x - 0.24) / 8
                m.kotak(xx - 0.03, xx + 0.03, y0, y0 + 0.014, z0 + 0.02, z1 - 0.02, CAT, 0.005, "y")
        putih()

    # ---- muka depan dan belakang ----
    def muka(sg):
        z = sg * zu
        p = penampang(z)
        ys = p[: n_bahu + 1, 1]
        xs = p[: n_bahu + 1, 0]
        cb = 0.135 if sg > 0 else 0.085

        def titik(u, v):                                       # u -1..1, v = tinggi sebenarnya
            x = np.interp(v, ys, xs) * u
            atas = np.interp(np.abs(x), p[::-1, 0][:nk[tk] + 1], p[::-1, 1][:nk[tk] + 1]) if v > ys[-1] - 0.001 else v
            t = (v - ys[0]) / (ys[-1] - ys[0])
            t = min(max(t, 0), 1)
            zz = z + sg * cb * (1 - abs(u) ** 2.4) * (1 - 0.35 * (1 - t) ** 2 - t ** 7)
            zz += sg * 0.035 * math.exp(-((v - (ys[0] + 0.24)) / 0.09) ** 2) * (1 - abs(u) ** 6)      # bemper
            return (x, atas, zz)
        nu, nv = (18, 10, 4)[tk], (12, 6, 3)[tk]
        G = np.array([[titik(u, v) for u in np.linspace(-1, 1, nu + 1)] for v in ys[0] + (ys[-1] - ys[0]) * (1 - (1 - np.linspace(0, 1, nv + 1)) ** 1.6)])
        putih()
        m.grid(G, CATMOBIL, balik=sg < 0)
        m.warna = HIT                                          # sambungan kap di tepi atas muka
        return titik, ys

    fd, yd = muka(1)
    fb, yb_ = muka(-1)

    def tempel(f, u0, u1, v0, v1, k, w, sg, naik=0.006, n=6, bulat=0.0, nv=2):
        """Lembar mengikuti lengkung muka: gril, lampu, pelat."""
        m.warna = w
        us, vs = np.linspace(u0, u1, max(2, n if tk < 2 else 2)), np.linspace(v0, v1, nv + 1)
        P = []
        for j, v in enumerate(vs):
            t = j / nv
            s = bulat * (1 - math.sqrt(max(0, 1 - (2 * t - 1) ** 2)))
            a, b = u0 + s * (u1 - u0), u1 - s * (u1 - u0)
            P.append([np.add(f(u, v), (0, 0, sg * naik)) for u in np.linspace(a, b, len(us))])
        m.grid(np.array(P), k, balik=sg < 0)

    hd, hb = yd[-1] - yd[0], yb_[-1] - yb_[0]
    v = lambda t: yd[0] + hd * t
    w_ = lambda t: yb_[0] + hb * t
    van = jenis == "van"
    tempel(fd, -0.50, 0.50, v(0.56), v(0.80), KARET, (12, 12, 13), 1, 0.004, 10, 0.06, 4)       # gril
    if tk < 2:
        for t in np.linspace(0.585, 0.775, 5 if tk == 0 else 3):
            tempel(fd, -0.485, 0.485, v(t) - 0.006, v(t) + 0.006, KROM if jenis in ("sedan", "pikap") else KARET, (150, 152, 155) if jenis in ("sedan", "pikap") else (44, 45, 47), 1, 0.012, 9, 0, 1)
        m.pipa([np.add(fd(u, v(0.81)), (0, 0, 0.006)) for u in np.linspace(-0.52, 0.52, 11)], 0.008, KROM, 6)
    tempel(fd, -0.62, 0.62, v(0.10), v(0.27), KARET, (14, 14, 15), 1, 0.006, 10, 0.05, 3)       # lubang udara bawah
    for s in (-1, 1):                                          # lampu depan: rumah gelap, lensa, reflektor
        a, b = sorted((s * 0.56, s * 0.95))
        tempel(fd, a, b, v(0.58), v(0.84), KACA, (16, 17, 19), 1, 0.007, 7, 0.10, 4)
        if tk < 2:
            for u in (0.665, 0.80):
                p = np.array(fd(s * u, v(0.71))) + (0, 0, 0.004)
                m.warna = (226, 230, 234)
                m.bubut([(0.050, 0.004), (0.043, 0.011), (0.020, 0.013), (0.001, 0.013)], KROM, 18, p, "z")
            tempel(fd, *sorted((s * 0.86, s * 0.955)), v(0.62), v(0.80), NYALA, (120, 58, 14), 1, 0.010, 3, 0.1, 2)
        a, b = sorted((s * 0.62, s * 0.96))                    # lampu belakang
        if jenis in ("hatch", "suv", "van"):
            a, b = sorted((s * 0.80, s * 0.965))
        tempel(fb, a, b, w_(0.56 if jenis != "van" else 0.48), w_(0.86 if jenis != "van" else 0.92), KACA, (92, 8, 8), -1, 0.007, 6, 0.08, 4)
        if tk < 2:
            tempel(fb, a + 0.02, b - 0.02, w_(0.64), w_(0.70), KACA, (170, 164, 158), -1, 0.010, 4, 0, 1)
    for f, sg, t0 in ((fd, 1, 0.33), (fb, -1, 0.34)):         # pelat nomor
        yy = (v if sg > 0 else w_)(t0)
        p = np.array(f(0, yy + 0.05))
        m.di((0, yy + 0.05, p[2]))
        m.warna = (206, 200, 178)
        m.kotak(-0.155, 0.155, -0.078, 0.078, *((0.0, 0.016) if sg > 0 else (-0.016, 0.0)), CAT, 0.004, "")
        if tk == 0:
            m.warna = (38, 44, 60)
            for i in range(6):
                x = -0.115 + i * 0.046
                m.kotak(x - 0.012, x + 0.012, -0.032, 0.032, *((0.016, 0.0175) if sg > 0 else (-0.0175, -0.016)), CAT, 0, "")
        m.di()
    if tk < 2:                                                 # garis bemper
        for f, sg, q in ((fd, 1, v), (fb, -1, w_)):
            tempel(f, -0.985, 0.985, q(0.47), q(0.482), KARET, (10, 10, 10), sg, 0.003, 14, 0, 1)

    # ---- kabin ----
    at = c["atap"]
    z0, z1 = at[0][0], at[-1][0]
    zk = {z0, z1}
    pil = c["pilar"]
    for z in list(np.linspace(z0, z1, (24, 13, 7)[tk])):
        zk.add(round(float(z), 4))
    pw = 0.032
    tegak = [z for p_ in pil for z in (p_ - pw, p_ + pw)]
    zk = [z for z in zk if all(abs(z - q) > 0.02 for q in tegak)] + tegak
    zk = np.array(sorted(zk))
    ymax = max(y for _, y in at)
    kd = [z for z, y in at if y > ymax - 0.10]                  # rentang atap datar
    kd0, kd1 = min(kd), max(kd)
    frac = [0.0, 0.10, 0.5, 0.86, 1.0] if tk < 2 else [0.0, 0.14, 0.86, 1.0]

    def kabin(z):
        yk = float(kurva(c["kap"], z)) - 0.05
        yr = max(float(kurva(at, z, 0.06)), yk + 0.012)
        x0 = float(penampang(z)[n_bahu][0]) + 0.02
        naik = (yr - yk) / (ymax - yk)
        x1 = x0 - (0.21 if jenis != "van" else 0.10) * naik
        p = [(x0 + (x1 - x0) * t - 0.02 * math.sin(math.pi * t) * -1 * naik, yk + (yr - yk) * 0.94 * t) for t in frac]
        r = 0.05 * naik + 0.002
        for a in np.linspace(0, math.pi / 2, 5 if tk < 2 else 3)[1:]:
            p.append((x1 - r * (1 - math.cos(a)) - 0.01 * a, yk + (yr - yk) * 0.94 + (yr - yk) * 0.06 * math.sin(a) * 0.75))
        xa = p[-1][0]
        ya = p[-1][1]
        for t in ((0.93, 0.6, 0.3, 0.0) if tk < 2 else (0.93, 0.0)):
            p.append((xa * t, ya + (yr - ya + 0.022 * naik) * (1 - t ** 2)))
        return np.array(p)

    K = np.array([kabin(z) for z in zk])
    nf = len(frac) - 1
    ntepi = nf + (4 if tk < 2 else 2) + 1                       # baris pertama di dalam bingkai kaca depan
    zdp = [z for z, y in at][-2]
    for sg in (-1, 1):
        G = np.stack([K[..., 0] * sg, K[..., 1], np.broadcast_to(zk[:, None], K.shape[:2])], -1).transpose(1, 0, 2)
        N = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0))
        N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
        for j in range(G.shape[0] - 1):
            for i in range(G.shape[1] - 1):
                za, zb = zk[i], zk[i + 1]
                zt = (za + zb) / 2
                tinggi = kurva(at, zt, 0.06) - kurva(c["kap"], zt)
                k, w = CATMOBIL, (255, 255, 255)
                if 1 <= j < nf - 0 and tinggi > 0.10:           # jendela samping
                    pl = any(abs(zt - q) < pw for q in pil)
                    dalam = z0 + 0.20 < zt < z1 - 0.26
                    if van and zt < pil[0]:
                        dalam = False
                    if pl and (not van or zt > 0):
                        k, w = KARET, (16, 16, 17)
                    elif dalam and j < nf - 0:
                        k, w = KACA, (14, 17, 18)
                if j >= ntepi and (zt > kd1 or zt < kd0) and tinggi > 0.05 and not (van and zt < 0):
                    k, w = KACA, (14, 17, 18)
                m.warna = w
                q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
                P = np.array([G[a] for a in q])
                if np.linalg.norm(np.cross(P[2] - P[0], P[3] - P[1])) < 1e-9:
                    continue
                NN = np.array([N[a] for a in q])
                if sg > 0:
                    P, NN = P[::-1], -NN[::-1]
                m.segi(P, k, NN)
    if van:                                                    # dinding belakang van
        Kb = K[0]
        putih()
        n = nf + (4 if tk < 2 else 2) + 1
        ys_ = np.concatenate([[0.98], Kb[1:n, 1], [Kb[-1, 1]]])
        xs_ = np.concatenate([[Kb[0, 0]], Kb[1:n, 0], [Kb[n - 1, 0] * 0.9]])
        P = np.array([[(x_ * u, y_, z0 - 0.04 * (1 - abs(u) ** 8) * (1 - (j / (len(ys_) - 1)) ** 9)) for u in (-1, -0.985, -0.95, -0.5, 0, 0.5, 0.95, 0.985, 1)] for j, (x_, y_) in enumerate(zip(xs_, ys_))])
        m.grid(P, CATMOBIL, balik=True)
    if van and tk < 2:                                         # jendela pintu belakang van
        for s in (-1, 1):
            m.warna = (14, 17, 18)
            y0, y1 = 1.28, 1.72
            zz = lambda y: z0 - 0.046
            q = [(s * 0.10, y0, zz(y0)), (s * 0.62, y0, zz(y0)), (s * 0.58, y1, zz(y1)), (s * 0.10, y1, zz(y1))]
            m.segi(q if s < 0 else q[::-1], KACA, (0, 0.1, -1))

    # ---- garis pintu, gagang, spion, lis ----
    if tk < 2:
        def garis(z, ya, yb, geser=0.0, w=0.0035):
            m.warna = (6, 6, 6)
            ys = np.linspace(ya, yb, 9 if tk == 0 else 4)
            for s in (-1, 1):
                P = np.array([[(s * (float(samping(y, z)) + 0.0012), y, z + geser * (y - ya) + d) for d in (-w, w)] for y in ys])
                m.grid(P, KARET, balik=s > 0)
        b0 = c["bawah"] + 0.06
        pin = {"sedan": [0.86, -0.17, -0.98], "hatch": [0.80, -0.22, -0.86], "suv": [0.92, -0.24, -1.02], "van": [1.30, 0.02], "pikap": [1.02, -0.50]}[jenis]
        yk_ = lambda z: float(min(kurva(c["sabuk"], z), kurva(c["kap"], z) - 0.035))
        for z in pin:
            garis(z, max(b0, rendah(z) + 0.02), yk_(z))
        if van:
            garis(-1.15, max(b0, rendah(-1.15) + 0.02), yk_(-1.15))
        for a, b in zip(pin[:-1], pin[1:]):                    # tepi bawah pintu
            m.warna = (6, 6, 6)
            for s in (-1, 1):
                zz = np.linspace(b, a, 6)
                P = np.array([[(s * (float(samping(y, z)) + 0.0012), max(y, rendah(z) + 0.02), z) for z in zz] for y in (b0, b0 + 0.007)])
                m.grid(P, KARET, balik=s > 0)
        for a, b in zip(pin[:-1], pin[1:]):                    # gagang
            z = b + 0.17
            y = yk_(z) - 0.10
            for s in (-1, 1):
                x = s * (float(samping(y, z)) + 0.001)
                m.warna = (255, 255, 255)
                m.pipa([(x, y, z - 0.085), (x + s * 0.030, y + 0.004, z - 0.06), (x + s * 0.032, y + 0.004, z + 0.05), (x, y, z + 0.08)], 0.010, CATMOBIL, 6)
        for s in (-1, 1):                                      # spion
            zc = z1 - 0.32
            y = float(kurva(c["kap"], zc)) + 0.06
            x = float(samping(yk_(zc), zc)) - 0.05
            m.warna = (16, 16, 17)
            m.pipa([(s * x, y - 0.03, zc), (s * (x + 0.13), y + 0.02, zc - 0.01)], 0.016, KARET, 6)
            m.di((s * (x + 0.19), y + 0.055, zc - 0.01), yaw=-s * 0.12)
            m.warna = (255, 255, 255)
            m.kotak(-0.10, 0.10, -0.062, 0.062, -0.035, 0.055, CATMOBIL, 0.026, "")
            m.warna = (150, 156, 160)
            m.kotak(-0.084, 0.084, -0.048, 0.048, -0.038, -0.034, KROM, 0.0, "Z")
            m.di()
        m.warna = (24, 24, 25)                                 # lis samping
        yl = c["bawah"] + 0.27
        for s in (-1, 1):
            zz = np.linspace(c["por"][0] + c["rr"] + 0.10, c["por"][1] - c["rr"] - 0.10, 10)
            m.pipa([(s * (float(samping(yl, z)) + 0.003), yl, z) for z in zz], 0.011, KARET, 5)
        for s in (-1, 1):                                      # wiper
            m.batang((s * 0.30, float(kurva(at, z1 - 0.06, 0.06)) + 0.03, z1 - 0.055), (s * 0.30 - 0.42, float(kurva(at, z1 - 0.20, 0.06)) + 0.035, z1 - 0.19), 0.007, KARET, 4)
    # ---- kolong, ruang roda, roda ----
    m.warna = (9, 9, 9)
    y = c["bawah"] + 0.05
    q = W / 2 * 0.80
    m.segi([(-q, y, zu - 0.06), (-q, y, -zu + 0.06), (q, y, -zu + 0.06), (q, y, zu - 0.06)], KARET, (0, -1, 0))
    for zc in c["por"]:
        R = c["rr"] + 0.056
        a = np.linspace(-0.25, math.pi + 0.25, (15, 9, 6)[tk])
        for s in (-1, 1):
            xo, xi = s * (float(samping(c["rr"] + 0.25, zc)) - 0.004), s * (W / 2 - 0.34)
            P = np.array([[(x, c["rr"] + R * math.sin(q), zc + R * math.cos(q)) for q in a] for x in (xo, xi)])
            m.warna = (9, 9, 9)
            m.grid(P, KARET, balik=s < 0)
            m.segi([(xi, c["rr"] + R * math.sin(q), zc + R * math.cos(q)) for q in (a if s < 0 else a[::-1])], KARET, (s, 0, 0))
            if tk == 0:                                        # bibir lengkung roda
                m.warna = (255, 255, 255)
                m.pipa([(s * (float(samping(c["rr"] + R * math.sin(q), zc)) - 0.002), c["rr"] + R * math.sin(q), zc + R * math.cos(q)) for q in np.linspace(0.05, math.pi - 0.05, 17)], 0.007, CATMOBIL, 5)
            roda(m, s * (W / 2 - 0.125), zc, c["rr"], s, tk, jenis)
    if tk == 0:
        m.warna = (110, 108, 104)
        m.pipa([(-0.48, c["bawah"] + 0.02, -zu + 0.3), (-0.48, c["bawah"] + 0.03, -h2 - 0.02)], 0.026, BAJA, 10, tutup=False)
    return m


def roda(m, x, z, r, s, tk, jenis):
    m.di((x, r, z), yaw=0 if s > 0 else math.pi)
    n = (28, 16, 10)[tk]
    m.warna = (24, 24, 25)
    w, f = 0.10, r * 0.66
    prof = [(f, -w * 0.9), (r * 0.80, -w), (r * 0.95, -w * 0.93), (r, -w * 0.72), (r, w * 0.72), (r * 0.95, w * 0.93), (r * 0.80, w), (f, w * 0.88)] if tk < 2 else [(f, -w), (r, -w * 0.8), (r, w * 0.8), (f, w * 0.9)]
    rin, m.rinci = m.rinci, True
    m.bubut(prof, KARET, n, (0, 0, 0), "x")
    m.warna = (142, 145, 148)
    m.bubut([(f * 0.93, w * 0.30), (f * 0.95, w * 0.70), (f, w * 0.88), (f * 1.02, w * 0.86)], KROM, n, (0, 0, 0), "x")
    if tk < 2:
        m.warna = (14, 14, 14)
        m.bubut([(f * 0.95, w * 0.30), (0.001, w * 0.30)], KARET, n, (0, 0, 0), "x")
        m.warna = (150, 153, 156)
        jr = {"sedan": 10, "hatch": 5, "suv": 6, "van": 8, "pikap": 6}[jenis]
        for i in range(jr):                                    # jari-jari velg
            a = 2 * math.pi * i / jr
            ca, sa = math.cos(a), math.sin(a)
            lb = 0.52 * f * math.pi / jr
            P = []
            for q, t, xx in ((0.16, 0.75, 0.62), (0.5, 0.70, 0.66), (0.95, 1.0, 0.66)):
                rr = f * q
                P.append([(w * xx, rr * ca - d * lb * t * sa, rr * sa + d * lb * t * ca) for d in (-1, 1)])
            P = np.array(P)
            m.grid(P, KROM, balik=True)
            for e, d in ((0, 0), (1, 1)):
                Q = np.array([[P[j, e], P[j, e] - [w * 0.28, 0, 0]] for j in range(3)])
                m.grid(Q, KROM, balik=e == 1)
        m.bubut([(f * 0.24, w * 0.55), (f * 0.23, w * 0.74), (f * 0.15, w * 0.80), (0.001, w * 0.80)], KROM, 14, (0, 0, 0), "x")
        if tk == 0:
            m.warna = (90, 92, 94)
            for i in range(5):
                a = 2 * math.pi * (i + 0.5) / 5
                m.bubut([(0.009, w * 0.62), (0.008, w * 0.75), (0.001, w * 0.76)], BAJA, 6, (0, f * 0.33 * math.cos(a), f * 0.33 * math.sin(a)), "x")
    else:
        m.bubut([(f * 0.95, w * 0.60), (0.001, w * 0.70)], KROM, n, (0, 0, 0), "x")
    m.rinci = rin
    m.di()


def siluet(jenis):
    """Tingkat terjauh (di atas 85 m): badan, kabin berkaca, dan roda dengan sekitar 200 segitiga; garis luarnya sama."""
    c = J[jenis]
    m = Benda(jenis, False)

    def luar(P, k, halus=False):                               # tiap segi empat dihadapkan menjauhi sumbu badan
        P = np.asarray(P, float)
        for j in range(P.shape[0] - 1):
            for i in range(P.shape[1] - 1):
                p = np.array([P[j, i], P[j, i + 1], P[j + 1, i + 1], P[j + 1, i]])
                n = np.cross(p[2] - p[0], p[3] - p[1])
                if np.linalg.norm(n) < 1e-8:
                    continue
                q = p.mean(0)
                m.segi(p if np.dot(n, q - (0, 0.55, 0.85 * q[2])) > 0 else p[::-1], k)

    h2, W = c["L"] / 2, c["W"] / 2
    zb = [-h2, -h2 + 0.12] + [z for z, _ in c["kap"][1:-1] if abs(z) < h2 - 0.2] + [h2 - 0.12, h2]
    G = []
    for z in zb:
        q = W * (0.86 if abs(z) > h2 - 0.05 else 0.97 if abs(z) > h2 - 0.3 else 1.0)
        yk, ys = float(kurva(c["kap"], z)), float(kurva(c["sabuk"], z))
        if c["bak"] and c["bak"][0] < z < c["bak"][1]:
            yk -= 0.02
        G.append([(-q * 0.95, c["bawah"], z), (-q, ys * 0.62, z), (-q * 0.95, yk - 0.02, z), (-q * 0.80, yk, z), (q * 0.80, yk, z), (q * 0.95, yk - 0.02, z), (q, ys * 0.62, z), (q * 0.95, c["bawah"], z)])
    m.warna = (255, 255, 255)
    G = np.array(G)
    luar(G.transpose(1, 0, 2), CATMOBIL, halus=False)
    for i in (0, -1):                       # muka depan dan belakang
        r = G[i]
        luar(np.stack([r[:4], r[7:3:-1]]), CATMOBIL, halus=False)
        for sg in (-1, 1):
            m.warna = (150, 18, 14) if i == 0 else (205, 205, 196)
            y = float(kurva(c["sabuk"], r[0][2])) * 0.80
            m.kotak(sg * W * 0.62 - 0.17, sg * W * 0.62 + 0.17, y - 0.06, y + 0.06, *sorted((r[0][2], r[0][2] + (-0.012 if i == 0 else 0.012))), CAT, 0.0, "z")
        m.warna = (255, 255, 255)
    at = c["atap"]
    K = []
    ym = max(y for _, y in at)
    for z, y in at:
        yk = min(float(kurva(c["kap"], z)) - 0.01, y - 0.002)
        n = (y - yk) / (ym - yk + 1e-6)
        xb, xa = W * 0.90, W * (0.90 - (0.20 if jenis != "van" else 0.08) * n)
        K.append([(-xb, yk, z), (-xa, yk + (y - yk) * 0.86, z), (-xa * 0.9, y, z), (xa * 0.9, y, z), (xa, yk + (y - yk) * 0.86, z), (xb, yk, z)])
    K = np.array(K)
    for a, b in ((0, 2), (4, 6)):
        m.warna = (12, 14, 15)
        P = K[:, a:b] if jenis != "van" else K[-2:, a:b]
        luar(P.transpose(1, 0, 2), KACA, halus=False)
        if jenis == "van":
            m.warna = (255, 255, 255)
            luar(K[:-1, a:b].transpose(1, 0, 2), CATMOBIL, halus=False)
    for i in range(len(at) - 1):                                # kaca depan dan belakang, atap di tengah
        miring = abs(at[i + 1][1] - at[i][1]) / (at[i + 1][0] - at[i][0]) > 0.45
        m.warna = (12, 14, 15) if miring else (255, 255, 255)
        luar(K[i:i + 2, 1:5].transpose(1, 0, 2), KACA if miring else CATMOBIL, halus=False)
    if jenis == "van":
        luar(np.stack([K[0][:3], K[0][5:2:-1]]), CATMOBIL, halus=False)
    for zc in c["por"]:
        for sg in (-1, 1):
            m.di((sg * (W - 0.10), c["rr"], zc), yaw=0 if sg > 0 else math.pi)
            m.warna = (16, 16, 17)
            m.bubut([(c["rr"], -0.1), (c["rr"], 0.115), (c["rr"] * 0.62, 0.118)], KARET, 8, (0, 0, 0), "x")
            m.warna = (120, 122, 124)
            m.bubut([(c["rr"] * 0.62, 0.118), (0.001, 0.118)], CAT, 8, (0, 0, 0), "x")
            m.di()
    return m


def taksi(tk):
    """Lampu atap taksi, dipasang di atas sedan."""
    m = Benda("taksi", tk < 2)
    m.warna = (236, 226, 196)
    m.kotak(-0.26, 0.26, 1.475, 1.60, -0.36, -0.20, NYALA, 0.03, "y")
    m.warna = (20, 20, 20)
    m.kotak(-0.20, 0.20, 1.44, 1.478, -0.34, -0.22, KARET, 0.0, "y")
    if tk == 0:
        m.kotak(-0.17, 0.17, 1.515, 1.56, -0.2, -0.198, KARET, 0, "z")
    return m


DAFTAR = [lambda t, j=j: buat(j, t) if t < 3 else siluet(j) for j in J] + [taksi]
if __name__ == "__main__":
    simpan(sys.argv[1], "Mobil", DAFTAR, 48, 4)
