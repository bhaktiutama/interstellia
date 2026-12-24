"""Isi lahan kosong distrik: pagar dan isi halaman belakang rumah, lalu taman kecil, taman bermain, lapangan, kebun warga, parkir, kios, dan pohon di petak yang masih kosong.

python3 -I isian.py <peta.bin> <isian.bin> [ringkasan.md]

Hanya menambah. Bangunan, jalan, air, pohon, perabot, dan kotak tabrakan versi web dibaca dulu sebagai daerah terlarang; tidak ada yang dipindah atau dibuang.
isian.bin: gzip berisi panjang kepala (u32), kepala JSON {"jenis": {nama: [mulai, jumlah]}, "kolisi", "pohon", "tanah"}, float32 (s, za, putar, skala x, r, g, b, acak),
kolisi (s, za, setengah s, setengah za, tinggi), pohon (s, za, 0 kecil / 1 besar, acak), lalu peta alas 1 bita per meter persegi.
"""
import gzip
import io
import json
import math
import struct
import sys
import zlib

import numpy as np
from PIL import Image

KEL, ZM = 6283.185307, 3260
W = 6284
rng = np.random.default_rng(38)

f = open(sys.argv[1], "rb")
f.read(4)
_n = struct.unpack("<I", f.read(4))[0]
H = json.loads(f.read(_n))
DASAR = 8 + _n


def blok(nm):
    q = H["blok"][nm]
    f.seek(DASAR + q["o"])
    return zlib.decompress(f.read(q["z"]))


def instans(nm, k):
    d = np.frombuffer(blok(nm), np.float32).reshape(-1, k)
    s = np.mod(np.arctan2(d[:, 7], d[:, 3]) * 1000, KEL)
    return d, s, d[:, 11] + 4000, np.linalg.norm(d[:, [0, 4, 8]], axis=1), np.linalg.norm(d[:, [1, 5, 9]], axis=1), np.linalg.norm(d[:, [2, 6, 10]], axis=1)


ISI = np.zeros((ZM, W), np.uint8)              # 1 bangunan dan benda, 2 jalan / air / bukan rumput, 4 pohon, 8 isian baru, 16 depan pintu


def kotak(s, za, hs, hz, b):
    y0, y1 = int(max(za - hz, 0)), int(min(math.ceil(za + hz), ZM))
    if y1 <= y0:
        return
    x0, x1 = int(math.floor(s - hs)), int(math.ceil(s + hs))
    if x0 < 0 or x1 > W:
        ISI[y0:y1, np.arange(x0, x1) % W] |= b
    else:
        ISI[y0:y1, x0:x1] |= b


def bebas(s, za, hs, hz, larang=31):
    y0, y1 = int(za - hz), int(math.ceil(za + hz))
    if y0 < 0 or y1 > ZM:
        return False
    x0, x1 = int(math.floor(s - hs)), int(math.ceil(s + hs))
    q = ISI[y0:y1, x0:x1] if x0 >= 0 and x1 <= W else ISI[y0:y1, np.arange(x0, x1) % W]
    return not (q & larang).any()


# ---- daerah terlarang ----
def lembar(nm, ch):
    im = Image.open(io.BytesIO(blok(nm))).convert("RGB")
    a = np.asarray(im, np.uint8)
    b = np.zeros((ZM, W, len(ch)), np.uint8)
    hh = im.height
    v = (1 - (np.arange(ZM) + 0.5) / 8000) * hh - 0.5
    u = (np.arange(W) + 0.5) / KEL * im.width - 0.5
    y0, x0 = np.floor(v).astype(int), np.floor(u).astype(int)
    fy, fx = (v - y0)[:, None, None].astype(np.float32), (u - x0)[None, :, None].astype(np.float32)
    A = lambda y, x: a[np.clip(y, 0, hh - 1)][:, x % im.width][:, :, ch].astype(np.float32)
    return A(y0, x0) * (1 - fy) * (1 - fx) + A(y0, x0 + 1) * (1 - fy) * fx + A(y0 + 1, x0) * fy * (1 - fx) + A(y0 + 1, x0 + 1) * fy * fx


