"""Badan luar mobil: permukaan halus per jenis, dipotong jadi panel (spatbor, pintu, kap, bemper, bagasi, atap) dengan celah sungguhan,
lampu berisi reflektor dan lensa, kaca bening, kisi depan, spion, gagang pintu, wiper, dan kolong."""
import math

import numpy as np

from bentuk import (CELAH, Medan, Mo, Sp, gauss, halus, kotak, lurus, panel, peta, satuan, sdf, smax, smin, sudut, tambah, tangga)

CAT, KROM, VELG, KILAP, PLASTIK, BAN, SEGEL, JOK, DASBOR, PLAFON, KARPET, LAYAR, LAMPU, REM, SEIN, LOGAM = range(16)
HITAM = (14, 14, 15)

J = {
    "sedan": dict(h2=2.2, hw=0.89, por=(-1.35, 1.35), rr=0.316, bawah=0.195, crown=0.055, r_bahu=0.07,
                  kap=[(-2.2, 0.985), (-2.05, 1.020), (-1.5, 1.035), (0.6, 1.005), (1.0, 0.985), (1.5, 0.915), (1.95, 0.815), (2.2, 0.735)],
                  depan=[(0.17, -0.13), (0.22, -0.055), (0.30, -0.018), (0.42, 0.0), (0.52, -0.004), (0.60, -0.022), (0.70, -0.060), (0.82, -0.13)],
                  belakang=[(0.20, -0.13), (0.27, -0.05), (0.36, -0.012), (0.48, 0.0), (0.60, -0.010), (0.74, -0.040), (0.90, -0.050), (1.02, -0.075)],
                  busur=(0.21, 0.13), garis=[(-2.2, 0.80), (-1.0, 0.785), (0.5, 0.745), (1.6, 0.69), (2.2, 0.66)],
                  kd=((1.02, 0.965), (0.18, 1.415)), kb=((-1.62, 1.010), (-0.82, 1.375)), atap=[(-1.2, 1.395), (-0.55, 1.440), (-0.1, 1.450), (0.35, 1.425)],
                  sisi=0.822, miring=0.27, lengkung=0.22, denah=[(-1.7, 0.925), (-0.9, 0.975), (-0.1, 1.0), (0.7, 0.985), (1.1, 0.96)],
                  pintu=(0.80, -0.18, -1.00), tiang=(-0.18,), sabuk=0.955, belakang_atas=None, web=dict(wx=1.0, bt=0.93, c0=-1.4, c1=0.9, ct=1.45)),
}


class Badan:
    def __init__(s, jenis, tk):
        s.j, s.tk = jenis, tk
        c = s.c = J[jenis]
        s.h2, s.hw = c["h2"], c["hw"]
        s.kap, s.fd, s.fb, s.grs = Sp(c["kap"]), Sp(c["depan"]), Sp(c["belakang"]), Sp(c["garis"])
        s.atap, s.denah = Sp(c["atap"]), Sp(c["denah"])
        s.Ra = c["rr"] + 0.042
        rho = s.hw * 0.95
        s.med = Medan(s.H, -(s.h2 - 0.72), s.h2 - 0.75, rho)
        s.tmax, s.tmin = s.med.za + rho * math.pi / 2, s.med.zb - rho * math.pi / 2

    # ---- permukaan ----
    def B(s, P):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
        c, hw, h2 = s.c, s.hw, s.h2
        yc = s.grs(z)
        # sisi: cembung ke luar di tengah, masuk di ambang bawah dan di atas; garis bahu tajam dengan cekungan di bawahnya
        d = 0.052 * tangga((0.36 - y) / 0.17) ** 1.4 + 0.10 * np.clip(y - 0.62, 0, 1) ** 1.6
        d = d + 0.013 * np.exp(-np.abs(yc - y) / 0.11) / (1 + np.exp(np.clip(-(yc - y) / 0.0045, -50, 50))) * tangga((h2 - 0.35 - np.abs(z)) / 0.5)
        d = d + 0.011 * gauss(y - 0.40, 0.065) * tangga((0.95 - np.abs(z)) / 0.35)
        for zc in c["por"]:
            q = np.sqrt((z - zc) ** 2 + (y - c["rr"]) ** 2)
            d = d - 0.013 * gauss(q - s.Ra, 0.055)
        pl = 0.045 * np.clip((z - 0.6) / (h2 - 0.6), 0, 1.3) ** 2 + 0.030 * np.clip((-z - 0.8) / (h2 - 0.8), 0, 1.3) ** 2
        sisi = x - (hw - pl - d)
        bw, bb = c["busur"]
        u = np.clip(x / hw, 0, 1.2)
        dp = z - (h2 + s.fd(y) - bw * u ** 2.4)
        bl = -z - (h2 + s.fb(y) - bb * u ** 2.4)
        rus = 0.007 * gauss(x - 0.46 - 0.10 * (1.2 - z), 0.045) * tangga((z - 0.9) / 0.3) * tangga((2.15 - z) / 0.4)      # rusuk kap mesin
        md = tangga((c["pintu"][0] + 0.22 - z) / 0.20) * tangga((z - c["pintu"][-1] + 0.46) / 0.30)         # di sepanjang pintu bahu miring sampai garis kaca
        at = y - (s.kap(z) + rus - c["crown"] * u ** 2.2 - 1.15 * md * np.maximum(x - c["sisi"] * s.denah(z) + 0.012, 0))
        f = smax(smax(sisi, dp, 0.17), bl, 0.13)
        return smax(f, at, c["r_bahu"])

    def G(s, P):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
        c = s.c
        q = np.clip(y - c["sabuk"], -0.3, 2)
        sisi = (x - (c["sisi"] * s.denah(z) - c["miring"] * q - c["lengkung"] * q * np.abs(q))) * 0.96

        def bidang(T, sg, cw, cb):
            (z0, y0), (z1, y1) = T
            tz, ty = z1 - z0, y1 - y0
            L = math.hypot(tz, ty)
            nz, ny = (ty / L, -tz / L) if sg > 0 else (-ty / L, tz / L)
            t = ((z - z0) * tz + (y - y0) * ty) / L / L
            return (z - z0) * nz + (y - y0) * ny + cw * x ** 2 - cb * 4 * t * (1 - t) * (np.abs(t - 0.5) < 1.2)
        kd = bidang(c["kd"], 1, 0.16, 0.014)
        kb = bidang(c["kb"], -1, 0.13, 0.012)
        at = y - (s.atap(z) - 0.075 * x ** 2 / 0.36)
        a = smax(smax(at, kd, 0.10), kb, 0.10)
        return np.maximum(smax(a, sisi, c.get("r_atap", 0.075), 2.2), c["sabuk"] - 0.10 - y)

    def H(s, P):
        z = P[..., 2]
        r = 0.012 + 0.075 * tangga((-z + s.c["pintu"][-1] - 0.14) / 0.35) * (s.c["belakang_atas"] is None) + 0.055 * tangga((z - s.c["pintu"][0] + 0.16) / 0.14)
        return smin(s.B(P), s.G(P), r)

    # ---- kurva bantu ----
    def t_z(s, z, y=0.5):
        """Koordinat t untuk letak z di sisi pada tinggi y."""
        z = np.asarray(z, float)
        t = z.copy() if z.ndim else np.array(float(z))
        for _ in range(6):
            P = s.med.samping(np.stack(np.broadcast_arrays(t, y), -1).reshape(-1, 2))
            t = t + (z - P[:, 2].reshape(np.shape(t)))
        return t

    def t_x(s, x, y, sg=1):
        """Koordinat t untuk letak x di muka depan (sg = 1) atau belakang."""
        a, b = (s.med.za, s.tmax) if sg > 0 else (s.med.zb, s.tmin)
        for _ in range(22):
            c = (a + b) / 2
            if s.med.samping([(c, y)])[0, 0] > x:
                a = c
            else:
                b = c
        return (a + b) / 2

    def rangka(s, ny=0.80, dz=0.02):
        """Kurva batas antara proyeksi samping dan atas: S1 bahu depan, S2 lingkar kabin, S3 bahu belakang. Hasil titik (t, y)."""
        t = np.arange(s.tmin + 1e-4, s.tmax, dz)
        ys = np.linspace(0.50, 2.25, 240)
        Q = np.stack(np.meshgrid(t, ys, indexing="ij"), -1).reshape(-1, 2)
        P = s.med.samping(Q)
        N = s.med.normal(P)[:, 1].reshape(len(t), -1)
        ada = P[:, 0].reshape(len(t), -1) > 1e-4
        sudut_ = (t > s.med.za) | (t < s.med.zb)
        ada[sudut_] = True
        u1, d1, u2 = {}, {}, {}
        for i in range(len(t)):
            k = (N[i] > ny)
            if not ada[i].all():
                k = k | (np.arange(len(ys)) >= np.argmin(ada[i]))
            g = np.where(k[1:] != k[:-1])[0]
            h = [ys[j] + (ys[1] - ys[0]) * np.clip((ny - N[i][j]) / (N[i][j + 1] - N[i][j] + 1e-12), 0, 1) for j in g]
            if abs(t[i]) > 1.75 or len(h) == 1 and h[0] < s.c["sabuk"] + 0.10 and abs(t[i]) > 0.7:
                u1[i] = h[0]
            elif len(h) == 1:
                u2[i] = h[0]
            elif len(h) >= 3:
                u1[i], d1[i], u2[i] = h[0], h[1], h[2]
            else:
                print("rangka?", t[i], h)
        T = lambda d, f: np.array([(t[i], d[i]) for i in sorted(d) if f(t[i])])
        L = []
        for sg in (1, -1):
            f = lambda q: q * sg > 0
            a, b = T(u1, f)[::sg], T(d1, f)[::sg]
            L.append((a, b))
        (a1, b1), (a3, b3) = L
        ujung = lambda a, b: (a[0] + b[0]) / 2 + (a[0] - a[1]) * (1, 0) * 0.5
        zk = s.c["kd"][0][0] - 0.265
        zk2 = s.c["kb"][0][0] + 0.42
        c = T(u2, lambda q: zk2 < q < zk)
        p1, p3 = ujung(a1, b1), ujung(a3, b3)
        a1[:, 1], a3[:, 1] = rata(a1[:, 1]), rata(a3[:, 1])
        c[:, 1] = rata(c[:, 1], 1)
        S1 = np.concatenate([[p1], a1, [(s.tmax, a1[-1, 1])]])
        S3 = np.concatenate([[p3], a3, [(s.tmin, a3[-1, 1])]])
        tut = lambda b, c: [(b + c) / 2 + (b - c) * 0]
        S2 = np.concatenate([lurus([p1, c[-1]], dz)[:-1], c[::-1], lurus([c[0], p3], dz)[1:]])
        return S1, S2, S3


