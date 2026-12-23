"""Tekstur tanaman jagung dari nol: helai daun (sehat, menua, kering, sobek), batang beruas, kelobot, malai, rambut tongkol, dan biji.

python -I tekstur_jagung.py <folder keluaran>

T_Jagung_Warna.webp  4096 x 2048  RGB warna sRGB, A = tembus potong
T_Jagung_Rinci.webp  4096 x 2048  RG normal, B kekasaran, A tembus cahaya
T_Tongkol_Warna / Rinci.webp 1024 x 2048: biji di tongkol terkupas (u keliling 16 baris, v panjang)
Acuan ukuran: docs/app/acuan-ladang.md (tulang daun tiap 1 sampai 2 mm, helai 83 x 9,1 cm, 16 baris biji, 34 biji per baris).
"""
import os
import sys

import numpy as np
from scipy import ndimage as nd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bentuk import KOLOM, lebar  # noqa: E402

W, H = 512, 2048
LD, PD = 0.091, 0.83                                   # lebar dan panjang helai acuan (m)


def der(rng, h, w, beta=2.0, sx=1.0, sy=1.0, lo=0.0, hi=1e9):
    f = np.fft.fft2(rng.standard_normal((h, w)))
    ky, kx = np.meshgrid(np.fft.fftfreq(h) * h * sy, np.fft.fftfreq(w) * w * sx, indexing="ij")
    k = np.hypot(kx, ky)
    k[0, 0] = 1
    a = k ** (-beta / 2) * (k >= lo) * (k <= hi)
    if sy < 0.3:                                        # derau memanjang: buang garis melintang
        a = a * (np.abs(kx) >= max(lo, 1) * 0.7)
    a[0, 0] = 0
    x = np.fft.ifft2(f * a).real
    return x / x.std()


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def w3(*c):
    return np.array(c, np.float32)[None, None] / 255


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def normal(t, dx, dy):
    gx = np.gradient(t, axis=1) / dx
    gy = -np.gradient(t, axis=0) / dy                   # Y+ = ke atas gambar
    l = np.sqrt(gx * gx + gy * gy + 1)
    return -gx / l * 0.5 + 0.5, -gy / l * 0.5 + 0.5


