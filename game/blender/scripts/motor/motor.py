"""Motor stasiun: café racer dua silinder V melintang, rancangan sendiri tanpa merek. Ukuran acuan: docs/app/acuan-motor.md.
Pakai: python -I motor.py <hasil>. Titik pengendara (mata, pegangan, lampu, sumbu kemudi) sama dengan versi web (inventaris/copper7.md 2.4)."""
import math
import sys
import os

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alat import *  # noqa
from alat import Mo, lengkung, satuan, simpan  # noqa

A = np.array
ZD, ZB = 0.737, -0.737                                          # poros depan dan belakang: jarak sumbu 1,474 m
RD, RB = 0.3186, 0.320                                          # 100/90-18 dan 130/80-17
SP = A([0, 0.508, 0.588])                                       # sumbu kemudi
SD = satuan([0, 0.897, -0.442])
MAJU = satuan([0, 0.442, 0.897])                                # tegak lurus sumbu kemudi, ke depan
DP = A([0, 0.952, 0.498])                                       # pusat jarum penunjuk laju
DN = satuan([0, 0.80, -0.60])


def sumbu(y, maju=0.0, x=0.0):
    """Titik di sumbu kemudi pada tinggi y, digeser ke depan dan ke samping."""
    return SP + SD * (y - SP[1]) / SD[1] + MAJU * maju + A([x, 0, 0])


