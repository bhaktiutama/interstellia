"""Lembar ranting berdaun untuk kartu tajuk pohon, dilukis helai demi helai (bentuk daun, tulang daun, lipatan, tumpang tindih).

python -I ranting.py <folder keluaran>
T_Ranting_Warna.webp  RGB warna daun, A tembus   T_Ranting_Normal.webp  RG normal, B tebal (0 tipis, tembus cahaya), A rongga
Sel 1024 piksel, 4 kolom x 2 baris: 0 oval lebar, 1 berlekuk (oak), 2 poplar, 3 birch, 4 pinus, 5 cemara pipih, 6 majemuk (ash), 7 menjuntai (willow).
Pangkal ranting ada di tengah bawah sel.
"""
import math
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

N = 1024


def bentuk(j, v, rng):
    """Setengah lebar daun (terhadap panjang) di posisi v 0 pangkal..1 ujung."""
    s = np.clip(v, 0, 1)
    if j == 0:
        w = 0.33 * np.sin(np.pi * s ** 0.82) ** 0.85 * (1 + 0.05 * np.sin(s * 60))
    elif j == 1:
        w = 0.30 * np.sin(np.pi * s ** 1.25) ** 0.7 * (0.72 + 0.34 * np.sin(s * 23 + 0.6))
    elif j == 2:
        w = 0.44 * np.clip(s / 0.16, 0, 1) ** 0.6 * (1 - s) ** 0.72 * (1 + 0.04 * np.sin(s * 70))
    elif j == 3:
        w = 0.36 * np.clip(s / 0.22, 0, 1) ** 0.7 * (1 - s) ** 0.75 * (1 + 0.07 * np.sin(s * 55))
    elif j == 6:
        w = 0.24 * np.sin(np.pi * s ** 0.9) ** 0.8
    else:
        w = 0.085 * np.sin(np.pi * s ** 0.85) ** 0.7
    return np.maximum(w, 0)


HIJAU = {0: (74, 108, 34), 1: (70, 98, 34), 2: (88, 122, 42), 3: (96, 128, 44), 4: (44, 74, 36), 5: (36, 66, 36), 6: (82, 114, 40), 7: (104, 130, 58)}


class Kanvas:
    def __init__(s):
        s.c = np.zeros((N, N, 3), np.float32)
        s.a = np.zeros((N, N), np.float32)
        s.n = np.zeros((N, N, 2), np.float32)
        s.o = np.ones((N, N), np.float32)

    def tempel(s, x0, y0, al, col, nr, bayang=0.0):
        h, w = al.shape
        xa, ya = max(x0, 0), max(y0, 0)
        xb, yb = min(x0 + w, N), min(y0 + h, N)
        if xb <= xa or yb <= ya:
            return
        q = np.s_[ya - y0:yb - y0, xa - x0:xb - x0]
        t = np.s_[ya:yb, xa:xb]
        a = al[q][..., None]
        if bayang:                                           # daun di bawahnya sedikit gelap
            s.o[t] *= 1 - bayang * al[q]
            s.o[t] = s.o[t] * (1 - al[q]) + al[q]
        s.c[t] = s.c[t] * (1 - a) + col[q] * a
        s.n[t] = s.n[t] * (1 - a) + nr[q] * a
        s.a[t] = np.maximum(s.a[t], al[q])

    def daun(s, j, x, y, arah, L, rng, terang=1.0):
        """x, y piksel (y ke atas), arah radian, L panjang piksel."""
        r = int(L * 1.05) + 3
        yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
        ox, oy = math.cos(arah), math.sin(arah)
        cx, cy = x + ox * L / 2, y + oy * L / 2
        px, py = xx + round(cx) - x, -(yy) + round(cy) - y
        px, py = (xx + round(cx)) - x, (round(cy) - yy) - y
        lengkung = rng.uniform(-0.22, 0.22)
        v = (px * ox + py * oy) / L
        u = (-px * oy + py * ox) / L - lengkung * v * (1 - v)
        w = bentuk(j, v, rng) * rng.uniform(0.85, 1.12)
        al = np.clip((w - np.abs(u)) * L / 1.4 + 0.5, 0, 1) * (v > 0) * (v < 1)
        tangkai = np.clip((0.011 - np.abs(u)) * L + 0.5, 0, 1) * (v > -0.16) * (v <= 0.02)
        al = np.maximum(al, tangkai)
        sisi = np.sign(u)
        uu = np.abs(u) / np.maximum(w, 1e-3)
        urat = np.exp(-(np.abs(u) * L / 1.5) ** 2) * 0.35 + 0.16 * np.clip(np.sin((v * 9 - uu * 1.6) * 2 * np.pi) - 0.72, 0, 1) * 2
        b = np.array(HIJAU[j], np.float32) / 255 * terang
        b = b * (1 + 0.16 * rng.uniform(-1, 1)) * (1 + np.array([0.13, 0.02, 0.05]) * rng.uniform(-1, 1))
        if rng.random() < 0.035:
            b = b * np.array([1.6, 1.15, 0.7])
        lipat = rng.uniform(0.15, 0.5)
        miring = rng.normal(0, 0.24, 2)
        col = b[None, None] * (0.90 + 0.13 * sisi * rng.choice([-1, 1]) + urat * 0.55 - 0.10 * uu ** 3)[..., None]
        nu = sisi * lipat * 0.75
        nr = np.stack([-oy * nu + miring[0], ox * nu + miring[1]], -1).astype(np.float32)
        s.tempel(round(cx) - r, N - 1 - round(cy) - r, al.astype(np.float32), col.astype(np.float32), nr, 0.30)

    def batang(s, p, q, t0, t1, c=(92, 78, 60)):
        p, q = np.asarray(p, float), np.asarray(q, float)
        n = int(np.linalg.norm(q - p)) + 1
        for i in range(0, n, 2):
            f = i / max(n - 1, 1)
            x, y = p + (q - p) * f
            t = t0 + (t1 - t0) * f
            r = int(t) + 2
            yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
            d = np.hypot(xx, yy)
            al = np.clip(t - d + 0.5, 0, 1)
            col = np.broadcast_to(np.array(c, np.float32) / 255, (*al.shape, 3)) * (0.9 - 0.25 * xx / max(t, 1))[..., None]
            s.tempel(round(x) - r, N - 1 - round(y) - r, al, col.astype(np.float32), np.stack([xx / max(t, 1) * 0.6, 0 * xx], -1))