jl = lembar("jalan", [0, 1])
JLN = (jl[..., 0] > 60) | (jl[..., 1] > 60)
ISI[JLN] |= 2
del jl
lh = lembar("lahan", [0, 1, 2])
hijau = (lh[..., 1] > lh[..., 0] * 1.04) & (lh[..., 1] > lh[..., 2] * 1.12)
rata = lh.max(2) - lh.min(2)
ISI[~hijau] |= 2
KERAS = (rata < 34) & (lh[..., 0] > 130) & ~JLN       # pelataran terang
del lh
for b in ("gable", "gablez", "gambrel", "hip", "flat", "silo"):
    d, s, za, w, t, dp = instans("gedung_" + b + ".b", 20)
    if b == "gable":
        RUMAH = []
    for i in range(len(d)):
        if za[i] < ZM + 40:
            kotak(s[i], za[i], w[i] / 2 + 0.6, dp[i] / 2 + 0.6, 1)
            if int(d[i, 16] + 0.5) == 3:
                RUMAH.append((s[i], za[i], w[i], t[i], dp[i], int(d[i, 17] + 0.5)))
kol = np.frombuffer(blok("kolisi"), np.float32).reshape(-1, 5)
for s, za, a, b, t in kol:
    if za < ZM + 40:
        kotak(s, za, a + 0.3, b + 0.3, 1)
_, s, za, w, t, dp = instans("pohon.b", 20)
for a, b in zip(s, za):
    if b < ZM:
        kotak(a, b, 0.7, 0.7, 4)
for q in H["set"]:
    if q["nama"].startswith("p_") and not q["nama"].startswith(("p_o36", "p_r22fire", "p_r22ladder", "p_r22ac", "p_r22blade", "p_r22awning", "p_bulb")):
        _, s, za, w, t, dp = instans(q["nama"] + ".b", 16)
        for a, b in zip(s, za):
            if b < ZM:
                kotak(a, b, 0.6, 0.6, 1)
for x in H["spots"]:
    kotak(x["s"] % KEL, x["za"], 4, 4, 16)
FR = {1: (0, -1), 2: (0, 1), 3: (-1, 0), 4: (1, 0)}
for s, za, w, t, dp, fr in RUMAH:                 # jalur 2 m dari pintu ke jalan
    a = FR.get(fr, (0, -1))
    r = (dp if a[0] == 0 else w) / 2
    kotak(s + a[0] * (r + 4), za + a[1] * (r + 4), 1.2 if a[0] == 0 else 4.5, 4.5 if a[0] == 0 else 1.2, 16)

# ---- penulis ----
HASIL, KOL, CATAT = {}, [], {}
MACAM = {}


ALAS = {"isian_jalur": (1.0, 1.0, 1), "isian_kios": (1.7, 2.1, 1), "isian_gazebo": (2.5, 2.6, 1), "isian_patung": (1.6, 1.6, 1), "isian_gudang_kebun": (1.4, 1.6, 1), "isian_aspal": (1.4, 3.1, 2), "isian_parkir": (1.4, 2.8, 2),
        "isian_lapangan": (7.6, 7.1, 3), "isian_kebun": (1.3, 0.7, 4), "isian_bermain": (3.9, 2.8, 4), "isian_rumah_kaca": (1.3, 1.9, 4)}
TANAH = np.zeros((ZM, W), np.uint8)            # alas isian per meter: 0 rumput, 1 ubin, 2 aspal, 3 lapangan, 4 tanah (rumput tidak tumbuh di situ)
WARNA = {}


def warna_asli(nm):
    """Warna acak dari benda sejenis yang sudah ada di peta."""
    if nm not in WARNA:
        WARNA[nm] = instans(nm + ".b", 16)[0][:, 12:15]
    return tuple(float(x) for x in WARNA[nm][int(rng.integers(len(WARNA[nm])))])


def taruh(nm, s, za, putar=0.0, sx=1.0, w=(1, 1, 1), kol_=None, tapak=None, b=8):
    """kol_ = (setengah lebar, setengah dalam, tinggi) di kerangka benda."""
    if nm.startswith("p_"):
        w = warna_asli(nm)
    if nm in ALAS:
        a, c, k = ALAS[nm]
        if abs(round(math.sin(putar))):
            a, c = c, a
        TANAH[int(round(za - c)):int(round(za + c)), np.arange(int(round(s - a)), int(round(s + a))) % W] = k
    HASIL.setdefault(nm, []).append((s % KEL, za, putar, sx, *w, rng.random()))
    q = abs(round(math.sin(putar)))
    if kol_:
        a, c, t = kol_
        KOL.append((s % KEL, za, c if q else a, a if q else c, t))
    if tapak:
        a, c = tapak
        kotak(s, za, c if q else a, a if q else c, b)