# baris 0 gambar = t 0 (pangkal); gambar dibalik saat disimpan? tidak: v = t dibaca langsung dari atas
def daun(rng, jenis):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = y / H
    u = (x + 0.5 - W / 2) / (0.47 * W)                  # -1..1 terhadap lebar terbesar
    lb = lebar(t).astype(np.float32)
    tepi = (lb - np.abs(u)) * LD / 2                    # meter ke tepi
    sg = np.sign(u)
    # tulang daun sejajar: besar tiap 3,4 mm, sedang tiap 1,1 mm; sedikit berkelok
    kel = der(rng, H, W, 3.2, 1, 6, lo=1) * 0.0005
    xm = u * LD / 2 + kel
    v1 = 0.5 + 0.5 * np.cos(xm / 0.0034 * 2 * np.pi)
    v2 = 0.5 + 0.5 * np.cos(xm / 0.00113 * 2 * np.pi)
    v1 = v1 ** 6
    v2 = v2 ** 3
    silang = (0.5 + 0.5 * np.cos((t * PD / 0.0045 + der(rng, H, W, 1.2, 1, 1, lo=20) * 0.35 + np.floor(xm / 0.0034) * 0.37) * 2 * np.pi)) ** 14   # tulang melintang halus
    # ibu tulang daun: palung pucat, 9 mm di pangkal, 1 mm di ujung
    ib = 0.0046 * (1 - t) ** 1.25 + 0.0006
    dm = np.abs(u * LD / 2)
    ibu = 1 - ss(ib * 0.72, ib * 1.12, dm)
    besar = der(rng, H, W, 2.6, 1, 2.6, lo=1)
    halus = der(rng, H, W, 1.0, 1, 0.5, lo=24)
    garis = der(rng, H, W, 1.6, 1, 0.05, lo=3)          # belang memanjang
    if jenis == "a":
        c = mix(w3(62, 94, 38), w3(84, 116, 48), ss(-1.4, 1.6, besar + 0.5 * garis))
    else:
        c = mix(w3(84, 118, 46), w3(110, 142, 60), ss(-1.4, 1.6, besar + 0.5 * garis))
    c = c * (1 + 0.055 * halus)[..., None]
    c = mix(c, w3(128, 152, 82), 0.42 * v1 + 0.10 * v2 + 0.08 * silang)
    c = mix(c, w3(174, 188, 132) * (1 + 0.04 * garis[..., None]), ibu * (0.92 - 0.35 * t))
    c = mix(c, w3(150, 168, 96), (1 - ss(0.0, 0.0011, tepi)) * 0.7)
    tembus = 0.80 - 0.25 * v1 - 0.75 * ibu + 0.05 * besar
    kasar = 0.44 + 0.05 * halus + 0.05 * besar + 0.10 * ibu
    alfa = np.ones((H, W), np.float32)
    tinggi = 0.00016 * v1 + 0.00004 * v2 - 0.0016 * ibu * ss(0, 1, 1 - dm / np.maximum(ib, 1e-5)) + 0.00035 * der(rng, H, W, 3.0, 1.2, 2.0, lo=3)
    # bekas hidup: bintik karat, gigitan kecil, debu air
    b = der(rng, H, W, 0.7, 1, 0.6, lo=30, hi=160)
    bintik = ss(2.7 if jenis == "a" else 3.1, 3.5, b) * ss(-0.2, 1.2, der(rng, H, W, 2.6, lo=1))
    c = mix(c, w3(140, 104, 50), bintik * 0.8)
    c = mix(c, w3(172, 170, 118), ss(1.2, 2.6, der(rng, H, W, 1.7, 1, 0.6, lo=4)) * 0.22)
    kering = np.zeros((H, W), np.float32)
    ub = der(rng, H, W, 2.8, 1, 0.22, lo=1) + 0.10 * halus * 0.6
    if jenis == "a":                                    # ujung sedikit terbakar
        kering = ss(0.0, 1.0, (t - 0.955) / 0.035 + 0.35 * ub) * ss(0.90, 0.95, t)
        kering = np.maximum(kering, (1 - ss(0.0002, 0.0022, tepi + 0.0007 * ub)) * ss(0.55, 0.9, t) * 0.8)
    if jenis == "tua":                                  # menua dari ujung dan tepi, kuning di sekitar tulang
        m = (t - 0.62) / 0.30 + 0.45 * ub - tepi / 0.045 * 0.9 + 0.35
        kuning = ss(-1.1, 0.2, m)
        c = mix(c, w3(178, 164, 70) * (1 + 0.05 * halus + 0.08 * garis)[..., None], kuning * 0.88 * (1 - 0.35 * v1))
        kering = ss(-0.10, 0.28, m)
        tembus = tembus + 0.12 * kuning
    if jenis in ("kering", "sobek"):
        kering = np.ones((H, W), np.float32)
    ck = mix(w3(168, 142, 96), w3(202, 180, 136), ss(-1.3, 1.4, besar + 0.8 * garis))
    ck = mix(ck, w3(120, 92, 58), ss(0.5, 2.0, der(rng, H, W, 2.0, 1, 0.3, lo=2)) * 0.65)
    ck = ck * (1 + 0.07 * halus - 0.10 * v1 - 0.05 * v2)[..., None]
    ck = mix(ck, w3(206, 188, 148), ibu * 0.6)
    ck = mix(ck, w3(74, 60, 46), ss(1.7, 2.6, der(rng, H, W, 1.3, 1, 0.7, lo=8)) * 0.6)              # bercak jamur
    bk = kering * (1 - kering) * 4
    c = mix(c, ck, kering)
    c = mix(c, w3(104, 74, 40), bk * 0.55)
    tembus = tembus * (1 - kering) + kering * 0.42 * (1 - 0.7 * ibu)
    kasar = kasar * (1 - kering) + kering * (0.80 + 0.05 * halus)
    tinggi = tinggi + kering * (0.00050 * der(rng, H, W, 3.0, 1, 0.10, lo=2) + 0.0003 * v1)
    if jenis == "sobek":                                # koyak sejajar tulang daun oleh angin
        lub = np.zeros((H, W), np.float32)
        for _ in range(26):
            xc, t0 = rng.uniform(-0.95, 0.95) * LD / 2, rng.uniform(0.22, 0.86)
            L, lb_ = rng.uniform(0.06, 0.34), rng.uniform(0.0006, 0.0042)
            q = (t - t0) / L
            lj = lb_ * np.clip(4 * q * (1 - q), 0, 1) ** 0.6
            lub = np.maximum(lub, (np.abs(xm + 0.0008 * ub - xc) < lj) * (abs(xc) > 0.006))
        lub = np.maximum(lub, (tepi < 0.004 * np.clip(0.8 * ub - 0.5, 0, 1.6) * ss(0.3, 0.7, t)).astype(np.float32))
        lub = nd.gaussian_filter(lub, 0.8)
        alfa = 1 - lub
    if jenis == "a" or jenis == "tua":                  # lubang bekas ulat
        n = 5
        for _ in range(n):
            cy, cx = rng.uniform(0.25, 0.8) * H, W / 2 + rng.choice([-1, 1]) * rng.uniform(0.35, 0.75) * W * 0.4
            r = rng.uniform(4, 11)
            d = np.hypot((x - cx), (y - cy) * 0.55) + 2.2 * der(rng, H, W, 1.8, lo=12)[int(cy) % H, int(cx) % W]
            alfa = np.minimum(alfa, ss(r - 1, r + 1, d))
            c = mix(c, w3(134, 110, 62), (1 - ss(r + 1, r + 5, d)) * 0.8)
    alfa = np.where(tepi < -0.0012, alfa, alfa)
    nx, ny = normal(nd.gaussian_filter(tinggi, 0.6), LD / (0.94 * W), PD / H)
    return np.dstack([c, alfa]), np.dstack([nx, ny, np.clip(kasar, 0.2, 1), np.clip(tembus, 0, 1)])


