"""Tekstur ubin permukaan jalan, dihitung dari nol: kerikil lepas, tanah padat, aspal, beton, tanah olahan, dan tanah berserasah daun jagung. Bersambung di keempat sisi.

python -I tekstur_jalan.py <folder keluaran>

Keluaran: lembar 3 x 2 petak 1024 x 1024 (urutan dan ukuran ubin dalam meter di LAPIS; dibaca shaders/tanah.gdshader):
  T_Jalan_Dasar.webp  RGB = warna (sRGB), A = tinggi 0..1 (batu menonjol di atas tanah saat dua lapis dicampur)
  T_Jalan_Rinci.webp  RG = normal, B = kekasaran, A = rongga
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tekstur import N, buram, campur, halus, normal, rongga, spektral, urut, warna  # noqa: E402

LAPIS = {"kerikil": (0, 1.5), "tanah": (1, 2.0), "aspal": (2, 1.5), "beton": (3, 3.0), "olah": (4, 2.0), "serasah": (5, 2.0)}
PALET = np.array([[150, 140, 122], [124, 116, 104], [168, 156, 134], [134, 120, 100], [112, 108, 102], [158, 138, 112], [186, 178, 162]], np.float32) / 255


def batu(rng, jumlah, rmin, rmaks, ubin, dasar):
    """Sebar batu lonjong bersudut tumpul di atas tinggi `dasar` (meter). Hasil: tinggi, nomor batu (-1 = tanah), acak per batu."""
    t = dasar.copy()
    no = np.full((N, N), -1, np.int32)
    r = rmin * (rmaks / rmin) ** (rng.random(jumlah) ** 2.6)
    r[::-1].sort()
    acak = rng.random((jumlah, 6))
    px = N / ubin
    for i in np.argsort(r)[::-1]:
        a = r[i] * px
        cx, cy = acak[i, 0] * N, acak[i, 1] * N
        m = int(a * 1.35) + 2
        yy, xx = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32)
        ix, iy = (int(cx) + xx.astype(int)) % N, (int(cy) + yy.astype(int)) % N
        th = acak[i, 2] * np.pi
        u = (xx * np.cos(th) + yy * np.sin(th)) / a
        v = (-xx * np.sin(th) + yy * np.cos(th)) / (a * (0.58 + 0.35 * acak[i, 3]))
        # superelips dengan tepi yang tidak rata: batu pecah, bukan kelereng
        sd = np.arctan2(v, u)
        tepi = 1 + 0.09 * np.sin(sd * 3 + acak[i, 4] * 6) + 0.06 * np.sin(sd * 5 + acak[i, 5] * 6)
        q = (np.abs(u) ** 2.5 + np.abs(v) ** 2.5) ** (1 / 2.5) / tepi
        h = np.clip(1 - q ** 3.0, 0, 1) ** 0.55 * r[i] * (0.42 + 0.25 * acak[i, 4]) + (u * (acak[i, 5] - 0.5) + v * (acak[i, 4] - 0.5)) * r[i] * 0.35
        dudukan = float(np.median(dasar[iy, ix])) - r[i] * 0.10
        h = np.where(q < 1, dudukan + h, -1e3)
        atas = h > t[iy, ix]
        t[iy[atas], ix[atas]] = h[atas]
        no[iy[atas], ix[atas]] = i
    return t, no, acak


def kerikil(rng):
    a = spektral(rng, 2.4, lo=1)
    butir = spektral(rng, 0.7, lo=60)
    t0 = a * 0.0016 + butir * 0.0004
    t, no, k = batu(rng, 5200, 0.0045, 0.030, 1.5, t0)
    ada = no >= 0
    tanah = warna(122, 100, 74) * (1 + 0.07 * a + 0.08 * butir)[..., None]
    ck = PALET[(k[no, 2] * len(PALET)).astype(int)] * (0.80 + 0.34 * k[no, 3:4]) * (1 + 0.05 * spektral(rng, 1.4, lo=30)[..., None])
    ck = campur(ck, tanah, 0.22 * np.ones((N, N)))                                    # berdebu
    c = np.where(ada[..., None], ck, tanah)
    nx, ny = normal(buram(t, 0.8), 1.5)
    tg = np.clip((t + 0.004) / 0.022, 0, 1)
    ro = np.clip(rongga(t, 7, 1.5) * 0.65 + rongga(t, 22, 1.1) * 0.35, 0, 1)
    return c, tg, nx, ny, np.where(ada, 0.82, 0.96) + 0.02 * a, ro


def tanah(rng):
    a = spektral(rng, 2.6, lo=1)
    b = spektral(rng, 1.5, lo=14)
    butir = spektral(rng, 0.6, lo=90)
    retak = (1 - halus(0.004, 0.030, np.abs(spektral(rng, 2.3, lo=5)))) * halus(0.3, 1.1, spektral(rng, 3.0, lo=1))
    t0 = a * 0.0030 + b * 0.0011 + butir * 0.00025 - retak * 0.0022
    t, no, k = batu(rng, 620, 0.0045, 0.017, 2.0, t0)
    ada = no >= 0
    c = campur(warna(128, 104, 76), warna(158, 134, 102), halus(-1.0, 1.4, a + 0.5 * b)) * (1 + 0.05 * butir)[..., None]
    c = campur(c, warna(84, 66, 48), retak * 0.55)
    ck = PALET[(k[no, 2] * len(PALET)).astype(int)] * (0.74 + 0.3 * k[no, 3:4])
    c = np.where(ada[..., None], campur(ck, c, 0.35 * np.ones((N, N))), c)
    nx, ny = normal(buram(t, 0.8), 2.0)
    return c, np.clip((t + 0.010) / 0.026, 0, 1), nx, ny, np.clip(0.93 + 0.02 * a, 0, 1), np.clip(rongga(t, 9) - 0.25 * retak, 0, 1)


def aspal(rng):
    a = spektral(rng, 2.4, lo=1)
    halus_ = spektral(rng, 0.5, lo=80)
    t, no, k = batu(rng, 34000, 0.0022, 0.0072, 1.5, spektral(rng, 1.0, lo=40) * 0.0004 + 0.0008)
    ada = no >= 0
    aspalt = warna(58, 58, 60) * (1 + 0.05 * a + 0.08 * halus_)[..., None]
    g = (74 + 74 * k[no, 3] ** 2.2)[..., None] / 255 * np.where(k[no, 5:6] > 0.7, np.array([1.05, 1.0, 0.92]), np.array([0.98, 1.0, 1.03]))
    aus = halus(0.0014, 0.0032, buram(t, 0.7))                                      # hanya puncak batu yang tergosok bersih
    c = np.where(ada[..., None], campur(aspalt, g, 0.25 + 0.75 * aus), aspalt)
    t = np.minimum(t, 0.0034 + 0.25 * (t - 0.0034))                                 # digilas rata
    nx, ny = normal(buram(t, 0.7), 1.5)
    return c, np.clip(t / 0.004, 0, 1), nx, ny, np.clip(0.90 - 0.14 * aus + 0.02 * a, 0, 1), rongga(t, 5)


def beton(rng):
    a = spektral(rng, 2.6, lo=1)
    sapu = spektral(rng, 1.4, 0.05, 1.0, lo=20)                                     # digaris sapu melintang supaya tidak licin
    pori = halus(2.2, 3.1, spektral(rng, 0.6, lo=40, hi=200))
    noda = halus(0.6, 2.0, spektral(rng, 2.2, lo=2))
    c = np.broadcast_to(warna(168, 164, 155), (N, N, 3)) * (1 + 0.045 * a + 0.03 * sapu + 0.03 * spektral(rng, 0.8, lo=60))[..., None]
    c = campur(c, warna(120, 114, 102), np.clip(noda * 0.35 + pori * 0.6, 0, 1))
    t = a * 0.0004 + sapu * 0.00045 - pori * 0.0018
    nx, ny = normal(buram(t, 0.6), 3.0)
    return c, urut(a), nx, ny, np.clip(0.86 + 0.03 * a, 0, 1), np.clip(rongga(t, 5), 0, 1)


def _olah(rng, bongkah, rmaks):
    """Tanah lempung garapan: bongkah tak beraturan, butiran halus, celah gelap."""
    a = spektral(rng, 2.8, lo=1)
    b = spektral(rng, 1.8, lo=8)
    butir = spektral(rng, 0.7, lo=80)
    t0 = a * 0.0060 + b * 0.0024 + butir * 0.0004
    t, no, k = batu(rng, bongkah, 0.0035, rmaks, 2.0, t0)
    bj = buram(spektral(rng, 1.3, lo=14), 1.0)
    t = t + np.where(no >= 0, bj * 0.0026, 0)                                       # bongkah kasar, bukan batu licin
    c = campur(warna(88, 66, 46), warna(122, 95, 68), halus(-1.3, 1.5, a + 0.3 * butir))
    cb = campur(warna(90, 68, 48), warna(120, 94, 67), k[no, 2] * 0.9)
    c = np.where((no >= 0)[..., None], cb, c) * (1 + 0.05 * butir)[..., None]
    lok = t - buram(t, 14)
    c = campur(c, warna(50, 36, 26), halus(0.0004, 0.006, -lok) * 0.75)
    c = campur(c, warna(142, 114, 84), halus(0.002, 0.012, lok) * 0.35)
    return t, c


def _keping(rng, t, c, n, pj, lb, pal, tebal):
    """Tebar helai kering (daun, serpih batang) di atas tanah, bersambung."""
    px = N / 2.0
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    for i in range(n):
        cx, cy, th = rng.random() * N, rng.random() * N, rng.random() * np.pi
        L, w = rng.uniform(*pj) * px, rng.uniform(*lb) * px
        m = int(L / 2) + 8
        yy, xx = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32)
        u, v = xx * np.cos(th) + yy * np.sin(th), -xx * np.sin(th) + yy * np.cos(th)
        v = v + rng.normal() * 0.35 * u * u / L + rng.normal() * 0.03 * L * np.sin(u / L * 7)
        q = np.abs(u) / L * 2
        prof = np.clip(1 - q ** rng.uniform(1.6, 4), 0, 1) ** 0.7 * w / 2
        k = np.abs(v) < prof
        ix, iy = (int(cx) + xx.astype(int)) % N, (int(cy) + yy.astype(int)) % N
        ds = buram(t[iy, ix], 9) + tebal * (0.5 + 0.8 * np.abs(np.sin(u / L * 5 + i))) + 0.0012 * (np.abs(v) / np.maximum(prof, 0.5))
        k &= ds > t[iy, ix] - 0.003
        t[iy[k], ix[k]] = np.maximum(ds, t[iy, ix])[k]
        g = 1 + 0.10 * np.sin(v * 1.9) - 0.12 * (np.abs(v) < 1.2)
        c[iy[k], ix[k]] = (pal[rng.integers(len(pal))] * rng.uniform(0.75, 1.12) * g[..., None])[k]
    return t, c


def olah(rng):
    t, c = _olah(rng, 5200, 0.030)
    t, c = _keping(rng, t, c, 90, (0.015, 0.09), (0.003, 0.009), np.array([[172, 146, 102], [140, 112, 74]], np.float32) / 255, 0.001)
    nx, ny = normal(buram(t, 0.8), 2.0)
    return c, np.clip((t + 0.012) / 0.05, 0, 1), nx, ny, np.full((N, N), 0.94), np.clip(rongga(t, 9, 1.3), 0.1, 1)


def serasah(rng):
    t, c = _olah(rng, 1400, 0.022)
    p = np.array([[186, 160, 116], [160, 132, 90], [128, 100, 66], [198, 178, 138], [104, 80, 54]], np.float32) / 255
    t, c = _keping(rng, t, c, 240, (0.012, 0.07), (0.003, 0.010), p, 0.001)
    t, c = _keping(rng, t, c, 80, (0.16, 0.52), (0.022, 0.058), p, 0.003)
    lok = t - buram(t, 12)
    c = campur(c, warna(46, 34, 25), halus(0.0008, 0.007, -lok) * 0.7)
    nx, ny = normal(buram(t, 0.8), 2.0)
    return c, np.clip((t + 0.012) / 0.05, 0, 1), nx, ny, np.full((N, N), 0.88), np.clip(rongga(t, 8, 1.4), 0.1, 1)


def main(keluar):
    from PIL import Image
    os.makedirs(keluar, exist_ok=True)
    A = np.zeros((2 * N, 3 * N, 4), np.uint8)
    B = np.zeros_like(A)
    q = lambda x: (np.clip(np.asarray(x, np.float32), 0, 1) * 255 + 0.5).astype(np.uint8)
    for nama, (k, _) in LAPIS.items():
        c, f, nx, ny, ks, ro = globals()[nama](np.random.default_rng(300 + k))
        j, i = divmod(k, 3)
        s = np.s_[j * N:(j + 1) * N, i * N:(i + 1) * N]
        A[s] = np.dstack([q(c), q(f)])
        B[s] = np.dstack([q(nx), q(ny), q(ks), q(ro)])
    Image.fromarray(A).save(os.path.join(keluar, "T_Jalan_Dasar.webp"), quality=95, method=4, exact=True)
    Image.fromarray(B).save(os.path.join(keluar, "T_Jalan_Rinci.webp"), quality=96, method=4, exact=True)
    n = B[..., :2] / 127.5 - 1
    s = np.clip(0.62 + 0.9 * n[..., 0] * -0.6 + 0.9 * n[..., 1] * 0.6, 0, 1.6)[..., None] * (B[..., 3:] / 255 * 0.7 + 0.3)
    Image.fromarray(np.clip(A[..., :3] * s * 1.3, 0, 255).astype(np.uint8)).save(os.path.join(keluar, "lihat_jalan.jpg"), quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
