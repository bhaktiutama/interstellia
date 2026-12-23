"""Tekstur ubin PBR rumah: papan, sirap dinding, papan tegak, dan atap (aspal, batu sabak, seng berdiri, genteng), dihitung dari nol. Bersambung di keempat sisi.

python -I tekstur_rumah.py <folder>      T_Rumah_Dasar.webp dan T_Rumah_Rinci.webp (4 x 2 petak 1024)
  Dasar: RGB = pengali warna (0,5 = tetap, linear setelah dibaca sebagai sRGB dikali 1,99), A = urutan cat mengelupas (kecil = lepas lebih dulu)
  Rinci: RG normal (Y+), B kekasaran, A rongga
Urutan petak dan ukuran ubin (meter) = PETAK, ditulis juga di shaders/rumah.gdshaderinc.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "distrik_cooper"))
import numpy as np
from tekstur import N, buram, campur, halus, rongga, serat, spektral, urut

PETAK = {"papan": (0, 2.0), "sirap": (1, 2.0), "tegak": (2, 2.4), "aspal": (3, 2.0), "sabak": (4, 2.0), "seng": (5, 1.8), "genteng": (6, 2.0), "pelat": (7, 2.4)}
Y, X = np.mgrid[0:N, 0:N] / N                                    # Y ke bawah


def nrm(t, u):
    d = u / N
    gx, gy = (np.roll(t, -1, 1) - np.roll(t, 1, 1)) / (2 * d), (np.roll(t, 1, 0) - np.roll(t, -1, 0)) / (2 * d)
    l = np.sqrt(gx * gx + gy * gy + 1)
    return -gx / l * 0.5 + 0.5, -gy / l * 0.5 + 0.5


def hasil(c, f, t, u, ks, ro=None):
    nx, ny = nrm(t, u)
    q = lambda x: (np.clip(np.broadcast_to(x, (N, N)), 0, 1) * 255 + 0.5).astype(np.uint8)
    c = c / c.mean((0, 1), keepdims=True).mean() * 0.215            # rata-rata linear 0,215 jadi sRGB sekitar 0,5
    c = np.clip(c, 0, 1) ** (1 / 2.2)
    return np.dstack([q(c[..., 0]), q(c[..., 1]), q(c[..., 2]), q(f)]), np.dstack([q(nx), q(ny), q(ks), q(rongga(t, 7) if ro is None else ro)])


def abu(x):
    return np.repeat(np.asarray(x)[..., None], 3, 2)


def per(rng, i, a=0.0, b=1.0):
    """Angka acak per nomor bulat (larik nomor)."""
    t = rng.uniform(a, b, int(i.max()) + 2)
    return t[i]


def baris(rng, n, lebar, goyang=0.0, geser=True):
    """Susun baris berselang: n baris, tiap baris bilah selebar acak. Hasil: baris, nomor bilah, x di bilah 0..1, y di baris 0..1 (0 = tepi bawah), lebar bilah (bagian ubin)."""
    r = np.minimum((Y * n).astype(int), n - 1)
    yb = 1 - (Y * n - r)
    no, xb, lb = np.zeros((N, N), int), np.zeros((N, N)), np.zeros((N, N))
    k = 0
    for j in range(n):
        w = []
        while sum(w) < 1:
            w.append(rng.uniform(*lebar))
        w = np.array(w) / sum(w)
        e = np.concatenate([[0], np.cumsum(w)])
        x = (X[0] + (rng.random() if geser else 0)) % 1
        i = np.clip(np.searchsorted(e, x, side="right") - 1, 0, len(w) - 1)
        m = r == j
        kk = np.where(m)
        no[kk] = k + i[kk[1]]
        xb[kk] = ((x - e[i]) / w[i])[kk[1]]
        lb[kk] = w[i][kk[1]]
        k += len(w)
    return r, no, xb, yb, lb


def papan(rng):
    """Papan bertindih bercat: 16 papan setinggi 12,5 cm, bibir bawah menonjol 11 mm, sambungan ujung sesekali."""
    r, no, xb, yb, lb = baris(rng, 16, (0.35, 1.0))
    a, s, m = serat(rng, 130, 2)
    j = np.minimum(xb, 1 - xb) * lb * 2.0                          # jarak ke sambungan ujung (m)
    smb = 1 - halus(0.0008, 0.0022, j)
    lk = per(rng, no, -1, 1) * 0.0010 * spektral(rng, 3.0, 1, 0.4, hi=6)
    t = 0.011 * (1 - yb) + lk - 0.004 * smb - 0.00010 * a + 0.00004 * s
    t = t - 0.0035 * halus(0.022, 0.0, yb)                        # bibir bawah membulat
    bay = halus(0.80, 1.0, yb) ** 1.5                             # bayangan di bawah bibir papan atasnya
    c = 1.0 + 0.05 * per(rng, no, -1, 1) + 0.03 * spektral(rng, 2.0, 1, 0.2) - 0.05 * a
    c = c * (1 - 0.55 * bay) * (1 - 0.6 * smb)
    f = urut(spektral(rng, 2.0, 1, 0.3, lo=2) - 0.5 * a - 0.9 * halus(0.25, 0, yb) - 0.8 * halus(0.02, 0, j))
    return hasil(abu(c), f, t, 2.0, 0.55 + 0.05 * s, np.clip(1 - 0.65 * bay - 0.5 * smb, 0, 1))


def sirap(rng):
    """Sirap dinding: 10 baris setinggi 20 cm, lebar 9 sampai 28 cm, serat belah tegak, celah 4 mm."""
    r, no, xb, yb, lb = baris(rng, 10, (0.045, 0.14))
    a, s, m = serat(rng, 34, 0)
    a, s = a.T, s.T
    j = np.minimum(xb, 1 - xb) * lb * 2.0
    cl = 1 - halus(0.0012, 0.0032, j)
    ub = per(rng, no, 0, 0.03) + 0.010 * spektral(rng, 1.6, 0.25, 1, lo=6)     # tepi bawah tidak rata
    bw = 1 - halus(ub, ub + 0.02, yb)
    bay = np.maximum(halus(0.86, 1.0, yb), bw)
    t = 0.010 * (1 - yb) * (1 - bw) + per(rng, no, -1, 1) * 0.0016 + per(rng, no, -1, 1) * 0.0022 * (xb - 0.5) - 0.0006 * a + 0.00022 * s - 0.007 * cl
    c = 1.0 + 0.16 * per(rng, no, -1, 1) - 0.18 * a + 0.05 * s
    c = c * (1 - 0.6 * bay) * (1 - 0.75 * cl)
    f = urut(spektral(rng, 2.0, 0.3, 1, lo=2) - 0.6 * a)
    return hasil(abu(c), f, t, 2.0, 0.78 + 0.05 * s, np.clip(1 - 0.7 * bay - 0.75 * cl, 0, 1))


def tegak(rng):
    """Papan tegak 30 cm dengan bilah penutup sambungan 5 cm setebal 18 mm."""
    a, s, m = serat(rng, 60, 3)
    a, s, m = a.T, s.T, m.T
    x = (X * 8) % 1
    no = (X * 8).astype(int)
    d = np.minimum(x, 1 - x) * 0.30                               # jarak ke sambungan (m)
    b = 1 - halus(0.0235, 0.0265, d)
    bay = halus(0.050, 0.026, d) * (1 - b)
    t = 0.018 * b - 0.00025 * a + 0.00008 * s - 0.0006 * m + per(rng, no, -1, 1) * 0.0012 * (x - 0.5)
    c = 1.0 + 0.05 * per(rng, no, -1, 1) - 0.07 * a + 0.03 * s + 0.04 * b
    c = c * (1 - 0.35 * bay)
    f = urut(spektral(rng, 2.0, 0.3, 1, lo=2) - 0.5 * a - 0.5 * b)
    return hasil(abu(c), f, t, 2.4, 0.58 + 0.05 * s, np.clip(1 - 0.5 * bay, 0, 1))


def butir(rng, k=1.0):
    return spektral(rng, 0.2, lo=180) * k


def aspal(rng):
    """Sirap aspal berlapis: 14 baris 14,3 cm, tab tebal acak di atas alas, butir mineral campur."""
    r, no, xb, yb, lb = baris(rng, 14, (0.05, 0.16))
    tab = per(rng, no) < 0.58
    j = np.minimum(xb, 1 - xb) * lb * 2.0
    tp = tab * halus(0.0, 0.0022, j)
    kikis = 0.004 * spektral(rng, 1.4, lo=8)
    bw = 1 - halus(0.0, 0.020, yb + kikis)
    t = (0.0030 * tp + 0.0026) * (1 - bw) + 0.0012 * (1 - yb) + 0.00030 * butir(rng)
    g = butir(rng)
    rona = per(rng, no, -1, 1)
    c = 1.0 + 0.20 * rona + 0.24 * g + 0.10 * spektral(rng, 2.2, lo=2)
    warnai = np.stack([1 + 0.05 * rona * 1.0, np.ones_like(rona), 1 - 0.05 * rona], -1)
    bay = np.maximum(halus(0.93, 1.0, yb), bw)
    sisi = halus(0.012, 0.0, j) * (~tab)
    c = c * (1 - 0.55 * bay) * (1 - 0.35 * sisi) * (1 - 0.10 * tab)
    return hasil(np.clip(c, 0.12, 9)[..., None] * warnai, urut(spektral(rng, 2.0)), t, 2.0, 0.93, np.clip(1 - 0.6 * bay - 0.35 * sisi, 0, 1))


def sabak(rng):
    """Batu sabak: 10 baris 20 cm, lembar 20 sampai 36 cm, rona kelabu biru ungu hijau."""
    r, no, xb, yb, lb = baris(rng, 10, (0.10, 0.18))
    j = np.minimum(xb, 1 - xb) * lb * 2.0
    cl = 1 - halus(0.0010, 0.0028, j)
    pecah = 0.012 * spektral(rng, 1.5, lo=5)
    bw = 1 - halus(0.0, 0.03, yb + pecah - 0.01)
    kul = halus(0.0, 0.9, spektral(rng, 2.2, 1, 0.6, lo=2))
    t = 0.006 * (1 - yb) * (1 - bw) + per(rng, no, -1, 1) * 0.0010 + 0.0012 * kul + 0.0003 * spektral(rng, 1.3, lo=10) - 0.005 * cl
    w = np.array([[1.0, 1.0, 1.06], [1.08, 0.96, 1.06], [0.92, 1.02, 0.96], [1.05, 1.02, 0.96], [0.86, 0.90, 1.0]])
    q = per(rng, no, 0, 4.999).astype(int)
    c = (1.0 + 0.16 * per(rng, no, -1, 1) + 0.06 * spektral(rng, 1.8, lo=3) + 0.06 * kul)[..., None] * w[q]
    bay = np.maximum(halus(0.90, 1.0, yb), bw)
    c = c * ((1 - 0.55 * bay) * (1 - 0.7 * cl))[..., None]
    return hasil(c, urut(spektral(rng, 2.0)), t, 2.0, 0.62 + 0.05 * kul, np.clip(1 - 0.6 * bay - 0.7 * cl, 0, 1))


def seng(rng):
    """Atap lembaran logam: lipatan berdiri 32 mm tiap 45 cm, muka sedikit bergelombang."""
    x = (X * 4) % 1
    d = np.minimum(x, 1 - x) * 0.45
    b = 1 - halus(0.005, 0.009, d)
    gel = spektral(rng, 3.4, 1, 0.5, lo=1, hi=14)
    t = 0.030 * b + 0.0009 * gel + 0.00002 * spektral(rng, 1.0, lo=60)
    bay = halus(0.055, 0.008, d) * (1 - b)
    c = 1.0 + 0.025 * per(rng, (X * 4).astype(int), -1, 1) + 0.02 * spektral(rng, 2.0, 0.25, 1) - 0.25 * bay
    lel = halus(0.9, 2.2, spektral(rng, 2.0, 0.1, 1.6, lo=2))
    return hasil(abu(c * (1 - 0.10 * lel)), urut(spektral(rng, 2.0, 0.4, 1) - 0.8 * b), t, 1.8, 0.36 + 0.08 * lel, np.clip(1 - 0.45 * bay, 0, 1))


def genteng(rng):
    """Genteng tanah liat berlekuk S: 10 kolom 20 cm, 6 baris 33 cm."""
    nk, nb = 10, 6
    x, yb = (X * nk) % 1, 1 - (Y * nb) % 1
    no = (X * nk).astype(int) + nk * (Y * nb).astype(int)
    muk = np.where(x < 0.62, np.sin(np.pi * np.clip(x / 0.62, 0, 1)), -0.55 * np.sin(np.pi * np.clip((x - 0.62) / 0.38, 0, 1)))
    bibir = 1 - halus(0.0, 0.03, yb - 0.004)
    t = 0.030 * muk + 0.016 * (1 - yb) * (1 - bibir) + per(rng, no, -1, 1) * 0.0025 + 0.0003 * spektral(rng, 1.2, lo=20)
    c = 1.0 + 0.20 * per(rng, no, -1, 1) + 0.07 * spektral(rng, 1.8, lo=3)
    w = np.array([[1.0, 1.0, 1.0], [1.10, 0.98, 0.90], [0.90, 0.98, 1.08], [1.04, 1.04, 0.96]])
    bay = np.maximum(halus(0.90, 1.0, yb) * 0.8, bibir)
    lemb = halus(-0.2, -0.55, muk)
    c = (c * (1 - 0.6 * bay) * (1 - 0.35 * lemb))[..., None] * w[per(rng, no, 0, 3.999).astype(int)]
    return hasil(c, urut(spektral(rng, 2.0)), buram(t, 0.7), 2.0, 0.80, np.clip(1 - 0.55 * bay - 0.45 * lemb, 0, 1))


def pelat(rng):
    """Dinding gudang: baja lapis bergelombang trapesium, lembar 1,2 m, sekrup berpayung karet."""
    n = 12
    x = (X * n) % 1
    pr = halus(0.10, 0.22, x) * (1 - halus(0.58, 0.70, x))
    t = 0.022 * pr + 0.0004 * spektral(rng, 3.2, 1, 0.4, lo=1, hi=10)
    c = 1.0 + 0.03 * spektral(rng, 2.0, 0.2, 1) - 0.12 * (1 - pr)
    dl = np.minimum((X * 2) % 1, 1 - (X * 2) % 1) * 1.2
    c = c * (1 - 0.35 * halus(0.004, 0.0015, dl))
    sk = np.zeros((N, N))
    for yy in (0.25, 0.75):
        dx, dy = (((X * n - 0.84) + 0.5) % 1 - 0.5) * 0.2, (Y - yy) * 2.4
        d = np.hypot(dx, dy)
        sk = np.maximum(sk, 1 - halus(0.0085, 0.0105, d))
    t = t + 0.005 * sk
    c = c * (1 - 0.35 * sk)
    lel = halus(1.0, 2.4, spektral(rng, 2.0, 0.08, 1.6, lo=2))
    return hasil(abu(c * (1 - 0.16 * lel)), urut(spektral(rng, 2.0, 0.4, 1)), t, 2.4, 0.42 + 0.12 * lel, np.clip(0.80 + 0.20 * pr, 0, 1))


def main(keluar):
    from PIL import Image
    A, B = np.zeros((2 * N, 4 * N, 4), np.uint8), np.zeros((2 * N, 4 * N, 4), np.uint8)
    for nama, (k, _) in PETAK.items():
        a, b = globals()[nama](np.random.default_rng(700 + k))
        j, i = divmod(k, 4)
        A[j * N:(j + 1) * N, i * N:(i + 1) * N], B[j * N:(j + 1) * N, i * N:(i + 1) * N] = a, b
    Image.fromarray(A).save(os.path.join(keluar, "T_Rumah_Dasar.webp"), quality=94, method=4, exact=True)
    Image.fromarray(B).save(os.path.join(keluar, "T_Rumah_Rinci.webp"), quality=95, method=4, exact=True)
    n = B[..., :2] / 127.5 - 1
    s = np.clip(0.62 + 0.9 * n[..., 0] * -0.6 + 0.9 * n[..., 1] * 0.6, 0, 1.6)[..., None] * (B[..., 3:] / 255 * 0.7 + 0.3)
    Image.fromarray(np.clip(A[..., :3] * s * 1.5, 0, 255).astype(np.uint8)).resize((1600, 800), 3).save(os.path.join(keluar, "lihat_rumah.jpg"), quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
