"""Modul fasad dua kawasan New York (docs/app/kawasan-new-york.md). Rancangan sendiri; dipakai modul.py sebagai lembar 16 ke atas.

Kerangka dan aturan melar sama dengan modul.py. Bagian PAPAN di modul ini = garis cahaya (LED), KAIN = jemuran dan kelambu.
"""
import math

import numpy as np

from modul import DINDING, KACA, KAIN, KISI, KUSEN, LANTAI, LOGAM, PAPAN, SPANDREL, TRIM, Modul, sash

LED = PAPAN


def cincin(m, cx, cy, z, r0, r1, k, n=16, t=0.02):
    """Gelang datar menghadap keluar setebal t."""
    n = n if m.rinci else 6
    a = np.linspace(0, 2 * np.pi, n + 1)
    c, s = np.cos(a), np.sin(a)
    for i in range(n):
        p = lambda r, j, zz: (cx + r * c[j], cy + r * s[j], zz)
        m.segi([p(r0, i, z), p(r1, i, z), p(r1, i + 1, z), p(r0, i + 1, z)], k)
        if t > 0 and m.rinci:
            m.segi([p(r1, i, z - t), p(r1, i + 1, z - t), p(r1, i + 1, z), p(r1, i, z)], k)


def pipa_tegak(m, x, z, r, y0, y1, k, n=8):
    n = n if m.rinci else 4
    a = np.linspace(0, 2 * np.pi, n + 1)
    for i in range(n):
        q = [(x + r * math.sin(t), z + r * math.cos(t), math.sin(t), math.cos(t)) for t in (a[i], a[i + 1])]
        if q[0][3] + q[1][3] < -1.2:                           # sisi yang menempel dinding tidak terlihat
            continue
        m.segi([(q[0][0], y0, q[0][1]), (q[1][0], y0, q[1][1]), (q[1][0], y1, q[1][1]), (q[0][0], y1, q[0][1])], k,
               [(q[0][2], 0, q[0][3]), (q[1][2], 0, q[1][3]), (q[1][2], 0, q[1][3]), (q[0][2], 0, q[0][3])])


def pipa_datar(m, y, z, r, x0, x1, k, n=8):
    n = n if m.rinci else 4
    a = np.linspace(0, 2 * np.pi, n + 1)
    for i in range(n):
        q = [(y + r * math.cos(t), z + r * math.sin(t), math.cos(t), math.sin(t)) for t in (a[i], a[i + 1])]
        if q[0][3] + q[1][3] < -1.2:
            continue
        m.segi([(x0, q[0][0], q[0][1]), (x0, q[1][0], q[1][1]), (x1, q[1][0], q[1][1]), (x1, q[0][0], q[0][1])], k,
               [(0, q[0][2], q[0][3]), (0, q[1][2], q[1][3]), (0, q[1][2], q[1][3]), (0, q[0][2], q[0][3])])


def penyejuk(m, x, y, z=0.0, w=0.86, h=0.58, d=0.34):
    """Unit luar penyejuk udara di atas dua siku besi: kisi kipas, baling-baling, pipa tembaga bersarung."""
    m.kotak(x - w / 2, x + w / 2, y, y + h, z + 0.05, z + 0.05 + d, TRIM, 0.018, "z")
    zf = z + 0.05 + d
    cx, cy, R = x - w * 0.12, y + h * 0.5, h * 0.40
    if m.rinci:
        cincin(m, cx, cy, zf + 0.022, R - 0.022, R, LOGAM, 18, 0.022)
        cincin(m, cx, cy, zf + 0.018, R * 0.55 - 0.008, R * 0.55 + 0.008, LOGAM, 14, 0.0)
        for i in range(4):
            a = i * math.pi / 4
            c, s = math.cos(a), math.sin(a)
            p = [(cx + c * R - s * w_, cy + s * R + c * w_, zf + 0.016) for w_ in (-0.007, 0.007)] + [(cx - c * R - s * w_, cy - s * R + c * w_, zf + 0.016) for w_ in (0.007, -0.007)]
            m.segi(p, LOGAM)
        m.segi([(cx + R * math.cos(a), cy + R * math.sin(a), zf + 0.002) for a in np.linspace(0, 2 * math.pi, 15)[:-1]], KISI)
        for i in range(5):
            yy = y + h * (0.2 + 0.15 * i)
            m.kotak(x + w * 0.36, x + w * 0.46, yy, yy + 0.02, zf, zf + 0.008, LOGAM, 0, "z")
    else:
        m.segi([(cx + R * math.cos(a), cy + R * math.sin(a), zf + 0.004) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], KISI)
    for q in (x - w * 0.36, x + w * 0.36):
        m.kotak(q - 0.02, q + 0.02, y - 0.05, y, z, z + 0.05 + d, LOGAM, 0, "z")
        if m.rinci:
            m.segi([(q - 0.02, y - 0.30, z), (q + 0.02, y - 0.30, z), (q + 0.02, y - 0.05, z + d), (q - 0.02, y - 0.05, z + d)], LOGAM)
            m.segi([(q - 0.02, y - 0.24, z), (q - 0.02, y - 0.05, z + d - 0.05), (q + 0.02, y - 0.05, z + d - 0.05), (q + 0.02, y - 0.24, z)], LOGAM)


