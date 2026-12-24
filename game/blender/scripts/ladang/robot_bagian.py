"""Robot panen: kereta beroda empat dengan lengan pemetik, kepala dua kamera, lampu kerja, dan bak tongkol di belakang.
Muka = +z, asal di tanah. Ukuran mengikuti robot lapangan nyata sekelasnya (panjang 1,45 m, lebar 0,98 m, tinggi 1,55 m).
Empat berkas: robot (badan), robot_roda, robot_lengan, robot_capit; sendinya digerakkan robot_panen.gd."""
import math

import numpy as np

from rangka import DUNIA, Model, Rangka

PUTIH, JINGGA, GELAP, ABU = (214, 212, 204), (206, 92, 22), (40, 42, 45), (120, 124, 126)
RODA = 0.25                                                # jari-jari roda
POROS = (0.41, 0.46)                                       # x, z poros roda
BAHU = (0.0, 0.80, 0.42)                                   # sendi bahu lengan


def baut(m, p, ex, ey, r=0.007):
    m.bubut(Rangka(p, ex, ey), [(r * 1.7, 0), (r * 1.7, 0.0015), (r, 0.002), (r, r * 0.9), (0.0, r)], 6, "galvanis", (235, 235, 235), serat="u")


def badan():
    m = Model(91)
    m.aus = 0.05
    # rangka bawah: dua balok memanjang, palang, pelat perut
    for s in (-1, 1):
        m.kotak(DUNIA, (s * 0.255, 0.335, 0), (0.06, 0.075, 1.22), "seng_cat", GELAP, b=0.006, serat=2)
        for z in (-0.46, 0.46):                            # lengan ayun, per, dan rumah motor roda
            m.sapu([(s * 0.25, 0.345, z - 0.10), (s * 0.31, 0.30, z - 0.03), (s * 0.335, RODA, z)], 0.021, 12, "seng_cat", ABU, tutup=True)
            m.sapu([(s * 0.25, 0.345, z + 0.10), (s * 0.31, 0.30, z + 0.03), (s * 0.335, RODA, z)], 0.021, 12, "seng_cat", ABU, tutup=True)
            m.bubut(Rangka((s * 0.285, RODA, z), (0, 1, 0), (s, 0, 0)), [(0.0, 0), (0.058, 0), (0.066, 0.006), (0.066, 0.060), (0.050, 0.068), (0.030, 0.070)], 24, "seng_cat", GELAP, serat="u")
            a, b = np.array([s * 0.318, 0.285, z]), np.array([s * 0.262, 0.52, z])
            m.sapu([a, b], 0.011, 10, "krom", (255, 255, 255))
            t = np.linspace(0.12, 0.86, 90)
            f = t * 2 * math.pi * 11
            q = np.stack([a[0] + (b[0] - a[0]) * t + 0.026 * np.cos(f), a[1] + (b[1] - a[1]) * t, a[2] + 0.026 * np.sin(f)], 1)
            m.sapu(q, 0.0045, 6, "seng_cat", JINGGA)
    for z in (-0.58, -0.2, 0.2, 0.58):
        m.kotak(DUNIA, (0, 0.335, z), (0.45, 0.055, 0.05), "seng_cat", GELAP, b=0.005, serat=0)
    m.kotak(DUNIA, (0, 0.288, 0), (0.50, 0.012, 1.16), "galvanis", (200, 200, 200), b=0.003)
    # badan: kotak aki berbahu miring, tutup servis, sela panel
    m.kotak(DUNIA, (0, 0.475, 0.02), (0.56, 0.20, 1.10), "cat_mobil", PUTIH, b=0.028, serat=2)
    m.kotak(DUNIA, (0, 0.640, 0.10), (0.50, 0.15, 0.86), "cat_mobil", PUTIH, b=0.040, serat=2)
    m.kotak(DUNIA, (0, 0.560, 0.055), (0.572, 0.014, 1.02), "karet", (120, 120, 122), b=0.002, serat=2)
    for s in (-1, 1):
        m.kotak(DUNIA, (s * 0.2815, 0.475, 0.16), (0.006, 0.12, 0.44), "cat_mobil", JINGGA, b=0.003, serat=2)
        m.kotak(DUNIA, (s * 0.2815, 0.475, -0.26), (0.006, 0.13, 0.26), "cat_mobil", ABU, b=0.003, serat=2)
        for i in range(8):                                 # kisi udara
            m.kotak(DUNIA, (s * 0.286, 0.425 + i * 0.0145, -0.26), (0.006, 0.006, 0.21), "karet", (70, 70, 72), b=0.001, serat=2)
        for z in (-0.06, 0.38):
            for y in (0.42, 0.53):
                baut(m, (s * 0.2845, y, z), (0, 0, 1), (s, 0, 0), 0.005)
        # sepatbor melengkung di atas tiap roda
        for z in (-0.46, 0.46):
            a = np.linspace(math.radians(18), math.radians(162), 15)
            P = np.stack([np.stack([np.full(15, s * x), RODA + 0.300 * np.sin(a) * k, z + 0.300 * np.cos(a) * k], 1) for x, k in ((0.325, 0.99), (0.345, 1.0), (0.475, 1.0), (0.492, 0.985), (0.492, 0.955))])
            m.petak(P if s < 0 else P[::-1], "cat_mobil", GELAP, "v", (1, 1, 1, 1))
            m.petak(P[::-1] * 1.0 if s < 0 else P * 1.0, "karet", (90, 90, 92), "v", (1, 1, 1, 1))
            m.kotak(DUNIA, (s * 0.31, RODA + 0.285, z), (0.10, 0.012, 0.05), "seng_cat", GELAP, b=0.003)
    # bemper depan dengan sensor jarak, lampu kerja, kait derek
    m.sapu([(-0.40, 0.40, 0.60), (-0.36, 0.40, 0.70), (-0.20, 0.40, 0.735), (0.20, 0.40, 0.735), (0.36, 0.40, 0.70), (0.40, 0.40, 0.60)], 0.019, 14, "seng_cat", JINGGA, tutup=True)
    m.sapu([(-0.40, 0.40, 0.60), (-0.26, 0.37, 0.52)], 0.016, 10, "seng_cat", GELAP)
    m.sapu([(0.40, 0.40, 0.60), (0.26, 0.37, 0.52)], 0.016, 10, "seng_cat", GELAP)
    m.bubut(Rangka((0, 0.44, 0.60)), [(0.0, 0), (0.050, 0), (0.052, 0.004), (0.052, 0.036), (0.048, 0.040), (0.046, 0.060), (0.050, 0.064), (0.050, 0.076), (0.0, 0.080)], 28, "karet", (60, 60, 64), serat="u")
    for s in (-1, 1):
        k = Rangka((s * 0.175, 0.475, 0.572), (1, 0, 0), (0, 0, 1))
        m.kotak(DUNIA, (s * 0.175, 0.475, 0.573), (0.120, 0.075, 0.020), "karet", (60, 60, 63), b=0.008)
        for i in range(3):
            q = Rangka((s * 0.175 + (i - 1) * 0.036, 0.475, 0.5835), (1, 0, 0), (0, 0, 1))
            m.bubut(q, [(0.0150, 0), (0.0150, 0.003), (0.0125, 0.0045)], 18, "krom", (255, 255, 255), serat="u")
            m.bubut(q, [(0.0125, 0.003), (0.009, 0.0065), (0.0, 0.008)], 18, "lampu", (255, 244, 214), serat="u")
        m.kotak(DUNIA, (s * 0.215, 0.50, -0.536), (0.075, 0.030, 0.010), "lampu", (190, 14, 8), b=0.004)
    # bak tongkol dari rusuk baja di belakang
    y0, y1, za, zb = 0.72, 0.98, -0.62, -0.14
    m.kotak(DUNIA, (0, y0, (za + zb) / 2), (0.60, 0.010, zb - za), "galvanis", (225, 225, 225), b=0.002)
    for y in (y0 + 0.01, (y0 + y1) / 2, y1):
        r = 0.011 if y != (y0 + y1) / 2 else 0.007
        m.sapu([(-0.30, y, za), (0.30, y, za), (0.30, y, zb), (-0.30, y, zb), (-0.30, y, za)], r, 10, "seng_cat", GELAP)
    for i in range(9):
        x = -0.30 + 0.075 * i
        for z in (za, zb):
            m.sapu([(x, y0, z), (x, y1, z)], 0.0055, 8, "seng_cat", GELAP)
    for i in range(1, 7):
        z = za + (zb - za) * i / 7
        for s in (-1, 1):
            m.sapu([(s * 0.30, y0, z), (s * 0.30, y1, z)], 0.0055, 8, "seng_cat", GELAP)
    for s in (-1, 1):
        for z in (za + 0.05, zb - 0.05):
            m.kotak(DUNIA, (s * 0.23, 0.64, z), (0.035, 0.16, 0.035), "seng_cat", GELAP, b=0.003, serat=1)
    # tiang kepala, kepala dengan dua mata kamera, antena, lampu tanda
    m.sapu([(0.17, 0.70, 0.02), (0.17, 1.30, 0.02)], 0.020, 16, "galvanis", (235, 235, 235))
    m.bubut(Rangka((0.17, 0.712, 0.02)), [(0.042, 0), (0.042, 0.010), (0.028, 0.016), (0.028, 0.050), (0.021, 0.056)], 22, "seng_cat", GELAP, serat="u")
    m.sapu([(0.145, 0.72, -0.02), (0.146, 0.95, -0.012), (0.150, 1.18, -0.010), (0.160, 1.29, 0.0)], 0.0055, 8, "karet", (70, 70, 72))
    m.bubut(Rangka((0.17, 1.292, 0.02)), [(0.034, 0), (0.034, 0.022), (0.026, 0.028)], 22, "seng_cat", GELAP, serat="u")
    m.kotak(DUNIA, (0.17, 1.385, 0.030), (0.255, 0.115, 0.120), "cat_mobil", PUTIH, b=0.026)
    m.kotak(DUNIA, (0.17, 1.385, 0.088), (0.225, 0.088, 0.012), "cat_mobil", (18, 19, 21), b=0.005)
    m.kotak(Rangka((0.17, 1.447, 0.060), (1, 0, 0), (0, math.cos(0.12), math.sin(0.12))), (0, 0, 0), (0.262, 0.006, 0.150), "cat_mobil", JINGGA, b=0.002)
    for s in (-1, 1):
        k = Rangka((0.17 + s * 0.062, 1.385, 0.094), (1, 0, 0), (0, 0, 1))
        m.bubut(k, [(0.029, 0), (0.029, 0.010), (0.025, 0.013), (0.022, 0.008)], 28, "krom", (150, 150, 155), serat="u")
        m.bubut(k, [(0.022, 0.006), (0.016, 0.011), (0.008, 0.0135), (0.0, 0.014)], 28, "cat_mobil", (10, 12, 22), serat="u")
    m.bubut(Rangka((0.17, 1.385, 0.0945), (1, 0, 0), (0, 0, 1)), [(0.006, 0), (0.005, 0.003), (0.0, 0.004)], 12, "lampu", (60, 220, 120), serat="u")
    m.bubut(Rangka((0.245, 1.443, -0.005)), [(0.010, 0), (0.010, 0.014), (0.0045, 0.020), (0.0030, 0.22), (0.0, 0.222)], 10, "karet", (80, 80, 82))
    m.bubut(Rangka((0.095, 1.445, -0.005)), [(0.021, 0), (0.021, 0.008), (0.018, 0.010), (0.018, 0.036), (0.012, 0.043), (0.0, 0.045)], 20, "lampu", (255, 140, 20), serat="u")
    # meja putar bahu
    x, y, z = BAHU
    m.bubut(Rangka((x, 0.712, z)), [(0.100, 0), (0.100, 0.014), (0.080, 0.020), (0.080, 0.046), (0.0, 0.050)], 32, "seng_cat", GELAP, serat="u")
    for i in range(8):
        a = i * math.pi / 4
        baut(m, (x + 0.090 * math.cos(a), 0.726, z + 0.090 * math.sin(a)), (1, 0, 0), (0, 1, 0), 0.005)
    for s in (-1, 1):
        m.kotak(DUNIA, (x + s * 0.056, 0.785, z), (0.018, 0.090, 0.075), "cat_mobil", JINGGA, b=0.006, serat=1)
    m.lod = 0
    for z in (-0.30, 0.05, 0.40):
        for s in (-1, 1):
            baut(m, (s * 0.20, 0.7155, z), (1, 0, 0), (0, 1, 0), 0.005)
    m.kotak(DUNIA, (0, 0.7165, -0.02), (0.18, 0.004, 0.12), "cat_mobil", (196, 198, 194), b=0.001)
    m.lod = None
    return m


