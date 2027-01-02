"""Isi gedung (kantor, menara, kawasan cyberpunk dan modern) sebagai petak 6 x 6 m yang saling menyambung: lobi setinggi 4,1 m dan lantai kantor setinggi 2,8 m.
gedung_dalam.gd menyusun petaknya sesuai denah tiap gedung, jadi gedung berukuran apa pun mendapat ruangan sungguhan.

python gedung_dalam.py panggang [tema.petak,...]   lalu: python gedung_dalam.py kemas folder_aset
python gedung_dalam.py foto keluar.png tema.petak x,y,z,sx,sy,sz,lensa

Kerangka petak: x -3..3, y ke atas, z 0..6 (0 = sisi depan). Cahaya lampu dipanggang Cycles di tiap titik, dengan petak tetangga yang berlampu sama di sekelilingnya supaya sambungannya rata."""
import contextlib
import gzip
import json
import math
import os
import sys

import bpy
import numpy as np

import toko_nyata as T

ASET = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/kota"))
L = 6.0
T.W = T.D = L
c3 = T.c3


def g(no):
    return (no % 8 * 2, no // 8 * 2, no % 8 * 2 + 2, no // 8 * 2 + 2)


def bagian(no, u0, v0, u1, v1):
    x, y, _, _ = g(no)
    return (x + 2 * u0, y + 2 * v0, x + 2 * u1, y + 2 * v1)


PUTIH = g(63)
MARMER, MARMER_G, TERASO, WALNUT, OAK, BILAH, KARPET, KARPET_T = (g(i) for i in range(8))
PLESTER, BETON, LOGAM, LOGAM_G, PLAFON, PLAFON_K, KAIN, KULIT = (g(i) for i in range(8, 16))
BATA, LUMUT, KISI, PANEL_C, PIPA, POSTER_C = (g(i) for i in range(34, 40))
KUNINGAN, BETON_G, UBIN, KAIN2, HITAM = g(58), g(59), g(60), g(61), g(62)
LAYAR = [bagian(i, 0, 0, 1, 0.62) for i in range(16, 24)]

# tema: bahan dan warna; nyala = warna lampu, garis = warna lampu hias
TEMA = {
    "klasik": dict(lobi=(MARMER, 1.5, (255, 250, 240), 0.55), kantor=(KARPET, 1.0, (255, 255, 255), 0.0), inti=(WALNUT, 1.5, (255, 255, 255)), inti2=(MARMER_G, 1.5, (255, 255, 255)), logam=(KUNINGAN, (255, 246, 226)), logam_g=(LOGAM_G, (210, 200, 190)),
                   kayu=(WALNUT, (255, 250, 244)), meja=(OAK, (236, 214, 184)), kain=[(112, 46, 40), (52, 74, 66), (168, 130, 88), (58, 66, 88)], kursi=(58, 60, 66), plafon=(PLESTER, 1.5, (250, 246, 238)), plafon_k=(PLAFON, 0.6, (255, 255, 255)),
                   lampu=(255, 222, 176), garis=(255, 214, 150), kuat=1.0, layar=[2, 1, 3, 7, 0], lukis=[24, 25, 26, 27], permadani=40, dinding=(PLESTER, 1.5, (236, 228, 212)), pot=(214, 206, 192)),
    "modern": dict(lobi=(TERASO, 1.5, (255, 255, 255), 0.60), kantor=(OAK, 1.5, (255, 250, 242), 0.25), inti=(BILAH, 1.5, (255, 255, 255)), inti2=(LUMUT, 1.5, (255, 255, 255)), logam=(LOGAM, (246, 248, 250)), logam_g=(LOGAM, (150, 154, 160)),
                   kayu=(OAK, (255, 250, 240)), meja=(PLESTER, (252, 250, 246)), kain=[(206, 200, 188), (84, 132, 126), (226, 158, 92), (120, 140, 168)], kursi=(216, 218, 220), plafon=(PLAFON_K, 1.5, (255, 255, 255)), plafon_k=(PLAFON_K, 1.5, (255, 252, 246)),
                   lampu=(255, 246, 232), garis=(200, 240, 255), kuat=1.12, layar=[1, 5, 3, 7, 4], lukis=[26, 24, 26, 24], permadani=41, dinding=(PLESTER, 1.5, (250, 249, 245)), pot=(236, 236, 232)),
    "cyber": dict(lobi=(BETON_G, 1.5, (236, 240, 250), 0.85), kantor=(HITAM, 1.5, (190, 196, 214), 0.45), inti=(PANEL_C, 1.5, (420, 424, 440)), inti2=(PIPA, 1.5, (350, 350, 360)), logam=(LOGAM_G, (330, 334, 346)), logam_g=(LOGAM_G, (230, 236, 250)),
                  kayu=(LOGAM_G, (200, 206, 220)), meja=(HITAM, (200, 206, 220)), kain=[(66, 70, 96), (190, 40, 96), (26, 92, 112), (92, 60, 130)], kursi=(60, 64, 80), plafon=(PIPA, 3.0, (300, 306, 330)), plafon_k=(KISI, 1.5, (190, 196, 214)),
                  lampu=(190, 218, 255), garis=(70, 236, 250), garis2=(255, 66, 168), kuat=1.5, layar=[6, 0, 6, 5, 6], lukis=[39, 39, 39, 39], permadani=41, dinding=(BETON_G, 1.5, (330, 336, 352)), pot=(96, 102, 120)),
}
LOBI = ["l_masuk", "l_meja", "l_sofa", "l_taman", "l_kafe", "l_inti", "l_tiang", "l_pamer"]
PINTU = ["p_kusen", "p_kiri", "p_kanan"]
KANTOR = ["k_kerja", "k_gambar", "k_rapat", "k_santai", "k_pantri", "k_pimpin", "k_inti", "k_lab"]


def benda(f):
    """Perabot utuh: di gedung yang selnya lebih lebar atau sempit dari 6 m ia digeser, tidak ditarik (gedung.gdshader)."""
    def g_(s, *a, **k):
        if s.kel is not None:
            return f(s, *a, **k)
        with s.satu():
            return f(s, *a, **k)
    return g_


class Petak(T.Ruang):
    def __init__(s, tema, H, bibit):
        T.H = H
        super().__init__(bibit, L)
        s.t, s.H = TEMA[tema], H
        s.nama = tema
        s.kilap, s.ke_kilap = [], 0.0
        s.kaca, s.ke_kaca = [], False
        s.orang = []                                            # tempat orang: [sikap, x, z, arah derajat]
        s.lunak, s.ke_lunak = [], False                         # kursi tidak menahan langkah
        s.gr, s.kel, s.nk, s.ok = [], None, 0, {}               # kelompok benda tiap segi; None = ikut ditarik selebar sel

    @contextlib.contextmanager
    def satu(s, lebar=1.0):
        n0, s.kel, m0 = len(s.orang), s.nk, len(s.P)
        s.nk += 1
        yield
        if lebar != 1.0:
            for i in range(m0, len(s.P)):
                s.P[i] = [np.array(p) * [lebar, 1, 1] for p in s.P[i]]
        for i in range(n0, len(s.orang)):
            s.ok[i] = s.kel
        s.kel = None

    # ---------- bentuk dasar ----------
    def segi(s, p, tx=PUTIH, c=(255, 255, 255), nyala=0.0, uv=None, bagi=0.0):
        n = len(s.P)
        super().segi(p, tx, c, nyala, uv, bagi)
        s.kilap += [s.ke_kilap] * (len(s.P) - n)
        s.kaca += [s.ke_kaca] * (len(s.P) - n)
        s.lunak += [s.ke_lunak] * (len(s.P) - n)
        s.gr += [-1 if s.kel is None else s.kel] * (len(s.P) - n)

    def dua(s, p, *a, **k):
        s.segi(p, *a, **k)
        s.segi([p[1], p[0], p[3], p[2]], *a, **k)

    def kotak(s, x0, x1, y0, y1, z0, z1, c=(255, 255, 255), tx=PUTIH, muka=None, sisi="fpkbt", nyala=0.0, bagi=0.0, ukur=0.0):
        """f depan (z0), p punggung (z1), k kiri, b kanan, t atas, u bawah; muka = gambar khusus sisi depan; ukur = satu gambar tiap sekian meter."""
        for q in sisi:
            p = {"f": [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], "p": [(x1, y0, z1), (x0, y0, z1), (x0, y1, z1), (x1, y1, z1)], "k": [(x0, y0, z1), (x0, y0, z0), (x0, y1, z0), (x0, y1, z1)],
                 "b": [(x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0)], "t": [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], "u": [(x0, y0, z1), (x1, y0, z1), (x1, y0, z0), (x0, y0, z0)]}[q]
            if q == "f" and muka:
                s.segi(p, muka, (255, 255, 255), nyala, bagi=bagi)
            elif ukur:
                s.ubin(p, tx, ukur, c, bagi or 0.5)
            else:
                s.segi(p, tx, c, nyala, bagi=bagi)

    def ubin(s, p, tx, ukur, c=(255, 255, 255), bagi=0.375):
        p = np.asarray(p, float)
        lu, lv = np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0])
        nu, nv = int(math.ceil(lu / ukur - 1e-6)), int(math.ceil(lv / ukur - 1e-6))
        f = lambda a, b: (p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[3] * (1 - a) + p[2] * a) * b
        for i in range(nu):
            for j in range(nv):
                a0, a1, b0, b1 = i * ukur / lu, min((i + 1) * ukur / lu, 1), j * ukur / lv, min((j + 1) * ukur / lv, 1)
                ku, kv = (a1 - a0) * lu / ukur, (b1 - b0) * lv / ukur
                s.segi([f(a0, b0), f(a1, b0), f(a1, b1), f(a0, b1)], tx, c, uv=np.array([(0, kv), (ku, kv), (ku, 0), (0, 0)]), bagi=bagi)

    def bubut(s, x, z, prof, c=(255, 255, 255), n=12, tx=PUTIH, nyala=0.0, warna=None, **_):
        s.ke_halus = True
        atas = len(prof) > 2 and prof[-1][0] < 0.01 and prof[-2][0] > 0.2 and abs(prof[-1][1] - prof[-2][1]) < 0.01 and tx != PUTIH
        super().bubut(x, z, prof[:-1] if atas else prof, c, n, tx, nyala, True, warna)
        s.ke_halus = False
        if atas:                                                 # daun meja bundar: seratnya lurus, bukan melilit
            r, y = prof[-2]
            e = 1 / (2 * max(r, 0.38))
            for i in range(0, n, 2):
                a = [i * 2 * math.pi / n, (i + 1) * 2 * math.pi / n, (i + 2) * 2 * math.pi / n]
                q = [(0.0, 0.0)] + [(r * math.sin(b), -r * math.cos(b)) for b in a]
                s.segi([(x + u, y, z + v) for u, v in q], tx, c, nyala, uv=np.array([(0.5 + u * e, 0.5 + v * e) for u, v in q]))

    @benda
    def bantal(s, x0, x1, y0, y1, z0, z1, r, c, tx=KAIN, miring=0.0, n=3, tekan=0.0):
        """Kotak bersudut membulat (jok, bantal, badan mesin); miring = putaran derajat pada sumbu x di tengahnya; tekan = jok cekung."""
        a, b = np.array([x0, y0, z0]), np.array([x1, y1, z1])
        m, e = (a + b) / 2, (b - a) / 2
        r = min(r, *(e * 0.98))
        q = np.array([-1.0, *np.sin(np.linspace(-0.9, 0.9, max(n - 1, 2)) * math.pi / 2)[1:-1], 1.0]) if n > 2 else np.array([-1.0, 1.0])
        t = np.concatenate([[-1.0], np.linspace(-1, 1, n)[0:1] + 0.001, np.linspace(-1, 1, n)[1:-1], np.linspace(-1, 1, n)[-1:] - 0.001, [1.0]])
        k = [-1.0, -0.42, 0.42, 1.0]
        s.ke_halus = True
        ca, sa = math.cos(math.radians(miring)), math.sin(math.radians(miring))
        for ax in range(3):
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for sg in (-1, 1):
                def ttk(i, j):
                    d = np.zeros(3)
                    d[ax], d[u], d[v] = sg, i, j
                    # bagian dalam datar, tepinya membulat: arah bulat hanya dari bagian yang melewati r
                    w = d * e
                    dalam = np.clip(w, -(e - r), e - r)
                    # i, j = +-1 diletakkan di lengkung 45 derajat
                    l = w - dalam
                    ln = np.linalg.norm(l)
                    p = dalam + (l / ln * r if ln > 1e-9 else 0)
                    if tekan and p[1] > 0:
                        p[1] -= tekan * (1 - (p[0] / e[0]) ** 2) * (1 - (p[2] / e[2]) ** 2)
                    return m + np.array([p[0], p[1] * ca - p[2] * sa, p[1] * sa + p[2] * ca])
                ke = lambda x, en: np.sign(x) * (1 - r / en) if abs(abs(x) - 0.42) < 1e-6 and r / en < 0.58 else x
                for i in range(3):
                    for j in range(3):
                        i0, i1, j0, j1 = ke(k[i], e[u]), ke(k[i + 1], e[u]), ke(k[j], e[v]), ke(k[j + 1], e[v])
                        p = [ttk(i0, j0), ttk(i1, j0), ttk(i1, j1), ttk(i0, j1)]
                        t_ = [(i0, j0), (i1, j0), (i1, j1), (i0, j1)]
                        if sg > 0:                             # arah putar segi: dilihat dari luar berlawanan jarum jam menurut kerangka (x, y, z ke dalam)
                            p, t_ = [p[1], p[0], p[3], p[2]], [t_[1], t_[0], t_[3], t_[2]]
                        s.segi(p, tx, c, uv=np.array([((a_ + 1) / 2, (1 - b_) / 2) for a_, b_ in t_]))
        s.ke_halus = False

    # ---------- ruangan ----------
    def kulit(s, lantai, plafon):
        tx, uk, c, kl = lantai
        s.ke_kilap = kl
        s.ubin([(-3, 0, 0), (3, 0, 0), (3, 0, 6), (-3, 0, 6)], tx, uk, c, 0.3 if uk == 1.5 else 0.34)
        s.ke_kilap = 0.0
        tx, uk, c = plafon
        s.ubin([(-3, s.H, 6), (3, s.H, 6), (3, s.H, 0), (-3, s.H, 0)], tx, uk, c, 0.75)

    def lampu_plafon(s, watt=64):
        """Empat lampu tiap petak, letaknya sama di semua petak (shader lantai memakai letak yang sama untuk pantulannya)."""
        c = s.t["lampu"]
        for x, z in ((-1.5, 1.5), (1.5, 1.5), (-1.5, 4.5), (1.5, 4.5)):
            with s.satu():
                if s.H > 3:
                    s.kotak(x - 0.75, x + 0.75, s.H - 0.07, s.H - 0.001, z - 0.075, z + 0.075, (30, 30, 32), sisi="fpkb")
                    s.segi([(x - 0.73, s.H - 0.068, z + 0.055), (x + 0.73, s.H - 0.068, z + 0.055), (x + 0.73, s.H - 0.068, z - 0.055), (x - 0.73, s.H - 0.068, z - 0.055)], PUTIH, c, 4.0)
                else:
                    s.segi([(x - 0.60, s.H - 0.006, z + 0.15), (x + 0.60, s.H - 0.006, z + 0.15), (x + 0.60, s.H - 0.006, z - 0.15), (x - 0.60, s.H - 0.006, z - 0.15)], PUTIH, c, 2.6)
                s.sinar(x, s.H - 0.16, z, watt * s.t["kuat"], c, 0.35)
        if s.nama == "cyber":                                    # garis neon di plafon, menerus dari petak ke petak
            for x, k in ((-2.4, "garis"), (2.4, "garis2")):
                s.segi([(x - 0.03, s.H - 0.03, 6), (x + 0.03, s.H - 0.03, 6), (x + 0.03, s.H - 0.03, 0), (x - 0.03, s.H - 0.03, 0)], PUTIH, s.t[k], 3.2)
                for z in (1.0, 3.0, 5.0):
                    s.sinar(x, s.H - 0.14, z, 26 if s.H > 3 else 15, s.t[k], 0.12)

    def garis(s, x0, x1, y, z, c=None, t=0.03, kuat=3.0):
        s.kotak(x0, x1, y, y + t, z, z + 0.02, c or s.t["garis"], sisi="fpkbtu", nyala=kuat)
        for x in np.arange(x0 + 0.5, x1, 1.2):
            s.sinar(x, y, z - 0.06, 7, c or s.t["garis"], 0.06)

    # ---------- perabot ----------
    def daun(s, x, y, z, arah, naik, l, w, c):
        d = np.array([math.sin(arah) * math.cos(naik), math.sin(naik), math.cos(arah) * math.cos(naik)])
        k = np.array([math.cos(arah), 0, -math.sin(arah)]) * w / 2
        o = np.array([x, y, z])
        m, u = o + d * l * 0.55 + [0, l * 0.05, 0], o + d * l + [0, -l * 0.16, 0]
        s.dua([o - k * 0.15, o + k * 0.15, m + k, m - k], g(33), c)
        s.dua([m - k, m + k, u + k * 0.12, u - k * 0.12], g(33), np.array(c) * 1.08)

    def daun_lebar(s, x, y, z, arah, naik, l, w, c):
        """Daun monstera: dua belah melipat di tulang daun, melengkung turun, bercelah di tepinya."""
        d = np.array([math.sin(arah) * math.cos(naik), math.sin(naik), math.cos(arah) * math.cos(naik)])
        k = np.array([math.cos(arah), 0, -math.sin(arah)])
        u = np.cross(k, d) if np.cross(k, d)[1] > 0 else -np.cross(k, d)
        o = np.array([x, y, z])
        t = np.array([0.0, 0.16, 0.34, 0.52, 0.70, 0.86, 1.0])
        lb = np.array([0.10, 0.80, 1.0, 0.94, 0.74, 0.44, 0.02]) * w
        tg = [o + d * l * a - np.array([0, 1.0, 0]) * l * 0.42 * a * a for a in t]
        s.ke_halus = True
        for i in range(6):
            for sg in (-1, 1):
                celah = 0.0 if i in (0, 5) else 0.16                 # celah antarcuping
                a0, a1 = tg[i], tg[i + 1]
                b0 = a0 * (1 - celah) + a1 * celah + k * sg * lb[i] * (1 - 0.1 * (celah > 0)) + u * lb[i] * 0.30
                b1 = a1 + k * sg * lb[i + 1] + u * lb[i + 1] * 0.30 - np.array([0, 0.03, 0]) * l
                p = [a0, b0, b1, a1] if sg > 0 else [b0, a0, a1, b1]
                s.dua(p, g(33), np.array(c) * (1.0 + 0.10 * sg) * (0.92 + 0.03 * i))
        s.ke_halus = False

    @benda
    def pot(s, x, z, r=0.24, h=0.42, c=None, tinggi=1.1, jenis=0):
        c = c or s.t["pot"]
        s.bubut(x, z, [(r * 0.72, 0.0), (r * 0.80, 0.03), (r, h * 0.9), (r, h), (r * 0.9, h), (r * 0.86, h - 0.04), (0.001, h - 0.03)], c, 18, tx=PLESTER, warna=[c, c, c, c, c, (54, 42, 34)])
        q = s.r
        if jenis == 0:                                          # monstera: tangkai melengkung berdaun lebar
            for i in range(15):
                a, n = i * 2.4 + q.uniform(-0.3, 0.3), q.uniform(0.35, 1.1)
                t = tinggi * q.uniform(0.35, 0.95)
                px, pz, py = x + math.sin(a) * t * 0.24, z + math.cos(a) * t * 0.24, h + t * 0.72
                s.dua([(x - 0.008, h - 0.03, z), (x + 0.008, h - 0.03, z), (px + 0.006, py, pz), (px - 0.006, py, pz)], g(33), (150, 176, 96))
                s.daun_lebar(px, py, pz, a, 0.5 - n * 0.6, 0.30 * tinggi, 0.13 * tinggi, np.array([150, 190, 110]) * q.uniform(0.62, 1.05))
        elif jenis == 1:                                        # lidah mertua
            for i in range(13):
                a = i * 2.4
                b = q.uniform(0.02, r * 0.6)
                t = tinggi * q.uniform(0.55, 1.0)
                o = np.array([x + math.sin(a) * b, h - 0.03, z + math.cos(a) * b])
                k = np.array([math.cos(a + 0.6), 0, -math.sin(a + 0.6)]) * 0.045
                m, u = o + [math.sin(a) * 0.05, t * 0.6, math.cos(a) * 0.05], o + [math.sin(a) * 0.12, t, math.cos(a) * 0.12]
                s.dua([o - k * 0.7, o + k * 0.7, m + k, m - k], g(33), (130, 166, 112)), s.dua([m - k, m + k, u + k * 0.05, u - k * 0.05], g(33), (176, 196, 116))

    @benda
    def pohon(s, x, z, h0, tinggi, lebar=1.5, n=230):
        """Pohon dalam ruangan (fikus): batang bercabang dan daun satu per satu."""
        q = s.r
        uj = []
        for i in range(3):
            a = i * 2.1
            px, pz = x + 0.04 * math.sin(a), z + 0.04 * math.cos(a)
            ux, uz, uy = x + math.sin(a) * lebar * 0.22, z + math.cos(a) * lebar * 0.22, h0 + tinggi * 0.55
            for (ax, ay, az), (bx, by, bz), r0, r1 in (((px, h0, pz), (ux, uy, uz), 0.045, 0.028), ((ux, uy, uz), (ux + math.sin(a) * 0.18, h0 + tinggi * 0.86, uz + math.cos(a) * 0.18), 0.028, 0.012)):
                for j in range(5):
                    b0, b1 = j * 2 * math.pi / 5, (j + 1) * 2 * math.pi / 5
                    s.segi([(ax + r0 * math.sin(b0), ay, az - r0 * math.cos(b0)), (ax + r0 * math.sin(b1), ay, az - r0 * math.cos(b1)), (bx + r1 * math.sin(b1), by, bz - r1 * math.cos(b1)), (bx + r1 * math.sin(b0), by, bz - r1 * math.cos(b0))], WALNUT, (190, 170, 150))
            uj.append((ux, uy, uz))
        for i in range(n):
            d = q.normal(size=3)
            d /= np.linalg.norm(d)
            r = q.uniform(0.55, 1.0) ** 0.5
            p = np.array([x, h0 + tinggi * 0.72, z]) + d * r * [lebar / 2, tinggi * 0.30, lebar / 2]
            s.daun(*p, math.atan2(d[0], d[2]) + q.uniform(-0.7, 0.7), q.uniform(-0.7, 0.35), q.uniform(0.13, 0.20), q.uniform(0.06, 0.09), np.array([150, 186, 104]) * q.uniform(0.55, 1.1))

    @benda
    def kursi_kantor(s, x, z, putar=0.0, c=None):
        """putar = arah hadap (0 = menghadap +z)."""
        c = np.array(c or s.t["kursi"])
        ca, sa = math.cos(putar), math.sin(putar)
        s.ke_lunak = True
        n0 = len(s.P)
        s.bubut(0, 0, [(0.03, 0.10), (0.03, 0.40), (0.05, 0.41)], (70, 72, 76), 8, tx=LOGAM)
        for i in range(5):
            a = i * 2 * math.pi / 5
            e = np.array([math.sin(a), 0, math.cos(a)])
            k = np.array([e[2], 0, -e[0]]) * 0.02
            s.segi([e * 0.02 - k + [0, 0.12, 0], e * 0.30 - k + [0, 0.075, 0], e * 0.30 + k + [0, 0.075, 0], e * 0.02 + k + [0, 0.12, 0]], LOGAM, (120, 122, 128))
            s.kotak(e[0] * 0.28 - 0.025, e[0] * 0.28 + 0.025, 0.0, 0.055, e[2] * 0.28 - 0.025, e[2] * 0.28 + 0.025, (30, 30, 32), sisi="fpkb")
        s.bantal(-0.24, 0.24, 0.42, 0.50, -0.23, 0.23, 0.035, c, KAIN2, tekan=0.015)
        s.bantal(-0.22, 0.22, 0.58, 1.02, -0.265, -0.205, 0.03, c * 0.92, KAIN2, miring=-7)
        s.kotak(-0.03, 0.03, 0.44, 0.72, -0.285, -0.255, (70, 72, 76), LOGAM, sisi="fpkb")
        for a in (-1, 1):
            s.kotak(a * 0.27 - 0.02, a * 0.27 + 0.02, 0.66, 0.685, -0.13, 0.14, (40, 41, 44), sisi="fpkbtu"), s.kotak(a * 0.27 - 0.012, a * 0.27 + 0.012, 0.46, 0.66, -0.02, 0.02, (70, 72, 76), LOGAM, sisi="fpkb")
        for i in range(n0, len(s.P)):                            # z ke dalam: kursi dibuat menghadap +z
            s.P[i] = [np.array([p[0] * ca + p[2] * sa + x, p[1], -p[0] * sa + p[2] * ca + z]) for p in s.P[i]]
        s.ke_lunak = False
        s.orang.append(["duduk", round(x, 2), round(z, 2), round(math.degrees(putar))])

    def putar(s, n0, x, z, a):
        """Putar semua segi sejak n0 sejauh a radian di tempat, lalu pindahkan ke (x, z)."""
        ca, sa = math.cos(a), math.sin(a)
        for i in range(n0, len(s.P)):
            s.P[i] = [np.array([p[0] * ca + p[2] * sa + x, p[1], -p[0] * sa + p[2] * ca + z]) for p in s.P[i]]

    @benda
    def monitor(s, x, y, z, hadap, no, w=0.56):
        """hadap 1 = layarnya menghadap +z, -1 = menghadap -z."""
        h = w * 0.58
        n0 = len(s.P)
        s.kotak(-0.11, 0.11, 0.0, 0.012, -0.08, 0.08, (60, 62, 66), LOGAM, sisi="fpkbt"), s.kotak(-0.02, 0.02, 0.012, 0.20, 0.03, 0.05, (60, 62, 66), LOGAM, sisi="fpkb")
        s.kotak(-w / 2, w / 2, 0.13, 0.13 + h, 0.0, 0.03, (26, 27, 30), sisi="fpkbtu")
        s.segi([(-w / 2 + 0.012, 0.142, -0.002), (w / 2 - 0.012, 0.142, -0.002), (w / 2 - 0.012, 0.118 + h, -0.002), (-w / 2 + 0.012, 0.118 + h, -0.002)], LAYAR[no], (255, 255, 255), 1.5)
        s.putar(n0, x, z, 0 if hadap < 0 else math.pi)
        for i in range(n0, len(s.P)):
            s.P[i] = [p + [0, y, 0] for p in s.P[i]]

    @benda
    def alat_tulis(s, x, y, z, hadap):
        """Papan ketik, tetikus, cangkir, kertas di depan orang yang duduk menghadap -hadap."""
        q = s.r
        s.kotak(x - 0.20, x + 0.20, y, y + 0.018, z - 0.065, z + 0.065, (210, 212, 216), sisi="fpkb"), s.segi([(x - 0.20, y + 0.018, z - 0.065), (x + 0.20, y + 0.018, z - 0.065), (x + 0.20, y + 0.018, z + 0.065), (x - 0.20, y + 0.018, z + 0.065)], g(32))
        s.bantal(x + 0.25, x + 0.31, y, y + 0.03, z - 0.05, z + 0.05, 0.02, (60, 62, 66), PUTIH)
        if q.random() < 0.75:
            a, b = x - 0.34 + q.uniform(-0.04, 0.04), z - hadap * 0.16
            c = [(214, 90, 60), (240, 238, 230), (60, 110, 130), (230, 180, 70)][int(q.integers(4))]
            s.bubut(a, b, [(0.030, y), (0.038, y + 0.09), (0.034, y + 0.09), (0.030, y + 0.07), (0.001, y + 0.07)], c, 12, warna=[c, c, c, (60, 38, 26)])
        if q.random() < 0.7:
            a, b = x + 0.48, z + q.uniform(-0.05, 0.05)
            for i in range(int(q.integers(2, 7))):
                e = q.uniform(-0.01, 0.01)
                s.kotak(a - 0.105 + e, a + 0.105 + e, y + i * 0.004, y + i * 0.004 + 0.004, b - 0.148, b + 0.148, (248, 246, 240), sisi="fpkbt")
            s.segi([(a - 0.10, y + 0.0295, b - 0.14), (a + 0.10, y + 0.0295, b - 0.14), (a + 0.10, y + 0.0295, b + 0.14), (a - 0.10, y + 0.0295, b + 0.14)], g(56) if q.random() < 0.5 else bagian(18, 0, 0, 1, 1))

    @benda
    def meja_kerja(s, x, z, hadap, w=1.5, d=0.75, h=0.74, layar=1):
        """Meja dengan orang duduk di sisi hadap (1 = duduk di +z, menghadap -z)."""
        q = s.r
        tx, c = s.t["meja"]
        s.kotak(x - w / 2, x + w / 2, h - 0.03, h, z - d / 2, z + d / 2, c, tx, sisi="fpkbtu", bagi=0.5)
        for a in (-1, 1):
            e = x + a * (w / 2 - 0.05)
            s.kotak(e - 0.02, e + 0.02, 0.0, h - 0.03, z - d / 2 + 0.04, z - d / 2 + 0.08, s.t["logam_g"][1], s.t["logam_g"][0], sisi="fpkb"), s.kotak(e - 0.02, e + 0.02, 0.0, h - 0.03, z + d / 2 - 0.08, z + d / 2 - 0.04, s.t["logam_g"][1], s.t["logam_g"][0], sisi="fpkb")
            s.kotak(e - 0.02, e + 0.02, 0.0, 0.03, z - d / 2 + 0.04, z + d / 2 - 0.04, s.t["logam_g"][1], s.t["logam_g"][0], sisi="kbt")
        s.kotak(x + w / 2 - 0.48, x + w / 2 - 0.10, 0.04, 0.60, z - 0.28, z + 0.28, np.array(s.t["logam_g"][1]) * 1.1, s.t["logam_g"][0], sisi="fpkb")
        for i in range(3):
            yy = 0.08 + i * 0.175
            s.kotak(x + w / 2 - 0.34, x + w / 2 - 0.24, yy + 0.12, yy + 0.135, z + hadap * 0.28 - 0.012, z + hadap * 0.28 + 0.012, (220, 222, 226), sisi="fpkbt")
        L_ = s.t["layar"]
        if layar == 2:
            s.monitor(x - 0.31, h, z - hadap * 0.20, hadap, L_[int(q.integers(len(L_)))]), s.monitor(x + 0.29, h, z - hadap * 0.20, hadap, L_[int(q.integers(len(L_)))])
        else:
            s.monitor(x, h, z - hadap * 0.20, hadap, L_[int(q.integers(len(L_)))], 0.68)
        s.alat_tulis(x, h, z + hadap * 0.14, hadap)
        s.kursi_kantor(x + q.uniform(-0.08, 0.08), z + hadap * (d / 2 + 0.26), (math.pi if hadap > 0 else 0) + q.uniform(-0.25, 0.25))

    @benda
    def sofa(s, x, z, w, putar, c, n=3, kaki=True):
        """Sofa n dudukan, punggung di -z kerangkanya, diputar di tempat."""
        n0 = len(s.P)
        c = np.array(c)
        h = w / 2
        for a in (-1, 1):
            s.bantal(a * h - 0.17 if a > 0 else -h, a * h if a > 0 else -h + 0.17, 0.12, 0.62, -0.42, 0.42, 0.06, c * 0.95)
            for b in (-0.34, 0.34):
                s.bubut(a * (h - 0.10), b, [(0.016, 0.0), (0.022, 0.13)], s.t["logam"][1], 8, tx=s.t["logam"][0])
        s.bantal(-h + 0.05, h - 0.05, 0.11, 0.30, -0.42, 0.40, 0.04, c * 0.88)
        s.bantal(-h + 0.05, h - 0.05, 0.28, 0.80, -0.45, -0.25, 0.07, c * 0.95)
        b = (w - 0.34) / n
        for i in range(n):
            e = -h + 0.17 + i * b
            s.bantal(e + 0.006, e + b - 0.006, 0.28, 0.45, -0.26, 0.42, 0.055, c, tekan=0.018)
            s.bantal(e + 0.01, e + b - 0.01, 0.43, 0.82, -0.30, -0.12, 0.07, c * 1.02, miring=-11)
        for i in range(1 if n < 3 else 2):
            e = (-1, 1)[i] * (h - 0.38)
            s.bantal(e - 0.20, e + 0.20, 0.44, 0.80, -0.14, -0.02, 0.055, s.t["kain"][(i + 2) % 4], KAIN2, miring=-16)
        s.putar(n0, x, z, putar)
        for i in range(n):
            e = -h + 0.17 + (i + 0.5) * b
            s.orang.append(["sofa", round(x + e * math.cos(putar) + 0.08 * math.sin(putar), 2), round(z - e * math.sin(putar) + 0.08 * math.cos(putar), 2), round(math.degrees(putar))])

    @benda
    def meja_kopi(s, x, z, r=0.42, h=0.36):
        tx, c = s.t["kayu"]
        s.ke_kilap = 0.25
        s.bubut(x, z, [(r, h - 0.03), (r + 0.01, h - 0.015), (r, h), (0.001, h + 0.0005)], c, 24, tx=tx)
        s.ke_kilap = 0.0
        for i in range(3):
            a = i * 2.1
            s.bubut(x + math.sin(a) * r * 0.7, z + math.cos(a) * r * 0.7, [(0.014, 0.0), (0.018, h - 0.03)], s.t["logam"][1], 8, tx=s.t["logam"][0])
        for i in range(3):
            s.kotak(x - 0.20 + i * 0.01, x + 0.02 + i * 0.01, h + i * 0.012, h + i * 0.012 + 0.011, z - 0.14, z + 0.14, [(200, 80, 60), (240, 236, 226), (60, 90, 110)][i], g(24 + i) if i == 2 else PUTIH, sisi="fpkbt")
        s.bubut(x + 0.2, z + 0.06, [(0.05, h), (0.075, h + 0.10), (0.03, h + 0.17), (0.034, h + 0.20)], (232, 226, 214), 14, tx=PLESTER)

    @benda
    def permadani(s, x0, x1, z0, z1):
        s.segi([(x0, 0.012, z0), (x1, 0.012, z0), (x1, 0.012, z1), (x0, 0.012, z1)], g(s.t["permadani"]), (255, 255, 255), bagi=0.45)
        s.kotak(x0, x1, 0, 0.012, z0, z1, (120, 110, 100), sisi="fpkb")

    @benda
    def lampu_berdiri(s, x, z):
        s.bubut(x, z, [(0.15, 0.0), (0.15, 0.02), (0.012, 0.03), (0.012, 1.42)], s.t["logam"][1], 14, tx=s.t["logam"][0])
        s.bubut(x, z, [(0.21, 1.38), (0.15, 1.70)], (255, 232, 196), 18, tx=KAIN, nyala=1.5), s.bubut(x, z, [(0.15, 1.70), (0.21, 1.38)], (255, 236, 204), 18, nyala=2.0)
        s.sinar(x, 1.5, z, 16, (255, 214, 160), 0.1)

    @benda
    def tiang(s, x, z, r=0.30):
        tx, uk, c = s.t["inti2"] if s.nama != "modern" else (PLESTER, 1.5, (250, 249, 245))
        s.bubut(x, z, [(r, 0.0), (r, s.H)] if s.nama == "cyber" else [(r + 0.05, 0.0), (r + 0.05, 0.12), (r, 0.14), (r, s.H * 0.5), (r, s.H)], c, 24, tx=tx if s.nama != "klasik" else MARMER)
        if s.nama == "cyber":
            for y in (0.9, 2.9):
                s.bubut(x, z, [(r + 0.012, y), (r + 0.012, y + 0.04)], s.t["garis" if y < 1 else "garis2"], 24, nyala=3.5)
                s.sinar(x, y, z - r - 0.1, 8, s.t["garis" if y < 1 else "garis2"], 0.05)
        else:
            s.bubut(x, z, [(r + 0.02, s.H - 0.30), (r + 0.02, s.H - 0.24)], s.t["garis"], 24, nyala=2.6)

    def kaca_sekat(s, x0, z0, x1, z1, y1=None, pintu=None):
        """Dinding kaca berbingkai dari (x0, z0) ke (x1, z1); pintu = (a, b) bagian yang terbuka."""
        y1 = y1 or s.H
        p, q = np.array([x0, z0]), np.array([x1, z1])
        pj = np.linalg.norm(q - p)
        d = (q - p) / pj
        n = np.array([-d[1], d[0]]) * 0.022
        ruas = [(0, pj)] if pintu is None else [r for r in ((0, pintu[0]), (pintu[1], pj)) if r[1] - r[0] > 0.02]
        c, tx = s.t["logam_g"][1], s.t["logam_g"][0]

        def batang(a, b, y0, y2):
            e0, e1 = p + d * a, p + d * b
            for (u0, u1) in ((e0 - n, e1 - n), (e1 + n, e0 + n), (e1 - n, e1 + n), (e0 + n, e0 - n)):
                s.segi([(u0[0], y0, u0[1]), (u1[0], y0, u1[1]), (u1[0], y2, u1[1]), (u0[0], y2, u0[1])], tx, c)
            s.segi([(*(e0 - n)[:1], y2, (e0 - n)[1]), ((e1 - n)[0], y2, (e1 - n)[1]), ((e1 + n)[0], y2, (e1 + n)[1]), ((e0 + n)[0], y2, (e0 + n)[1])], tx, c)
        for a, b in ruas:
            m = max(1, int(round((b - a) / 1.3)))
            batang(a, b, 0.0, 0.06), batang(a, b, y1 - 0.05, y1)
            for i in range(m + 1):
                e = a + (b - a) * i / m
                batang(max(a, e - 0.02), min(b, e + 0.02), 0.06, y1 - 0.05)
            s.ke_kaca = True
            e0, e1 = p + d * a, p + d * b
            s.dua([(e0[0], 0.06, e0[1]), (e1[0], 0.06, e1[1]), (e1[0], y1 - 0.05, e1[1]), (e0[0], y1 - 0.05, e0[1])], PUTIH, (200, 222, 226))
            s.ke_kaca = False
            s.segi([(e0[0] - n[0], 1.05, e0[1] - n[1]), (e1[0] - n[0], 1.05, e1[1] - n[1]), (e1[0] - n[0], 1.13, e1[1] - n[1]), (e0[0] - n[0], 1.13, e0[1] - n[1])], PUTIH, (226, 232, 234))
        if pintu:
            batang(pintu[0], pintu[1], 2.12, 2.17)
            s.ke_kaca = True
            e0, e1 = p + d * pintu[0], p + d * pintu[1]
            s.dua([(e0[0], 2.17, e0[1]), (e1[0], 2.17, e1[1]), (e1[0], y1 - 0.05, e1[1]), (e0[0], y1 - 0.05, e0[1])], PUTIH, (200, 222, 226))
            s.ke_kaca = False

    def dinding(s, x0, x1, z0, z1, tx, sisi="fpkb", y1=None):
        s.kotak(x0, x1, 0.0, y1 or s.H, z0, z1, tx[2], tx[0], sisi=sisi, ukur=tx[1], bagi=0.5)

    @benda
    def bingkai(s, x0, x1, y0, y1, z, no, hadap=-1, c=None, nyala=0.0):
        """Gambar berbingkai di dinding, muka ke -z (hadap -1) atau +z."""
        c = c or s.t["logam_g"][1]
        if hadap < 0:
            s.kotak(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, z - 0.03, z, c, sisi="fkbtu"), s.segi([(x0, y0, z - 0.032), (x1, y0, z - 0.032), (x1, y1, z - 0.032), (x0, y1, z - 0.032)], no, nyala=nyala)
        else:
            s.kotak(x0 - 0.03, x1 + 0.03, y0 - 0.03, y1 + 0.03, z, z + 0.03, c, sisi="pkbtu"), s.segi([(x1, y0, z + 0.032), (x0, y0, z + 0.032), (x0, y1, z + 0.032), (x1, y1, z + 0.032)], no, nyala=nyala)

    @benda
    def inti(s):
        """Inti gedung: tiga pintu lift di muka depan, tangga darurat di belakang. Lift tengah bisa dipakai."""
        t = s.t
        z0, z1 = 1.5, 5.4
        h = 2.25
        s.dinding(-2.5, 2.5, z0, z1, t["inti"], sisi="pkb")
        xs = (-1.6, 0.0, 1.6)
        b = 0.52
        x = -2.5
        for c in (*xs, None):                                   # muka depan di antara pintu
            e = c - b if c is not None else 2.5
            s.ubin([(x, 0, z0), (e, 0, z0), (e, s.H, z0), (x, s.H, z0)], t["inti2"][0], t["inti2"][1], t["inti2"][2], 0.5)
            if c is None:
                break
            s.ubin([(c - b, h, z0), (c + b, h, z0), (c + b, s.H, z0), (c - b, s.H, z0)], t["inti2"][0], t["inti2"][1], t["inti2"][2], 0.5)
            m, tx = t["logam"][1], t["logam"][0]
            for a in (-1, 1):
                s.kotak(c + a * b - 0.05, c + a * b + 0.05, 0, h + 0.05, z0 - 0.03, z0 + 0.14, m, tx, sisi="fkb")
            s.kotak(c - b - 0.05, c + b + 0.05, h, h + 0.10, z0 - 0.03, z0 + 0.14, m, tx, sisi="fkbtu")
            s.ke_kilap = 0.35
            s.segi([(c - b, 0, z0 + 0.12), (c - 0.004, 0, z0 + 0.12), (c - 0.004, h, z0 + 0.12), (c - b, h, z0 + 0.12)], LOGAM, (206, 208, 214), bagi=0.6), s.segi([(c + 0.004, 0, z0 + 0.12), (c + b, 0, z0 + 0.12), (c + b, h, z0 + 0.12), (c + 0.004, h, z0 + 0.12)], LOGAM, (206, 208, 214), bagi=0.6)
            s.ke_kilap = 0.0
            s.kotak(c - 0.004, c + 0.004, 0, h, z0 + 0.115, z0 + 0.13, (10, 10, 12), sisi="f")
            s.kotak(c - 0.16, c + 0.16, h + 0.16, h + 0.28, z0 - 0.02, z0, (14, 15, 18), sisi="fkbtu")
            s.segi([(c - 0.05, h + 0.185, z0 - 0.022), (c + 0.05, h + 0.185, z0 - 0.022), (c, h + 0.255, z0 - 0.022), (c, h + 0.255, z0 - 0.022)], PUTIH, t["garis"], 3.0)
            x = c + b
        for c in (-0.8, 0.8):                                  # tombol panggil
            s.kotak(c - 0.06, c + 0.06, 1.02, 1.24, z0 - 0.015, z0, t["logam"][1], t["logam"][0], sisi="fkbtu"), s.bubut(c, z0 - 0.018, [(0.001, 1.10)], n=3) if False else None
            for y in (1.09, 1.17):
                s.kotak(c - 0.018, c + 0.018, y - 0.018, y + 0.018, z0 - 0.02, z0 - 0.015, t["garis"], sisi="f", nyala=2.5)
        s.bingkai(-0.42, 0.42, h + 0.42, min(h + 1.10, s.H - 0.08) if s.H > 3 else h + 0.50, z0, bagian(42, 0.0, 0.18, 1, 0.84) if s.H > 3 else PUTIH) if s.H > 3 else None
        s.garis(-2.4, 2.4, s.H - 0.12, z0 - 0.10)
        # belakang: pintu tangga darurat dan papan nama perusahaan
        s.kotak(-2.15, -1.20, 0, 2.1, z1, z1 + 0.03, (150, 156, 162) if s.nama != "cyber" else (190, 150, 40), LOGAM if s.nama != "cyber" else PANEL_C, sisi="pkbt")
        s.kotak(-1.36, -1.30, 0.98, 1.06, z1 + 0.03, z1 + 0.09, (220, 222, 226), sisi="pkbtu")
        s.bingkai(-1.95, -1.40, 2.22, 2.44, z1, bagian(43, 0.02, 0.24, 0.98, 0.76), 1, (20, 90, 50), 1.3)
        s.bingkai(-0.60, 0.60, 1.25, 2.45, z1, g(t["lukis"][int(s.r.integers(4))]), 1)
        s.bingkai(1.10, 2.10, 1.35, 2.35, z1, g(28), 1, nyala=0.0)
        for c, a in ((-2.3, z0 - 0.30), (2.3, z0 - 0.30)):
            s.pot(c, a, 0.20, 0.50, None, 1.0, 1)
        s.orang += [["berdiri", -1.1, 0.75, 0], ["berdiri", 1.35, 0.55, 20]]