# ---------- roda ----------
def roda(m, R, lebar, rim, nj, depan):
    """Roda jari-jari: ban, velg aluminium, tromol, cakram. Sumbu x."""
    m.ke((0, 0, 0), (1, 0, 0), (0, 0, 1))
    w = lebar / 2
    rr = rim                                                    # jari-jari velg luar
    th = np.linspace(-1.0, 1.0, (19, 11, 7)[m.tk])
    prof = [(rr - 0.004, -w * 0.62), (rr + 0.006, -w * 0.72), (rr + (R - rr) * 0.45, -w)]
    prof += [(R - 0.62 * w * (1 - math.cos(t * 1.05)), w * 1.0 * math.sin(t * 1.05) / math.sin(1.05) * 0.965) for t in th]
    prof += [(rr + (R - rr) * 0.45, w), (rr + 0.006, w * 0.72), (rr - 0.004, w * 0.62)]
    prof = np.array(prof)
    nt = m.n(96, 20)
    m.bahan(BAN)
    panjang = 2 * math.pi * R
    m.putar(prof[::1], BAN, 96, uv=lambda j, i: (i / nt * panjang, prof[j][1] if 2 < j < len(prof) - 3 else 1.0 + prof[j][0]))
    # velg: penampang U dengan bibir
    m.bahan(POLES)
    lv = w * 0.70
    m.putar([(rr - 0.024, -lv * 0.30), (rr - 0.020, -lv * 0.72), (rr - 0.013, -lv * 0.86), (rr + 0.004, -lv * 0.93), (rr + 0.009, -lv * 1.0), (rr + 0.004, -lv * 1.06), (rr - 0.004, -lv * 0.90)][::-1]
            + [(rr - 0.024, lv * 0.30), (rr - 0.020, lv * 0.72), (rr - 0.013, lv * 0.86), (rr + 0.004, lv * 0.93), (rr + 0.009, lv * 1.0), (rr + 0.004, lv * 1.06), (rr - 0.004, lv * 0.90)], POLES, 72)
    # tromol
    m.bahan(COR)
    hw = 0.052 if depan else 0.062
    hr = 0.040 if depan else 0.055
    m.putar([(0.012, -hw - 0.012), (0.022, -hw - 0.010), (0.024, -hw), (hr, -hw + 0.002), (hr, -hw + 0.010), (hr * 0.62, -hw + 0.018), (hr * 0.55, 0), (hr * 0.62, hw - 0.018), (hr, hw - 0.010), (hr, hw - 0.002), (0.024, hw), (0.022, hw + 0.010),
             (0.012, hw + 0.012)], COR, 36)
    m.bahan(KROM)
    if m.tk < 2:                                                # jari-jari silang, dua sisi
        for i in range(nj if m.tk == 0 else nj // 2):
            a = 2 * math.pi * i / (nj if m.tk == 0 else nj // 2)
            sg = 1 if i % 2 else -1
            b = a + (0.62 if (i // 2) % 2 else -0.62)
            p = (hr * 0.93 * math.cos(b), sg * (hw - 0.006), hr * 0.93 * math.sin(b))
            q = ((rr - 0.022) * math.cos(a), sg * 0.004, (rr - 0.022) * math.sin(a))
            m.pipa([p, q], 0.0017, KROM, 6, False)
            if m.tk == 0:
                d = satuan(A(q) - A(p))
                m.pipa([A(q) - d * 0.016, q], 0.0031, POLES, 6, False)
    # cakram
    if m.tk < 2:
        rc = 0.160 if depan else 0.130
        for x in ([hw + 0.016] if depan else [hw + 0.012]):
            m.bahan(CAKRAM)
            m.putar([(rc - 0.034, x - 0.0025), (rc, x - 0.0025), (rc, x + 0.0025), (rc - 0.034, x + 0.0025), (rc - 0.034, x - 0.0025)], CAKRAM, 72)
            m.bahan(HITAM, (46, 47, 49))
            m.putar([(hr * 0.60, x - 0.004), (hr * 1.28, x - 0.003), (hr * 1.30, x + 0.001), (hr * 0.60, x + 0.003)], HITAM, 40)
            for i in range(6):                                  # dudukan cakram
                a = 2 * math.pi * i / 6
                m.pipa([(hr * 1.2 * math.cos(a), x - 0.001, hr * 1.2 * math.sin(a)), ((rc - 0.030) * math.cos(a + 0.22), x, (rc - 0.030) * math.sin(a + 0.22))], [0.0065, 0.0050], HITAM, 8)
                m.baut(((rc - 0.028) * math.cos(a + 0.22), x + 0.003, (rc - 0.028) * math.sin(a + 0.22)), (0, 1, 0), 0.005, KROM)
    m.di()


def roda_depan(tk):
    m = Mo("roda_depan", tk)
    roda(m, RD, 0.100, 0.2335, 36, True)
    return m


def roda_belakang(tk):
    m = Mo("roda_belakang", tk)
    roda(m, RB, 0.130, 0.221, 40, False)
    return m


# ---------- mesin ----------
KE = A([0, 0.355, 0.075])                                       # poros engkol


def silinder(m, sg):
    y = satuan([sg, 1.0, 0])
    X = satuan(np.cross(y, [0, 0, 1.0])) * -1
    m.ke(KE + A([0, 0, -0.012 * sg]), y, X)
    m.bahan(COR)
    m.putar([(0.066, 0.085), (0.066, 0.100), (0.056, 0.102), (0.056, 0.205)], COR, 32)
    n = 9 if m.tk < 2 else 3
    for i in range(n):                                          # sirip silinder
        t = 0.108 + (0.196 - 0.108) * i / (n - 1)
        m.bahan(COR, (128, 130, 132))
        m.pelat(0.158 + 0.004 * math.sin(i * 1.1), 0.150, t - 0.0016, t + 0.0016, COR, 4.2, 0.0010, 44)
    n = 5 if m.tk < 2 else 2
    for i in range(n):                                          # sirip kepala silinder
        t = 0.208 + 0.046 * i / max(n - 1, 1)
        m.bahan(COR, (138, 140, 142))
        m.pelat(0.170 - 0.004 * i, 0.158 - 0.003 * i, t - 0.0018, t + 0.0018, COR, 4.0, 0.0010, 44)
    m.bahan(COR)
    m.pelat(0.108, 0.104, 0.19, 0.264, COR, 4, 0.002, 32)
    # tutup katup: poles, dengan tulang tengah
    m.bahan(POLES)
    a = -np.linspace(0, 2 * np.pi, m.n(44, 10), endpoint=False)
    f = lambda c: np.sign(c) * np.abs(c) ** (2 / 3.6)
    P = [np.stack([w / 2 * f(np.cos(a)), np.full(len(a), t), d / 2 * f(np.sin(a))], -1) for w, d, t in ((0.142, 0.130, 0.262), (0.146, 0.134, 0.264), (0.146, 0.134, 0.271), (0.134, 0.122, 0.273), (0.130, 0.118, 0.292), (0.120, 0.108, 0.302), (0.098, 0.086, 0.308), (0.05, 0.04, 0.310), (0.001, 0.001, 0.310))]
    m.kulit(P, POLES, keras=38)
    if m.tk == 0:
        for z in (-0.028, 0.0, 0.028):
            m.balok(-0.048, 0.048, 0.300, 0.3135, z - 0.003, z + 0.003, POLES, 0.002)
        for x in (-0.062, 0.062):
            for z in (-0.045, 0.045):
                m.baut((x, 0.271, z), (0, 1, 0), 0.0045, KROM, 0.007)
        # busi dan kabelnya, menghadap ke luar bawah
        m.bahan(KARET)
        q = m.R @ A([-0.0, 0.236, 0.082]) + m.o
        m.pipa([(0.03 * 0, 0.236, 0.070), (0, 0.246, 0.098), (0, 0.262, 0.118)], [0.008, 0.0095, 0.0085], KARET, 12)
    m.di()


def badan_mesin(m):
    # bak engkol: cincin sepanjang z
    a = np.linspace(0, 2 * np.pi, m.n(52, 14), endpoint=False)
    f = lambda c, e: np.sign(c) * np.abs(c) ** (2 / e)
    P = []
    for z, w, yt, yb, e in ((-0.255, 0.070, 0.400, 0.265, 3.5), (-0.250, 0.078, 0.408, 0.257, 3.5), (-0.16, 0.088, 0.418, 0.235, 3.8), (-0.10, 0.096, 0.425, 0.215, 3.8), (-0.075, 0.118, 0.442, 0.180, 3.6), (-0.06, 0.122, 0.446, 0.176, 3.6),
                            (0.14, 0.122, 0.446, 0.172, 3.6), (0.155, 0.118, 0.442, 0.176, 3.6), (0.170, 0.108, 0.450, 0.215, 3.0)):
        P.append(np.stack([w * f(np.cos(a), e), (yt + yb) / 2 + (yt - yb) / 2 * f(np.sin(a), e), np.full(len(a), z)], -1))
    m.bahan(COR, (118, 120, 122))
    m.kulit(P, COR, keras=26, tutup=(True, True))
    if m.tk < 2:                                                # sirip bak oli
        for i in range(11):
            z = -0.05 + i * 0.0185
            m.balok(-0.108, 0.108, 0.158, 0.186, z - 0.0022, z + 0.0022, COR, 0.0012)
        for i in range(4):                                      # tulang samping gearbox
            for sg in (-1, 1):
                z = -0.225 + i * 0.036
                m.pipa([(sg * 0.074, 0.27, z), (sg * 0.090, 0.33, z), (sg * 0.078, 0.402, z)], 0.0035, COR, 8)
    # tutup alternator di depan
    m.bahan(HITAM)
    m.putar([(0.105, 0.0), (0.107, 0.004), (0.107, 0.012), (0.098, 0.018), (0.094, 0.040), (0.086, 0.050), (0.060, 0.054), (0.058, 0.050), (0.036, 0.050), (0.034, 0.056), (0.0, 0.057)], HITAM, 48, (0, 0.335, 0.165), (0, 0, 1))
    if m.tk == 0:
        for i in range(24):
            b = 2 * math.pi * i / 24
            m.ke((0, 0.335, 0.165), (0, 0, 1))
            d = A([math.cos(b), 0, math.sin(b)])
            m.pipa([d * 0.063 + A([0, 0.0535, 0]), d * 0.084 + A([0, 0.0495, 0])], 0.0024, HITAM, 6)
            m.di()
        for i in range(8):
            b = 2 * math.pi * (i + 0.5) / 8
            m.baut((0.100 * math.cos(b), 0.335 + 0.100 * math.sin(b), 0.180), (0, 0, 1), 0.0045)
    # leher silinder pada bak
    for sg in (-1, 1):
        m.bahan(COR, (118, 120, 122))
        m.putar([(0.090, 0.030), (0.086, 0.072), (0.080, 0.086), (0.066, 0.088)], COR, 36, KE + A([0, 0, -0.012 * sg]), (sg, 1, 0))
    if m.tk == 0:
        m.bahan(KROM)
        m.putar([(0.013, 0), (0.013, 0.010), (0.010, 0.013), (0, 0.013)], KROM, 6, (0.121, 0.30, 0.06), (1, 0, 0))                       # tutup oli
        m.bahan(POLES)
        m.putar([(0.034, 0), (0.034, 0.020), (0.030, 0.026), (0.0, 0.027)], POLES, 32, (-0.118, 0.27, 0.02), (-1, 0, 0))                # saringan oli
        for q in ((0.121, 0.42, 0.12), (0.121, 0.42, -0.04), (0.119, 0.22, 0.12), (0.119, 0.22, -0.04)):
            m.baut(q, (1, 0, 0)), m.baut((-q[0], q[1], q[2]), (-1, 0, 0))
    for sg in (-1, 1):
        silinder(m, sg)
        # karburator, corong hisap, saringan udara
        y = satuan([sg, 1, 0])
        p = KE + y * 0.232 + A([0, 0, -0.075 - 0.012 * sg])
        q = A([sg * 0.112, 0.512, -0.150])
        m.bahan(COR)
        m.pipa([p, (p + q) / 2 + A([0, 0.006, -0.004]), q], [0.026, 0.023, 0.024], COR, 20)
        m.bahan(KARET)
        d = satuan(A([-sg * 0.10, 0.02, -1.0]))
        m.putar([(0.029, -0.012), (0.031, -0.008), (0.031, 0.010), (0.028, 0.014)], KARET, 24, q, d)
        m.bahan(COR, (165, 167, 168))
        m.putar([(0.026, 0.012), (0.030, 0.014), (0.030, 0.050), (0.027, 0.054), (0.027, 0.070)], COR, 24, q, d)
        m.putar([(0.020, 0.0), (0.021, 0.004), (0.021, 0.040), (0.016, 0.052), (0.008, 0.055), (0, 0.055)], COR, 20, q + d * 0.032 + A([0, -0.018, 0]), (0, -1, 0))   # mangkuk pelampung
        m.putar([(0.016, 0.0), (0.016, 0.028), (0.013, 0.034), (0, 0.035)], KROM, 18, q + d * 0.032 + A([0, 0.022, 0]), (0, 1, 0))
        m.bahan(HITAM)
        m.putar([(0.030, 0.066), (0.040, 0.076), (0.043, 0.084), (0.043, 0.120), (0.039, 0.127), (0.0, 0.129)], HITAM, 28, q, d)
        # knalpot: leher bersirip, pipa turun, peredam
        h = KE + y * 0.226 + A([0, 0, 0.066 - 0.012 * sg])
        m.bahan(COR, (128, 130, 132))
        for t in (0.0, 0.007, 0.014):
            m.putar([(0.024, t), (0.034, t), (0.034, t + 0.003), (0.024, t + 0.003)], COR, 24, h, (0, 0, 1))
        m.bahan(KROM)
        m.pipa([h, h + A([sg * 0.004, 0.002, 0.045]), h + A([sg * 0.004, -0.030, 0.105]), A([sg * 0.166, 0.40, 0.268]), A([sg * 0.150, 0.29, 0.232]), A([sg * 0.146, 0.222, 0.140]), A([sg * 0.152, 0.205, 0.02]), A([sg * 0.166, 0.212, -0.12])], 0.0195, KROM, 24, False, 44)
        ax = satuan(A([sg * 0.030, 0.100, -1.0]))
        o = A([sg * 0.166, 0.212, -0.115])
        m.putar([(0.0205, 0.0), (0.0235, 0.002), (0.0235, 0.030), (0.0255, 0.032), (0.040, 0.105), (0.0440, 0.150), (0.0455, 0.24), (0.0455, 0.445), (0.0435, 0.452), (0.0435, 0.462), (0.0445, 0.470), (0.036, 0.520), (0.030, 0.528), (0.026, 0.526), (0.024, 0.49), (0.0, 0.48)], KROM, 40, o, ax)
        m.bahan(HITAM)
        m.putar([(0.0225, 0.500), (0.0225, 0.482), (0.0, 0.482)][::-1], HITAM, 20, o, ax)
        m.bahan(HITAM)
        m.pipa([o + ax * 0.33 + A([0, 0.040, 0]), A([sg * 0.150, 0.375, -0.46])], [0.009, 0.007], HITAM, 10)


# ---------- rangka ----------
def rangka(m):
    m.bahan(HITAM)
    k0, k1 = sumbu(0.655), sumbu(0.800)
    m.pipa([k0, k1], 0.030, HITAM, 28)
    for q, r in ((k0, -1), (k1, 1)):
        m.putar([(0.030, 0), (0.034, 0.002), (0.034, 0.012), (0.030, 0.014), (0.022, 0.016)], POLES, 28, q, SD * r)
    T = 0.0155
    for sg in (-1, 1):
        m.bahan(HITAM)
        m.pipa([sumbu(0.785, -0.02), (sg * 0.055, 0.752, 0.30), (sg * 0.080, 0.735, 0.05), (sg * 0.088, 0.700, -0.22), (sg * 0.090, 0.690, -0.45), (sg * 0.080, 0.705, -0.66)], T, HITAM, 16, True, 36)      # rel atas sampai ekor
        m.pipa([sumbu(0.675, -0.02), (sg * 0.060, 0.62, 0.36), (sg * 0.100, 0.40, 0.245), (sg * 0.112, 0.215, 0.205), (sg * 0.114, 0.178, 0.12), (sg * 0.114, 0.178, -0.12), (sg * 0.112, 0.235, -0.225), (sg * 0.104, 0.40, -0.265), (sg * 0.090, 0.690, -0.30)], T * 0.95, HITAM, 16, True, 56)   # lengkung bawah
        m.pipa([(sg * 0.104, 0.36, -0.262), (sg * 0.096, 0.52, -0.40), (sg * 0.090, 0.690, -0.555)], T * 0.8, HITAM, 14, True, 16)
        # pijakan kaki dan tuasnya
        m.bahan(POLES)
        m.pipa([(sg * 0.112, 0.33, -0.235), (sg * 0.145, 0.315, -0.17), (sg * 0.150, 0.300, -0.125)], [0.014, 0.011, 0.013], POLES, 14)
        m.bahan(KROM)
        m.pipa([(sg * 0.150, 0.300, -0.125), (sg * 0.172, 0.300, -0.125)], 0.009, KROM, 12)
        m.bahan(KARET)
        m.putar([(0.0125, 0), (0.0145, 0.002)] + [(0.0145 - 0.0018 * (i % 2), 0.008 + 0.006 * i) for i in range(12)] + [(0.0145, 0.080), (0.0125, 0.083), (0, 0.083)], KARET, 18, (sg * 0.172, 0.300, -0.125), (sg, 0, 0))
        m.bahan(KROM)
        m.pipa([(sg * 0.156, 0.292, -0.115), (sg * 0.166, 0.275, 0.0), (sg * 0.178, 0.283, 0.055)], [0.007, 0.006, 0.006], KROM, 10)
        m.bahan(KARET if sg > 0 else KROM)
        m.pipa([(sg * 0.172, 0.283, 0.055), (sg * 0.212, 0.283, 0.055)], 0.0095, KARET if sg > 0 else KROM, 12)
        # peredam kejut belakang
        a0, a1 = A([sg * 0.128, 0.392, -0.665]), A([sg * 0.118, 0.690, -0.535])
        d = satuan(a1 - a0)
        L = np.linalg.norm(a1 - a0)
        m.bahan(KROM)
        m.pipa([a0 + d * 0.02, a1 - d * 0.02], 0.007, KROM, 12)
        m.bahan(HITAM)
        m.pipa([a0 + d * 0.015, a0 + d * L * 0.45], 0.020, HITAM, 20)
        m.putar([(0.0, 0), (0.030, 0), (0.030, 0.006), (0.022, 0.012)], POLES, 24, a0 + d * 0.045, d)
        m.putar([(0.022, -0.014), (0.031, -0.008), (0.031, 0), (0, 0)], POLES, 24, a1 - d * 0.035, d)
        m.bahan(CAT)
        if m.tk < 2:
            nl = 8.5
            t = np.linspace(0, 1, int(nl * (18 if m.tk == 0 else 9)))
            X = satuan(np.cross(d, [0, 0, 1]))
            Y = np.cross(d, X)
            J = [a0 + d * (0.055 + (L - 0.105) * q) + 0.0255 * (math.cos(2 * math.pi * nl * q) * X + math.sin(2 * math.pi * nl * q) * Y) for q in t]
            m.bahan(HITAM, (150, 24, 16))
            s_ = m.n
            m.n = lambda a_, kecil=5, s_=s_: len(J) if a_ == len(J) else s_(a_, kecil)
            m.pipa(J, 0.0046, HITAM, 9, True, len(J))
            m.n = s_
        for q in (a0, a1):
            m.bahan(KARET)
            m.putar([(0.016, -0.014), (0.018, -0.012), (0.018, 0.012), (0.016, 0.014)], KARET, 20, q, (1, 0, 0))
            m.baut(q + A([sg * 0.014, 0, 0]), (sg, 0, 0), 0.008, KROM, 0.007)
    # lengan ayun; kanan memuat poros penggerak
    for sg in (-1, 1):
        m.bahan(HITAM if sg > 0 else COR)
        kk = HITAM if sg > 0 else COR
        m.pipa([(sg * 0.055, 0.345, -0.245), (sg * 0.085, 0.340, -0.32), (sg * 0.098, 0.328, -0.55), (sg * 0.098, 0.321, ZB + (0.01 if sg > 0 else 0.05))], [0.026, 0.023, 0.021, 0.022] if sg > 0 else [0.030, 0.029, 0.030, 0.036], kk, 20, True, 24)
    m.bahan(HITAM)
    m.pipa([(-0.07, 0.345, -0.245), (0.07, 0.345, -0.245)], 0.024, HITAM, 20)
    m.bahan(COR)
    m.putar([(0.0, -0.034), (0.052, -0.034), (0.070, -0.022), (0.074, -0.004), (0.072, 0.010), (0.060, 0.016), (0.056, 0.030), (0.040, 0.040), (0.018, 0.042), (0.014, 0.050), (0, 0.050)], COR, 40, (-0.100, RB, ZB), (-1, 0, 0))       # kotak roda gigi belakang
    if m.tk == 0:
        for i in range(8):
            b = 2 * math.pi * i / 8
            m.baut((-0.112, RB + 0.064 * math.cos(b), ZB + 0.064 * math.sin(b)), (-1, 0, 0), 0.004)
    m.bahan(KROM)
    m.pipa([(-0.155, RB, ZB), (0.135, RB, ZB)], 0.010, KROM, 16)
    m.putar([(0.018, 0), (0.018, 0.010), (0.014, 0.014), (0, 0.014)], KROM, 6, (0.122, RB, ZB), (1, 0, 0))
    # kaliper belakang
    m.bahan(HITAM)
    kaliper(m, (0.078, RB + 0.112, ZB + 0.010), (0, 0.3, -1), 0.8)
    # aki dan panel samping di segitiga rangka
    for sg in (-1, 1):
        m.bahan(CAT)
        a = np.linspace(0, 2 * np.pi, m.n(40, 12), endpoint=False)
        f = lambda c: np.sign(c) * np.abs(c) ** (2 / 3.0)
        P = []
        for t, b in ((0, 1.0), (0.006, 1.0), (0.012, 0.96), (0.016, 0.85), (0.018, 0.5), (0.0185, 0.001)):
            y = 0.555 + 0.090 * b * f(np.sin(a))
            z = -0.392 + (0.098 + 0.045 * (y - 0.555) / 0.09 * -1) * b * f(np.cos(a)) - 0.05 * (y - 0.555) / 0.09
            P.append(np.stack([np.full(len(a), sg * (0.094 + t)), y, z], -1))
        m.kulit(P, CAT, keras=50, balik=sg > 0)
    m.bahan(HITAM)
    m.balok(-0.085, 0.085, 0.42, 0.66, -0.52, -0.31, HITAM, 0.008)


def kaliper(m, p, d, s=1.0):
    m.ke(p, d, (1, 0, 0))
    m.bahan(HITAM)
    m.pelat(0.062 * s, 0.062 * s, -0.050 * s, 0.050 * s, HITAM, 4, 0.006 * s, 32)
    if m.tk == 0:
        for y in (-0.024, 0.024):
            m.putar([(0.017 * s, 0.030 * s), (0.017 * s, 0.035 * s), (0.012 * s, 0.037 * s), (0, 0.037 * s)], POLES, 24, m.R @ A([0, y * s, 0]) + m.o, m.R @ A([1.0, 0, 0]))
    m.di()


# ---------- tangki, jok, ekor ----------
def tangki(m):
    T = A([  # z, setengah lebar, y bawah, y atas, pangkat, cekung lutut
        (0.392, 0.020, 0.772, 0.806, 2.2, 0), (0.390, 0.052, 0.752, 0.828, 2.3, 0), (0.376, 0.086, 0.728, 0.850, 2.5, 0), (0.345, 0.114, 0.704, 0.868, 2.6, 0), (0.29, 0.136, 0.690, 0.882, 2.7, 0),
        (0.21, 0.150, 0.684, 0.888, 2.8, 0.02), (0.12, 0.154, 0.682, 0.884, 2.8, 0.10), (0.03, 0.148, 0.684, 0.872, 2.8, 0.22), (-0.06, 0.137, 0.688, 0.852, 2.7, 0.28), (-0.14, 0.122, 0.692, 0.826, 2.6, 0.20),
        (-0.195, 0.106, 0.698, 0.800, 2.5, 0.08), (-0.222, 0.088, 0.708, 0.780, 2.4, 0), (-0.232, 0.060, 0.722, 0.764, 2.3, 0), (-0.234, 0.020, 0.738, 0.748, 2.2, 0)])
    n = (64, 28, 12)[m.tk]
    z = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(T[:, :4], axis=0), axis=1))])
    u = np.linspace(0, z[-1], n)
    Q = lengkung(T[:, :6] * 1.0, n * 6)
    zz = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q[:, :4], axis=0), axis=1))])
    Q = np.stack([np.interp(np.linspace(0, zz[-1], n), zz, Q[:, j]) for j in range(6)], 1)
    a = np.linspace(0, 2 * np.pi, m.n(96, 14), endpoint=False)
    P = []
    for z, w, y0, y1, e, ck in Q:
        c, s = np.cos(a), np.sin(a)
        f = lambda q: np.sign(q) * np.abs(q) ** (2 / e)
        yy = f(s)
        x = w * f(c) * (1 - 0.13 * np.clip(yy, 0, 1) ** 2)
        x *= 1 - ck * np.exp(-((yy + 0.15) / 0.55) ** 2) * 0.75                 # lekuk lutut
        P.append(np.stack([x, (y0 + y1) / 2 + (y1 - y0) / 2 * yy, np.full(len(a), z)], -1))
    m.bahan(CAT)
    m.kulit(P[::-1], CAT, keras=80, tutup=(True, True))
    # tutup bensin model cepat buka
    o, y = A([0, 0.8835, 0.145]), satuan([0, 1, -0.07])
    m.bahan(KROM)
    m.putar([(0.044, -0.004), (0.045, 0.003), (0.042, 0.006), (0.036, 0.007), (0.034, 0.014), (0.030, 0.020), (0.018, 0.0235), (0, 0.0245)], KROM, 48, o, y)
    if m.tk == 0:
        for i in range(6):
            b = 2 * math.pi * (i + 0.5) / 6
            m.ke(o, y)
            q = m.R @ A([0.040 * math.cos(b), 0.0055, 0.040 * math.sin(b)]) + m.o
            m.di()
            m.baut(q, y, 0.0028, KROM, 0.002)
        m.ke(o, y)
        m.balok(-0.0075, 0.0075, 0.018, 0.0275, -0.034, 0.030, KROM, 0.003)                 # tuas pembuka
        m.pipa([(-0.013, 0.012, -0.036), (0.013, 0.012, -0.036)], 0.0045, KROM, 12)
        m.di()
        m.bahan(HITAM)                                                                      # kain karet pelindung perut di belakang tangki
    # sabuk pengikat dan engsel depan
    m.bahan(KARET)
    m.pipa([(0, 0.70, -0.215), (0, 0.735, -0.243), (0, 0.750, -0.262)], 0.006, KARET, 10)