def roda():
    m = Model(92)
    m.aus = 0.08
    k = Rangka((0, 0, 0), (0, 1, 0), (1, 0, 0))              # poros sepanjang x
    r = RODA - 0.018
    m.bubut(k, [(0.150, -0.070), (r - 0.030, -0.078), (r - 0.008, -0.070), (r, -0.052), (r + 0.002, 0.0), (r, 0.052), (r - 0.008, 0.070), (r - 0.030, 0.078), (0.150, 0.070)], 48, "karet", (150, 150, 150), serat="u")
    for i in range(22):                                     # tapak traktor: rusuk miring berselang
        for s in (-1, 1):
            a = (i + (0.5 if s > 0 else 0.0)) * 2 * math.pi / 22
            u = np.array([0, math.cos(a), math.sin(a)])
            t = np.array([s * 0.80, -0.60 * math.sin(a), 0.60 * math.cos(a)])
            m.kotak(Rangka(u * (r + 0.008) + np.array([s * 0.034, 0, 0]), t, u), (0, 0, 0), (0.082, 0.024, 0.017), "karet", (165, 165, 165), b=0.004)
    m.bubut(k, [(0.150, 0.050), (0.156, 0.058), (0.156, 0.068), (0.146, 0.066), (0.136, 0.030), (0.060, 0.022), (0.056, 0.040), (0.040, 0.046), (0.0, 0.046)], 40, "cat_mobil", JINGGA, serat="u")
    m.bubut(k, [(0.0, -0.040), (0.060, -0.040), (0.136, -0.030), (0.150, -0.050)], 40, "cat_mobil", GELAP, serat="u")
    for i in range(5):
        a = i * 2 * math.pi / 5
        u = np.array([0, math.cos(a), math.sin(a)])
        baut(m, u * 0.043 + np.array([0.0445, 0, 0]), (0, 1, 0), (1, 0, 0), 0.007)
        m.kotak(Rangka(u * 0.098 + np.array([0.030, 0, 0]), np.cross(u, (1, 0, 0)), u), (0, 0, 0), (0.030, 0.076, 0.016), "cat_mobil", JINGGA, b=0.005)
    return m


