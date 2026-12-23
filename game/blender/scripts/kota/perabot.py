"""Perabot jalan kota: pengganti benda sederhana dari peta web, dengan titik asal, arah, dan ukuran luar yang sama.

python -I perabot.py <folder>      menulis Perabot.glb dan Perabot.blend
Rancangan sendiri menurut ukuran umum benda jalan; tanpa merek atau lambang kota mana pun.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

from benda import BAJA, BETON, CAT, KACA, KAIN, KARET, KAYU, KROM, NYALA, TUANG, Benda, simpan

HITAM, HIJAU = (34, 36, 38), (28, 52, 42)


def lampu(r):
    """Tiang lampu jalan 8,2 m (lensa menyalanya tetap set i415 dari peta, setinggi 7,75 m): alas besi tuang, tiang tirus beralur, lengan lengkung, kepala lampu pipih."""
    m = Benda("lampu", r)
    m.warna = (70, 74, 74)
    m.bubut([(0.27, 0), (0.27, 0.05), (0.235, 0.09), (0.225, 0.16), (0.205, 0.20), (0.195, 0.52), (0.215, 0.56), (0.215, 0.60), (0.15, 0.68), (0.13, 0.78), (0.135, 0.82), (0.108, 0.90)], CAT, 24)
    if r:
        for i in range(8):                                   # baut dan panel alas
            a = i * math.pi / 4
            m.bubut([(0.018, 0.05), (0.018, 0.075), (0.001, 0.08)], BAJA, 6, (0.248 * math.cos(a), 0, 0.248 * math.sin(a)))
        m.kotak(-0.07, 0.07, 0.27, 0.47, 0.19, 0.205, CAT, 0.006, "z")
    n = 12 if r else 6                                       # tiang bersegi 12 yang mengecil
    m.bubut([(0.102, 0.88), (0.062, 7.62)], CAT, n * 3 if not r else n, sisi=True)
    m.bubut([(0.075, 7.58), (0.085, 7.62), (0.085, 7.70), (0.05, 7.76), (0.035, 7.92), (0.001, 7.96)], CAT, 14)
    t = np.linspace(0, 1, 9)
    J = np.stack([0 * t, 7.55 + 0.30 * np.sin(t * math.pi / 2), 0.02 + 1.34 * t], 1)
    m.pipa(J, np.linspace(0.036, 0.026, 9), CAT, 10)
    m.pipa([(0, 7.30, 0.05), (0, 7.58, 0.34), (0, 7.74, 0.52)], 0.014, CAT, 6)
    # kepala lampu: badan pipih melebar di depan
    zz = np.array([1.18, 1.24, 1.32, 1.45, 1.60, 1.72, 1.79, 1.81])
    lb = np.array([0.045, 0.07, 0.12, 0.165, 0.178, 0.165, 0.12, 0.04])
    ta = np.array([0.045, 0.055, 0.075, 0.085, 0.080, 0.065, 0.045, 0.02])
    a = np.linspace(0, math.pi, 9)
    P = np.stack([np.stack([lb[i] * np.cos(a), 7.79 + ta[i] * 1.4 * np.sin(a) ** 0.8, 0 * a + zz[i]], 1) for i in range(8)])
    m.warna = (96, 100, 100)
    m.grid(P, CAT, balik=True)
    B = np.stack([np.stack([[-lb[i], 7.79, zz[i]], [lb[i], 7.79, zz[i]]]) for i in range(8)])
    m.grid(B, CAT, balik=False)
    return m


def bangku(r):
    """Bangku taman: bilah kayu, kaki besi tuang melengkung, sandaran lengan."""
    m = Benda("bangku", r)
    for i, (z, y, rot) in enumerate([(-0.17, 0.445, 0.05), (-0.085, 0.438, 0.02), (0.0, 0.436, 0.0), (0.085, 0.44, -0.03), (0.17, 0.452, -0.12)]):
        m.di((0, y, z), pitch=rot)
        m.warna = [(128, 84, 50), (120, 78, 46), (134, 90, 54), (124, 82, 50), (130, 86, 52)][i]
        m.kotak(-0.9, 0.9, -0.018, 0.018, -0.036, 0.036, KAYU, 0.006, "")
    for i, (y, z) in enumerate([(0.56, -0.225), (0.665, -0.243), (0.77, -0.262), (0.87, -0.285)]):
        m.di((0, y, z), pitch=-0.18)
        m.warna = [(126, 82, 50), (120, 80, 48), (132, 88, 54), (122, 80, 46)][i]
        m.kotak(-0.9, 0.9, -0.040, 0.040, -0.016, 0.016, KAYU, 0.006, "")
    m.di()
    m.warna = HITAM
    for x in (-0.80, 0.0, 0.80) if r else (-0.8, 0.8):
        k = lambda J, w=0.017: m.pipa([(x, y, z) for z, y in J], w, TUANG, 8)
        k([(0.24, 0.0), (0.215, 0.10), (0.20, 0.25), (0.205, 0.40), (0.19, 0.425), (0.10, 0.415), (0.0, 0.412), (-0.10, 0.415), (-0.19, 0.43), (-0.225, 0.52), (-0.262, 0.72), (-0.305, 0.915)])
        k([(-0.28, 0.0), (-0.235, 0.12), (-0.20, 0.28), (-0.19, 0.42)])
        k([(0.20, 0.13), (0.0, 0.20), (-0.23, 0.13)], 0.012)
        for z in (0.24, -0.28):
            m.kotak(x - 0.035, x + 0.035, 0, 0.012, z - 0.04, z + 0.04, TUANG, 0.004, "y")
        if x:
            k([(0.205, 0.40), (0.225, 0.52), (0.21, 0.635), (0.14, 0.665), (-0.05, 0.66), (-0.245, 0.655)], 0.015)
    return m


def sampah(r):
    """Tempat sampah baja berbilah dengan tudung kubah dan ember dalam."""
    m = Benda("sampah", r)
    m.warna = HIJAU
    n = 26 if r else 10
    m.warna = (18, 20, 20)
    m.bubut([(0.215, 0.05), (0.225, 0.80)], KARET, 18)
    m.warna = HIJAU
    for i in range(n):
        a = 2 * math.pi * i / n
        m.di((0.25 * math.cos(a), 0, 0.25 * math.sin(a)), yaw=-a)
        m.kotak(-0.006, 0.006, 0.05, 0.84, -0.019 if r else -0.055, 0.019 if r else 0.055, CAT, 0.003 if r else 0, "yY")
    m.di()
    for y0, y1, q in ((0.03, 0.075, 0.262), (0.42, 0.45, 0.262), (0.80, 0.86, 0.270)):
        m.bubut([(0.235, y0), (q, y0), (q + 0.004, (y0 + y1) / 2), (q, y1), (0.225, y1)], CAT, 28)
    for a in (0.8, 2.36, 3.93, 5.5):
        m.batang((0.24 * math.cos(a), 0.86, 0.24 * math.sin(a)), (0.22 * math.cos(a), 1.02, 0.22 * math.sin(a)), 0.009, CAT)
    m.bubut([(0.275, 0.99), (0.285, 1.0), (0.27, 1.03), (0.20, 1.075), (0.10, 1.10), (0.001, 1.108)], CAT, 28)
    m.bubut([(0.001, 0.985), (0.275, 0.99)], CAT, 28)
    for a in (0.5, 2.6, 4.7):
        m.kotak(0.2 * math.cos(a) - 0.02, 0.2 * math.cos(a) + 0.02, 0, 0.035, 0.2 * math.sin(a) - 0.02, 0.2 * math.sin(a) + 0.02, KARET, 0.004, "y")
    return m


def hidran(r):
    """Hidran kebakaran tong basah: alas flens berbaut, badan beralur, tutup kubah, dua keluaran samping dan satu besar."""
    m = Benda("hidran", r)
    m.warna = (150, 34, 26)
    m.bubut([(0.165, 0), (0.165, 0.035), (0.160, 0.04), (0.125, 0.045), (0.118, 0.07), (0.112, 0.10), (0.108, 0.47), (0.115, 0.485), (0.150, 0.49), (0.152, 0.52), (0.146, 0.525), (0.135, 0.53),
             (0.128, 0.56), (0.108, 0.61), (0.075, 0.645), (0.040, 0.66), (0.038, 0.675), (0.030, 0.68)], CAT, 28)
    if r:
        for i in range(8):
            a = (i + 0.5) * math.pi / 4
            for y, q in ((0.036, 0.143), (0.52, 0.135)):
                m.warna = (120, 116, 108)
                m.bubut([(0.013, y), (0.013, y + 0.014), (0.008, y + 0.018), (0.001, y + 0.018)], BAJA, 6, (q * math.cos(a), 0, q * math.sin(a)))
        m.warna = (150, 34, 26)
        for i in range(12):                                  # alur tegak di badan
            a = i * math.pi / 6
            m.batang((0.107 * math.cos(a), 0.12, 0.107 * math.sin(a)), (0.107 * math.cos(a), 0.45, 0.107 * math.sin(a)), 0.006, CAT, 5)
    m.warna = (160, 152, 128)
    m.bubut([(0.021, 0.68), (0.021, 0.715), (0.001, 0.718)], CAT, 5, sisi=True)
    for sg in (-1, 1):                                       # keluaran samping
        m.di((sg * 0.10, 0.37, 0), roll=-sg * math.pi / 2)
        m.warna = (150, 34, 26)
        m.bubut([(0.062, 0.0), (0.054, 0.03), (0.054, 0.055), (0.066, 0.06), (0.066, 0.075)], CAT, 18)
        m.warna = (160, 152, 128)
        m.bubut([(0.064, 0.075), (0.064, 0.105), (0.056, 0.118), (0.02, 0.122), (0.02, 0.142), (0.001, 0.144)], CAT, 12)
    m.di((0, 0.30, 0.09), pitch=math.pi / 2)
    m.warna = (150, 34, 26)
    m.bubut([(0.086, 0.0), (0.076, 0.03), (0.076, 0.06), (0.090, 0.066), (0.090, 0.085)], CAT, 22)
    m.warna = (160, 152, 128)
    m.bubut([(0.088, 0.085), (0.088, 0.120), (0.076, 0.135), (0.024, 0.140), (0.024, 0.165), (0.001, 0.167)], CAT, 14)
    m.di()
    m.warna = (60, 60, 60)
    if r:                                                    # rantai tutup
        for sg in (-1, 1):
            t = np.linspace(0, 1, 9)
            m.pipa(np.stack([sg * (0.11 + 0.09 * t), 0.30 - 0.10 * np.sin(t * math.pi) + 0.05 * t, 0.045 + 0 * t], 1), 0.004, BAJA, 5)
    return m


def kisi_pohon(r):
    """Kisi besi tuang di pangkal pohon: 1,4 x 1,4 m, celah melingkar."""
    m = Benda("kisi_pohon", r)
    m.warna = (52, 46, 40)
    b, t = 0.70, 0.028
    for q in ((-b, b, -b, -b + 0.05), (-b, b, b - 0.05, b), (-b, -b + 0.05, -b + 0.05, b - 0.05), (b - 0.05, b, -b + 0.05, b - 0.05)):
        m.kotak(q[0], q[1], 0.0, t, q[2], q[3], TUANG, 0.005, "y")
    for rr in ((0.26, 0.33, 0.40, 0.47, 0.54, 0.61) if r else (0.3, 0.45, 0.6)):
        n = 40 if r else 14
        a = np.linspace(0, 2 * math.pi, n + 1)
        w = 0.018 if r else 0.045
        P = np.stack([np.stack([(rr - w) * np.cos(-a), 0 * a + t - 0.004, (rr - w) * np.sin(-a)], 1), np.stack([(rr + w) * np.cos(-a), 0 * a + t - 0.004, (rr + w) * np.sin(-a)], 1)])
        m.grid(P[::-1], TUANG, np.broadcast_to([0, 1.0, 0], P.shape))
    for i in range(16):
        a = 2 * math.pi * i / 16
        q = min(0.67 / max(abs(math.cos(a)), abs(math.sin(a))), 0.93)
        m.di((0, 0, 0), yaw=a)
        m.kotak(0.24, q, 0.004, t, -0.012, 0.012, TUANG, 0, "y")
    m.di()
    m.warna = (40, 30, 22)
    m.segi([(-0.66, 0.004, 0.66), (0.66, 0.004, 0.66), (0.66, 0.004, -0.66), (-0.66, 0.004, -0.66)], KARET, (0, 1, 0))
    return m


def pasak(r):
    """Dua pasak kayu dan tali penyangga pohon muda."""
    m = Benda("pasak", r)
    for sg in (-1, 1):
        m.warna = (142, 112, 76)
        m.bubut([(0.033, -0.05), (0.034, 1.0), (0.031, 2.0), (0.024, 2.05), (0.001, 2.055)], KAYU, 10, (sg * 0.53, 0, 0))
        m.warna = (40, 40, 40)
        for z in (-0.02, 0.02):
            m.pipa([(sg * 0.54, 1.56, z), (sg * 0.34, 1.545, z * 1.6), (sg * 0.12, 1.55, z * 2.6)], 0.010, KARET, 6)
    m.warna = (142, 112, 76)
    m.di((0, 1.92, 0.035))
    m.kotak(-0.60, 0.60, -0.03, 0.03, -0.012, 0.012, KAYU, 0.004, "")
    return m


def kotak_surat(r):
    """Kotak surat jalan berkaki empat dengan atap lengkung."""
    m = Benda("kotak_surat", r)
    m.warna = (30, 56, 104)
    b = 0.012
    m.kotak(-0.25, 0.25, 0.32, 1.08, -0.22, 0.22, CAT, 0.014, "Y")
    a = np.linspace(0, math.pi, 15 if r else 7)
    P = np.stack([np.stack([0 * a + x, 1.08 + 0.235 * np.sin(a), 0.22 * np.cos(a)], 1) for x in (-0.25, 0.25)])
    m.grid(P, CAT, balik=False)
    for x, sg in ((-0.25, -1), (0.25, 1)):
        q = np.stack([0 * a + x, 1.08 + 0.235 * np.sin(a), 0.22 * np.cos(a)], 1)
        m.segi(q if sg < 0 else q[::-1], CAT, (sg, 0, 0))
    for x in (-0.255, 0.255):                                # lis tepi
        m.pipa(np.stack([0 * a + x, 1.08 + 0.238 * np.sin(a), 0.223 * np.cos(a)], 1), 0.009, CAT, 6)
    m.warna = (24, 44, 84)
    m.kotak(-0.17, 0.17, 0.92, 1.04, 0.215, 0.245, CAT, 0.012, "z")
    m.warna = (150, 152, 154)
    m.kotak(-0.11, 0.11, 0.965, 0.985, 0.245, 0.272, BAJA, 0.006, "z")
    m.warna = (214, 214, 208)
    m.kotak(-0.12, 0.12, 0.66, 0.80, 0.219, 0.222, CAT, 0.002, "z")
    m.warna = (30, 56, 104)
    m.kotak(-0.20, 0.20, 0.38, 0.62, 0.219, 0.228, CAT, 0.006, "z")
    for x in (-0.20, 0.20):
        for z in (-0.17, 0.17):
            m.kotak(x - 0.024, x + 0.024, 0, 0.33, z - 0.024, z + 0.024, CAT, 0.006, "yY")
            m.kotak(x - 0.045, x + 0.045, 0, 0.012, z - 0.045, z + 0.045, CAT, 0.004, "y")
    return m


def panel(r):
    """Lemari listrik trotoar: dua pintu, kisi udara, gagang, atap miring."""
    m = Benda("panel", r)
    m.warna = (150, 148, 142)
    m.kotak(-0.5, 0.5, 0, 0.08, -0.28, 0.28, BETON, 0.012, "y")
    m.warna = (104, 118, 108)
    m.kotak(-0.45, 0.45, 0.08, 1.28, -0.22, 0.22, CAT, 0.010, "y")
    m.di((0, 1.28, 0), pitch=0.03)
    m.kotak(-0.48, 0.48, 0, 0.055, -0.25, 0.25, CAT, 0.012, "")
    m.di()
    for sg in (-1, 1):
        x0, x1 = (sg * 0.225 - 0.205, sg * 0.225 + 0.205)
        m.kotak(x0, x1, 0.13, 1.23, 0.22, 0.232, CAT, 0.006, "z")
        if r:
            for y0 in (0.22, 0.98):
                for i in range(6):
                    y = y0 + i * 0.026
                    m.di((sg * 0.225, y, 0.234), pitch=-0.6)
                    m.kotak(-0.14, 0.14, -0.008, 0.008, -0.004, 0.004, CAT, 0.0, "")
            m.di()
        m.warna = (150, 152, 152)
        m.kotak(sg * 0.055 - 0.011, sg * 0.055 + 0.011, 0.62, 0.76, 0.232, 0.262, BAJA, 0.005, "z")
        m.warna = (104, 118, 108)
        for y in (0.26, 1.10):
            m.bubut([(0.012, y - 0.045), (0.012, y + 0.045)], CAT, 8, (sg * 0.44, 0, 0.226))
    return m


def sinyal(r):
    """Tiang sinyal: alas segi delapan, tiang, lengan, kepala tiga lampu berpelat belakang, kepala pejalan kaki, papan nama jalan."""
    m = Benda("sinyal", r)
    m.warna = (64, 72, 66)
    m.bubut([(0.20, 0), (0.20, 0.03), (0.17, 0.05), (0.155, 0.28), (0.12, 0.33)], CAT, 16)
    m.bubut([(0.105, 0.30), (0.075, 6.0), (0.08, 6.02), (0.05, 6.09), (0.001, 6.10)], CAT, 16)
    t = np.linspace(0, 1, 8)
    m.pipa(np.stack([0 * t, 5.70 + 0.32 * np.sqrt(t), 0.05 + 4.85 * t], 1), np.linspace(0.062, 0.036, 8), CAT, 10)
    m.batang((0, 5.98, 4.88), (0, 5.66, 4.90), 0.02, CAT)
    m.warna = (34, 38, 34)
    for y in (4.90, 5.20, 5.50):
        m.kotak(-0.165, 0.165, y - 0.145, y + 0.145, 4.76, 5.04, CAT, 0.022, "")
        for z, sg in ((4.76, -1), (5.04, 1)):                # tudung lampu
            m.di((0, y, z), yaw=0 if sg > 0 else math.pi)
            a = np.linspace(-0.25 * math.pi, 1.25 * math.pi, 13 if r else 6)
            P = np.stack([np.stack([0.118 * np.cos(a), 0.118 * np.sin(a), 0 * a], 1), np.stack([0.118 * np.cos(a), 0.118 * np.sin(a), 0.10 + 0.07 * np.sin(a)], 1)])
            m.grid(P, CAT, balik=False)
            m.grid(P * [0.96, 0.96, 1], CAT, balik=True)
            m.di()
    m.warna = (28, 30, 28)
    for z in (4.755, 5.045):
        m.kotak(-0.29, 0.29, 4.62, 5.78, z - 0.003, z + 0.003, CAT, 0, "")
    m.warna = (34, 38, 34)
    m.kotak(0.12, 0.40, 2.22, 2.98, -0.12, 0.12, CAT, 0.02, "")
    m.kotak(0.06, 0.14, 2.32, 2.38, -0.03, 0.03, CAT, 0.0, "")
    m.kotak(0.06, 0.14, 2.82, 2.88, -0.03, 0.03, CAT, 0.0, "")
    m.warna = (206, 176, 60)
    m.kotak(-0.05, 0.05, 1.08, 1.30, 0.09, 0.14, CAT, 0.01, "z")
    m.warna = (150, 152, 152)
    m.bubut([(0.027, 0), (0.024, 0.012), (0.001, 0.016)], BAJA, 14, (0, 1.17, 0.14), "z")
    for (y, yaw) in ((3.60, 0.0), (3.95, math.pi / 2)):
        m.di((0, y, 0) if yaw == 0 else (0, y, 0), yaw=yaw)
        m.warna = (190, 192, 188)
        m.kotak(-0.67, 0.67, -0.15, 0.15, 0.105, 0.112, CAT, 0.0, "")
        m.warna = (26, 82, 58)
        m.kotak(-0.655, 0.655, -0.135, 0.135, 0.112, 0.114, CAT, 0.0, "z")
        m.kotak(-0.655, 0.655, -0.135, 0.135, 0.103, 0.105, CAT, 0.0, "Z")
    m.di()
    return m


def _tangga_darurat(m, r, tangga):
    """Balkon tangga darurat 5 x 1,2 m: lantai bilah, pagar, siku penyangga; tangga miring ke lantai atas."""
    w, d = 2.5, 1.2
    m.warna = (30, 31, 33)
    z0 = 0.04
    for x in np.arange(-w, w + 0.01, 0.10 if r else 0.42):   # bilah lantai
        m.kotak(x - 0.019 if r else x - 0.1, x + 0.019 if r else x + 0.1, -0.006, 0.006, z0, d, CAT, 0, "")
    for z in (z0 + 0.03, 0.62, d - 0.02):
        m.kotak(-w, w, -0.045, -0.006, z - 0.02, z + 0.02, CAT, 0, "")
    for x in (-w, w):
        m.kotak(x - 0.02, x + 0.02, -0.045, 0.006, z0, d, CAT, 0, "")
        m.batang((x, -0.03, d - 0.05), (x, -0.62, 0.03), 0.014, CAT)          # siku
        m.batang((x, -0.62, 0.03), (x, 0.0, 0.03), 0.014, CAT)
    if r:
        m.batang((0, -0.03, d - 0.05), (0, -0.62, 0.03), 0.014, CAT)
    for y, q in ((1.0, 0.016), (0.52, 0.010)):
        m.batang((-w, y, d), (w, y, d), q, CAT)
        for x in (-w, w):
            m.batang((x, y, 0.03), (x, y, d), q, CAT)
    for x in (-w, 0, w):
        m.batang((x, 0, d), (x, 1.0, d), 0.014, CAT)
    if r:
        for x in np.arange(-w + 0.125, w, 0.125):
            m.batang((x, 0.0, d), (x, 1.0, d), 0.0065, CAT, 4)
        for x in (-w, w):
            for z in np.arange(0.16, d, 0.125):
                m.batang((x, 0.0, z), (x, 1.0, z), 0.0065, CAT, 4)
    if tangga:
        s = tangga
        x0, x1, h = -1.55 * s, 1.35 * s, 3.2
        for z in (0.50, 1.02):
            m.di()
            J = [(x0, 0.0, z), (x1, h, z)]
            m.pipa(J, 0.020, CAT, 4)
            m.pipa([(x0, 0.86, z), (x1, h + 0.86, z)], 0.011, CAT, 5)
            for t in (0.02, 0.35, 0.68, 0.98):
                q = np.array(J[0]) + (np.array(J[1]) - J[0]) * t
                m.batang(q, q + [0, 0.86, 0], 0.009, CAT, 4)
        n = 13 if r else 7
        for i in range(n):
            t = (i + 0.7) / n
            x, y = x0 + (x1 - x0) * t, h * t
            m.kotak(x - 0.09, x + 0.09, y - 0.008, y + 0.008, 0.50, 1.02, CAT, 0, "")
    return m


def tangga_a(r):
    return _tangga_darurat(Benda("tangga_a", r), r, 1)


def tangga_b(r):
    return _tangga_darurat(Benda("tangga_b", r), r, -1)


def tangga_t(r):
    return _tangga_darurat(Benda("tangga_t", r), r, 0)


def tangga_turun(r):
    """Tangga lipat gantung di balkon terbawah."""
    m = Benda("tangga_turun", r)
    m.warna = (30, 31, 33)
    for x in (-0.22, 0.22):
        m.kotak(x - 0.006, x + 0.006, -2.2, 0.9, 1.03, 1.07, CAT, 0, "")
    for y in np.arange(-2.05, 0.8, 0.30):
        m.batang((-0.22, y, 1.05), (0.22, y, 1.05), 0.011, CAT, 5)
    for x in (-0.25, 0.25):
        m.kotak(x - 0.008, x + 0.008, -0.05, 0.05, 1.0, 1.10, CAT, 0, "")
    return m


def ac(r):
    """Pendingin ruangan jendela: kisi belakang, sisi berlubang, siku penyangga."""
    m = Benda("ac", r)
    m.warna = (196, 190, 174)
    m.kotak(-0.33, 0.33, 0.0, 0.42, -0.10, 0.40, CAT, 0.012, "z")
    m.warna = (70, 72, 72)
    m.kotak(-0.29, 0.29, 0.045, 0.375, 0.40, 0.404, KARET, 0, "z")
    m.warna = (170, 168, 158)
    for y in np.arange(0.06, 0.37, 0.024 if r else 0.08):
        m.kotak(-0.29, 0.29, y, y + 0.007, 0.404, 0.412, BAJA, 0, "z")
    m.warna = (60, 60, 58)
    for sg in (-1, 1):
        if r:
            for i in range(7):
                z = 0.08 + i * 0.038
                m.kotak(sg * 0.331 - 0.001, sg * 0.331 + 0.001, 0.10, 0.32, z, z + 0.014, KARET, 0, "")
        m.warna = (120, 118, 110)
        m.batang((sg * 0.27, 0.0, 0.36), (sg * 0.27, -0.30, 0.0), 0.010, CAT)
        m.kotak(sg * 0.27 - 0.012, sg * 0.27 + 0.012, -0.012, 0.0, 0.0, 0.38, CAT, 0, "")
        m.warna = (60, 60, 58)
    return m


def awning(r):
    """Tenda kain toko, lebar satuan 1 m (ditarik oleh skala instans): kain miring sedikit melendut, valans bergelombang, rangka pipa."""
    m = Benda("awning", r)
    m.warna = (255, 255, 255)
    u = np.linspace(-0.5, 0.5, 13 if r else 3)
    t = np.linspace(0, 1, 7 if r else 2)
    P = np.zeros((len(t), len(u), 3))
    for j, q in enumerate(t):
        lendut = 0.018 * math.sin(math.pi * q) * (0.5 + 0.5 * np.cos(u * 2 * math.pi * 4))
        P[j] = np.stack([u, 0.0 - 0.62 * q - 0.035 * math.sin(math.pi * q) - lendut, 0 * u + 0.02 + 1.08 * q], 1)
    m.grid(P, KAIN, balik=True)
    m.grid(P - [0, 0.006, 0], KAIN, balik=False)
    n = 41 if r else 9                                       # valans berlekuk
    u = np.linspace(-0.5, 0.5, n)
    lk = 0.17 + 0.045 * np.abs(np.sin(u * math.pi * 10))
    z = 1.10 + 0.012 * np.sin(u * 40)
    V = np.stack([np.stack([u, 0 * u - 0.62, 0 * u + 1.10], 1), np.stack([u, -0.62 - lk, z], 1)])
    m.grid(V, KAIN, balik=True)
    m.grid(V - [0, 0, 0.006], KAIN, balik=False)
    for sg in (-1, 1):                                       # sisi segitiga
        q = np.array([(sg * 0.5, 0.0, 0.02), (sg * 0.5, -0.62, 0.02), (sg * 0.5, -0.62, 1.10)])
        m.segi(q if sg < 0 else q[::-1], KAIN)
        q = q - [sg * 0.004, 0, 0]
        m.segi(q[::-1] if sg < 0 else q, KAIN)
        m.warna = (90, 92, 92)
        m.batang((sg * 0.485, -0.62, 0.0), (sg * 0.485, -0.615, 1.09), 0.012, BAJA)
        m.warna = (255, 255, 255)
    m.warna = (90, 92, 92)
    m.batang((-0.5, -0.622, 1.092), (0.5, -0.622, 1.092), 0.012, BAJA)
    return m


def papan_gantung(r):
    """Papan nama tegak lurus dinding: kotak lampu berbingkai di dua lengan."""
    m = Benda("papan_gantung", r)
    m.warna = (255, 255, 255)
    m.kotak(-0.055, 0.055, 0.04, 1.46, 0.14, 0.96, CAT, 0.014, "")
    m.warna = (40, 42, 44)
    for q in ((0.0, 0.05, 0.12, 0.98), (1.45, 1.50, 0.12, 0.98), (0.0, 1.5, 0.12, 0.15), (0.0, 1.5, 0.95, 0.98)):
        m.kotak(-0.066, 0.066, q[0], q[1], q[2], q[3], CAT, 0.006, "")
    for y in (0.22, 1.28):
        m.batang((0, y, 0.0), (0, y, 0.14), 0.018, CAT, 8)
        m.kotak(-0.05, 0.05, y - 0.07, y + 0.07, 0.0, 0.012, CAT, 0.004, "z")
    return m


def tiang_bohlam(r):
    m = Benda("tiang_bohlam", r)
    m.warna = (38, 40, 42)
    m.bubut([(0.10, 0), (0.10, 0.02), (0.075, 0.05), (0.045, 0.09), (0.042, 0.5), (0.050, 0.52), (0.050, 0.56), (0.034, 0.60), (0.030, 3.18), (0.045, 3.20), (0.045, 3.24), (0.02, 3.30), (0.001, 3.31)], TUANG, 16)
    return m


def bohlam(r):
    m = Benda("bohlam", r)
    m.warna = (40, 40, 40)
    m.bubut([(0.022, 0.045), (0.022, 0.09), (0.004, 0.095)], KARET, 10)
    m.warna = (255, 214, 158)
    m.bubut([(0.001, -0.055), (0.022, -0.050), (0.036, -0.030), (0.040, -0.008), (0.034, 0.018), (0.022, 0.045)], NYALA, 14)
    return m


def saluran(r):
    """Mulut saluran air di tepi trotoar: balok besi tuang di kanstin dan kisi di aspal. Titik asal di muka kanstin, +z ke jalan."""
    m = Benda("saluran", r)
    m.warna = (70, 58, 48)
    m.kotak(-0.62, 0.62, 0.10, 0.158, -0.24, 0.012, TUANG, 0.012, "y")
    m.warna = (10, 10, 10)
    m.segi([(-0.55, 0.0, 0.003), (0.55, 0.0, 0.003), (0.55, 0.10, 0.003), (-0.55, 0.10, 0.003)], KARET)
    m.warna = (62, 56, 50)
    for q in ((-0.62, 0.62, 0.02, 0.07), (-0.62, 0.62, 0.59, 0.64), (-0.62, -0.57, 0.07, 0.59), (0.57, 0.62, 0.07, 0.59)):
        m.kotak(q[0], q[1], -0.01, 0.012, q[2], q[3], TUANG, 0.004, "y")
    for x in np.arange(-0.52, 0.55, 0.075 if r else 0.15):
        m.kotak(x - 0.014 if r else x - 0.03, x + 0.014 if r else x + 0.03, -0.01, 0.010, 0.07, 0.59, TUANG, 0.003, "y")
    m.kotak(-0.57, 0.57, -0.01, 0.009, 0.315, 0.345, TUANG, 0.003, "y")
    m.warna = (6, 6, 6)
    m.segi([(-0.57, 0.002, 0.59), (0.57, 0.002, 0.59), (0.57, 0.002, 0.07), (-0.57, 0.002, 0.07)], KARET, (0, 1, 0))
    return m


def tutup_got(r):
    """Tutup lubang orang besi tuang bergaris tengah 66 cm dengan pola tonjolan."""
    m = Benda("tutup_got", r)
    m.warna = (74, 66, 58)
    m.bubut([(0.41, 0.002), (0.40, 0.010), (0.345, 0.011), (0.342, 0.004), (0.336, 0.004), (0.332, 0.011), (0.29, 0.012), (0.285, 0.008), (0.001, 0.008)], TUANG, 40)
    if r:
        for R, n in ((0.24, 22), (0.185, 17), (0.13, 12), (0.075, 7)):
            for i in range(n):
                a = 2 * math.pi * i / n
                m.di((R * math.cos(a), 0.008, R * math.sin(a)), yaw=-a)
                m.kotak(-0.018, 0.018, 0, 0.007, -0.020, 0.020, TUANG, 0.004, "y")
        m.di()
        m.warna = (8, 8, 8)
        for sg in (-1, 1):
            m.bubut([(0.014, 0.0135), (0.001, 0.0135)], KARET, 10, (sg * 0.262, 0, 0))
    return m


DAFTAR = [lampu, bangku, sampah, hidran, kisi_pohon, pasak, kotak_surat, panel, sinyal, tangga_a, tangga_b, tangga_t, tangga_turun, ac, awning, papan_gantung, tiang_bohlam, bohlam, saluran, tutup_got]
if __name__ == "__main__":
    simpan(sys.argv[1], "Perabot", DAFTAR, 48)