def jok(m):
    zz = np.linspace(0, 1, (44, 20, 8)[m.tk])
    a = np.linspace(0, 2 * np.pi, m.n(64, 12), endpoint=False)
    P, U = [], []
    for t in zz:
        z = -0.232 - 0.360 * t
        uj = min(t, 1 - t) / 0.06
        b = math.sqrt(max(1 - max(0, 1 - uj) ** 2, 0.0025))
        w = (0.098 + 0.026 * math.sin(math.pi * min(t * 0.9 + 0.12, 1)) ** 1.2) * (0.80 + 0.20 * b)
        yt = 0.775 - 0.018 * math.sin(math.pi * t) + 0.030 * t ** 6
        yb = 0.712
        yt = yb + (yt - yb) * b
        s = np.sin(a)
        c = np.cos(a)
        f = lambda q, e: np.sign(q) * np.abs(q) ** (2 / e)
        yy = f(s, 3.4)
        x = w * f(c, 3.4) * (1 + 0.03 * np.clip(-yy, 0, 1))
        y = (yt + yb) / 2 + (yt - yb) / 2 * yy
        if m.tk == 0 and 0.10 < t < 0.90:                       # lipit jahitan melintang di bagian tengah
            g = np.clip((np.abs(x) - w * 0.62) / 0.01, 0, 1)
            y = y + (yy > 0.6) * (1 - g) * 0.0038 * np.abs(math.sin(t * math.pi * 11)) ** 0.6 - (yy > 0.6) * 0.002 * np.exp(-((np.abs(x) - w * 0.66) / 0.004) ** 2)
        P.append(np.stack([x, y, np.full(len(a), z)], -1))
        U.append([(q, t * 0.36) for q in x])
    m.bahan(KULIT)
    m.kulit(P, KULIT, keras=70, tutup=(True, True), balik=True, uv=lambda j, i: U[j][i % len(a)])
    m.bahan(HITAM)
    m.balok(-0.098, 0.098, 0.700, 0.716, -0.58, -0.245, HITAM, 0.004)
    # ekor tawon
    T = A([(-0.560, 0.100, 0.712, 0.800), (-0.575, 0.106, 0.710, 0.838), (-0.60, 0.108, 0.708, 0.853), (-0.65, 0.104, 0.712, 0.850), (-0.70, 0.094, 0.722, 0.836), (-0.745, 0.078, 0.738, 0.818), (-0.775, 0.056, 0.756, 0.802), (-0.788, 0.036, 0.768, 0.794), (-0.790, 0.030, 0.772, 0.792)])
    Q = lengkung(T, (34, 16, 7)[m.tk])
    P = []
    for z, w, y0, y1 in Q:
        f = lambda q: np.sign(q) * np.abs(q) ** (2 / 2.6)
        yy = f(np.sin(a))
        P.append(np.stack([w * f(np.cos(a)) * (1 - 0.10 * np.clip(yy, 0, 1) ** 2), (y0 + y1) / 2 + (y1 - y0) / 2 * yy, np.full(len(a), z)], -1))
    m.bahan(CAT)
    m.kulit(P, CAT, keras=80, tutup=(True, True), balik=True)
    m.bahan(KULIT)                                              # bantalan sandaran
    m.ke((0, 0.812, -0.566), (0, 0.25, 1.0), (1, 0, 0))
    m.pelat(0.170, 0.060, -0.004, 0.016, KULIT, 3.0, 0.007, 40)
    m.di()
    # lampu belakang
    m.bahan(KROM)
    m.putar([(0.030, -0.030), (0.036, -0.012), (0.037, 0.010), (0.034, 0.014), (0.030, 0.012)], KROM, 32, (0, 0.782, -0.782), (0, 0.05, -1))
    m.bahan(REM)
    m.putar([(0.031, 0.010), (0.030, 0.018), (0.022, 0.024), (0.010, 0.027), (0, 0.0275)], REM, 32, (0, 0.782, -0.782), (0, 0.05, -1))
    # spatbor belakang pendek, dudukan pelat, sein
    sp = []
    for t in np.linspace(math.radians(78), math.radians(176), (22, 10, 5)[m.tk]):
        r = RB + 0.030
        sp.append([(x, RB + (r + 0.010 * (1 - (x / 0.066) ** 2)) * math.sin(t), ZB + (r + 0.010 * (1 - (x / 0.066) ** 2)) * math.cos(t)) for x in np.linspace(-0.066, 0.066, (13, 7, 4)[m.tk])])
    m.bahan(HITAM)
    m.kulit(sp, HITAM, putar=False, keras=60)
    m.kulit(np.array(sp) * [1, 1, 1] + [0, 0, 0], HITAM, putar=False, keras=60, balik=True)
    m.pipa([(0, 0.728, -0.74), (0, 0.640, -0.865), (0, 0.560, -0.930)], 0.008, HITAM, 12)
    m.ke((0, 0.545, -0.940), (0, 0.25, -1), (1, 0, 0))
    m.bahan(HITAM, (205, 200, 184))
    m.pelat(0.190, 0.120, -0.002, 0.002, HITAM, 9, 0.001, 32)
    m.di()
    for sg in (-1, 1):
        sein(m, (sg * 0.055, 0.700, -0.735), (sg * 0.125, 0.700, -0.745), -1)


