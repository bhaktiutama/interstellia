"""Badan dan helm pengendara motor: Pengendara.glb. Dipasang di titik yang sama dengan Motor.glb; lengan, tangan, dan kaki tetap dari Motor.glb.
Di layar biasa pemain melihat dari dalam helm, jadi bagian ini hanya tampil di pantulan kaca, mode foto, dan kamera lain (lapis gambar Motor.LAPIS_BADAN).

python -E -s pengendara.py <folder>"""
import sys

import numpy as np

from alat import *
from motor import BH, A, JAKET, KAIN, Mo, kain, lengkung, satuan

KEPALA = A([0, 1.425, -0.225])
CAT, PLASTIK = 0, 4
MERAH, HITAM = (118, 20, 14), (10, 10, 11)


def helm(t, p):
    """Titik permukaan helm: t = keliling (0 = depan), p = tinggi -1..1 (dagu ke ubun-ubun)."""
    ct, st = np.cos(t), np.sin(t)
    h = np.arcsin(np.clip(p, -1, 1))
    r = np.cos(h) ** 0.80
    dagu = np.clip((-p - 0.05) / 0.6, 0, 1)                       # pelindung dagu maju, tengkuk naik
    y = p * 0.138 + 0.022 * np.clip(-ct, 0, 1) * np.clip(-p, 0, 1)
    z = ct * r * (0.146 if np.isscalar(ct) else np.where(ct > 0, 0.140, 0.150)) + 0.030 * np.clip(ct, 0, 1) ** 2 * np.sin(np.pi * np.clip(dagu, 0, 1)) + 0.006
    return KEPALA + np.stack([st * r * 0.122, y, z], -1)


def buat(tk):
    m = Mo("orang_badan", tk)
    n = m.n(56, 18)
    # badan membungkuk ke depan, jaket berkerut
    m.bahan(JAKET)
    kain(m, [(0, 0.800, -0.462), (0, 0.860, -0.466), (0, 0.960, -0.462), (0, 1.060, -0.440), (0, 1.150, -0.405), (0, 1.215, -0.368), (0, 1.262, -0.335), (0, 1.300, -0.305), (0, 1.325, -0.285)],
         [0.150, 0.158, 0.160, 0.176, 0.190, 0.188, 0.150, 0.092, 0.074], JAKET, n=56, titik=70, kerut=0.0045, benih=9, pipih=0.70)
    for sg in (-1, 1):                                             # bahu menyambung ke lengan atas
        m.bahan(JAKET)
        b = BH[sg]
        kain(m, [(sg * 0.085, 1.232, -0.362), (sg * 0.140, 1.236, -0.355), tuple(b + A([-sg * 0.005, 0.006, 0])), tuple(b + A([sg * 0.030, -0.030, 0.045]))], [0.070, 0.084, 0.080, 0.071], JAKET, n=30, titik=26, kerut=0.003, benih=11 + sg)
    m.bahan(JAKET, (34, 32, 29))                                   # pinggang jaket dan kerah
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    def cincin(c, w, d, miring):
        return np.stack([w * np.cos(a), c[1] + miring * np.sin(a), c[2] + d * np.sin(a)], -1)
    m.kulit([cincin((0, y, z), w, d, 0.0) for y, z, w, d in ((0.790, -0.462, 0.146, 0.104), (0.792, -0.462, 0.163, 0.116), (0.832, -0.464, 0.166, 0.118), (0.838, -0.465, 0.156, 0.110))], JAKET, keras=60, tutup=(True, True))
    m.kulit([cincin((0, y, z), w, d, -0.018) for y, z, w, d in ((1.288, -0.312, 0.086, 0.078), (1.322, -0.292, 0.081, 0.076), (1.350, -0.276, 0.079, 0.076), (1.353, -0.274, 0.073, 0.070), (1.320, -0.290, 0.070, 0.066))], JAKET, keras=60)
    m.bahan(KAIN, (24, 24, 26))                                    # leher
    kain(m, [(0, 1.29, -0.300), (0, 1.33, -0.272), (0, 1.38, -0.245)], [0.062, 0.060, 0.062], KAIN, n=24, titik=12, kerut=0.002, benih=4)
    # helm
    m.bahan(CAT, MERAH)
    t = np.linspace(0, 2 * np.pi, m.n(64, 20), endpoint=False)
    P = np.sin(np.linspace(-0.98, np.pi / 2 - 0.02, m.n(36, 12)))
    m.kulit([helm(t, np.full(len(t), p)) for p in P], CAT, keras=60, tutup=(False, True))
    m.bahan(PLASTIK, HITAM)                                        # bibir bawah, kaca gelap, bingkai kaca, lubang udara
    q0 = helm(t, np.full(len(t), P[0]))
    m.kulit([KEPALA + (q0 - KEPALA) * s + A([0, d, 0]) for s, d in ((1.012, 0.010), (1.022, 0.0), (1.0, -0.007), (0.90, -0.002), (0.84, 0.030))], PLASTIK, keras=60)
    tv = np.linspace(-1.32, 1.32, m.n(44, 14))
    lb = lambda s: np.sqrt(np.clip(1 - (np.abs(tv) / 1.36) ** 6, 0, 1)) * s
    V = []
    for f in np.linspace(-1, 1, m.n(14, 6)):
        c = 0.17 + f * lb(0.33)
        V.append(KEPALA + (helm(tv, c) - KEPALA) * (1.030 - 0.018 * abs(f) ** 4))
    m.kulit(V, PLASTIK, putar=False, keras=70)
    pinggir = np.concatenate([V[0], V[-1][::-1]])
    m.pipa(np.concatenate([pinggir, pinggir[:1]]), 0.0042, PLASTIK, 8)
    for sg in (-1, 1):                                             # poros kaca di sisi helm
        p = helm(np.array([sg * 1.42]), np.array([0.17]))[0]
        m.putar([(0.0, 0.008), (0.013, 0.008), (0.018, 0.004), (0.019, -0.004)], PLASTIK, 20, p, A([sg, 0, 0]))
    for x in (-0.022, 0.0, 0.022):
        p = helm(np.array([x / 0.12]), np.array([-0.50]))[0]
        m.balok(p[0] - 0.007, p[0] + 0.007, p[1] - 0.007, p[1] + 0.007, p[2] - 0.012, p[2] + 0.002, PLASTIK, 0.002)
    return m


if __name__ == "__main__":
    simpan(sys.argv[1], "Pengendara", [("orang_badan", tk, buat(tk), A([0.0, 0, 0])) for tk in (0, 1)], {"kepala": KEPALA})