def tempel(rng, h):
    return np.mgrid[0:h, 0:W].astype(np.float32)


def kulit(rng, jenis, h=512):
    y, x = tempel(rng, h)
    v, u = y / h, x / W                                  # v 0 = buku bawah, 1 = buku atas; u keliling
    p = lambda b, **k: der(rng, h, W, b, **k)
    ser = 0.5 + 0.5 * np.cos((u * 46 + 0.05 * p(2.5, lo=1)) * 2 * np.pi)
    g = p(1.6, sx=1, sy=0.05, lo=3)
    a = p(2.4, lo=1)
    hl = p(0.9, sy=0.4, lo=20)
    al = np.ones((h, W), np.float32)
    if jenis.startswith("batang"):
        buku = np.exp(-((v - 0.0) / 0.022) ** 2) + np.exp(-((v - 1.0) / 0.022) ** 2)
        if jenis == "batang":
            c = mix(w3(108, 128, 62), w3(138, 152, 84), ss(-1.5, 1.5, a + 0.6 * g))
            c = mix(c, w3(150, 160, 100), ser * 0.25)
            c = mix(c, w3(118, 72, 62), ss(0.8, 2.4, p(2.2, sy=0.3, lo=1)) * 0.35)           # rona ungu kena cahaya
            c = mix(c, w3(196, 200, 170), ss(0.4, 1.8, p(2.0, lo=2)) * 0.22)                 # lapisan lilin
            c = mix(c, w3(96, 100, 48), np.clip(buku, 0, 1) * 0.6)
            ks = 0.46 + 0.05 * hl
        else:
            c = mix(w3(176, 152, 104), w3(204, 184, 140), ss(-1.5, 1.5, a + 0.6 * g))
            c = mix(c, w3(108, 84, 56), ss(0.9, 2.3, p(1.9, sy=0.4, lo=2)) * 0.7)
            c = mix(c, w3(92, 68, 44), np.clip(buku, 0, 1) * 0.6)
            ks = 0.74 + 0.05 * hl
        c = c * (1 + 0.05 * hl)[..., None]
        t = 0.00018 * ser + 0.0007 * buku + 0.00012 * g
        tb = np.full((h, W), 0.10)
        dx, dy = 0.075 / W, 0.16 / h
    else:                                                # kelobot: lapis-lapis daun pembungkus, bergaris memanjang
        lap = np.zeros((h, W), np.float32)
        t = np.zeros((h, W), np.float32)
        for k in range(7):                               # tepi lapisan yang menyerong
            e = ((u * 1.0 - (k + 0.5) / 7 + 0.10 * (v - 0.4) * (-1) ** k + 0.012 * p(3.0, sx=2, lo=1)) + 0.5) % 1 - 0.5
            lap = np.maximum(lap, np.exp(-(e / 0.006) ** 2) * ss(0.05, 0.3, v + 0.1 * k / 7))
            t += np.where(e > 0, 0.0008 * np.exp(-e / 0.05), 0)
        if jenis == "kelobot":
            c = mix(w3(130, 154, 76), w3(166, 182, 108), ss(-1.4, 1.4, a + 0.7 * g))
            c = mix(c, w3(196, 200, 142), ser ** 3 * 0.35 + ss(0.5, 0.0, v) * 0.35)
            c = mix(c, w3(112, 128, 58), ss(0.6, 1.0, v) * 0.35)
            c = mix(c, w3(150, 122, 72), ss(0.90, 1.0, v + 0.03 * a) * 0.6)
            ks, tb0 = 0.56, 0.35
        else:
            c = mix(w3(196, 172, 122), w3(224, 206, 164), ss(-1.4, 1.4, a + 0.8 * g))
            c = mix(c, w3(150, 122, 80), ser ** 3 * 0.25)
            c = mix(c, w3(122, 92, 60), ss(1.0, 2.4, p(1.8, sy=0.35, lo=2)) * 0.6)
            c = mix(c, w3(142, 110, 70), ss(0.82, 1.0, v + 0.05 * a) * 0.6)
            ks, tb0 = 0.78, 0.30
        c = mix(c, c * 0.55, lap * 0.8) * (1 + 0.04 * hl)[..., None]
        t = t + 0.00022 * ser + 0.0002 * g
        ks = ks + 0.05 * hl
        tb = np.full((h, W), tb0)
        dx, dy = 0.17 / W, 0.23 / h
    nx, ny = normal(nd.gaussian_filter(t, 0.7), dx, dy)
    return np.dstack([c, al]), np.dstack([nx, ny, np.clip(ks, 0.2, 1), tb])


