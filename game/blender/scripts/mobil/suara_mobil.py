"""Suara mobil, disintesis dari denyut buang empat silinder sebaris (tanpa rekaman). Pakai: python suara_mobil.py <hasil>
Ledakan tiap 180 derajat engkol, diredam peredam besar dan kabin, jadi lebih rata dan lembut daripada motor."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "motor"))
import numpy as np
from suara import SR, rng, saring, tulis


def mesin(rpm, gas):
    putar = 60.0 / rpm
    ns = max(8, int(round(1.6 / (2 * putar))))
    n = int(round(ns * 2 * putar * SR))
    t = np.arange(n) / SR
    x = np.zeros(n)
    lebar = 0.0012 + 0.10 * putar
    kuat = (1.0, 0.94, 0.97, 0.91)                               # beda kecil antar silinder memberi getar putaran
    for i in range(ns * 4):
        t0 = i * putar / 2 + rng.normal() * 0.00010 * (1.4 - gas)
        a = kuat[(0, 2, 3, 1)[i % 4]] * (1 + rng.normal() * (0.03 + 0.05 * (1 - gas)))
        u = (t - t0) % (n / SR)
        x += a * np.where(u < lebar * 6, (u / (lebar * 0.25)) * np.exp(1 - u / (lebar * 0.25)) - 0.40 * (u / lebar) * np.exp(1 - u / lebar), 0)
        x += rng.normal(size=n) * np.where(u < 0.012, np.exp(-u / 0.002), 0) * (0.05 + 0.16 * gas) * a
    f = 2 * rpm / 60                                             # nada ledakan
    y = 1.0 * saring(x, 74, 1.3) + 0.7 * saring(x, 150, 1.8) + (0.30 + 0.25 * gas) * saring(x, 330, 2.0) + (0.08 + 0.18 * gas) * saring(x, 760, 1.8) + 0.05 * gas * saring(x, 1500, 1.5)
    y = y / np.abs(y).max()
    k = lambda m: int(round(f * m * n / SR)) * SR / n             # dengung hisap dan rantai, dikunci ke panjang lingkaran
    y += (0.05 + 0.10 * gas) * np.sin(2 * np.pi * k(1) * t + 0.4) + (0.02 + 0.03 * gas) * np.sin(2 * np.pi * k(2) * t) + 0.012 * np.sin(2 * np.pi * k(5.5) * t)
    y = np.tanh(y * (1.0 + 0.8 * gas))
    return saring(saring(y, 2600 if gas else 1500, 0.7, "rendah"), 34, 0.7, "tinggi")


if __name__ == "__main__":
    for r in (800, 1600, 2600, 4000, 6000):
        tulis(f"mesin_{r}_lepas", mesin(r, 0.0), 0.50)
        tulis(f"mesin_{r}_gas", mesin(r, 1.0), 0.80)
    n = SR * 3
    d = rng.normal(size=n)
    tulis("angin", 0.8 * saring(d, 240, 0.6) + 0.5 * saring(d, 110, 0.7) + 0.15 * saring(d, 900, 0.8), 0.6)      # angin dan ban, teredam kaca
    t = np.arange(int(SR * 0.75)) / SR
    f = 26 + 6 * t
    x = np.sin(2 * np.pi * np.cumsum(f * 5.2) / SR) * 0.4 + np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.2 + rng.normal(size=len(t)) * 0.06
    x *= (0.65 + 0.35 * np.sin(2 * np.pi * 6.5 * t)) * np.minimum(1, t / 0.03) * np.minimum(1, (t[-1] - t) / 0.10)
    tulis("starter", saring(x, 1000, 0.8, "rendah"), 0.45)
    t = np.arange(int(SR * 0.55)) / SR
    x = sum(np.sign(np.sin(2 * np.pi * q * t)) + 0.3 * np.sin(6 * np.pi * q * t) for q in (349, 440))
    tulis("klakson", saring(x, 1900, 0.9, "rendah") * np.minimum(1, t / 0.015) * np.minimum(1, (t[-1] - t) / 0.06), 0.6)
    t = np.arange(int(SR * 0.6)) / SR
    x = np.sin(2 * np.pi * np.cumsum(30 + 46 * np.exp(-t * 8)) / SR) * np.exp(-t * 6) + 0.5 * saring(rng.normal(size=len(t)), 1300, 0.8) * np.exp(-t * 16) + 0.25 * saring(rng.normal(size=len(t)), 3800, 1.2) * np.exp(-t * 9)
    tulis("bentur", x, 0.9)
    t = np.arange(int(SR * 0.35)) / SR                           # pintu menutup: hentakan rendah lalu bunyi kunci
    u = np.maximum(t - 0.035, 0)
    x = np.sin(2 * np.pi * 72 * t) * np.exp(-t * 20) + 0.6 * saring(rng.normal(size=len(t)), 420, 0.8) * np.exp(-t * 28) + 0.35 * np.sin(2 * np.pi * 1700 * u) * np.exp(-u * 160) * (t > 0.035)
    tulis("pintu", x, 0.8)