# ---------- petak lobi ----------
def l_masuk(s):
    """Lorong dari pintu: keset cekung selebar sel, sisanya kosong 1,8 m; pot besar, papan petunjuk, bangku."""
    s.segi([(-2.7, 0.010, 0.15), (2.7, 0.010, 0.15), (2.7, 0.010, 1.75), (-2.7, 0.010, 1.75)], HITAM, (230, 230, 236) if s.nama != "cyber" else (120, 122, 130), bagi=0.45), s.kotak(-2.7, 2.7, 0.0, 0.010, 0.15, 1.75, (70, 72, 76), KISI, sisi="fpkb")
    for x in (-2.15, 2.15):
        s.pot(x, 2.55, 0.34, 0.62, None, 1.5, 0)
    with s.satu():
        s.kotak(1.90, 2.60, 0.0, 1.95, 3.90, 4.02, s.t["logam_g"][1], s.t["logam_g"][0], sisi="fpkbt"), s.segi([(1.94, 0.95, 3.895), (2.56, 0.95, 3.895), (2.56, 1.90, 3.895), (1.94, 1.90, 3.895)], g(28), nyala=0.9)
        s.segi([(2.56, 0.95, 4.025), (1.94, 0.95, 4.025), (1.94, 1.90, 4.025), (2.56, 1.90, 4.025)], g(28), nyala=0.9)
    with s.satu():
        s.kotak(-2.60, -2.05, 0.38, 0.46, 3.4, 5.2, s.t["kayu"][1], s.t["kayu"][0], sisi="fpkbtu", bagi=0.5)
        for z in (3.6, 5.0):
            s.kotak(-2.55, -2.10, 0, 0.38, z - 0.04, z + 0.04, s.t["logam"][1], s.t["logam"][0], sisi="fpkb")
    s.orang += [["berdiri", 1.3, 4.0, 90], ["duduk", -2.3, 4.3, 90]]