def lokal(s, za, putar, x, z):
    """(x, z) benda ke (s, za): sumbu x = +s dan z = +za saat putar 0."""
    c, q = math.cos(putar), math.sin(putar)
    return s + x * c + z * q, za - x * q + z * c


def distrik(s, za):
    k = s / (KEL / 26)
    k = k - 26 if k >= 24 else k
    for d in H["distrik"]:
        if not d["z0"] <= za < d["z1"]:
            continue
        if d["kind"] == "taman":
            if (0 if s / (KEL / 26) < 13 else 1) == d["half"]:
                return d["name"], "taman"
        elif d["kind"] != "tani" and d["k0"] <= k < d["k1"]:
            return d["name"], d["kind"]
    return "", ""


def catat(apa, s, za):
    n = distrik(s % KEL, za)[0] or "sabuk spaceport"
    CATAT.setdefault(n, {}).setdefault(apa, []).append((round(s % KEL), round(za)))


CAT_PAGAR = {"isian_pagar_kayu": 1.8, "isian_pagar_piket": 1.05, "isian_semak": 1.2}
KAIN = [(0.52, 0.03, 0.02), (0.02, 0.10, 0.30), (0.62, 0.36, 0.04), (0.03, 0.20, 0.10), (0.30, 0.05, 0.14)]


def deret_pagar(nm, p, q):
    """Panel 2,4 m dari p ke q; panel yang menabrak sesuatu dilewati."""
    dx, dz = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dz)
    n = max(1, int(round(L / 2.4)))
    e = L / n / 2.4
    if not 0.75 < e < 1.3:
        return 0
    putar = 0.0 if abs(dx) > abs(dz) else -math.pi / 2       # x benda sejajar deret
    jadi = 0
    for i in range(n):
        c = (p[0] + dx * (i + 0.5) / n, p[1] + dz * (i + 0.5) / n)
        a, b = (1.0, 0.25) if abs(dx) > abs(dz) else (0.25, 1.0)
        if bebas(c[0], c[1], a, b):
            taruh(nm, c[0], c[1], putar + (math.pi if dx + dz < 0 else 0), e, kol_=(1.2 * e, 0.06 if nm != "isian_semak" else 0.35, CAT_PAGAR[nm]), tapak=(1.2, 0.1))
            jadi += 1
    return jadi


# jalan masuk garasi, setapak, dan teras rumah tapak pemain (lrect di blok 38h versi web)
for x0, x1, z0, z1 in ((8.25, 11.75, -14.0, -5.5), (-3.2, -1.8, -14.0, -5.5), (-7.5, 5.0, 5.5, 9.5)):
    s_, za_ = 2097.571, 382.590
    TANAH[int(round(za_ + z0)):int(round(za_ + z1)), int(round(s_ + x0)):int(round(s_ + x1))] = 1

