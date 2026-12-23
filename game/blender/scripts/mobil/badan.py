"""Badan luar mobil: permukaan halus per jenis, dipotong jadi panel (spatbor, pintu, kap, bemper, bagasi, atap) dengan celah sungguhan,
lampu berisi reflektor dan lensa, kaca bening, kisi depan, spion, gagang pintu, wiper, dan kolong."""
import math

import numpy as np

from bentuk import (CELAH, Medan, Mo, Sp, gauss, halus, kotak, lurus, panel, peta, satuan, sdf, smax, smin, sudut, tambah, tangga)

CAT, KROM, VELG, KILAP, PLASTIK, BAN, SEGEL, JOK, DASBOR, PLAFON, KARPET, LAYAR, LAMPU, REM, SEIN, LOGAM = range(16)
HITAM = (14, 14, 15)
KACA_JAUH = (0.0018, 0.0022, 0.0024)                             # kaca mobil jauh: hitam mengilap, warna linear

J = {
    "sedan": dict(h2=2.2, hw=0.89, por=(-1.35, 1.35), rr=0.316, bawah=0.195, crown=0.055, r_bahu=0.07,
                  kap=[(-2.2, 0.985), (-2.05, 1.020), (-1.5, 1.035), (0.6, 1.005), (1.0, 0.985), (1.5, 0.915), (1.95, 0.815), (2.2, 0.735)],
                  depan=[(0.17, -0.13), (0.22, -0.055), (0.30, -0.018), (0.42, 0.0), (0.52, -0.004), (0.60, -0.022), (0.70, -0.060), (0.82, -0.13)],
                  belakang=[(0.20, -0.13), (0.27, -0.05), (0.36, -0.012), (0.48, 0.0), (0.60, -0.010), (0.74, -0.040), (0.90, -0.050), (1.02, -0.075)],
                  busur=(0.21, 0.13), garis=[(-2.2, 0.80), (-1.0, 0.785), (0.5, 0.745), (1.6, 0.69), (2.2, 0.66)],
                  kd=((1.02, 0.965), (0.18, 1.415)), kb=((-1.62, 1.010), (-0.82, 1.375)), atap=[(-1.2, 1.395), (-0.55, 1.440), (-0.1, 1.450), (0.35, 1.425)],
                  sisi=0.822, miring=0.27, lengkung=0.22, denah=[(-1.7, 0.925), (-0.9, 0.975), (-0.1, 1.0), (0.7, 0.985), (1.1, 0.96)],
                  pintu=(0.80, -0.18, -1.00), tiang=(-0.18,), sabuk=0.955, belakang_atas=None, web=dict(wx=1.0, bt=0.93, c0=-1.4, c1=0.9, ct=1.45)),
    "hatch": dict(h2=2.0, hw=0.872, por=(-1.30, 1.25), rr=0.316, bawah=0.20, crown=0.055, r_bahu=0.07,
                  kap=[(-2.0, 1.000), (-1.0, 1.030), (0.25, 1.012), (0.66, 0.990), (1.15, 0.935), (1.70, 0.835), (2.0, 0.750)],
                  belakang=[(0.20, -0.13), (0.27, -0.05), (0.36, -0.012), (0.48, 0.0), (0.60, -0.008), (0.74, -0.030), (0.90, -0.058), (1.02, -0.095)],
                  busur=(0.21, 0.13), garis=[(-2.0, 0.825), (-1.0, 0.80), (0.4, 0.755), (1.4, 0.70), (2.0, 0.67)],
                  kd=((0.67, 0.978), (-0.13, 1.440)), kb=((-1.885, 1.000), (-1.60, 1.420)), atap=[(-1.66, 1.420), (-1.1, 1.468), (-0.5, 1.482), (-0.15, 1.468), (0.05, 1.445)],
                  sisi=0.806, miring=0.27, lengkung=0.20, denah=[(-1.9, 0.925), (-1.2, 0.965), (-0.4, 1.0), (0.4, 0.985), (0.8, 0.96)],
                  pintu=(0.45, -0.44, -0.95), sabuk=0.965, belakang_atas="tegak", jend=(-1.33, -1.52), blk=dict(bemper=0.61, lampu=(0.800, 0.945), pelat=0.72),
                  web=dict(wx=0.98, bt=0.93, c0=-1.78, c1=0.55, ct=1.48)),
    "suv": dict(h2=2.3, hw=0.942, por=(-1.45, 1.45), rr=0.365, bawah=0.27, crown=0.050, r_bahu=0.075,
                kap=[(-2.3, 1.140), (-1.0, 1.170), (0.5, 1.155), (0.95, 1.135), (1.5, 1.088), (2.05, 0.985), (2.3, 0.895)],
                belakang=[(0.27, -0.13), (0.36, -0.05), (0.46, -0.012), (0.58, 0.0), (0.75, -0.006), (0.92, -0.024), (1.08, -0.048), (1.20, -0.075)],
                busur=(0.19, 0.11), garis=[(-2.3, 0.965), (-1.0, 0.945), (0.5, 0.90), (1.6, 0.855), (2.3, 0.82)],
                kd=((0.93, 1.118), (0.16, 1.730)), kb=((-2.215, 1.150), (-1.985, 1.700)), atap=[(-2.05, 1.725), (-1.4, 1.775), (-0.6, 1.800), (0.0, 1.785), (0.35, 1.745)],
                sisi=0.878, miring=0.25, lengkung=0.11, denah=[(-2.2, 0.935), (-1.4, 0.975), (-0.3, 1.0), (0.7, 0.985), (1.1, 0.96)],
                pintu=(0.71, -0.24, -1.066), jok_naik=0.12, sabuk=1.100, belakang_atas="tegak", jend=(-1.74, -1.88), blk=dict(bemper=0.72, lampu=(0.905, 1.075), pelat=0.83),
                web=dict(wx=1.05, bt=1.08, c0=-2.05, c1=0.80, ct=1.80)),
    "van": dict(h2=2.5, hw=0.955, por=(-1.70, 1.60), rr=0.335, bawah=0.235, crown=0.050, r_bahu=0.07,
                kap=[(-2.5, 1.085), (-1.0, 1.095), (1.0, 1.085), (1.45, 1.068), (1.9, 1.000), (2.3, 0.890), (2.5, 0.800)],
                belakang=[(0.235, -0.12), (0.30, -0.045), (0.40, -0.010), (0.52, 0.0), (0.70, -0.004), (0.90, -0.012), (1.08, -0.024), (1.20, -0.034)],
                busur=(0.24, 0.07), garis=[(-2.5, 0.90), (-1.0, 0.89), (0.5, 0.86), (1.6, 0.80), (2.5, 0.72)],
                kd=((1.50, 1.055), (0.66, 1.945)), kb=((-2.465, 1.100), (-2.385, 1.970)), atap=[(-2.4, 2.010), (-1.5, 2.062), (-0.5, 2.080), (0.35, 2.055), (0.8, 1.985)],
                sisi=0.892, miring=0.095, lengkung=0.070, denah=[(-2.4, 0.955), (-1.5, 0.985), (-0.3, 1.0), (0.8, 0.985), (1.5, 0.945)],
                pintu=(1.10, 0.08, -1.04), jok_naik=0.17, baris=(0.86, 1.72), sabuk=1.075, belakang_atas="tegak", geser=True, jend=(-2.13, -2.18), blk=dict(bemper=0.52, lampu=(0.66, 1.06), pelat=0.82, tegak=True),
                web=dict(wx=1.08, bt=1.0, c0=-2.42, c1=1.35, ct=2.08)),
    "pikap": dict(h2=2.65, hw=0.945, por=(-1.80, 1.75), rr=0.375, bawah=0.30, crown=0.045, r_bahu=0.07,
                  kap=[(-2.65, 1.065), (-0.5, 1.080), (0.6, 1.112), (1.05, 1.105), (1.7, 1.068), (2.35, 0.985), (2.65, 0.905)],
                  belakang=[(0.30, -0.10), (0.40, -0.03), (0.52, 0.0), (0.70, -0.003), (0.90, -0.008), (1.10, -0.014)],
                  busur=(0.17, 0.05), garis=[(-2.65, 0.90), (-1.0, 0.90), (0.5, 0.885), (1.6, 0.85), (2.65, 0.80)],
                  kd=((1.08, 1.090), (0.33, 1.690)), kb=((-0.480, 1.080), (-0.440, 1.700)), atap=[(-0.45, 1.730), (-0.1, 1.762), (0.2, 1.760), (0.45, 1.720)],
                  sisi=0.878, miring=0.25, lengkung=0.11, denah=[(-0.5, 0.985), (0.0, 1.0), (0.7, 0.985), (1.2, 0.96)],
                  pintu=(0.86, -0.27), jok_naik=0.03, sabuk=1.060, belakang_atas="bak", pintu_b=False, jok_belakang=False, rebah=0.16, knalpot=False,
                  jend=(-0.27, -0.27), blk=dict(bemper=0.60, lampu=(0.70, 1.01), pelat=0.485, tegak=True), bak=dict(z0=-2.56, z1=-0.565, x=0.735, y=0.64),
                  web=dict(wx=1.06, bt=1.0, c0=-0.45, c1=0.95, ct=1.78)),
}
for _j, _c in J.items():                                           # muka depan memakai profil sedan yang diregangkan setinggi mobilnya
    if "depan" not in _c:
        _k = (_c["kap"][-1][1] - _c["bawah"]) / (0.735 - 0.195)
        _c["depan"] = [(_c["bawah"] + (y - 0.195) * _k, d) for y, d in J["sedan"]["depan"]]