def l_meja(s):
    """Meja resepsionis dengan dinding berlambang."""
    with s.satu():
        t = s.t
        n = int(s.r.integers(8))
        s.dinding(-2.5, 2.5, 5.0, 5.18, t["inti"], sisi="fpkbt" if s.H > 3.5 else "fpkb", y1=3.1)
        s.garis(-2.5, 2.5, 3.12, 5.05, kuat=2.6)
        s.bingkai(-0.75, 0.75, 1.55, 2.75, 5.0, bagian(48 + n, 0.0, 0.1, 1.0, 0.9), nyala=0.35)
        s.bingkai(-0.95, 0.95, 1.1, 2.5, 5.18, g(t["lukis"][1]), 1)
        N = 14                                                      # meja melengkung
        r0, r1, zc = 3.3, 3.95, 7.0
        A = np.linspace(-0.52, 0.52, N + 1)
        for i in range(N):
            a, b = A[i], A[i + 1]
            f = lambda r, q, y: (r * math.sin(q), y, zc - r * math.cos(q))
            u = np.array([(i / 4 % 1, 1), ((i + 1) / 4 % 1 or 1, 1), ((i + 1) / 4 % 1 or 1, 0), (i / 4 % 1, 0)])
            s.segi([f(r1, a, 0.10), f(r1, b, 0.10), f(r1, b, 1.06), f(r1, a, 1.06)], t["inti2"][0], t["inti2"][2], uv=u)
            s.segi([f(r1 - 0.06, a, 0.0), f(r1 - 0.06, b, 0.0), f(r1 - 0.06, b, 0.10), f(r1 - 0.06, a, 0.10)], HITAM, (160, 160, 166))
            s.segi([f(r1 - 0.03, a, 0.085), f(r1 - 0.03, b, 0.085), f(r1 - 0.03, b, 0.10), f(r1 - 0.03, a, 0.10)], PUTIH, t["garis"], 3.0)
            s.ke_kilap = 0.3
            s.segi([f(r1 + 0.03, a, 1.10), f(r1 + 0.03, b, 1.10), f(r1 - 0.30, b, 1.10), f(r1 - 0.30, a, 1.10)], t["kayu"][0] if s.nama != "klasik" else MARMER, t["kayu"][1] if s.nama != "klasik" else (250, 246, 238), uv=u)
            s.ke_kilap = 0.0
            s.segi([f(r1 + 0.03, a, 1.06), f(r1 + 0.03, b, 1.06), f(r1 + 0.03, b, 1.10), f(r1 + 0.03, a, 1.10)], t["logam"][0], t["logam"][1])
            s.segi([f(r1 - 0.30, b, 0.76), f(r1 - 0.30, a, 0.76), f(r1 - 0.30, a, 1.10), f(r1 - 0.30, b, 1.10)], t["kayu"][0], t["kayu"][1])
            s.segi([f(r1 - 0.30, a, 0.76), f(r1 - 0.30, b, 0.76), f(r0, b, 0.76), f(r0, a, 0.76)], t["kayu"][0], t["kayu"][1], uv=u)
            s.segi([f(r0, b, 0.0), f(r0, a, 0.0), f(r0, a, 0.76), f(r0, b, 0.76)], t["kayu"][0], np.array(t["kayu"][1]) * 0.8, uv=u)
        for a in (-0.52, 0.52):
            p = [(r1, 0.0), (r0, 0.0), (r0, 1.08), (r1, 1.08)]
            q = [(r * math.sin(a), y, zc - r * math.cos(a)) for r, y in p]
            s.segi(q if a < 0 else [q[1], q[0], q[3], q[2]], t["inti"][0], t["inti"][2])
        for x in (-0.95, 0.85):
            s.monitor(x, 0.76, 3.28, 1, t["layar"][0 if x < 0 else 1], 0.48), s.alat_tulis(x, 0.76, 3.52, 1)
            s.kursi_kantor(x, 4.25, math.pi)
        s.bubut(1.55, 3.35, [(0.05, 1.10), (0.09, 1.22), (0.035, 1.36), (0.05, 1.40)], (232, 226, 214), 14, tx=PLESTER)
        for i in range(9):
            s.daun(1.55, 1.38, 3.35, i * 0.7, 0.9, 0.28, 0.07, [(236, 120, 110), (150, 190, 110), (250, 220, 130)][i % 3])
        s.orang += [["layan", -0.95, 4.2, 180], ["berdiri", 0.9, 2.3, 0]]