# ====================== cyberpunk ======================
def cy_panel(r):
    """Dinding panel komposit menonjol, jendela lebar rendah bertudung, penyejuk udara, saluran kabel."""
    m = Modul("cy_panel", 3.6, 3.4, (-1.05, 1.05, 1.05, 2.45), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.20)
    t = 0.07
    for q in ((-1.78, -1.12, 0.03, 1.55), (-1.78, -1.12, 1.60, 3.36), (1.12, 1.78, 0.03, 2.15), (1.12, 1.78, 2.20, 3.36), (a - 0.02, 0.30, 0.03, 0.55), (0.35, b + 0.02, 0.03, 0.55), (a - 0.02, b + 0.02, 2.80, 3.36)):
        m.kotak(*q, 0, t, DINDING, 0.014, "z")
    for q in ((a - 0.07, a, c - 0.07, d + 0.07), (b, b + 0.07, c - 0.07, d + 0.07), (a, b, c - 0.07, c), (a, b, d, d + 0.07)):
        m.kotak(*q, -0.12, 0.12, KUSEN, 0.010, "z")
    sash(m, a, a + 0.62, c, d, -0.12)
    sash(m, a + 0.62, b - 0.62, c, d, -0.10, st=0.05)
    sash(m, b - 0.62, b, c, d, -0.12, bagi=(1, 2))
    # tudung miring dengan garis cahaya di bawah bibirnya
    m.profil([(0.10, d + 0.16), (0.52, d + 0.10), (0.54, d + 0.13), (0.54, d + 0.17), (0.07, d + 0.30)], a - 0.14, b + 0.14, SPANDREL)
    m.kotak(a - 0.05, b + 0.05, d + 0.095, d + 0.125, 0.40, 0.45, LED, 0, "zY")
    penyejuk(m, -0.52, 0.18)
    for x, q in ((1.86 - 0.40, 0.045), (1.86 - 0.29, 0.03)):
        pipa_tegak(m, x, t + q + 0.01, q, 0, 3.4, KUSEN)
        if r:
            for y in (0.7, 2.0, 3.1):
                m.kotak(x - q - 0.012, x + q + 0.012, y, y + 0.035, t, t + 2 * q + 0.022, LOGAM, 0, "z")
    if r:                                                    # kotak sambungan dan kabel turun
        m.kotak(0.55, 0.88, 0.62, 0.92, 0, 0.13, LOGAM, 0.01, "z")
        pipa_datar(m, 0.77, 0.045, 0.016, 0.88, 1.13, LOGAM, 6)
        m.kotak(0.63, 0.67, 0.80, 0.84, 0.13, 0.137, LED, 0, "z")
    return m


