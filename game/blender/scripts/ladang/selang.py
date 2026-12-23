"""Selang tetes: selang utama biru 2 inci yang pipih di tanah, lalu satu pita tetes hitam 16 mm di sisi tiap baris jagung melewati ketiga petak.
Asal = tengah petak kedua; x melintang baris, z searah baris. Lantai stasiun melengkung (jari-jari 1.000 m), jadi selang utama ikut naik x^2 / 2000. Tinggi tanah olahan dibaca dari _olahan_t.npy (hasil olahan.py)."""
import os

import numpy as np

from rangka import DUNIA, Model, Rangka

NAMA = "Selang"
PETAK_Z = (-2.4, 0.0, 2.4)                                              # sama dengan PETAK_Z di ladang_tani.gd
Z0, Z1 = -3.80, 3.45
T = np.load(os.path.join(os.environ.get("LADANG_KELUAR", "/tmp/ld"), "_olahan_t.npy"))


def tanah(x, z):
    for p in PETAK_Z:
        a, b = (x + 1.5) / 3.0, (z - p + 0.95) / 1.9
        if 0.02 < a < 0.98 and 0.0 < b < 1.0:
            j, i = int(b * (T.shape[0] - 1)), int(a * (T.shape[1] - 1))
            return max(0.0, float(T[max(j - 4, 0):j + 5, max(i - 4, 0):i + 5].max())) * min(1, 8 * min(b, 1 - b)) + 0.004
    return 0.004


def buat():
    m = Model(91)
    m.aus = 0.0
    g = m.rng
    for k, x0 in enumerate((-0.76, 0.0, 0.76)):
        n = 240
        z = np.linspace(Z0 + 0.03, Z1, n)
        f = g.random(4) * 6.28
        x = x0 + 0.085 + 0.018 * np.sin(z * 1.3 + f[0]) + 0.010 * np.sin(z * 3.7 + f[1])
        y = np.array([tanah(a, b) for a, b in zip(x, z)])
        y = np.convolve(np.pad(y, 5, "edge"), np.ones(11) / 11, "valid")
        y = np.maximum(y, 0.004) + 0.005
        J = np.stack([x, y, z], 1)
        ang = np.linspace(0, 2 * np.pi, 11)
        m.sapu(J, 1.0, 0, "karet", (190, 190, 192), profil=np.stack([0.0092 * np.cos(ang), 0.0052 * np.sin(ang)], 1))
        # sambungan ke selang utama dan lipatan ujung yang diikat
        m.bubut(Rangka((x[0], 0.014, Z0 + 0.055), (1, 0, 0), (0, 0, 1)), [(0.012, -0.05), (0.012, -0.01), (0.016, -0.008), (0.016, 0.022), (0.011, 0.026)], 12, "karet", (175, 175, 178), serat="u")
        m.kotak(Rangka((x[-1], y[-1] + 0.006, Z1 - 0.03)), (0, 0, 0), (0.024, 0.010, 0.035), "karet", (185, 185, 188), b=0.003)
    # selang utama: anyaman berlapis PVC, pipih dengan tepi terlipat
    x = np.linspace(-1.10, 6.05, 90)
    zz = Z0 + 0.012 * np.sin(x * 2.1) + np.where(x > 1.2, 0.05 * np.sin((x - 1.2) * 0.9), 0)
    J = np.stack([x, np.full(90, 0.014) + 0.003 * np.sin(x * 5) + x * x / 2000, zz], 1)
    ang = np.linspace(0, 2 * np.pi, 13)
    m.sapu(J, 1.0, 0, "kain", (38, 82, 140), profil=np.stack([0.040 * np.cos(ang), 0.0095 * np.sin(ang) * (0.55 + 0.45 * np.abs(np.sin(ang)))], 1))
    m.kotak(DUNIA, (-1.10, 0.016, Z0), (0.022, 0.026, 0.10), "galvanis", (255, 255, 255), b=0.003)
    return m


def kotoran(X, n, q):
    return np.full(len(X), 0.42) + 0.25 * np.sin(X[:, 2] * 3.1 + X[:, 0] * 2.0)