def sein(m, p, q, arah):
    m.bahan(HITAM)
    m.pipa([p, q], 0.0055, HITAM, 10)
    m.putar([(0.010, -0.026), (0.019, -0.018), (0.0225, 0.004), (0.0225, 0.010)], HITAM, 28, q, (0, 0, arah))
    m.bahan(REM, (200, 92, 10))
    m.putar([(0.0215, 0.009), (0.020, 0.015), (0.012, 0.019), (0, 0.020)], KACA if False else REM, 28, q, (0, 0, arah))


def badan(tk):
    m = Mo("badan", tk)
    badan_mesin(m)
    rangka(m)
    tangki(m)
    jok(m)
    if tk == 0:                                                 # kabel dan selang di sekitar leher rangka
        m.bahan(KARET)
        for J, r in (([(0.028, 0.80, 0.40), (0.05, 0.735, 0.385), (0.055, 0.66, 0.30), (0.05, 0.705, 0.20)], 0.0045), ([(-0.03, 0.80, 0.40), (-0.052, 0.73, 0.38), (-0.060, 0.645, 0.28), (-0.07, 0.70, 0.13)], 0.0040),
                     ([(0.10, 0.60, 0.13), (0.06, 0.655, 0.10), (0.02, 0.705, 0.0)], 0.0040), ([(-0.10, 0.60, 0.10), (-0.06, 0.655, 0.08), (-0.02, 0.705, 0.0)], 0.0040), ([(0.112, 0.54, -0.18), (0.08, 0.63, -0.12), (0.03, 0.71, -0.02)], 0.0045), ([(-0.112, 0.54, -0.18), (-0.08, 0.63, -0.12), (-0.03, 0.71, -0.02)], 0.0045),
                     ([(-0.09, 0.32, -0.20), (-0.10, 0.36, -0.34), (0.06, 0.40, -0.56), (0.075, 0.44, -0.70)], 0.0032)):
            m.pipa(J, r, KARET, 8, True, 26)
        m.bahan(COR)
        m.putar([(0.016, 0), (0.017, 0.003), (0.017, 0.030), (0.013, 0.034), (0, 0.034)], COR, 6, (0, 0.63, 0.41), (0, -0.4, 1))          # klakson
        m.bahan(HITAM)
        m.putar([(0.020, 0), (0.042, 0.010), (0.045, 0.016), (0.040, 0.020), (0.012, 0.016), (0, 0.020)], HITAM, 32, (0, 0.60, 0.40), (0, -0.35, 1))
    return m