def cy_kapsul(r):
    """Kapsul hunian menonjol 62 cm: cangkang bersudut serong, jendela lebar di muka, celah cahaya di bawah, pipa utilitas di sela."""
    m = Modul("cy_kapsul", 3.6, 3.4, (-0.92, 0.92, 1.12, 2.52), r)
    a, b, c, d = m.buka
    m.dinding(None)
    X, y0, y1, Z, s = 1.42, 0.42, 3.10, 0.62, 0.24
    # penampang cangkang: segi delapan mendatar
    P = [(-X, 0.0), (-X, Z - s), (-X + s, Z), (X - s, Z), (X, Z - s), (X, 0.0)]
    for (xa, za), (xb, zb) in zip(P[:-1], P[1:]):
        if abs(za - Z) < 1e-6 and abs(zb - Z) < 1e-6:
            for q in ((xa, a, y0, y1), (b, xb, y0, y1), (a, b, y0, c), (a, b, d, y1)):
                m.bidang(*q, Z, DINDING)
        else:
            m.segi([(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)], DINDING)
    for y, n in ((y0, -1), (y1, 1)):                         # tutup bawah dan atas dengan bibir serong
        q = [(x, y + n * 0.10 * (0 if i in (0, 5) else 1), z * 0.86) for i, (x, z) in enumerate(P)]
        e = [(x, y, z) for x, z in P]
        for i in range(5):
            f = [e[i], e[i + 1], q[i + 1], q[i]]
            m.segi(f if n > 0 else f[::-1], TRIM)
        m.segi(q if n > 0 else q[::-1], TRIM, (0, n, 0))
    # bingkai jendela kapsul: ceruk miring
    zi = Z - 0.16
    e = 0.10
    L = [(a, c), (b, c), (b, d), (a, d)]
    I = [(a + e, c + e), (b - e, c + e), (b - e, d - e), (a + e, d - e)]
    for i in range(4):
        j = (i + 1) % 4
        m.segi([(*L[i], Z), (*L[j], Z), (*I[j], zi), (*I[i], zi)], KUSEN)
    for i in range(4):
        j = (i + 1) % 4
        o = lambda p, q: (p[0] + 0.055 * (1 if p[0] > 0 else -1), p[1] + (0.055 if p[1] > 1.8 else -0.055), q)
        m.segi([(*L[i], Z + 0.03), o(L[i], Z + 0.03), o(L[j], Z + 0.03), (*L[j], Z + 0.03)][::-1], TRIM)
        if r:
            m.segi([o(L[i], Z), o(L[j], Z), o(L[j], Z + 0.03), o(L[i], Z + 0.03)], TRIM)
    m.bidang(a + e, b - e, c + e, d - e, zi, KACA)
    m.kotak(0.36, 0.40, c + e, d - e, zi, zi + 0.03, KUSEN, 0.006, "z")
    m.kotak(-1.05, 1.05, y0 - 0.125, y0 - 0.095, 0.30, 0.36, LED, 0, "Y")
    if r:                                                    # rusuk, lubang angin, penjepit
        for x in (-1.0, 1.0):
            m.kotak(x - 0.03, x + 0.03, 0.62, 0.94, Z, Z + 0.03, LOGAM, 0.008, "z")
        for i in range(5):
            m.kotak(-0.55, 0.05, 0.62 + i * 0.065, 0.65 + i * 0.065, Z, Z + 0.02, KISI, 0, "z")
        m.kotak(0.55, 0.75, 0.66, 0.90, Z, Z + 0.05, SPANDREL, 0.008, "z")
    for x, q in ((-1.64, 0.07), (1.58, 0.05), (1.70, 0.035)):
        pipa_tegak(m, x, q + 0.02, q, 0, 3.4, KUSEN if q > 0.04 else LOGAM)
    m.kotak(-1.8, 1.8, 0.0, 0.14, 0, 0.10, LOGAM, 0.01, "zxX")
    return m


def cy_kisi(r):
    """Lantai mesin: kerai baja miring, rangka, dua tabung cahaya tegak, dan celah layanan."""
    m = Modul("cy_kisi", 3.6, 3.4, (-1.45, 1.45, 0.35, 3.05), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.35)
    m.bidang(a, b, c, d, -0.35, LANTAI)
    n = 13 if r else 6
    for i in range(n):
        y = c + (d - c) * (i + 0.5) / n
        h = (d - c) / n * 0.62
        for xa, xb in ((a + 0.20, -0.06), (0.06, b - 0.20)):
            m.segi([(xa, y - h, 0.02), (xb, y - h, 0.02), (xb, y + h * 0.7, -0.20), (xa, y + h * 0.7, -0.20)], KISI)
            if r:
                m.segi([(xa, y - h - 0.03, 0.02), (xb, y - h - 0.03, 0.02), (xb, y - h, 0.02), (xa, y - h, 0.02)], KISI)
    for x in (a + 0.10, b - 0.10):
        pipa_tegak(m, x, -0.10, 0.035, c + 0.05, d - 0.05, LED, 8)
        m.kotak(x - 0.07, x + 0.07, c, c + 0.07, -0.18, -0.02, KUSEN, 0.008, "z")
        m.kotak(x - 0.07, x + 0.07, d - 0.07, d, -0.18, -0.02, KUSEN, 0.008, "z")
    m.kotak(-0.06, 0.06, c, d, -0.24, 0.05, KUSEN, 0.012, "z")
    for q in ((a - 0.08, a, c - 0.08, d + 0.08), (b, b + 0.08, c - 0.08, d + 0.08), (a, b, c - 0.08, c), (a, b, d, d + 0.08)):
        m.kotak(*q, -0.02, 0.06, KUSEN, 0.012, "z")
    return m