def _ruas(m, L, r0, r1, warna):
    """Ruas lengan: sendi motor di pangkal, tabung bersudut bulat, kabel spiral."""
    k = Rangka((0, 0, 0), (0, 1, 0), (1, 0, 0))
    m.bubut(k, [(0.0, -0.047), (r0 * 0.7, -0.047), (r0, -0.040), (r0, 0.040), (r0 * 0.7, 0.047), (0.0, 0.047)], 30, "seng_cat", GELAP, serat="u")
    for s in (-1, 1):
        for i in range(6):
            a = i * math.pi / 3
            baut(m, (s * 0.047, r0 * 0.5 * math.cos(a), r0 * 0.5 * math.sin(a)), (0, 1, 0), (s, 0, 0), 0.0035)
    m.kotak(DUNIA, (0, L * 0.5 + 0.01, 0), (r1 * 1.55, L - r0 * 1.2, r1 * 1.8), "cat_mobil", warna, b=r1 * 0.42, serat=1)
    m.kotak(DUNIA, (0, L * 0.5, r1 * 0.905), (r1 * 0.8, L * 0.5, 0.004), "cat_mobil", JINGGA, b=0.0015, serat=1)
    t = np.linspace(0, 1, 9)
    m.sapu(np.stack([np.full(9, r1 * 0.95), t * L * 0.94, -r1 * 0.6 - 0.018 * np.sin(t * np.pi)], 1), 0.006, 8, "karet", (75, 75, 78))
    for y in (0.25, 0.75):
        m.kotak(DUNIA, (r1 * 0.95, L * y, -r1 * 0.72), (0.016, 0.012, 0.020), "karet", (60, 60, 62), b=0.002)


