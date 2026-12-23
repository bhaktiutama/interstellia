"""Peti panen kayu 62 x 42 x 20 cm: papan bersela, tiang sudut, paku, pegangan berlubang. Isinya (tongkol) ditaruh oleh gudang.gd."""
import numpy as np

from rangka import DUNIA, Model, Rangka

NAMA = "Peti"
KAYU = (255, 252, 246)
LX, LZ, T = 0.62, 0.42, 0.20
AREA_LOD = (0.0, 0.0, 0.004)


def buat():
    m = Model(81)
    m.aus = 0.2
    g = m.rng
    papan = lambda c, u, serat: m.kotak(Rangka(c, (1, g.normal(0, 0.004), g.normal(0, 0.004))), (0, 0, 0), u, "kayu_tua", KAYU, b=0.0025, serat=serat, ragam=0.16)
    for z in np.linspace(-0.165, 0.165, 5):
        papan((0, 0.026, z), (LX - 0.02, 0.011, 0.072), 0)
    for x in (-0.24, 0.24):
        papan((x, 0.010, 0), (0.045, 0.020, LZ - 0.02), 2)
    for y in (0.062, 0.156):
        for s in (-1, 1):
            papan((0, y, s * (LZ / 2 - 0.006)), (LX, 0.080, 0.011), 0)
            if y > 0.1:                                                   # papan ujung atas berlubang pegangan
                r = Rangka((s * (LX / 2 - 0.006), y - 0.040, 0), (0, 0, -s))
                for f in (1, -1):
                    m.lubang(Rangka(r((0, 0, f * 0.0055)), r.R[:, 0] * f), LZ - 0.024, 0.080, [(-0.052, 0.052, 0.028, 0.056)], "kayu_tua", KAYU, tepi=(1, 1, 1, 1))
                m.kotak(r, (0, 0.028 - 0.0015, 0), (0.104, 0.003, 0.011), "kayu_tua", (200, 190, 176), b=0.0)
                m.kotak(r, (0, 0.056 + 0.0015, 0), (0.104, 0.003, 0.011), "kayu_tua", (200, 190, 176), b=0.0)
                m.kotak(r, (0, 0.0795, 0), (LZ - 0.024, 0.0012, 0.011), "kayu_tua", KAYU, b=0.0)
            else:
                papan((s * (LX / 2 - 0.006), y, 0), (0.011, 0.080, LZ - 0.024), 2)
    for a in (-1, 1):
        for b in (-1, 1):
            papan((a * (LX / 2 - 0.030), 0.110, b * (LZ / 2 - 0.028)), (0.032, 0.180, 0.032), 1)
    m.lod = 0
    for y in (0.062, 0.156):
        for a in (-1, 1):
            for b in (-1, 1):
                for k in (-0.018, 0.020):
                    m.bubut(Rangka((a * (LX / 2 - 0.028) + g.normal(0, 0.002), y + k, b * (LZ / 2 - 0.0004)), (1, 0, 0), (0, 0, b)), [(0.0036, 0), (0.0033, 0.0011), (0.0, 0.0014)], 7, "besi", (190, 170, 150))
    m.lod = None
    return m


def kotoran(X, n, q):
    return 0.6 * np.exp(-X[:, 1] / 0.05) + 0.12