# ---- 1. halaman belakang ----
urut = rng.permutation(len(RUMAH))
halaman = 0
POHON = []
for no in urut:
    s, za, w, t, dp, fr = RUMAH[no]
    if za > 2640 or za < 150:
        continue
    a = FR.get(fr, (0, -1))
    belakang = (-a[0], -a[1])
    samping = (abs(a[1]), abs(a[0]))
    lb = w if a[0] == 0 else dp                      # lebar muka
    dl = dp if a[0] == 0 else w                      # dalam
    tepi = 1.3 if lb < 9.2 else 3.0
    for kd in (9, 8, 7, 6, 5, 4):
        c = (s + belakang[0] * (dl / 2 + 0.8 + kd / 2), za + belakang[1] * (dl / 2 + 0.8 + kd / 2))
        hs, hz = (lb / 2, kd / 2 - 0.6) if a[0] == 0 else (kd / 2 - 0.6, lb / 2)
        if bebas(c[0], c[1], hs, hz, 1 | 2 | 8):
            break
    else:
        continue
    halaman += 1
    k = rng.random()
    nm = "isian_pagar_kayu" if k < 0.40 else "isian_pagar_piket" if k < 0.62 else "isian_semak" if k < 0.80 else None
    hw = lb / 2 + tepi
    y0, y1 = dl / 2 + 0.3, dl / 2 + 0.8 + kd
    P = lambda x, y: (s + samping[0] * x + belakang[0] * y, za + samping[1] * x + belakang[1] * y)
    if nm:
        deret_pagar(nm, P(-hw, y1), P(hw, y1))
        deret_pagar(nm, P(-hw, y0), P(-hw, y1))
        deret_pagar(nm, P(hw, y0), P(hw, y1))
    hadap = math.atan2(-a[0], -a[1])                   # muka benda ke arah rumah
    pilihan = [("isian_kebun", 1.3, 0.75, (1.2, 0.6, 0.4)), ("isian_gudang_kebun", 1.4, 1.7, (1.2, 1.5, 2.6)), ("isian_jemuran", 2.7, 0.8, None), ("isian_meja_piknik", 1.1, 1.1, (0.9, 0.8, 0.75)), ("isian_tong_hujan", 1.2, 0.5, (1.0, 0.35, 0.9)), ("isian_rumah_kaca", 1.4, 2.0, (1.2, 1.8, 2.3)), ("p_t32tramp", 1.7, 1.7, (1.5, 1.5, 0.8)), ("p_t32swing", 1.7, 1.2, None)]
    bobot = np.array([0.24, 0.17, 0.13, 0.13, 0.14, 0.05, 0.07, 0.07])
    for q in rng.choice(len(pilihan), size=int(rng.choice([1, 2, 3], p=[0.35, 0.45, 0.20])), replace=False, p=bobot):
        nb, a1, a2, ko = pilihan[q]
        for coba in range(5):
            x = rng.uniform(-hw + a1 + 0.3, hw - a1 - 0.3) if hw > a1 + 0.35 else 0
            y = y1 - a2 - 0.35 if nb != "isian_tong_hujan" else dl / 2 + 0.95
            p = P(x, y)
            hs, hz = (a1, a2) if a[0] == 0 else (a2, a1)
            if bebas(p[0], p[1], hs, hz):
                w3 = KAIN[int(rng.integers(5))]
                taruh(nb, p[0], p[1], hadap, 1.0, w3 if nb.startswith("isian") else (1, 1, 1), ko, (a1, a2))
                break
    if rng.random() < 0.34:
        for coba in range(5):
            p = P(rng.uniform(-hw + 1, hw - 1), rng.uniform(dl / 2 + 3.2, y1 - 0.8) if y1 > dl / 2 + 4.2 else y1 - 0.9)
            if bebas(p[0], p[1], 0.9, 0.9):
                POHON.append((p[0], p[1], "kecil"))
                kotak(p[0], p[1], 0.8, 0.8, 4)
                break
catat("halaman", 0, 0) if False else None


# ---- 2. petak kosong ----
def jalur_ke_jalan(s, za, hs, hz):
    """Ubin setapak dari tepi petak ke jalan terdekat, lurus ke salah satu dari empat arah."""
    arah = []
    for a in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        r = hs if a[0] else hz
        for q in range(1, 16):
            p = (s + a[0] * (r + 2 * q - 1), za + a[1] * (r + 2 * q - 1))
            iz, ix = int(p[1]), int(p[0]) % W
            if not 0 <= iz < ZM:
                break
            if ISI[iz, ix] & 2 and not ISI[iz, ix] & 1:
                arah.append((q, a, r))
                break
            if not bebas(p[0], p[1], 0.9, 0.9, 1 | 4 | 8):
                break
    if not arah:
        return
    q, a, r = min(arah, key=lambda x: x[0])
    for i in range(1, q + 1):
        p = (s + a[0] * (r + 2 * i - 1), za + a[1] * (r + 2 * i - 1))
        taruh("isian_jalur", p[0], p[1], 0.0 if a[1] else math.pi / 2, tapak=(1, 1))


def tepi_semak(s, za, hs, hz, buka):
    for i, (p, q) in enumerate((((-hs, -hz), (hs, -hz)), ((-hs, hz), (hs, hz)), ((-hs, -hz), (-hs, hz)), ((hs, -hz), (hs, hz)))):
        L = math.hypot(q[0] - p[0], q[1] - p[1])
        n = int(L / 2.4)
        for k in range(n):
            if i in buka and abs(k - (n - 1) / 2) < 1.1:
                continue
            f_ = (k + 0.5) / n
            taruh("isian_semak", s + p[0] + (q[0] - p[0]) * f_, za + p[1] + (q[1] - p[1]) * f_, 0.0 if i < 2 else math.pi / 2, L / n / 2.4, kol_=(1.2, 0.35, 1.2))


