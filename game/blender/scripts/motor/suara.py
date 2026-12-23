"""Suara motor, disintesis dari denyut buang dua silinder V 90 derajat (tanpa rekaman). Pakai: python suara.py <hasil>
Tiap putaran punya dua lingkaran: tanpa gas dan dengan gas. Selang ledakan V 90 derajat: 270 lalu 450 derajat engkol, jadi bunyinya tidak rata."""
import os, sys, wave
import numpy as np

SR = 32000
rng = np.random.default_rng(4)


def tulis(nama, x, puncak=0.8):
    x = x / max(np.abs(x).max(), 1e-9) * puncak
    with wave.open(os.path.join(sys.argv[1], nama + ".wav"), "wb") as f:
        f.setnchannels(1), f.setsampwidth(2), f.setframerate(SR)
        f.writeframes((x * 32767).astype("<i2").tobytes())


def saring(x, f, q, jenis="puncak"):
    """Saringan melingkar di ranah frekuensi supaya ujung lingkaran menyambung."""
    X = np.fft.rfft(x)
    w = np.fft.rfftfreq(len(x), 1 / SR)
    s = 1j * w / f
    H = {"puncak": (s / q) / (s * s + s / q + 1), "rendah": 1 / (s * s + s / q + 1), "tinggi": s * s / (s * s + s / q + 1)}[jenis]
    return np.fft.irfft(X * H, len(x))


def mesin(rpm, gas):
    putar = 60.0 / rpm                                           # detik per putaran engkol
    ns = max(8, int(round(1.6 / (2 * putar))))                   # siklus empat langkah, dua putaran
    n = int(round(ns * 2 * putar * SR))
    t = np.arange(n) / SR
    x = np.zeros(n)
    lebar = 0.0011 + 0.13 * putar * (0.6 + 0.4 * gas)
    for i in range(ns):
        for sil, sudut in ((0, 0.0), (1, 270.0 / 720.0)):
            t0 = (i + sudut) * 2 * putar + rng.normal() * 0.00022 * (1.4 - gas)
            a = (1.0 if sil == 0 else 0.90) * (1 + rng.normal() * (0.05 + 0.10 * (1 - gas)))
            u = (t - t0) % (n / SR)
            x += a * np.where(u < lebar * 6, (u / (lebar * 0.22)) * np.exp(1 - u / (lebar * 0.22)) - 0.42 * (u / lebar) * np.exp(1 - u / lebar), 0)      # denyut tekan lalu isap balik
            db = rng.normal(size=n) * np.where(u < 0.02, np.exp(-u / (0.0022 + 0.003 * gas)), 0)
            x += db * (0.10 + 0.30 * gas) * a
    y = 0.9 * saring(x, 92, 1.6) + 0.8 * saring(x, 190, 2.4) + 0.55 * saring(x, 410, 3.0) + (0.18 + 0.32 * gas) * saring(x, 920, 2.6) + (0.05 + 0.17 * gas) * saring(x, 2100, 2.2)     # gaung pipa dan peredam
    klep = np.zeros(n)
    for i in range(ns * 4):                                      # detak klep, kecil
        u = (t - (i / 4 + 0.07) * 2 * putar) % (n / SR)
        klep += rng.normal(1, 0.2) * np.exp(-u / 0.0012) * np.sin(2 * np.pi * 3400 * u) * (u < 0.01)
    y = y / np.abs(y).max() + 0.035 * klep
    y = np.tanh(y * (1.2 + 1.3 * gas))
    return saring(saring(y, 5200 if gas else 3000, 0.7, "rendah"), 38, 0.7, "tinggi")


if __name__ == "__main__":
    for r in (1100, 1900, 3000, 4500, 6500):
        tulis(f"mesin_{r}_lepas", mesin(r, 0.0), 0.55)
        tulis(f"mesin_{r}_gas", mesin(r, 1.0), 0.85)
    n = SR * 3
    d = rng.normal(size=n)
    tulis("angin", saring(d, 520, 0.6) + 0.5 * saring(d, 180, 0.7), 0.7)
    t = np.arange(int(SR * 0.62)) / SR                           # starter lalu hidup
    f = 34 + 9 * t
    x = np.sin(2 * np.pi * np.cumsum(f * 4.7) / SR) * 0.4 + np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.25 + rng.normal(size=len(t)) * 0.10
    x *= (0.7 + 0.3 * np.sin(2 * np.pi * 8.5 * t)) * np.minimum(1, t / 0.03) * np.minimum(1, (t[-1] - t) / 0.09)
    tulis("starter", saring(x, 1500, 0.8, "rendah"), 0.5)
    t = np.arange(int(SR * 0.45)) / SR
    x = sum(np.sign(np.sin(2 * np.pi * q * t)) + 0.3 * np.sin(6 * np.pi * q * t) for q in (415, 498))
    tulis("klakson", saring(x, 2200, 0.9, "rendah") * np.minimum(1, t / 0.015) * np.minimum(1, (t[-1] - t) / 0.06), 0.6)
    t = np.arange(int(SR * 0.45)) / SR
    x = np.sin(2 * np.pi * np.cumsum(38 + 52 * np.exp(-t * 9)) / SR) * np.exp(-t * 8) + 0.5 * saring(rng.normal(size=len(t)), 1800, 0.8) * np.exp(-t * 22)
    tulis("bentur", x, 0.9)