def cy_kandang(r):
    """Balkon kurung: lempeng, jeruji besi, atap seng, pintu geser, jemuran, pot, dan penyejuk udara di atasnya."""
    m = Modul("cy_kandang", 3.6, 3.4, (-0.95, 0.95, 0.22, 2.38), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.16)
    sash(m, a, 0.03, c, d, -0.09, st=0.055)
    sash(m, -0.03, b, c, d, -0.13, st=0.055)
    X, D, y0, y1 = 1.30, 0.86, 0.06, 2.62
    m.kotak(-X - 0.05, X + 0.05, -0.10, y0, 0, D + 0.05, TRIM, 0.016, "z")
    for x in (-X, X):                                        # tiang sudut dan palang
        m.kotak(x - 0.028, x + 0.028, y0, y1, D - 0.056, D, KUSEN, 0, "yY")
    for y in ((y0 + 0.08, 1.08, 1.85, y1 - 0.05) if r else (1.08, y1 - 0.05)):
        m.kotak(-X, X, y, y + 0.036, D - 0.04, D - 0.004, KUSEN, 0, "xX")
        for x in (-X, X):
            m.kotak(x - 0.018, x + 0.018, y, y + 0.036, 0, D - 0.05, KUSEN, 0, "zZ")
    n = 15 if r else 7
    for i in range(1, n):
        x = -X + 2 * X * i / n
        w = 0.0095 if r else 0.016
        m.kotak(x - w, x + w, y0, y1, D - 0.03, D - 0.03 + 2 * w, KUSEN, 0, "zyY")
    for sx in (-X, X):
        k = 5 if r else 2
        for i in range(1, k):
            z = (D - 0.05) * i / k
            w = 0.0095 if r else 0.016
            m.kotak(sx - w, sx + w, y0, y1, z - w, z + w, KUSEN, 0, "yYz")
    # pagar bawah berlapis lembaran, tidak penuh
    m.kotak(-X + 0.03, 0.42, y0 + 0.02, 0.92, D - 0.060, D - 0.045, SPANDREL, 0, "")
    # atap seng bergelombang
    g = 26 if r else 1
    xs = np.linspace(-X - 0.14, X + 0.14, g + 1)
    for i in range(g):
        h = [0.018 * (1 if (i + j) % 2 else -1) if r else 0.0 for j in (0, 1)]
        p = [(xs[i], 2.92 + h[0], 0), (xs[i + 1], 2.92 + h[1], 0), (xs[i + 1], 2.64 + h[1], D + 0.20), (xs[i], 2.64 + h[0], D + 0.20)]
        m.segi(p[::-1], LOGAM)
        m.segi(p, LOGAM)
    m.kotak(-0.55, 0.55, 2.56, 2.59, 0.30, 0.34, LED, 0, "")
    if r:
        for i, (x, w, h) in enumerate(((-1.0, 0.34, 0.62), (-0.62, 0.30, 0.86), (-0.26, 0.36, 0.52), (0.98, 0.32, 0.70))):   # jemuran
            z = D - 0.24
            ks = np.linspace(x - w / 2, x + w / 2, 4)
            for j in range(3):
                za, zb = z + 0.015 * math.sin(j * 2.1 + i), z + 0.015 * math.sin((j + 1) * 2.1 + i)
                p = [(ks[j], 2.12 - h, za), (ks[j + 1], 2.12 - h, zb), (ks[j + 1], 2.12, zb), (ks[j], 2.12, za)]
                m.segi(p, KAIN)
                m.segi(p[::-1], KAIN)
        pipa_datar(m, 2.13, D - 0.24, 0.008, -X, X, LOGAM, 4)
        for x, h in ((0.62, 0.30), (0.95, 0.42), (1.16, 0.26)):
            m.kotak(x - 0.09, x + 0.09, y0, y0 + h * 0.55, D - 0.30, D - 0.12, TRIM, 0.01, "y")
            for q in range(7):                              # daun tanaman pot
                an = q * 0.9 + x * 7
                p0 = np.array([x, y0 + h * 0.55, D - 0.21])
                u = np.array([math.cos(an) * 0.16, h * 0.9, math.sin(an) * 0.13])
                v = np.array([-math.sin(an), 0, math.cos(an)]) * 0.035
                m.segi([p0, p0 + u * 0.5 + v, p0 + u, p0 + u * 0.5 - v], KAIN)
                m.segi([p0, p0 + u * 0.5 - v, p0 + u, p0 + u * 0.5 + v], KAIN)
    pipa_tegak(m, -1.66, 0.07, 0.055, 0, 3.4, KUSEN)
    return m


def cy_beton(r):
    """Beton brutal: rusuk dalam yang meruncing, dua celah jendela sempit, ambang miring."""
    m = Modul("cy_beton", 3.6, 3.4, (-1.12, 1.12, 0.55, 2.85), r)
    a, b, c, d = m.buka
    W = 1.8
    D = 0.55
    # rusuk tepi: depan 0,28, pangkal 0,55, bersama tetangganya jadi satu sirip
    for sg in (-1, 1):
        x0, x1, x2 = sg * W, sg * (W - 0.20), sg * (W - 0.46)
        q = lambda y: [(x0, y, D), (x1, y, D), (x2, y, 0.0)]
        A, B = q(0.0), q(3.4)
        for i in range(2):
            f = [A[i], A[i + 1], B[i + 1], B[i]]
            m.segi(f if sg < 0 else f[::-1], DINDING)
    xi = W - 0.46
    for q in ((-xi, a, 0, 3.4), (b, xi, 0, 3.4), (a, b, 0, c), (a, b, d, 3.4)):
        m.bidang(*q, 0, DINDING)
    # ambang bawah miring ke luar dan balok atas serong
    m.profil([(0.0, 0.10), (0.34, 0.30), (0.36, 0.42), (0.0, c)], -xi, xi, DINDING)
    m.profil([(0.0, d + 0.02), (0.20, d + 0.18), (0.20, d + 0.34), (0.0, d + 0.48)], -xi, xi, DINDING)
    m.ceruk((a, b, c, d), -0.42)
    m.kotak(-0.17, 0.17, c, d, -0.42, 0.10, DINDING, 0.02, "z")
    for xa, xb in ((a, -0.17), (0.17, b)):
        sash(m, xa, xb, c, d, -0.34, st=0.05, bagi=(1, 3))
    m.kotak(-0.05, 0.05, c + 0.15, d - 0.15, 0.10, 0.115, LED, 0, "z")
    if r:
        m.kotak(0.75, 1.02, 0.0, 0.10, 0.0, 0.24, LOGAM, 0.01, "zy")
        pipa_tegak(m, -1.27, 0.05, 0.035, 0, 3.4, LOGAM, 6)
    return m