# muka depan tiap jenis, dinyatakan di ukuran sedan: garis lampu (x < 1: lebar; > 1: letak z), kisi atas, dan lubang bawah ((x bawah, x atas), (y bawah, y atas))
MUKA = {
    "sedan": dict(lampu=[(0.44, 0.632), (0.62, 0.622), (1.93, 0.622), (1.80, 0.645), (1.66, 0.712), (1.76, 0.737), (1.93, 0.735), (0.62, 0.716), (0.44, 0.696)], kisi=((0.39, 0.40), (0.622, 0.692)), masuk=((0.40, 0.50), (0.262, 0.444)), pelat=0.525, bilah=(3, 0.0045)),
    "hatch": dict(lampu=[(0.47, 0.622), (0.62, 0.598), (1.93, 0.590), (1.80, 0.618), (1.645, 0.720), (1.74, 0.752), (1.93, 0.742), (0.62, 0.722), (0.47, 0.694)], kisi=((0.41, 0.43), (0.652, 0.690)), masuk=((0.46, 0.52), (0.245, 0.455)), pelat=0.550, bilah=(1, 0.0050)),
    "suv": dict(lampu=[(0.46, 0.652), (0.62, 0.640), (1.93, 0.636), (1.80, 0.652), (1.68, 0.708), (1.77, 0.735), (1.93, 0.735), (0.62, 0.722), (0.46, 0.710)], kisi=((0.31, 0.40), (0.560, 0.708)), masuk=((0.46, 0.50), (0.245, 0.385)), pelat=0.472, bilah=(5, 0.0085)),
    "van": dict(lampu=[(0.53, 0.612), (0.66, 0.588), (1.93, 0.580), (1.80, 0.612), (1.60, 0.742), (1.70, 0.775), (1.92, 0.748), (0.66, 0.724), (0.53, 0.690)], kisi=((0.45, 0.47), (0.640, 0.690)), masuk=((0.48, 0.54), (0.255, 0.440)), pelat=0.540, bilah=(2, 0.0050)),
    "pikap": dict(lampu=[(0.50, 0.600), (0.62, 0.597), (1.94, 0.596), (1.83, 0.602), (1.775, 0.660), (1.79, 0.730), (1.93, 0.738), (0.62, 0.728), (0.50, 0.712)], kisi=((0.43, 0.44), (0.530, 0.712)), masuk=((0.44, 0.47), (0.245, 0.340)), pelat=0.436, bilah=(3, 0.0130)),
}


class Badan:
    def __init__(s, jenis, tk):
        s.j, s.tk, s.simpan = jenis, tk, {}
        c = s.c = J[jenis]
        s.h2, s.hw = c["h2"], c["hw"]
        s.kap, s.fd, s.fb, s.grs = Sp(c["kap"]), Sp(c["depan"]), Sp(c["belakang"]), Sp(c["garis"])
        s.atap, s.denah = Sp(c["atap"]), Sp(c["denah"])
        s.Ra = c["rr"] + 0.042
        rho = s.hw * 0.95
        s.med = Medan(s.H, -(s.h2 - 0.72), s.h2 - 0.75, rho)
        s.med2 = Medan(s.G, s.med.zb, s.med.za, rho)              # kabin saja, tanpa bak (dinding belakang pikap)
        s.tmax, s.tmin = s.med.za + rho * math.pi / 2, s.med.zb - rho * math.pi / 2
        s.ekor, s.kx = c["belakang_atas"], s.hw / 0.89
        s.FY = lambda y, k=(c["kap"][-1][1] - c["bawah"]) / 0.54: c["bawah"] + (y - 0.195) * k      # tinggi di muka sedan -> tinggi di muka mobil ini
        s.FZ = lambda z, k=(s.h2 - c["por"][1]) / 0.85: c["por"][1] + (z - 1.35) * k               # letak z di depan roda sedan -> mobil ini
        s.ry = 0.76 / (c["sabuk"] - c["bawah"])

    # ---- permukaan ----
    def B(s, P):
        x, y, z = np.abs(P[..., 0]), P[..., 1], P[..., 2]
        c, hw, h2 = s.c, s.hw, s.h2
        yc = s.grs(z)
        # sisi: cembung ke luar di tengah, masuk di ambang bawah dan di atas; garis bahu tajam dengan cekungan di bawahnya
        yn = 0.195 + (y - c["bawah"]) * s.ry                       # tinggi dinormalkan ke badan sedan
        d = 0.052 * tangga((0.36 - yn) / 0.17) ** 1.4 + 0.10 * np.clip(yn - 0.62, 0, 1) ** 1.6
        d = d + 0.013 * np.exp(-np.abs(yc - y) / 0.11) / (1 + np.exp(np.clip(-(yc - y) / 0.0045, -50, 50))) * tangga((h2 - 0.35 - np.abs(z)) / 0.5)
        d = d + 0.011 * gauss(yn - 0.40, 0.065) * tangga((0.95 - np.abs(z)) / 0.35)
        for zc in c["por"]:
            q = np.sqrt((z - zc) ** 2 + (y - c["rr"]) ** 2)
            d = d - 0.013 * gauss(q - s.Ra, 0.055)
        pl = 0.045 * np.clip((z - 0.6) / (h2 - 0.6), 0, 1.3) ** 2 + 0.030 * np.clip((-z - 0.8) / (h2 - 0.8), 0, 1.3) ** 2
        sisi = x - (hw - pl - d)
        bw, bb = c["busur"]
        u = np.clip(x / hw, 0, 1.2)
        dp = z - (h2 + s.fd(y) - bw * u ** 2.4)
        bl = -z - (h2 + s.fb(y) - bb * u ** 2.4)
        k0 = c["kd"][0][0]
        rus = 0.007 * gauss(x - 0.46 - 0.10 * (k0 + 0.18 - z), 0.045) * tangga((z - k0 + 0.12) / 0.3) * tangga((h2 - 0.05 - z) / 0.4)      # rusuk kap mesin
        blk = {None: tangga((z - c["pintu"][-1] + 0.46) / 0.30), "tegak": 1.0, "bak": tangga((z + 0.53) / 0.05)}[s.ekor]
        md = tangga((k0 - z) / 0.20) * blk                         # di sepanjang pintu bahu miring sampai garis kaca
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
        r = 0.012 + 0.055 * tangga((z - s.c["kd"][0][0] + 0.38) / 0.14)
        if s.ekor is None:
            r = r + 0.075 * tangga((-z + s.c["pintu"][-1] - 0.14) / 0.35)
        elif s.ekor == "tegak":
            r = r + 0.050 * tangga((-z - s.h2 + 0.75) / 0.35)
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
        k = (round(float(y), 5), sg)
        if k not in s.simpan:
            ts = np.linspace(*((s.med.za, s.tmax) if sg > 0 else (s.med.zb, s.tmin)), 700)
            s.simpan[k] = ts, s.med.samping(np.stack([ts, np.full(700, y)], -1))[:, 0]
        ts, xs = s.simpan[k]
        i = np.where(xs > x)[0]
        if len(i) == 0:
            return ts[0]
        i = min(int(i[-1]), 698)
        return float(ts[i] + (ts[i + 1] - ts[i]) * np.clip((xs[i] - x) / max(xs[i] - xs[i + 1], 1e-9), 0, 1))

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
        (kd0, y0), (kd1, y1) = s.c["kd"]
        nk = max(0.0, ny - (kd0 - kd1) / math.hypot(kd0 - kd1, y1 - y0) + 0.075)
        zc = s.c["kb"][1][0] + 0.065                              # pikap: tempat sisi kabin bertemu dinding belakang
        for i in range(len(t)):
            a = nk * tangga((t[i] - kd1 + 0.25) / 0.30) * tangga((kd0 - 0.14 - t[i]) / 0.16)      # kaca depan yang tegak: ambang ikut turun
            na = ny - a
            k = (N[i] > na)
            if not ada[i].all():
                k = k | (np.arange(len(ys)) >= np.argmin(ada[i]))
            g = np.where(k[1:] != k[:-1])[0]
            h = [ys[j] + (ys[1] - ys[0]) * np.clip((na - N[i][j]) / (N[i][j + 1] - N[i][j] + 1e-12), 0, 1) for j in g]
            if s.ekor == "tegak" and t[i] < 0:
                u2[i] = h[-1]
            elif s.ekor == "bak" and t[i] < 0:
                if t[i] >= zc:
                    u2[i] = h[-1]
                elif t[i] < -0.50:
                    u1[i] = h[0]
            elif abs(t[i]) > s.h2 - 0.45 or len(h) == 1 and h[0] < s.c["sabuk"] + 0.10 and abs(t[i]) > (s.c["kd"][0][0] - 0.32 if t[i] > 0 else 0.7):
                u1[i] = h[0]
            elif len(h) == 1:
                u2[i] = h[0]
            elif len(h) >= 3:
                u1[i], d1[i], u2[i] = h[0], h[1], h[2]
            else:
                print("rangka?", t[i], h)
        T = lambda d, f: np.array([(t[i], d[i]) for i in sorted(d) if f(t[i])])
        ujung = lambda a, b: (a[0] + b[0]) / 2 + (a[0] - a[1]) * (1, 0) * 0.5 if len(b) else a[0]
        dep = lambda q: q > 0
        a1, b1 = T(u1, dep), T(d1, dep)
        p1 = ujung(a1, b1)
        a1[:, 1] = rata(a1[:, 1])
        S1 = np.concatenate([[p1], a1, [(s.tmax, a1[-1, 1])]])
        zk = s.c["kd"][0][0] - 0.265
        if s.ekor == "tegak":
            c = T(u2, lambda q: q < zk)
            c[:, 1] = rata(c[:, 1], 1)
            return S1, np.concatenate([lurus([p1, c[-1]], dz)[:-1], c[::-1], [(s.tmin, c[0, 1])]]), None
        bel = lambda q: q < 0
        a3, b3 = T(u1, bel)[::-1], T(d1, bel)[::-1]
        p3 = ujung(a3, b3)
        a3[:, 1] = rata(a3[:, 1])
        S3 = np.concatenate([[p3], a3, [(s.tmin, a3[-1, 1])]])
        if s.ekor == "bak":
            c = T(u2, lambda q: q < zk)
            c[:, 1] = rata(c[:, 1], 1)
            return S1, np.concatenate([lurus([p1, c[-1]], dz)[:-1], c[::-1]]), S3[1:]
        c = T(u2, lambda q: s.c["kb"][0][0] + 0.42 < q < zk)
        c[:, 1] = rata(c[:, 1], 1)
        S2 = np.concatenate([lurus([p1, c[-1]], dz)[:-1], c[::-1], lurus([c[0], p3], dz)[1:]])
        return S1, S2, S3