def rambut(rng, jenis, h=512):
    """Rambut tongkol: untai halus dari pangkal (v 0) ke ujung, beralfa."""
    from PIL import Image, ImageDraw
    s = 3
    if jenis == "akar":                                  # akar penyangga: silinder berkutil, tanpa alfa
        y, x = tempel(rng, h)
        a = der(rng, h, W, 1.6, lo=2)
        c = mix(w3(126, 112, 74), w3(146, 92, 78), ss(-0.6, 1.0, a))
        c = mix(c, w3(84, 62, 42), ss(0.55, 0.95, y / h + 0.08 * a))
        nx, ny = normal(a * 0.0004, 0.02 / W, 0.12 / h)
        return np.dstack([c, np.ones((h, W))]), np.dstack([nx, ny, np.full((h, W), 0.7), np.full((h, W), 0.05)])
    if jenis == "pelepah":                               # pelepah daun yang membungkus batang
        y, x = tempel(rng, h)
        v = y / h
        g = der(rng, h, W, 1.6, 1, 0.05, lo=3)
        ser = (0.5 + 0.5 * np.cos(x / W * 60 * 2 * np.pi)) ** 3
        c = mix(w3(118, 142, 70), w3(150, 168, 96), ss(-1.4, 1.4, g))
        c = mix(c, w3(176, 186, 130), ser * 0.35 + ss(0.93, 1.0, v) * 0.6)
        nx, ny = normal(ser * 0.0002 + g * 0.0001, 0.08 / W, 0.15 / h)
        return np.dstack([c, np.ones((h, W))]), np.dstack([nx, ny, 0.52 + 0.04 * g, np.full((h, W), 0.25)])
    im = Image.new("RGBA", (W * s, h * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pal = [(206, 204, 140), (222, 214, 158), (190, 150, 112), (214, 178, 128)] if jenis == "segar" else [(96, 58, 36), (122, 76, 46), (76, 44, 30), (142, 94, 58)]
    for i in range(230):
        x0 = W / 2 + rng.normal(0, W * 0.085)
        arah = rng.normal(0, 0.42)
        L = h * rng.uniform(0.55, 0.99)
        f, a, g = rng.uniform(0.6, 2.2), rng.uniform(4, 22), rng.random() * 6.28
        n = 26
        pt = []
        for k in range(n + 1):
            q = k / n
            pt.append(((x0 + arah * W * 0.62 * q ** 1.5 + a * np.sin(g + q * f * 6.28) * q) * s, q * L * s))
        c = np.array(pal[rng.integers(4)]) * rng.uniform(0.72, 1.1)
        d.line(pt, fill=(*np.clip(c, 0, 255).astype(int), 255), width=int(rng.integers(2, 5)), joint="curve")
    im = np.array(im.resize((W, h), Image.LANCZOS), np.float32) / 255
    al = im[..., 3]
    i = nd.distance_transform_edt(al < 0.35, return_distances=False, return_indices=True)
    c = (im[..., :3] / np.maximum(al, 0.05)[..., None])[tuple(i)]
    nx, ny = normal(nd.gaussian_filter(c.mean(-1), 1.0) * 0.0006, 0.10 / W, 0.12 / h)
    return np.dstack([np.clip(c, 0, 1), np.clip(al * 1.25, 0, 1)]), np.dstack([nx, ny, np.full((h, W), 0.5), np.full((h, W), 0.7)])


def tongkol(rng):
    """Biji jagung gigi kuda: 16 baris x 34 biji, melengkung, berlekuk di puncak, dengan warna yang tidak seragam."""
    w, h, nb, nk = 1024, 2048, 16, 34
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    goy = der(rng, h, w, 3.4, 1, 1, lo=1, hi=10) * 0.0032
    u = (x / w + goy) * nb
    baris = np.floor(u).astype(int) % nb
    fase = rng.uniform(-0.35, 0.35, nb)
    v = y / h * nk + fase[baris] + 0.10 * der(rng, h, w, 3.0, lo=2, hi=9)
    k = np.floor(v).astype(int)
    fu, fv = (u - np.floor(u)) * 2 - 1, (v - np.floor(v)) * 2 - 1
    ac = rng.random((nb, nk + 6, 4))[baris, np.clip(k + 2, 0, nk + 5)]
    r = (np.abs(fu * 1.04) ** 3.4 + np.abs(fv * 1.03) ** 3.4) ** (1 / 3.4)
    kub = np.clip(1 - r ** 2.6, 0, 1) ** 0.55
    lek = np.exp(-((fu / 0.42) ** 2 + ((fv - 0.05) / 0.26) ** 2)) * (0.5 + 0.5 * ac[..., 0])
    t = kub * 0.0026 - lek * 0.0009 + ac[..., 1] * 0.0004 * kub
    c = mix(w3(226, 160, 44), w3(240, 186, 74), ac[..., 2])
    c = mix(c, w3(206, 122, 30), ss(0.75, 1.0, ac[..., 3]) * 0.6)
    c = mix(c, w3(246, 222, 160), lek * 0.85)                                              # pucuk gigi kuda yang pucat
    c = mix(c, w3(214, 128, 34), (1 - ss(0.1, 0.5, kub)) * 0.5)
    c = mix(c, w3(142, 84, 42), 1 - ss(0.02, 0.12, kub))
    c = c * (1 + 0.03 * der(rng, h, w, 1.2, lo=20))[..., None]
    nx, ny = normal(nd.gaussian_filter(t, 1.2), 0.145 / w, 0.19 / h)
    ks = 0.34 + 0.18 * lek + 0.35 * (1 - ss(0.02, 0.2, kub))
    ro = np.clip(ss(-0.1, 0.55, kub), 0.25, 1)
    return np.dstack([c * ro[..., None] ** 0.6, np.ones((h, w))]), np.dstack([nx, ny, np.clip(ks, 0, 1), 0.25 * kub])


def satu(k):
    rng = np.random.default_rng(700 + k)
    if k in (0, 1, 2, 3, 7):
        return daun(rng, {0: "a", 1: "b", 2: "tua", 3: "kering", 7: "sobek"}[k])
    if k == 4:
        q = [kulit(np.random.default_rng(720 + i), j) for i, j in enumerate(("batang", "batang_kering", "kelobot", "kelobot_kering"))]
    elif k == 6:
        q = [rambut(np.random.default_rng(740 + i), j) for i, j in enumerate(("segar", "cokelat", "akar", "pelepah"))]
    elif k == 5:                                          # malai diisi jagung.py dari model Blender
        return np.zeros((H, W, 4)), np.dstack([np.full((H, W), 0.5), np.full((H, W), 0.5), np.full((H, W), 0.7), np.full((H, W), 0.4)])
    else:
        return tongkol(rng)
    return np.concatenate([a for a, _ in q]), np.concatenate([b for _, b in q])


def simpan(p, a, q=94):
    from PIL import Image
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(p, quality=q, method=4, exact=True)


def main(keluar):
    from concurrent.futures import ProcessPoolExecutor
    from PIL import Image
    os.makedirs(keluar, exist_ok=True)
    with ProcessPoolExecutor(4) as ex:
        r = list(ex.map(satu, range(KOLOM + 1)))
    np.save(os.path.join(keluar, "_warna.npy"), np.concatenate([a for a, _ in r[:8]], 1).astype(np.float32))
    np.save(os.path.join(keluar, "_rinci.npy"), np.concatenate([b for _, b in r[:8]], 1).astype(np.float32))
    simpan(os.path.join(keluar, "T_Tongkol_Warna.webp"), r[8][0])
    simpan(os.path.join(keluar, "T_Tongkol_Rinci.webp"), r[8][1])
    A = np.load(os.path.join(keluar, "_warna.npy"))
    B = np.load(os.path.join(keluar, "_rinci.npy"))
    n = B[..., :2] * 2 - 1
    s = np.clip(0.75 + 0.5 * n[..., 1] - 0.5 * n[..., 0], 0.2, 1.5)[..., None]
    v = np.where(A[..., 3:] > 0.4, A[..., :3] * s, 0.9)
    A2, B2 = r[8]
    n = B2[..., :2] * 2 - 1
    v2 = A2[..., :3] * np.clip(0.75 + 0.5 * n[..., 1] - 0.5 * n[..., 0], 0.2, 1.5)[..., None]
    Image.fromarray((np.clip(np.concatenate([v, v2], 1), 0, 1) * 255).astype(np.uint8)).resize((2000, 800), 3).save(os.path.join(keluar, "lihat_tekstur.jpg"), quality=92)


if __name__ == "__main__":
    main(sys.argv[1])
