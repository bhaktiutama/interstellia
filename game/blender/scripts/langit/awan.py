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
    """Derau nilai halus yang berulang, sel = jumlah sel per sisi."""
    g = rng.random((sel, sel, sel)).astype(np.float32)
    g = np.pad(g, ((0, 1),) * 3, mode="wrap")
    x = np.arange(n) * sel / n
    i = x.astype(int)
    f = (x - i).astype(np.float32)
    f = f * f * (3 - 2 * f)
    a = g[i] * (1 - f)[:, None, None] + g[i + 1] * f[:, None, None]
    a = a[:, i] * (1 - f)[None, :, None] + a[:, i + 1] * f[None, :, None]
    return a[:, :, i] * (1 - f) + a[:, :, i + 1] * f


def gumpalan(no):
    """Kepekatan (y, x, z): dasar agak rata, puncak bergumpal seperti kembang kol."""
    rng = np.random.default_rng(100 + no)
    y, x, z = np.meshgrid(*[np.linspace(-1, 1, N, dtype=np.float32)] * 3, indexing="ij")
    d = np.full((N, N, N), -1.0, np.float32)
    nb = 26 + 5 * (no % 4)
    lebar, tinggi = [(0.60, 0.34), (0.52, 0.44), (0.66, 0.26), (0.48, 0.50), (0.62, 0.38), (0.56, 0.30), (0.50, 0.40), (0.64, 0.32)][no]
    for q in range(nb):
        a, r = rng.uniform(0, 2 * np.pi), np.sqrt(rng.random())
        cx, cz = 0.92 * lebar * r * np.cos(a), lebar * 0.85 * r * np.sin(a)
        rb = rng.uniform(0.24, 0.42) * (1.15 - 0.45 * r)
        cy = -0.34 + rb * 0.6 + tinggi * (1 - r * r) * rng.random() ** 0.7
        d = np.maximum(d, 1 - ((x - cx) ** 2 + (y - cy) ** 2 * 1.15 + (z - cz) ** 2) / rb ** 2)
    e = np.zeros_like(d)
    am = 0.5
    for sel in (5, 11, 23, 47):
        v = derau3(rng, N, sel)
        e += am * (np.abs(v * 2 - 1) if sel > 6 else v)
        am *= 0.55
    e = (e - e.mean()) / e.std()
    d = nd.gaussian_filter(d, 2.0) * 0.9 + 0.10 - 0.17 * e
    dasar = np.clip((y + 0.42 + 0.03 * e) / 0.10, 0, 1)
    tepi = np.clip((0.97 - np.maximum(np.maximum(np.abs(x), np.abs(z)), np.abs(y))) / 0.12, 0, 1)
    return np.clip(d * 1.9, 0, 1) * dasar * tepi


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