def rata(y, n=3):
    k = np.ones(2 * n + 1) / (2 * n + 1)
    return np.convolve(np.concatenate([np.repeat(y[0], n), y, np.repeat(y[-1], n)]), k, "valid")


# ---- tata letak panel sedan ----
def garis_sedan(b):
    """Kurva dan benih di bidang samping (t, y) serta atas (x, z)."""
    c, Ra, rr = b.c, b.Ra, c_rr(b)
    S1, S2, S3 = b.rangka()
    T = lambda z, y: float(b.t_z(z, y))
    kv = [(S1, "sambung"), (S3, "sambung")]
    i2 = int(np.argmin(np.abs(S2[:len(S2) // 3, 0] - (c["kd"][0][0] - 0.275))))      # titik kaki pilar A
    kv += [(S2[:i2 + 1], "celah"), (S2[i2:], "sambung")]
    y0, y1 = c["bawah"], 1.6
    kv += [([(b.tmax, 0.10), (b.tmax, S1[-1, 1])], "sambung"), ([(b.tmin, 0.10), (b.tmin, S3[-1, 1])], "sambung")]
    bt = np.linspace(b.tmin, b.tmax, 160)
    kv.append((np.stack([bt, y0 + 0.02 * tangga((bt - 1.7) / 0.5) + 0.05 * tangga((-1.75 - bt) / 0.5)], -1), "celah"))
    busur = {}
    for i, zc in enumerate(c["por"]):
        a = np.linspace(math.radians(-24), math.radians(204), 64)
        z, y = zc + Ra * np.cos(a), rr + Ra * np.sin(a)
        kv.append((np.stack([b.t_z(z, y), y], -1), "celah"))
    ps = lambda zc, d, R: (zc + R * math.cos(math.radians(d)), rr + R * math.sin(math.radians(d)))
    S = lambda T_, **k: (halus([(T(z, y), y) for z, y in T_], 0.018), "celah")
    p0, p1, p2 = c["pintu"]
    pin = lambda z: float(np.interp(z, S2[::-1, 0] if S2[0, 0] > S2[-1, 0] else S2[:, 0], S2[::-1, 1] if S2[0, 0] > S2[-1, 0] else S2[:, 1]))
    d1 = S2[: i2 + 1]
    d3 = S2[int(np.argmin(S2[:, 0])):]
    d3 = d3[np.argsort(d3[:, 0])]
    W = lambda z: max(0.968, float(np.interp(z, d3[:, 0], d3[:, 1])) + 0.014 if z < d3[-1, 0] else 0)       # garis pinggang (tempat kaca bertemu badan)
    temu = lambda K, p: tuple(np.asarray(K)[np.argmin(np.linalg.norm(np.asarray(K) - np.asarray(p), axis=1))])
    # ambang bawah
    ya = 0.305
    a = np.linspace(c["por"][0] + Ra - 0.05, c["por"][1] - Ra + 0.05, 70)
    kv.append((np.stack([a, np.full(70, ya)], -1), "celah"))
    # pintu
    kv.append(S([(p0 + 0.02, 0.29), (p0 + 0.02, 0.5), (p0, 0.75), (p0 - 0.02, W(0) - 0.02), tuple(S2[0])]))
    kv.append((lurus([(p1, 0.29), (p1, 1.32)], 0.02), "celah"))
    b3 = [(-0.835, 0.29), (-0.85, 0.40), *[ps(c["por"][0], d, Ra + 0.052) for d in (22, 36, 50)], (p2 - 0.075, 0.80), (p2 - 0.09, W(-1.1) + 0.02)]
    kv.append(S(b3))
    # pinggang dan kaca
    zz = np.linspace(p0 - 0.02, -1.27, 90)
    kv.append((np.stack([zz, [W(z) for z in zz]], -1), "celah"))
    u2 = S2[i2: int(np.argmin(S2[:, 0])) + 1]
    u2 = u2[np.argsort(u2[:, 0])]
    atas = lambda z: float(np.interp(z, u2[:, 0], u2[:, 1]))
    dlo = [(p0 - 0.055, W(0))] + [(z, atas(z) - 0.045) for z in (0.60, 0.45, 0.28, 0.12, -0.05, -0.25, -0.45, -0.65, -0.82)] + [(-0.98, atas(-0.98) - 0.055), (-1.10, atas(-1.10) - 0.060), (-1.20, 1.045), (-1.27, W(-1.27))]
    kv.append((halus(dlo[:-1], 0.02), "celah"))
    kv.append((halus([dlo[-2], (-1.245, 1.0), dlo[-1]], 0.012), "celah"))
    dlo = np.array(dlo)
    at2 = lambda z: float(np.interp(z, dlo[1:-3][::-1, 0], dlo[1:-3][::-1, 1]))
    kc = 0.026
    k1 = sudut([(p0 - 0.165, W(0) + kc), (p1 + 0.045, W(0) + kc), (p1 + 0.045, at2(p1) - kc)] + [(z, at2(z) - kc) for z in (0.0, 0.15, 0.30, 0.45)] + [(0.57, at2(0.57) - kc - 0.008)], [0.02, 0.02, 0.03, 0.2, 0.2, 0.2, 0.2, 0.05], 0.018)
    k2 = sudut([(p1 - 0.045, W(0) + kc), (p1 - 0.045, at2(p1) - kc), (-0.40, at2(-0.40) - kc), (-0.60, at2(-0.60) - kc), (-0.80, at2(-0.80) - kc), (-0.93, at2(-0.93) - kc - 0.004), (-1.005, W(-1) + kc)], [0.02, 0.03, 0.2, 0.2, 0.2, 0.05, 0.02], 0.018)
    k3 = sudut([(-1.06, W(-1) + kc), (-1.00, at2(-0.99) - kc - 0.01), (-1.10, atas(-1.10) - 0.060 - kc), (-1.18, 1.030), (-1.205, W(-1.2) + kc)], [0.012, 0.012, 0.03, 0.03, 0.012], 0.012)
    kv += [(k1, "celah"), (k2, "celah"), (k3, "celah")]
    # lampu depan, bemper depan, kisi
    X = lambda x, y, sg=1: b.t_x(x, y, sg)
    lampu = halus([(X(0.44, 0.63), 0.632), (X(0.62, 0.62), 0.622), (T(1.93, 0.625), 0.622), (T(1.80, 0.65), 0.645), (T(1.66, 0.715), 0.712), (T(1.76, 0.735), 0.737), (T(1.93, 0.735), 0.735), (X(0.62, 0.72), 0.716), (X(0.44, 0.70), 0.696)], 0.014, True)
    kv.append((lampu, "celah"))
    kv.append(S([ps(c["por"][1], 38, Ra - 0.02), (1.70, 0.575), (1.79, 0.62), (1.815, 0.665)]))
    kv.append((lurus([temu(lampu, (T(1.84, 0.735), 0.735)), temu(S1, (T(1.85, 0.79), 0.79))], 0.02), "celah"))
    kisi = sudut([(X(0.39, 0.62), 0.628), (b.tmax + 0.2, 0.622), (b.tmax + 0.2, 0.690), (X(0.40, 0.69), 0.692)], [0.02, 0, 0, 0.02], 0.02)
    masuk = sudut([(X(0.40, 0.27), 0.268), (b.tmax + 0.2, 0.262), (b.tmax + 0.2, 0.445), (X(0.50, 0.44), 0.440)], [0.03, 0, 0, 0.03], 0.02)
    celah_ud = sudut([(X(0.70, 0.29), 0.292), (X(0.58, 0.29), 0.286), (X(0.63, 0.41), 0.415), (X(0.745, 0.44), 0.440)], 0.015, 0.012)
    kv += [(kisi, "celah"), (masuk, "celah"), (celah_ud, "celah")]
    # belakang
    kv.append(S([ps(c["por"][0], 142, Ra - 0.02), (-1.72, 0.555), (-1.88, 0.585)]))
    kv.append((halus([(T(-1.88, 0.585), 0.585), (X(0.80, 0.60, -1), 0.602), (X(0.62, 0.61, -1), 0.612), (X(0.3, 0.61, -1), 0.615), (b.tmin, 0.615)], 0.02), "celah"))
    tutup = halus([(X(0.62, 0.61, -1), 0.600), (X(0.655, 0.70, -1), 0.70), (X(0.665, 0.85, -1), 0.85), (X(0.66, 0.95, -1), 0.95), (X(0.655, 0.99, -1), 1.02)], 0.02)
    kv.append((tutup, "celah"))
    lb = halus([(X(0.36, 0.83, -1), 0.832), (X(0.60, 0.81, -1), 0.800), (T(-2.00, 0.77), 0.775), (T(-1.86, 0.79), 0.792), (T(-1.74, 0.885), 0.885), (T(-1.84, 0.905), 0.905), (T(-2.00, 0.905), 0.905), (X(0.60, 0.90, -1), 0.900), (X(0.36, 0.89, -1), 0.888)], 0.014, True)
    kv.append((lb, "celah"))
    dif = halus([(X(0.72, 0.24, -1), 0.20), (X(0.60, 0.33, -1), 0.335), (X(0.45, 0.35, -1), 0.352), (b.tmin, 0.352)], 0.02)
    kv.append((dif, "celah"))
    pel = sudut([(X(0.31, 0.65, -1), 0.655), (b.tmin - 0.2, 0.655), (b.tmin - 0.2, 0.785), (X(0.31, 0.78, -1), 0.785)], 0.015, 0.02)
    kv.append((pel, "celah"))
    m = b.tmax
    benih = {"spatbor": (1.35, 0.80), "ambang": (0.0, 0.25), "ambang_d": (T(1.35 - Ra - 0.02, 0.25), 0.26), "pintu_d": (0.3, 0.6), "pintu_b": (-0.6, 0.6), "samping_b": (-1.40, 0.85), "bemper_d": (m - 0.05, 0.53), "bemper_b": (b.tmin + 0.05, 0.50),
             "lampu_d": (X(0.62, 0.67), 0.67), "kisi": (m - 0.05, 0.66), "masuk": (m - 0.05, 0.35), "celah_ud": (X(0.67, 0.36), 0.36), "bagasi_b": (b.tmin + 0.05, 0.93), "lampu_b1": (T(-2.0, 0.85), 0.85), "lampu_b2": (X(0.5, 0.86, -1), 0.86),
             "difuser": (b.tmin + 0.05, 0.28), "pelat_b": (b.tmin + 0.05, 0.72),
             "bingkai1": (p1 + 0.022, 1.15), "bingkai2": (p1 - 0.022, 1.15), "bingkai3": (-1.235, W(-1.2) + 0.012), "kaca1": (0.2, 1.1), "kaca2": (-0.6, 1.1), "kaca3": (-1.10, 1.03)}
    del benih["ambang_d"]
    samping = (kv, benih)

    # ---- bidang atas (x, z) ----
    A = lambda S_: b.med.samping(S_)[:, [0, 2]]
    s1, s2a, s2b, s3 = A(S1), A(S2[:i2 + 1]), A(S2[i2:]), A(S3)
    for q in (s1, s3):
        q[-1, 0] = 0.0
    kv = [(s1, "sambung"), (s2a, "celah"), (s2b, "sambung"), (s3, "sambung")]
    zt, zb = float(s1[-1, 1]), float(s3[-1, 1])
    kv.append((lurus([(0, zt), (0, zb)], 0.05), "sambung"))
    kaki = s2b[0]
    # kap mesin
    kap = halus([(0, zt - 0.055), (0.30, zt - 0.075), (0.55, zt - 0.125), (0.66, zt - 0.20)], 0.02)
    kv.append((kap, "celah"))
    zkb = 1.105
    cw = halus([(0, zkb), (0.30, zkb - 0.008), (0.55, zkb - 0.03), (0.765, zkb - 0.075), tuple(kaki)], 0.02)
    kv.append((cw, "celah"))
    kap2 = halus([(0.66, zt - 0.20), (0.70, zt - 0.45), (0.735, zt - 0.75), temu(cw, (0.765, zkb - 0.075))], 0.02)
    kv.append((kap2, "celah"))
    # kaca depan
    zd = lambda x: 1.035 - 0.17 * x * x
    ss = s2b[: len(s2b) // 2]
    ss = ss[(ss[:, 1] > 0.2) & (ss[:, 1] < 0.70)]
    pa = lambda z, k=np.polyfit(ss[:, 1], ss[:, 0], 2): np.polyval(k, z)
    zz = (0.90, 0.70, 0.50, 0.30)
    kd = [(-0.2, 1.035), (0.0, 1.035), (0.3, zd(0.3)), (0.55, zd(0.55)), (float(pa(0.92)) - 0.045, zd(0.68))] + [(float(pa(z)) - 0.034, z) for z in zz] + [(0.52, 0.205), (0.28, 0.232), (0, 0.240), (-0.2, 0.240)]
    kd = sudut(kd, [0, 0, 0.2, 0.2, 0.03, 0.2, 0.2, 0.2, 0.05, 0.2, 0.2, 0, 0], 0.02)
    kv.append((kd, "celah"))
    kv.append((lurus([temu(kd, (0.75, 0.80)), tuple(kaki)], 0.02), "celah"))
    kv.append((sudut([(-0.2, 0.985), (0, 0.985), (0.3, zd(0.3) - 0.05), (0.54, zd(0.54) - 0.05), (float(pa(0.86)) - 0.085, 0.875)] + [(float(pa(z)) - 0.064, z) for z in (0.70, 0.50, 0.33)] + [(0.50, 0.255), (0.28, 0.282), (0, 0.290), (-0.2, 0.290)], [0, 0, 0.2, 0.2, 0.05, 0.2, 0.2, 0.05, 0.05, 0.2, 0, 0], 0.02), "sambung"))
    # atap dan kaca belakang
    sr = s2b[: int(np.argmin(s2b[:, 1])) + 1]
    sr = sr[(sr[:, 1] < -0.75) & (sr[:, 1] > -1.27)]
    pc = Sp(np.stack([sr[:, 1], sr[:, 0]], -1)[:: max(1, len(sr) // 6)])
    kb = [(-0.2, -0.79), (0, -0.79), (0.30, -0.78), (0.560, -0.745)] + [(float(pc(z)) - 0.055, z) for z in (-0.95, -1.15)] + [(0.635, -1.36), (0.625, -1.555), (0.35, -1.625), (0, -1.645), (-0.2, -1.645)]
    kb = sudut(kb, [0, 0, 0.2, 0.04, 0.2, 0.2, 0.2, 0.05, 0.2, 0, 0], 0.02)
    kv.append((kb, "celah"))
    kv.append((halus([temu(kd, (0.53, 0.21)), (0.575, 0.10), (0.590, -0.20), (0.590, -0.50), temu(kb, (0.55, -0.75))], 0.02), "celah"))
    kv.append((sudut([(-0.2, -0.84), (0, -0.84), (0.30, -0.83), (0.530, -0.80), (float(pc(-0.95)) - 0.095, -0.95), (float(pc(-1.15)) - 0.095, -1.15), (0.590, -1.36), (0.580, -1.510), (0.35, -1.575), (0, -1.595), (-0.2, -1.595)], [0, 0, 0.2, 0.05, 0.2, 0.2, 0.2, 0.05, 0.2, 0, 0], 0.02), "sambung"))
    # tutup bagasi
    kv.append((halus([(0, -1.70), (0.35, -1.685), (0.58, -1.655), (0.67, -1.63)], 0.02), "celah"))
    e = tutup[-6:]
    ex = b.med.samping([(tutup[-1][0], np.interp(tutup[-1][0], S3[::-1, 0], S3[::-1, 1]))])[0]
    kv.append((halus([(0.67, -1.63), (0.685, -1.80), (0.675, -1.95), (ex[0], ex[2] - 0.03)], 0.02), "celah"))
    benih = {"kap": (0.05, 1.6), "atas_d": (0.05, zt - 0.02), "cowl": (0.05, 1.07), "rangka_a": (float(pa(0.5)) - 0.015, 0.5), "bingkai_d": (0.02, 1.01), "kaca_d": (0.05, 0.6), "atap": (0.05, -0.3), "bingkai_b": (0.02, -1.62), "kaca_b": (0.05, -1.2), "bagasi": (0.05, -1.85)}
    return samping, (kv, benih), dict(tutup=tutup, S1=S1, S3=S3, W=W, zt=zt)


def c_rr(b):
    return b.c["rr"]


CAT_MOBIL = {"spatbor", "pintu_d", "pintu_b", "samping_b", "bemper_d", "bemper_b", "ambang", "bagasi_b", "kap", "atap", "rangka_a", "atas_d", "bagasi"}


def dalam_lampu(b, m, lingkar, dalamnya, k, warna, **a):
    """Mangkuk di balik lubang: dinding dari tepi lubang ke dalam, lalu dasar."""
    m.warna = warna
    panel(m, b.med.samping, b.med.dari_samping, b.med, lingkar, k, turun=dalamnya, celah=0.0, tepi=0.0005, dalam=0.0005, tutup_celah=False, **a)
    for l, j in lingkar[:1]:
        P = b.med.samping(l)
        N = b.med.normal(P)
        Q = P - N * dalamnya
        n = len(l)
        for sg in (1, -1):
            S = np.array([sg, 1, 1.0])
            for i in range(n):
                q = (i + 1) % n
                if P[i, 0] < 2e-3 and P[q, 0] < 2e-3:
                    continue
                t = np.cross(P[q] - P[i], N[i])
                c = P.mean(0) - P[i]
                t = t if t @ c > 0 else -t
                t = satuan(t)
                tambah(m, np.array([P[i], P[q], Q[q], Q[i]]) * S, np.array([t] * 4) * S, [(0, 1, 2), (0, 2, 3)], k)


def kulit(b, m, g):
    """Semua panel luar. m = badan, g = kaca."""
    (kv, bn), (kv2, bn2), ex = garis_sedan(b)
    R, R2 = peta(kv, bn), peta(kv2, bn2)
    med = b.med
    yb = [0.33, 0.40, 0.46, 0.60, 0.70] + [float(b.grs(0)) + d for d in (-0.10, -0.06, -0.03, -0.012, -0.004, 0.004, 0.02)] + [0.87, 0.90, 0.925, 0.945]
    s_ = lambda nm, k, w=(255, 255, 255), t=m, **a: (setattr(t, "warna", w), panel(t, med.samping, med.dari_samping, med, R[nm], k, garis_y=yb, **a))
    a_ = lambda nm, k, w=(255, 255, 255), t=m, **a: (setattr(t, "warna", w), panel(t, med.atas, med.dari_atas, med, R2[nm], k, **a))
    p0, p2, sb = b.c["pintu"][0], b.c["pintu"][-1], b.c["sabuk"]
    for nm in ("spatbor", "pintu_d", "pintu_b", "samping_b", "bemper_d", "bemper_b", "ambang", "bagasi_b"):
        s_(nm, CAT, sel=0.055, padat=[((p0 - 0.12, sb - 0.13), (p0 + 0.38, sb + 0.12), 0.017), ((p2 - 0.62, sb - 0.10), (p2 + 0.05, sb + 0.14), 0.020)])
    for nm in ("kap", "atap", "rangka_a", "atas_d", "bagasi"):
        a_(nm, CAT, sel=0.055, padat=[((0.62, p0 - 0.12), (0.92, p0 + 0.38), 0.017), ((0.58, p2 - 0.62), (0.90, p2 + 0.02), 0.020)])
    for nm in ("bingkai1", "bingkai2"):
        s_(nm, KILAP, HITAM, sel=0.05)
    a_("cowl", PLASTIK, HITAM, sel=0.05)
    s_("difuser", PLASTIK, HITAM, sel=0.05)
    s_("pelat_b", CAT, turun=0.010, sel=0.05)
    for nm in ("bingkai_d", "bingkai_b"):
        a_(nm, KILAP, (9, 9, 10), sel=0.05, turun=0.003, dalam=0.004)
    w = (180, 190, 188)
    for nm in ("kaca1", "kaca2", "kaca3"):
        s_(nm, KILAP, w, g, turun=0.004, dalam=0.003, tutup_celah=False)
    for nm in ("kaca_d", "kaca_b"):
        a_(nm, KILAP, w, g, turun=0.003, dalam=0.003, tutup_celah=False)
    for nm in ("kisi", "masuk", "celah_ud"):
        dalam_lampu(b, m, R[nm], 0.05, PLASTIK, (8, 8, 8))
    dalam_lampu(b, m, R["lampu_d"], 0.06, KILAP, (22, 23, 25))
    s_("lampu_d", KILAP, (236, 240, 242), g, turun=0.001, dalam=0.004, tutup_celah=False)
    for nm in ("lampu_b1", "lampu_b2"):
        dalam_lampu(b, m, R[nm], 0.035, REM, (60, 4, 4))
        s_(nm, REM, (150, 8, 6), g, turun=0.001, dalam=0.004, tutup_celah=False)
    return R, R2, ex


def ujung_garis(b, m, k, w, T, r, naik=0.0, n=10, titik=40, ny=None):
    """Lis bulat menempel di permukaan samping lewat titik (t, y); dicerminkan."""
    P = b.med.samping(np.asarray(T, float))
    N = b.med.normal(P)
    for sg in (1, -1):
        m.warna = w
        m.pipa((P + N * naik) * [sg, 1, 1], r, k, n, titik=titik)


def pelat_nomor(b, m, z_sg, y, x=0.0):
    P = b.med.samping([((b.tmax if z_sg > 0 else b.tmin), y)])[0]
    N = b.med.normal(P[None])[0]
    N = satuan([0, N[1], N[2]])
    o = P + N * 0.002
    m.R, m.o = np.stack([[1.0, 0, 0], np.cross(N, [1.0, 0, 0]), N], 1), o
    if z_sg < 0:
        m.R = np.stack([[-1.0, 0, 0], np.cross(N, [-1.0, 0, 0]), N], 1)
    m.warna = (18, 18, 19)
    m.balok(-0.178, 0.178, -0.088, 0.088, -0.004, 0.004, PLASTIK, 0.003)
    m.warna = (214, 208, 186)
    m.balok(-0.168, 0.168, -0.078, 0.078, 0.004, 0.0065, CAT + 4, 0.001)
    m.warna = (34, 40, 58)
    if m.tk == 0:
        ruas = dict(a=(0, 0.032, 0.012, 0.004), b=(0.010, 0.016, 0.004, 0.019), c=(0.010, -0.016, 0.004, 0.019), d=(0, -0.032, 0.012, 0.004), e=(-0.010, -0.016, 0.004, 0.019), f=(-0.010, 0.016, 0.004, 0.019), g=(0, 0, 0.011, 0.004))
        for i, h in enumerate(("bc", "abged", "acdfg", "", "abcdefg", "bcfg", "acdefg")):          # 125 846
            x0 = -0.128 + i * 0.0428
            for q in h:
                bx, by, w, t = ruas[q]
                m.balok(x0 + bx - w, x0 + bx + w, by - t, by + t, 0.0065, 0.0082, PLASTIK, 0.0008)
        for sx in (-1, 1):
            m.warna = (150, 150, 150)
            for sy in (-1, 1):
                m.putar([(0.005, 0.0), (0.005, 0.002), (0.0, 0.0028)], LOGAM, 10, m.o + m.R @ [sx * 0.10, sy * 0.066, 0.006], m.R[:, 2])
    m.di()


def lampu(b, m, g, R):
    """Isi lampu depan: dua lensa proyektor, garis lampu siang, reflektor; lampu belakang: garis menyala."""
    med = b.med
    T = lambda z, y: float(b.t_z(z, y))
    X = lambda x, y, sg=1: b.t_x(x, y, sg)
    L = R["lampu_d"][0][0]
    c = L.mean(0)
    lebar = lambda t: (lambda q: (q.min(), q.max()) if len(q) else (c[1], c[1]))(np.array([p[1] + (n[1] - p[1]) * (t - p[0]) / (n[0] - p[0]) for p, n in zip(L, np.roll(L, -1, 0)) if (p[0] - t) * (n[0] - t) < 0]))
    t0, t1 = L[:, 0].min(), L[:, 0].max()
    for f, r in ((0.80, 0.031), (0.58, 0.031), (0.37, 0.022)):
        t = t0 + (t1 - t0) * f
        a, d = lebar(t)
        r = min(r, (d - a) * 0.36)
        P = med.samping([(t, (a + d) / 2 + 0.004)])[0]
        N = satuan(med.normal(P[None])[0] * [1, 0.1, 1] + [0, 0, 1.1])
        for sg in (1, -1):
            S = np.array([sg, 1, 1.0])
            o, y = (P - med.normal(P[None])[0] * 0.040) * S, N * S
            m.warna = (150, 152, 156)
            m.putar([(r * 1.28, -0.02), (r * 1.28, 0.006), (r * 1.20, 0.012), (r * 1.08, 0.010), (r * 1.02, 0.0)], KROM, 26, o, y)
            m.warna = (225, 232, 240)
            m.putar([(r * 1.02, 0.0), (r * 0.94, 0.008), (r * 0.72, 0.016), (r * 0.40, 0.021), (0.0, 0.023)], LAMPU, 24, o, y)
    # garis lampu siang di tepi bawah
    ts = np.linspace(t0 + 0.045, t1 - 0.03, 18)
    q = np.array([(t, lebar(t)[0] + 0.011) for t in ts])
    P = med.samping(q)
    N = med.normal(P)
    for sg in (1, -1):
        m.warna = (244, 247, 250)
        m.pipa((P - N * 0.014) * [sg, 1, 1], 0.0052, LAMPU, 8, titik=36)
    m.warna = (214, 96, 16)
    P = med.samping([(X(0.665, 0.355), 0.355)])[0]
    N = med.normal(P[None])[0]
    for sg in (1, -1):
        S = np.array([sg, 1, 1.0])
        m.warna = (150, 152, 156)
        m.putar([(0.036, -0.02), (0.036, 0.004), (0.031, 0.006), (0.029, -0.004)], KROM, 24, (P - N * 0.034) * S, N * S)
        m.warna = (205, 210, 214)
        m.putar([(0.029, -0.004), (0.022, 0.002), (0.0, 0.005)], LAMPU, 24, (P - N * 0.034) * S, N * S)
    # belakang: dua garis menyala menembus kedua bagian
    A = np.concatenate([R["lampu_b2"][0][0], R["lampu_b1"][0][0]])
    t0, t1 = A[:, 0].min(), A[:, 0].max()
    for fr, k, w, r in ((0.72, REM, (235, 22, 14), 0.0075), (0.30, REM, (235, 22, 14), 0.0055)):
        q = []
        for t in np.linspace(t0 + 0.05, t1 - 0.07, 22):
            h = []
            for LL in (R["lampu_b2"][0][0], R["lampu_b1"][0][0]):
                h += [p[1] + (n[1] - p[1]) * (t - p[0]) / (n[0] - p[0]) for p, n in zip(LL, np.roll(LL, -1, 0)) if (p[0] - t) * (n[0] - t) < 0]
            if len(h) > 1:
                q.append((t, min(h) + (max(h) - min(h)) * fr))
        P = med.samping(q)
        N = med.normal(P)
        for sg in (1, -1):
            m.warna = w
            m.pipa((P - N * 0.016) * [sg, 1, 1], r, k, 8, titik=44)


def kisi(b, m, R):
    """Bilah kisi depan dan jaring lubang bawah."""
    med = b.med
    for nm, n, r, k, w, dl in (("kisi", 3, 0.0045, KILAP, (20, 20, 21), 0.012), ("masuk", 5, 0.0055, PLASTIK, (17, 17, 18), 0.022)):
        L = R[nm][0][0]
        y0, y1 = L[:, 1].min(), L[:, 1].max()
        for i in range(n):
            y = y0 + (y1 - y0) * (i + 1) / (n + 1)
            h = [p[0] + (q[0] - p[0]) * (y - p[1]) / (q[1] - p[1]) for p, q in zip(L, np.roll(L, -1, 0)) if (p[1] - y) * (q[1] - y) < 0]
            ts = np.linspace(min(h), max(h), 10)
            P = med.samping(np.stack([ts, np.full(10, y)], -1))
            P = P - med.normal(P) * dl
            m.warna = w
            P[-1, 0] = 0 if max(h) > b.tmax - 0.01 else P[-1, 0]
            Q = np.concatenate([P * [-1, 1, 1], P[::-1][1:]]) if max(h) > b.tmax - 0.01 else P
            m.pipa(Q, r, k, 6, titik=30)
        if m.tk == 0:                                             # bilah tegak tipis
            xs = np.linspace(-0.46, 0.46, 25 if nm == "masuk" else 0)
            for x in xs:
                t = b.t_x(abs(x), (y0 + y1) / 2) if abs(x) > 1e-3 else b.tmax
                if t < L[:, 0].min() + 0.03:
                    continue
                P = med.samping([(t, y0), (t, (y0 + y1) / 2), (t, y1)])
                P = (P - med.normal(P) * 0.027) * [1 if x >= 0 else -1, 1, 1]
                m.pipa(P, 0.0032, PLASTIK, 4, False, titik=4)
        # bingkai krom tipis di tepi lubang
        q = L[(L[:, 0] < b.tmax - 0.004)]
        i = int(np.argmax(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1)))
        q = np.roll(q, -i - 1, 0)
        if nm == "kisi":
            P = b.med.samping(q[::2])
            if P[0, 0] > P[-1, 0]:
                P = P[::-1]
            P[0, 0] = 0
            P = P[np.argsort(-P[:, 1])] if False else P
            tengah = lambda e: np.array([[0, P[e, 1], P[e, 2]]])
            atas_, bawah_ = tengah(0), tengah(-1)
            m.warna = (190, 193, 197)
            K = np.concatenate([atas_, P[1:], bawah_, (P[1:] * [-1, 1, 1])[::-1], atas_])
            m.pipa(K, 0.0042, KROM, 8, titik=110)


def spion(b, m, g):
    c = b.c
    zc, y = c["pintu"][0] - 0.10, c["sabuk"] + 0.105
    P = b.med.samping([(zc, c["sabuk"] + 0.03)])[0]
    for sg in (1, -1):
        o = np.array([sg * (P[0] + 0.135), y, zc - 0.03])
        def f(Q, sg=sg, o=o):
            q = (Q - o) * [sg, 1, 1]
            w = q[..., 0]
            d = np.sqrt((w / 0.108) ** 4 + ((q[..., 1] - 0.012 * w / 0.12) / 0.066) ** 4) ** 0.5
            dp = 0.075 * np.maximum(1 - d ** 2, 0) ** 0.5
            badan = np.maximum(np.maximum((d - 1) * 0.07, q[..., 2] - dp - 0.012), -q[..., 2] - 0.030)
            ceruk = np.maximum(np.maximum((d - 0.86) * 0.07, q[..., 2] + 0.022), -q[..., 2] - 0.1)
            return smax(badan, -ceruk, 0.004, 2)
        m.warna = (255, 255, 255)
        sdf(m, f, o - [0.14, 0.09, 0.05], o + [0.14, 0.09, 0.10], 0.0062, CAT)
        a = np.linspace(0, 2 * np.pi, m.n(36, 12), endpoint=False)
        s_ = lambda q: np.sign(q) * np.abs(q) ** 0.5
        m.warna = (175, 182, 188)
        E = np.stack([o[0] + 0.0925 * s_(np.cos(a)), o[1] + 0.0565 * s_(np.sin(a)) + 0.0, np.full(len(a), o[2] - 0.0235)], -1)
        n = len(a)
        tambah(m, np.concatenate([E, [o + [0, 0, -0.0235]]]), np.tile([0, 0, -1.0], (n + 1, 1)), [(i, (i + 1) % n, n) for i in range(n)], KROM)
        m.warna = HITAM
        m.pipa([(sg * (P[0] - 0.01), y - 0.085, zc + 0.01), (sg * (P[0] + 0.05), y - 0.062, zc + 0.005), (sg * (P[0] + 0.115), y - 0.045, zc - 0.005)], [0.024, 0.019, 0.022], KILAP, 14, titik=12)
        m.warna = (225, 110, 24)
        m.pipa([(o[0] - sg * 0.02, o[1] + 0.008, o[2] + 0.086), (o[0] + sg * 0.06, o[1] + 0.012, o[2] + 0.074), (o[0] + sg * 0.112, o[1] + 0.014, o[2] + 0.032)], 0.0045, SEIN, 8, titik=12)


def gagang(b, m):
    p0, p1, p2 = b.c["pintu"][:3]
    for z in (p1 + 0.16, p2 + 0.13)[: 2 if b.c.get("pintu_b", True) else 1]:
        y = float(b.grs(z)) + 0.055
        T = np.linspace(-0.105, 0.105, 13)
        P = b.med.samping(np.stack([z + T, y + 0.006 * (T / 0.1)], -1))
        N = b.med.normal(P)
        naik = 0.030 * (1 - np.clip(np.abs(T) / 0.105, 0, 1) ** 5) + 0.001
        for sg in (1, -1):
            m.warna = (255, 255, 255)
            Q = []
            a = np.linspace(0, 2 * np.pi, m.n(14, 6), endpoint=False)
            for i in range(len(T)):
                e = 1 - 0.35 * abs(T[i] / 0.105) ** 4
                Q.append((P[i] + N[i] * naik[i] + np.cos(a)[:, None] * [0, 0.0125 * e, 0] + np.sin(a)[:, None] * N[i] * 0.0065) * [sg, 1, 1])
            m.kulit(Q, CAT, keras=70, tutup=(True, True), balik=sg > 0)
            m.warna = (8, 8, 8)                                     # ceruk gelap di balik gagang
            u = np.linspace(0, 2 * np.pi, m.n(28, 10), endpoint=False)
            E = b.med.samping(np.stack([z + 0.058 * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** 0.8, y + 0.019 * np.sin(u)], -1))
            NE = b.med.normal(E)
            n = len(u)
            C = b.med.samping([(z, y)])
            tambah(m, np.concatenate([E + NE * 0.0006, C + b.med.normal(C) * 0.0006]) * [sg, 1, 1], np.concatenate([NE, b.med.normal(C)]) * [sg, 1, 1], [(i, (i + 1) % n, n) for i in range(n)], PLASTIK)


def wiper(b, m):
    W = lambda x, z: b.med.atas([(abs(x), z)])[0] * [1 if x >= 0 else -1, 1, 1]
    for x0, z0, x1, z1, x2, z2 in ((-0.62, 1.03, -0.30, 0.955, 0.24, 1.000), (0.02, 1.055, 0.30, 0.960, 0.66, 0.955)):
        m.warna = (12, 12, 13)
        A, B, C = W(x0, z0) + [0, 0.02, 0.0], W(x1, z1) + [0, 0.022, 0], W(x2, z2)
        m.pipa([A, (A + B) / 2 + [0, 0.012, 0], B], [0.009, 0.007, 0.005], PLASTIK, 8, titik=10)
        m.putar([(0.018, -0.02), (0.018, 0.004), (0.010, 0.012), (0, 0.013)], PLASTIK, 14, A, (0, 1, 0.3))
        D = 2 * W(x1, z1) - C
        xs = np.linspace(x1 - 0.30, x1 + 0.30, 12)
        zs = z1 + (z2 - z1) / (x2 - x1) * (xs - x1)
        P = np.array([W(x, z) for x, z in zip(xs, zs)])
        m.pipa(P + [0, 0.010, 0.004], 0.0055, SEGEL, 6, titik=20)


def kolong(b, m):
    """Ruang roda, lantai bawah, dan knalpot; semuanya gelap."""
    c = b.c
    y = c["bawah"] + 0.03
    m.warna = (10, 10, 10)
    for sg in (1, -1):
        for zc in c["por"]:
            R = b.Ra + 0.004
            a = np.linspace(math.radians(-22), math.radians(202), m.n(26, 8))
            zz, yy = zc + R * np.cos(a), c["rr"] + R * np.sin(a)
            xo = b.med.samping(np.stack([b.t_z(zz, yy), yy], -1))[:, 0] - 0.012
            xi = b.hw - 0.36
            P = np.stack([np.stack([sg * x, yy, zz], -1) for x in (xo, np.full(len(a), xi))])
            N = np.stack([0 * a, -np.sin(a), -np.cos(a)], -1)
            n = len(a)
            tambah(m, P.reshape(-1, 3), np.tile(N, (2, 1)), [t for i in range(n - 1) for t in ((i, i + 1, n + i), (i + 1, n + i + 1, n + i))], PLASTIK)
            C = np.array([sg * xi, c["rr"], zc])
            tambah(m, np.concatenate([P[1], [C]]), np.tile([sg, 0, 0], (n + 1, 1)), [(i, i + 1, n) for i in range(n - 1)], PLASTIK)
    zz = np.linspace(-b.h2 + 0.10, b.h2 - 0.12, m.n(26, 8))
    ts = np.concatenate([np.linspace(b.tmin, b.tmax, 200)])
    Pt = b.med.samping(np.stack([ts, np.full(200, y + 0.02)], -1))
    ko = np.argsort(Pt[:, 2])
    xx = np.minimum(np.interp(zz, Pt[ko, 2], Pt[ko, 0]) - 0.02, b.hw * 0.93).clip(0.05)
    n = len(zz)
    tambah(m, np.concatenate([np.stack([-xx, 0 * xx + y, zz], -1), np.stack([xx, 0 * xx + y, zz], -1)]), [(0, -1, 0)] * (2 * n), [t for i in range(n - 1) for t in ((i, i + 1, n + i), (i + 1, n + i + 1, n + i))], PLASTIK)
    m.warna = (150, 148, 144)
    if b.c.get("knalpot", True):
        zb = float(b.med.samping([(b.t_x(0.5, 0.26, -1), 0.26)])[0, 2])
        m.putar([(0.030, -0.12), (0.032, 0.0), (0.029, 0.002), (0.027, -0.03)], KROM, 22, (0.50, 0.235, zb + 0.004), (0, -0.04, -1))
        m.putar([(0.027, -0.03), (0.0, -0.03)], PLASTIK, 16, (0.50, 0.235, zb + 0.004), (0, -0.04, -1))


def roda(m, r, jenis, sg=1):
    """Satu roda berpusat di (0, 0, 0), muka ke +x (sg = 1): ban berkembang, velg, cakram, kaliper dipisah."""
    lb = {"suv": 0.118, "pikap": 0.122, "van": 0.106}.get(jenis, 0.103)
    f = r * {"suv": 0.655, "pikap": 0.64, "van": 0.63}.get(jenis, 0.695)
    w = lb
    ax = lambda T: [(a, h) for a, h in T]
    m.ke((0, 0, 0), (sg, 0, 0), (0, 0, 1))
    m.warna = (24, 24, 25)
    # ban: dinding samping, bahu, telapak dengan tiga alur keliling
    alur = []
    for h in (-0.050, 0.0, 0.050):
        hh = h * w / 0.103
        alur += [(r, hh - 0.0062), (r - 0.0065, hh - 0.0045), (r - 0.0065, hh + 0.0045), (r, hh + 0.0062)]
    prof = [(f - 0.004, -w * 0.80), (f + 0.010, -w * 0.94), (r * 0.80, -w * 1.02), (r * 0.90, -w * 0.99), (r * 0.965, -w * 0.88), (r - 0.0035, -w * 0.74)]
    prof += [(a, h) for a, h in alur] if m.tk == 0 else [(r, -w * 0.6), (r, w * 0.6)]
    prof += [(r - 0.0035, w * 0.74), (r * 0.965, w * 0.88), (r * 0.90, w * 0.99), (r * 0.80, w * 1.02), (f + 0.010, w * 0.94), (f - 0.004, w * 0.80)]
    m.putar(prof, BAN, 64, uv=None)
    if m.tk == 0:                                                 # alur melintang di bahu telapak
        m.warna = (12, 12, 12)
        for s_ in (-1, 1):
            for i in range(44):
                a = 2 * math.pi * i / 44
                e = np.array([math.cos(a), 0, math.sin(a)])
                q = np.array([-math.sin(a), 0, math.cos(a)])
                P = [e * (r + 0.0004) + [0, s_ * w * 0.62, 0], e * (r - 0.0025) + [0, s_ * w * 0.76, 0], e * (r * 0.967 + 0.0004) + [0, s_ * w * 0.885, 0]]
                Q = np.array([p + q * d for p in P for d in (-0.0028, 0.0028)])
                tambah(m, Q, np.repeat([e, satuan(e + [0, s_ * 0.6, 0]), satuan(e + [0, s_ * 1.2, 0])], 2, 0), [(0, 1, 2), (1, 3, 2), (2, 3, 4), (3, 5, 4)], BAN)
    # velg
    m.warna = (178, 181, 185)
    m.putar([(f * 0.93, -w * 0.80), (f * 0.90, -w * 0.2), (f * 0.90, w * 0.45), (f * 0.945, w * 0.78), (f * 0.965, w * 0.90), (f, w * 0.925), (f * 1.012, w * 0.90), (f * 1.012, w * 0.80)], VELG, 56)
    jr, ganda, lengk = {"sedan": (5, True, 0.0), "hatch": (6, False, 0.10), "suv": (5, False, 0.0), "van": (8, False, 0.0), "pikap": (6, False, 0.0)}[jenis]
    dua = (-1, 1) if ganda else (0,)
    for i in range(jr):
        for d in dua:
            a0 = 2 * math.pi * i / jr
            T = np.linspace(0, 1, 9)
            P = []
            u = np.linspace(0, 2 * np.pi, 13)[:-1]
            sq = lambda q: np.sign(q) * np.abs(q) ** 0.55
            for t in T:
                ra = f * (0.17 + 0.755 * t)
                sp = d * (0.10 + 0.125 * t ** 1.2) + lengk * t
                a = a0 + sp
                lw = f * ((0.050 + 0.020 * (1 - t) ** 2 + 0.018 * t ** 6) if ganda else (0.095 + 0.03 * (1 - t) ** 2 + 0.05 * t ** 4) * (0.72 if jr > 6 else 1.0))
                h = w * (0.70 - 0.16 * math.sin(math.pi * min(t * 1.1, 1)) * 0.6 + 0.10 * t ** 3)
                e, q = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
                P.append(e * ra + np.outer(sq(np.cos(u)) * lw, q) + np.outer(sq(np.sin(u)) * 0.013 - 0.013, [0, 1, 0]) + [0, h, 0])
            m.kulit(P, VELG, keras=50, tutup=(False, False))
            m.warna = (178, 181, 185)
    m.putar([(f * 0.21, w * 0.30), (f * 0.215, w * 0.60), (f * 0.19, w * 0.70), (f * 0.125, w * 0.715)], VELG, 30)
    m.warna = (30, 30, 32)
    m.putar([(f * 0.125, w * 0.715), (f * 0.118, w * 0.745), (f * 0.05, w * 0.76), (0, w * 0.762)], KILAP, 26)
    m.warna = (120, 122, 126)
    if m.tk == 0:
        for i in range(5):
            a = 2 * math.pi * (i + 0.5) / 5
            m.putar([(0.0105, w * 0.52), (0.0105, w * 0.665), (0.008, w * 0.69), (0, w * 0.69)], KROM, 6, (0, 0, 0), None) if False else None
            o = m.R @ np.array([math.cos(a) * f * 0.165, w * 0.70, math.sin(a) * f * 0.165])
            m.putar([(0.0085, -0.02), (0.0085, 0.004), (0.006, 0.007), (0, 0.007)], KROM, 6, o, (sg, 0, 0))
        m.ke((0, 0, 0), (sg, 0, 0), (0, 0, 1))
    # cakram rem dan dinding gelap di belakangnya
    m.warna = (128, 126, 122)
    cr = f * 0.74
    m.putar([(cr, w * 0.02), (cr, w * 0.14), (f * 0.42, w * 0.14)], LOGAM, 44)
    m.warna = (60, 58, 56)
    m.putar([(f * 0.42, w * 0.14), (f * 0.40, w * 0.36), (0, w * 0.36)], LOGAM, 30)
    m.warna = (9, 9, 9)
    m.putar([(f * 0.90, w * 0.0), (0, w * 0.0)], PLASTIK, 30)
    m.di()


def kaliper(m, r, o, sg, jenis, depan):
    f = r * 0.655
    m.warna = (74, 76, 80)
    a0 = math.radians(150 if depan else 30)
    a = np.linspace(a0 - 0.42, a0 + 0.42, 9)
    P = []
    for q in a:
        e = np.array([0, math.sin(q), math.cos(q)])
        P.append([np.asarray(o) + e * ra + [sg * h, 0, 0] for ra, h in ((f * 0.50, 0.040), (f * 0.52, 0.052), (f * 0.78, 0.052), (f * 0.81, 0.040), (f * 0.81, -0.03), (f * 0.50, -0.03))])
    m.kulit(P, LOGAM, keras=30, tutup=(True, True), balik=sg > 0)


def buat(jenis, tk=0):
    b = Badan(jenis, tk)
    m, g = Mo("badan", tk), Mo("kaca", tk)
    R, R2, ex = kulit(b, m, g)
    lampu(b, m, g, R)
    kisi(b, m, R)
    pelat_nomor(b, m, 1, 0.525)
    pelat_nomor(b, m, -1, 0.72)
    spion(b, m, g)
    gagang(b, m)
    wiper(b, m)
    kolong(b, m)
    rd = {}
    for sg in (1, -1):
        rd[sg] = Mo("roda_ki" if sg > 0 else "roda_ka", tk)
        roda(rd[sg], b.c["rr"], jenis, sg)
        for i, z in enumerate(b.c["por"]):
            kaliper(m, b.c["rr"], (sg * (b.hw - 0.125), b.c["rr"], z), sg, jenis, i == 1)
    return b, m, g, rd, R, R2