def cabang(rng, p, a, L, lengkung, n=14):
    J = [np.asarray(p, float)]
    for i in range(n):
        a += lengkung / n + rng.normal(0, 0.03)
        J.append(J[-1] + np.array([math.cos(a), math.sin(a)]) * L / n)
    return np.array(J), a


def lukis(j):
    rng = np.random.default_rng(300 + j)
    k = Kanvas()
    if j in (0, 1, 2, 3, 6, 7):
        ukur = {0: 118, 1: 132, 2: 104, 3: 78, 6: 74, 7: 150}[j]
        tugas = []
        U, au = cabang(rng, (N / 2, 6), math.pi / 2, 800 if j != 7 else 930, rng.uniform(-0.25, 0.25), 20)
        cab = [(U, 5.5, 2.0)]
        m = {0: 9, 1: 9, 2: 10, 3: 12, 6: 8, 7: 13}[j]
        for i in range(m):
            f = 0.10 + 0.82 * i / (m - 1)
            p = U[int(f * 20)]
            sg = 1 if i % 2 else -1
            L = (430 if j != 7 else 380) * (1 - 0.62 * f) * rng.uniform(0.8, 1.1)
            a0 = math.pi / 2 - sg * (rng.uniform(0.75, 1.05) if j != 7 else 0.5)
            J, _ = cabang(rng, p, a0, L, sg * (0.45 if j != 7 else 0.6), 12)
            cab.append((J, 3.2, 1.2))
        for J, t0, t1 in cab:
            for a, b, i in zip(J[:-1], J[1:], range(len(J))):
                f = i / len(J)
                k.batang(a, b, t0 + (t1 - t0) * f, t0 + (t1 - t0) * (f + 1 / len(J)))
        for lapis in range(3 if j != 6 else 2):
            for J, t0, _ in cab:
                pj = np.linalg.norm(np.diff(J, axis=0), axis=1).sum()
                nd = max(3, int(pj / (ukur * (0.42 if j != 6 else 0.62))))
                for i in range(nd):
                    f = (i + rng.random()) / nd
                    if t0 > 5 and f < 0.22:
                        continue
                    q = f * (len(J) - 1)
                    i0 = min(int(q), len(J) - 2)
                    p = J[i0] + (J[i0 + 1] - J[i0]) * (q - i0)
                    d = J[i0 + 1] - J[i0]
                    a = math.atan2(d[1], d[0]) + rng.choice([-1, 1]) * rng.uniform(0.25, 1.15 if j != 7 else 0.5)
                    if f > 0.93:
                        a = math.atan2(d[1], d[0]) + rng.normal(0, 0.2)
                    tugas.append((lapis + rng.random(), p, a, ukur * rng.uniform(0.62, 1.08), 0.72 + 0.16 * lapis + 0.10 * rng.random()))
        for _, p, a, L, tr in sorted(tugas, key=lambda x: x[0]):
            if j == 6:                                       # daun majemuk: anak daun berpasangan
                n = 4
                T = p + np.array([math.cos(a), math.sin(a)]) * L * 2.1
                k.batang(p, T, 1.6, 1.0, (92, 110, 56))
                for i in range(n):
                    pp = p + (T - p) * (0.25 + 0.75 * i / n)
                    for sg in (-1, 1):
                        k.daun(6, *pp, a + sg * 0.95, L, rng, tr)
                k.daun(6, *T, a, L, rng, tr)
            else:
                k.daun(j, *p, a, L, rng, tr)
    else:                                                    # jarum
        U, _ = cabang(rng, (N / 2, 6), math.pi / 2, 900, 0.1, 20)
        cab = [(U, 6.0, 2.5)]
        m = 13 if j == 5 else 9
        for i in range(m):
            f = 0.08 + 0.84 * i / (m - 1)
            for sg in ((-1, 1) if j == 5 else ((-1,) if i % 2 else (1,))):
                L = (430 if j == 5 else 400) * (1 - 0.75 * f) * rng.uniform(0.85, 1.1)
                J, _ = cabang(rng, U[int(f * 20)], math.pi / 2 - sg * (1.0 if j == 5 else 0.8), L, sg * 0.5, 10)
                cab.append((J, 3.5, 1.6))
        ln = 58 if j == 5 else 120
        for lapis in range(3):
            for J, t0, t1 in cab:
                pj = np.linalg.norm(np.diff(J, axis=0), axis=1).sum()
                n = int(pj / (6.0 if j == 5 else 5.0))
                for i in range(n):
                    f = (i + rng.random()) / n
                    if j == 4 and (t0 > 5 and f < 0.3):
                        continue
                    q = f * (len(J) - 1)
                    i0 = min(int(q), len(J) - 2)
                    p = J[i0] + (J[i0 + 1] - J[i0]) * (q - i0)
                    d = J[i0 + 1] - J[i0]
                    a = math.atan2(d[1], d[0]) + rng.choice([-1, 1]) * rng.uniform(0.35, 1.2 if j == 5 else 0.95)
                    c = np.array(HIJAU[j]) * (0.62 + 0.24 * lapis + 0.25 * rng.random()) * (1 + rng.normal(0, 0.06, 3))
                    k.batang(p, p + np.array([math.cos(a), math.sin(a)]) * ln * rng.uniform(0.7, 1.1), 2.0, 0.9, c)
            for J, t0, t1 in cab if lapis == 0 else []:
                for a, b in zip(J[:-1], J[1:]):
                    k.batang(a, b, t0, t1)
    # isi warna di luar daun supaya tepi tidak bergaris gelap saat dikecilkan
    from scipy import ndimage as nd
    i = nd.distance_transform_edt(k.a < 0.5, return_distances=False, return_indices=True)
    C = np.where((k.a > 0.5)[..., None], k.c, k.c[tuple(i)])
    Nn = np.clip(k.n, -0.9, 0.9)
    q = lambda x: (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)
    return j, np.dstack([q(C), q(k.a)]), np.dstack([q(Nn[..., 0] * 0.5 + 0.5), q(Nn[..., 1] * 0.5 + 0.5), q(nd.gaussian_filter(1 - k.o, 3)), q(k.o)])


def main(keluar):
    from PIL import Image
    A = np.zeros((2 * N, 4 * N, 4), np.uint8)
    B = np.zeros_like(A)
    with ProcessPoolExecutor(3) as ex:
        for j, a, b in ex.map(lukis, range(8)):
            r, c = divmod(j, 4)
            A[r * N:(r + 1) * N, c * N:(c + 1) * N] = a
            B[r * N:(r + 1) * N, c * N:(c + 1) * N] = b
    Image.fromarray(A).save(os.path.join(keluar, "T_Ranting_Warna.webp"), quality=92, exact=True)
    Image.fromarray(B).save(os.path.join(keluar, "T_Ranting_Normal.webp"), quality=92, exact=True)
    v = np.where(A[..., 3:] > 110, A[..., :3] * (B[..., 3:] / 255), 236).astype(np.uint8)
    Image.fromarray(v).resize((1600, 800), 3).save(os.path.join(keluar, "lihat_ranting.jpg"))


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    main(sys.argv[1])
