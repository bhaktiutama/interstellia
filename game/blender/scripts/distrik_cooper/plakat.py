"""Plakat museum di halaman depan Rumah Cooper: batu 1,2 x 1,4 x 0,2 m dengan pelat perunggu (tulisannya tekstur di Godot)."""
import numpy as np

from rangka import DUNIA, Model, Rangka

NAMA = "Plakat"


def buat():
    m = Model(51)
    m.aus = 0.1
    m.kotak(DUNIA, (0, 0.06, 0), (1.50, 0.34, 0.50), "beton", (235, 232, 226), b=0.025, tanpa="y")
    m.kotak(DUNIA, (0, 0.80, 0), (1.20, 1.16, 0.20), "beton", (178, 176, 174), b=0.022, serat=1, tanpa="y")
    r = Rangka((0, 0.84, -0.10), (-1, 0, 0))
    m.kotak(r, (0, 0, 0.008), (1.00, 0.86, 0.018), "galvanis", (214, 160, 100), b=0.006, tanpa="z")
    for s_ in (-1, 1):
        m.kotak(r, (0, s_ * 0.405, 0.019), (0.96, 0.018, 0.008), "galvanis", (238, 188, 120), b=0.003)
        m.kotak(r, (s_ * 0.475, 0, 0.019), (0.018, 0.82, 0.008), "galvanis", (238, 188, 120), b=0.003, serat=1)
        for t in (-1, 1):
            m.bubut(Rangka(r((s_ * 0.45, t * 0.38, 0.016)), r.R[:, 0], r.R[:, 2]), [(0.014, 0), (0.014, 0.004), (0.009, 0.010), (0.001, 0.012)], 12, "galvanis", (200, 150, 90))
    return m


def kotoran(X, n, q):
    return 0.7 * np.exp(-np.maximum(X[:, 1] - 0.02, 0) / 0.2) + 0.10 + 0.15 * (n[1] > 0.7)
