"""Mahkota menara kota: penyekat mesin berkisi miring dan rangka baja terbuka, plus lampu tanda ketinggian.

python -I mahkota.py <folder>      menulis Mahkota.glb dan Mahkota.blend
Tiap mahkota memakai ukuran luar kotak aslinya di peta (DAFTAR_UKUR: lebar searah s, lebar searah za, tinggi); titik asal di tengah atap.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np

from benda import BAJA, CAT, KROM, NYALA, Benda, simpan

BESI, TERANG, GELAP, CAHAYA = (104, 110, 116), (150, 156, 160), (58, 61, 64), (255, 224, 178)


def sisi(W, D):
    """Empat sisi: (panjang, yaw, titik tengah tepi luar); di sistem sisi +z menghadap keluar, x sepanjang sisi."""
    return [(W, 0.0, (0, 0, D / 2)), (W, math.pi, (0, 0, -D / 2)), (D, math.pi / 2, (W / 2, 0, 0)), (D, -math.pi / 2, (-W / 2, 0, 0))]


def penyekat(nama, W, D, H):
    """Dinding penyekat peralatan atap: tiang baja, kisi aluminium miring, topi, penopang serong di dalam, satu pintu perawatan."""
    def buat(r):
        m = Benda(nama, r)
        for no, (L, yaw, o) in enumerate(sisi(W, D)):
            m.di(o, yaw)
            n = max(3, round(L / 2.4))
            xs = np.linspace(-L / 2 + 0.09, L / 2 - 0.09, n + 1)
            m.warna = BESI
            for x in xs:
                m.kotak(x - 0.07, x + 0.07, 0, H - 0.08, -0.36, -0.18, CAT, 0.012, "y")
                if r:
                    m.kotak(x - 0.16, x + 0.16, 0, 0.03, -0.46, -0.08, BAJA, 0.006, "y")
                    m.batang((x, H * 0.62, -0.30), (x, 0.05, -0.30 - H * 0.42), 0.045, CAT, 6)
            m.warna = TERANG
            jr = 0.24 if r else 1.0
            for x0, x1 in zip(xs[:-1], xs[1:]):
                pintu = no == 1 and abs((x0 + x1) / 2) < 1.3 and x0 <= 0 < x1
                for y in np.arange(0.35, H - 0.30, jr):
                    if pintu and y < 2.25:
                        continue
                    c, a = x0 + 0.05, x1 - 0.05
                    y1, z0, z1 = min(y + jr * 0.92, H - 0.16), -0.05, -0.19
                    m.segi([(c, y, z0), (a, y, z0), (a, y1, z1), (c, y1, z1)], CAT)       # muka luar bilah miring
                    if r:
                        m.segi([(a, y, z0 - 0.01), (c, y, z0 - 0.01), (c, y1, z1 - 0.01), (a, y1, z1 - 0.01)], CAT)
                        m.segi([(c, y - 0.03, z0), (a, y - 0.03, z0), (a, y, z0), (c, y, z0)], CAT)      # bibir bawah bilah
                if pintu:
                    m.warna = BESI
                    m.kotak(x0 + 0.07, x1 - 0.07, 0.04, 2.28, -0.16, -0.10, CAT, 0.01, "")
                    m.warna = GELAP
                    m.kotak(x1 - 0.34, x1 - 0.30, 0.98, 1.18, -0.10, -0.05, KROM, 0.008, "")
                    m.warna = TERANG
            m.warna = BESI
            m.kotak(-L / 2, L / 2, H - 0.16, H, -0.44, 0.0, CAT, 0.015, "")
            m.kotak(-L / 2, L / 2, 0.12, 0.26, -0.24, -0.02, CAT, 0.01, "")
            if r:
                m.kotak(-L / 2 + 0.1, L / 2 - 0.1, H * 0.5 - 0.05, H * 0.5 + 0.05, -0.32, -0.20, CAT, 0.008, "")
        return m
    return buat


def rangka(nama, W, D, H):
    """Rangka mahkota terbuka: empat kolom kotak bersusun, balok cincin, tiang antara, tali silang, jalur lampu di sisi dalam cincin."""
    def buat(r):
        m = Benda(nama, r)
        m.di()
        for sx in (-1, 1):
            for sz in (-1, 1):
                x, z = sx * (W / 2 - 0.35), sz * (D / 2 - 0.35)
                m.warna = BESI
                m.kotak(x - 0.24, x + 0.24, 0, H - 0.5, z - 0.24, z + 0.24, CAT, 0.02, "y")
                for q in ((-0.35, -0.24, -0.35, 0.35), (0.24, 0.35, -0.35, 0.35)):       # sayap kolom, jadi profil H
                    m.kotak(x + q[0], x + q[1], 0, H - 0.5, z + q[2], z + q[3], CAT, 0.015, "y")
                if r:
                    m.kotak(x - 0.48, x + 0.48, 0, 0.05, z - 0.48, z + 0.48, BAJA, 0.01, "y")
                    for a in range(8):
                        t = a * math.pi / 4 + math.pi / 8
                        m.bubut([(0.028, 0.05), (0.028, 0.10), (0.001, 0.105)], BAJA, 6, (x + 0.43 * math.copysign(1, math.cos(t)) * (1 if a % 2 else 0.55), 0, z + 0.43 * math.copysign(1, math.sin(t)) * (0.55 if a % 2 else 1)))
        for no, (L, yaw, o) in enumerate(sisi(W, D)):
            m.di(o, yaw)
            m.warna = BESI
            e = 0.0 if no < 2 else 0.7                                      # balok pendek berhenti di balok panjang
            m.kotak(-L / 2 + e, L / 2 - e, H - 0.14, H, -0.70, 0.0, CAT, 0.02, "")
            m.kotak(-L / 2 + e, L / 2 - e, H - 0.90, H - 0.76, -0.70, 0.0, CAT, 0.02, "")
            m.kotak(-L / 2 + e, L / 2 - e, H - 0.76, H - 0.14, -0.43, -0.27, CAT, 0.0, "yY")
            n = max(3, round((L - 1.4) / 3.0))
            xs = np.linspace(-L / 2 + 0.7, L / 2 - 0.7, n + 1)
            for i, x in enumerate(xs):
                if r:
                    m.kotak(x - 0.03, x + 0.03, H - 0.76, H - 0.14, -0.68, -0.02, CAT, 0.006, "yY")       # pelat pengaku
                if 0 < i < n:
                    m.kotak(x - 0.09, x + 0.09, 0, H - 0.90, -0.46, -0.24, CAT, 0.012, "y")
            for f in (0.34, 0.67):
                m.kotak(-L / 2 + 0.7, L / 2 - 0.7, H * f - 0.08, H * f + 0.08, -0.42, -0.28, CAT, 0.01, "")
            m.warna = GELAP
            for x0, x1 in ((xs[0], xs[1]), (xs[-2], xs[-1])):                  # tali silang di petak ujung
                for a, b in ((0.05, H * 0.34 - 0.08), (H * 0.34 + 0.08, H * 0.67 - 0.08), (H * 0.67 + 0.08, H - 0.9)):
                    m.batang((x0, a, -0.35), (x1, b, -0.35), 0.022, BAJA, 6)
                    m.batang((x1, a, -0.35), (x0, b, -0.35), 0.022, BAJA, 6)
            m.warna = CAHAYA
            m.kotak(-L / 2 + 0.9, L / 2 - 0.9, H - 0.95, H - 0.90, -0.60, -0.50, NYALA, 0.0, "")
        return m
    return buat


def suar(r):
    """Lampu merah tanda ketinggian di tiang pendek, dengan sangkar dan kotak sambungan."""
    m = Benda("suar", r)
    m.warna = BESI
    m.kotak(-0.14, 0.14, 0, 0.02, -0.14, 0.14, BAJA, 0.004, "y")
    m.bubut([(0.03, 0.02), (0.03, 1.10), (0.09, 1.12), (0.09, 1.20)], BAJA, 12)
    m.kotak(-0.09, 0.09, 0.55, 0.80, 0.03, 0.13, CAT, 0.01, "")
    m.warna = (235, 22, 12)
    m.bubut([(0.08, 1.20), (0.095, 1.24), (0.095, 1.42), (0.07, 1.50), (0.001, 1.53)], NYALA, 16)
    if r:
        m.warna = BESI
        for a in range(4):
            t = a * math.pi / 2 + 0.4
            c, s = math.cos(t), math.sin(t)
            m.pipa([(0.09 * c, 1.18, 0.09 * s), (0.125 * c, 1.24, 0.125 * s), (0.125 * c, 1.44, 0.125 * s), (0.07 * c, 1.56, 0.07 * s), (0.01 * c, 1.58, 0.01 * s)], 0.006, BAJA, 5)
    return m


DAFTAR_UKUR = [("penyekat_0", 19.20, 18.91, 5.15), ("penyekat_1", 14.59, 22.40, 5.24), ("rangka_0", 12.80, 15.49, 8.07), ("rangka_1", 18.56, 17.23, 13.43), ("rangka_2", 19.95, 19.85, 13.12)]
if __name__ == "__main__":
    simpan(sys.argv[1], "Mahkota", [(penyekat if q[0][0] == "p" else rangka)(*q) for q in DAFTAR_UKUR] + [suar], 40)