def pohon(s, za, x, z, jenis="besar"):
    POHON.append((s + x, za + z, jenis))


def t_basket(s, za, p):
    taruh("isian_lapangan", s, za, p)
    q = lokal(s, za, p, 0, 7.0 + 0.55)
    taruh("isian_basket", *q, p, kol_=(0.12, 0.12, 3.4))
    for x in (-3, 3):
        q = lokal(s, za, p, x, -8.2)
        taruh("p_bench", *q, p + math.pi, kol_=(0.9, 0.3, 0.8))
    q = lokal(s, za, p, 8.3, -6)
    taruh("p_bin", *q, 0)


def t_bermain(s, za, p):
    taruh("isian_bermain", s, za, p, w=KAIN[int(rng.integers(5))], kol_=None)
    for x, z in ((-1.3, 0.0),):
        q = lokal(s, za, p, x, z)
        KOL.append((q[0] % KEL, q[1], 0.75, 0.75, 1.5))
    for x, z, a in ((-4.8, 0, math.pi / 2), (4.9, 0, -math.pi / 2), (0, -3.9, math.pi)):
        q = lokal(s, za, p, x, z)
        taruh("p_bench", *q, p + a, kol_=(0.9, 0.3, 0.8) if False else None)
    q = lokal(s, za, p, 4.6, 3.4)
    taruh("isian_meja_piknik", *q, p, kol_=(0.9, 0.8, 0.75))
    for x, z in ((-5.6, -4.4), (5.6, -4.4), (-5.6, 4.6)):
        q = lokal(0, 0, p, x, z)
        pohon(s, za, *q)
    tepi_semak(s, za, *((7, 6) if abs(math.cos(p)) > 0.5 else (6, 7)), {0, 1, 2, 3})


def t_parkir(s, za, p):
    WM = [(0.58, 0.58, 0.56), (0.03, 0.03, 0.035), (0.30, 0.31, 0.32), (0.05, 0.09, 0.20), (0.30, 0.02, 0.02), (0.10, 0.12, 0.09), (0.55, 0.52, 0.44)]
    for i in range(6):
        x = -6.5 + 2.6 * i
        for z, a in ((-5.7, math.pi), (5.7, 0.0)):
            q = lokal(s, za, p, x, z)
            taruh("isian_parkir", *q, p + a)
            if rng.random() < 0.62:
                nm = ["p_r22carP", "p_r24carP1", "p_r24carP2", "p_r24carP3", "p_r24carP4"][int(rng.choice(5, p=[0.34, 0.22, 0.24, 0.08, 0.12]))]
                taruh(nm, *lokal(s, za, p, x, z * 0.97), p + a + (math.pi if rng.random() < 0.4 else 0), w=WM[int(rng.integers(7))], kol_=(0.95, 2.2, 1.5))
        q = lokal(s, za, p, x, 0)
        taruh("isian_aspal", *q, p)
    for x in (-8.6, 8.6):
        for z in (-6.5, 6.5):
            q = lokal(0, 0, p, x, z)
            pohon(s, za, *q)


def t_kebun(s, za, p):
    for i in range(3):
        for j in range(2):
            q = lokal(s, za, p, -4.0 + 3.4 * i, -2.6 + 3.0 * j)
            taruh("isian_kebun", *q, p, kol_=(1.2, 0.6, 0.4))
    taruh("isian_gudang_kebun", *lokal(s, za, p, -3.9, 4.2), p, kol_=(1.2, 1.5, 2.6))
    taruh("isian_rumah_kaca", *lokal(s, za, p, 0.2, 4.0), p, kol_=(1.2, 1.8, 2.3))
    taruh("isian_tong_hujan", *lokal(s, za, p, -1.7, 5.2), p, kol_=(1.0, 0.35, 0.9))
    taruh("isian_meja_piknik", *lokal(s, za, p, 3.9, 4.2), p, kol_=(0.9, 0.8, 0.75))
    a, b = (6.2, 6.4) if abs(math.cos(p)) > 0.5 else (6.4, 6.2)
    for i, (u, v) in enumerate((((-a, -b), (a, -b)), ((-a, b), (a, b)), ((-a, -b), (-a, b)), ((a, -b), (a, b)))):
        L = math.hypot(v[0] - u[0], v[1] - u[1])
        for k in range(5):
            if k == 2 and i == 0:
                continue
            f_ = (k + 0.5) / 5
            taruh("isian_pagar_piket", s + u[0] + (v[0] - u[0]) * f_, za + u[1] + (v[1] - u[1]) * f_, 0.0 if i < 2 else math.pi / 2, L / 12, kol_=(1.2, 0.06, 1.05))