def cy_menara(r):
    """Tirai kaca gelap menara: sirip hitam dalam, pita bawah berpanel, garis cahaya di bibir lantai."""
    m = Modul("cy_menara", 3.0, 4.0, (-1.42, 1.42, 0.92, 3.72), r)
    a, b, c, d = m.buka
    m.bidang(-1.5, 1.5, 0, 0.92, 0, SPANDREL)
    m.bidang(-1.5, 1.5, 3.72, 4.0, 0, SPANDREL)
    m.bidang(-1.5, a, c, d, 0, KUSEN), m.bidang(b, 1.5, c, d, 0, KUSEN)
    m.bidang(a, b, c, d, -0.02, KACA)
    for sg in (-1, 1):
        q = (sg * 1.5, sg * 1.42)
        m.kotak(min(q), max(q), 0, 4.0, 0, 0.46, KUSEN, 0.012, "zyY" + ("x" if sg < 0 else "X"))
    for x in (-0.48, 0.48):
        m.kotak(x - 0.025, x + 0.025, 0, 4.0, 0, 0.09, KUSEN, 0.006, "zyY")
    m.kotak(-1.42, 1.42, c - 0.05, c + 0.03, 0, 0.16, KUSEN, 0.012, "zxX")
    m.kotak(-1.42, 1.42, d - 0.03, d + 0.06, 0, 0.12, KUSEN, 0.012, "zxX")
    m.kotak(-1.42, 1.42, c - 0.115, c - 0.075, 0, 0.10, LED, 0, "zxX")
    if r:
        for i in range(3):
            m.kotak(-1.42, 1.42, 0.16 + i * 0.20, 0.19 + i * 0.20, 0, 0.035, KUSEN, 0, "zxX")
    return m


def cy_lis(r):
    """Bibir atap: pelat baja menonjol, garis cahaya menghadap bawah, tiang pagar layanan."""
    m = Modul("cy_lis", 0.6, 0.7, None, r)
    W = 0.3
    m.profil([(0.02, 0.0), (0.10, 0.02), (0.10, 0.16), (0.34, 0.30), (0.40, 0.32), (0.40, 0.60), (0.34, 0.66), (0.0, 0.70)], -W, W, TRIM, False)
    m.kotak(-W, W, 0.24, 0.275, 0.30, 0.37, LED, 0, "zxXY")
    if r:
        m.kotak(-W, W, 0.42, 0.45, 0.40, 0.415, KUSEN, 0, "zxX")
        m.kotak(-0.02, 0.02, 0.10, 0.32, 0.10, 0.36, KUSEN, 0, "z")
    return m


# ====================== modern future ======================
def lunak(m, L, r, n=5):
    """Titik tepi bukaan (x0, x1, y0, y1) bersudut bulat, berlawanan jarum jam dari kanan bawah."""
    a, b, c, d = L
    n = n if m.rinci else 3
    o = []
    for cx, cy, t0 in ((b - r, c + r, -math.pi / 2), (b - r, d - r, 0.0), (a + r, d - r, math.pi / 2), (a + r, c + r, math.pi)):
        o += [(cx + r * math.cos(t0 + t), cy + r * math.sin(t0 + t)) for t in np.linspace(0, math.pi / 2, n)]
    return o