def l_sofa(s):
    k = s.t["kain"]
    with s.satu():
        s.permadani(-2.2, 2.2, 1.1, 4.9)
        s.sofa(0.0, 1.55, 2.5, 0.0, k[0], 3), s.sofa(0.0, 4.5, 2.5, math.pi, k[0], 3)
        s.sofa(-2.15, 3.0, 1.0, math.pi / 2, k[1], 1), s.meja_kopi(0.0, 3.0, 0.55), s.meja_kopi(2.1, 3.0, 0.28, 0.48)
    s.lampu_berdiri(1.75, 1.35), s.pot(-2.3, 5.2, 0.30, 0.50, None, 1.5, 0), s.pot(2.45, 5.1, 0.20, 0.40, None, 0.9, 1)


def l_taman(s):
    """Taman dalam: bak besar berpohon, tepinya bangku."""
    with s.satu():
        t = s.t
        a = 1.75
        for x0, x1, z0, z1 in ((-a, a, 3 - a, 3 - a + 0.42), (-a, a, 3 + a - 0.42, 3 + a), (-a, -a + 0.42, 3 - a + 0.42, 3 + a - 0.42), (a - 0.42, a, 3 - a + 0.42, 3 + a - 0.42)):
            s.kotak(x0, x1, 0.06, 0.40, z0, z1, t["dinding"][2], t["dinding"][0] if s.nama != "klasik" else MARMER_G, sisi="fpkb", bagi=0.5), s.kotak(x0 - 0.02, x1 + 0.02, 0.40, 0.45, z0 - 0.02, z1 + 0.02, t["kayu"][1], t["kayu"][0], sisi="fpkbtu", bagi=0.5)
            s.kotak(x0 + 0.05, x1 - 0.05, 0.0, 0.06, z0 + 0.05, z1 - 0.05, t["garis"], sisi="fpkb", nyala=1.6)
        b = a - 0.42
        s.segi([(-b, 0.36, 3 - b), (b, 0.36, 3 - b), (b, 0.36, 3 + b), (-b, 0.36, 3 + b)], LUMUT, (255, 255, 255), bagi=0.5)
        s.pohon(0.0, 3.0, 0.34, s.H - 0.9, 2.3, 420)
        q = s.r
        for i in range(34):
            x, z = q.uniform(-b + 0.1, b - 0.1), q.uniform(3 - b + 0.1, 3 + b - 0.1)
            for j in range(5):
                s.daun(x, 0.35, z, j * 1.26 + i, q.uniform(0.5, 1.1), q.uniform(0.20, 0.42), 0.07, np.array([(130, 170, 96), (96, 150, 90), (190, 200, 120)][i % 3]) * q.uniform(0.7, 1.05))
        s.orang += [["duduk", -0.7, 1.35, 180], ["duduk", 1.65, 3.5, 90]]