def rata(y, n=3):
    k = np.ones(2 * n + 1) / (2 * n + 1)
    return np.convolve(np.concatenate([np.repeat(y[0], n), y, np.repeat(y[-1], n)]), k, "valid")


# ---- tata letak panel ----
def garis(b):
    """Kurva dan benih di bidang samping (t, y), atas (x, z), dan muka belakang kabin pikap (x, y)."""
    c, Ra, rr, kx = b.c, b.Ra, b.c["rr"], b.kx
    F, FZ, ekor = b.FY, b.FZ, b.ekor
    S1, S2, S3 = b.rangka()
    T = lambda z, y: float(b.t_z(z, y))
    X = lambda x, y, sg=1: b.t_x(x, y, sg)
    Xf = lambda x, y: b.t_x(x * kx, F(y))                               # titik muka depan, dinyatakan di ukuran sedan
    (kd0, kdy0), (kd1, kdy1) = c["kd"]
    sb, y0, por0, por1 = c["sabuk"], c["bawah"], c["por"][0], c["por"][1]
    kv = [(S1, "sambung")]
    i2 = int(np.argmin(np.abs(S2[:max(3, len(S2) // 3), 0] - (kd0 - 0.275))))      # titik kaki pilar A
    if i2 > 0:
        kv.append((S2[:i2 + 1], "celah"))
    kv.append((S2[i2:], "sambung"))
    kv.append(([(b.tmax, y0 - 0.1), (b.tmax, S1[-1, 1])], "sambung"))
    ujb = S3[-1, 1] if S3 is not None else S2[-1, 1]
    kv.append(([(b.tmin, y0 - 0.1), (b.tmin, ujb)], "sambung"))
    if S3 is not None:
        kv.append((S3, "sambung"))
    bt = np.linspace(b.tmin, b.tmax, 160)
    kv.append((np.stack([bt, y0 + 0.02 * tangga((bt - b.h2 + 0.5) / 0.5) + 0.05 * tangga((-b.h2 + 0.45 - bt) / 0.5)], -1), "celah"))
    for zc in c["por"]:
        a = np.linspace(math.radians(-24), math.radians(204), 64)
        z, y = zc + Ra * np.cos(a), rr + Ra * np.sin(a)
        kv.append((np.stack([b.t_z(z, y), y], -1), "celah"))
    ps = lambda zc, d, R: (zc + R * math.cos(math.radians(d)), rr + R * math.sin(math.radians(d)))
    S = lambda T_, **k: (halus([(T(z, y), y) for z, y in T_], 0.018), "celah")
    temu = lambda K, p: tuple(np.asarray(K)[np.argmin(np.linalg.norm(np.asarray(K) - np.asarray(p), axis=1))])
    p0, p1 = c["pintu"][:2]
    p2 = c["pintu"][-1]
    ze_a, ze_b = c.get("jend", (-1.10, -1.27))
    u2 = S2[i2: int(np.argmin(S2[:, 0])) + 1]
    u2 = u2[np.argsort(u2[:, 0], kind="stable")]
    atas = lambda z: float(np.interp(z, u2[:, 0], u2[:, 1]))
    W = lambda z: sb + 0.013                                       # garis pinggang (tempat kaca bertemu badan)
    # ambang bawah
    ya = y0 + 0.11
    a = np.linspace(por0 + Ra - 0.05, por1 - Ra + 0.05, 70)
    kv.append((np.stack([a, np.full(70, ya)], -1), "celah"))
    # pintu
    ptm = tuple(S2[0]) if abs(S2[0, 0] - p0) < 0.12 else temu(S2, (p0 - 0.03, W(0)))
    ip = len(kv)
    kv.append(S([(p0 + 0.02, ya - 0.015), (p0 + 0.02, 0.45 * ya + 0.55 * sb - 0.15), (p0, sb - 0.205), (p0 - 0.02, W(0) - (0.02 if ekor is None else 0)), ptm]))
    if ekor == "bak":
        kv.append((lurus([(p1, ya - 0.015), (p1, W(0))], 0.02), "celah"))
    else:
        kv.append((lurus([(p1, ya - 0.015), (p1, atas(p1) - 0.07)], 0.02), "celah"))
        if c.get("geser"):                                         # pintu geser: tepi belakang tegak, ditambah rel
            kv.append((lurus([(p2, ya - 0.015), (p2, W(0))], 0.02), "celah"))
            kv.append((lurus([(p2, sb - 0.150), (T(-b.h2 + 0.32, sb - 0.150), sb - 0.150)], 0.02), "sambung"))
        else:
            kv.append(S([(por0 + Ra + 0.157, ya - 0.015), (por0 + Ra + 0.142, ya + 0.095), *[ps(por0, d, Ra + 0.052) for d in (22, 36, 50)], (p2 - 0.075, sb - 0.155), (p2 - 0.09, W(-1.1) + 0.02)]))
    # pinggang dan bingkai jendela
    kc = 0.026
    zz = np.linspace(p0 - 0.02, ze_b, 90)
    pg = np.stack([zz, [W(z) for z in zz]], -1)
    if ekor is not None:
        q = kv[ip][0]
        q = q[q[:, 1] < W(0) + 0.05]
        pg = np.concatenate([[q[np.argmin(np.abs(q[:, 1] - W(0)))], (p0 - 0.045, W(0))], pg[pg[:, 0] < p0 - 0.05]])
    kv.append((pg, "celah"))
    if ekor is None:
        dlo = [(p0 - 0.055, W(0))] + [(z, atas(z) - 0.045) for z in (0.60, 0.45, 0.28, 0.12, -0.05, -0.25, -0.45, -0.65, -0.82)] + [(-0.98, atas(-0.98) - 0.055), (-1.10, atas(-1.10) - 0.060), (-1.20, 1.045), (-1.27, W(-1.27))]
        kv.append((halus(dlo[:-1], 0.02), "celah"))
        kv.append((halus([dlo[-2], (-1.245, 1.0), dlo[-1]], 0.012), "celah"))
        dlo = np.array(dlo)
        at2 = lambda z: float(np.interp(z, dlo[1:-3][::-1, 0], dlo[1:-3][::-1, 1]))
        k2 = sudut([(p1 - 0.045, W(0) + kc), (p1 - 0.045, at2(p1) - kc), (-0.40, at2(-0.40) - kc), (-0.60, at2(-0.60) - kc), (-0.80, at2(-0.80) - kc), (-0.93, at2(-0.93) - kc - 0.004), (-1.005, W(-1) + kc)], [0.02, 0.03, 0.2, 0.2, 0.2, 0.05, 0.02], 0.018)
        k3 = sudut([(-1.06, W(-1) + kc), (-1.00, at2(-0.99) - kc - 0.01), (-1.10, atas(-1.10) - 0.060 - kc), (-1.18, 1.030), (-1.205, W(-1.2) + kc)], [0.012, 0.012, 0.03, 0.03, 0.012], 0.012)
    else:
        n = max(4, int((p0 - 0.25 - ze_a) / 0.17))
        A = [(p0 - 0.055, W(0))] + [(z, atas(z) - 0.045) for z in np.linspace(p0 - 0.20 - (0.10 if b.j == "van" else 0), ze_a, n)]
        at2 = lambda z, q=np.array(A[1:])[::-1]: float(np.interp(z, q[:, 0], q[:, 1]))
        dlo = np.concatenate([halus(A, 0.02)[:-1], sudut_buka([A[-1], (ze_b, W(0))], A[-2], 0.07)])
        kv.append((dlo, "celah"))
        kz = p2 - 0.05
        if ekor == "tegak":
            q = np.linspace(p1 - 0.045, kz + 0.022, 5)
            k2 = sudut([(q[0], W(0) + kc)] + [(z, at2(z) - kc) for z in q] + [(q[-1], W(0) + kc)], [0.02, 0.03, 0.2, 0.2, 0.2, 0.03, 0.02], 0.018)
            q = np.linspace(kz - 0.022, ze_a + 0.030, 4 if b.j != "hatch" else 3)
            k3 = sudut([(q[0], W(0) + kc)] + [(z, at2(z) - kc) for z in q] + [(ze_b + 0.033, W(0) + kc)], [0.02, 0.03] + [0.2] * (len(q) - 2) + [0.06, 0.02], 0.016)
    zf = p0 - 0.23 - (0.09 if b.j == "van" else 0)
    zb_ = p1 + 0.045
    q = np.linspace(zb_, zf - 0.12, 5)[1:]
    if ekor is None:
        q = (0.0, 0.15, 0.30, 0.45)
    k1 = sudut([(p0 - 0.165, W(0) + kc), (zb_, W(0) + kc), (zb_, at2(p1 if ekor != "bak" else zb_) - kc)] + [(z, at2(z) - kc) for z in q] + [(zf, at2(zf) - kc - 0.008)], [0.02, 0.02, 0.03, 0.2, 0.2, 0.2, 0.2, 0.05], 0.018)
    kv += [(k, "celah") for k in ([k1] if ekor == "bak" else [k1, k2, k3])]
    # lampu depan, bemper depan, kisi (tata letak sedan, diregangkan ke muka mobil ini)
    Tf = lambda z, y: (T(FZ(z), F(y)), F(y))
    Xy = lambda x, y, y2=None: (Xf(x, y), F(y if y2 is None else y2))
    mk = MUKA[b.j]
    lampu = halus([Xy(q, y) if q < 1 else Tf(q, y) for q, y in mk["lampu"]], 0.014, True)
    kv.append((lampu, "celah"))
    kv.append(S([ps(por1, 38, Ra - 0.02), (FZ(1.70), F(0.575)), (FZ(1.79), F(0.62)), (FZ(1.815), F(0.665))]))
    kv.append((lurus([temu(lampu, Tf(1.84, 0.735)), temu(S1, Tf(1.85, 0.79))], 0.02), "celah"))
    L_ = b.tmax + 0.2
    (x0, x1), (a0, a1) = mk["kisi"]
    kisi = sudut([Xy(x0, a0 + 0.004), (L_, F(a0)), (L_, F(a1)), Xy(x1, a1)], [0.02, 0, 0, 0.02], 0.02)
    (x0, x1), (a0, a1) = mk["masuk"]
    masuk = sudut([Xy(x0, a0 + 0.006), (L_, F(a0)), (L_, F(a1)), Xy(x1, a1 - 0.004)], [0.03, 0, 0, 0.03], 0.02)
    celah_ud = sudut([Xy(0.70, 0.292), Xy(0.58, 0.286), Xy(0.63, 0.415), Xy(0.745, 0.440)], 0.015, 0.012)
    kv += [(kisi, "celah"), (masuk, "celah"), (celah_ud, "celah")]
    # belakang
    m = b.tmax
    benih = {"spatbor": (por1 + (0.0 if ekor is None else -0.02), rr + Ra + (0.13 if ekor is None else 0.10)), "ambang": (0.0, y0 + 0.055), "pintu_d": ((p0 + p1) / 2, 0.6), "samping_b": (T(por0 - 0.05, sb - 0.10), sb - 0.10), "bemper_d": (m - 0.05, F(0.53)), "bemper_b": (X(0.52, 0.50, -1), c.get("blk", {}).get("bemper", 0.55) - 0.05),
             "lampu_d": (Xf(0.62, 0.67), F(0.67)), "kisi": (m - 0.05, F(sum(mk["kisi"][1]) / 2)), "masuk": (m - 0.05, F(sum(mk["masuk"][1]) / 2)), "celah_ud": (Xf(0.67, 0.36), F(0.36)),
             "difuser": (b.tmin + 0.05, y0 + 0.085), "pelat_b": (b.tmin + 0.05, 0.72), "bingkai1": (p1 + 0.022, W(0) + 0.18), "kaca1": ((p0 + p1) / 2 - 0.05, W(0) + 0.13)}
    if ekor != "bak":
        benih.update({"pintu_b": ((p1 + p2) / 2 + 0.05, 0.6), "bingkai2": (p1 - 0.022, W(0) + 0.18), "kaca2": ((p1 + p2) / 2, W(0) + 0.13), "kaca3": ((p2 - 0.05 + ze_b) / 2, W(0) + 0.065)})
    Xk = lambda x, y, y2=None: (X(x * kx, y, -1), y if y2 is None else y2)
    tutup = pel = None
    if ekor is None:
        kv.append(S([ps(por0, 142, Ra - 0.02), (-1.72, 0.555), (-1.88, 0.585)]))
        kv.append((halus([(T(-1.88, 0.585), 0.585), Xk(0.80, 0.60, 0.602), Xk(0.62, 0.61, 0.612), Xk(0.3, 0.61, 0.615), (b.tmin, 0.615)], 0.02), "celah"))
        tutup = halus([Xk(0.62, 0.61, 0.600), Xk(0.655, 0.70), Xk(0.665, 0.85), Xk(0.66, 0.95), Xk(0.655, 0.99, 1.02)], 0.02)
        lb = halus([Xk(0.36, 0.83, 0.832), Xk(0.60, 0.81, 0.800), (T(-2.00, 0.77), 0.775), (T(-1.86, 0.79), 0.792), (T(-1.74, 0.885), 0.885), (T(-1.84, 0.905), 0.905), (T(-2.00, 0.905), 0.905), Xk(0.60, 0.90), Xk(0.36, 0.89, 0.888)], 0.014, True)
        kv += [(tutup, "celah"), (lb, "celah")]
        benih.update({"bagasi_b": (b.tmin + 0.05, 0.93), "lampu_b1": (T(-2.0, 0.85), 0.85), "lampu_b2": (X(0.5, 0.86, -1), 0.86), "samping_b": (-1.40, 0.85)})
        yp, sk = 0.72, 1.0
    else:
        k = c["blk"]
        yb, yp, h2 = k["bemper"], k["pelat"], b.h2
        sk = (yb - y0) / 0.42
        a0 = max(yb - 0.045, rr + Ra * 0.5)
        kv.append(S([ps(por0, 148, Ra - 0.02)] + ([(por0 - Ra - 0.02, (rr + Ra * 0.53 + yb) / 2 - 0.01)] if h2 + por0 - Ra > 0.42 else []) + [(-h2 + 0.32, yb - 0.015)]))
        kv.append((halus([(T(-h2 + 0.32, yb - 0.015), yb - 0.015), Xk(0.80, yb), Xk(0.62, yb), Xk(0.3, yb), (b.tmin, yb)], 0.02), "celah"))
        tt = np.linspace(b.tmin, b.med.zb - 0.1, 60)
        lw = lambda y: float(b.med.samping(np.stack([tt, np.full(60, y)], -1))[:, 0].max())                 # setengah lebar buritan di tinggi y
        yl0, yl1 = k["lampu"]
        if ekor == "tegak":
            yat = lambda t: float(np.interp(t, S2[::-1, 0], S2[::-1, 1]))
            f = 0.90 if k.get("tegak") else 0.845
            Q = [(X(lw(y) * f, y, -1), y) for y in np.linspace(yb, ujb - 0.17, 7)]
            t1 = X(lw(ujb - 0.10) * f * 0.93, ujb - 0.10, -1)
            Q += [(t1, ujb - 0.075), ((t1 + b.tmin) / 2, yat((t1 + b.tmin) / 2) - 0.034), (b.tmin, yat(b.tmin) - 0.034)]
            tutup = halus(Q, 0.02)
            Q = [(X(lw(y) * f - 0.050, y, -1), y) for y in np.linspace(sb + 0.045, ujb - 0.19, 5)]
            t2 = X(lw(ujb - 0.13) * f * 0.93 - 0.06, ujb - 0.13, -1)
            Q = [(b.tmin - 0.25, sb + 0.030), (b.tmin, sb + 0.030), (X(0.35, sb, -1), sb + 0.030)] + Q + [(t2, ujb - 0.100), ((t2 + b.tmin) / 2, ujb - 0.092), (b.tmin, ujb - 0.090), (b.tmin - 0.25, ujb - 0.090)]
            kb = sudut(Q, [0, 0, 0.2, 0.05] + [0.2] * 4 + [0.06, 0.2, 0, 0], 0.02)
            ck = np.array([b.tmin, (sb + ujb) / 2 - 0.02])
            kbd = np.where((kb[:, :1] < b.tmin - 0.01), kb, 0)
            kbd = kb.copy()
            kbd[:, 1] = ck[1] + (kb[:, 1] - ck[1]) * (1 - 0.042 / ((ujb - sb) / 2))
            x_ = kb[:, 0] > b.tmin + 0.01
            kbd[x_, 0] = b.tmin + (kb[x_, 0] - b.tmin) * (1 - 0.055 / (kb[:, 0].max() - b.tmin))
            kv += [(tutup, "celah"), (kb, "celah"), (kbd, "sambung")]
            benih.update({"bagasi_b": (b.tmin + 0.05, yb + 0.03), "bingkai_b": (b.tmin + 0.05, sb + 0.045), "kaca_b": (b.tmin + 0.05, ck[1])})
        else:
            tutup = lurus([Xk(0.755, yb), Xk(0.755, 0.75), Xk(0.755, 0.90), temu(S3, Xk(0.755, 1.0))], 0.02)
            kv.append((tutup, "celah"))
            kv.append((lurus([(-0.50, ya), temu(S3, (-0.50, S3[0, 1]))], 0.02), "celah"))
            benih.update({"bagasi_b": (b.tmin + 0.05, yb + 0.03), "kabin_b": (-0.40, 0.60)})
        if k.get("tegak"):                                         # lampu tegak di sudut, di luar pintu belakang
            x0 = lambda y: X(lw(y) * 0.945 if ekor == "tegak" else 0.785 * kx, y, -1)
            zl = -h2 + (0.20 if ekor == "tegak" else 0.13)
            lb = sudut([(x0(yl0), yl0), (T(zl, yl0), yl0 + 0.02), (T(zl + 0.02, yl1), yl1), (x0(yl1), yl1)], [0.03, 0.05, 0.05, 0.03], 0.016)
            kv.append((lb, "celah"))
            benih["lampu_b1"] = tuple(lb[:-1].mean(0))
        else:
            H_ = lambda z: -h2 + (z + 2.2)
            Y = lambda y: yl0 + (y - 0.775) * (yl1 - yl0) / 0.130
            Z = lambda z, y: (T(H_(z), Y(y)), Y(y))
            lb = halus([Xk(0.38, Y(0.832)), Xk(0.60, Y(0.800)), Z(-2.00, 0.775), Z(-1.86, 0.792), Z(-1.72, 0.885), Z(-1.84, 0.905), Z(-2.00, 0.905), Xk(0.60, Y(0.900)), Xk(0.38, Y(0.888))], 0.014, True)
            kv.append((lb, "celah"))
            tl = X(lw(Y(0.85)) * f, Y(0.85), -1)
            benih.update({"lampu_b1": (tl + 0.03, Y(0.85)), "lampu_b2": (tl - 0.03, Y(0.85))})
    D = lambda y: y0 + (y - 0.195) * sk
    dif = halus([Xk(0.72, D(0.24), D(0.20)), Xk(0.60, D(0.335)), Xk(0.45, D(0.352)), (b.tmin, D(0.352))], 0.02)
    kv.append((dif, "celah"))
    pel = sudut([Xk(0.31, yp - 0.065), (b.tmin - 0.2, yp - 0.065), (b.tmin - 0.2, yp + 0.065), Xk(0.31, yp + 0.065)], 0.015, 0.02)
    kv.append((pel, "celah"))
    benih["pelat_b"] = (b.tmin + 0.05, yp)
    muka = None
    if ekor == "bak":                                              # tepi belakang kabin: lengkung sudut ke dinding belakang
        zc, yc = S2[-1]
        yk = float(np.interp(-0.36, S3[::-1, 0], S3[::-1, 1])) + 0.0
        ys = np.linspace(yc, yk, 34)
        kbz = lambda y: c["kb"][0][0] + (y - c["kb"][0][1]) / (c["kb"][1][1] - c["kb"][0][1]) * (c["kb"][1][0] - c["kb"][0][0])
        Sk = np.stack([zc + (kbz(ys) - kbz(yc)), ys], -1)
        kv.append((Sk, "sambung"))
        kv.append((lurus([Sk[-1], temu(S3, (-0.50, S3[0, 1]))], 0.02), "sambung"))
        P3 = b.med.samping(Sk)
    samping = (kv, benih)

    # ---- bidang atas (x, z) ----
    A = lambda S_: b.med.samping(S_)[:, [0, 2]]
    s1, s2a, s2b = A(S1), A(S2[:i2 + 1]), A(S2[i2:])
    s1[-1, 0] = 0.0
    kv = [(s1, "sambung"), (s2b, "sambung")] + ([(s2a, "celah")] if i2 > 0 else [])
    zt = float(s1[-1, 1])
    if ekor == "tegak":
        s2b[-1, 0] = 0.0
        zb = float(s2b[-1, 1])
        kv.append((lurus([(0, zt), (0, zb)], 0.05), "sambung"))
    elif ekor is None:
        s3 = A(S3)
        s3[-1, 0] = 0.0
        zb = float(s3[-1, 1])
        kv += [(s3, "sambung"), (lurus([(0, zt), (0, zb)], 0.05), "sambung")]
    else:
        s3 = A(S3)
        s3[-1, 0] = 0.0
        SR = lurus([tuple(s2b[-1]), (0.0, s2b[-1, 1] + 0.0)], 0.03)
        kv += [(SR, "sambung"), (lurus([(0, zt), (0, SR[-1, 1])], 0.05), "sambung")]
        bk = c["bak"]
        i3 = int(np.argmin(np.abs(s3[:, 1] + 0.515)))
        bb = sudut([(-0.2, bk["z0"]), (bk["x"], bk["z0"]), (bk["x"], bk["z1"]), (-0.2, bk["z1"])], [0, 0.05, 0.05, 0], 0.03)
        zp = bk["z0"] + 0.02
        kv += [(s3[i3:], "sambung"), (lurus([tuple(s3[i3]), (0.0, -0.515)], 0.03), "celah"), (lurus([(0, -0.515), (0, float(s3[-1, 1]))], 0.03), "sambung"), (bb, "celah"),
               (lurus([(bk["x"] - 0.10, zp - 0.02), (0.755 * kx, float(s3[-1, 1]) + 0.10), (0.755 * kx, float(s3[-1, 1]) - 0.1)], 0.03), "celah")]
    kaki = s2b[0]
    # kap mesin
    kap = halus([(0, zt - 0.055), (0.30 * kx, zt - 0.075), (0.55 * kx, zt - 0.125), (0.66 * kx, zt - 0.20)], 0.02)
    zkb = kd0 + 0.085
    cw = halus([(0, zkb), (0.30 * kx, zkb - 0.008), (0.55 * kx, zkb - 0.03), (0.765 * kx, zkb - 0.075), tuple(kaki)], 0.02)
    zk = lambda f: zt - 0.20 - f * (zt - 0.20 - zkb)
    kap2 = halus([(0.66 * kx, zt - 0.20), (0.70 * kx, zk(0.314)), (0.735 * kx, zk(0.69)), temu(cw, (0.765 * kx, zkb - 0.075))], 0.02)
    kv += [(kap, "celah"), (cw, "celah"), (kap2, "celah")]
    # kaca depan
    z0_ = kd0 + 0.015
    zd = lambda x: z0_ - 0.17 * (x / kx) ** 2
    pj = kd0 - kd1
    ss = s2b[: max(8, len(s2b) // 2)]
    ss = ss[(ss[:, 1] > kd1 + 0.02) & (ss[:, 1] < kd0 - 0.32)]
    pa = lambda z, k=np.polyfit(ss[:, 1], ss[:, 0], 2): np.polyval(k, z)
    zz = [kd1 + pj * f for f in (0.857, 0.619, 0.381, 0.143)]
    xa = float(pa(kd1 + 0.05)) - 0.055
    zu = lambda q: kd1 + 0.060 - 0.10 * (q / max(xa, 0.1)) ** 2 * 0.35
    kd = [(-0.2, z0_), (0.0, z0_), (0.3 * kx, zd(0.3 * kx)), (0.55 * kx, zd(0.55 * kx)), (float(pa(kd0 - 0.10)) - 0.045, zd(0.68 * kx))] + [(float(pa(z)) - 0.034, z) for z in zz] + [(xa, zu(xa)), (0.28 * kx, zu(0.28 * kx)), (0, zu(0)), (-0.2, zu(0))]
    kd = sudut(kd, [0, 0, 0.2, 0.2, 0.03, 0.2, 0.2, 0.2, 0.05, 0.2, 0.2, 0, 0], 0.02)
    kv.append((kd, "celah"))
    kv.append((lurus([temu(kd, (0.75 * kx, kd0 - 0.22)), tuple(kaki)], 0.02), "celah"))
    f = lambda z: kd1 + 0.060 + (z - 0.240) * pj / 0.84
    pin = [(xa - 0.015, zu(xa) + 0.05), (0.28 * kx, zu(0.28 * kx) + 0.05), (0, zu(0) + 0.05), (-0.2, zu(0) + 0.05)]
    kv.append((sudut([(-0.2, z0_ - 0.05), (0, z0_ - 0.05), (0.3 * kx, zd(0.3 * kx) - 0.05), (0.54 * kx, zd(0.54 * kx) - 0.05), (float(pa(kd0 - 0.16)) - 0.085, kd0 - 0.145)] + [(float(pa(z)) - 0.064, z) for z in (f(0.70), f(0.50), f(0.33))] + pin, [0, 0, 0.2, 0.2, 0.05, 0.2, 0.2, 0.05, 0.05, 0.2, 0, 0], 0.02), "sambung"))
    benih = {"kap": (0.05, (zt + zkb) / 2), "atas_d": (0.05, zt - 0.02), "cowl": (0.05, kd0 + 0.05), "rangka_a": (float(pa(kd0 - 0.52)) - 0.015, kd0 - 0.52), "bingkai_d": (0.02, z0_ - 0.025), "kaca_d": (0.05, (kd0 + kd1) / 2), "atap": (0.05, kd1 - 0.40)}
    if ekor is None:
        # kaca belakang dan tutup bagasi
        sr = s2b[: int(np.argmin(s2b[:, 1])) + 1]
        sr = sr[(sr[:, 1] < -0.75) & (sr[:, 1] > -1.27)]
        pc = Sp(np.stack([sr[:, 1], sr[:, 0]], -1)[:: max(1, len(sr) // 6)])
        kb = [(-0.2, -0.79), (0, -0.79), (0.30, -0.78), (0.560, -0.745)] + [(float(pc(z)) - 0.055, z) for z in (-0.95, -1.15)] + [(0.635, -1.36), (0.625, -1.555), (0.35, -1.625), (0, -1.645), (-0.2, -1.645)]
        kb = sudut(kb, [0, 0, 0.2, 0.04, 0.2, 0.2, 0.2, 0.05, 0.2, 0, 0], 0.02)
        kv.append((kb, "celah"))
        kv.append((halus([temu(kd, (0.53, 0.21)), (0.575, 0.10), (0.590, -0.20), (0.590, -0.50), temu(kb, (0.55, -0.75))], 0.02), "celah"))
        kv.append((sudut([(-0.2, -0.84), (0, -0.84), (0.30, -0.83), (0.530, -0.80), (float(pc(-0.95)) - 0.095, -0.95), (float(pc(-1.15)) - 0.095, -1.15), (0.590, -1.36), (0.580, -1.510), (0.35, -1.575), (0, -1.595), (-0.2, -1.595)], [0, 0, 0.2, 0.05, 0.2, 0.2, 0.2, 0.05, 0.2, 0, 0], 0.02), "sambung"))
        kv.append((halus([(0, -1.70), (0.35, -1.685), (0.58, -1.655), (0.67, -1.63)], 0.02), "celah"))
        ex = b.med.samping([(tutup[-1][0], np.interp(tutup[-1][0], S3[::-1, 0], S3[::-1, 1]))])[0]
        kv.append((halus([(0.67, -1.63), (0.685, -1.80), (0.675, -1.95), (ex[0], ex[2] - 0.03)], 0.02), "celah"))
        benih.update({"bingkai_b": (0.02, -1.62), "kaca_b": (0.05, -1.2), "bagasi": (0.05, -1.85)})
    else:
        zbl = zb + 0.0 if ekor == "tegak" else SR[-1, 1]
        tepi_ = s2b[np.argsort(s2b[:, 1], kind="stable")]
        tepi_ = tepi_[tepi_[:, 0] > 0.3]
        ed = lambda z: float(np.interp(z, tepi_[:, 1], tepi_[:, 0]))
        zs = np.linspace(kd1 - 0.12, zbl + (0.30 if ekor == "tegak" else 0.12), 5)
        ak = temu(s2b, (ed(zbl + 0.12) - 0.10, zbl)) if ekor == "tegak" else temu(SR, (ed(zbl) - 0.075, SR[-1, 1]))
        kv.append((halus([temu(kd, (xa, zu(xa)))] + [(ed(z) - 0.068, z) for z in zs] + [ak], 0.02), "celah"))
    if ekor == "bak":
        benih.update({"bibir": (bk["x"] + 0.05, -1.5), "bibir_b": (0.05, (bk["z0"] + float(s3[-1, 1])) / 2)})
        P4 = b.med.atas(SR)
        P4[0] = P3[0]
        q = lambda P: P[:, :2]
        km = [(q(P4), "sambung"), (q(P3), "sambung"), (lurus([tuple(P3[-1, :2]), (0, P3[-1, 1])], 0.03), "sambung"), (lurus([(0, P3[-1, 1]), (0, P4[-1, 1])], 0.03), "sambung")]
        kg = lambda d: sudut([(-0.2, 1.165 + d), (0.62 - d, 1.165 + d), (0.555 - d, 1.575 - d), (-0.2, 1.600 - d)], [0, 0.05, 0.06, 0], 0.02)
        km += [(kg(0), "celah"), (kg(0.035), "sambung")]
        muka = (km, {"dinding_b": (0.05, 1.12), "bingkai_b": (0.05, 1.18), "kaca_b": (0.05, 1.35)})
    return samping, (kv, benih), muka


def sudut_buka(T, sebelum, r):
    """Ruas jendela belakang: dari ujung atas, membelok halus ke bawah sampai garis pinggang."""
    a, b_ = np.asarray(T[0], float), np.asarray(T[1], float)
    u, v = satuan(np.asarray(sebelum, float) - a), satuan(b_ - a)
    p, q = a + u * r * 0.0, a + v * r
    return lurus(np.concatenate([[p], [q], [b_]]), 0.015)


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
    """Semua panel luar. m = badan, g = kaca. Hasil: daerah samping, atas, dan muka belakang."""
    A = garis(b)
    R, R2 = peta(*A[0]), peta(*A[1])
    R3 = peta(*A[2]) if A[2] else {}
    med = b.med
    yb = [b.c["bawah"] + (q - 0.195) / b.ry for q in (0.33, 0.40, 0.46, 0.60, 0.70, 0.87, 0.90, 0.925, 0.945)] + [float(b.grs(0)) + d for d in (-0.10, -0.06, -0.03, -0.012, -0.004, 0.004, 0.02)]
    P = lambda t, w, L, dari, ke, k, **a: (setattr(t, "warna", w), panel(t, dari, ke, med, L, k, **a))
    s_ = lambda nm, k, w=(255, 255, 255), t=m, **a: nm in R and P(t, w, R[nm], med.samping, med.dari_samping, k, garis_y=yb, **a)
    a_ = lambda nm, k, w=(255, 255, 255), t=m, **a: nm in R2 and P(t, w, R2[nm], med.atas, med.dari_atas, k, **a)
    m_ = lambda nm, k, w=(255, 255, 255), t=m, **a: nm in R3 and (setattr(t, "warna", w), panel(t, b.med2.muka, med.dari_muka, b.med2, R3[nm], k, **a))
    k0, p2, sb, kx = b.c["kd"][0][0] - 0.22, b.c["pintu"][-1], b.c["sabuk"], b.kx
    pd = [((k0 - 0.12, sb - 0.13), (k0 + 0.38, sb + 0.12), 0.017)] + ([((p2 - 0.62, sb - 0.10), (p2 + 0.05, sb + 0.14), 0.020)] if b.ekor is None else [])
    for nm in ("spatbor", "pintu_d", "pintu_b", "samping_b", "bemper_d", "bemper_b", "ambang", "bagasi_b", "kabin_b"):
        s_(nm, CAT, sel=0.055, padat=pd)
    pd = [((0.62 * kx, k0 - 0.12), (0.92 * kx, k0 + 0.38), 0.017)] + ([((0.58, p2 - 0.62), (0.90, p2 + 0.02), 0.020)] if b.ekor is None else [])
    for nm in ("kap", "atap", "rangka_a", "atas_d", "bagasi", "bibir", "bibir_b"):
        a_(nm, CAT, sel=0.055, padat=pd)
    m_("dinding_b", CAT, sel=0.06)
    for nm in ("bingkai1", "bingkai2"):
        s_(nm, KILAP, HITAM, sel=0.05)
    a_("cowl", PLASTIK, HITAM, sel=0.05)
    s_("difuser", PLASTIK, HITAM, sel=0.05)
    s_("pelat_b", CAT, turun=0.010, sel=0.05)
    w = (180, 190, 188)
    for nm in ("bingkai_d", "bingkai_b"):
        for q in (s_, a_, m_):
            q(nm, KILAP, (9, 9, 10), sel=0.05, turun=0.003, dalam=0.004)
    for nm in ("kaca1", "kaca2", "kaca3"):
        s_(nm, KILAP, w, g, turun=0.004, dalam=0.003, tutup_celah=False)
    for nm in ("kaca_d", "kaca_b"):
        for q in (s_, a_, m_):
            q(nm, KILAP, w, g, turun=0.003, dalam=0.003, tutup_celah=False)
    for nm in ("kisi", "masuk", "celah_ud"):
        dalam_lampu(b, m, R[nm], 0.05, PLASTIK, (8, 8, 8))
    dalam_lampu(b, m, R["lampu_d"], 0.06, KILAP, (22, 23, 25))
    s_("lampu_d", KILAP, (236, 240, 242), g, turun=0.001, dalam=0.004, tutup_celah=False)
    for nm in ("lampu_b1", "lampu_b2"):
        if nm in R:
            dalam_lampu(b, m, R[nm], 0.035, REM, (60, 4, 4))
            s_(nm, REM, (150, 8, 6), g, turun=0.001, dalam=0.004, tutup_celah=False)
    return R, R2, R3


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
    P = med.samping([(X(0.665 * b.kx, b.FY(0.355)), b.FY(0.355))])[0]
    N = med.normal(P[None])[0]
    for sg in (1, -1):
        S = np.array([sg, 1, 1.0])
        m.warna = (150, 152, 156)
        m.putar([(0.036, -0.02), (0.036, 0.004), (0.031, 0.006), (0.029, -0.004)], KROM, 24, (P - N * 0.034) * S, N * S)
        m.warna = (205, 210, 214)
        m.putar([(0.029, -0.004), (0.022, 0.002), (0.0, 0.005)], LAMPU, 24, (P - N * 0.034) * S, N * S)
    # belakang: dua garis menyala menembus kedua bagian
    LB = [R[q][0][0] for q in ("lampu_b2", "lampu_b1") if q in R]
    A = np.concatenate(LB)
    if len(LB) == 1:                                               # lampu tegak: tiga ruas menyala (rem, sein, mundur) di belakang lensa
        c_ = A.mean(0)
        y0, y1 = A[:, 1].min(), A[:, 1].max()
        for f0, f1, k, w in ((0.44, 0.93, REM, (235, 22, 14)), (0.24, 0.38, SEIN, (225, 110, 20)), (0.07, 0.19, KROM, (210, 212, 215))):
            for dt in (-0.012, 0.012):
                ys = np.linspace(y0 + (y1 - y0) * f0, y0 + (y1 - y0) * f1, 6)
                P = med.samping(np.stack([c_[0] + dt + (ys - c_[1]) * 0.0, ys], -1))
                N = med.normal(P)
                for sg in (1, -1):
                    m.warna = w
                    m.pipa((P - N * 0.016) * [sg, 1, 1], 0.0075, k, 8, titik=12)
        return
    t0, t1 = A[:, 0].min(), A[:, 0].max()
    for fr, k, w, r in ((0.72, REM, (235, 22, 14), 0.0075), (0.30, REM, (235, 22, 14), 0.0055)):
        q = []
        for t in np.linspace(t0 + 0.05, t1 - 0.07, 22):
            h = []
            for LL in LB:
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
    for nm, n, r, k, w, dl in (("kisi", *MUKA[b.j]["bilah"], KILAP, (20, 20, 21), 0.012), ("masuk", 5, 0.0055, PLASTIK, (17, 17, 18), 0.022)):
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
            badan = smax(smax((d - 1) * 0.07, q[..., 2] - dp - 0.012, 0.016), -q[..., 2] - 0.030, 0.008)
            ceruk = np.maximum(np.maximum((d - 0.86) * 0.07, q[..., 2] + 0.022), -q[..., 2] - 0.1)
            return smax(badan, -ceruk, 0.004, 2)
        m.warna = (255, 255, 255)
        sdf(m, f, o - [0.14, 0.09, 0.05], o + [0.14, 0.09, 0.10], 0.0056, CAT, 0.7)
        a = np.linspace(0, 2 * np.pi, m.n(36, 12), endpoint=False)
        s_ = lambda q: np.sign(q) * np.abs(q) ** 0.5
        m.warna = (175, 182, 188)
        E = np.stack([o[0] + 0.0925 * s_(np.cos(a)), o[1] + 0.0565 * s_(np.sin(a)) + 0.0, np.full(len(a), o[2] - 0.0235)], -1)
        n = len(a)
        cermin = np.array([(0.5 + sg * 0.33 + (q[0] - o[0]) * 1.65, 0.52 - (q[1] - o[1]) * 3.1) for q in E] + [(0.5 + sg * 0.33, 0.52)])       # potongan gambar kamera belakang
        tambah(m, np.concatenate([E, [o + [0, 0, -0.0235]]]), np.tile([0, 0, -1.0], (n + 1, 1)), [(i, (i + 1) % n, n) for i in range(n)], KROM, cermin)
        m.warna = HITAM
        m.pipa([(sg * (P[0] - 0.01), y - 0.085, zc + 0.01), (sg * (P[0] + 0.05), y - 0.062, zc + 0.005), (sg * (P[0] + 0.115), y - 0.045, zc - 0.005)], [0.024, 0.019, 0.022], KILAP, 14, titik=12)
        m.warna = (225, 110, 24)
        m.pipa([(o[0] - sg * 0.02, o[1] + 0.008, o[2] + 0.086), (o[0] + sg * 0.06, o[1] + 0.012, o[2] + 0.074), (o[0] + sg * 0.112, o[1] + 0.014, o[2] + 0.032)], 0.0045, SEIN, 8, titik=12)


def gagang(b, m):
    p1, p2 = b.c["pintu"][1:3] if len(b.c["pintu"]) > 2 else (b.c["pintu"][1], 0)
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
    dz = b.c["kd"][0][0] - 1.02
    for x0, z0, x1, z1, x2, z2 in ((-0.62, 1.03, -0.30, 0.955, 0.24, 1.000), (0.02, 1.055, 0.30, 0.960, 0.66, 0.955)):
        x0, x1, x2, z0, z1, z2 = x0 * b.kx, x1 * b.kx, x2 * b.kx, z0 + dz, z1 + dz, z2 + dz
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
        zb = float(b.med.samping([(b.t_x(0.5, c["bawah"] + 0.065, -1), c["bawah"] + 0.065)])[0, 2])
        m.putar([(0.030, -0.12), (0.032, 0.0), (0.029, 0.002), (0.027, -0.03)], KROM, 22, (0.50, c["bawah"] + 0.04, zb + 0.004), (0, -0.04, -1))
        m.putar([(0.027, -0.03), (0.0, -0.03)], PLASTIK, 16, (0.50, c["bawah"] + 0.04, zb + 0.004), (0, -0.04, -1))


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
    m.putar([(f * 1.012, w * 0.80), (f * 1.012, w * 0.90), (f, w * 0.925), (f * 0.965, w * 0.90), (f * 0.945, w * 0.78), (f * 0.90, w * 0.45), (f * 0.90, -w * 0.2), (f * 0.93, -w * 0.80)], VELG, 56)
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
            m.kulit(P, VELG, keras=50, tutup=(False, False), balik=True)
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


def bak(b, m):
    """Bak pikap: dinding dalam, lantai beralur, rumah roda, dan celah gelap di belakang kabin."""
    k = b.c["bak"]
    x, y0, z0, z1 = k["x"], k["y"], k["z0"], k["z1"]
    zz = np.linspace(z0, z1, 24)
    yt = b.med.atas(np.stack([np.full(24, x), zz], -1))[:, 1] - 0.003
    m.warna = (30, 31, 32)
    for sg in (1, -1):                                             # dinding samping dengan rusuk tegak
        kol = np.linspace(y0, 1, 2)
        G = np.stack([np.stack([np.full(24, sg * x), np.full(24, y0), zz], -1), np.stack([np.full(24, sg * x), yt, zz], -1)])
        n = 24
        tambah(m, G.reshape(-1, 3), np.tile([-sg, 0, 0], (2 * n, 1)), [t for i in range(n - 1) for t in ((i, i + 1, n + i), (i + 1, n + i + 1, n + i))], PLASTIK)
        for z in np.linspace(z0 + 0.18, z1 - 0.12, 7):
            m.balok(sg * x - 0.012, sg * x + 0.012, y0, float(np.interp(z, zz, yt)) - 0.05, z - 0.045, z + 0.045, PLASTIK, 0.008)
        zc = b.c["por"][0]
        def rumah(P, sg=sg, zc=zc):
            d = np.maximum(np.sqrt((P[..., 2] - zc) ** 2 + (P[..., 1] - b.c["rr"]) ** 2) - (b.Ra + 0.03), np.abs(P[..., 0] - sg * x) - 0.17)
            return smax(d, y0 - 0.01 - P[..., 1], 0.01) - 0.012
        if b.Ra + b.c["rr"] + 0.03 > y0:
            sdf(m, rumah, (min(sg * x, sg * (x - 0.2)), y0 - 0.02, zc - 0.5), (max(sg * x, sg * (x - 0.2)), y0 + 0.25, zc + 0.5), 0.03, PLASTIK, 0.6)
    for z, sg in ((z0, 1), (z1, -1)):
        h = float(np.interp(z, zz, yt))
        ht = [float(b.med.atas([(q, z)])[0, 1]) - 0.003 for q in (0, x / 2, x)]
        P = [(-x, y0, z), (x, y0, z), (x, ht[2], z), (x / 2, ht[1], z), (0, ht[0], z), (-x / 2, ht[1], z), (-x, ht[2], z)]
        tambah(m, P, np.tile([0, 0, sg], (7, 1)), [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5), (0, 5, 6)], PLASTIK)
        for q in np.linspace(-0.55, 0.55, 6):
            m.balok(q - 0.05, q + 0.05, y0 + 0.05, h - 0.06, z - 0.010, z + 0.010, PLASTIK, 0.007)
    m.warna = (38, 39, 40)
    tambah(m, [(-x, y0, z0), (x, y0, z0), (x, y0, z1), (-x, y0, z1)], np.tile([0, 1, 0], (4, 1)), [(0, 1, 2), (0, 2, 3)], PLASTIK)
    for i in range(13):
        q = -x + 0.08 + i * (2 * x - 0.16) / 12
        m.balok(q - 0.028, q + 0.028, y0 - 0.004, y0 + 0.011, z0 + 0.02, z1 - 0.02, PLASTIK, 0.005)
    m.warna = (6, 6, 6)                                            # sela kabin dan bak
    m.balok(-0.86, 0.86, 0.45, 1.02, -0.53, -0.485, PLASTIK, 0.0)
    m.warna = HITAM                                                # gagang pintu bak
    P = b.med.samping([(b.tmin + 0.001, 0.93)])[0]
    m.balok(-0.10, 0.10, 0.895, 0.965, P[2] - 0.008, P[2] + 0.02, PLASTIK, 0.006)
    m.balok(-0.075, 0.075, 0.925, 0.955, P[2] - 0.016, P[2], KILAP, 0.006)


def buat(jenis, tk=0):
    b = Badan(jenis, tk)
    m, g = Mo("badan", tk), Mo("kaca", tk)
    R, R2, R3 = kulit(b, m, g)
    lampu(b, m, g, R)
    kisi(b, m, R)
    pelat_nomor(b, m, 1, b.FY(MUKA[b.j]["pelat"]))
    pelat_nomor(b, m, -1, b.c.get("blk", {}).get("pelat", 0.72))
    spion(b, m, g)
    gagang(b, m)
    wiper(b, m)
    kolong(b, m)
    if b.ekor == "bak":
        bak(b, m)
    if b.c.get("geser"):                                           # rel pintu geser
        z = np.linspace(b.c["pintu"][-1] - 0.03, -b.h2 + 0.36, 20)
        ujung_garis(b, m, PLASTIK, HITAM, np.stack([b.t_z(z, b.c["sabuk"] - 0.150), np.full(20, b.c["sabuk"] - 0.150)], -1), 0.007, -0.002, 6, 24)
    rd = {}
    for sg in (1, -1):
        rd[sg] = Mo("roda_ki" if sg > 0 else "roda_ka", tk)
        roda(rd[sg], b.c["rr"], jenis, sg)
        for i, z in enumerate(b.c["por"]):
            kaliper(m, b.c["rr"], (sg * (b.hw - 0.125), b.c["rr"], z), sg, jenis, i == 1)
    return b, m, g, rd, R, R2, R3