# ---------- bagian yang ikut setang ----------
GR = {sg: (A([sg * 0.250, 0.884, 0.320]), A([sg * 0.382, 0.836, 0.256])) for sg in (-1, 1)}         # pangkal dan ujung pegangan (tengahnya titik web)


def depan(tk):
    m = Mo("depan", tk)
    k = 0.050
    for sg in (-1, 1):
        x = sg * 0.094
        at, tg, bw = sumbu(0.880, k, x), sumbu(0.560, k, x), A([x, 0, 0]) + sumbu(RD - 0.012, k)
        m.bahan(KROM)
        m.pipa([tg, at], 0.0205, KROM, 32)
        m.bahan(COR, (158, 160, 162))
        d = satuan(bw - tg)
        L = np.linalg.norm(bw - tg)
        m.putar([(0.0215, -0.002), (0.027, 0.0), (0.0285, 0.004), (0.0285, 0.018), (0.0265, 0.022), (0.0262, L - 0.05), (0.024, L - 0.03), (0.021, L + 0.012), (0.012, L + 0.020), (0, L + 0.020)], COR, 32, tg, d)         # tabung bawah
        m.bahan(KARET)
        m.putar([(0.0212, -0.012), (0.024, -0.010), (0.0245, 0.0), (0.0215, 0.001)], KARET, 28, tg, d)
        m.bahan(POLES)
        m.putar([(0.0195, 0), (0.0195, 0.004), (0.016, 0.007), (0.010, 0.0075), (0.009, 0.004), (0, 0.004)], POLES, 28, at, SD)                                        # tutup garpu
        # segitiga: jepitan
        for y, t in ((0.665, 0.026), (0.838, 0.020)):
            p = sumbu(y, k, x)
            m.bahan(POLES if y > 0.8 else HITAM)
            kk = POLES if y > 0.8 else HITAM
            m.putar([(0.0215, -t / 2), (0.032, -t / 2), (0.0335, -t / 2 + 0.002), (0.0335, t / 2 - 0.002), (0.032, t / 2), (0.0215, t / 2)], kk, 32, p, SD)
            m.baut(p + MAJU * 0.030 + A([-sg * 0.020, 0, 0]), MAJU, 0.0050, KROM, 0.006)
        m.bahan(HITAM)
        sein(m, sumbu(0.745, k + 0.01, sg * 0.110), sumbu(0.745, k + 0.03, sg * 0.180), 1)
    for y, t in ((0.665, 0.026), (0.838, 0.020)):
        p = sumbu(y, 0.0)
        kk = POLES if y > 0.8 else HITAM
        m.bahan(kk)
        m.ke(p + MAJU * 0.026, SD, (1, 0, 0))
        m.pelat(0.200, 0.064, -t / 2 + 0.001, t / 2 - 0.001, kk, 3.2, 0.003, 48)
        m.di()
    m.bahan(KROM)
    m.putar([(0.018, 0), (0.018, 0.012), (0.014, 0.015), (0.009, 0.015), (0.008, 0.010), (0, 0.010)], KROM, 6, sumbu(0.850), SD)
    # kunci kontak
    m.bahan(HITAM)
    p = sumbu(0.848, 0.046)
    m.putar([(0.019, 0), (0.019, 0.010), (0.016, 0.013), (0.011, 0.013), (0.010, 0.010), (0, 0.010)], HITAM, 28, p, SD)
    if tk == 0:
        m.bahan(KROM)
        m.ke(p, SD, (1, 0, 0))
        m.balok(-0.0012, 0.0012, 0.008, 0.026, -0.004, 0.004, KROM, 0.0004)
        m.bahan(HITAM)
        m.pelat(0.006, 0.026, 0.024, 0.048, HITAM, 3, 0.002, 20)
        m.di()
    # dudukan setang dan setang pipa 22 mm
    m.bahan(POLES)
    tb = A([0, 0.902, 0.372])
    for sg in (-1, 1):
        q = sumbu(0.850, -0.012, sg * 0.045)
        m.ke(q, tb + A([sg * 0.045, 0, 0]) - q, (1, 0, 0))
        L = np.linalg.norm(tb + A([sg * 0.045, 0, 0]) - q)
        m.pelat(0.026, 0.034, -0.004, L + 0.016, POLES, 3.4, 0.004, 32)
        o1, o2, y = m.R @ A([0, L + 0.016, 0.011]) + m.o, m.R @ A([0, L + 0.016, -0.011]) + m.o, m.R @ A([0, 1.0, 0])
        m.di()
        m.baut(o1, y, 0.0045), m.baut(o2, y, 0.0045)
    m.bahan(KROM)
    J = [GR[-1][1], GR[-1][0], (-0.165, 0.905, 0.360), (-0.085, 0.903, 0.372), (0, 0.902, 0.372), (0.085, 0.903, 0.372), (0.165, 0.905, 0.360), GR[1][0], GR[1][1]]
    m.pipa(J, 0.0111, KROM, 20, True, 64)
    for sg in (-1, 1):
        g0, g1 = GR[sg]
        d = satuan(g1 - g0)
        L = np.linalg.norm(g1 - g0)
        m.bahan(KARET)
        pr = [(0.0115, 0.0), (0.0215, 0.001), (0.0225, 0.004), (0.0215, 0.007), (0.0160, 0.010)]
        pr += [(0.0165 - 0.0010 * (i % 2), 0.014 + 0.0042 * i) for i in range(int((L - 0.026) / 0.0042))] if tk == 0 else []
        pr += [(0.0165, L - 0.010), (0.0165, L - 0.001), (0.013, L + 0.001), (0.0, L + 0.001)]
        m.putar(pr, KARET, 28, g0, d)
        m.bahan(POLES)
        m.putar([(0.0125, 0), (0.0145, 0.003), (0.0145, 0.022), (0.012, 0.026), (0, 0.026)], POLES, 24, g1, d)                       # bobot ujung setang
        # rumah sakelar
        m.bahan(HITAM)
        p = g0 - d * 0.026
        m.ke(p, d, (0, 1, 0))
        m.pelat(0.044, 0.040, -0.020, 0.020, HITAM, 3.6, 0.004, 36)
        X, Y, Z = m.R[:, 0], m.R[:, 1], m.R[:, 2]
        m.di()
        kb = satuan(A([-sg * 0.35, 0.72, -0.62]))                                                                             # menghadap pengendara
        kb = satuan(kb - d * np.dot(kb, d))
        sm = np.cross(d, kb)
        for i, (w, t, u, rr) in enumerate((((150, 18, 12), 0.010, -0.008, 0.0065), ((210, 210, 205), -0.006, 0.006, 0.005), ((32, 32, 33), -0.010, -0.009, 0.0055)) if sg < 0 else (((205, 120, 14), 0.010, -0.006, 0.006), ((34, 34, 35), -0.004, 0.008, 0.0055), ((28, 60, 130), -0.011, -0.008, 0.005))):
            if tk == 0:
                m.bahan(HITAM, w)
                m.putar([(rr, 0), (rr, 0.0045), (rr * 0.8, 0.006), (0, 0.0062)], HITAM, 16, p + d * t + sm * u + kb * 0.0195, kb)
        # dudukan tuas, tuas, dan spion
        p2 = g0 - d * 0.062
        m.bahan(HITAM)
        m.putar([(0.0165, -0.011), (0.018, -0.009), (0.018, 0.009), (0.0165, 0.011)], HITAM, 24, p2, d)
        de = satuan(A([0, -0.16, 0.98]) - d * np.dot(A([0, -0.16, 0.98]), d))
        pv = p2 + de * 0.036 + d * 0.004
        m.pipa([p2 + de * 0.010, pv], [0.014, 0.012], HITAM, 16)
        m.bahan(POLES)
        m.putar([(0.011, -0.007), (0.012, -0.006), (0.012, 0.006), (0.011, 0.007), (0, 0.007)], POLES, 20, pv, np.cross(d, de))
        m.pipa([pv, pv + d * 0.030 + de * 0.014, pv + d * 0.085 + de * 0.017, pv + d * 0.140 + de * 0.006, pv + d * 0.172 + de * 0.004], [0.0075, 0.0062, 0.0056, 0.0056, 0.0062], POLES, 14, True, 30)
        m.putar([(0, -0.0085), (0.006, -0.006), (0.0085, 0), (0.006, 0.006), (0, 0.0085)], POLES, 16, pv + d * 0.174 + de * 0.004, d)
        # spion bulat di ujung setang
        m.bahan(HITAM)
        q0 = g1 + d * 0.012
        q1 = q0 + A([sg * 0.030, 0.050, 0.030])
        m.pipa([q0, q0 + A([sg * 0.020, 0.012, 0.012]), q1], 0.0048, HITAM, 12, True, 14)
        hd = satuan(A([-sg * 0.22, 0.18, -1.0]))
        c = q1 + A([sg * 0.020, 0.028, 0.006])
        m.putar([(0, -0.020), (0.020, -0.018), (0.036, -0.010), (0.0405, 0), (0.0405, 0.005), (0.038, 0.007), (0.0365, 0.005)], HITAM, 40, c, hd)
        m.bahan(KROM, (232, 234, 236))
        m.putar([(0.0368, 0.0048), (0.020, 0.0052), (0, 0.0054)], KROM, 40, c, hd)
        # kabel kopling dan gas, selang rem
        if tk == 0:
            m.bahan(KARET)
            m.pipa([pv - d * 0.012, pv - d * 0.050 + de * 0.030, sumbu(0.80, 0.075, sg * 0.060), sumbu(0.70, 0.03, sg * 0.055), sumbu(0.62, -0.02, sg * 0.050)], 0.0040, KARET, 10, True, 34)
            m.pipa([p - kb * 0.018, p - d * 0.045 - A([0, 0.045, -0.030]), sumbu(0.77, 0.05, sg * 0.045), sumbu(0.68, 0.0, sg * 0.040)], 0.0042, KARET, 10, True, 28)
    # tabung minyak rem di kanan
    p = GR[-1][0] - satuan(GR[-1][1] - GR[-1][0]) * 0.066 + A([0.0, 0.036, 0.020])
    m.bahan(HITAM)
    m.ke(p, (0.05, 1, -0.10), (1, 0, 0.15))
    m.pelat(0.060, 0.046, -0.016, 0.012, HITAM, 5, 0.003, 36)
    m.bahan(HITAM, (34, 34, 35))
    m.pelat(0.064, 0.050, 0.012, 0.018, HITAM, 5, 0.002, 36)
    qs = [m.R @ A([x, 0.018, 0]) + m.o for x in (-0.022, 0.022)]
    yy = m.R @ A([0, 1.0, 0])
    m.di()
    for q in qs:
        m.baut(q, yy, 0.003, KROM, 0.002)
    # lampu depan bulat
    LP = A([0, 0.862, 0.640])
    LA = satuan([0, -0.05, 1.0])
    m.bahan(CAT)
    m.putar([(0, -0.094), (0.030, -0.090), (0.058, -0.074), (0.078, -0.046), (0.086, -0.012), (0.0875, 0.006)], CAT, 56, LP, LA)
    m.bahan(KROM)
    m.putar([(0.0875, 0.004), (0.0925, 0.006), (0.0935, 0.014), (0.0905, 0.022), (0.084, 0.024), (0.082, 0.020)], KROM, 56, LP, LA)
    m.bahan(LAMPU)
    m.putar([(0.083, 0.019), (0.070, 0.027), (0.045, 0.034), (0.020, 0.037), (0, 0.0375)], LAMPU, 56, LP, LA, uv=lambda j, i: ((0.083, 0.070, 0.045, 0.020, 0.0)[j] * math.cos(-2 * math.pi * i / m.n(56, 6)), (0.083, 0.070, 0.045, 0.020, 0.0)[j] * math.sin(-2 * math.pi * i / m.n(56, 6))))
    for sg in (-1, 1):
        m.bahan(HITAM)
        m.pipa([sumbu(0.775, k + 0.028, sg * 0.094), A([sg * 0.100, 0.850, 0.610]), A([sg * 0.088, 0.862, 0.640])], [0.010, 0.008, 0.009], HITAM, 12, True, 14)
        m.baut(A([sg * 0.0925, 0.862, 0.640]), (sg, 0, 0), 0.007, KROM, 0.006)
    # jam laju
    m.bahan(HITAM)
    m.putar([(0, -0.060), (0.030, -0.058), (0.050, -0.040), (0.056, -0.010), (0.0565, 0.002)], HITAM, 48, DP, DN)
    m.bahan(KROM)
    m.putar([(0.0565, 0.0), (0.0600, 0.002), (0.0605, 0.008), (0.0575, 0.011), (0.0530, 0.0085), (0.0525, 0.0)], KROM, 56, DP, DN)
    m.bahan(DIAL)
    m.ke(DP, DN, (-1, 0, 0))                                    # x lokal = kanan pengendara
    a = -np.linspace(0, 2 * np.pi, 48 if tk == 0 else 12, endpoint=False)
    r0 = 0.0528
    if tk < 2:
        for i in range(len(a)):
            q, w = a[i], a[(i + 1) % len(a)]
            T = [(0, 0), (r0 * math.cos(q), r0 * math.sin(q)), (r0 * math.cos(w), r0 * math.sin(w))]
            m.segi([(x, 0.0, z) for x, z in T], DIAL, None, [(0.5 + x / r0 / 2, 0.5 + z / r0 / 2) for x, z in T])
    m.di()
    m.bahan(HITAM)
    m.pipa([DP - DN * 0.045, sumbu(0.846, 0.062)], 0.009, HITAM, 12)
    for i, w in enumerate(((20, 120, 40), (30, 70, 170), (190, 110, 12))):         # tiga lampu tanda di bawah jam
        if tk == 0:
            q = DP + A([(i - 1) * 0.026, -0.052, -0.040])
            m.bahan(KROM)
            m.putar([(0.0075, 0), (0.0075, 0.004), (0.006, 0.005)], KROM, 20, q, DN)
            m.bahan(HITAM, w)
            m.putar([(0.0058, 0.003), (0.004, 0.0065), (0, 0.0072)], HITAM, 16, q, DN)
    if tk == 0:
        m.bahan(HITAM)
        m.ke(DP + A([0, -0.054, -0.036]), DN, (1, 0, 0))
        m.pelat(0.086, 0.024, -0.010, 0.0015, HITAM, 4, 0.002, 36)
        m.di()
    # spatbor depan
    P = []
    pf = A([0, RD, ZD])
    for t in np.linspace(math.radians(38), math.radians(158), (30, 12, 6)[tk]):
        q = []
        for x in np.linspace(-1, 1, (15, 7, 4)[tk]):
            r = RD + 0.020 + 0.016 * (1 - abs(x) ** 2.4)
            q.append((x * 0.060, pf[1] + r * math.sin(t), pf[2] + r * math.cos(t)))
        P.append(q)
    m.bahan(POLES)
    m.kulit(P, POLES, putar=False, keras=60)
    m.kulit(np.array(P) * 1.0, POLES, putar=False, keras=60, balik=True)
    for sg in (-1, 1):
        m.bahan(KROM)
        for t in (62, 128):
            t = math.radians(t)
            m.pipa([(sg * 0.060, pf[1] + (RD + 0.021) * math.sin(t), pf[2] + (RD + 0.021) * math.cos(t)), A([sg * 0.090, 0, 0]) + sumbu(0.44 if t < 1.6 else 0.50, k + 0.0)], 0.0040, KROM, 8)
    # poros depan dan kaliper
    m.pipa([(-0.118, RD, ZD), (0.118, RD, ZD)], 0.0095, KROM, 16)
    kaliper(m, (0.076, RD + 0.092, ZD - 0.105), (0, 0.80, -0.62), 1.0)
    if tk == 0:
        m.bahan(KARET)
        m.pipa([(0.080, RD + 0.135, ZD - 0.14), (0.105, 0.52, 0.56), sumbu(0.60, 0.005, 0.085), sumbu(0.72, 0.075, 0.03), sumbu(0.80, 0.07, -0.05), GR[-1][0] + A([0.06, 0.0, 0.055])], 0.0046, KARET, 10, True, 44)
    return m