def dinding_lunak(m, P, k=DINDING, z=0.0, x0=None, x1=None, y0=0.0, y1=None):
    """Dinding datar mengelilingi bukaan bersudut bulat: tiap ruas tepi ditarik lurus ke tepi luar."""
    x0, x1, y1 = -m.W / 2 if x0 is None else x0, m.W / 2 if x1 is None else x1, m.H if y1 is None else y1
    cx, cy = (x0 + x1) / 2, (min(p[1] for p in P) + max(p[1] for p in P)) / 2

    def luar(p):
        dx, dy = p[0] - cx, p[1] - cy
        t = min((x1 - cx if dx > 0 else x0 - cx) / dx if abs(dx) > 1e-9 else 1e9, (y1 - cy if dy > 0 else y0 - cy) / dy if abs(dy) > 1e-9 else 1e9)
        return (cx + dx * t, cy + dy * t)
    n = len(P)
    sudut = [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        A, B = luar(a), luar(b)
        m.segi([(*a, z), (*A, z), (*B, z), (*b, z)], k)
        for q in sudut:                                      # isi sudut bila A dan B di sisi yang berbeda
            on = lambda p, e: abs(p[0] - e[0]) < 1e-6 or abs(p[1] - e[1]) < 1e-6
            if (abs(A[0] - B[0]) > 1e-6 and abs(A[1] - B[1]) > 1e-6) and on(A, q) and on(B, q):
                m.segi([(*A, z), (*q, z), (*B, z)], k)


def lorong(m, P, z0, z1, k, Q=None):
    """Sisi ceruk dari tepi P di z0 ke tepi Q di z1, normal halus menghadap ke dalam bukaan."""
    Q = Q or P
    n = len(P)
    cx, cy = np.mean([p[0] for p in P]), np.mean([p[1] for p in P])
    N = []
    for i in range(n):
        d = np.array(P[(i + 1) % n]) - np.array(P[i - 1])
        q = np.array([-d[1], d[0]]) / max(np.linalg.norm(d), 1e-9)
        if q @ (np.array([cx, cy]) - P[i]) < 0:
            q = -q
        N.append((q[0], q[1], 0))
    for i in range(n):
        j = (i + 1) % n
        m.segi([(*P[i], z0), (*P[j], z0), (*Q[j], z1), (*Q[i], z1)], k, [N[i], N[j], N[j], N[i]])


def rumpun(m, x, y, z, w, n, tinggi, juntai=0.0, benih=1):
    """Rumpun daun: helai segi empat melengkung, sebagian menjuntai. Bagian KAIN diwarnai hijau di shader (y < 1 atau lembar taman)."""
    rng = np.random.default_rng(benih)
    n = n if m.rinci else max(4, n // 3)
    for i in range(n):
        an = rng.uniform(0, 2 * math.pi)
        px = x + rng.uniform(-w / 2, w / 2)
        turun = rng.random() < juntai
        l = tinggi * rng.uniform(0.6, 1.2) * (1.0 if m.rinci else 1.35)
        d = np.array([math.cos(an) * 0.45, -1.0 if turun else 1.0, abs(math.sin(an)) * 0.5 + (0.12 if turun else 0.0)])
        d /= np.linalg.norm(d)
        s_ = np.cross(d, [0, 0, 1.0])
        s_ = s_ / max(np.linalg.norm(s_), 1e-6) * l * 0.17 * (1.0 if m.rinci else 2.2)
        p0 = np.array([px, y, z + rng.uniform(-0.05, 0.05)])
        p1 = p0 + d * l * 0.55 + [0, 0, 0.04]
        p2 = p0 + d * l + [0, -0.06 if not turun else 0.0, 0.07]
        m.segi([p0, p1 - s_, p2, p1 + s_], KAIN)
        m.segi([p0, p1 + s_, p2, p1 - s_], KAIN)


def mf_bingkai(r):
    """Panel keramik putih dengan bukaan besar bersudut bulat, ceruk berlapis kayu, dan garis cahaya hangat di ambangnya."""
    m = Modul("mf_bingkai", 4.2, 3.6, (-1.62, 1.62, 0.42, 3.02), r)
    a, b, c, d = m.buka
    P = lunak(m, (a, b, c, d), 0.38, 6)
    Q = lunak(m, (a + 0.10, b - 0.10, c + 0.08, d - 0.08), 0.32, 6)
    dinding_lunak(m, P)
    lorong(m, P, 0.0, -0.34, SPANDREL, Q)
    dinding_lunak(m, lunak(m, (a + 0.16, b - 0.16, c + 0.14, d - 0.14), 0.27, 6), KUSEN, -0.34, a + 0.02, b - 0.02, c + 0.02, d - 0.02)
    m.bidang(a + 0.10, b - 0.10, c + 0.10, d - 0.10, -0.36, KACA)
    m.kotak(0.52, 0.56, c + 0.13, d - 0.13, -0.36, -0.30, KUSEN, 0.006, "zyY")
    m.kotak(a + 0.45, b - 0.45, c + 0.082, c + 0.100, -0.20, -0.16, LED, 0, "zy")
    return m


def mf_teras(r):
    """Teras: lempeng putih berbibir bulat, bak tanaman menjuntai, pagar kaca, dan pintu kaca setinggi lantai."""
    m = Modul("mf_teras", 4.2, 3.6, (-1.95, 1.95, 0.12, 3.05), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.14, SPANDREL)
    for x0, x1, z in ((a, -0.62, -0.08), (-0.66, 0.66, -0.11), (0.62, b, -0.08)):
        sash(m, x0, x1, c, d, z, st=0.045)
    D = 1.05
    pr = [(0.0, -0.20), (D - 0.10, -0.20), (D - 0.03, -0.17), (D, -0.10), (D, 0.30), (D - 0.03, 0.36), (D - 0.10, 0.38), (D - 0.16, 0.36), (D - 0.16, 0.10), (0.0, 0.08)]
    if not r:
        pr = [pr[0], pr[1], pr[3], pr[4], pr[6], pr[8], pr[9]]
    m.profil(pr, -2.1, 2.1, TRIM, False)
    m.segi([(-2.1, 0.30, D - 0.42), (-2.1, 0.30, D - 0.16), (2.1, 0.30, D - 0.16), (2.1, 0.30, D - 0.42)], LANTAI)
    m.segi([(-2.1, 0.08, D - 0.42), (2.1, 0.08, D - 0.42), (2.1, 0.32, D - 0.42), (-2.1, 0.32, D - 0.42)][::-1], TRIM)
    m.kotak(-2.1, 2.1, -0.215, -0.20, D - 0.30, D - 0.26, LED, 0, "zxXY")
    m.kotak(-2.1, 2.1, 1.08, 1.12, D - 0.14, D - 0.10, KUSEN, 0.008, "xX")
    for x in (-1.40, 0.0, 1.40):
        m.kotak(x - 0.012, x + 0.012, 0.36, 1.08, D - 0.13, D - 0.11, KUSEN, 0, "yY")
    for i in range(6 if r else 3):
        x = -1.85 + i * 3.7 / (5 if r else 2)
        rumpun(m, x, 0.32, D - 0.27, 0.62, 12, 0.50, 0.0, 10 + i)
        rumpun(m, x + 0.2, 0.37, D - 0.05, 0.62, 9, 0.55, 1.0, 40 + i)
    return m


def mf_sirip(r):
    """Tirai kaca menara: kaca penuh, sirip putih berpenampang sayap yang dalamnya berbeda, pita sel surya di pangkal lantai."""
    m = Modul("mf_sirip", 3.0, 4.0, (-1.46, 1.46, 0.70, 3.86), r)
    a, b, c, d = m.buka
    m.bidang(-1.5, 1.5, 0, c, 0, SPANDREL)
    m.bidang(-1.5, 1.5, d, 4.0, 0, SPANDREL)
    m.bidang(-1.5, a, c, d, 0, KUSEN), m.bidang(b, 1.5, c, d, 0, KUSEN)
    m.bidang(a, b, c, d, -0.02, KACA)
    for x, D in ((-1.5, 0.46), (-0.75, 0.22), (0.0, 0.34), (0.75, 0.18)):
        n = 7 if r else 3
        t = np.linspace(0, 1, n)
        zz = D * t
        w = 0.055 * np.sqrt(np.clip(1 - t, 0, 1)) * (0.6 + 0.8 * t) + 0.006
        for sg in (-1, 1):
            for i in range(n - 1):
                p = [(x + sg * w[i], 0, zz[i]), (x + sg * w[i + 1], 0, zz[i + 1]), (x + sg * w[i + 1], 4.0, zz[i + 1]), (x + sg * w[i], 4.0, zz[i])]
                m.segi(p[::-1] if sg > 0 else p, TRIM)
        m.bidang(x - w[-1], x + w[-1], 0, 4.0, D, TRIM)
    m.kotak(-1.5, 1.5, c - 0.04, c + 0.03, 0, 0.07, KUSEN, 0.008, "zxX")
    m.kotak(-1.5, 1.5, 0.02, 0.045, 0, 0.05, LED, 0, "zxX")
    return m


def mf_surya(r):
    """Dinding sel surya miring bersusun seperti sisik, dengan jendela tinggi berbingkai putih."""
    m = Modul("mf_surya", 3.6, 3.6, (0.0 - 0.72, 0.72, 0.30, 3.20), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    for q in ((a - 0.09, a + 0.02, c - 0.09, d + 0.09), (b - 0.02, b + 0.09, c - 0.09, d + 0.09), (a, b, c - 0.09, c + 0.02), (a, b, d - 0.02, d + 0.09)):
        m.kotak(*q, -0.18, 0.16, TRIM, 0.02, "z")
    m.ceruk(m.buka, -0.20, TRIM)
    sash(m, a + 0.02, b - 0.02, c + 0.02, d - 0.02, -0.14, st=0.04, bagi=(1, 1))
    m.kotak(a, b, 1.20, 1.24, -0.16, -0.12, KUSEN, 0, "z")
    n = 6 if r else 3
    for sg in (-1, 1):
        x0, x1 = (-1.78, a - 0.11) if sg < 0 else (b + 0.11, 1.78)
        for i in range(n):
            y0 = 3.6 * i / n
            y1 = y0 + 3.6 / n
            m.segi([(x0, y0 + 0.03, 0.13), (x1, y0 + 0.03, 0.13), (x1, y1 - 0.01, 0.03), (x0, y1 - 0.01, 0.03)], SPANDREL)
            m.segi([(x0, y0 + 0.005, 0.12), (x1, y0 + 0.005, 0.12), (x1, y0 + 0.03, 0.13), (x0, y0 + 0.03, 0.13)], KUSEN)
            m.segi([(x0, y0 + 0.005, 0.0), (x1, y0 + 0.005, 0.0), (x1, y0 + 0.005, 0.12), (x0, y0 + 0.005, 0.12)], KUSEN)
    return m


def mf_taman(r):
    """Dinding taman tegak: tiga rak tanaman di rangka baja putih, kaca sempit di belakang celahnya."""
    m = Modul("mf_taman", 4.2, 3.6, (-1.90, 1.90, 0.20, 3.35), r)
    a, b, c, d = m.buka
    m.dinding(m.buka)
    m.ceruk(m.buka, -0.30)
    m.bidang(a, b, c, d, -0.28, KACA)
    for x in (-2.02, -0.68, 0.68, 2.02):
        m.kotak(x - 0.035, x + 0.035, 0.0, 3.6, 0.02, 0.10, TRIM, 0.01, "zyY")
    for j, y in enumerate((0.30, 1.34, 2.38)):
        m.kotak(-2.06, 2.06, y - 0.16, y, 0.0, 0.30, TRIM, 0.03, "z")
        for i in range(7 if r else 4):
            x = -1.85 + i * 3.7 / (6 if r else 3)
            rumpun(m, x, y - 0.02, 0.16, 0.55, 11, 0.62, 0.0, 70 + j * 9 + i)
            rumpun(m, x + 0.15, y - 0.01, 0.29, 0.55, 8, 0.50, 1.0, 130 + j * 9 + i)
    return m


def mf_rangka(r):
    """Rangka silang putih di depan kaca penuh: satu belah ketupat tiap dua lantai (setengahnya tiap modul)."""
    m = Modul("mf_rangka", 4.2, 3.6, (-2.06, 2.06, 0.40, 3.46), r)
    a, b, c, d = m.buka
    m.bidang(-2.1, 2.1, 0, c, 0, SPANDREL)
    m.bidang(-2.1, 2.1, d, 3.6, 0, SPANDREL)
    m.bidang(-2.1, a, c, d, 0, KUSEN), m.bidang(b, 2.1, c, d, 0, KUSEN)
    m.bidang(a, b, c, d, -0.03, KACA)
    for x in (-0.70, 0.70):
        m.kotak(x - 0.022, x + 0.022, c, d, -0.02, 0.05, KUSEN, 0.006, "zyY")
    m.kotak(-2.1, 2.1, c - 0.05, c + 0.02, 0, 0.09, TRIM, 0.012, "zxX")
    m.kotak(-2.1, 2.1, 0.03, 0.055, 0, 0.06, LED, 0, "zxX")
    for sg in (-1, 1):                                       # batang miring berpenampang kotak
        p0, p1 = np.array([sg * 2.1, 0.0]), np.array([0.0, 3.6])
        t = (p1 - p0) / np.linalg.norm(p1 - p0)
        dx = 0.13 / abs(t[1])
        A = [np.array([p0[0] - dx, 0.0]), np.array([p0[0] + dx, 0.0]), np.array([p1[0] + dx, 3.6]), np.array([p1[0] - dx, 3.6])]
        m.segi([(*v, 0.34) for v in A], TRIM)
        for (u, v) in ((0, 3), (1, 2)):
            f = [(*A[u], 0.14), (*A[u], 0.34), (*A[v], 0.34), (*A[v], 0.14)]
            m.segi(f if u == 0 else f[::-1], TRIM)
    return m


def mf_lis(r):
    """Bibir atap putih melengkung dengan garis cahaya lembut di bawahnya dan rumput atap yang mengintip."""
    m = Modul("mf_lis", 0.6, 0.7, None, r)
    W = 0.3
    pr = [(0.02, 0.0), (0.06, 0.03), (0.06, 0.18), (0.30, 0.20), (0.40, 0.24), (0.45, 0.33), (0.45, 0.44), (0.40, 0.53), (0.30, 0.58), (0.0, 0.60)]
    m.profil(pr if r else pr[::3], -W, W, TRIM, False)
    m.kotak(-W, W, 0.165, 0.19, 0.12, 0.17, LED, 0, "zxXY")
    if r:
        rumpun(m, 0.0, 0.59, 0.10, 0.6, 9, 0.24, 0.0, 5)
    return m


DAFTAR_KW = [cy_panel, cy_kapsul, cy_kisi, cy_kandang, cy_beton, cy_menara, cy_lis, mf_bingkai, mf_teras, mf_sirip, mf_surya, mf_taman, mf_rangka, mf_lis]