def t_taman(s, za, p):
    pusat = rng.random()
    if pusat < 0.55:
        taruh("isian_gazebo", s, za, p, kol_=None)
    else:
        taruh("isian_patung", s, za, p, kol_=(1.2, 1.2, 1.2))
    for a in range(4):
        for q in range(2):
            d = 3.6 + 2 * q
            taruh("isian_jalur", s + d * math.sin(a * math.pi / 2), za + d * math.cos(a * math.pi / 2), a * math.pi / 2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            pohon(s, za, sx * 5.6, sz * 5.4)
            taruh("isian_bak_bunga", s + sx * 2.2, za + sz * 5.0, math.pi / 2, kol_=(0.8, 0.3, 0.8))
            taruh("p_bench", s + sx * 5.0, za + sz * 1.9, 0.0 if sz > 0 else math.pi, kol_=(0.9, 0.3, 0.8))
    taruh("p_bin", s + 1.6, za - 3.6, 0)
    tepi_semak(s, za, 7.4, 7.2, {0, 1, 2, 3})


def t_piknik(s, za, p):
    for x in (-2.2, 2.2):
        taruh("isian_meja_piknik", *lokal(s, za, p, x, 0.6), p, kol_=(0.9, 0.8, 0.75))
    taruh("p_t32grill", *lokal(s, za, p, 0, -2.2), p)
    for x, z in ((-4.0, -2.6), (4.0, 2.8)):
        pohon(s, za, *lokal(0, 0, p, x, z))


def t_kios(s, za, p):
    taruh("isian_kios", *lokal(s, za, p, 0, 1.6), p, w=KAIN[int(rng.integers(5))], kol_=(1.6, 1.2, 2.5))
    for x in (-3.2, 0, 3.2):
        for z in (-1.0, -3.0):
            taruh("isian_jalur", *lokal(s, za, p, x * 0.63, z), p)
    for x in (-1.7, 1.7):
        taruh("p_t32table", *lokal(s, za, p, x, -2.4), p)
        taruh("p_t32umbrella", *lokal(s, za, p, x, -2.4), p, w=KAIN[int(rng.integers(5))])
    taruh("isian_rak_sepeda", *lokal(s, za, p, -4.0, 1.4), p + math.pi / 2, kol_=(1.7, 0.6, 1.0))
    taruh("isian_bak_bunga", *lokal(s, za, p, 3.6, 1.4), p + math.pi / 2, kol_=(0.8, 0.3, 0.8))
    taruh("p_bin", *lokal(s, za, p, 2.3, 0.6), 0)


def t_pohon(s, za, p):
    for x, z in ((-2.2, -2), (2.3, -1.4), (0, 2.4)):
        pohon(s, za, x + rng.uniform(-0.6, 0.6), z + rng.uniform(-0.6, 0.6))
    taruh("p_bench", *lokal(s, za, p, 0, 0), p, kol_=(0.9, 0.3, 0.8))


JENIS = {"lapangan basket": (t_basket, 9.0, 9.0), "taman bermain": (t_bermain, 7.4, 6.4), "tempat parkir": (t_parkir, 8.2, 8.8), "kebun warga": (t_kebun, 6.6, 6.8), "taman kecil": (t_taman, 7.8, 7.6), "area piknik": (t_piknik, 5.0, 4.0), "kios kopi": (t_kios, 5.0, 4.4), "rumpun pohon": (t_pohon, 3.8, 3.8)}
BOBOT = {"mega": {"tempat parkir": 5, "taman kecil": 4, "lapangan basket": 2, "kios kopi": 5, "taman bermain": 2, "area piknik": 1, "rumpun pohon": 4}, "astro": {"lapangan basket": 2, "taman bermain": 4, "kebun warga": 4, "taman kecil": 2, "area piknik": 3, "kios kopi": 1, "tempat parkir": 1, "rumpun pohon": 6},
         "taman": {"area piknik": 5, "taman kecil": 1, "kios kopi": 1, "rumpun pohon": 3}}
JARAK = {"lapangan basket": 260, "taman bermain": 150, "tempat parkir": 150, "kebun warga": 170, "taman kecil": 170, "area piknik": 90, "kios kopi": 170, "rumpun pohon": 30}
LETAK = {k: [] for k in JENIS}
TERPAKAI = {k: np.zeros((ZM // 4 + 1, W // 4 + 1), bool) for k in JENIS}
def lapang(setengah):
    """Peta titik yang bujur sangkar setengah lebar itu di sekelilingnya kosong (jumlah kumulatif)."""
    k = setengah
    q = np.pad((ISI != 0).astype(np.int32), ((k + 1, k), (k + 1, k)), "wrap").cumsum(0).cumsum(1)
    n = 2 * k
    return (q[n:n + ZM, n:n + W] - q[:ZM, n:n + W] - q[n:n + ZM, :W] + q[:ZM, :W]) == 0


muat = lapang(4)
petak = [(s, za) for za in range(120, 2640, 6) for s in range(3, 6280, 6) if muat[za, s]]
petak = [petak[i] for i in rng.permutation(len(petak))]
petak += [(float(rng.uniform(0, KEL)), float(rng.uniform(2660, 3190))) for _ in range(900)]
print("calon petak", len(petak), flush=True)
MUAT = {k: lapang(k) for k in (5, 7, 8, 9)}
for s, za in petak:
    if ISI[int(za), int(s) % W] or (3095 < s < 3190):
        continue
    nd, jn = distrik(s, za)
    if jn not in BOBOT:
        continue
    b = BOBOT[jn]
    nama = [x for x in b if min(JENIS[x][1:]) < 5 or MUAT[min(k for k in (5, 7, 8, 9) if k >= int(min(JENIS[x][1:])))][int(za), int(s) % W]]
    for nm in rng.choice(nama, size=len(nama), replace=False, p=np.array([b[x] for x in nama], float) / sum(b[x] for x in nama)):
        fn, hs, hz = JENIS[nm]
        if nm == "rumpun pohon" and jn == "taman" and rng.random() < 0.6:
            continue
        if TERPAKAI[nm][int(za) // 4, int(s % KEL) // 4]:
            continue
        p = float(rng.integers(4)) * math.pi / 2
        a, c = (hs, hz) if abs(math.cos(p)) > 0.5 else (hz, hs)
        if not bebas(s, za, a + 0.8, c + 0.8):
            continue
        fn(s, za, p)
        LETAK[nm].append((s, za))
        catat(nm, s, za)
        r = int(JARAK[nm] * (1.8 if jn == "taman" else 1.0) / 4)
        y, x = int(za) // 4, int(s % KEL) // 4
        TERPAKAI[nm][max(y - r, 0):y + r + 1, np.arange(x - r, x + r + 1) % TERPAKAI[nm].shape[1]] = True
        if nm != "rumpun pohon":
            jalur_ke_jalan(s, za, a, c)
        kotak(s, za, a + 0.6, c + 0.6, 8)
        break

# ---- 3. sabuk spaceport (za 40 sampai 150): peti kemas dan lampu di pelataran ----
WK = [(0.35, 0.05, 0.03), (0.03, 0.12, 0.28), (0.28, 0.29, 0.29), (0.42, 0.22, 0.04), (0.04, 0.18, 0.12), (0.55, 0.53, 0.48)]
for _ in range(900):
    s, za = float(rng.uniform(0, KEL)), float(rng.uniform(92, 146))
    if 3095 < s < 3190 or (s < 170 or s > KEL - 60):
        continue
    if bebas(s, za, 8, 4.5, 1 | 4 | 8 | 16) and KERAS[int(za), int(s) % W] and not any(abs(s - a) < 46 for a, c in LETAK.setdefault("peti kemas", [])):
        for i in range(int(rng.integers(3, 6))):
            for lt in range(2 if rng.random() < 0.55 else 1):
                HASIL.setdefault("isian_kontainer" if lt == 0 else "isian_kontainer_atas", []).append(((s - 6 + 2.62 * i) % KEL, za, math.pi if rng.random() < 0.5 else 0.0, 1.0, *WK[int(rng.integers(6))], rng.random()))
            KOL.append(((s - 6 + 2.62 * i) % KEL, za, 1.22, 3.03, 2.6))
        kotak(s, za, 9, 4.5, 8)
        LETAK["peti kemas"].append((s, za))
        catat("tumpukan peti kemas", s, za)

# ---- lapangan sekolah (lintasan 52 x 34 m di belakang gedung, sipil.gd) harus kosong: isian yang jatuh di dalamnya dibuang di akhir
# supaya urutan angka acak dan semua isian lain tetap sama ----
_g = instans("gedung_flat.b" if "gedung_flat.b" in H["blok"] else "gedung_flat", 20)
SEKOLAH = [(float(s), float(za) + 29.0) for g, s, za, w, t, d in zip(_g[0][:, 16], *_g[1:]) if round(float(g)) == 8 and abs(t - 8) < 0.05 and abs(d - 16) < 0.05 and 25 < w < 46.5]
def di_lapangan(s, za, m=0.0):
    return any(abs((s - a + KEL / 2) % KEL - KEL / 2) < 27.5 + m and abs(za - c) < 19 + m for a, c in SEKOLAH)
_n0 = sum(map(len, HASIL.values())), len(KOL), len(POHON)
HASIL = {k: [x for x in v if not di_lapangan(x[0], x[1])] for k, v in HASIL.items()}
KOL = [x for x in KOL if not di_lapangan(x[0], x[1])]
POHON = [x for x in POHON if not di_lapangan(x[0], x[1], 3.0)]
print("lapangan sekolah", len(SEKOLAH), "| dibuang", _n0[0] - sum(map(len, HASIL.values())), "benda,", _n0[1] - len(KOL), "kotak,", _n0[2] - len(POHON), "pohon")

# ---- tulis ----
JP = {"kecil": ["maple", "bunga", "birch", "ash", "honeylocust"], "besar": ["oak", "maple", "elm", "basswood", "beech", "honeylocust", "ash"]}
ph = np.array([(s % KEL, za, 0 if j == "kecil" else 1, rng.random()) for s, za, j in POHON], np.float32)
kepala, isi, o = {"jenis": {}, "tanah": [W, ZM]}, [], 0
for nm in sorted(HASIL):
    a = np.array(HASIL[nm], np.float32)
    kepala["jenis"][nm] = [o, len(a)]
    isi.append(a.ravel())
    o += a.size
for nm, a in (("kolisi", np.array(KOL, np.float32)), ("pohon", ph)):
    kepala[nm] = [o, len(a)]
    isi.append(a.ravel())
    o += a.size
kj = json.dumps(kepala).encode()
kj += b" " * (-len(kj) % 4)
with gzip.GzipFile(sys.argv[2], "wb", 9, mtime=0) as g:
    g.write(struct.pack("<I", len(kj)) + kj + np.concatenate(isi).tobytes() + TANAH.tobytes())
print("halaman rumah", halaman, "| benda", {k: len(v) for k, v in HASIL.items()}, "| kolisi", len(KOL), "| pohon", len(ph))
print({k: len(v) for k, v in LETAK.items()})
if len(sys.argv) > 3:
    with open(sys.argv[3], "w") as m:
        m.write("# Isian kota: yang ditambahkan di luar versi web\n\nDibuat `game/ekspor/isian.py` (angka acak tetap, jadi hasilnya selalu sama). Semua hanya tambahan: tidak ada bangunan, jalan, pohon, atau perabot versi web yang dipindah atau dibuang. Matikan dengan menghapus `game/godot/data/isian.bin`.\n\n")
        m.write(f"- Halaman belakang yang diisi: {halaman} rumah (pagar kayu, piket, atau semak; kebun, gudang kecil, jemuran, meja, tong hujan, rumah kaca, ayunan, trampolin)\n- Pohon tambahan: {len(ph)}\n\n")
        m.write("| Benda | Jumlah |\n| --- | --- |\n" + "".join(f"| {k} | {len(v)} |\n" for k, v in sorted(HASIL.items())) + "\n")
        for d in sorted(CATAT):
            m.write(f"## {d}\n\n| Yang ditambah | Jumlah | Letak (s, za) dalam meter |\n| --- | --- | --- |\n")
            for apa in sorted(CATAT[d]):
                l = CATAT[d][apa]
                m.write(f"| {apa} | {len(l)} | {'; '.join('%d, %d' % x for x in sorted(l)) if apa != 'rumpun pohon' else 'tersebar'} |\n")
            m.write("\n")