def jarum(tk):
    m = Mo("jarum", tk)
    m.ke(DP + DN * 0.0035, DN, (-1, 0, 0))
    m.bahan(REM, (205, 50, 14))
    m.segi([(-0.0006, 0, -0.043), (-0.0014, 0, 0.012), (0.0014, 0, 0.012), (0.0006, 0, -0.043)], HITAM)
    m.bahan(HITAM)
    m.putar([(0.0055, -0.001), (0.0055, 0.002), (0.004, 0.003), (0, 0.003)], HITAM, 20)
    m.di()
    return m


def kaca(tk):
    """Tameng angin kecil di atas lampu dan kaca jam."""
    m = Mo("kaca", tk)
    P = []
    nu, nv = (25, 13) if tk == 0 else (9, 5)
    for v in np.linspace(0, 1, nv):
        r = []
        for u in np.linspace(-1, 1, nu):
            lb = 0.150 * math.sqrt(max(1 - (0.93 * v) ** 3.2, 0.01))
            x = lb * u
            y = 0.905 + 0.155 * v - 0.030 * u * u * (1 - v) - 0.012 * u * u
            z = 0.690 - 0.105 * v - 0.050 * v * v - 0.075 * (abs(x) / 0.15) ** 2
            r.append((x, y, z))
        P.append(r)
    m.bahan(KACA)
    m.kulit(P, KACA, putar=False, keras=90)
    m.kulit(np.array(P) * 1.0, KACA, putar=False, keras=90, balik=True)
    m.pipa([P[0][i] for i in range(0, nu, 2)], 0.0028, KACA, 6)
    m.bahan(KACA)
    m.putar([(0.0535, 0.008), (0.035, 0.0105), (0.015, 0.0118), (0, 0.012)], KACA, 40, DP, DN)
    return m