def l_kafe(s):
    t = s.t
    with s.satu():
        s.dinding(-2.7, 1.5, 5.45, 5.6, t["inti2"] if s.nama != "modern" else (UBIN, 1.5, (226, 238, 232)), y1=2.9)
        tx, c = t["kayu"]
        s.kotak(-2.6, 1.3, 0.10, 1.02, 3.55, 4.15, c, tx, sisi="fpkb", bagi=0.5), s.kotak(-2.55, 1.25, 0.0, 0.10, 3.62, 4.1, (30, 30, 32), sisi="fpkb")
        s.ke_kilap = 0.35
        s.kotak(-2.65, 1.35, 1.02, 1.07, 3.50, 4.20, (250, 246, 238) if s.nama != "cyber" else (90, 94, 106), MARMER if s.nama != "cyber" else BETON_G, sisi="fpkbtu", bagi=0.5)
        s.ke_kilap = 0.0
        s.garis(-2.6, 1.3, 0.96, 3.52, kuat=2.2)
        s.kotak(-2.55, 1.35, 0.0, 0.90, 4.85, 5.45, c, tx, sisi="fkb", bagi=0.5), s.kotak(-2.57, 1.37, 0.90, 0.94, 4.82, 5.45, (210, 212, 216), LOGAM, sisi="fkbt", bagi=0.5)
        s.kotak(-1.9, -1.1, 0.94, 1.44, 4.95, 5.40, (200, 202, 206), LOGAM, muka=g(45), sisi="fkbt")
        for y in (1.65, 2.10):                                        # rak cangkir dan toples
            s.kotak(-2.5, 1.3, y, y + 0.03, 5.17, 5.45, c, tx, sisi="fkbtu")
            for i in range(17):
                x = -2.35 + i * 0.22
                if s.r.random() < 0.8:
                    q = [(240, 236, 226), (70, 110, 120), (206, 110, 70), (230, 190, 90)][int(s.r.integers(4))]
                    h = 0.09 if y < 2 else s.r.uniform(0.14, 0.24)
                    s.bubut(x, 5.30, [(0.036, y + 0.03), (0.046, y + 0.03 + h), (0.04, y + 0.03 + h)], q, 10)
        s.bingkai(-0.2, 1.1, 2.36, 2.80, 5.45, bagian(47, 0, 0.3, 1, 0.7), nyala=1.2)
        s.kotak(0.35, 1.15, 1.07, 1.42, 3.62, 4.05, (230, 238, 240), sisi="t"), s.kotak(0.35, 1.15, 1.07, 1.09, 3.62, 4.05, (60, 60, 62), sisi="fpkbt")
        for i in range(6):
            s.bubut(0.45 + i * 0.12, 3.8 + (i % 2) * 0.12, [(0.048, 1.09), (0.055, 1.12), (0.03, 1.15), (0.001, 1.155)], (206, 150, 84) if i % 3 else (110, 64, 40), 10)
        s.ke_kaca = True
        s.kotak(0.35, 1.15, 1.09, 1.42, 3.62, 4.05, (210, 228, 230), sisi="fpkb")
        s.ke_kaca = False
        for x in (-2.2, -1.5, -0.8, -0.1):                            # bangku tinggi
            s.bubut(x, 3.05, [(0.19, 0.0), (0.18, 0.02), (0.022, 0.04), (0.022, 0.68)], s.t["logam"][1], 14, tx=s.t["logam"][0]), s.bubut(x, 3.05, [(0.16, 0.68), (0.175, 0.71), (0.16, 0.75), (0.001, 0.752)], s.t["kain"][1], 16, tx=KULIT)
            s.gantung(x + 0.1, 2.2, 3.8, (40, 40, 42), 16, 0.14)
    for x, z in ((2.25, 1.2), (-1.6, 1.2), (2.25, 4.6)):
        with s.satu():
            s.meja_bundar(x, z, 0.36, 0.74, (150, 110, 76)) if False else None
            s.bubut(x, z, [(0.22, 0.0), (0.21, 0.02), (0.03, 0.04), (0.03, 0.70)], s.t["logam_g"][1], 14, tx=LOGAM_G), s.bubut(x, z, [(0.35, 0.70), (0.365, 0.715), (0.35, 0.735), (0.001, 0.736)], c, 22, tx=tx)
            for a in (0.3, 0.3 + math.pi):
                s.kursi_kafe(x + 0.62 * math.sin(a), z + 0.62 * math.cos(a), a + math.pi)
            s.bubut(x + 0.1, z, [(0.03, 0.737), (0.038, 0.82), (0.034, 0.82), (0.001, 0.80)], (242, 240, 234), 12)
    s.orang += [["layan", -0.6, 4.5, 180], ["berdiri", -1.15, 2.75, 0]]


@benda
def kursi_kafe(s, x, z, a):
    n0 = len(s.P)
    c = np.array(s.t["kayu"][1])
    tx = s.t["kayu"][0]
    s.bantal(-0.21, 0.21, 0.42, 0.47, -0.20, 0.21, 0.022, c, tx, n=3, tekan=0.01), s.bantal(-0.20, 0.20, 0.62, 0.84, -0.235, -0.205, 0.014, c, tx, miring=-8)
    for i in (-1, 1):
        for j in (-1, 1):
            s.kotak(i * 0.17 - 0.012, i * 0.17 + 0.012, 0.0, 0.44 if j > 0 else 0.80, j * 0.17 - 0.012 - (0.03 if j < 0 else 0), j * 0.17 + 0.012 - (0.03 if j < 0 else 0), (50, 50, 54), LOGAM_G, sisi="fpkb")
    s.putar(n0, x, z, a)
    for i in range(n0, len(s.P)):
        s.lunak[i] = True
    s.orang.append(["duduk", round(x, 2), round(z, 2), round(math.degrees(a))])


Petak.kursi_kafe = kursi_kafe


def l_inti(s):
    s.inti()


def l_tiang(s):
    """Ruang lewat: tiang, bangku panjang, karya gantung."""
    s.tiang(-2.0, 1.2), s.tiang(2.0, 1.2), s.tiang(-2.0, 4.8), s.tiang(2.0, 4.8)
    with s.satu():
        s.bantal(-0.9, 0.9, 0.30, 0.45, 2.70, 3.30, 0.05, s.t["kain"][2], KULIT, tekan=0.01), s.kotak(-0.75, 0.75, 0.0, 0.30, 2.85, 3.15, s.t["logam"][1], s.t["logam"][0], sisi="fpkb")
        q = s.r
        for i in range(26):                                           # karya gantung: lempeng tipis berputar naik
            a, y = i * 0.42, s.H - 0.35 - i * 0.045
            x, z = 0.55 * math.sin(a), 3.0 + 0.55 * math.cos(a)
            s.dua([(x - 0.17 * math.cos(a), y - 0.03, z + 0.17 * math.sin(a)), (x + 0.17 * math.cos(a), y - 0.03, z - 0.17 * math.sin(a)), (x + 0.17 * math.cos(a), y + 0.06, z - 0.17 * math.sin(a)), (x - 0.17 * math.cos(a), y + 0.06, z + 0.17 * math.sin(a))],
                  s.t["logam"][0], s.t["logam"][1] if s.nama != "cyber" else s.t["garis" if i % 2 else "garis2"], 0.0 if s.nama != "cyber" else 2.4)
            s.kotak(x - 0.002, x + 0.002, y + 0.06, s.H, z - 0.002, z + 0.002, (150, 150, 150), sisi="fk")
    s.orang += [["jalan", -0.6, 1.6, 90], ["berdiri", 1.2, 4.1, 200]]


