"""Bunyi putaran bertani: peti_angkat (kayu dan tongkol bergeser), kasir (lonceng laci dan koin), benih (kantong kertas dikocok). Dibuat dari nol, 32 kHz mono.
Jalankan: python3 -I game/blender/scripts/suara/tani.py [folder keluaran]"""
import os
import sys
import wave

import numpy as np
from scipy.signal import butter, sosfilt

S = 32000
rn = np.random.default_rng(31)
G = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../godot/assets/suara"))
fil = lambda x, jn, f, o=2: sosfilt(butter(o, np.array(f if len(f) > 1 else f[0]) / (S / 2), jn, output="sos"), x)


def ketuk(x, t, f0, f1, n, luruh, kuat):
    """Benda padat diketuk: kumpulan getaran teredam yang tidak selaras."""
    m = int(0.35 * S)
    q = np.arange(m) / S
    y = np.zeros(m)
    for f in np.exp(rn.uniform(np.log(f0), np.log(f1), n)):
        y += np.sin(2 * np.pi * f * q + rn.uniform(0, 6.28)) * np.exp(-q / (luruh * (f0 / f) ** 0.6)) * rn.uniform(0.3, 1)
    y *= (1 - np.exp(-q / 0.0006)) * kuat / np.sqrt(n)
    i = int(t * S)
    j = min(len(x), i + m)
    x[i:j] += y[:j - i]


def simpan(nm, x, puncak=0.6):
    k = int(0.01 * S)
    x[-k:] *= np.linspace(1, 0, k)
    x = x / np.abs(x).max() * puncak
    with wave.open(os.path.join(G, nm + ".wav"), "wb") as w:
        w.setparams((1, 2, S, 0, "NONE", ""))
        w.writeframes((x * 32767).astype("<i2").tobytes())


x = np.zeros(int(0.9 * S))
ketuk(x, 0.03, 130, 900, 14, 0.045, 0.8)
ketuk(x, 0.10, 170, 1300, 12, 0.030, 0.5)
for i in range(26):                                            # tongkol saling bersentuhan
    ketuk(x, 0.06 + rn.beta(1.4, 3.2) * 0.6, 420, 2600, 7, 0.010, rn.uniform(0.05, 0.28))
t = np.arange(len(x)) / S
x += fil(rn.normal(size=len(x)), "bandpass", [600, 3800]) * 0.10 * np.exp(-((t - 0.20) / 0.13) ** 2)
simpan("peti_angkat", x, 0.5)

x = np.zeros(int(1.5 * S))
ketuk(x, 0.01, 240, 1800, 12, 0.020, 0.5)                      # tuas dan laci
ketuk(x, 0.13, 130, 800, 12, 0.035, 0.6)
t = np.arange(len(x)) / S
for f, a, d in ((2093, 1.0, 0.42), (2099, 0.6, 0.40), (4312, 0.34, 0.20), (6870, 0.16, 0.10), (5205, 0.12, 0.14)):   # lonceng kecil
    q = np.maximum(t - 0.09, 0)
    x += 0.24 * a * np.sin(2 * np.pi * f * q) * np.exp(-q / d) * (1 - np.exp(-q / 0.0008))
for i in range(9):                                             # koin
    ketuk(x, 0.34 + i * 0.045 + rn.uniform(0, 0.03), 3100, 9000, 6, 0.030, rn.uniform(0.06, 0.16))
simpan("kasir", x, 0.45)

x = np.zeros(int(0.6 * S))
t = np.arange(len(x)) / S
env = np.abs(np.sin(t * 21)) ** 1.5 * np.exp(-((t - 0.24) / 0.17) ** 2)
x += fil(rn.normal(size=len(x)), "highpass", [1800]) * env * 0.16          # kertas
for i in np.nonzero(rn.random(len(x)) < 260 / S * env)[0]:                 # benih
    ketuk(x, i / S, 2400, 6800, 4, 0.004, rn.uniform(0.1, 0.4))
simpan("benih", x, 0.4)