ST = A([0.095, 0.172, -0.085])


def standar(tk):
    m = Mo("standar", tk)
    m.bahan(HITAM)
    m.pipa([ST, ST + A([0.050, -0.060, -0.030]), ST + A([0.135, -0.166, -0.065])], [0.010, 0.0085, 0.008], HITAM, 12)
    m.ke(ST + A([0.137, -0.168, -0.066]), (0, 1, 0), (1, 0, 0))
    m.pelat(0.034, 0.046, -0.004, 0.002, HITAM, 3, 0.0015, 24)
    m.di()
    m.bahan(KROM)
    if tk == 0:
        m.pipa([ST + A([0, 0.02, 0.03]), ST + A([0.055, -0.066, -0.032])], 0.0045, KROM, 10)
    return m


# ---------- pengendara ----------
def tangan(tk):
    """Dua sarung tangan kulit menggenggam pegangan."""
    m = Mo("tangan", tk)
    for sg in (-1, 1):
        g0, g1 = GR[sg]
        d = satuan(g1 - g0)
        c0 = (g0 + g1) / 2
        ps = SARUNG
        el = SIKU[sg]
        ke = satuan(el - (c0 + A([0, 0.02, 0])))                # arah pergelangan ke siku
        ke = satuan(ke - d * np.dot(ke, d))
        at = satuan(np.cross(d, ke))
        if at[1] < 0:
            at = -at
        mj = -ke                                                 # ke depan
        E = []
        # punggung tangan
        for i in range(5):
            t = (i / 4 - 0.5) * 0.078
            for u, h, r in ((-0.012, 0.031, 0.0125), (-0.030, 0.029, 0.0145), (-0.048, 0.024, 0.0155), (-0.066, 0.018, 0.0165)):
                E.append((c0 + d * t * (1 - 0.10 * (abs(u) / 0.066)) + mj * u + at * h, r))
        # jari melingkari pegangan
        for i, (pj, r) in enumerate(((1.0, 0.0096), (1.06, 0.0102), (1.0, 0.0100), (0.86, 0.0090))):
            t = (i / 3 - 0.5) * 0.0765
            R = 0.0165 + r * 0.95
            for a in np.linspace(math.radians(118), math.radians(118 - 232 * pj), 15):
                E.append((c0 + d * t + mj * (math.cos(a) * R) + at * (math.sin(a) * R), r * (1.06 - 0.16 * (118 - math.degrees(a)) / 232)))
            E.append((c0 + d * t + mj * -0.004 + at * 0.0345, 0.0118))                                        # buku jari
        # ibu jari di bawah
        for q, r in (((0.040, -0.050, 0.004), 0.0135), ((0.045, -0.034, -0.008), 0.0128), ((0.047, -0.016, -0.021), 0.0112), ((0.042, 0.004, -0.0285), 0.0104), ((0.032, 0.018, -0.026), 0.0098)):
            E.append((c0 - d * q[0] + mj * q[1] + at * q[2], r))
        # telapak dan pergelangan
        for i in range(10):
            t = (i / 9 - 0.5) * 0.066
            E.append((c0 + d * t + mj * -0.040 + at * 0.002, 0.0165))
            E.append((c0 + d * t * 0.86 + mj * -0.056 + at * 0.004, 0.0170))
        w0 = c0 + mj * -0.072 + at * 0.014
        w1 = w0 + satuan(el - w0) * 0.055
        for i in range(6):
            p = w0 + (w1 - w0) * i / 5
            for q in (-0.013, 0, 0.013):
                E.append((p + d * q, 0.0205))
        m.bahan(ps)
        m.lebur(E, ps, 0.0036)
        dd = satuan(w1 - w0)
        m.pipa([w1 - dd * 0.012, w1 + dd * 0.004, w1 + dd * 0.050, w1 + dd * 0.052], [0.0335, 0.0380, 0.0510, 0.0485], ps, 32, True, 12)       # manset lebar menutup ujung lengan jaket
        for i in range(3):                                       # tiga jahitan timbul di punggung sarung
            t = (i - 1) * 0.0225
            m.pipa([c0 + d * t * (1 - 0.25 * (abs(u) / 0.066)) + mj * u + at * h for u, h in ((-0.010, 0.0438), (-0.022, 0.0444), (-0.036, 0.0428), (-0.050, 0.0398), (-0.064, 0.0362))], 0.0017, ps, 8)
        m.bahan(KARET)
        m.pipa([w1 - dd * 0.016, w1 - dd * 0.004], 0.0355, KARET, 28)
        PG[sg] = w1 + dd * 0.02
    return m