def l_pamer(s):
    """Sudut pamer: maket stasiun, alas bercahaya, lukisan besar."""
    t = s.t
    with s.satu():
        s.dinding(-2.4, 2.4, 4.9, 5.08, t["dinding"], y1=3.3)
        for i, x in enumerate((-1.45, 0.0, 1.45)):
            s.bingkai(x - 0.52, x + 0.52, 1.0, 2.35, 4.9, g(t["lukis"][i]) if s.nama != "cyber" else bagian(39, i % 2 * 0.5, 0, i % 2 * 0.5 + 0.5, 1), nyala=0.0 if s.nama != "cyber" else 1.2), s.sinar(x, 3.0, 4.1, 13, (255, 232, 200), 0.05)
            s.bingkai(x - 0.52, x + 0.52, 1.0, 2.35, 5.08, g(t["lukis"][(i + 2) % 4]), 1)
    tx, c = t["kayu"]
    with s.satu():
        s.kotak(-1.1, 1.1, 0.06, 0.82, 1.75, 3.25, t["dinding"][2], t["dinding"][0], sisi="fpkb", bagi=0.4), s.kotak(-1.15, 1.15, 0.82, 0.88, 1.70, 3.30, c, tx, sisi="fpkbtu", bagi=0.5), s.kotak(-1.05, 1.05, 0, 0.06, 1.8, 3.2, t["garis"], sisi="fpkb", nyala=1.6)
        for i in range(24):                                           # maket silinder: tiga jalur jendela, tiga jalur daratan, rusuk tiap ruas
            a0, a1 = i * math.pi / 12, (i + 1) * math.pi / 12
            jendela = (i // 4) % 2 == 0
            for k in range(10):
                x0, x1 = -0.85 + k * 0.17, -0.85 + (k + 1) * 0.17
                f = lambda x, a, r: (x, 1.28 + r * math.sin(a), 2.5 - r * math.cos(a))
                s.segi([f(x0 + 0.008, a0, 0.295), f(x1 - 0.008, a0, 0.295), f(x1 - 0.008, a1, 0.295), f(x0 + 0.008, a1, 0.295)], PUTIH if jendela else LOGAM, t["garis"] if jendela else (206, 210, 216), 0.45 if jendela else 0.0)
                s.segi([f(x0 - 0.008, a0, 0.302), f(x0 + 0.008, a0, 0.302), f(x0 + 0.008, a1, 0.302), f(x0 - 0.008, a1, 0.302)], LOGAM, (236, 238, 242))
            for x in (-0.86, 0.86):
                p = [(x, 1.28, 2.5), (x, 1.28 + 0.31 * math.sin(a0), 2.5 - 0.31 * math.cos(a0)), (x, 1.28 + 0.31 * math.sin(a1), 2.5 - 0.31 * math.cos(a1)), (x, 1.28, 2.5)]
                s.segi(p if x > 0 else [p[2], p[1], p[0], p[0]], LOGAM, (190, 192, 198))
        for x in (-0.5, 0.5):
            s.kotak(x - 0.012, x + 0.012, 0.88, 1.0, 2.49, 2.51, (60, 60, 64), sisi="fpkb")
    for x, z in ((-2.4, 1.2), (2.4, 1.2)):
        s.pot(x, z, 0.24, 0.46, None, 1.3, 0)
    s.orang += [["berdiri", -1.7, 2.3, 90], ["berdiri", 0.5, 4.0, 0]]


# ---------- petak kantor ----------
def k_kerja(s):
    """Dua pulau meja untuk enam orang, sekat rendah."""
    for z in (1.55, 4.45):
        with s.satu():
            for x in (-1.55, 0.0, 1.55) if z < 2 else (-0.8, 0.8):
                s.meja_kerja(x, z - 0.38, -1, 1.5, 0.74, layar=1 + int(s.r.random() < 0.5)), s.meja_kerja(x, z + 0.38, 1, 1.5, 0.74, layar=1 + int(s.r.random() < 0.5))
                s.bantal(x - 0.74, x + 0.74, 0.60, 1.14, z - 0.018, z + 0.018, 0.012, s.t["kain"][1 if z < 2 else 2], KAIN2)
    s.pot(-2.35, 4.5, 0.22, 0.46, None, 1.2, 0)
    with s.satu():
        s.kotak(1.9, 2.5, 0, 1.05, 4.15, 4.75, s.t["logam_g"][1], s.t["logam_g"][0], sisi="fpkbt")
        s.kotak(1.95, 2.45, 1.05, 1.32, 4.2, 4.7, (236, 238, 240), sisi="fpkbt"), s.kotak(2.0, 2.4, 1.32, 1.34, 4.25, 4.6, (60, 64, 70), sisi="fpkbt"), s.kotak(2.05, 2.4, 1.10, 1.12, 4.0, 4.2, (250, 250, 248), sisi="fpkbt")
    s.orang += [["berdiri", 1.6, 3.5, 90]]


def k_gambar(s):
    """Studio: meja tinggi bersama, papan tulis beroda, rak buku rendah."""
    tx, c = s.t["kayu"]
    with s.satu():
        s.kotak(-1.5, 1.5, 0.94, 0.99, 2.3, 3.5, c, tx, sisi="fpkbtu", bagi=0.5)
        for x in (-1.35, 1.35):
            for z in (2.42, 3.38):
                s.kotak(x - 0.03, x + 0.03, 0, 0.94, z - 0.03, z + 0.03, s.t["logam_g"][1], s.t["logam_g"][0], sisi="fpkb")
        s.segi([(-1.1, 0.994, 2.45), (-0.1, 0.994, 2.45), (-0.1, 0.994, 3.3), (-1.1, 0.994, 3.3)], g(56)), s.segi([(0.15, 0.993, 2.5), (0.95, 0.993, 2.55), (0.92, 0.993, 3.2), (0.12, 0.993, 3.15)], g(19))
        for x, z in ((-1.0, 1.95), (0.0, 1.95), (1.0, 1.95), (-0.5, 3.85), (0.6, 3.85)):
            s.bubut(x, z, [(0.19, 0.0), (0.18, 0.02), (0.022, 0.04), (0.022, 0.64)], s.t["logam"][1], 12, tx=s.t["logam"][0]), s.bubut(x, z, [(0.16, 0.64), (0.175, 0.67), (0.16, 0.71), (0.001, 0.712)], s.t["kain"][3], 16, tx=KULIT)
    with s.satu():
        for z, a in ((0.55, 1),):
            s.kotak(-1.7, 0.1, 0.72, 1.98, z - 0.015, z + 0.015, (226, 228, 230), sisi="fpkbtu"), s.segi([(0.06, 0.76, z + 0.018), (-1.66, 0.76, z + 0.018), (-1.66, 1.94, z + 0.018), (0.06, 1.94, z + 0.018)], g(29)), s.segi([(-1.66, 0.76, z - 0.018), (0.06, 0.76, z - 0.018), (0.06, 1.94, z - 0.018), (-1.66, 1.94, z - 0.018)], g(29))
            for x in (-1.6, 0.0):
                s.kotak(x - 0.02, x + 0.02, 0.05, 0.72, z - 0.02, z + 0.02, (120, 122, 126), LOGAM, sisi="fpkb"), s.kotak(x - 0.02, x + 0.02, 0.03, 0.06, z - 0.28, z + 0.28, (120, 122, 126), LOGAM, sisi="fpkbt")
    s.meja_kerja(1.75, 0.85, 1, 1.4, 0.7, layar=2)
    with s.satu(0.9):
        s.rak_buku(-2.7, 2.7, 5.15, 5.5, 1.15)
        s.kotak(-2.72, 2.72, 1.15, 1.18, 5.12, 5.53, c, tx, sisi="fpkbtu", bagi=0.6)
        for x in (-2.2, -0.4, 1.7):
            s.bubut(x, 5.33, [(0.08, 1.18), (0.11, 1.34), (0.10, 1.34), (0.001, 1.32)], s.t["pot"], 14, tx=PLESTER)
            for i in range(9):
                s.daun(x, 1.33, 5.33, i * 0.9, s.r.uniform(0.2, 1.0), 0.30, 0.10, np.array([150, 186, 110]) * s.r.uniform(0.7, 1.05))
    s.orang += [["berdiri", -0.8, 1.2, 180], ["berdiri", 1.2, 3.95, 180]]


@benda
def rak_buku(s, x0, x1, z0, z1, h):
    tx, c = s.t["kayu"]
    n = max(1, int(round((x1 - x0) / 0.9)))
    m = max(1, int(round(h / 0.38)))
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        s.kotak(x - 0.012, x + 0.012, 0, h, z0, z1, c, tx, sisi="fpkb")
    for j in range(m + 1):
        y = j * (h - 0.025) / m
        s.kotak(x0, x1, y, y + 0.025, z0, z1, c, tx, sisi="fptu", bagi=0.9)
        if j < m:
            for i in range(n):
                a, b = x0 + (x1 - x0) * i / n + 0.012, x0 + (x1 - x0) * (i + 1) / n - 0.012
                u = s.r.uniform(0, 0.15)
                y1 = (j + 1) * (h - 0.025) / m
                k = int(s.r.integers(2)) * 0.5
                s.segi([(a, y + 0.025, z0 + 0.05), (b, y + 0.025, z0 + 0.05), (b, y1, z0 + 0.05), (a, y1, z0 + 0.05)], bagian(30, u, k + 0.02, u + 0.85, k + 0.498), (255, 255, 255)), s.segi([(b, y + 0.025, z1 - 0.05), (a, y + 0.025, z1 - 0.05), (a, y1, z1 - 0.05), (b, y1, z1 - 0.05)], bagian(30, 0.15 - u, 0.52 - k, 1 - u, 0.998 - k), (255, 255, 255))


Petak.rak_buku = rak_buku


def k_rapat(s):
    """Ruang rapat berdinding kaca untuk delapan orang."""
    x0, x1, z0, z1 = -2.58, 2.58, 0.9, 5.5
    s.kaca_sekat(x0, z0, x1, z0, None, (3.9, 4.85)), s.kaca_sekat(x0, z1, x0, z0), s.kaca_sekat(x1, z0, x1, z1)
    s.dinding(x0, x1, z1, z1 + 0.12, s.t["inti"])
    with s.satu():
        s.permadani(-1.9, 1.9, 1.6, 5.0)
        tx, c = s.t["kayu"]
        s.ke_kilap = 0.3
        s.bantal(-0.62, 0.62, 0.70, 0.75, 1.75, 4.75, 0.024, c, tx)
        s.ke_kilap = 0.0
        for z in (2.3, 4.2):
            s.kotak(-0.35, 0.35, 0, 0.70, z - 0.05, z + 0.05, s.t["logam_g"][1], s.t["logam_g"][0], sisi="fpkb")
        for z in (2.05, 2.85, 3.65, 4.45):
            s.kursi_kantor(-0.98, z, math.pi / 2), s.kursi_kantor(0.98, z, -math.pi / 2)
            s.kotak(-0.50, -0.29, 0.75, 0.756, z - 0.14, z + 0.14, (250, 248, 244), sisi="t")
        for z in (2.5, 3.9):
            s.bubut(0.0, z, [(0.045, 0.75), (0.045, 0.90), (0.018, 0.97), (0.018, 1.0)], (170, 206, 214), 12)
    with s.satu():
        s.kotak(-0.95, 0.95, 1.0, 2.10, z1 - 0.06, z1, (20, 21, 24), sisi="fkbtu"), s.segi([(-0.92, 1.03, z1 - 0.063), (0.92, 1.03, z1 - 0.063), (0.92, 2.07, z1 - 0.063), (-0.92, 2.07, z1 - 0.063)], LAYAR[7 if s.nama != "cyber" else 6], nyala=1.7)
    s.sinar(0, 1.6, z1 - 0.4, 10, (220, 232, 255), 0.3)
    s.pot(-2.3, 5.0, 0.18, 0.40, None, 1.0, 1), s.bingkai(-1.0, 1.0, 0.9, 2.3, z1 + 0.12, g(s.t["lukis"][2]), 1)
    s.orang += [["berdiri", 1.75, 4.9, 210]]


def k_santai(s):
    k = s.t["kain"]
    with s.satu():
        s.permadani(-2.3, 2.3, 1.0, 4.6)
        s.sofa(-0.6, 1.45, 2.4, 0.0, k[3], 3), s.sofa(1.9, 2.9, 1.0, -math.pi / 2, k[2], 1), s.sofa(-2.1, 3.4, 1.0, math.pi / 2, k[1], 1), s.meja_kopi(-0.2, 2.95, 0.5)
        for i, (x, z) in enumerate(((0.4, 4.25), (-0.9, 4.45))):        # bantal duduk
            s.bubut(x, z, [(0.30, 0.0), (0.40, 0.14), (0.38, 0.30), (0.26, 0.40), (0.001, 0.41)], k[i], 18, tx=KAIN)
    s.rak_buku(-2.6, 0.2, 5.3, 5.65, 1.95), s.pot(0.75, 5.35, 0.28, 0.5, None, 1.35, 0), s.lampu_berdiri(2.35, 1.4)
    with s.satu():
        s.kotak(1.35, 2.75, 0, 0.72, 5.1, 5.65, s.t["kayu"][1], s.t["kayu"][0], sisi="fpkbt", bagi=0.5)
        s.bubut(1.7, 5.38, [(0.11, 0.72), (0.11, 0.84), (0.02, 0.86), (0.02, 0.92)], (40, 42, 46), 14)
    s.orang += [["berdiri", 1.3, 4.6, 150]]


def k_pantri(s):
    t = s.t
    tx, c = t["kayu"]
    s.dinding(-2.58, 2.58, 5.6, 5.74, (UBIN, 1.5, (228, 238, 234)) if s.nama != "cyber" else t["inti2"])
    with s.satu(0.9):
        s.kotak(-1.9, 2.1, 0.08, 0.88, 5.0, 5.6, c, tx, sisi="fkb", bagi=0.5), s.kotak(-1.95, 2.15, 0.88, 0.92, 4.97, 5.6, (246, 244, 240), MARMER if s.nama != "cyber" else LOGAM, sisi="fkbt", bagi=0.5)
        s.kotak(-1.9, 2.1, 1.48, 2.10, 5.25, 5.6, c, tx, sisi="fkbtu", bagi=0.5)
        for i in range(6):
            x = -1.9 + i * 4.0 / 6
            s.kotak(x + 4.0 / 6 - 0.006, x + 4.0 / 6, 0.1, 0.86, 4.994, 5.0, (30, 28, 26), sisi="f"), s.kotak(x + 4.0 / 6 - 0.006, x + 4.0 / 6, 1.5, 2.08, 5.244, 5.25, (30, 28, 26), sisi="f")
            s.kotak(x + 0.50, x + 0.52, 0.60, 0.78, 4.97, 4.985, (210, 212, 216), sisi="fkbtu")
        s.kotak(-1.55, -0.95, 0.92, 1.36, 5.08, 5.5, (196, 198, 204), LOGAM, muka=g(45), sisi="fkbt"), s.kotak(0.25, 0.85, 0.905, 0.925, 5.08, 5.5, (120, 124, 128), LOGAM, sisi="t")
        s.bubut(0.55, 5.48, [(0.015, 0.92), (0.015, 1.20)], (214, 216, 220), 8), s.kotak(0.535, 0.565, 1.19, 1.21, 5.28, 5.49, (214, 216, 220), LOGAM, sisi="fkbtu")
        s.kotak(-2.75, -2.0, 0, 1.95, 4.95, 5.6, (214, 218, 222), LOGAM, sisi="fkbt", bagi=0.5), s.kotak(-2.75, -2.0, 1.28, 1.29, 4.945, 4.95, (40, 42, 46), sisi="f"), s.kotak(-2.10, -2.07, 0.9, 1.6, 4.91, 4.94, (160, 164, 170), sisi="fkbtu")
        s.kotak(2.2, 2.8, 0, 1.85, 4.9, 5.55, (150, 30, 36), sisi="kbt"), s.segi([(2.2, 0, 4.9), (2.8, 0, 4.9), (2.8, 1.85, 4.9), (2.2, 1.85, 4.9)], g(44), nyala=0.9)
        s.garis(-1.9, 2.1, 1.44, 5.26, kuat=2.0)
    for x, z in ((-1.5, 1.7), (1.4, 1.5), (0.0, 3.3)):
        with s.satu():
            s.bubut(x, z, [(0.28, 0.0), (0.27, 0.02), (0.035, 0.05), (0.035, 0.71)], t["logam_g"][1], 16, tx=t["logam_g"][0]), s.bubut(x, z, [(0.50, 0.71), (0.515, 0.725), (0.50, 0.745), (0.001, 0.746)], t["meja"][1], 26, tx=t["meja"][0])
            for i in range(4):
                a = i * math.pi / 2 + x
                s.kursi_kafe(x + 0.74 * math.sin(a), z + 0.74 * math.cos(a), a + math.pi)
            s.bubut(x + 0.05, z, [(0.09, 0.746), (0.13, 0.80), (0.125, 0.80), (0.001, 0.77)], (236, 232, 224), 16)
            for i in range(4):
                s.bubut(x + 0.05 + 0.05 * math.sin(i * 1.6), z + 0.05 * math.cos(i * 1.6), [(0.001, 0.77), (0.032, 0.80), (0.030, 0.83), (0.001, 0.84)], [(206, 60, 44), (232, 170, 50), (130, 176, 60)][i % 3], 10)
            s.gantung(x, 1.85, z, t["logam_g"][1], 18, 0.18)
    s.orang += [["berdiri", -0.9, 4.55, 0], ["berdiri", 0.9, 4.4, 20]]


def k_pimpin(s):
    """Ruang pimpinan."""
    t = s.t
    s.kaca_sekat(-2.5, 0.9, 2.5, 0.9, None, (0.5, 1.45))
    s.dinding(-2.60, -2.5, 0.9, 5.6, t["dinding"]), s.dinding(2.5, 2.60, 0.9, 5.6, t["dinding"]), s.dinding(-2.60, 2.60, 5.5, 5.62, t["inti"])
    s.permadani(-1.7, 1.7, 1.7, 4.9)
    n0 = len(s.P)
    with s.satu():
        s.meja_kerja(0.0, 3.6, 1, 2.0, 0.9, layar=1)
        for x in (-0.55, 0.55):
            s.sofa(x, 2.35, 0.78, 0.0, t["kain"][0], 1)
        s.bubut(0.72, 3.45, [(0.07, 0.74), (0.07, 0.76), (0.01, 0.77), (0.01, 1.05), (0.09, 1.05), (0.05, 1.16)], t["logam"][1], 12, tx=t["logam"][0])
    s.rak_buku(-2.45, 2.45, 5.15, 5.5, 2.25)
    s.pot(-2.25, 1.5, 0.26, 0.5, None, 1.4, 0), s.lampu_berdiri(2.25, 4.4)
    for a, q in ((-2.5, 0), (2.5, 1)):
        for z in (2.3, 3.9):
            p = [(a, 1.1, z - 0.55), (a, 1.1, z + 0.55), (a, 2.0, z + 0.55), (a, 2.0, z - 0.55)] if q else [(a, 1.1, z + 0.55), (a, 1.1, z - 0.55), (a, 2.0, z - 0.55), (a, 2.0, z + 0.55)]
            e = np.array([-0.02 if q else 0.02, 0, 0])
            s.segi([np.array(v) + e for v in p], g(t["lukis"][int(z) % 4]))


def k_inti(s):
    s.inti()


def k_lab(s):
    """Ruang server dan meja proyeksi."""
    t = s.t
    for x in (-2.05, 2.05):
        with s.satu():
            for z in np.arange(1.0, 5.2, 0.66):
                a, b = (x - 0.45, x + 0.45)
                s.kotak(a, b, 0.0, 2.15, z, z + 0.63, (40, 42, 48), LOGAM_G, sisi="fpt")
                p = [(b, 0.06, z + 0.02), (b, 0.06, z + 0.61), (b, 2.10, z + 0.61), (b, 2.10, z + 0.02)] if x < 0 else [(a, 0.06, z + 0.61), (a, 0.06, z + 0.02), (a, 2.10, z + 0.02), (a, 2.10, z + 0.61)]
                s.segi([np.array(v) + [0.006 if x < 0 else -0.006, 0, 0] for v in p], g(46), nyala=0.55)
                q = [(a, 0, z + 0.63), (a, 0, z), (a, 2.15, z), (a, 2.15, z + 0.63)] if x < 0 else [(b, 0, z), (b, 0, z + 0.63), (b, 2.15, z + 0.63), (b, 2.15, z)]
                s.segi(q, KISI, (150, 154, 162)), s.segi([(b, 0, z), (b, 0, z + 0.63), (b, 2.15, z + 0.63), (b, 2.15, z)] if x < 0 else [(a, 0, z + 0.63), (a, 0, z), (a, 2.15, z), (a, 2.15, z + 0.63)], LOGAM_G, (60, 62, 70))
    with s.satu():
        s.bubut(0.0, 3.0, [(0.62, 0.0), (0.62, 0.05), (0.40, 0.10), (0.40, 0.80), (0.95, 0.92), (0.98, 0.95), (0.95, 0.98)], t["logam_g"][1], 30, tx=t["logam_g"][0])
        s.bubut(0.0, 3.0, [(0.95, 0.98), (0.001, 0.981)], (30, 80, 96), 30, nyala=0.5), s.bubut(0.0, 3.0, [(0.90, 0.985), (0.86, 0.986)], t["garis"], 30, nyala=3.5), s.bubut(0.0, 3.0, [(0.42, 0.40), (0.42, 0.43)], t["garis"], 30, nyala=3.0)
        s.ke_kaca = True                                              # cincin stasiun yang melayang
        for r, y, k in ((0.62, 1.55, 0.05), (0.62, 1.35, 0.05), (0.40, 1.45, 0.03)):
            for i in range(36):
                a0, a1 = i * math.pi / 18, (i + 1) * math.pi / 18
                s.dua([(r * math.sin(a0), y, 3 - r * math.cos(a0)), (r * math.sin(a1), y, 3 - r * math.cos(a1)), (r * math.sin(a1), y + k, 3 - r * math.cos(a1)), (r * math.sin(a0), y + k, 3 - r * math.cos(a0))], PUTIH, t["garis"], 3.0)
        for i in range(6):
            a = i * math.pi / 3
            s.dua([(0, 1.45, 3), (0.6 * math.sin(a), 1.45, 3 - 0.6 * math.cos(a)), (0.6 * math.sin(a), 1.47, 3 - 0.6 * math.cos(a)), (0, 1.47, 3)], PUTIH, t["garis"], 2.0)
        s.ke_kaca = False
        s.sinar(0, 1.45, 3.0, 20, t["garis"], 0.3)
    s.garis(-1.6, 1.6, 2.3, 5.5, t.get("garis2", t["garis"]))
    s.dinding(-1.6, 1.6, 5.5, 5.62, t["inti"])
    for x in (-0.75, 0.75):
        s.bingkai(x - 0.66, x + 0.66, 1.05, 1.87, 5.5, LAYAR[6 if x < 0 or s.nama == "cyber" else 5], nyala=1.6)
    s.orang += [["berdiri", 0.3, 1.6, 0], ["berdiri", -1.2, 3.9, 130]]


# ---------- pintu geser (selebar satu petak muka gedung, 2,6 m; z 0 = bidang muka, negatif = ke jalan) ----------
def p_kusen(s):
    t = s.t
    m, tx = t["logam"][1], t["logam"][0]
    for a in (-1, 1):
        s.kotak(a * 1.27 - 0.07, a * 1.27 + 0.07, 0.0, 2.62, -0.26, 0.16, np.array(m) * 0.72, tx, ukur=0.8), s.kotak(a * 1.19 - 0.012, a * 1.19 + 0.012, 0.05, 2.34, -0.265, -0.25, t["garis"], sisi="fkb", nyala=2.4)
        s.kotak(a * 1.08 - 0.13, a * 1.08 + 0.13, 0.0, 0.07, 0.03, 0.08, m, tx), s.kotak(a * 0.965 - 0.02, a * 0.965 + 0.02, 0.0, 2.35, 0.03, 0.09, m, tx)
        s.ke_kaca = True
        s.dua([(a * 1.09 - 0.105, 0.07, 0.055), (a * 1.09 + 0.105, 0.07, 0.055), (a * 1.09 + 0.105, 2.35, 0.055), (a * 1.09 - 0.105, 2.35, 0.055)], PUTIH, (210, 226, 230))
        s.ke_kaca = False
    s.kotak(-1.34, 1.34, 2.62, 2.74, -0.30, 0.18, np.array(m) * 0.72, tx, ukur=0.9), s.kotak(-1.20, 1.20, 2.34, 2.62, -0.02, 0.15, t["logam_g"][1], t["logam_g"][0], bagi=0.9)
    s.segi([(-0.85, 2.39, -0.024), (0.85, 2.39, -0.024), (0.85, 2.57, -0.024), (-0.85, 2.57, -0.024)], bagian(63, 0, 0, 1, 1), (14, 16, 20))
    s.segi([(-0.42, 2.40, -0.028), (0.42, 2.40, -0.028), (0.42, 2.56, -0.028), (-0.42, 2.56, -0.028)], bagian(48 + {"klasik": 7, "modern": 1, "cyber": 4}[s.nama], 0.06, 0.68, 0.94, 0.85), nyala=1.1)
    s.segi([(0.16, 2.38, 0.153), (-0.16, 2.38, 0.153), (-0.16, 2.54, 0.153), (0.16, 2.54, 0.153)], bagian(43, 0.02, 0.24, 0.98, 0.76), nyala=1.2)
    s.kotak(-0.09, 0.09, 2.27, 2.33, -0.06, 0.0, (16, 17, 20)), s.kotak(-1.2, 1.2, 0.0, 0.012, 0.0, 0.14, (120, 122, 126), KISI, sisi="fpt")
    s.segi([(-1.2, 2.339, 0.15), (1.2, 2.339, 0.15), (1.2, 2.339, -0.02), (-1.2, 2.339, -0.02)], tx, m)


def daun_pintu(s, a):
    m, tx = s.t["logam"][1], s.t["logam"][0]
    x0, x1 = (a - 0.475) - 0.475, (a - 0.475) + 0.475
    for p in ((x0, x0 + 0.05, 0.02, 2.32), (x1 - 0.05, x1, 0.02, 2.32), (x0 + 0.05, x1 - 0.05, 0.02, 0.14), (x0 + 0.05, x1 - 0.05, 2.25, 2.32)):
        s.kotak(*p, 0.10, 0.135, m, tx)
    s.ke_kaca = True
    s.dua([(x0 + 0.05, 0.14, 0.118), (x1 - 0.05, 0.14, 0.118), (x1 - 0.05, 2.25, 0.118), (x0 + 0.05, 2.25, 0.118)], PUTIH, (210, 226, 230))
    s.ke_kaca = False
    for k in range(7):
        x = x0 + 0.10 + k * 0.115
        s.dua([(x, 1.10, 0.112), (x + 0.07, 1.10, 0.112), (x + 0.07, 1.17, 0.112), (x, 1.17, 0.112)], PUTIH, (226, 232, 234))


def p_kiri(s):
    daun_pintu(s, 0.0)


def p_kanan(s):
    daun_pintu(s, 0.95)


# ---------- panggang dan kemas ----------
def buat(tema, nama, H=None):
    s = Petak(tema, H or (4.1 if nama[0] == "l" else 2.8), 900 + list(TEMA).index(tema) * 40 + (LOBI + KANTOR + PINTU + ["kosong"]).index(nama))
    t = s.t
    if nama[0] == "p":
        globals()[nama](s)
        return s
    s.kulit(t["lobi"], t["plafon"]) if s.H > 3 else s.kulit(t["kantor"], t["plafon_k"])
    s.lampu_plafon(74 if s.H > 3 else 40)
    if nama != "kosong":
        globals()[nama](s)
    return s


def pusat(s):
    """Titik tengah tiap benda (kelompok segi); yang tidak berkelompok memakai letaknya sendiri."""
    P, G = np.array(s.P), np.array(s.gr)
    c = np.zeros((s.nk + 1, 2))
    for i in range(s.nk):
        q = P[G == i].reshape(-1, 3)
        if len(q):
            c[i] = (q[:, [0, 2]].min(0) + q[:, [0, 2]].max(0)) / 2
    return G, np.clip(np.round((c + [3, 0]) / 6 * 255), 0, 255) / 255 * 6 - [3, 0]


def halang(s, G, c):
    """Kotak yang menahan langkah, tiap benda dibagi jadi persegi panjang 10 cm: [pusat x, pusat z, x0, x1, z0, z1] terhadap pusat; pusat null = ikut ditarik."""
    P = np.array(s.P)
    a, b = np.meshgrid(np.linspace(0, 1, 14), np.linspace(0, 1, 14))
    a, b = a.ravel()[:, None], b.ravel()[:, None]
    H = []
    for k in range(-1, s.nk):
        p = P[(G == k) & ~np.array(s.lunak, bool)]
        if not len(p):
            continue
        q = ((p[:, 0][:, None] * (1 - a) + p[:, 1][:, None] * a) * (1 - b) + (p[:, 3][:, None] * (1 - a) + p[:, 2][:, None] * a) * b).reshape(-1, 3)
        q = q[(q[:, 1] > 0.25) & (q[:, 1] < 1.70)]
        M = np.zeros((70, 70), bool)
        ix, iz = np.floor((q[:, 0] + 3.5) * 10).astype(int), np.floor((q[:, 2] + 0.5) * 10).astype(int)
        m = (ix >= 0) & (ix < 70) & (iz >= 0) & (iz < 70)
        M[iz[m], ix[m]] = True
        while M.any():
            z, x = np.argwhere(M)[0]
            x1 = x
            while x1 < 70 and M[z, x1]:
                x1 += 1
            z1 = z
            while z1 < 70 and M[z1, x:x1].all():
                z1 += 1
            M[z:z1, x:x1] = False
            r_ = [x / 10 - 3.5, x1 / 10 - 3.5, z / 10 - 0.5, z1 / 10 - 0.5]
            H.append([round(float(v), 2) for v in ([99, 99, *r_] if k < 0 else [c[k][0], c[k][1], r_[0] - c[k][0], r_[1] - c[k][0], r_[2] - c[k][1], r_[3] - c[k][1]])])
    return H


def panggang(tema, nama, H=None):
    s = buat(tema, nama, H)
    P, U, N = np.array(s.P), np.array(s.U), np.array(s.N)
    C = np.repeat(np.array(s.C)[:, None], 4, 1)
    sel = np.floor(U[:, 0, 0] * 8 + 1e-6) + 8 * np.floor(U[:, 2, 1] * 8 + 1e-6)
    C = C * np.where(sel == 33, 1.7, 1.0)[:, None, None]           # daun di dalam ruangan jangan sampai hitam
    kc, kl, halus = np.array(s.kaca, bool), np.array(s.kilap), np.array(s.halus, bool)
    G, cg = pusat(s)
    hal = halang(s, G, cg)
    u = np.concatenate([np.flatnonzero(~kc), np.flatnonzero(kc)])
    P, U, C, N, kc, kl, halus, G = P[u], U[u], C[u], N[u], kc[u], kl[u], halus[u], G[u]
    n = len(P)
    if nama[0] == "p":                                            # pintu: cahayanya dihitung di game (gedung_pintu.gdshader)
        return kemas_petak(tema, nama, s, P, U, C, N, kc, kl, G, cg, hal, np.full((n, 4, 3), 1.0 / SKALA[False]), 0.0)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    me = bpy.data.meshes.new("petak")
    nq = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0])        # muka digeser 1 mm ke luar supaya dua sisi daun dan kain yang berimpit tidak saling menggelapkan
    Pb = P - (nq / (np.linalg.norm(nq, axis=1)[:, None] + 1e-12) * 0.001)[:, None]
    me.from_pydata(Pb.reshape(-1, 3)[:, [0, 2, 1]].tolist(), [], np.arange(4 * n).reshape(-1, 4).tolist())
    me.color_attributes.new("dasar", "FLOAT_COLOR", "CORNER").data.foreach_set("color", np.concatenate([np.clip(C * 0.72, 0, 1), np.ones((n, 4, 1))], 2).astype(np.float32).ravel())
    k = me.color_attributes.new("panggang", "FLOAT_COLOR", "CORNER")
    me.color_attributes.active_color = k
    ob = bpy.data.objects.new("petak", me)
    sc.collection.objects.link(ob)
    for i in range(2):
        m = bpy.data.materials.new("m%d" % i)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 1.0, 0.0
        q = m.node_tree.nodes.new("ShaderNodeVertexColor")
        q.layer_name = "dasar"
        m.node_tree.links.new(q.outputs[0], b.inputs["Base Color"])
        if i == 1:                                               # kaca tidak menahan cahaya
            b.inputs["Alpha"].default_value = 0.06
        me.materials.append(m)
    me.polygons.foreach_set("material_index", kc.astype(np.int32))
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.0
    al = float(np.clip(c3(s.t["lobi" if s.H > 3 else "kantor"][2]).mean() * {"klasik": 0.5, "modern": 0.55, "cyber": 0.12}[tema], 0.05, 0.8))

    def bidang(p, a):
        q = bpy.data.meshes.new("b")
        q.from_pydata(p, [], [(0, 1, 2, 3)])
        m = bpy.data.materials.new("b")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (a, a, a, 1), 1.0
        q.materials.append(m)
        sc.collection.objects.link(bpy.data.objects.new("b", q))
    H = s.H
    for z, a in ((-0.02, al), (H + 0.02, 0.6 if tema != "cyber" else 0.08)):
        bidang([(-9, -6, z), (9, -6, z), (9, 12, z), (-9, 12, z)], a)
    for p in ([(-9, -6, 0), (9, -6, 0), (9, -6, H), (-9, -6, H)], [(-9, 12, 0), (9, 12, 0), (9, 12, H), (-9, 12, H)], [(-9, -6, 0), (-9, 12, 0), (-9, 12, H), (-9, -6, H)], [(9, -6, 0), (9, 12, 0), (9, 12, H), (9, -6, H)]):
        bidang(p, 0.35 if tema != "cyber" else 0.06)
    atap_ = [q for q in s.lampu if abs(abs(q[0]) - 1.5) < 1e-6 and abs(q[1] - (H - 0.16)) < 1e-6 and q[2] in (1.5, 4.5)]
    for dx in (-6, 0, 6):
        for dz in (-6, 0, 6):
            for x, y, z, watt, c, r in s.lampu if dx == dz == 0 else atap_:
                l = bpy.data.lights.new("l", "AREA" if (x, y, z, watt, c, r) in atap_ else "POINT")
                l.energy, l.color = watt, tuple(c3(c))
                if l.type == "AREA":
                    l.shape, l.size, l.size_y = "RECTANGLE", 1.3, 0.3
                else:
                    l.shadow_soft_size = r
                o = bpy.data.objects.new("l", l)
                o.location = (x + dx, z + dz, y)
                sc.collection.objects.link(o)
    sc.render.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.max_bounces = "CYCLES", "CPU", 80, 5
    sc.render.bake.target = "VERTEX_COLORS"
    sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True
    sc.render.bake.use_pass_color = False
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.bake(type="DIFFUSE")
    z = np.empty(n * 16, np.float32)
    me.color_attributes["panggang"].data.foreach_get("color", z)
    z = z.reshape(n, 4, 4)[..., :3].astype(float)
    nm = np.cross(P[:, 1] - P[:, 0], P[:, 3] - P[:, 0])
    luas = np.linalg.norm(nm, axis=1)
    nm = np.repeat(np.round(nm / (luas[:, None] + 1e-12), 1)[:, None] * ~halus[:, None, None], 4, 1).reshape(-1, 3)
    _, kb = np.unique(np.concatenate([np.round(P.reshape(-1, 3), 3), nm], 1), axis=0, return_inverse=True)
    kb = kb.ravel()
    z = (np.stack([np.bincount(kb, z[..., i].ravel()) for i in range(3)], 1) / np.bincount(kb)[:, None])[kb].reshape(n, 4, 3)
    z = np.maximum(np.where(luas[:, None, None] < 0.02, 0.6 * z + 0.4 * z.mean(1, keepdims=True), z), 0.30 * z.max(1, keepdims=True))
    terang = np.median(z[(nm.reshape(n, 4, 3)[:, 0, 1] < -0.9) & (P[:, :, 1].max(1) < 0.02)].mean(2)) if n else 1.0
    # lantai dan plafon di tepi petak memakai cahaya petak kosong, supaya sambungan antarpetak tidak terlihat
    q = P.reshape(-1, 3)
    dt = (G.repeat(4) < 0) & ((np.abs(q[:, 1]) < 1e-4) | (np.abs(q[:, 1] - s.H) < 1e-4))
    zf = z.reshape(-1, 3)
    if nama == "kosong":
        KOSONG[tema, s.H] = {(round(a[0], 2), round(a[2], 2), a[1] > 1): v for a, v, k_ in zip(q, zf, dt) if k_}
        return
    if (tema, s.H) not in KOSONG:
        panggang(tema, "kosong", s.H)
    dsr = KOSONG[tema, s.H]
    for i_ in np.flatnonzero(dt):
        a = q[i_]
        w_ = min(a[0] + 3, 3 - a[0], a[2], 6 - a[2]) / 0.9
        b_ = dsr.get((round(a[0], 2), round(a[2], 2), a[1] > 1))
        if w_ < 1 and b_ is not None:
            w_ = w_ * w_ * (3 - 2 * w_)
            zf[i_] = zf[i_] * w_ + b_ * (1 - w_)
    kemas_petak(tema, nama, s, P, U, C, N, kc, kl, G, cg, hal, z, terang)