def lengan():
    m = Model(93)
    m.aus = 0.04
    _ruas(m, 0.58, 0.056, 0.042, PUTIH)
    return m


def capit():
    m = Model(94)
    m.aus = 0.04
    L = 0.50
    _ruas(m, L, 0.050, 0.034, PUTIH)
    m.bubut(Rangka((0, L - 0.01, 0)), [(0.030, 0), (0.040, 0.004), (0.040, 0.050), (0.032, 0.056), (0.032, 0.070), (0.044, 0.074), (0.044, 0.088), (0.0, 0.090)], 26, "seng_cat", GELAP, serat="u")
    m.bubut(Rangka((0, L + 0.035, 0.036), (1, 0, 0), (0, 0, 1)), [(0.016, 0), (0.016, 0.016), (0.012, 0.018), (0.0, 0.016)], 20, "cat_mobil", (14, 16, 24), serat="u")
    for i in range(3):                                      # tiga jari lentur berlapis karet
        a = i * 2 * math.pi / 3 + 0.5
        u = np.array([math.cos(a), 0, math.sin(a)])
        t = np.linspace(0, 1, 8)
        y = L + 0.080 + 0.150 * t
        rr = 0.030 + 0.030 * np.sin(np.pi * np.minimum(t * 1.15, 1.0)) * (1 - 0.25 * t)
        J = np.outer(rr, u) + np.stack([np.zeros(8), y, np.zeros(8)], 1)
        m.sapu(J, np.linspace(0.0095, 0.0060, 8), 10, "seng_cat", GELAP, tutup=True)
        m.sapu((J - np.outer(np.full(8, 0.0062), u))[2:], np.linspace(0.0085, 0.0060, 6), 8, "karet", (185, 90, 40), tutup=True)
        baut(m, u * 0.034 + np.array([0, L + 0.082, 0]), np.cross(u, (0, 1, 0)), u, 0.004)
    return m


def kotoran(X, n, q):
    y = X[:, 1]
    return 0.75 * np.exp(-np.maximum(y - 0.18, 0) / 0.20) + 0.08 + 0.12 * (n[1] > 0.7)