BH = {sg: A([sg * 0.195, 1.215, -0.345]) for sg in (-1, 1)}      # bahu
SIKU = {sg: A([sg * 0.372, 1.010, -0.070]) for sg in (-1, 1)}
PG = {}


def kain(m, J, r, k, n=30, titik=40, kerut=0.004, benih=1, pipih=1.0):
    """Lengan atau kaki berpakaian: tabung dengan kerutan yang lebih rapat di lipatan."""
    Q = lengkung(np.concatenate([A(J, float), A(r, float)[:, None]], 1), m.n(titik, 6))
    J, r = Q[:, :3], Q[:, 3]
    T = np.gradient(J, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    lk = np.linalg.norm(np.gradient(T, axis=0), axis=1)
    lk = lk / max(lk.max(), 1e-6)
    a = np.linspace(0, 2 * np.pi, m.n(n, 8), endpoint=False)
    u = A([0.0, 0, 1.0])
    P = []
    rng = np.random.default_rng(benih)
    fs = rng.uniform(0, 6.28, 8)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(J, axis=0), axis=1))])
    for i in range(len(J)):
        b = satuan(np.cross(u, T[i]))
        u = np.cross(T[i], b)
        w = kerut * (0.35 + 1.3 * lk[i]) if m.tk == 0 else 0
        g = w * (np.sin(s[i] * 95 + 1.6 * np.sin(a + fs[0]) + 2.2 * np.cos(2 * a + fs[1])) * (0.5 + 0.5 * np.cos(a + fs[2])) + 0.6 * np.sin(s[i] * 61 + 2.0 * np.sin(a + fs[3]) + fs[4]) * (0.5 + 0.5 * np.sin(a + fs[5])))
        P.append(J[i] + ((r[i] + g)[:, None] if m.tk == 0 else r[i]) * (np.cos(a)[:, None] * b + pipih * np.sin(a)[:, None] * u))
    m.kulit(P, k, keras=80, tutup=(True, True))


def lengan_atas(tk):
    """Sepanjang +y dari bahu; panjang 0,30 m."""
    m = Mo("lengan_atas", tk)
    m.bahan(JAKET)
    kain(m, [(0, -0.03, 0), (0, 0.05, 0.003), (0, 0.16, 0.004), (0, 0.26, 0), (0, 0.325, -0.004)], [0.070, 0.066, 0.058, 0.053, 0.050], JAKET, benih=3)
    return m


def lengan_bawah(tk):
    """Sepanjang +y dari siku ke pergelangan; panjang 0,24 m."""
    m = Mo("lengan_bawah", tk)
    m.bahan(JAKET)
    kain(m, [(0, -0.035, 0), (0, 0.03, 0), (0, 0.10, 0.002), (0, 0.18, 0), (0, 0.262, 0)], [0.048, 0.055, 0.050, 0.042, 0.037], JAKET, benih=5)
    m.bahan(JAKET, (40, 38, 34))
    m.putar([(0.034, 0.238), (0.0395, 0.240), (0.0395, 0.264), (0.036, 0.266)], JAKET, 28)
    return m


def kaki(tk):
    m = Mo("kaki", tk)
    for sg in (-1, 1):
        m.bahan(KAIN)
        kn = A([sg * 0.222, 0.742, -0.052])
        kain(m, [(sg * 0.085, 0.850, -0.440), (sg * 0.135, 0.845, -0.330), (sg * 0.190, 0.800, -0.170), kn, (sg * 0.228, 0.640, -0.052), (sg * 0.222, 0.500, -0.120), (sg * 0.216, 0.410, -0.168)], [0.098, 0.094, 0.080, 0.066, 0.062, 0.058, 0.056], KAIN, 36, 64, 0.0055, 7 + sg)
        # sepatu bot
        m.bahan(SARUNG, (38, 26, 18))
        E = []
        for q, r in (((0, 0.43, -0.170), 0.050), ((0, 0.40, -0.176), 0.050), ((0, 0.37, -0.180), 0.048), ((0, 0.345, -0.178), 0.046), ((0, 0.335, -0.200), 0.036), ((0, 0.350, -0.150), 0.043), ((0, 0.345, -0.120), 0.040), ((0.004, 0.340, -0.090), 0.038), ((0.008, 0.336, -0.060), 0.037), ((0.010, 0.333, -0.030), 0.036), ((0.010, 0.331, -0.004), 0.034),
                     ((-0.012, 0.332, -0.020), 0.032), ((0.024, 0.331, -0.024), 0.030)):
            E.append((A([sg * (0.216 + q[0]), q[1] - 0.004, q[2]]), r))
        m.lebur(E, SARUNG, 0.0085)
        m.bahan(KARET)
        o = np.array([(-0.034, -0.232), (-0.030, -0.243), (0.030, -0.243), (0.034, -0.232), (0.036, -0.13), (0.046, -0.04), (0.042, 0.004), (0.026, 0.032), (0.004, 0.036), (-0.018, 0.026), (-0.036, -0.01), (-0.036, -0.10)])
        o = lengkung(np.concatenate([o, o[:1]]), 40 if tk == 0 else 14)[:-1]
        P = [np.stack([sg * (0.216 + o[:, 0] * s_), np.full(len(o), y), o[:, 1]], -1) for s_, y in ((0.96, 0.291), (1.0, 0.294), (1.0, 0.309), (0.95, 0.313))]
        m.kulit(P, KARET, keras=35, tutup=(True, True), balik=sg > 0)
    return m


def orang_bayang(tk):
    """Badan dan helm pengendara, hanya untuk bayangan."""
    m = Mo("orang_bayang", 1)
    m.bahan(JAKET)
    a = np.linspace(0, 2 * np.pi, 16, endpoint=False)
    m.kulit([np.stack([w * np.cos(a), np.full(16, y), z + d * np.sin(a)], -1) for y, z, w, d in ((0.78, -0.45, 0.15, 0.12), (0.90, -0.46, 0.17, 0.13), (1.05, -0.42, 0.18, 0.13), (1.20, -0.36, 0.20, 0.12), (1.28, -0.32, 0.12, 0.08))][::-1], JAKET, tutup=(True, True))
    m.putar([(0.0, -0.15), (0.09, -0.14), (0.125, -0.05), (0.13, 0.03), (0.10, 0.10), (0, 0.135)], JAKET, 18, (0, 1.42, -0.26), (0, 1, 0))
    for sg in (-1, 1):
        m.pipa([BH[sg], SIKU[sg], (GR[sg][0] + GR[sg][1]) / 2], [0.06, 0.05, 0.04], JAKET, 8)
    return m


if __name__ == "__main__":
    H = sys.argv[1]
    lod = [int(q) for q in sys.argv[2].split(",")] if len(sys.argv) > 2 else (0, 1, 2)
    O = A([0.0, 0, 0])
    B = []
    for tk in lod:
        B += [("badan", tk, badan(tk), O), ("depan", tk, depan(tk), SP), ("roda_depan", tk, roda_depan(tk), O), ("roda_belakang", tk, roda_belakang(tk), O), ("standar", tk, standar(tk), ST)]
        if tk < 2:
            B += [("kaca", tk, kaca(tk), SP)]
        if tk == 0:
            B += [("jarum", tk, jarum(tk), DP), ("tangan", tk, tangan(tk), SP), ("lengan_atas", tk, lengan_atas(tk), O), ("lengan_bawah", tk, lengan_bawah(tk), O), ("kaki", tk, kaki(tk), O), ("orang_bayang", tk, orang_bayang(tk), O)]
    # roda dipanggang di tempatnya, lalu pusatnya dikembalikan ke poros
    for i, (n, tk, m, c) in enumerate(B):
        p = {"roda_depan": A([0, RD, ZD]), "roda_belakang": A([0, RB, ZB])}.get(n)
        if p is not None:
            m.V = [v + p for v in m.V]
            B[i] = (n, tk, m, p)
    simpan(H, "Motor", B, {"kemudi": SP, "kemudi_atas": SP + SD * 0.3, "roda_depan": A([0, RD, ZD]), "roda_belakang": A([0, RB, ZB]), "jam": DP, "jam_n": DP + DN * 0.1, "standar": ST, "lampu": A([0, 0.862, 0.662]), "lampu_rem": A([0, 0.782, -0.80]),
                            "bahu_ki": BH[1], "bahu_ka": BH[-1], "pergelangan_ki": PG.get(1, SIKU[1]), "pergelangan_ka": PG.get(-1, SIKU[-1]), "siku_ki": SIKU[1], "siku_ka": SIKU[-1]})
