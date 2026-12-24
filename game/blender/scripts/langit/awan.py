"""Gumpalan awan kumulus: delapan bentuk volume tiga dimensi, dilihat dari samping dan diterangi dari enam arah.

python -I awan.py <folder keluaran>      T_Awan_A.webp (RGB cahaya dari kanan, atas, belakang; A kepekatan) dan T_Awan_B.webp (RGB cahaya dari kiri, bawah, depan; A = kedalaman)

Tiap petak 512 x 512, susunan 4 x 2. shaders/awan.gdshader mencampur keenam cahaya itu menurut arah garis matahari, jadi sisi terang selalu menghadap sumbu stasiun.
"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

N = int(os.environ.get("AWAN_N", 224))


def derau3(rng, n, sel):
    """Derau gradien (Perlin) yang berulang, sel = jumlah sel per sisi: tidak meninggalkan kotak-kotak seperti derau nilai."""
    g = rng.normal(size=(3, sel, sel, sel)).astype(np.float32)
    g /= np.maximum(np.sqrt((g * g).sum(0)), 1e-6)
    x = np.arange(n) * sel / n
    i = x.astype(int)
    f = (x - i).astype(np.float32)
    u = f * f * f * (f * (f * 6 - 15) + 10)
    out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                A, B, C = (i + a) % sel, (i + b) % sel, (i + c) % sel
                G = g[:, A][:, :, B][:, :, :, C]
                h = G[0] * (f - a)[:, None, None] + G[1] * (f - b)[None, :, None] + G[2] * (f - c)[None, None, :]
                out = out + h * (u if a else 1 - u)[:, None, None] * (u if b else 1 - u)[None, :, None] * (u if c else 1 - u)[None, None, :]
    return out


def gumpalan(no):
    """Kepekatan (y, x, z): dasar rata berserabut, puncak kembang kol dari gumpal kecil yang tumbuh di atas gumpal besar (tiga tingkat)."""
    rng = np.random.default_rng(100 + no)
    s = np.linspace(-1, 1, N, dtype=np.float32)
    d = np.full((N, N, N), -1.0, np.float32)                             # jarak ke permukaan gabungan bola, positif di dalam

    def bola(c, r):
        i0 = [max(0, int((q - r * 1.5 + 1) / 2 * N)) for q in c]
        i1 = [min(N, int((q + r * 1.5 + 1) / 2 * N) + 2) for q in c]
        S = tuple(slice(p, q) for p, q in zip(i0, i1))
        y, x, z = np.meshgrid(*[s[q] for q in S], indexing="ij")
        d[S] = np.maximum(d[S], r - np.sqrt((y - c[0]) ** 2 + (x - c[1]) ** 2 + (z - c[2]) ** 2))

    lebar, tinggi = [(0.60, 0.34), (0.52, 0.44), (0.66, 0.26), (0.48, 0.50), (0.62, 0.38), (0.56, 0.30), (0.50, 0.40), (0.64, 0.32)][no]
    for q in range(15 + 3 * (no % 4)):
        a, r = rng.uniform(0, 2 * np.pi), np.sqrt(rng.random())
        c1 = (-0.36 + tinggi * (1 - r * r) * rng.random() ** 0.6, lebar * 1.1 * r * np.cos(a), lebar * 0.8 * r * np.sin(a))
        r1 = rng.uniform(0.20, 0.33) * (1.12 - 0.45 * r)
        c1 = (c1[0] + r1 * 0.4,) + c1[1:]
        bola(c1, r1)
        for k in range(9):
            v = rng.normal(size=3)
            v[0] = abs(v[0]) * 0.9 - 0.15
            v /= np.linalg.norm(v)
            r2 = r1 * rng.uniform(0.30, 0.52)
            c2 = tuple(np.array(c1) + v * (r1 - r2 * 0.25))
            bola(c2, r2)
            for m in range(5):
                w = v + rng.normal(size=3) * 0.75
                w /= np.linalg.norm(w)
                r3 = r2 * rng.uniform(0.28, 0.5)
                bola(tuple(np.array(c2) + w * (r2 - r3 * 0.2)), r3)
    e = 0
    for sel, am in ((4, 0.055), (9, 0.042), (19, 0.026), (41, 0.015)):
        v = derau3(rng, N, sel)
        e = e + am * (v * 1.6 if sel < 6 else 0.35 - np.abs(v) * 2.2)
    d = nd.gaussian_filter(d, 1.0) - e * 0.9
    y = s[:, None, None]
    dasar = np.clip((y + 0.42 + 1.6 * e) / 0.09, 0, 1)
    x = np.abs(s)
    tepi = np.clip((0.97 - np.maximum(np.maximum(x[None, :, None], x[None, None, :]), x[:, None, None])) / 0.12, 0, 1)
    return np.clip(d / 0.085 + 0.12, 0, 1) ** 1.4 * dasar * tepi


def cahaya(p, sumbu, dari):
    """Cahaya yang sampai ke tiap titik dari arah +sumbu (dari = 1) atau -sumbu (-1): hamburan tunggal ditambah hamburan jamak yang lebih menembus."""
    q = np.flip(p, sumbu) if dari > 0 else p
    t = (np.cumsum(q, axis=sumbu) - 0.5 * q) * (2.0 / N)
    if dari > 0:
        t = np.flip(t, sumbu)
    t = nd.gaussian_filter(t, 1.2)
    return 0.62 * np.exp(-11.0 * t) + 0.26 * np.exp(-2.9 * t) + 0.12 * np.exp(-0.75 * t)


def petak(no):
    p = gumpalan(no)
    dt = 2.0 / N
    tr = np.exp(-np.cumsum(p, axis=2) * 26.0 * dt)                     # pandangan dari -z
    depan = np.concatenate([np.ones_like(tr[..., :1]), tr[..., :-1]], 2)
    w = depan - tr
    al = 1 - tr[..., -1]
    n = np.maximum(w.sum(2), 1e-5)
    # sumbu larik: 0 = y (indeks naik = ke atas), 1 = x, 2 = z menjauh
    L = [cahaya(p, 1, 1), cahaya(p, 0, 1), cahaya(p, 2, 1), cahaya(p, 1, -1), cahaya(p, 0, -1), cahaya(p, 2, -1)]
    hasil = [(w * l).sum(2) / n for l in L]
    dalam = (w * np.linspace(0, 1, N)).sum(2) / n
    out = []
    for G in hasil + [dalam]:                                            # warna tepi diperluas ke luar supaya mip tidak gelap
        m = al > 0.02
        idx = nd.distance_transform_edt(~m, return_distances=False, return_indices=True)
        out.append(G[idx[0], idx[1]])
    f = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1)[::-1] * 65535).astype(np.uint16).astype(np.int32), "I").resize((512, 512), Image.BICUBIC), float) / 65535
    al = np.clip(f(al), 0, 1)
    return [f(a) for a in out], al


if __name__ == "__main__":
    A, B = np.zeros((1024, 2048, 4)), np.zeros((1024, 2048, 4))
    for no in (range(8) if len(sys.argv) < 3 else map(int, sys.argv[2:])):
        h, al = petak(no)
        r, c = divmod(no, 4)
        S = (slice(r * 512, r * 512 + 512), slice(c * 512, c * 512 + 512))
        A[S] = np.dstack([h[0], h[1], h[2], al])
        B[S] = np.dstack([h[3], h[4], h[5], h[6]])
        print(no, "tutup %.2f" % al.mean(), "atas %.2f bawah %.2f" % (h[1][al > 0.5].mean(), h[4][al > 0.5].mean()), flush=True)
    os.makedirs(sys.argv[1], exist_ok=True)
    for nm, G in (("A", A), ("B", B)):
        Image.fromarray((np.clip(G, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(os.path.join(sys.argv[1], f"T_Awan_{nm}.webp"), quality=94, exact=True)