KOSONG = {}


def kemas_petak(tema, nama, s, P, U, C, N, kc, kl, G, cg, hal, z, terang):
    n = len(P)
    z = z * SKALA[s.H > 3]
    ny = N[:, None, None]
    A_ = C * np.where(ny > 0, ny, z)
    B_ = np.zeros((n, 4, 4))                                      # kilap, nyala, pusat benda x dan z (benda digeser utuh, sisanya ditarik)
    B_[..., 0], B_[..., 1] = kl[:, None], np.clip(ny[..., 0], 0, 1)
    pg = np.where((G >= 0)[:, None, None], cg[G][:, None], P[..., [0, 2]])
    B_[..., 2], B_[..., 3] = (pg[..., 0] + 3) / 6, pg[..., 1] / 6
    f = lambda a: (np.sqrt(np.clip(a / 4.0, 0, 1)) * 255 + 0.5).astype(np.uint8)
    a8, b8 = f(A_), np.round(np.clip(B_, 0, 1) * 255).astype(np.uint8)
    pos = np.stack([P[..., 0], P[..., 1], -P[..., 2]], -1)
    k = np.concatenate([np.round(pos.reshape(-1, 3), 4), np.round(U.reshape(-1, 2), 5), a8.reshape(-1, 3) // 3, b8.reshape(-1, 4)], 1)
    _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    t = np.arange(4 * n).reshape(-1, 4)
    t = np.stack([t[:, [0, 2, 1]], t[:, [0, 3, 2]]], 1).reshape(-1, 3)
    np.savez_compressed(f"/tmp/gd/{tema}.{nama}.npz", v=pos.reshape(-1, 3)[i], uv=U.reshape(-1, 2)[i], a=a8.reshape(-1, 3)[i], b=b8.reshape(-1, 4)[i], f=inv.ravel()[t], kaca=int((~kc).sum()) * 6, halang=json.dumps(hal), orang=json.dumps([[*o, *([round(float(v), 2) for v in cg[s.ok[i]]] if i in s.ok else [99, 99])] for i, o in enumerate(s.orang)]))
    print(tema, nama, "titik", len(i), "segitiga", 2 * n, "kaca", 2 * int(kc.sum()), "terang lantai %.3f" % terang, "orang", len(s.orang), flush=True)


SKALA = {True: 0.34, False: 0.44}                                   # cahaya Cycles ke satuan game; sama untuk semua petak supaya sambungannya tidak belang


def kemas(folder):
    J, o, isi = [], 0, []
    for tema in TEMA:
        for nama in LOBI + KANTOR + PINTU:
            q = np.load(f"/tmp/gd/{tema}.{nama}.npz")
            J.append({"tema": tema, "nama": nama, "o": o, "v": len(q["v"]), "i": int(q["f"].size), "kaca": int(q["kaca"]), "halang": json.loads(str(q["halang"])), "orang": json.loads(str(q["orang"]))})
            for x in ((np.round(q["v"] * 4096) / 4096).astype("<f4"), (np.round(q["uv"] * 16384) / 16384).astype("<f4"), np.pad(q["a"], ((0, 0), (0, 1)), constant_values=255), q["b"], q["f"].ravel().astype("<i4")):
                b = np.ascontiguousarray(x).tobytes()
                isi.append(b)
                o += len(b)
    open(os.path.join(folder, "Gedung.bin"), "wb").write(gzip.compress(b"".join(isi), 9, mtime=0))
    json.dump({"besar": o, "petak": J}, open(os.path.join(folder, "Gedung.json"), "w"), separators=(",", ":"))
    print("byte", o, os.path.getsize(os.path.join(folder, "Gedung.bin")))


def foto(keluar, daftar, letak, S=720):
    """Beberapa petak berjajar di sumbu x seperti di game."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    im = bpy.data.images.load(os.path.join(ASET, "T_Gedung.webp"))
    for no, nm in enumerate(daftar):
        q = np.load(f"/tmp/gd/{nm}.npz")
        fa = q["f"][:int(q["kaca"]) // 3]
        me = bpy.data.meshes.new("t")
        me.from_pydata((q["v"] * [1, 1, -1] + [no * 6.0, 0, 0])[:, [0, 2, 1]].tolist(), [], fa.tolist())
        f = fa.ravel()
        me.uv_layers.new(name="u").data.foreach_set("uv", (q["uv"][f] * [1, -1] + [0, 1]).astype(np.float32).ravel())
        a = (q["a"] / 255.0) ** 2 * 4.0
        me.color_attributes.new("c", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate([a, np.ones((len(a), 1))], 1).astype(np.float32).ravel())
        sc.collection.objects.link(bpy.data.objects.new("t", me))
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        t = m.node_tree
        t.nodes.clear()
        o, e, h, k, x = (t.nodes.new("ShaderNode" + n) for n in ("OutputMaterial", "Emission", "TexImage", "VertexColor", "Mix"))
        h.image, k.layer_name, x.data_type, x.blend_type = im, "c", "RGBA", "MULTIPLY"
        x.inputs[0].default_value = 1.0
        t.links.new(h.outputs[0], x.inputs[6]), t.links.new(k.outputs[0], x.inputs[7]), t.links.new(x.outputs[2], e.inputs[0]), t.links.new(e.outputs[0], o.inputs[0])
        me.materials.append(m)
    from mathutils import Vector
    cd = bpy.data.cameras.new("K")
    co = bpy.data.objects.new("K", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    p, s_ = Vector((letak[0], letak[2], letak[1])), Vector((letak[3], letak[5], letak[4]))
    co.location, co.rotation_euler, cd.lens = p, (s_ - p).to_track_quat("-Z", "Y").to_euler(), letak[6]
    sc.render.resolution_x, sc.render.resolution_y = S * 16 // 9, S
    sc.render.engine, sc.cycles.device, sc.cycles.samples, sc.cycles.max_bounces = "CYCLES", "CPU", 20, 0
    sc.view_settings.view_transform = "Standard"
    sc.render.filepath = keluar
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    os.makedirs("/tmp/gd", exist_ok=True)
    if sys.argv[1] == "panggang":
        for q in sys.argv[2].split(",") if len(sys.argv) > 2 else [f"{t}.{n}" for t in TEMA for n in LOBI + KANTOR + PINTU]:
            panggang(*q.split("."))
    elif sys.argv[1] == "kemas":
        kemas(sys.argv[2])
    else:
        foto(sys.argv[2], sys.argv[3].split(","), [float(x) for x in sys.argv[4].split(",")])
